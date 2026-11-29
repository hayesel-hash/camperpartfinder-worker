-- CamperPartFinder public serving layer v1 (28 Nov 2026, ClaudeL).
--
-- Additive only: new rv_private tables/functions, new public RPCs, one cron job. Nothing existing is altered.
-- The website (camperpartfinder.com, website/ in this repository) reads the database ONLY through the public
-- cpf_*_v1 RPCs below. Each RPC is SECURITY DEFINER with an empty search_path and requires the page token held
-- in the Vercel environment variable CPF_PAGES_TOKEN (its SHA-256 is stored in rv_private.site_policy_v1).
-- The publishable key alone therefore cannot read anything. rv_private stays unreachable for anon/authenticated.
--
-- What is served: published, non-synthetic parts and their relationship_claims in state 'verified' (and, if any
-- exist, 'seller_stated', always labelled as such). Evidence is reduced to publisher, public source URL, page,
-- printed statement and the stated restrictions. No ingestion tables, no unpublished candidates, no hashes of
-- private copies, no Drive links.
--
-- Publication policy (rv_private.site_policy_v1, editable without a deploy):
--   * a part gets a page when it has >= min_verified_alternatives verified relationships with a public source;
--   * a page is indexable unless it is thin: no real name on the part or on any alternative AND fewer than
--     index_min_alternatives_unnamed alternatives. Thin pages render noindex,follow and stay out of sitemaps.
--   * factory placeholder names ("X 123 (as named in Y's cross-reference)", "... (as listed in Y's interchange)",
--     "Superseded part ...") are never shown.
--
-- Rollback: select cron.unschedule('cpf-site-refresh-v1'); then drop the public.cpf_*_v1 functions and the
-- rv_private.site_*_v1 / cpf_*_v1 objects created here. No existing data is touched.


-- 1. Policy ------------------------------------------------------------------------------------------------
create table if not exists rv_private.site_policy_v1 (
  id boolean primary key default true check (id),
  pages_token_sha256 text,
  ip_salt text not null default replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', ''),
  min_verified_alternatives int not null default 1 check (min_verified_alternatives >= 1),
  index_min_alternatives_unnamed int not null default 3 check (index_min_alternatives_unnamed >= 1),
  -- third_party_compatibility = the seller-stated tier (state 'seller_stated'): shown, labelled, never counted
  -- towards publication, which needs a verified relationship.
  allowed_kinds text[] not null default array['replacement', 'supersession', 'aftermarket_replacement',
    'conversion_kit_replacement', 'standard_designation_equivalent', 'third_party_compatibility'],
  nonpublic_source_hosts text[] not null default array['drive.google.com', 'docs.google.com'],
  search_per_hour int not null default 240,
  page_per_hour int not null default 900,
  bot_multiplier int not null default 25,
  updated_at timestamptz not null default now()
);
alter table rv_private.site_policy_v1 enable row level security;
insert into rv_private.site_policy_v1 (id) values (true) on conflict (id) do nothing;

-- 2. Helpers -----------------------------------------------------------------------------------------------
create or replace function rv_private.cpf_slug_v1(p text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select trim(both '-' from regexp_replace(
    lower(translate(replace(replace(coalesce(p, ''), '''', ''), '’', ''),
      'ÄÖÜäöüÉÈÊËéèêëÀÁÂàáâÇçÑñØøÅåÍíÓóÚú', 'AOUaouEEEEeeeeAAAaaaCcNnOoAaIiOoUu')),
    '[^a-z0-9]+', '-', 'g'))
$$;

-- Part-number normal form for search: letters and digits only, upper case. Letters are significant
-- (Peterson B835 is not 835), punctuation and spacing are not (25.2069.99.0600 = 25 2069 99 0600).
create or replace function rv_private.cpf_norm_v1(p text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select upper(regexp_replace(coalesce(p, ''), '[^A-Za-z0-9]', '', 'g'))
$$;

-- A name worth showing, or null. Factory placeholders and "brand + number" restatements are not names.
create or replace function rv_private.cpf_clean_name_v1(p_name text, p_number text, p_brand text) returns text
language sql immutable parallel safe set search_path = '' as $$
  with x as (
    select btrim(coalesce(p_name, '')) raw,
           lower(regexp_replace(coalesce(p_name, ''), '[^A-Za-z0-9]', '', 'g')) n,
           lower(regexp_replace(coalesce(p_number, ''), '[^A-Za-z0-9]', '', 'g')) num,
           lower(regexp_replace(coalesce(p_brand, ''), '[^A-Za-z0-9]', '', 'g')) b)
  select case
    when raw = '' then null
    when raw ~* '\(as (named|listed) in [^)]*\)\s*$' then null
    when raw ~* '^superseded part' then null
    when (case when b = '' then (case when num = '' then n else replace(n, num, '') end)
               else replace(case when num = '' then n else replace(n, num, '') end, b, '') end)
         ~ '^(part|partno|partnumber|pn|item|sku|ref|reference)?$' then null
    else raw end
  from x
$$;

-- 3. Materialised serving tables (rebuilt by rv_private.cpf_refresh_site_v1) ------------------------------
create table if not exists rv_private.site_parts_v1 (
  part_id uuid primary key,
  manufacturer text not null,
  number text not null,
  brand_slug text not null,
  number_slug text not null,
  norm text not null,
  name text,
  category text,
  identity_publisher text,
  identity_url text,
  identity_pdf_page int,
  identity_printed_page text,
  has_page boolean not null default false
);
create index if not exists site_parts_v1_norm on rv_private.site_parts_v1 (norm text_pattern_ops);
create index if not exists site_parts_v1_slugs on rv_private.site_parts_v1 (brand_slug, number_slug);
alter table rv_private.site_parts_v1 enable row level security;

create table if not exists rv_private.site_links_v1 (
  page_part_id uuid not null,
  other_part_id uuid not null,
  claim_id uuid not null,
  kind text not null,
  direction text not null check (direction in ('replaced_by', 'replaces', 'equivalent')),
  trust text not null check (trust in ('verified', 'seller_stated')),
  tier text,
  publisher text,
  source_url text,
  source_public boolean not null,
  pdf_page int,
  printed_page text,
  statement text,
  interchange text,
  column_header text,
  conditions text,
  note text,
  scope text,
  market text,
  designation text,
  publisher_caveat text,
  verified_at timestamptz,
  primary key (page_part_id, claim_id)
);
create index if not exists site_links_v1_other on rv_private.site_links_v1 (other_part_id);
alter table rv_private.site_links_v1 enable row level security;

create table if not exists rv_private.site_pages_v1 (
  part_id uuid primary key,
  manufacturer text not null,
  number text not null,
  brand_slug text not null,
  number_slug text not null,
  name text,
  category text,
  category_slug text,
  alternatives int not null,
  public_verified int not null,
  named boolean not null,
  index_hold boolean not null,
  last_changed timestamptz
);
create index if not exists site_pages_v1_slugs on rv_private.site_pages_v1 (brand_slug, number_slug);
create index if not exists site_pages_v1_cat on rv_private.site_pages_v1 (category_slug);
alter table rv_private.site_pages_v1 enable row level security;

-- Exact-part retailer product pages found by the store readers (maker's number + brand matched to the part).
create table if not exists rv_private.site_listings_v1 (
  part_id uuid not null,
  store text not null,
  seller text not null,
  title text,
  url text not null,
  fetched_at timestamptz,
  primary key (part_id, store)
);
alter table rv_private.site_listings_v1 enable row level security;

-- Display labels for the source catalogues' own categories (grouping only, never a fitment claim).
create table if not exists rv_private.site_categories_v1 (
  category text primary key,
  slug text not null unique,
  label text not null,
  blurb text not null,
  sort int not null default 100
);
alter table rv_private.site_categories_v1 enable row level security;
insert into rv_private.site_categories_v1 (category, slug, label, blurb, sort) values
  ('external_equipment', 'exterior-electrical-equipment', 'Exterior, lighting & electrical', 'Lamps, converters, control boards and other exterior or electrical equipment', 10),
  ('running_gear', 'running-gear-axles-brakes', 'Running gear, axles & brakes', 'Brakes, bearings, hubs, suspension and air springs', 20),
  ('water', 'water-systems', 'Water systems', 'Pumps, water heaters, valves and fittings', 30),
  ('heating', 'heating-air-conditioning', 'Heating & air conditioning', 'Furnaces, heaters and rooftop air conditioners', 40),
  ('refrigeration', 'refrigeration', 'Refrigeration', 'Fridges, fridge controls and cooling units', 50),
  ('sanitation', 'toilets-sanitation', 'Toilets & sanitation', 'Toilets, cassettes, seals and sanitation spares', 60),
  ('windows_doors', 'windows-doors', 'Windows & doors', 'Windows, doors, locks, hinges and seals', 70),
  ('body_trim', 'body-trim', 'Body & trim', 'Body panels, mouldings, trim and fixings', 80)
on conflict (category) do nothing;

-- Daily publication snapshot (published pages, indexable pages, manufacturers).
create table if not exists rv_private.site_publication_daily_v1 (
  day date primary key,
  pages int not null,
  indexable int not null,
  brands int not null,
  parts_searchable int not null,
  refreshed_at timestamptz not null
);
alter table rv_private.site_publication_daily_v1 enable row level security;

-- 4. Analytics (aggregate counts only: no IP addresses, no full user agents, no full referrer URLs) --------
create table if not exists rv_private.site_requests_daily_v1 (
  day date not null,
  agent text not null,
  kind text not null,
  referrer text not null,
  country text not null,
  origin text not null,
  n bigint not null default 0,
  primary key (day, agent, kind, referrer, country, origin)
);
alter table rv_private.site_requests_daily_v1 enable row level security;

create table if not exists rv_private.site_searches_daily_v1 (
  day date not null,
  q_norm text not null,
  result text not null,
  manufacturer text not null,
  category text not null,
  agent text not null,
  origin text not null,
  channel text not null,
  n bigint not null default 0,
  primary key (day, q_norm, result, manufacturer, category, agent, origin, channel)
);
alter table rv_private.site_searches_daily_v1 enable row level security;

create table if not exists rv_private.site_clicks_daily_v1 (
  day date not null,
  store text not null,
  part_id uuid not null,
  agent text not null,
  origin text not null,
  country text not null,
  n bigint not null default 0,
  primary key (day, store, part_id, agent, origin, country)
);
alter table rv_private.site_clicks_daily_v1 enable row level security;

-- Salted IP hashes for rate limiting, kept for at most 3 hours.
create table if not exists rv_private.site_rate_v1 (
  ip_hash text not null,
  bucket timestamptz not null,
  kind text not null,
  n int not null default 0,
  primary key (ip_hash, bucket, kind)
);
alter table rv_private.site_rate_v1 enable row level security;

-- 5. Refresh -----------------------------------------------------------------------------------------------
create or replace function rv_private.cpf_refresh_site_v1() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  pol rv_private.site_policy_v1;
  v_pages int; v_index int; v_brands int; v_parts int;
begin
  select * into pol from rv_private.site_policy_v1 where id;
  perform pg_advisory_xact_lock(hashtext('cpf_refresh_site_v1'));

  -- DELETE, not TRUNCATE: readers keep their snapshot of the previous build instead of waiting on a lock.
  delete from rv_private.site_listings_v1;
  delete from rv_private.site_pages_v1;
  delete from rv_private.site_links_v1;
  delete from rv_private.site_parts_v1;

  -- Every published part is searchable; identity evidence = first public manufacturer source for the part.
  insert into rv_private.site_parts_v1 (part_id, manufacturer, number, brand_slug, number_slug, norm, name, category,
    identity_publisher, identity_url, identity_pdf_page, identity_printed_page)
  select p.id, m.name, p.exact_number, rv_private.cpf_slug_v1(m.name), rv_private.cpf_slug_v1(p.exact_number),
         rv_private.cpf_norm_v1(p.exact_number), rv_private.cpf_clean_name_v1(p.name, p.exact_number, m.name), p.category,
         idn.publisher, idn.url, idn.pdf_page, idn.printed_page
  from rv_private.parts p
  join rv_private.manufacturers m on m.id = p.manufacturer_id
  left join lateral (
    select s.publisher, coalesce(nullif(e.url, ''), s.url) url, e.pdf_page, e.printed_page
    from rv_private.identity_evidence ie
    join rv_private.evidence e on e.id = ie.evidence_id
    join rv_private.sources s on s.id = e.source_id
    where ie.part_id = p.id
      and s.access_state in ('PUBLIC_FACTS', 'DOCUMENT_PROCESSING_APPROVED', 'LICENSED_BULK')
      and coalesce(nullif(e.url, ''), s.url) ~ '^https://'
      and substring(coalesce(nullif(e.url, ''), s.url) from '^https://([^/:]+)') <> all (pol.nonpublic_source_hosts)
    order by e.observed_at nulls last
    limit 1) idn on true
  where p.state = 'published' and not p.synthetic
    and rv_private.cpf_norm_v1(p.exact_number) <> '';

  -- Both directions of every served claim, seen from each part's page.
  insert into rv_private.site_links_v1 (page_part_id, other_part_id, claim_id, kind, direction, trust, tier, publisher,
    source_url, source_public, pdf_page, printed_page, statement, interchange, column_header, conditions, note, scope,
    market, designation, publisher_caveat, verified_at)
  select v.page_id, v.other_id, c.id, c.kind,
         case when c.kind = 'standard_designation_equivalent' then 'equivalent' else v.direction end,
         case when c.state = 'verified' then 'verified' else 'seller_stated' end,
         c.restrictions->>'tier',
         s.publisher,
         src.url,
         coalesce(src.url ~ '^https://' and substring(src.url from '^https://([^/:]+)') <> all (pol.nonpublic_source_hosts), false),
         coalesce(e.pdf_page, nullif(regexp_replace(coalesce(c.restrictions->>'pdf_page', c.restrictions->>'source_pdf_page', ''), '\D', '', 'g'), '')::int),
         nullif(nullif(e.printed_page, ''), 'unknown'),
         left(coalesce(nullif(c.explicit_statement, ''), e.quote), 600),
         c.restrictions->'qualifiers'->>'interchange',
         c.restrictions->'qualifiers'->>'column_header',
         left(c.restrictions->>'conditions', 600),
         left(c.restrictions->>'note', 600),
         c.restrictions->>'scope',
         c.restrictions->>'market',
         c.restrictions->>'designation',
         left(c.restrictions->'qualifiers'->>'publisher_caveat', 600),
         c.verified_at
  from rv_private.relationship_claims c
  join rv_private.evidence e on e.id = c.evidence_id
  join rv_private.sources s on s.id = e.source_id
  cross join lateral (select coalesce(nullif(e.url, ''), nullif(c.restrictions->>'source_url', ''), s.url) url) src
  cross join lateral (values (c.original_part_id, c.replacement_part_id, 'replaced_by'),
                             (c.replacement_part_id, c.original_part_id, 'replaces')) v(page_id, other_id, direction)
  join rv_private.site_parts_v1 pp on pp.part_id = v.page_id
  join rv_private.site_parts_v1 op on op.part_id = v.other_id
  where c.state in ('verified', 'seller_stated')
    and c.kind = any (pol.allowed_kinds)
    and c.original_part_id <> c.replacement_part_id
    and s.access_state in ('PUBLIC_FACTS', 'DOCUMENT_PROCESSING_APPROVED')
  on conflict do nothing;

  insert into rv_private.site_pages_v1 (part_id, manufacturer, number, brand_slug, number_slug, name, category,
    category_slug, alternatives, public_verified, named, index_hold, last_changed)
  select sp.part_id, sp.manufacturer, sp.number, sp.brand_slug, sp.number_slug, sp.name, sp.category, cat.slug,
         agg.alternatives, agg.public_verified,
         sp.name is not null or agg.any_named,
         not (sp.name is not null or agg.any_named) and agg.alternatives < pol.index_min_alternatives_unnamed,
         agg.last_changed
  from rv_private.site_parts_v1 sp
  join lateral (
    select count(distinct l.other_part_id) alternatives,
           count(*) filter (where l.trust = 'verified' and l.source_public) public_verified,
           bool_or(op.name is not null) any_named,
           max(l.verified_at) last_changed
    from rv_private.site_links_v1 l join rv_private.site_parts_v1 op on op.part_id = l.other_part_id
    where l.page_part_id = sp.part_id) agg on true
  left join rv_private.site_categories_v1 cat on cat.category = sp.category
  where agg.public_verified >= pol.min_verified_alternatives;

  insert into rv_private.site_listings_v1 (part_id, store, seller, title, url, fetched_at)
  select distinct on (sp.part_id, sp.store_id) sp.part_id, sp.store_id, coalesce(ss.publisher, sp.store_id), left(sp.name, 200),
         sp.url, sp.fetched_at
  from rv_private.store_products_v1 sp
  join rv_private.site_parts_v1 x on x.part_id = sp.part_id
  left join rv_private.store_sources_v1 ss on ss.id = sp.store_id
  where sp.status = 'published' and sp.url ~ '^https://'
  order by sp.part_id, sp.store_id, sp.fetched_at desc nulls last;

  update rv_private.site_parts_v1 sp set has_page = true from rv_private.site_pages_v1 pg where pg.part_id = sp.part_id;

  select count(*), count(*) filter (where not index_hold), count(distinct brand_slug) into v_pages, v_index, v_brands
  from rv_private.site_pages_v1;
  select count(*) into v_parts from rv_private.site_parts_v1;
  insert into rv_private.site_publication_daily_v1 (day, pages, indexable, brands, parts_searchable, refreshed_at)
  values (current_date, v_pages, v_index, v_brands, v_parts, now())
  on conflict (day) do update set pages = excluded.pages, indexable = excluded.indexable, brands = excluded.brands,
    parts_searchable = excluded.parts_searchable, refreshed_at = excluded.refreshed_at;

  delete from rv_private.site_rate_v1 where bucket < now() - interval '3 hours';
  return jsonb_build_object('pages', v_pages, 'indexable', v_index, 'brands', v_brands, 'parts_searchable', v_parts);
end $$;

-- 6. Access checks -----------------------------------------------------------------------------------------
create or replace function rv_private.cpf_token_ok_v1(p_token text) returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce(length(p_token) between 32 and 200, false) and exists (
    select 1 from rv_private.site_policy_v1
    where id and pages_token_sha256 is not null
      and pages_token_sha256 = encode(sha256(convert_to(p_token, 'UTF8')), 'hex'))
$$;

create or replace function rv_private.cpf_rate_ok_v1(p_ip text, p_bot boolean, p_kind text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare pol rv_private.site_policy_v1; v_n int; v_limit int;
begin
  select * into pol from rv_private.site_policy_v1 where id;
  insert into rv_private.site_rate_v1 (ip_hash, bucket, kind, n)
  values (encode(sha256(convert_to(left(coalesce(nullif(p_ip, ''), 'unknown'), 64) || pol.ip_salt, 'UTF8')), 'hex'),
          date_trunc('hour', now()), p_kind, 1)
  on conflict (ip_hash, bucket, kind) do update set n = rv_private.site_rate_v1.n + 1
  returning n into v_n;
  v_limit := (case when p_kind = 'search' then pol.search_per_hour else pol.page_per_hour end)
             * (case when coalesce(p_bot, false) then pol.bot_multiplier else 1 end);
  return v_n <= v_limit;
end $$;

create or replace function rv_private.cpf_label_v1(p text, p_max int default 40) returns text
language sql immutable parallel safe set search_path = '' as $$
  select left(regexp_replace(coalesce(nullif(p, ''), 'unknown'), '[^A-Za-z0-9:._-]', '', 'g'), p_max)
$$;

-- 7. JSON builders -----------------------------------------------------------------------------------------
create or replace function rv_private.cpf_listings_json_v1(p_part_id uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('store', l.store, 'seller', l.seller, 'title', l.title,
           'host', substring(l.url from '^https://([^/:]+)')) order by l.store), '[]'::jsonb)
  from rv_private.site_listings_v1 l
  where l.part_id = p_part_id
$$;

create or replace function rv_private.cpf_alternatives_json_v1(p_part_id uuid, p_limit int default 200) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(a.j order by a.rank, a.brand, a.number), '[]'::jsonb)
  from (
    select jsonb_build_object(
             'part_id', op.part_id, 'brand', op.manufacturer, 'number', op.number, 'name', op.name, 'category', op.category,
             'page_url', case when opg.part_id is not null then '/parts/' || opg.brand_slug || '/' || opg.number_slug || '/' end,
             'kind', l.kind, 'direction', l.direction, 'trust', l.trust, 'tier', l.tier, 'publisher', l.publisher,
             'source_url', case when l.source_public then l.source_url end, 'source_public', l.source_public,
             'pdf_page', l.pdf_page, 'printed_page', l.printed_page, 'statement', l.statement,
             'interchange', l.interchange, 'column_header', l.column_header, 'conditions', l.conditions,
             'note', l.note, 'scope', l.scope, 'market', l.market, 'designation', l.designation,
             'publisher_caveat', l.publisher_caveat, 'verified_at', l.verified_at,
             'listings', rv_private.cpf_listings_json_v1(op.part_id)) j,
           case when l.trust <> 'verified' then 9
                when l.kind in ('replacement', 'supersession') then 1
                when l.kind = 'aftermarket_replacement' then 2
                when l.kind = 'standard_designation_equivalent' then 3
                else 4 end rank,
           op.manufacturer brand, op.number
    from rv_private.site_links_v1 l
    join rv_private.site_parts_v1 op on op.part_id = l.other_part_id
    left join rv_private.site_pages_v1 opg on opg.part_id = op.part_id
    where l.page_part_id = p_part_id
    order by 2, 3, 4
    limit greatest(1, least(p_limit, 500))) a
$$;

create or replace function rv_private.cpf_part_json_v1(p_part_id uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'part_id', sp.part_id, 'manufacturer', sp.manufacturer, 'number', sp.number, 'name', sp.name,
    'category', sp.category, 'category_label', cat.label, 'category_slug', cat.slug,
    'brand_slug', sp.brand_slug,
    'page_url', case when sp.has_page then '/parts/' || sp.brand_slug || '/' || sp.number_slug || '/' end,
    'identity', case when sp.identity_url is not null then jsonb_build_object('publisher', sp.identity_publisher,
       'source_url', sp.identity_url, 'pdf_page', sp.identity_pdf_page,
       'printed_page', nullif(sp.identity_printed_page, 'unknown')) end,
    'alternatives', rv_private.cpf_alternatives_json_v1(sp.part_id),
    'listings', rv_private.cpf_listings_json_v1(sp.part_id))
  from rv_private.site_parts_v1 sp
  left join rv_private.site_categories_v1 cat on cat.category = sp.category
  where sp.part_id = p_part_id
$$;

-- 8. Public RPCs (the only entry points the website uses) -------------------------------------------------
create or replace function public.cpf_part_page_v1(p_token text, p_client_ip text, p_search_bot boolean,
  p_brand_slug text, p_number_slug text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v jsonb;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  if coalesce(p_brand_slug, '') !~ '^[a-z0-9-]{1,80}$' or coalesce(p_number_slug, '') !~ '^[a-z0-9-]{1,80}$' then
    return jsonb_build_object('error', 'not_found');
  end if;
  if not rv_private.cpf_rate_ok_v1(p_client_ip, p_search_bot, 'page') then return jsonb_build_object('error', 'rate_limited'); end if;
  select jsonb_build_object(
           'parts', jsonb_agg(rv_private.cpf_part_json_v1(pg.part_id) order by pg.alternatives desc, pg.number),
           'index_hold', bool_and(pg.index_hold),
           'last_changed', max(pg.last_changed))
    into v
  from rv_private.site_pages_v1 pg
  where pg.brand_slug = p_brand_slug and pg.number_slug = p_number_slug;
  if v->'parts' is null or jsonb_typeof(v->'parts') <> 'array' then
    -- Not published: say whether the part exists at all, so the site can link to its search result.
    return jsonb_build_object('error', 'not_found', 'known_part', exists (
      select 1 from rv_private.site_parts_v1 where brand_slug = p_brand_slug and number_slug = p_number_slug));
  end if;
  return v;
end $$;

create or replace function public.cpf_search_v1(p_token text, p_client_ip text, p_search_bot boolean, p_query text,
  p_manufacturer text, p_agent text, p_origin text, p_channel text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_norm text; v_parts jsonb; v_suggest jsonb; v_result text; v_brand text; v_cat text; v_n int;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  v_norm := left(rv_private.cpf_norm_v1(p_query), 40);
  if length(v_norm) < 2 then return jsonb_build_object('error', 'query_too_short', 'query', left(p_query, 70)); end if;
  if not rv_private.cpf_rate_ok_v1(p_client_ip, p_search_bot, 'search') then return jsonb_build_object('error', 'rate_limited'); end if;

  select jsonb_agg(rv_private.cpf_part_json_v1(sp.part_id) order by sp.has_page desc, sp.manufacturer), count(*),
         min(sp.manufacturer), min(sp.category)
    into v_parts, v_n, v_brand, v_cat
  from (select * from rv_private.site_parts_v1
        where norm = v_norm and (coalesce(p_manufacturer, '') = '' or brand_slug = rv_private.cpf_slug_v1(p_manufacturer))
        limit 25) sp;

  if v_n = 0 then
    -- Different part numbers that begin with the query: offered as suggestions only, never as matches.
    select jsonb_agg(jsonb_build_object('manufacturer', s.manufacturer, 'number', s.number, 'name', s.name,
             'page_url', case when s.has_page then '/parts/' || s.brand_slug || '/' || s.number_slug || '/' end)
             order by s.has_page desc, length(s.norm), s.norm)
      into v_suggest
    from (select * from rv_private.site_parts_v1 where length(v_norm) >= 4 and norm like v_norm || '%' and norm <> v_norm
          order by has_page desc, length(norm), norm limit 10) s;
    v_result := 'not_found';
  elsif exists (select 1 from jsonb_array_elements(v_parts) x(p), jsonb_array_elements(x.p->'alternatives') a(alt)
                where a.alt->>'trust' = 'verified') then
    v_result := 'verified_alternatives';
  else
    v_result := 'identity_only';
  end if;

  insert into rv_private.site_searches_daily_v1 (day, q_norm, result, manufacturer, category, agent, origin, channel, n)
  values (current_date, v_norm, v_result, case when v_n > 1 and v_brand is not null then 'multiple' else coalesce(v_brand, 'none') end,
          coalesce(v_cat, 'none'), rv_private.cpf_label_v1(p_agent), rv_private.cpf_label_v1(p_origin, 12),
          rv_private.cpf_label_v1(p_channel, 12), 1)
  on conflict (day, q_norm, result, manufacturer, category, agent, origin, channel)
  do update set n = rv_private.site_searches_daily_v1.n + 1;

  return jsonb_build_object('query', left(p_query, 70), 'normalized', v_norm, 'result', v_result,
    'parts', coalesce(v_parts, '[]'::jsonb), 'suggestions', coalesce(v_suggest, '[]'::jsonb));
end $$;

create or replace function public.cpf_brand_pages_v1(p_token text, p_brand_slug text, p_offset int, p_limit int) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v jsonb;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  if coalesce(p_brand_slug, '') !~ '^[a-z0-9-]{1,80}$' then return jsonb_build_object('error', 'not_found'); end if;
  select jsonb_build_object('brand', min(manufacturer), 'brand_slug', p_brand_slug, 'total', count(*),
           'indexable', count(*) filter (where not index_hold))
    into v from rv_private.site_pages_v1 where brand_slug = p_brand_slug;
  if coalesce((v->>'total')::int, 0) = 0 then return jsonb_build_object('error', 'not_found'); end if;
  return v || jsonb_build_object('pages', (
    select coalesce(jsonb_agg(jsonb_build_object('number', number, 'slug', number_slug, 'name', name,
             'alternatives', alternatives, 'hold', index_hold, 'lastmod', last_changed) order by number), '[]'::jsonb)
    from (select * from rv_private.site_pages_v1 where brand_slug = p_brand_slug order by number
          offset greatest(coalesce(p_offset, 0), 0) limit greatest(1, least(coalesce(p_limit, 500), 5000))) x));
end $$;

create or replace function public.cpf_category_pages_v1(p_token text, p_category_slug text, p_offset int, p_limit int) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare c rv_private.site_categories_v1; v jsonb;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  select * into c from rv_private.site_categories_v1 where slug = p_category_slug;
  if c.slug is null then return jsonb_build_object('error', 'not_found'); end if;
  select jsonb_build_object('category', c.label, 'category_slug', c.slug, 'blurb', c.blurb, 'total', count(*),
           'brands', (select coalesce(jsonb_agg(jsonb_build_object('brand', b.manufacturer, 'slug', b.brand_slug, 'pages', b.n)
                        order by b.n desc), '[]'::jsonb)
                      from (select manufacturer, brand_slug, count(*) n from rv_private.site_pages_v1
                            where category_slug = c.slug group by 1, 2) b))
    into v from rv_private.site_pages_v1 where category_slug = c.slug;
  return v || jsonb_build_object('pages', (
    select coalesce(jsonb_agg(jsonb_build_object('manufacturer', manufacturer, 'brand_slug', brand_slug, 'number', number,
             'slug', number_slug, 'name', name, 'alternatives', alternatives) order by named desc, alternatives desc, manufacturer, number), '[]'::jsonb)
    from (select * from rv_private.site_pages_v1 where category_slug = c.slug
          order by named desc, alternatives desc, manufacturer, number
          offset greatest(coalesce(p_offset, 0), 0) limit greatest(1, least(coalesce(p_limit, 200), 1000))) x));
end $$;

create or replace function public.cpf_sitemap_brands_v1(p_token text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  return jsonb_build_object(
    'brands', (select coalesce(jsonb_agg(jsonb_build_object('slug', brand_slug, 'name', name, 'pages', pages,
                 'indexable', indexable, 'lastmod', lastmod) order by name), '[]'::jsonb)
               from (select brand_slug, min(manufacturer) name, count(*) pages, count(*) filter (where not index_hold) indexable,
                            max(last_changed) lastmod
                     from rv_private.site_pages_v1 group by brand_slug) b),
    'categories', (select coalesce(jsonb_agg(jsonb_build_object('slug', c.slug, 'name', c.label, 'blurb', c.blurb,
                     'pages', x.n) order by c.sort), '[]'::jsonb)
                   from rv_private.site_categories_v1 c
                   join (select category_slug, count(*) n from rv_private.site_pages_v1 group by 1) x on x.category_slug = c.slug),
    'totals', (select jsonb_build_object('pages', count(*), 'indexable', count(*) filter (where not index_hold),
                 'alternatives', coalesce(sum(alternatives), 0)) from rv_private.site_pages_v1),
    'searchable_parts', (select count(*) from rv_private.site_parts_v1),
    'refreshed_at', (select max(refreshed_at) from rv_private.site_publication_daily_v1));
end $$;

-- Retailer click-out: the URL comes from the database (no open redirect); every click is counted.
create or replace function public.cpf_go_v1(p_token text, p_store text, p_part_id uuid, p_agent text, p_origin text,
  p_country text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_url text;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  select l.url into v_url from rv_private.site_listings_v1 l where l.store = p_store and l.part_id = p_part_id;
  if v_url is null then return jsonb_build_object('error', 'not_found'); end if;
  insert into rv_private.site_clicks_daily_v1 (day, store, part_id, agent, origin, country, n)
  values (current_date, rv_private.cpf_label_v1(p_store), p_part_id, rv_private.cpf_label_v1(p_agent),
          rv_private.cpf_label_v1(p_origin, 12), coalesce(nullif(upper(left(regexp_replace(coalesce(p_country, ''), '[^A-Za-z]', '', 'g'), 2)), ''), '--'), 1)
  on conflict (day, store, part_id, agent, origin, country) do update set n = rv_private.site_clicks_daily_v1.n + 1;
  return jsonb_build_object('url', v_url);
end $$;

create or replace function public.cpf_log_request_v1(p_token text, p_agent text, p_kind text, p_referrer text,
  p_country text, p_origin text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return; end if;
  insert into rv_private.site_requests_daily_v1 (day, agent, kind, referrer, country, origin, n)
  values (current_date, rv_private.cpf_label_v1(p_agent), rv_private.cpf_label_v1(p_kind, 24),
          rv_private.cpf_label_v1(p_referrer, 80),
          coalesce(nullif(upper(left(regexp_replace(coalesce(p_country, ''), '[^A-Za-z]', '', 'g'), 2)), ''), '--'),
          rv_private.cpf_label_v1(p_origin, 12), 1)
  on conflict (day, agent, kind, referrer, country, origin) do update set n = rv_private.site_requests_daily_v1.n + 1;
end $$;

revoke all on function public.cpf_part_page_v1(text, text, boolean, text, text) from public;
revoke all on function public.cpf_search_v1(text, text, boolean, text, text, text, text, text) from public;
revoke all on function public.cpf_brand_pages_v1(text, text, int, int) from public;
revoke all on function public.cpf_category_pages_v1(text, text, int, int) from public;
revoke all on function public.cpf_sitemap_brands_v1(text) from public;
revoke all on function public.cpf_go_v1(text, text, uuid, text, text, text) from public;
revoke all on function public.cpf_log_request_v1(text, text, text, text, text, text) from public;
grant execute on function public.cpf_part_page_v1(text, text, boolean, text, text) to anon, authenticated;
grant execute on function public.cpf_search_v1(text, text, boolean, text, text, text, text, text) to anon, authenticated;
grant execute on function public.cpf_brand_pages_v1(text, text, int, int) to anon, authenticated;
grant execute on function public.cpf_category_pages_v1(text, text, int, int) to anon, authenticated;
grant execute on function public.cpf_sitemap_brands_v1(text) to anon, authenticated;
grant execute on function public.cpf_go_v1(text, text, uuid, text, text, text) to anon, authenticated;
grant execute on function public.cpf_log_request_v1(text, text, text, text, text, text) to anon, authenticated;

-- rv_private helpers are not callable by API roles.
revoke all on function rv_private.cpf_refresh_site_v1() from public, anon, authenticated;
revoke all on function rv_private.cpf_token_ok_v1(text) from public, anon, authenticated;
revoke all on function rv_private.cpf_rate_ok_v1(text, boolean, text) from public, anon, authenticated;
revoke all on function rv_private.cpf_listings_json_v1(uuid) from public, anon, authenticated;
revoke all on function rv_private.cpf_alternatives_json_v1(uuid, int) from public, anon, authenticated;
revoke all on function rv_private.cpf_part_json_v1(uuid) from public, anon, authenticated;

-- 9. Reporting views (read by the owner / Claude through SQL; not exposed to the API) ---------------------
create or replace view rv_private.site_report_traffic_v1 as
select day,
       sum(n) filter (where origin = 'internal') internal_requests,
       sum(n) filter (where origin <> 'internal' and agent = 'browser') human_browser_requests,
       sum(n) filter (where origin <> 'internal' and agent in ('chatgpt-user', 'claude-user', 'perplexity-user')) ai_user_fetches,
       sum(n) filter (where origin <> 'internal' and agent in ('oai-searchbot', 'claude-searchbot', 'perplexitybot')) ai_search_crawlers,
       sum(n) filter (where origin <> 'internal' and agent in ('gptbot', 'claudebot', 'ccbot', 'bytespider', 'meta-externalagent', 'amazonbot', 'applebot')) ai_training_or_other_ai_crawlers,
       sum(n) filter (where origin <> 'internal' and agent in ('googlebot', 'google-inspection', 'googleother', 'bingbot', 'duckduckbot', 'yandexbot')) search_engine_crawlers,
       sum(n) filter (where origin <> 'internal' and agent in ('seo-tool', 'other-bot')) other_bots,
       sum(n) filter (where origin <> 'internal' and agent = 'unknown') unknown_agent,
       sum(n) filter (where origin <> 'internal' and kind = 'api-lookup') external_api_lookups,
       sum(n) filter (where origin <> 'internal' and referrer in ('chatgpt', 'claude', 'perplexity', 'gemini', 'copilot')) ai_referred_visits,
       sum(n) total
from rv_private.site_requests_daily_v1 group by day;

create or replace view rv_private.site_report_ai_platforms_v1 as
select day, platform, sum(n) requests from (
  select day, n, case
    when agent in ('gptbot', 'oai-searchbot', 'chatgpt-user') or referrer = 'chatgpt' then 'OpenAI / ChatGPT'
    when agent in ('claudebot', 'claude-searchbot', 'claude-user') or referrer = 'claude' then 'Anthropic / Claude'
    when agent in ('perplexitybot', 'perplexity-user') or referrer = 'perplexity' then 'Perplexity'
    when referrer = 'gemini' then 'Google Gemini (referral)'
    when referrer = 'copilot' then 'Microsoft Copilot (referral)'
    when agent in ('meta-externalagent') then 'Meta'
    when agent in ('amazonbot') then 'Amazon'
    when agent in ('bytespider') then 'ByteDance'
    when agent in ('ccbot') then 'Common Crawl'
    else null end platform
  from rv_private.site_requests_daily_v1 where origin <> 'internal') x
where platform is not null group by 1, 2;

create or replace view rv_private.site_report_search_demand_v1 as
select manufacturer, category, sum(n) searches,
       sum(n) filter (where result = 'verified_alternatives') with_verified_alternatives,
       sum(n) filter (where result = 'identity_only') known_part_no_alternative,
       sum(n) filter (where result = 'not_found') unknown_part,
       min(day) first_day, max(day) last_day
from rv_private.site_searches_daily_v1 where origin <> 'internal' group by 1, 2;

create or replace view rv_private.site_report_unmet_demand_v1 as
select q_norm, manufacturer, result, sum(n) searches, count(distinct day) days, max(day) last_seen
from rv_private.site_searches_daily_v1
where origin <> 'internal' and result in ('identity_only', 'not_found')
group by 1, 2, 3;

create or replace view rv_private.site_report_clicks_v1 as
select c.day, c.store, sp.manufacturer, sp.number, c.origin, c.agent, sum(c.n) clicks
from rv_private.site_clicks_daily_v1 c left join rv_private.site_parts_v1 sp on sp.part_id = c.part_id
group by 1, 2, 3, 4, 5, 6;

-- 10. Schedule ---------------------------------------------------------------------------------------------
select cron.schedule('cpf-site-refresh-v1', '11,41 * * * *', 'select rv_private.cpf_refresh_site_v1()');

