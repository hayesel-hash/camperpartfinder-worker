-- Purpose: make the Camper Amazon pipeline market-aware (US = amazon.com, GB = amazon.co.uk),
-- apply Larry's 9 Dec listing rules (verify v5) and the "buyable" stock rule, and auto-queue a
-- UK re-check for every new US product. Applied 10 Dec 2026 by Michael's Claude.
-- Originals of replaced functions: 20261210_00_original_functions_backup.sql.
--
-- ROLLBACK (run in this order):
--   drop trigger if exists cpf_amazon_queue_gb_check on rv_private.cpf_amazon_products;
--   drop function if exists rv_private.cpf_amazon_queue_gb_check_v1();
--   -- then run 20261210_00_original_functions_backup.sql (tick, publish_approved_v2, title_brand_ok_v1)
--   delete from rv_private.cpf_amazon_attempts where job_id in (select id from rv_private.cpf_amazon_jobs where market<>'US' or query is not null);
--   delete from rv_private.cpf_amazon_jobs where market<>'US' or query is not null;   -- needs Larry's OK (deletes GB queue/history)
--   delete from rv_private.cpf_amazon_products where market<>'US';                    -- needs Larry's OK (removes UK links)
--   drop index rv_private.cpf_amazon_one_search; create unique index cpf_amazon_one_search on rv_private.cpf_amazon_jobs(part_id) where kind='search';
--   drop index rv_private.cpf_amazon_one_asin;   create unique index cpf_amazon_one_asin   on rv_private.cpf_amazon_jobs(asin)    where kind='verify';
--   alter table rv_private.cpf_amazon_jobs drop column market, drop column query;
--   alter table rv_private.cpf_amazon_products drop constraint cpf_amazon_products_market_check,
--     add constraint cpf_amazon_products_market_check check (market='US');
--   drop function if exists rv_private.cpf_amazon_verify_v5(uuid,text,jsonb,text), rv_private.cpf_amazon_judge_v5(text,text,jsonb),
--     rv_private.cpf_amazon_add_candidates_v2(uuid,jsonb,text), rv_private.cpf_amazon_stock_ok(text,text);

-- 1. Schema -----------------------------------------------------------------------------------
alter table rv_private.cpf_amazon_jobs
  add column if not exists market text not null default 'US',
  add column if not exists query text;
alter table rv_private.cpf_amazon_jobs drop constraint if exists cpf_amazon_jobs_market_check;
alter table rv_private.cpf_amazon_jobs add constraint cpf_amazon_jobs_market_check check (market in ('US','GB'));

drop index if exists rv_private.cpf_amazon_one_search;
create unique index cpf_amazon_one_search on rv_private.cpf_amazon_jobs(part_id, market, coalesce(query,'')) where kind='search';
drop index if exists rv_private.cpf_amazon_one_asin;
create unique index cpf_amazon_one_asin on rv_private.cpf_amazon_jobs(asin, market) where kind='verify';

alter table rv_private.cpf_amazon_products drop constraint cpf_amazon_products_market_check;
alter table rv_private.cpf_amazon_products add constraint cpf_amazon_products_market_check check (market in ('US','GB'));

-- 2. Buyable rule (Larry lesson 3): a price is shown and nothing says it cannot be bought now.
--    "Usually ships/dispatched within N days/weeks" is buyable; a lead time in months is not.
create or replace function rv_private.cpf_amazon_stock_ok(stock text, price text)
 returns boolean language sql immutable set search_path to '' as $$
  select coalesce(price,'') ~ '[0-9]'
     and coalesce(stock,'') !~* '(unavailable|out of stock|no featured offers|not available|pre-?order|discontinued|\mmonths?\M)'
$$;

-- 3. Title brand rule: a cross-reference marker only disqualifies when it is followed by a DIFFERENT number.
CREATE OR REPLACE FUNCTION rv_private.cpf_title_brand_ok_v1(title text, maker text, num text)
 RETURNS text LANGUAGE plpgsql IMMUTABLE SET search_path TO ''
AS $function$
declare t text := coalesce(title,''); tw text[]; mw text[]; k int; want_n text := rv_private.cpf_amazon_norm(coalesce(num,''));
begin
  if t ~* '(compatible|replaces|replacement for|\mfits?\M|for use with|designed for)' then return 'no:compat_listing'; end if;
  tw := rv_private.cpf_words_v1(regexp_replace(t,'^\s*(genuine|oem|new)\M[\s:-]*','','i'));
  mw := rv_private.cpf_words_v1(maker);
  if cardinality(mw)=0 or cardinality(tw)<cardinality(mw) then return 'no:brand_mismatch'; end if;
  for k in 1..cardinality(mw) loop if rv_private.cpf_amazon_norm(tw[k])<>rv_private.cpf_amazon_norm(mw[k]) then return 'no:brand_mismatch'; end if; end loop;
  if exists(select 1 from regexp_matches(t,
      '(?:\moem?\s*#|\moem?\s*(?:part\s*)?(?:no|number|part)\M\.?|\mpart\s*(?:number|no)\M\.?|\mp/n\M|\mpart\s*#)[\s:#.]*([A-Za-z0-9./-]*[0-9][A-Za-z0-9./-]*)',
      'gi') m where rv_private.cpf_amazon_norm(m[1])<>want_n) then return 'no:title_cross_reference_marker'; end if;
  if want_n<>'' and exists(select 1 from unnest(tw[cardinality(mw)+1:cardinality(mw)+3]) w where rv_private.cpf_amazon_norm(w)=want_n) then return 'ok:title_brand_then_number'; end if;
  if exists(select 1 from unnest(tw[cardinality(mw)+1:cardinality(tw)]) w
            where rv_private.cpf_amazon_norm(w)<>want_n and length(rv_private.cpf_amazon_norm(w))>=5 and length(regexp_replace(w,'[^0-9]','','g'))>=3) then return 'no:title_lists_other_part_numbers'; end if;
  return 'ok:title_starts_with_brand';
end $function$;

-- 4. Judge (pure, no writes): Larry's 9 Dec rules. Returns 'verified|<number_check>|<brand_check>' or a rejection reason.
create or replace function rv_private.cpf_amazon_judge_v5(p_maker text, p_number text, doc jsonb)
 returns text language plpgsql stable set search_path to '' as $$
declare title text := coalesce(doc->>'title',''); want text := rv_private.cpf_amazon_norm(coalesce(p_number,''));
  maker_ok boolean; brand_ok boolean; title_brand text; exact_number boolean; number_in_title boolean; compat_at int;
begin
  if title='' then return 'ambiguous_product'; end if;
  if p_number ~* '^(DM|RM|N|SW)[0-9]' and title ~* '(board|thermocouple|thermistor|element|gasket|switch|burner|valve|seal)' then return 'appliance_component'; end if;
  maker_ok := coalesce(rv_private.cpf_amazon_brand_ok(p_maker,doc->>'manufacturer',false),false);
  brand_ok := exists(select 1 from jsonb_array_elements_text(case when jsonb_typeof(doc->'brand')='array' then doc->'brand' else '[]' end) v
                     where rv_private.cpf_amazon_brand_ok(p_maker,v,false));
  title_brand := rv_private.cpf_title_brand_ok_v1(title,p_maker,p_number);
  exact_number := exists(select 1 from jsonb_array_elements_text(case when jsonb_typeof(doc->'numbers')='array' then doc->'numbers' else '[]' end) v
                         where rv_private.cpf_amazon_norm(v)=want);
  number_in_title := rv_private.cpf_amazon_number_in(title,p_number);
  -- The title beats seller-typed fields: if the title quotes our number only after compatibility wording
  -- ("... replacement for Dometic 3310"), the listing is another brand's part. (Revised 10 Dec after a
  -- regression run: a title without our number at all, e.g. "Camco Replacement Vent Lid - Designed for
  -- Ventline", falls through to the brand/number field checks.)
  compat_at := regexp_instr(title,'(compatible|replaces|replacement for|\mfits?\M|for use with|designed for|^\s*for\s)',1,1,0,'i');
  if compat_at>0 and number_in_title and not rv_private.cpf_amazon_number_in(left(title,compat_at-1),p_number) then return 'aftermarket_review'; end if;
  if not (brand_ok or maker_ok or title_brand like 'ok:%') then return 'aftermarket_or_metadata_review'; end if;
  if not (exact_number or number_in_title) then return 'number_mismatch'; end if;
  if not rv_private.cpf_amazon_stock_ok(doc->>'stock',doc->>'price') then return 'stock_unconfirmed'; end if;
  return 'verified|' || case when exact_number then 'part_number_field_exact' else 'title_exact' end || '|' ||
         case when brand_ok then 'brand_field' when maker_ok then 'manufacturer_field' else title_brand end;
end $$;

-- 5. Verify v5: market-aware writer around the judge.
create or replace function rv_private.cpf_amazon_verify_v5(p_part_id uuid, p_asin text, doc jsonb, p_market text default 'US')
 returns text language plpgsql set search_path to '' as $$
declare t rv_private.cpf_amazon_targets%rowtype; v text;
begin
  select * into strict t from rv_private.cpf_amazon_targets where part_id=p_part_id;
  if coalesce(jsonb_array_length(case when jsonb_typeof(doc->'asins')='array' then doc->'asins' else '[]' end),0)=0
     or exists(select 1 from jsonb_array_elements_text(doc->'asins') a where upper(a)<>p_asin) then return 'asin_mismatch'; end if;
  if p_market='US' then perform rv_private.cpf_amazon_harvest_v2(p_asin,doc,p_part_id); end if;
  v := rv_private.cpf_amazon_judge_v5(t.maker,t.part_number,doc);
  if v not like 'verified|%' then return v; end if;
  insert into rv_private.cpf_amazon_products(part_id,identity,market,asin,evidence)
  values(p_part_id,t.identity,p_market,p_asin,doc||jsonb_build_object('match_type','oem','verification_version',5,
    'number_check',split_part(v,'|',2),'brand_check',split_part(v,'|',3)))
  on conflict do nothing;
  if found then
    if p_market='US' then update rv_private.cpf_amazon_review_v2 set review_state='verified' where part_id=p_part_id and asin=p_asin; end if;
    return 'verified';
  end if;
  return 'already_covered';
end $$;

-- 6. add_candidates v2: per-market skip checks, verify jobs carry the search's market, no "RV" in new queries,
--    and a title that starts with our maker is enough to queue a check even when the brand field differs.
CREATE OR REPLACE FUNCTION rv_private.cpf_amazon_add_candidates_v2(p_part_id uuid, p_results jsonb, p_market text default 'US')
 RETURNS integer LANGUAGE plpgsql SET search_path TO ''
AS $function$
declare added integer;
begin
 with results as (
 select j->>'asin' asin,j->>'title' title,nullif(btrim(j->>'brand'),'') result_brand,ord
 from jsonb_array_elements(p_results) with ordinality x(j,ord)
 where j->>'asin' ~ '^[A-Z0-9]{10}$' and length(j->>'title')>0
 ), guesses as (
 select distinct r.asin,r.title,r.ord,p.part_id,p.manufacturer,p.number,p.norm,p.category,
 rv_private.cpf_amazon_norm(p.manufacturer)||':'||rv_private.cpf_amazon_norm(p.number) identity,
 coalesce(t.priority,60) priority
 from results r cross join lateral regexp_split_to_table(r.title,'[^a-zA-Z0-9_./-]+') tok
 join rv_private.site_parts_v1 p on p.norm=rv_private.cpf_amazon_norm(tok)
 left join rv_private.cpf_amazon_targets t on t.part_id=p.part_id
 where (p.has_page or (p.part_id=p_part_id and exists(select 1 from rv_private.cpf_amazon_jobs sj where sj.part_id=p.part_id and sj.kind='search' and sj.route='source_backed_v1'))) and length(p.norm)>=4 and p.number ~ '[0-9]'
 and rv_private.cpf_amazon_number_in(r.title,p.number)
 and ((r.result_brand is not null and rv_private.cpf_amazon_brand_ok(p.manufacturer,r.result_brand,false))
      or (lower(left(regexp_replace(ltrim(r.title),'^(genuine|oem|new)[[:space:]:-]+','','i'),length(p.manufacturer)))=lower(p.manufacturer)
          and substring(regexp_replace(ltrim(r.title),'^(genuine|oem|new)[[:space:]:-]+','','i') from length(p.manufacturer)+1 for 1) !~ '[A-Za-z0-9]'))
 and not (p.number ~* '^(DM|RM|N|SW)[0-9]' and r.title ~* '(board|thermocouple|thermistor|element|gasket|switch|burner|valve|seal)')
 and not exists(select 1 from rv_private.cpf_amazon_products a where a.market=p_market and (a.part_id=p.part_id or a.asin=r.asin))
 and (p_market<>'US' or not exists(select 1 from rv_private.cpf_amazon_legacy l where l.part_id=p.part_id or l.asin=r.asin))
 and not exists(select 1 from rv_private.cpf_amazon_jobs j where j.kind='verify' and j.market=p_market and j.asin=r.asin)
 ), ranked as (
 select g.*,row_number() over(partition by part_id order by ord,asin) choice
 from guesses g where not exists(select 1 from guesses x where x.asin=g.asin and x.part_id<>g.part_id)
 ), selected as materialized (
 select * from ranked where choice<=1 order by (part_id=p_part_id) desc,priority desc,choice limit 8
 ), new_targets as (
 insert into rv_private.cpf_amazon_targets(part_id,identity,maker,part_number,number_norm,category,query,priority)
 select distinct on(part_id) part_id,identity,manufacturer,number,norm,category,left(manufacturer||' '||number,180),priority from selected
 on conflict do nothing returning part_id
 )
 insert into rv_private.cpf_amazon_jobs(part_id,kind,asin,route,market)
 select s.part_id,'verify',s.asin,case when s.part_id=p_part_id then 'direct' else 'referenced_part' end,p_market from selected s
 where exists(select 1 from new_targets n where n.part_id=s.part_id) or exists(select 1 from rv_private.cpf_amazon_targets t where t.part_id=s.part_id)
 on conflict do nothing;
 get diagnostics added=row_count; return added;
end $function$;

-- 7. Tick: sends market + per-job query, uses add_candidates_v2 / verify_v5, per-market "already linked" skips.
CREATE OR REPLACE FUNCTION rv_private.cpf_amazon_tick()
 RETURNS text LANGUAGE plpgsql SET search_path TO ''
AS $function$
declare
  c rv_private.cpf_amazon_control%rowtype;
  a rv_private.cpf_amazon_attempts%rowtype;
  j rv_private.cpf_amazon_jobs%rowtype;
  t rv_private.cpf_amazon_targets%rowtype;
  r net._http_response%rowtype;
  doc jsonb; http integer; submitted bigint; reason text; runner text;
  is_skip boolean; is_retry boolean; refund integer; candidate_count integer;
begin
  select * into c from rv_private.cpf_amazon_control where id for update;
  update rv_private.cpf_amazon_control set last_tick=now() where id;
  if c.enabled and c.stop_reason='provider_circuit_breaker' and c.next_dispatch<=now() then
    update rv_private.cpf_amazon_control set failures=0,stop_reason=null where id returning * into c;
  end if;
  select * into a from rv_private.cpf_amazon_attempts where finished_at is null;
  if found then
    select * into r from net._http_response where id=a.id;
    if not found and a.started_at>now()-interval '100 seconds' then return 'in_flight'; end if;
    if r.status_code=200 and r.content is not null then
      begin
        doc := r.content::jsonb;
      exception when invalid_text_representation then
        doc := null;
      end;
    end if;
    select * into strict j from rv_private.cpf_amazon_jobs where id=a.job_id;
    http := coalesce((doc->>'status')::integer,r.status_code,0);
    is_skip := coalesce((doc->>'skipped')::boolean,false);
    reason := coalesce(doc->>'reason',case when doc is null then 'broker_timeout_or_error' end);
    if http=200 and reason is null and j.kind='search' and jsonb_typeof(doc->'results')='array' then
      candidate_count := rv_private.cpf_amazon_add_candidates_v2(j.part_id,doc->'results',j.market);
      reason := 'search_complete';
      doc := doc || jsonb_build_object('candidates_added',candidate_count);
    elsif http=200 and reason is null and j.kind='verify' and jsonb_typeof(doc->'product')='object' then
      reason := rv_private.cpf_amazon_verify_v5(j.part_id,j.asin,doc->'product',j.market);
    end if;
    reason := coalesce(reason,'unexpected_broker_response');
    refund := case when is_skip or (doc is not null and http in (400,401,403,410,429,500,502,503,504))
      then 1 else 0 end;
    is_retry := not is_skip and (http in (0,429,500,502,503,504)
      or (j.kind='verify' and reason='provider_retrieval_400'))
      and reason not in ('provider_auth','provider_quota','missing_provider_secret')
      and j.tries<2;
    update rv_private.cpf_amazon_attempts set finished_at=now(),status=http,outcome=reason,
      credits=1-refund,evidence=doc where id=a.id;
    update rv_private.cpf_amazon_jobs set
      state=case when is_skip or is_retry then 'pending'
        when reason in ('verified','search_complete','already_covered') then 'done' else 'rejected' end,
      tries=tries-is_skip::integer,
      not_before=case when is_retry then now()+interval '5 minutes' else not_before end
      where id=j.id;
    update rv_private.cpf_amazon_control set
      credits_committed=credits_committed-refund,
      account=case when doc->'account' is not null then doc->'account' else account end,
      failures=case when reason='account_concurrency' then failures
        when http in (0,401,403,429) or http>=500 or
             reason in ('broker_timeout_or_error','unclassified_http_error','invalid_json','unexpected_broker_response')
          then failures+1 else 0 end,
      next_dispatch=case when reason='account_concurrency' then now()+interval '20 seconds'
        when http=429 then now()+make_interval(secs=>greatest(90,least(3600,coalesce((doc->>'retry_after')::int,0))))
        when reason='account_limits_unconfirmed' then now()+interval '20 seconds'
        else next_dispatch end,
      stop_reason=case when reason in ('account_reserve','provider_auth','provider_quota',
        'missing_provider_secret','invalid_job') then reason
        when http=200 and not is_skip and (doc->'account'->>'used')::int>(doc->'account_before'->>'used')::int
          + 5 + ceil(extract(epoch from now()-a.started_at)/10)
          then 'unexpected_shared_credit_delta'
        else stop_reason end
      where id;
    select * into c from rv_private.cpf_amazon_control where id;
  end if;
  if not c.enabled or c.stop_reason is not null or c.expires_at<=now() or c.credits_committed>=c.credit_cap
    then return coalesce(c.stop_reason,'disabled_or_budget_exhausted'); end if;
  if c.failures>=4 then
    update rv_private.cpf_amazon_control set stop_reason='provider_circuit_breaker',next_dispatch=now()+interval '15 minutes' where id;
    return 'provider_circuit_breaker';
  end if;
  reason:=rv_private.cpf_efficiency_gate_v1(); if reason is not null then return reason; end if; if c.last_dispatch+c.min_interval>now() or c.next_dispatch>now() then return 'paced'; end if;
  perform rv_private.cpf_amazon_refill() where not exists (
    select 1 from rv_private.cpf_amazon_jobs where state='pending');
  select x.* into j from rv_private.cpf_amazon_jobs x
  join rv_private.cpf_amazon_targets target on target.part_id=x.part_id
  where x.state='pending' and x.not_before<=now()
    and not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=x.part_id and p.market=x.market)
  order by (x.kind='verify') desc,(target.priority + case when mod(extract(epoch from clock_timestamp())::bigint / 10,5)=0 then 0 else coalesce((select m.priority from rv_private.cpf_adaptive_maker_v1 m where m.maker=lower(target.maker) and m.updated_at>=now()-interval '20 minutes'),0) end) desc,x.id limit 1;
  if not found then
    update rv_private.cpf_amazon_jobs q set state='done'
    where state='pending' and exists(select 1 from rv_private.cpf_amazon_products p where p.part_id=q.part_id and p.market=q.market);
    if c.pilot_limit is null then perform rv_private.cpf_amazon_refill(); end if;
    return 'queue_idle';
  end if;
  select * into strict t from rv_private.cpf_amazon_targets where part_id=j.part_id;
  select decrypted_secret into runner from vault.decrypted_secrets where name='cpf_amazon_broker_v1';
  if runner is null then return 'missing_broker_secret'; end if;
  submitted := net.http_post(
    url:='https://xsbdogruzwuoyqbwegnw.supabase.co/functions/v1/cpf-amazon-broker',
    headers:=jsonb_build_object('Content-Type','application/json','x-cpf-amazon-runner',runner),
    body:=jsonb_build_object('kind',j.kind,'query',coalesce(j.query,t.query),'asin',j.asin,'reserve_floor',c.reserve_floor,
      'retry',j.tries>0,'market',case when j.market='GB' then 'uk' else 'us' end),
    timeout_milliseconds:=80000);
  insert into rv_private.cpf_amazon_attempts(id,job_id) values(submitted,j.id);
  update rv_private.cpf_amazon_jobs set state='sent',tries=tries+1 where id=j.id;
  update rv_private.cpf_amazon_control set credits_committed=credits_committed+1,last_dispatch=now() where id;
  update rv_private.cpf_efficiency_control_v1 set probe_dispatches=probe_dispatches+1 where id=1 and mode='probe'; return 'dispatched_'||j.kind;
end
$function$;

-- 8. publish_approved_v2: buyable rule aligned with cpf_amazon_stock_ok; US-only skip check; explicit market.
CREATE OR REPLACE FUNCTION rv_private.cpf_amazon_publish_approved_v2()
 RETURNS integer LANGUAGE plpgsql SET search_path TO ''
AS $function$
declare n integer;
begin
 with eligible as (
 select distinct on (p.part_id) p.part_id,r.asin,r.evidence,rv_private.cpf_amazon_norm(p.manufacturer)||':'||rv_private.cpf_amazon_norm(p.number) identity
 from rv_private.cpf_amazon_review_v2 r join rv_private.site_parts_v1 p on p.part_id=r.part_id
 where r.review_state='approved' and p.has_page and r.asin ~ '^[A-Z0-9]{10}$'
 and rv_private.cpf_amazon_stock_ok(r.evidence->>'stock',r.evidence->>'price')
 and jsonb_typeof(r.evidence->'asins')='array' and r.evidence->'asins' @> jsonb_build_array(r.asin)
 and rv_private.cpf_amazon_number_in(r.evidence->>'title',p.number)
 and not exists(select 1 from rv_private.cpf_amazon_legacy l where l.part_id=p.part_id or l.asin=r.asin)
 and not exists(select 1 from rv_private.cpf_amazon_products a where a.market='US' and (a.part_id=p.part_id or a.asin=r.asin))
 order by p.part_id,r.updated_at desc,r.asin
 ), inserted as (
 insert into rv_private.cpf_amazon_products(part_id,identity,market,asin,evidence)
 select part_id,identity,'US',asin,evidence||jsonb_build_object('match_type','approved_aftermarket','verification_version',2) from eligible
 on conflict do nothing returning part_id,asin
 )
 update rv_private.cpf_amazon_review_v2 r set review_state='published',updated_at=now()
 from inserted i where r.part_id=i.part_id and r.asin=i.asin;
 get diagnostics n=row_count; return n;
end $function$;

-- 9. Every new US product queues a UK (amazon.co.uk) check of the same ASIN (Boat lesson 6).
create or replace function rv_private.cpf_amazon_queue_gb_check_v1()
 returns trigger language plpgsql set search_path to '' as $$
begin
  if new.market='US'
     and not exists(select 1 from rv_private.cpf_amazon_products g where g.market='GB' and g.part_id=new.part_id)
     and exists(select 1 from rv_private.cpf_amazon_targets t where t.part_id=new.part_id) then
    insert into rv_private.cpf_amazon_jobs(part_id,kind,asin,route,market)
    values(new.part_id,'verify',new.asin,'uk_recheck','GB') on conflict do nothing;
  end if;
  return null;
end $$;
drop trigger if exists cpf_amazon_queue_gb_check on rv_private.cpf_amazon_products;
create trigger cpf_amazon_queue_gb_check after insert on rv_private.cpf_amazon_products
  for each row execute function rv_private.cpf_amazon_queue_gb_check_v1();
