-- CamperPartFinder serving layer v2 (29 Nov 2026, ClaudeL). Additive on top of 20261128230000_cpf_site_serving_v1.
--
-- Owner instruction 29 Nov 2026: publish part pages for ALL parts with one or more replacement parts, SEO/GEO optimised,
-- and as close to BoatPartMatch as possible. Changes:
--  1. Every part with a verified replacement relationship gets an indexable page. The thin-page index hold is off
--     (index_min_alternatives_unnamed = 1) and claims whose only evidence is a named manufacturer document held as a
--     private copy (Drive) now count: they are cited by document title and page, never linked.
--  2. pages_for_replacement_only_parts (default false, Larry 27 Nov 2026: "product pages only for parts with at least
--     one replacement part"): a part that is only listed AS someone else's replacement gets no page of its own; it is
--     still shown on the pages of the parts it replaces and answered by search and /api/lookup/.
--  3. Copy-detection tells (BoatPartMatch 28 Nov 2026): the page RPC returns a secret per-page seed.
--  4. User-agent strings of unidentified bots only (BoatPartMatch 28 Nov 2026), to block scrapers by name.
--  5. IndexNow submitter (Bing, Copilot, ChatGPT search, Yandex, Seznam): new and changed URLs, hourly, via pg_net.
--     Off until the key file is live (indexnow_enabled).
-- Rollback: select cron.unschedule('cpf-indexnow-v1'); update rv_private.site_policy_v1 set
--   index_min_alternatives_unnamed = 3, publish_nonpublic_sources = false; select rv_private.cpf_refresh_site_v1();
--   then re-apply the v1 function bodies. New tables can be dropped; nothing existing is deleted.

alter table rv_private.site_policy_v1
  add column if not exists publish_nonpublic_sources boolean not null default true,
  add column if not exists pages_for_replacement_only_parts boolean not null default false,
  add column if not exists tell_key text not null default replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', ''),
  add column if not exists indexnow_key text,
  add column if not exists indexnow_enabled boolean not null default false,
  add column if not exists site_origin text not null default 'https://camperpartfinder.com';
update rv_private.site_policy_v1 set index_min_alternatives_unnamed = 1, updated_at = now() where id;

alter table rv_private.site_links_v1 add column if not exists source_label text;
alter table rv_private.site_links_v1 add column if not exists citable boolean not null default false;

-- Readable titles for documents we hold only as private copies (never linked on the site).
create table if not exists rv_private.site_source_labels_v1 (
  source_id text primary key,
  label text not null
);
alter table rv_private.site_source_labels_v1 enable row level security;
insert into rv_private.site_source_labels_v1 (source_id, label) values
  ('dometic-anywhere-rv-catalog-2025-legacy-numbers', 'Dometic Anywhere RV catalogue 2025'),
  ('dometic-anywhere-rv-catalog-2025-water-heaters', 'Dometic Anywhere RV catalogue 2025 (water heaters)'),
  ('morryde-aftermarket-catalogue-2021-v7b', 'MORryde aftermarket catalogue 2021'),
  ('dometic-swap-guide-europe-2026', 'Dometic swap guide, Europe 2026'),
  ('dometic-fridge-replacement-chart-eu-2019', 'Dometic fridge replacement chart, EU 2019'),
  ('maypole-trailer-catalogue-issue2-2018', 'Maypole trailer catalogue, issue 2 (2018)'),
  ('lippert-product-change-notices-drive-supplied', 'Lippert product change notices'),
  ('thetford-fridge-conversion-chart-2024', 'Thetford fridge conversion chart 2024')
on conflict (source_id) do nothing;

-- Unidentified bots' user-agent strings (only 'other-bot' and 'seo-tool'; never browsers or named crawlers).
create table if not exists rv_private.site_bot_agents_daily_v1 (
  day date not null,
  agent text not null,
  ua text not null,
  kind text not null,
  country text not null,
  n bigint not null default 0,
  primary key (day, agent, ua, kind, country)
);
alter table rv_private.site_bot_agents_daily_v1 enable row level security;

create table if not exists rv_private.site_indexnow_v1 (
  url text primary key,
  lastmod timestamptz,
  submitted_at timestamptz not null,
  request_id bigint
);
alter table rv_private.site_indexnow_v1 enable row level security;

create or replace function rv_private.cpf_humanize_source_v1(p text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select initcap(regexp_replace(regexp_replace(coalesce(p, ''), '-(drive|supplied|v\d+[a-z]?)(?=-|$)', '', 'g'), '[-_]+', ' ', 'g'))
$$;

-- Refresh: as v1, plus citable non-public sources, document labels and the replacement-only switch.
create or replace function rv_private.cpf_refresh_site_v1() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  pol rv_private.site_policy_v1;
  v_pages int; v_index int; v_brands int; v_parts int;
begin
  select * into pol from rv_private.site_policy_v1 where id;
  perform pg_advisory_xact_lock(hashtext('cpf_refresh_site_v1'));
  delete from rv_private.site_listings_v1;
  delete from rv_private.site_pages_v1;
  delete from rv_private.site_links_v1;
  delete from rv_private.site_parts_v1;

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

  insert into rv_private.site_links_v1 (page_part_id, other_part_id, claim_id, kind, direction, trust, tier, publisher,
    source_url, source_public, source_label, citable, pdf_page, printed_page, statement, interchange, column_header,
    conditions, note, scope, market, designation, publisher_caveat, verified_at)
  select v.page_id, v.other_id, c.id, c.kind,
         case when c.kind = 'standard_designation_equivalent' then 'equivalent' else v.direction end,
         case when c.state = 'verified' then 'verified' else 'seller_stated' end,
         c.restrictions->>'tier',
         s.publisher,
         src.url,
         src.pub,
         case when src.pub then null else coalesce(lbl.label, nullif(rv_private.cpf_humanize_source_v1(s.id), '')) end,
         src.pub or (pol.publish_nonpublic_sources and coalesce(lbl.label, nullif(rv_private.cpf_humanize_source_v1(s.id), '')) is not null),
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
  left join rv_private.site_source_labels_v1 lbl on lbl.source_id = s.id
  cross join lateral (select coalesce(nullif(e.url, ''), nullif(c.restrictions->>'source_url', ''), s.url) url) u
  cross join lateral (select u.url,
    coalesce(u.url ~ '^https://' and substring(u.url from '^https://([^/:]+)') <> all (pol.nonpublic_source_hosts), false) pub) src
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
         agg.alternatives, agg.citable_verified,
         sp.name is not null or agg.any_named,
         not (sp.name is not null or agg.any_named) and agg.alternatives < pol.index_min_alternatives_unnamed,
         agg.last_changed
  from rv_private.site_parts_v1 sp
  join lateral (
    select count(distinct l.other_part_id) alternatives,
           count(*) filter (where l.trust = 'verified' and l.citable) citable_verified,
           count(*) filter (where l.trust = 'verified' and l.citable and l.direction in ('replaced_by', 'equivalent')) own_replacements,
           bool_or(op.name is not null) any_named,
           max(l.verified_at) last_changed
    from rv_private.site_links_v1 l join rv_private.site_parts_v1 op on op.part_id = l.other_part_id
    where l.page_part_id = sp.part_id) agg on true
  left join rv_private.site_categories_v1 cat on cat.category = sp.category
  where agg.citable_verified >= pol.min_verified_alternatives
    and (pol.pages_for_replacement_only_parts or agg.own_replacements >= 1);

  insert into rv_private.site_listings_v1 (part_id, store, seller, title, url, fetched_at)
  select distinct on (sp.part_id, sp.store_id) sp.part_id, sp.store_id, coalesce(ss.publisher, sp.store_id), left(sp.name, 200),
         sp.url, sp.fetched_at
  from rv_private.store_products_v1 sp
  join rv_private.site_parts_v1 x on x.part_id = sp.part_id
  left join rv_private.store_sources_v1 ss on ss.id = sp.store_id
  where sp.status = 'published' and sp.url ~ '^https://'
  order by sp.part_id, sp.store_id, sp.fetched_at desc nulls last;

  -- Marketplace listings (eBay exact products, 20261129190000_cpf_ebay_v1), when that migration is applied.
  if to_regprocedure('rv_private.cpf_refresh_ebay_listings_v1()') is not null then
    perform rv_private.cpf_refresh_ebay_listings_v1();
  end if;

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

create or replace function rv_private.cpf_alternatives_json_v1(p_part_id uuid, p_limit int default 200) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(a.j order by a.rank, a.brand, a.number), '[]'::jsonb)
  from (
    select jsonb_build_object(
             'part_id', op.part_id, 'brand', op.manufacturer, 'number', op.number, 'name', op.name, 'category', op.category,
             'page_url', case when opg.part_id is not null then '/parts/' || opg.brand_slug || '/' || opg.number_slug || '/' end,
             'kind', l.kind, 'direction', l.direction, 'trust', l.trust, 'tier', l.tier, 'publisher', l.publisher,
             'source_url', case when l.source_public then l.source_url end, 'source_public', l.source_public,
             'source_label', l.source_label,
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
    where l.page_part_id = p_part_id and (l.citable or l.trust <> 'verified')
    order by 2, 3, 4
    limit greatest(1, least(p_limit, 500))) a
$$;

create or replace function public.cpf_part_page_v1(p_token text, p_client_ip text, p_search_bot boolean,
  p_brand_slug text, p_number_slug text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v jsonb; v_key text;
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
    return jsonb_build_object('error', 'not_found', 'known_part', exists (
      select 1 from rv_private.site_parts_v1 where brand_slug = p_brand_slug and number_slug = p_number_slug));
  end if;
  select tell_key into v_key from rv_private.site_policy_v1 where id;
  return v || jsonb_build_object('tell',
    left(encode(sha256(convert_to(v_key || '|' || p_brand_slug || '/' || p_number_slug, 'UTF8')), 'hex'), 32));
end $$;

create or replace function public.cpf_log_bot_agent_v1(p_token text, p_agent text, p_ua text, p_kind text, p_country text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return; end if;
  if coalesce(p_agent, '') not in ('other-bot', 'seo-tool') then return; end if;
  insert into rv_private.site_bot_agents_daily_v1 (day, agent, ua, kind, country, n)
  values (current_date, p_agent, left(regexp_replace(coalesce(p_ua, ''), '[^\x20-\x7E]', '', 'g'), 200),
          rv_private.cpf_label_v1(p_kind, 24),
          coalesce(nullif(upper(left(regexp_replace(coalesce(p_country, ''), '[^A-Za-z]', '', 'g'), 2)), ''), '--'), 1)
  on conflict (day, agent, ua, kind, country) do update set n = rv_private.site_bot_agents_daily_v1.n + 1;
end $$;
revoke all on function public.cpf_log_bot_agent_v1(text, text, text, text, text) from public;
grant execute on function public.cpf_log_bot_agent_v1(text, text, text, text, text) to anon, authenticated;

-- IndexNow: submit new or changed URLs (home, indexes, manufacturer, category and indexable part pages).
create or replace function rv_private.cpf_indexnow_submit_v1(p_limit int default 10000) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare pol rv_private.site_policy_v1; v_urls text[]; v_req bigint; v_host text;
begin
  select * into pol from rv_private.site_policy_v1 where id;
  if not pol.indexnow_enabled or coalesce(pol.indexnow_key, '') !~ '^[a-f0-9]{32}$' then
    return jsonb_build_object('skipped', 'disabled');
  end if;
  v_host := substring(pol.site_origin from '^https://([^/]+)');
  create temporary table if not exists pg_temp.cpf_indexnow_batch (url text primary key, lastmod timestamptz) on commit drop;
  insert into pg_temp.cpf_indexnow_batch (url, lastmod)
  select x.url, x.lastmod from (
    select pol.site_origin || '/' url, max(last_changed) lastmod from rv_private.site_pages_v1
    union all select pol.site_origin || '/parts/', max(last_changed) from rv_private.site_pages_v1
    union all select pol.site_origin || '/categories/', max(last_changed) from rv_private.site_pages_v1
    union all select pol.site_origin || '/parts/' || brand_slug || '/', max(last_changed) from rv_private.site_pages_v1 group by brand_slug
    union all select pol.site_origin || '/categories/' || category_slug || '/', max(last_changed) from rv_private.site_pages_v1
      where category_slug is not null group by category_slug
    union all select pol.site_origin || '/parts/' || brand_slug || '/' || number_slug || '/', max(last_changed)
      from rv_private.site_pages_v1 where not index_hold group by brand_slug, number_slug) x
  left join rv_private.site_indexnow_v1 s on s.url = x.url
  where s.url is null or x.lastmod > s.lastmod
  order by s.url is not null, x.url
  limit greatest(1, least(p_limit, 10000))
  on conflict do nothing;
  select array_agg(url order by url) into v_urls from pg_temp.cpf_indexnow_batch;
  if v_urls is null then return jsonb_build_object('submitted', 0); end if;
  select net.http_post(
    url := 'https://api.indexnow.org/indexnow',
    body := jsonb_build_object('host', v_host, 'key', pol.indexnow_key,
      'keyLocation', pol.site_origin || '/' || pol.indexnow_key || '.txt', 'urlList', to_jsonb(v_urls)),
    headers := jsonb_build_object('Content-Type', 'application/json; charset=utf-8'),
    timeout_milliseconds := 20000) into v_req;
  insert into rv_private.site_indexnow_v1 (url, lastmod, submitted_at, request_id)
  select url, lastmod, now(), v_req from pg_temp.cpf_indexnow_batch
  on conflict (url) do update set lastmod = excluded.lastmod, submitted_at = excluded.submitted_at, request_id = excluded.request_id;
  return jsonb_build_object('submitted', array_length(v_urls, 1), 'request_id', v_req);
end $$;
revoke all on function rv_private.cpf_indexnow_submit_v1(int) from public, anon, authenticated;

select cron.schedule('cpf-indexnow-v1', '51 * * * *', 'select rv_private.cpf_indexnow_submit_v1()');

create or replace view rv_private.site_report_bot_agents_v1 as
select ua, agent, sum(n) requests, count(distinct day) days, max(day) last_seen,
       sum(n) filter (where kind = 'refused') refused
from rv_private.site_bot_agents_daily_v1 group by 1, 2;
