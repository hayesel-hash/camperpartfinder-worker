create table rv_private.cpf_amazon_control (
  id boolean primary key default true check (id),
  enabled boolean not null default false,
  pilot_limit integer check (pilot_limit between 50 and 100),
  credit_cap integer not null default 60000 check (credit_cap between 1 and 60000),
  credits_committed integer not null default 0 check (credits_committed >= 0),
  reserve_floor integer not null default 140000 check (reserve_floor >= 40000),
  expires_at timestamptz not null default '2027-01-02 00:00:00+00',
  min_interval interval not null default interval '20 seconds' check (min_interval >= interval '10 seconds'),
  last_dispatch timestamptz,
  last_tick timestamptz,
  next_dispatch timestamptz,
  failures integer not null default 0,
  account jsonb,
  stop_reason text
);
insert into rv_private.cpf_amazon_control(id) values (true);

create table rv_private.cpf_amazon_brand_alias (
  manufacturer text not null,
  alias text not null,
  primary key (manufacturer, alias)
);

create table rv_private.cpf_amazon_targets (
  part_id uuid primary key,
  identity text not null unique,
  maker text not null,
  part_number text not null,
  number_norm text not null,
  category text,
  query text not null,
  priority numeric not null
);
create index cpf_amazon_targets_number on rv_private.cpf_amazon_targets (number_norm);

create table rv_private.cpf_amazon_products (
  part_id uuid not null,
  identity text not null,
  market text not null default 'US' check (market = 'US'),
  asin text not null check (asin ~ '^[A-Z0-9]{10}$'),
  verified_at timestamptz not null default now(),
  evidence jsonb not null,
  primary key (market, part_id),
  unique (market, identity),
  unique (market, asin)
);

create table rv_private.cpf_amazon_jobs (
  id bigint generated always as identity primary key,
  part_id uuid not null references rv_private.cpf_amazon_targets,
  kind text not null check (kind in ('search','verify')),
  asin text,
  state text not null default 'pending' check (state in ('pending','sent','done','rejected')),
  not_before timestamptz not null default now(),
  tries integer not null default 0,
  route text,
  check ((kind='search' and asin is null) or
    (kind='verify' and asin is not null and asin ~ '^[A-Z0-9]{10}$'))
);
create unique index cpf_amazon_one_search on rv_private.cpf_amazon_jobs(part_id) where kind='search';
create unique index cpf_amazon_one_asin on rv_private.cpf_amazon_jobs(asin) where kind='verify';
create index cpf_amazon_pending on rv_private.cpf_amazon_jobs(kind,not_before) where state='pending';

create table rv_private.cpf_amazon_attempts (
  id bigint primary key,
  job_id bigint not null references rv_private.cpf_amazon_jobs,
  started_at timestamptz not null default now(),
  finished_at timestamptz,
  status integer,
  outcome text,
  credits integer not null default 1 check (credits in (0,1)),
  evidence jsonb
);
create unique index cpf_amazon_one_inflight on rv_private.cpf_amazon_attempts ((true))
  where finished_at is null;

alter table rv_private.cpf_amazon_control enable row level security;
alter table rv_private.cpf_amazon_brand_alias enable row level security;
alter table rv_private.cpf_amazon_targets enable row level security;
alter table rv_private.cpf_amazon_jobs enable row level security;
alter table rv_private.cpf_amazon_attempts enable row level security;
alter table rv_private.cpf_amazon_products enable row level security;

create function rv_private.cpf_amazon_norm(v text) returns text
language sql immutable strict set search_path='' as $$
  select regexp_replace(lower(v),'[^a-z0-9]','','g')
$$;

create function rv_private.cpf_amazon_number_in(title text, part_number text) returns boolean
language sql immutable strict set search_path='' as $$
  select lower(title) ~ ('(^|[^a-z0-9])(' ||
    rv_private.cpf_amazon_norm(part_number) || '|' ||
    regexp_replace(trim(both ' ' from regexp_replace(lower(part_number),'[^a-z0-9]+',' ','g')),
      ' +','[ ./_-]*','g') || ')([^a-z0-9]|$)')
$$;

create function rv_private.cpf_amazon_brand_ok(maker text, actual text, in_title boolean)
returns boolean language sql stable strict set search_path='' as $$
  select exists (
    select 1 from (
      select maker as label
      union
      select alias from rv_private.cpf_amazon_brand_alias a
      where a.manufacturer=rv_private.cpf_amazon_norm(maker)
    ) a where case when in_title then rv_private.cpf_amazon_number_in(actual,a.label)
      else rv_private.cpf_amazon_norm(actual)=rv_private.cpf_amazon_norm(a.label) end
  )
$$;

create function rv_private.cpf_amazon_refill()
returns integer language plpgsql set search_path='' as $$
declare target_limit integer; added integer;
begin
  select coalesce(pilot_limit,800) into target_limit from rv_private.cpf_amazon_control where id;
  if (select count(*) from rv_private.cpf_amazon_jobs where kind='search'
      and state in ('pending','sent')) >= 100 then return 0; end if;
  if (select pilot_limit is not null from rv_private.cpf_amazon_control where id) then
    target_limit := target_limit - (select count(*) from rv_private.cpf_amazon_targets);
  end if;
  if target_limit <= 0 then return 0; end if;
  with candidates as (
    select p.part_id,p.manufacturer,p.number,p.category,p.name,p.brand_slug,
      rv_private.cpf_amazon_norm(p.manufacturer) || ':' || rv_private.cpf_amazon_norm(p.number) as identity,
      rv_private.cpf_amazon_norm(p.number) as number_norm,
      coalesce((select least(80,sum(s.n)*15) from rv_private.site_searches_daily_v1 s
        where s.day >= current_date-30 and s.q_norm=rv_private.cpf_amazon_norm(p.number)),0)
      + case when p.category in ('heating','water','sanitation','refrigeration') then 75
        when coalesce(p.name,'') ~* '(awning|fan|bearing|seal|hub|converter|levell?|stabili)' then 45
        when p.category='running_gear' then 20 else 15 end
      + case when p.brand_slug in ('dometic','suburban','atwood','norcold','lippert','thetford',
        'shurflo','fiamma','truma','dexter','camco','maxxair','whale','hwh','progressive-dynamics',
        'coleman-mach','al-ko','knott','thule') then 25 else 0 end
      + least(coalesce(p.public_verified,0),5)*3
      + case when p.number ~ '[a-zA-Z]' then 8 else 0 end
      + case when p.named then 5 else 0 end as score
    from rv_private.site_pages_v1 p
    where length(rv_private.cpf_amazon_norm(p.manufacturer))>=3
      and p.number ~ '^[A-Za-z0-9][A-Za-z0-9 ./_-]{3,31}$' and p.number ~ '[0-9]'
      and length(rv_private.cpf_amazon_norm(p.number))>=4
      and not exists (select 1 from rv_private.cpf_amazon_targets t where t.part_id=p.part_id
        or t.identity=rv_private.cpf_amazon_norm(p.manufacturer)||':'||rv_private.cpf_amazon_norm(p.number))
      and not exists (select 1 from rv_private.site_listings_v1 l
        where l.part_id=p.part_id and l.store like 'amazon%')
  ), canonical as (
    select distinct on(identity) * from candidates order by identity,score desc,part_id
  ), ranked as (
    select *,row_number() over (partition by category order by score desc,part_id) as category_rank,
      row_number() over (partition by brand_slug order by score desc,part_id) as maker_rank from canonical
  ), inserted as (
    insert into rv_private.cpf_amazon_targets(part_id,identity,maker,part_number,number_norm,category,query,priority)
    select part_id,identity,manufacturer,number,number_norm,category,left(manufacturer || ' RV ' || number,180),score
    from ranked order by score - least(category_rank/4,35) - least(maker_rank/3,28) desc,part_id
    limit target_limit on conflict do nothing returning part_id
  )
  insert into rv_private.cpf_amazon_jobs(part_id,kind)
  select part_id,'search' from inserted on conflict do nothing;
  get diagnostics added = row_count;
  return added;
end
$$;

create function rv_private.cpf_amazon_add_candidates(p_part_id uuid, p_results jsonb)
returns integer language plpgsql set search_path='' as $$
declare added integer;
begin
  with results as (
    select j->>'asin' asin,j->>'title' title,ord
    from jsonb_array_elements(p_results) with ordinality as x(j,ord)
    where j->>'asin' ~ '^[A-Z0-9]{10}$'
      and coalesce(j->>'title','') !~* '(compatible with|replacement for|replaces|fits for|for use with|designed for)'
  ), guesses as (
    select distinct r.asin,r.title,r.ord,t.part_id,t.priority
    from results r cross join lateral (
      select p_part_id as part_id
      union
      select t.part_id
      from regexp_split_to_table(r.title,'[^a-zA-Z0-9_./-]+') tok
      join rv_private.cpf_amazon_targets t on t.number_norm=rv_private.cpf_amazon_norm(tok)
    ) g
    join rv_private.cpf_amazon_targets t on t.part_id=g.part_id
    where rv_private.cpf_amazon_number_in(r.title,t.part_number)
      and rv_private.cpf_amazon_brand_ok(t.maker,r.title,true)
      and not exists (select 1 from rv_private.cpf_amazon_products p
        where p.part_id=t.part_id or p.asin=r.asin)
  ), candidates as (
    select g.*, row_number() over (partition by part_id order by ord,asin) choice
    from guesses g where not exists (
      select 1 from guesses other where other.asin=g.asin and other.part_id<>g.part_id)
  )
  insert into rv_private.cpf_amazon_jobs(part_id,kind,asin,route)
  select part_id,'verify',asin,case when part_id=p_part_id then 'direct' else 'referenced_part' end
  from candidates where choice<=2
    and not exists(select 1 from rv_private.cpf_amazon_jobs j where j.kind='verify' and j.asin=candidates.asin)
  order by (part_id=p_part_id) desc,priority desc,choice
  limit 8 on conflict do nothing;
  get diagnostics added = row_count;
  return added;
end
$$;

create function rv_private.cpf_amazon_verify(p_part_id uuid, p_asin text, doc jsonb)
returns text language plpgsql set search_path='' as $$
declare t rv_private.cpf_amazon_targets%rowtype;
  title text := doc->>'title'; stock text := doc->>'stock'; n integer; b integer;
begin
  select * into strict t from rv_private.cpf_amazon_targets where part_id=p_part_id;
  if jsonb_array_length(doc->'asins')=0 or exists (
      select 1 from jsonb_array_elements_text(doc->'asins') a where upper(a)<>p_asin)
    then return 'asin_mismatch'; end if;
  if coalesce(title,'')='' or title ~* '(compatible with|replacement for|replaces|fits for|for use with|designed for)'
    then return 'ambiguous_product'; end if;
  select count(*) into b from jsonb_array_elements_text(doc->'brand') v
    where rv_private.cpf_amazon_brand_ok(t.maker,v,false);
  if (jsonb_array_length(doc->'brand')>0 and (b=0 or exists (
        select 1 from jsonb_array_elements_text(doc->'brand') v
        where not rv_private.cpf_amazon_brand_ok(t.maker,v,false)))) or
      (coalesce(doc->>'manufacturer','')<>'' and
        not rv_private.cpf_amazon_brand_ok(t.maker,doc->>'manufacturer',false)) or
      (b=0 and coalesce(doc->>'manufacturer','')='')
    then return 'manufacturer_mismatch'; end if;
  select count(*) into n from jsonb_array_elements_text(doc->'numbers') v;
  if exists (select 1 from jsonb_array_elements_text(doc->'numbers') v
      where rv_private.cpf_amazon_norm(v)<>t.number_norm) or
      (n=0 and not (rv_private.cpf_amazon_number_in(title,t.part_number)
                     and rv_private.cpf_amazon_brand_ok(t.maker,title,true)))
    then return 'number_mismatch'; end if;
  if coalesce(stock,'') !~* '^([[:space:]]*in stock|[[:space:]]*only [0-9]+ left in stock)([^a-z]|$)' or
      stock ~* '(unavailable|out of stock|usually ships|pre-order)' or
      coalesce(doc->>'price','') !~ '[0-9]'
    then return 'stock_unconfirmed'; end if;
  insert into rv_private.cpf_amazon_products(part_id,identity,asin,evidence)
  values (p_part_id,t.identity,p_asin,doc) on conflict do nothing;
  if found then return 'verified'; end if;
  return 'already_covered';
end
$$;

create function rv_private.cpf_amazon_tick()
returns text language plpgsql set search_path='' as $$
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
    is_retry := not is_skip and (http in (0,429,500,502,503,504))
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
      account=case when doc->'account'->>'status'='200' then doc->'account' else account end,
      failures=case when reason='account_concurrency' then failures
        when http in (0,401,403,429) or http>=500 or
             reason in ('broker_timeout_or_error','unclassified_http_error','invalid_json','unexpected_broker_response')
          then failures+1 else 0 end,
      next_dispatch=case when reason='account_concurrency' then now()+interval '20 seconds'
        when http=429 then now()+make_interval(secs=>greatest(90,least(3600,coalesce((doc->>'retry_after')::int,0))))
        else next_dispatch end,
      stop_reason=case when reason in ('account_reserve','provider_auth','provider_quota',
        'missing_provider_secret','account_limits_unconfirmed','invalid_job') then reason
        when http=200 and not is_skip and (doc->'account'->>'used')::int>(doc->'account_before'->>'used')::int+6
          then 'unexpected_shared_credit_delta'
        else stop_reason end
      where id;
    select * into c from rv_private.cpf_amazon_control where id;
  end if;
  if not c.enabled or c.stop_reason is not null or c.expires_at<=now() or c.credits_committed>=c.credit_cap
    then return coalesce(c.stop_reason,'disabled_or_budget_exhausted'); end if;
  if c.failures>=4 then
    update rv_private.cpf_amazon_control set enabled=false,stop_reason='provider_circuit_breaker' where id;
    return 'provider_circuit_breaker';
  end if;
  if c.last_dispatch+c.min_interval>now() or c.next_dispatch>now() then return 'paced'; end if;
  perform rv_private.cpf_amazon_refill() where not exists (
    select 1 from rv_private.cpf_amazon_jobs where state='pending');
  select x.* into j from rv_private.cpf_amazon_jobs x
  join rv_private.cpf_amazon_targets target on target.part_id=x.part_id
  where x.state='pending' and x.not_before<=now()
    and not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=x.part_id)
  order by (x.kind='verify') desc,target.priority desc,x.id limit 1;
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
    body:=jsonb_build_object('kind',j.kind,'query',t.query,'asin',j.asin,'reserve_floor',c.reserve_floor),
    timeout_milliseconds:=80000);
  insert into rv_private.cpf_amazon_attempts(id,job_id) values(submitted,j.id);
  update rv_private.cpf_amazon_jobs set state='sent',tries=tries+1 where id=j.id;
  update rv_private.cpf_amazon_control set credits_committed=credits_committed+1,last_dispatch=now() where id;
  return 'dispatched_'||j.kind;
end
$$;

create view rv_private.cpf_amazon_report with (security_invoker=true) as
select c.enabled,c.stop_reason,c.last_tick,c.last_dispatch,c.account,c.pilot_limit,
  c.credit_cap,c.credits_committed,c.credit_cap-c.credits_committed credits_available,c.expires_at,
  (select count(*) from rv_private.site_pages_v1) public_pages,
  (select count(*) from rv_private.cpf_amazon_products) verified_links,
  (select count(*) from rv_private.cpf_amazon_products where verified_at>=now()-interval '30 minutes') links_30m,
  (select count(*) from rv_private.cpf_amazon_products where verified_at>=now()-interval '1 hour') links_1h,
  (select count(*) from rv_private.cpf_amazon_products where verified_at>=now()-interval '24 hours') links_24h,
  (select count(*) from rv_private.cpf_amazon_products where verified_at>=now()-interval '7 days') links_7d,
  (select count(*) from rv_private.cpf_amazon_jobs where state='pending' and kind='search') pending_search,
  (select count(*) from rv_private.cpf_amazon_jobs where state='pending' and kind='verify') pending_verify,
  (select count(*) from rv_private.cpf_amazon_attempts where finished_at is null) in_flight
from rv_private.cpf_amazon_control c where id;

create view rv_private.cpf_amazon_yield with (security_invoker=true) as
select t.maker,t.category,j.kind,a.outcome,a.status,count(*) attempts,sum(a.credits) committed,
  count(*) filter(where a.outcome='verified') verified,
  count(*) filter(where a.started_at>now()-interval '30 minutes') attempts_30m
from rv_private.cpf_amazon_attempts a join rv_private.cpf_amazon_jobs j on j.id=a.job_id
join rv_private.cpf_amazon_targets t on t.part_id=j.part_id
group by t.maker,t.category,j.kind,a.outcome,a.status;

revoke execute on function rv_private.cpf_amazon_tick(),rv_private.cpf_amazon_refill(),
  rv_private.cpf_amazon_add_candidates(uuid,jsonb),rv_private.cpf_amazon_verify(uuid,text,jsonb)
  from public,anon,authenticated;
;