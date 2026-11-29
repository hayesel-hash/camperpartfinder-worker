-- eBay exact-product listings for CamperPartFinder (29 Nov 2026, ClaudeL).
--
-- Larry, 29 Nov 2026: put eBay links in place where they are available, about 100 over the next 48 hours, using the
-- same eBay developer app and eBay Partner Network account as the marine site (BoatPartMatch).
--
-- How it runs
--  * The matcher is the edge function cpf-ebay-matcher (supabase/functions/cpf-ebay-matcher), deployed in the
--    BoatPartMatch Supabase project because that is where the shared eBay keys live (EBAY_CLIENT_ID, EBAY_CLIENT_SECRET,
--    EBAY_CAMPAIGN_ID). It reads and writes nothing in that project: it calls the token-gated RPCs below over HTTPS.
--  * Cron cpf-ebay-matcher-v1 (here) calls it twice an hour with a token held in Vault. The token's SHA-256 is in
--    site_policy_v1.ebay_token_sha256; the plain token never leaves this database except in that request.
--  * The two sites share one eBay call allowance. This side is capped (ebay_daily_call_cap) and the matcher also stops
--    when eBay reports the remaining allowance is low, so the marine site keeps priority.
--
-- What may be shown (ported from BoatPartMatch database/retail-validation, 25 Nov 2026; precision before recall)
--  Stage 1, title screen (cpf_ebay_screen_title_v1): the exact part number and the part's own brand must be in the
--   title; fitment wording ("fits", "replaces", "for Dometic", "aftermarket"…), another maker's name, several other
--   part numbers, packs/lots/pairs -> conditional_alternative; no brand -> unverified; a voltage or gas type that
--   contradicts the part -> quarantined.
--  Stage 2, structured identity (cpf_ebay_screen_detail_v1), for title survivors only (2 cheapest per part and market):
--   the item record's Brand must be the part's brand (or its family) and its MPN, when given, the part's own number.
--   A technical contradiction always wins.
--  Only validation_status = 'exact_product' reaches the site (as the part itself, never as a replacement). Listings
--  never create or verify relationships. No eBay user data is stored (no seller names or feedback).
--
-- Rollback: select cron.unschedule('cpf-ebay-matcher-v1'); update rv_private.site_policy_v1 set ebay_enabled = false;
--   delete from rv_private.site_listings_v1 where store like 'ebay-%'. Tables can be dropped; nothing existing changes.

alter table rv_private.site_policy_v1
  add column if not exists ebay_enabled boolean not null default true,
  add column if not exists ebay_token_sha256 text,
  add column if not exists ebay_target_parts int not null default 100,
  add column if not exists ebay_daily_call_cap int not null default 600,
  add column if not exists ebay_parts_per_run int not null default 6,
  add column if not exists ebay_details_per_run int not null default 12,
  add column if not exists ebay_offer_max_age interval not null default interval '7 days',
  add column if not exists ebay_recheck_after interval not null default interval '48 hours';

alter table rv_private.site_listings_v1
  add column if not exists price numeric,
  add column if not exists currency text,
  add column if not exists condition text,
  add column if not exists image_url text;

create table if not exists rv_private.ebay_offers_v1 (
  part_id uuid not null,
  marketplace text not null check (marketplace in ('EBAY_US', 'EBAY_GB')),
  item_id text not null check (item_id ~ '^v1\|\d{6,20}\|\d{1,20}$'),
  title text not null,
  price numeric,
  currency text,
  condition text,
  image_url text,
  item_url text,
  affiliate_url text,
  first_seen timestamptz not null default now(),
  last_seen timestamptz not null default now(),
  active boolean not null default true,
  validation_status text not null default 'unscreened',
  validation_reasons text[] not null default '{}',
  validation_evidence jsonb,
  validated_at timestamptz,
  primary key (part_id, marketplace, item_id)
);
alter table rv_private.ebay_offers_v1 enable row level security;
create index if not exists ebay_offers_v1_status on rv_private.ebay_offers_v1 (validation_status, active);
create index if not exists ebay_offers_v1_item on rv_private.ebay_offers_v1 (marketplace, item_id);

create table if not exists rv_private.ebay_item_details_v1 (
  marketplace text not null,
  item_id text not null,
  brand text,
  mpn text,
  gtin text,
  aspects jsonb,
  fetched_at timestamptz not null default now(),
  error text,
  primary key (marketplace, item_id)
);
alter table rv_private.ebay_item_details_v1 enable row level security;

create table if not exists rv_private.ebay_checks_v1 (
  part_id uuid not null,
  marketplace text not null,
  checked_at timestamptz not null default now(),
  results int,
  candidates int,
  error text,
  primary key (part_id, marketplace)
);
alter table rv_private.ebay_checks_v1 enable row level security;

create table if not exists rv_private.ebay_calls_daily_v1 (
  day date primary key,
  search_calls int not null default 0,
  detail_calls int not null default 0,
  runs int not null default 0,
  last_run timestamptz,
  last_summary jsonb
);
alter table rv_private.ebay_calls_daily_v1 enable row level security;

-- Names that count as the part's own brand (a maker and its own house brands), and the name to search eBay with.
create table if not exists rv_private.ebay_brand_families_v1 (
  manufacturer text primary key,
  query_name text not null,
  own_pattern text not null,
  market text not null default 'EBAY_US' check (market in ('EBAY_US', 'EBAY_GB'))
);
alter table rv_private.ebay_brand_families_v1 enable row level security;
insert into rv_private.ebay_brand_families_v1 (manufacturer, query_name, own_pattern, market) values
  ('Truck-Lite', 'Truck-Lite', 'truck[\s-]?lite', 'EBAY_US'),
  ('Grote', 'Grote', 'grote', 'EBAY_US'),
  ('Peterson Manufacturing', 'Peterson', 'peterson', 'EBAY_US'),
  ('Optronics', 'Optronics', 'optronics', 'EBAY_US'),
  ('Norcold', 'Norcold', 'norcold', 'EBAY_US'),
  ('Air Lift', 'Air Lift', 'air[\s-]?lift', 'EBAY_US'),
  ('Dexter', 'Dexter', 'dexter', 'EBAY_US'),
  ('UFP', 'UFP', 'ufp|dexter', 'EBAY_US'),
  ('Maxxima', 'Maxxima', 'maxxima', 'EBAY_US'),
  ('Primatronics', 'Primatronics', 'primatronics', 'EBAY_US'),
  ('Thetford', 'Thetford', 'thetford', 'EBAY_US'),
  ('ICON Technologies', 'ICON', 'icon', 'EBAY_US'),
  ('Dometic', 'Dometic', 'dometic|atwood|duo[\s-]?therm', 'EBAY_US'),
  ('Atwood', 'Atwood', 'atwood|dometic', 'EBAY_US'),
  ('Lippert', 'Lippert', 'lippert|lci', 'EBAY_US'),
  ('Lippert Components', 'Lippert', 'lippert|lci', 'EBAY_US'),
  ('Jayco', 'Jayco', 'jayco', 'EBAY_US'),
  ('NBK', 'NBK', 'nbk', 'EBAY_US'),
  ('WFCO', 'WFCO', 'wfco', 'EBAY_US'),
  ('Progressive Dynamics', 'Progressive Dynamics', 'progressive[\s-]?dynamics|progressive', 'EBAY_US'),
  ('Parallax', 'Parallax', 'parallax', 'EBAY_US'),
  ('PowerMax', 'PowerMax', 'power[\s-]?max', 'EBAY_US'),
  ('SHURflo', 'SHURflo', 'shur[\s-]?flo', 'EBAY_US'),
  ('Coleman-Mach', 'Coleman Mach', 'coleman|mach|airxcel', 'EBAY_US'),
  ('Suburban', 'Suburban', 'suburban|airxcel', 'EBAY_US'),
  ('Forest River', 'Forest River', 'forest[\s-]?river', 'EBAY_US'),
  ('Cummins Onan', 'Onan', 'onan|cummins', 'EBAY_US'),
  ('IOTA', 'IOTA', 'iota', 'EBAY_US'),
  ('Maypole', 'Maypole', 'maypole', 'EBAY_GB'),
  ('Truma', 'Truma', 'truma', 'EBAY_GB'),
  ('Whale', 'Whale', 'whale', 'EBAY_GB')
on conflict (manufacturer) do nothing;

-- Regression cases. A rule change is not finished until it has a case (as BoatPartMatch).
create table if not exists rv_private.ebay_validation_cases_v1 (
  id serial primary key,
  manufacturer text not null,
  number text not null,
  part_name text,
  title text not null,
  details jsonb,
  expected text not null,
  note text,
  unique (manufacturer, number, title, expected)
);
alter table rv_private.ebay_validation_cases_v1 enable row level security;

create or replace function rv_private.cpf_re_escape_v1(p text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select regexp_replace(coalesce(p, ''), '([.*+?^${}()|\[\]\\])', '\\\1', 'g')
$$;

create or replace function rv_private.cpf_ebay_query_name_v1(p_manufacturer text) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce((select f.query_name from rv_private.ebay_brand_families_v1 f where f.manufacturer = p_manufacturer),
    nullif(btrim(regexp_replace(p_manufacturer,
      '\s+(manufacturing|technologies|technology|components|industries|products|corporation|corp\.?|company|co\.?|inc\.?|ltd\.?|llc|group|international|usa|uk)\s*$',
      '', 'i')), ''), p_manufacturer)
$$;

create or replace function rv_private.cpf_ebay_brand_pattern_v1(p_manufacturer text) returns text
language sql stable security definer set search_path = '' as $$
  select coalesce((select f.own_pattern from rv_private.ebay_brand_families_v1 f where f.manufacturer = p_manufacturer),
    regexp_replace(rv_private.cpf_re_escape_v1(lower(rv_private.cpf_ebay_query_name_v1(p_manufacturer))), '[\s-]+', '[\s-]?', 'g'))
$$;

-- The part number as written in a title: same characters, optional separators, not inside a longer token.
create or replace function rv_private.cpf_ebay_number_pattern_v1(p_number text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select '(^|[^a-z0-9])' || string_agg(c, '[\s./-]?' order by i) || '($|[^a-z0-9])'
  from unnest(regexp_split_to_array(lower(regexp_replace(coalesce(p_number, ''), '[^A-Za-z0-9]', '', 'g')), '')) with ordinality t(c, i)
  where c <> ''
$$;

create or replace function rv_private.cpf_ebay_volts_v1(p text) returns int[]
language sql immutable parallel safe set search_path = '' as $$
  select coalesce(array_agg(distinct m[1]::int), '{}')
  from regexp_matches(lower(coalesce(p, '')), '(?:^|[^0-9.])(6|12|24|36|48|110|115|120|125|220|230|240)\s?(?:v|volts?|vac|vdc)(?![a-z])', 'g') m
$$;

create or replace function rv_private.cpf_ebay_gas_v1(p text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select case when lower(coalesce(p, '')) ~ '\m(natural gas|ng)\M' and lower(coalesce(p, '')) ~ '\m(propane|lp|lpg)\M' then 'both'
              when lower(coalesce(p, '')) ~ '\m(natural gas)\M' then 'ng'
              when lower(coalesce(p, '')) ~ '\m(propane|lp|lpg)\M' then 'lp' end
$$;

-- Stage 1: title screen. Returns {status, reasons, evidence}.
create or replace function rv_private.cpf_ebay_screen_title_v1(p_manufacturer text, p_number text, p_part_name text, p_title text)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  t text := lower(coalesce(p_title, ''));
  own text := rv_private.cpf_ebay_brand_pattern_v1(p_manufacturer);
  norm text := rv_private.cpf_norm_v1(p_number);
  reasons text[] := '{}';
  quarantine boolean := false; conditional boolean := false; unverified boolean := false;
  others text[]; other_maker text; pv int[]; tv int[]; pg text; tg text;
begin
  if length(norm) < 4 or t !~ rv_private.cpf_ebay_number_pattern_v1(p_number) then
    return jsonb_build_object('status', 'no_match', 'reasons', array['number_absent']);
  end if;

  -- Technical contradictions (always win).
  pv := rv_private.cpf_ebay_volts_v1(p_part_name); tv := rv_private.cpf_ebay_volts_v1(p_title);
  if cardinality(pv) > 0 and cardinality(tv) > 0 and not (tv && pv) then
    quarantine := true; reasons := reasons || 'voltage_mismatch'::text;
  end if;
  pg := rv_private.cpf_ebay_gas_v1(p_part_name); tg := rv_private.cpf_ebay_gas_v1(p_title);
  if pg in ('lp', 'ng') and tg in ('lp', 'ng') and pg <> tg then
    quarantine := true; reasons := reasons || 'gas_type_mismatch'::text;
  end if;

  -- The number cited for compatibility rather than as the product's own.
  if t ~ '\m(fits?|fitting|replaces?|replacing|compatible|compatibility|aftermarket|equivalent|alternative|substitute|interchange(able)?|cross[\s-]?ref(erence)?|non[\s-]?oem|generic|universal|knock[\s-]?off|repl\.?)\M'
     or t ~ '\m(replacement|replacements)\s+(for|of)\M'
     or t ~ '\moem[\s-]?style\M'
     or t ~ ('\mfor\s+(use\s+(with|on|in)\s+)?(an?\s+|the\s+|your\s+)?(' || own || ')\M') then
    conditional := true; reasons := reasons || 'fitment_wording'::text;
  end if;

  select m.name into other_maker
  from rv_private.manufacturers m
  where m.name <> p_manufacturer and length(m.name) >= 5
    and lower(m.name) !~ ('^(' || own || ')')
    and lower(m.name) !~ '^(power|global|elite|premium|classic|universal|standard|pro|max|star|sun|star|best|super|ultra|royal|victory|united|american|national|camper|caravan|trailer|marine|motorhome)$'
    and t ~ ('\m' || regexp_replace(rv_private.cpf_re_escape_v1(lower(m.name)), '[\s-]+', '[\s-]?', 'g') || '\M')
  order by length(m.name) desc limit 1;
  if other_maker is null and t ~ '\m(recpro|kohree|camco|valterra|dinosaur|mofeez|weisen|leisure[\s-]?cam|ultra[\s-]?fab|jr products|rv designer|lasalle|bluestar|xcell|ecotric|kuuma|redline|hopkins|tekonsha|curt|bargman|blazer|anzo|spyder)\M'
     and t !~ ('\m(' || own || ')\M.*\m(' || own || ')\M') and lower(p_manufacturer) !~ '(recpro|camco|valterra|hopkins|tekonsha|curt|bargman|blazer)' then
    other_maker := substring(t from '\m(recpro|kohree|camco|valterra|dinosaur|mofeez|weisen|leisure[\s-]?cam|ultra[\s-]?fab|jr products|rv designer|lasalle|bluestar|xcell|ecotric|kuuma|redline|hopkins|tekonsha|curt|bargman|blazer|anzo|spyder)\M');
  end if;
  if other_maker is not null then conditional := true; reasons := reasons || 'other_maker'::text; end if;

  -- Cross-reference listings carry several part numbers.
  select array_agg(distinct tok) into others
  from (select rv_private.cpf_norm_v1(m[1]) tok from regexp_matches(coalesce(p_title, ''), '([A-Za-z0-9][A-Za-z0-9./-]{3,})', 'g') m) x
  where length(tok) >= 5 and tok ~ '\d{4}' and tok <> norm and position(norm in tok) = 0 and position(tok in norm) = 0
    and tok !~ '^(19|20)\d\d$' and tok !~ '^\d+(V|W|VAC|VDC|BTU|MAH|AH|LBS?|MM|CM|IN|FT|GAL|PSI|RPM|LM|K)$';
  if cardinality(others) >= 2 then conditional := true; reasons := reasons || 'other_part_numbers'::text;
  elsif cardinality(others) = 1 then reasons := reasons || 'one_other_number'::text; end if;

  if t ~ '\m(pack of \d+|\d+\s?-?\s?(pack|pk|pcs|pieces)|lot of \d+|qty\.?\s?:?\s?[2-9]|(set|box|pair|case) of \d+|pair|(\d+|two|three|four)\s?x\s)'
     and lower(coalesce(p_part_name, '')) !~ '\m(pack|pair|set|lot|box|case|pk|pcs)\M' then
    conditional := true; reasons := reasons || 'multi_unit'::text;
  end if;
  if t ~ '\mkit\M' and p_part_name is not null and lower(p_part_name) !~ '\mkits?\M' then
    conditional := true; reasons := reasons || 'kit_for_single_part'::text;
  end if;

  if t !~ ('\m(' || own || ')\M') then unverified := true; reasons := reasons || 'brand_absent'::text; end if;

  return jsonb_build_object(
    'status', case when quarantine then 'quarantined' when conditional then 'conditional_alternative'
                   when unverified then 'unverified' else 'pending_detail' end,
    'reasons', case when quarantine or conditional or unverified then reasons else reasons || 'awaiting_structured_identity'::text end,
    'evidence', jsonb_build_object('other_numbers', coalesce(to_jsonb(others), '[]'::jsonb), 'other_maker', other_maker,
                                   'brand_pattern', own));
end $$;

-- Stage 2: structured identity from the eBay item record (Brand, MPN, GTIN, item specifics).
create or replace function rv_private.cpf_ebay_screen_detail_v1(p_manufacturer text, p_number text, p_part_name text,
  p_brand text, p_mpn text, p_aspects jsonb)
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  own text := rv_private.cpf_ebay_brand_pattern_v1(p_manufacturer);
  norm text := rv_private.cpf_norm_v1(p_number);
  blank text := '^\s*(|-|n/?a|na|none|does not apply|not applicable|unknown|see description)\s*$';
  brands text[]; mpns text[]; reasons text[] := '{}';
  brand_ok boolean; brand_other boolean; mpn_ok boolean; mpn_other boolean;
  pv int[]; av int[]; pg text; ag text;
begin
  select coalesce(array_agg(distinct lower(btrim(b))) filter (where b !~* blank), '{}') into brands
  from (select p_brand b union all
        select a->>'value' from jsonb_array_elements(coalesce(p_aspects, '[]'::jsonb)) a where a->>'name' ~* '^\s*(brand|manufacturer)\s*$') x
  where b is not null;
  select coalesce(array_agg(distinct rv_private.cpf_norm_v1(m)) filter (where m !~* blank and rv_private.cpf_norm_v1(m) <> ''), '{}') into mpns
  from (select regexp_split_to_table(coalesce(v, ''), '\s*[,;|]\s*|\s+/\s+') m
        from (select p_mpn v union all
              select a->>'value' from jsonb_array_elements(coalesce(p_aspects, '[]'::jsonb)) a
              where a->>'name' ~* '^\s*(mpn|manufacturer part number)\s*$') y) x;

  brand_ok := exists (select 1 from unnest(brands) b where b ~ ('\m(' || own || ')\M'));
  brand_other := exists (select 1 from unnest(brands) b where b !~ ('\m(' || own || ')\M'));
  mpn_ok := norm = any (mpns);
  mpn_other := cardinality(mpns) > 0 and not mpn_ok;

  pv := rv_private.cpf_ebay_volts_v1(p_part_name);
  select rv_private.cpf_ebay_volts_v1(string_agg(a->>'value', ' ')) into av
  from jsonb_array_elements(coalesce(p_aspects, '[]'::jsonb)) a where a->>'name' ~* 'volt';
  if cardinality(pv) > 0 and cardinality(av) > 0 and not (av && pv) then reasons := reasons || 'structured_voltage_mismatch'::text; end if;
  pg := rv_private.cpf_ebay_gas_v1(p_part_name);
  select rv_private.cpf_ebay_gas_v1(string_agg(a->>'value', ' ')) into ag
  from jsonb_array_elements(coalesce(p_aspects, '[]'::jsonb)) a where a->>'name' ~* '(fuel|gas)';
  if pg in ('lp', 'ng') and ag in ('lp', 'ng') and pg <> ag then reasons := reasons || 'structured_gas_mismatch'::text; end if;
  if cardinality(reasons) > 0 then
    return jsonb_build_object('status', 'quarantined', 'reasons', reasons, 'brands', brands, 'mpns', mpns);
  end if;

  if brand_other and not brand_ok then
    return jsonb_build_object('status', 'conditional_alternative', 'reasons', array['structured_brand_other'], 'brands', brands, 'mpns', mpns);
  end if;
  if mpn_other then
    return jsonb_build_object('status', 'conditional_alternative', 'reasons', array['structured_mpn_other'], 'brands', brands, 'mpns', mpns);
  end if;
  if not brand_ok and not mpn_ok then
    return jsonb_build_object('status', 'unverified', 'reasons', array['no_structured_identity'], 'brands', brands, 'mpns', mpns);
  end if;
  return jsonb_build_object('status', 'exact_product',
    'reasons', array[case when brand_ok and mpn_ok then 'brand_and_mpn_match' when brand_ok then 'brand_match_mpn_absent'
                          else 'mpn_match_brand_from_title' end],
    'brands', brands, 'mpns', mpns);
end $$;

-- Validate one stored offer (both stages) and record the decision with its evidence.
create or replace function rv_private.cpf_ebay_validate_offer_v1(p_part_id uuid, p_marketplace text, p_item_id text) returns text
language plpgsql security definer set search_path = '' as $$
declare o rv_private.ebay_offers_v1; p record; d rv_private.ebay_item_details_v1; s1 jsonb; s2 jsonb; v_status text;
begin
  select * into o from rv_private.ebay_offers_v1 where part_id = p_part_id and marketplace = p_marketplace and item_id = p_item_id;
  if not found then return null; end if;
  select pt.exact_number number, m.name manufacturer, pt.name part_name into p
  from rv_private.parts pt join rv_private.manufacturers m on m.id = pt.manufacturer_id where pt.id = p_part_id;
  s1 := rv_private.cpf_ebay_screen_title_v1(p.manufacturer, p.number, p.part_name, o.title);
  v_status := s1->>'status';
  if v_status = 'pending_detail' then
    select * into d from rv_private.ebay_item_details_v1 where marketplace = p_marketplace and item_id = p_item_id
      and error is null and fetched_at > now() - interval '14 days';
    if found then
      s2 := rv_private.cpf_ebay_screen_detail_v1(p.manufacturer, p.number, p.part_name, d.brand, d.mpn, d.aspects);
      v_status := s2->>'status';
    end if;
  end if;
  update rv_private.ebay_offers_v1 set
    validation_status = v_status,
    validation_reasons = case when s2 is null then array(select jsonb_array_elements_text(coalesce(s1->'reasons', '[]'::jsonb)))
                         else array_remove(array(select jsonb_array_elements_text(coalesce(s1->'reasons', '[]'::jsonb))), 'awaiting_structured_identity')
                              || array(select jsonb_array_elements_text(s2->'reasons')) end,
    validation_evidence = jsonb_build_object('title', s1, 'detail', s2,
      'item', case when d.item_id is not null then jsonb_build_object('brand', d.brand, 'mpn', d.mpn, 'gtin', d.gtin) end),
    validated_at = now()
  where part_id = p_part_id and marketplace = p_marketplace and item_id = p_item_id;
  return v_status;
end $$;

create or replace function rv_private.cpf_ebay_revalidate_v1() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r record; n int := 0;
begin
  for r in select part_id, marketplace, item_id from rv_private.ebay_offers_v1 loop
    perform rv_private.cpf_ebay_validate_offer_v1(r.part_id, r.marketplace, r.item_id); n := n + 1;
  end loop;
  return jsonb_build_object('revalidated', n);
end $$;

create or replace function rv_private.cpf_ebay_run_tests_v1()
returns table (id int, manufacturer text, number text, title text, expected text, got text, pass boolean)
language sql stable security definer set search_path = '' as $$
  select c.id, c.manufacturer, c.number, c.title, c.expected, x.got, x.got = c.expected
  from rv_private.ebay_validation_cases_v1 c
  cross join lateral (select rv_private.cpf_ebay_screen_title_v1(c.manufacturer, c.number, c.part_name, c.title)->>'status' s1) a
  cross join lateral (select case when a.s1 = 'pending_detail' and c.details is not null then
      rv_private.cpf_ebay_screen_detail_v1(c.manufacturer, c.number, c.part_name, c.details->>'brand', c.details->>'mpn', c.details->'aspects')->>'status'
      else a.s1 end got) x
  order by c.id
$$;

insert into rv_private.ebay_validation_cases_v1 (manufacturer, number, part_name, title, details, expected, note) values
  ('Grote', '41160', null, 'Grote 41160 Red SuperNova 4" Round LED Stop Tail Turn Light', null, 'pending_detail', 'own listing waits for item record'),
  ('Grote', '41160', null, 'Grote 41160 Red SuperNova 4" Round LED Stop Tail Turn Light', '{"brand":"Grote","mpn":"41160"}', 'exact_product', 'brand and MPN match'),
  ('Grote', '41160', null, 'Grote 41160 Red 4" LED Stop Tail Light', '{"brand":"Grote","mpn":"Does Not Apply"}', 'exact_product', 'MPN not given'),
  ('Grote', '41160', null, 'Grote 41160 Red 4" LED Stop Tail Light', '{"brand":"Unbranded","mpn":"41160"}', 'conditional_alternative', 'unbranded item record'),
  ('Grote', '41160', null, 'Grote 41160 Red Round LED Stop Tail Light', '{"brand":"Grote","mpn":"41160-5"}', 'conditional_alternative', 'MPN is another number'),
  ('Grote', '41160', null, 'Grote 41160 Red 4" LED Stop Tail Light', '{"brand":null,"mpn":null,"aspects":[]}', 'unverified', 'no structured identity'),
  ('Grote', '41160', null, 'Red LED stop tail light replaces Grote 41160', null, 'conditional_alternative', 'fitment wording'),
  ('Grote', '41160', null, 'Optronics STL13RB red LED stop tail light Grote 41160', null, 'conditional_alternative', 'another maker named'),
  ('Grote', '41160', null, 'Grote 41160 Red LED Stop Turn Tail Light (Pack of 2)', null, 'conditional_alternative', 'multipack'),
  ('Grote', '41160', null, 'Grote 41160 Red LED Stop Tail Light Pair', null, 'conditional_alternative', 'pair'),
  ('Grote', '41160', null, '41160 red stop tail light 4 inch round', null, 'unverified', 'brand absent'),
  ('Grote', '41160', null, 'Grote 41161 Red LED Stop Tail Light', null, 'no_match', 'different number'),
  ('Grote', '41160', null, 'Grote 411605 Red LED Stop Tail Light', null, 'no_match', 'number inside a longer token'),
  ('Grote', '41160', null, 'Grote 41160 / 40272 / 60052 red stop tail', null, 'conditional_alternative', 'cross-reference list'),
  ('Dometic', '3313107.000', null, 'Dometic 3313107.000 refrigerator door hinge', null, 'pending_detail', 'separator in the number'),
  ('Dometic', '3313107.000', null, 'Door hinge for Dometic 3313107.000 RV fridge', null, 'conditional_alternative', '"for <brand>" fitment'),
  ('Dometic', '91447', null, 'Atwood 91447 Dometic water heater control board', '{"brand":"Atwood","mpn":"91447"}', 'exact_product', 'Atwood is Dometic''s own brand'),
  ('Dometic', '91447', null, 'Atwood 91447 water heater board', '{"brand":"Dinosaur Electronics","mpn":"UIB S"}', 'conditional_alternative', 'aftermarket maker in item record'),
  ('SHURflo', '4008-101-E65', '12V water pump', 'SHURflo 4008-101-E65 120V AC water pump', null, 'quarantined', 'voltage contradicts the part'),
  ('SHURflo', '4008-101-E65', '12V water pump', 'SHURflo 4008-101-E65 3.0 GPM 12V pump', '{"brand":"SHURflo","mpn":"4008-101-E65","aspects":[{"name":"Voltage","value":"24 V"}]}', 'quarantined', 'item specifics voltage contradicts the part'),
  ('Suburban', '520814', 'Propane gas valve', 'Suburban 520814 natural gas valve', null, 'quarantined', 'gas type contradicts the part'),
  ('Norcold', '632304', null, 'Norcold 632304 Refrigerator Power Board RV OEM', '{"brand":"Norcold","mpn":"632304"}', 'exact_product', 'OEM wording is not fitment'),
  ('Norcold', '632304', null, 'Norcold 632304 compatible power board aftermarket', null, 'conditional_alternative', 'aftermarket wording'),
  ('Lippert', '369573', null, 'LCI Lippert 369573 slide out motor', '{"brand":"Lippert Components","mpn":"369573"}', 'exact_product', 'LCI is Lippert'),
  ('Lippert', '369573', 'Slide-out motor', 'Lippert 369573 slide out motor kit', null, 'conditional_alternative', 'kit for a single part')
on conflict do nothing;

-- Token check for the matcher.
create or replace function rv_private.cpf_ebay_token_ok_v1(p_token text) returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce(length(p_token) between 32 and 200, false) and exists (
    select 1 from rv_private.site_policy_v1
    where id and ebay_enabled and ebay_token_sha256 is not null
      and ebay_token_sha256 = encode(sha256(convert_to(p_token, 'UTF8')), 'hex'))
$$;

create or replace function rv_private.cpf_ebay_calls_left_v1() returns int
language sql stable security definer set search_path = '' as $$
  select greatest(0, p.ebay_daily_call_cap - coalesce((select c.search_calls + c.detail_calls from rv_private.ebay_calls_daily_v1 c where c.day = current_date), 0))
  from rv_private.site_policy_v1 p where p.id
$$;

-- Parts to search next. Until the target is reached: parts on published pages (the page part or a replacement shown on
-- one), one brand at a time in turn, never searched in the last 30 days. After it: refresh parts that already have an
-- exact listing. Short, ambiguous numbers are never searched.
create or replace function public.cpf_ebay_batch_v1(p_token text, p_limit int) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare pol rv_private.site_policy_v1; v_left int; v_n int; v_have int; v jsonb;
begin
  if not rv_private.cpf_ebay_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  select * into pol from rv_private.site_policy_v1 where id;
  v_left := rv_private.cpf_ebay_calls_left_v1();
  v_n := least(greatest(coalesce(p_limit, 0), 0), pol.ebay_parts_per_run, v_left / 3);
  select count(distinct part_id) into v_have from rv_private.ebay_offers_v1
  where validation_status = 'exact_product' and active and last_seen > now() - pol.ebay_offer_max_age;
  insert into rv_private.ebay_calls_daily_v1 (day, runs, last_run) values (current_date, 1, now())
  on conflict (day) do update set runs = rv_private.ebay_calls_daily_v1.runs + 1, last_run = now();
  if v_n <= 0 then
    return jsonb_build_object('parts', '[]'::jsonb, 'calls_left', v_left, 'have', v_have, 'target', pol.ebay_target_parts,
      'details', least(pol.ebay_details_per_run, v_left));
  end if;

  with shown as (
    select l.other_part_id part_id, count(*) n from rv_private.site_links_v1 l
    join rv_private.site_pages_v1 pg on pg.part_id = l.page_part_id
    where l.trust = 'verified' and l.citable group by 1
    union all select part_id, 1 from rv_private.site_pages_v1),
  cand as (
    select sp.part_id, sp.manufacturer, sp.number, sp.norm, sum(s.n) weight,
           max(ck.checked_at) last_checked,
           bool_or(e.part_id is not null) has_exact
    from shown s
    join rv_private.site_parts_v1 sp on sp.part_id = s.part_id
    left join rv_private.ebay_checks_v1 ck on ck.part_id = sp.part_id
    left join lateral (select x.part_id from rv_private.ebay_offers_v1 x where x.part_id = sp.part_id
                       and x.validation_status = 'exact_product' and x.active limit 1) e on true
    where (length(sp.norm) >= 5 or (length(sp.norm) = 4 and sp.norm ~ '[A-Z]' and sp.norm ~ '[0-9]'))
      and sp.norm ~ '[0-9]'
    group by 1, 2, 3, 4),
  todo as (
    select c.*, row_number() over (partition by c.manufacturer order by c.weight desc, c.number) brand_rank
    from cand c
    where case when v_have < pol.ebay_target_parts
               then c.last_checked is null or c.last_checked < now() - interval '30 days'
               else c.has_exact and c.last_checked < now() - pol.ebay_recheck_after end),
  brands as (select manufacturer, sum(weight) w from cand group by 1),
  pick as (select t.*, b.w from todo t join brands b on b.manufacturer = t.manufacturer
           order by t.brand_rank, b.w desc, t.number limit v_n)
  select coalesce(jsonb_agg(jsonb_build_object(
           'part_id', p.part_id, 'manufacturer', p.manufacturer, 'number', p.number, 'norm', p.norm,
           'query', left(rv_private.cpf_ebay_query_name_v1(p.manufacturer) || ' ' || p.number, 100),
           'market', coalesce(f.market,
              case when exists (select 1 from rv_private.site_links_v1 l where l.page_part_id = p.part_id
                                and l.market ~* '(^|\W)(uk|gb|eu|europe|european)(\W|$)') then 'EBAY_GB' else 'EBAY_US' end))
         order by p.brand_rank, p.w desc), '[]'::jsonb) into v
  from pick p
  left join rv_private.ebay_brand_families_v1 f on f.manufacturer = p.manufacturer;

  return jsonb_build_object('parts', v, 'calls_left', v_left, 'have', v_have, 'target', pol.ebay_target_parts,
    'details', least(pol.ebay_details_per_run, greatest(v_left - v_n, 0)));
end $$;

-- Store one search result. Candidates are listings whose title carries the number; the database decides the rest.
create or replace function public.cpf_ebay_save_v1(p_token text, p_part_id uuid, p_marketplace text, p_results int,
  p_offers jsonb, p_error text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare o jsonb; n int := 0; s text; v jsonb := '{}'::jsonb;
begin
  if not rv_private.cpf_ebay_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  if p_marketplace not in ('EBAY_US', 'EBAY_GB') or not exists (select 1 from rv_private.parts where id = p_part_id) then
    return jsonb_build_object('error', 'bad_request');
  end if;
  insert into rv_private.ebay_calls_daily_v1 (day, search_calls) values (current_date, 1)
  on conflict (day) do update set search_calls = rv_private.ebay_calls_daily_v1.search_calls + 1;
  insert into rv_private.ebay_checks_v1 (part_id, marketplace, checked_at, results, candidates, error)
  values (p_part_id, p_marketplace, now(), p_results,
          case when jsonb_typeof(p_offers) = 'array' then jsonb_array_length(p_offers) end, left(p_error, 250))
  on conflict (part_id, marketplace) do update set checked_at = excluded.checked_at, results = excluded.results,
    candidates = excluded.candidates, error = excluded.error;
  if p_error is not null or jsonb_typeof(p_offers) <> 'array' then return jsonb_build_object('saved', 0); end if;

  update rv_private.ebay_offers_v1 set active = false where part_id = p_part_id and marketplace = p_marketplace;
  for o in select * from jsonb_array_elements(p_offers) limit 50 loop
    continue when coalesce(o->>'item_id', '') !~ '^v1\|\d{6,20}\|\d{1,20}$' or coalesce(o->>'title', '') = '';
    continue when coalesce(o->>'item_url', '') !~ '^https://(www\.)?ebay\.(com|co\.uk)/';
    insert into rv_private.ebay_offers_v1 (part_id, marketplace, item_id, title, price, currency, condition, image_url,
      item_url, affiliate_url, first_seen, last_seen, active)
    values (p_part_id, p_marketplace, o->>'item_id', left(o->>'title', 300),
            case when coalesce(o->>'price', '') ~ '^\d{1,7}(\.\d{1,2})?$' then (o->>'price')::numeric end,
            case when coalesce(o->>'currency', '') ~ '^[A-Z]{3}$' then o->>'currency' end,
            left(o->>'condition', 60),
            case when coalesce(o->>'image_url', '') ~ '^https://i\.ebayimg\.com/' then left(o->>'image_url', 500) end,
            left(o->>'item_url', 1000),
            case when coalesce(o->>'affiliate_url', '') ~ '^https://(www\.)?ebay\.(com|co\.uk)/' then left(o->>'affiliate_url', 1500) end,
            now(), now(), true)
    on conflict (part_id, marketplace, item_id) do update set title = excluded.title, price = excluded.price,
      currency = excluded.currency, condition = excluded.condition, image_url = excluded.image_url,
      item_url = excluded.item_url, affiliate_url = coalesce(excluded.affiliate_url, rv_private.ebay_offers_v1.affiliate_url),
      last_seen = now(), active = true;
    s := rv_private.cpf_ebay_validate_offer_v1(p_part_id, p_marketplace, o->>'item_id');
    v := jsonb_set(v, array[s], to_jsonb(coalesce((v->>s)::int, 0) + 1));
    n := n + 1;
  end loop;
  return jsonb_build_object('saved', n, 'statuses', v);
end $$;

-- Item records to fetch: title-screen survivors only, the 2 cheapest per part and market, not fetched in 14 days.
create or replace function public.cpf_ebay_detail_queue_v1(p_token text, p_limit int) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v jsonb; v_n int;
begin
  if not rv_private.cpf_ebay_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  v_n := least(greatest(coalesce(p_limit, 0), 0), 60, rv_private.cpf_ebay_calls_left_v1());
  select coalesce(jsonb_agg(jsonb_build_object('marketplace', q.marketplace, 'item_id', q.item_id) order by q.last_seen desc), '[]'::jsonb) into v
  from (
    select * from (
      select distinct on (o.marketplace, o.item_id) o.marketplace, o.item_id, o.last_seen
      from (select o.*, row_number() over (partition by o.part_id, o.marketplace order by o.price nulls last, o.item_id) rk
            from rv_private.ebay_offers_v1 o where o.active and o.validation_status = 'pending_detail') o
      left join rv_private.ebay_item_details_v1 d on d.marketplace = o.marketplace and d.item_id = o.item_id
      where o.rk <= 2 and (d.item_id is null or d.fetched_at < now() - interval '14 days')
      order by o.marketplace, o.item_id, o.last_seen desc) z
    order by z.last_seen desc
    limit v_n) q;
  return jsonb_build_object('items', v);
end $$;

create or replace function public.cpf_ebay_detail_save_v1(p_token text, p_marketplace text, p_item_id text, p_brand text,
  p_mpn text, p_gtin text, p_aspects jsonb, p_error text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r record; v jsonb := '{}'::jsonb; s text;
begin
  if not rv_private.cpf_ebay_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  if not exists (select 1 from rv_private.ebay_offers_v1 where marketplace = p_marketplace and item_id = p_item_id) then
    return jsonb_build_object('error', 'unknown_item');
  end if;
  insert into rv_private.ebay_calls_daily_v1 (day, detail_calls) values (current_date, 1)
  on conflict (day) do update set detail_calls = rv_private.ebay_calls_daily_v1.detail_calls + 1;
  insert into rv_private.ebay_item_details_v1 (marketplace, item_id, brand, mpn, gtin, aspects, fetched_at, error)
  values (p_marketplace, p_item_id, left(p_brand, 120), left(p_mpn, 200), left(p_gtin, 40),
          case when jsonb_typeof(p_aspects) = 'array' then p_aspects end, now(), left(p_error, 250))
  on conflict (marketplace, item_id) do update set brand = excluded.brand, mpn = excluded.mpn, gtin = excluded.gtin,
    aspects = excluded.aspects, fetched_at = excluded.fetched_at, error = excluded.error;
  for r in select part_id from rv_private.ebay_offers_v1 where marketplace = p_marketplace and item_id = p_item_id loop
    s := rv_private.cpf_ebay_validate_offer_v1(r.part_id, p_marketplace, p_item_id);
    v := jsonb_set(v, array[s], to_jsonb(coalesce((v->>s)::int, 0) + 1));
  end loop;
  return jsonb_build_object('statuses', v);
end $$;

create or replace function public.cpf_ebay_run_done_v1(p_token text, p_summary jsonb) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not rv_private.cpf_ebay_token_ok_v1(p_token) then return; end if;
  update rv_private.ebay_calls_daily_v1 set last_summary = case when jsonb_typeof(p_summary) = 'object' then p_summary end
  where day = current_date;
end $$;

revoke all on function public.cpf_ebay_batch_v1(text, int) from public;
revoke all on function public.cpf_ebay_save_v1(text, uuid, text, int, jsonb, text) from public;
revoke all on function public.cpf_ebay_detail_queue_v1(text, int) from public;
revoke all on function public.cpf_ebay_detail_save_v1(text, text, text, text, text, text, jsonb, text) from public;
revoke all on function public.cpf_ebay_run_done_v1(text, jsonb) from public;
grant execute on function public.cpf_ebay_batch_v1(text, int) to anon, authenticated;
grant execute on function public.cpf_ebay_save_v1(text, uuid, text, int, jsonb, text) to anon, authenticated;
grant execute on function public.cpf_ebay_detail_queue_v1(text, int) to anon, authenticated;
grant execute on function public.cpf_ebay_detail_save_v1(text, text, text, text, text, text, jsonb, text) to anon, authenticated;
grant execute on function public.cpf_ebay_run_done_v1(text, jsonb) to anon, authenticated;
revoke all on function rv_private.cpf_ebay_token_ok_v1(text) from public, anon, authenticated;
revoke all on function rv_private.cpf_ebay_validate_offer_v1(uuid, text, text) from public, anon, authenticated;
revoke all on function rv_private.cpf_ebay_revalidate_v1() from public, anon, authenticated;

-- Serving: the best exact listing per part and market (new before used, then cheapest), seen within ebay_offer_max_age.
create or replace function rv_private.cpf_refresh_ebay_listings_v1() returns int
language plpgsql security definer set search_path = '' as $$
declare pol rv_private.site_policy_v1; n int;
begin
  select * into pol from rv_private.site_policy_v1 where id;
  delete from rv_private.site_listings_v1 where store in ('ebay-us', 'ebay-uk');
  if not pol.ebay_enabled then return 0; end if;
  insert into rv_private.site_listings_v1 (part_id, store, seller, title, url, fetched_at, price, currency, condition, image_url)
  select distinct on (o.part_id, o.marketplace) o.part_id,
         case o.marketplace when 'EBAY_GB' then 'ebay-uk' else 'ebay-us' end,
         case o.marketplace when 'EBAY_GB' then 'eBay UK' else 'eBay US' end,
         left(o.title, 200), coalesce(o.affiliate_url, o.item_url), o.last_seen, o.price, o.currency, o.condition, o.image_url
  from rv_private.ebay_offers_v1 o
  join rv_private.site_parts_v1 sp on sp.part_id = o.part_id
  where o.active and o.validation_status = 'exact_product' and o.last_seen > now() - pol.ebay_offer_max_age
    and coalesce(o.affiliate_url, o.item_url) ~ '^https://(www\.)?ebay\.(com|co\.uk)/'
  order by o.part_id, o.marketplace, (o.condition ~* '^new') desc nulls last, o.price nulls last, o.item_id
  on conflict (part_id, store) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;
revoke all on function rv_private.cpf_refresh_ebay_listings_v1() from public, anon, authenticated;

create or replace function rv_private.cpf_listings_json_v1(p_part_id uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('store', l.store, 'seller', l.seller, 'title', l.title,
           'host', substring(l.url from '^https://([^/:]+)'),
           'marketplace', l.store like 'ebay-%',
           'price', l.price, 'currency', l.currency, 'condition', l.condition, 'image_url', l.image_url,
           'checked_at', case when l.store like 'ebay-%' then l.fetched_at end)
         order by (l.store like 'ebay-%') desc, l.store), '[]'::jsonb)
  from rv_private.site_listings_v1 l
  where l.part_id = p_part_id
$$;

-- Matcher token: generated here, kept in Vault for the scheduler, only its hash in the policy.
do $$
declare v_tok text;
begin
  if not exists (select 1 from vault.secrets where name = 'cpf_ebay_matcher_token_v1') then
    perform vault.create_secret(encode(extensions.gen_random_bytes(32), 'hex'), 'cpf_ebay_matcher_token_v1',
      'CamperPartFinder eBay matcher token (cpf-ebay-matcher in the BoatPartMatch project); hash in site_policy_v1');
  end if;
  select decrypted_secret into v_tok from vault.decrypted_secrets where name = 'cpf_ebay_matcher_token_v1';
  update rv_private.site_policy_v1 set ebay_token_sha256 = encode(sha256(convert_to(v_tok, 'UTF8')), 'hex') where id;
end $$;

-- Twice an hour, between the marine matcher's runs (:09 and :39).
select cron.schedule('cpf-ebay-matcher-v1', '23,53 * * * *', $cron$
  select net.http_post(
    url := 'https://xsbdogruzwuoyqbwegnw.supabase.co/functions/v1/cpf-ebay-matcher',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-cpf-ebay-token', (select decrypted_secret from vault.decrypted_secrets where name = 'cpf_ebay_matcher_token_v1')),
    body := '{}'::jsonb,
    timeout_milliseconds := 150000)
$cron$);

create or replace view rv_private.ebay_report_v1 as
select (select count(distinct part_id) from rv_private.ebay_offers_v1 where validation_status = 'exact_product' and active) parts_with_exact_listing,
       (select ebay_target_parts from rv_private.site_policy_v1 where id) target,
       (select count(*) from rv_private.ebay_checks_v1) parts_searched,
       (select count(*) from rv_private.ebay_checks_v1 where error is not null) search_errors,
       (select jsonb_object_agg(validation_status, n) from (select validation_status, count(*) n from rv_private.ebay_offers_v1 group by 1) s) offers_by_status,
       (select jsonb_agg(c order by c.day desc) from (select * from rv_private.ebay_calls_daily_v1 order by day desc limit 3) c) calls;
