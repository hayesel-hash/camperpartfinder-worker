create table rv_private.cpf_amazon_legacy(
  part_id uuid primary key,
  asin text not null unique check (asin ~ '^[A-Z0-9]{10}$')
);
alter table rv_private.cpf_amazon_legacy enable row level security;
-- Exact Amazon links previously maintained in the website template.
insert into rv_private.cpf_amazon_legacy values
  ('ccd1a46e-84c2-4a1b-9912-70ea2544765a','B0043G8J4Q'),
  ('07e6b351-90cf-4c5c-9e37-32ab4ff368c5','B019COT1HC'),
  ('0086cec7-1330-4f0d-a02e-0c0a08f613e3','B077YR29HL'),
  ('080ca89e-6598-42f5-b261-0ede62da5766','B008KWORZE'),
  ('2f9bc9eb-c231-4c2d-bfe5-51fb3560e24a','B07KXKC45V');

create or replace function rv_private.cpf_amazon_add_candidates(p_part_id uuid, p_results jsonb)
returns integer language plpgsql set search_path='' as $$
declare added integer;
begin
  with results as (
    select j->>'asin' asin,j->>'title' title,ord
    from jsonb_array_elements(p_results) with ordinality as x(j,ord)
    where j->>'asin' ~ '^[A-Z0-9]{10}$'
      and coalesce(j->>'title','') !~* '(compatible with|replacement for|replaces|fits? for|fits [[:alnum:]]|for use with|designed for)'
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
      and not exists (select 1 from rv_private.cpf_amazon_legacy l where l.asin=r.asin or l.part_id=t.part_id)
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

create or replace function rv_private.cpf_amazon_verify(p_part_id uuid, p_asin text, doc jsonb)
returns text language plpgsql set search_path='' as $$
declare t rv_private.cpf_amazon_targets%rowtype;
  title text := doc->>'title'; stock text := doc->>'stock'; n integer; b integer;
begin
  select * into strict t from rv_private.cpf_amazon_targets where part_id=p_part_id;
  if jsonb_array_length(doc->'asins')=0 or exists (
      select 1 from jsonb_array_elements_text(doc->'asins') a where upper(a)<>p_asin)
    then return 'asin_mismatch'; end if;
  if coalesce(title,'')='' or title ~* '(compatible with|replacement for|replaces|fits? for|fits [[:alnum:]]|for use with|designed for)'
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


create or replace function rv_private.cpf_listings_json_v1(p_part_id uuid)
returns jsonb language sql stable security definer set search_path='' as $$
  select coalesce(jsonb_agg(x.listing order by x.rank,x.store),'[]'::jsonb)
  from (
    select 1 as rank,'amazon-us' as store,jsonb_build_object(
      'store','amazon-us','seller','Amazon US','host','www.amazon.com',
      'market','US','asin',a.asin,'checked_at',a.verified_at) listing
    from rv_private.cpf_amazon_products a where a.part_id=p_part_id
    union all
    select 1,'amazon-us',jsonb_build_object('store','amazon-us','seller','Amazon US',
      'host','www.amazon.com','market','US','asin',l.asin)
    from rv_private.cpf_amazon_legacy l where l.part_id=p_part_id
      and not exists (select 1 from rv_private.cpf_amazon_products a where a.part_id=p_part_id)
    union all
    select case when l.store like 'ebay-%' then 2 else 3 end,l.store,
      jsonb_build_object('store',l.store,'seller',l.seller,'title',l.title,
        'host',substring(l.url from '^https://([^/:]+)'),'marketplace',l.store like 'ebay-%',
        'price',l.price,'currency',l.currency,'condition',l.condition,'image_url',l.image_url,
        'checked_at',case when l.store like 'ebay-%' then l.fetched_at end)
    from rv_private.site_listings_v1 l where l.part_id=p_part_id
  ) x
$$;

create view rv_private.cpf_amazon_coverage with (security_invoker=true) as
with offers as (
  select part_id,true amazon,false ebay,false image from rv_private.cpf_amazon_products
  union all select part_id,true,false,false from rv_private.cpf_amazon_legacy
  union all select part_id,store like 'amazon%',store like 'ebay-%',image_url ~ '^https://'
    from rv_private.site_listings_v1
), parts as (
  select part_id,bool_or(amazon) amazon,bool_or(ebay) ebay,bool_or(image) image from offers group by part_id
)
select count(*) published_pages,count(*) filter(where o.amazon) amazon_pages,
  count(*) filter(where o.amazon or o.ebay) amazon_or_ebay_pages,count(*) filter(where o.image) image_pages,
  round(100.0*count(*) filter(where o.amazon)/nullif(count(*),0),3) amazon_percent,
  round(100.0*count(*) filter(where o.amazon or o.ebay)/nullif(count(*),0),3) amazon_or_ebay_percent,
  round(100.0*count(*) filter(where o.image)/nullif(count(*),0),3) image_percent
from rv_private.site_pages_v1 p left join parts o using(part_id);

create view rv_private.cpf_amazon_efficiency with (security_invoker=true) as
with observations as (
  select j.kind,a.status,a.outcome,a.credits,a.finished_at,
    coalesce((a.evidence->>'skipped')::boolean,false) skipped,
    coalesce((a.evidence->>'candidates_added')::integer,0) candidates,a.started_at
  from rv_private.cpf_amazon_attempts a join rv_private.cpf_amazon_jobs j on j.id=a.job_id
), windows(span,label,minutes) as (
  values ('30 minutes'::interval,'30m',30),('1 hour'::interval,'1h',60),
    ('24 hours'::interval,'24h',1440),('7 days'::interval,'7d',10080)
)
select w.label,count(o.started_at) filter(where not o.skipped) requests,
  count(*) filter(where not o.skipped and o.kind='search') search_requests,
  count(*) filter(where not o.skipped and o.kind='verify') detail_requests,
  count(*) filter(where o.outcome='verified') newly_covered,
  round(count(o.started_at) filter(where not o.skipped)::numeric/w.minutes,3) requests_per_minute,
  round(count(o.started_at) filter(where not o.skipped)::numeric/nullif(count(*) filter(where o.outcome='verified'),0),2) requests_per_new_part,
  round(sum(o.credits)::numeric/nullif(count(*) filter(where o.outcome='verified'),0),2) credits_per_new_part,
  round(100.0*count(*) filter(where o.candidates>0)/nullif(count(*) filter(where o.outcome='search_complete'),0),2) search_conversion_percent,
  round(100.0*count(*) filter(where o.kind='verify' and o.status=200 and not o.skipped)/nullif(count(*) filter(where o.kind='verify' and not o.skipped and o.finished_at is not null),0),2) detail_success_percent,
  round(100.0*count(*) filter(where o.outcome='verified')/nullif(count(*) filter(where o.kind='verify' and o.status=200 and not o.skipped),0),2) verification_pass_percent
from windows w left join observations o on o.started_at>=now()-w.span
group by w.label,w.minutes;
;