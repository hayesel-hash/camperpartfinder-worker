-- Purpose: saved definitions (as live on 10 Dec 2026 16:30 UTC) of every Camper Amazon function
-- replaced by 20261210_01_market_aware_pipeline.sql. Running this file restores them.
-- Rollback for 01: run 01's ROLLBACK block, then this file.

CREATE OR REPLACE FUNCTION rv_private.cpf_amazon_tick()
 RETURNS text
 LANGUAGE plpgsql
 SET search_path TO ''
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
      candidate_count := rv_private.cpf_amazon_add_candidates(j.part_id,doc->'results');
      reason := 'search_complete';
      doc := doc || jsonb_build_object('candidates_added',candidate_count);
    elsif http=200 and reason is null and j.kind='verify' and jsonb_typeof(doc->'product')='object' then
      reason := rv_private.cpf_amazon_verify(j.part_id,j.asin,doc->'product');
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
    and not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=x.part_id)
  order by (x.kind='verify') desc,(target.priority + case when mod(extract(epoch from clock_timestamp())::bigint / 10,5)=0 then 0 else coalesce((select m.priority from rv_private.cpf_adaptive_maker_v1 m where m.maker=lower(target.maker) and m.updated_at>=now()-interval '20 minutes'),0) end) desc,x.id limit 1;
  if not found then
    update rv_private.cpf_amazon_jobs q set state='done'
    where state='pending' and exists(select 1 from rv_private.cpf_amazon_products p where p.part_id=q.part_id);
    if c.pilot_limit is null then perform rv_private.cpf_amazon_refill(); end if;
    return 'queue_idle';
  end if;
  select * into strict t from rv_private.cpf_amazon_targets where part_id=j.part_id;
  select decrypted_secret into runner from vault.decrypted_secrets where name='cpf_amazon_broker_v1';
  if runner is null then return 'missing_broker_secret'; end if;
  submitted := net.http_post(
    url:='https://xsbdogruzwuoyqbwegnw.supabase.co/functions/v1/cpf-amazon-broker',
    headers:=jsonb_build_object('Content-Type','application/json','x-cpf-amazon-runner',runner),
    body:=jsonb_build_object('kind',j.kind,'query',t.query,'asin',j.asin,'reserve_floor',c.reserve_floor,'retry',j.tries>0),
    timeout_milliseconds:=80000);
  insert into rv_private.cpf_amazon_attempts(id,job_id) values(submitted,j.id);
  update rv_private.cpf_amazon_jobs set state='sent',tries=tries+1 where id=j.id;
  update rv_private.cpf_amazon_control set credits_committed=credits_committed+1,last_dispatch=now() where id;
  update rv_private.cpf_efficiency_control_v1 set probe_dispatches=probe_dispatches+1 where id=1 and mode='probe'; return 'dispatched_'||j.kind;
end
$function$;

CREATE OR REPLACE FUNCTION rv_private.cpf_amazon_publish_approved_v2()
 RETURNS integer
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare n integer;
begin
 with eligible as (
 select distinct on (p.part_id) p.part_id,r.asin,r.evidence,rv_private.cpf_amazon_norm(p.manufacturer)||':'||rv_private.cpf_amazon_norm(p.number) identity
 from rv_private.cpf_amazon_review_v2 r join rv_private.site_parts_v1 p on p.part_id=r.part_id
 where r.review_state='approved' and p.has_page and r.asin ~ '^[A-Z0-9]{10}$'
 and r.evidence->>'price' ~ '[0-9]'
 and r.evidence->>'stock' ~* '^([[:space:]]*in stock|[[:space:]]*only [0-9]+ left in stock)([^a-z]|$)'
 and r.evidence->>'stock' !~* '(unavailable|out of stock|usually ships|pre-order)'
 and jsonb_typeof(r.evidence->'asins')='array' and r.evidence->'asins' @> jsonb_build_array(r.asin)
 and rv_private.cpf_amazon_number_in(r.evidence->>'title',p.number)
 and not exists(select 1 from rv_private.cpf_amazon_legacy l where l.part_id=p.part_id or l.asin=r.asin)
 and not exists(select 1 from rv_private.cpf_amazon_products a where a.part_id=p.part_id or a.asin=r.asin)
 order by p.part_id,r.updated_at desc,r.asin
 ), inserted as (
 insert into rv_private.cpf_amazon_products(part_id,identity,asin,evidence)
 select part_id,identity,asin,evidence||jsonb_build_object('match_type','approved_aftermarket','verification_version',2) from eligible
 on conflict do nothing returning part_id,asin
 )
 update rv_private.cpf_amazon_review_v2 r set review_state='published',updated_at=now()
 from inserted i where r.part_id=i.part_id and r.asin=i.asin;
 get diagnostics n=row_count; return n;
end $function$;

CREATE OR REPLACE FUNCTION rv_private.cpf_title_brand_ok_v1(title text, maker text, num text)
 RETURNS text
 LANGUAGE plpgsql
 IMMUTABLE
 SET search_path TO ''
AS $function$
declare t text := coalesce(title,''); tw text[]; mw text[]; k int; want_n text := rv_private.cpf_amazon_norm(coalesce(num,''));
begin
  if t ~* '(compatible|replaces|replacement for|\mfits?\M|for use with|designed for)' then return 'no:compat_listing'; end if;
  tw := rv_private.cpf_words_v1(regexp_replace(t,'^\s*(genuine|oem|new)\M[\s:-]*','','i'));
  mw := rv_private.cpf_words_v1(maker);
  if cardinality(mw)=0 or cardinality(tw)<cardinality(mw) then return 'no:brand_mismatch'; end if;
  for k in 1..cardinality(mw) loop if rv_private.cpf_amazon_norm(tw[k])<>rv_private.cpf_amazon_norm(mw[k]) then return 'no:brand_mismatch'; end if; end loop;
  if t ~* '(oem\s*#|\moe\s*#|\moem\s*(no|number|part)\M|part\s*(number|no)\s*[:#]|\mp/n\M|part\s*#)' then return 'no:title_cross_reference_marker'; end if;
  if want_n<>'' and exists(select 1 from unnest(tw[cardinality(mw)+1:cardinality(mw)+3]) w where rv_private.cpf_amazon_norm(w)=want_n) then return 'ok:title_brand_then_number'; end if;
  if exists(select 1 from unnest(tw[cardinality(mw)+1:cardinality(tw)]) w
            where rv_private.cpf_amazon_norm(w)<>want_n and length(rv_private.cpf_amazon_norm(w))>=5 and length(regexp_replace(w,'[^0-9]','','g'))>=3) then return 'no:title_lists_other_part_numbers'; end if;
  return 'ok:title_starts_with_brand';
end $function$;

-- Not replaced (left live and unchanged, superseded by *_v2 / *_v5 below):
--   rv_private.cpf_amazon_add_candidates(uuid, jsonb)
--   rv_private.cpf_amazon_verify(uuid, text, jsonb)
