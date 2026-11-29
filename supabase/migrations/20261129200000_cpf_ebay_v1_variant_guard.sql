-- eBay validation v1.1 (29 Nov 2026, ClaudeL), after the first live run: a number followed by a joined suffix is a
-- different part (Peterson 163A-MV is not Peterson 163A; Grote 64H01-5 is not 64H01). Stage 1 now treats it as
-- no_match instead of relying on the item record to catch it. Plus a readable title for one more private-copy source.
create or replace function rv_private.cpf_ebay_number_pattern_v1(p_number text) returns text
language sql immutable parallel safe set search_path = '' as $$
  select '(^|[^a-z0-9])' || string_agg(c, '[\s./-]?' order by i) || '($|[^a-z0-9./-]|[./-]($|[^a-z0-9]))'
  from unnest(regexp_split_to_array(lower(regexp_replace(coalesce(p_number, ''), '[^A-Za-z0-9]', '', 'g')), '')) with ordinality t(c, i)
  where c <> ''
$$;
insert into rv_private.ebay_validation_cases_v1 (manufacturer, number, part_name, title, details, expected, note) values
  ('Peterson Manufacturing', '163A', null, 'Peterson 163A-MV Amber LED Marker Clearance Light Round 2.5"', null, 'no_match', 'joined suffix is another part'),
  ('Grote', '64H01', null, 'Grote 64H01-5 LED Flood Light', null, 'no_match', 'joined suffix is another part'),
  ('Truck-Lite', '10202R', null, 'Marker lamp by Truck-Lite: 10202R.', null, 'pending_detail', 'sentence punctuation after the number')
on conflict do nothing;
insert into rv_private.site_source_labels_v1 (source_id, label) values
  ('dometic-anywhere-rv-catalog-2025-fridge-upgrade', 'Dometic Anywhere RV catalogue 2025 (fridge upgrades)')
on conflict (source_id) do nothing;
select rv_private.cpf_ebay_revalidate_v1();

-- Serving order: best evidence first (brand and MPN both matched), then plain "New", other new conditions, cheapest.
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
  order by o.part_id, o.marketplace, ('brand_and_mpn_match' = any (o.validation_reasons)) desc,
           (o.condition = 'New') desc, (o.condition ~* '^new') desc nulls last, o.price nulls last, o.item_id
  on conflict (part_id, store) do nothing;
  get diagnostics n = row_count;
  return n;
end $$;
-- pg_net accepts exactly "application/json" (found when IndexNow was switched on, 29 Nov 2026).
-- Live fix applied with: create or replace rv_private.cpf_indexnow_submit_v1 (header changed); see 20261129180000.
