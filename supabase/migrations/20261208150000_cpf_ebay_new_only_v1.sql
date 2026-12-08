-- eBay listings on CamperPartFinder: brand-new only (Larry, 8 Dec 2026). Previously "New" was only preferred, and a
-- brand+MPN-matched Used listing outranked a New one, so 18 Used and 28 "New other / open box / with tags" listings
-- were shown. Now only listings whose eBay condition is exactly "New" (brand-new, unused, unopened) are served.
create or replace function rv_private.cpf_refresh_ebay_listings_v1()
returns integer language plpgsql security definer set search_path to '' as $function$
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
    and o.condition = 'New'
    and coalesce(o.affiliate_url, o.item_url) ~ '^https://(www\.)?ebay\.(com|co\.uk)/'
  order by o.part_id, o.marketplace, ('brand_and_mpn_match' = any (o.validation_reasons)) desc, o.price nulls last, o.item_id
  on conflict (part_id, store) do nothing;
  get diagnostics n = row_count;
  return n;
end $function$;

select rv_private.cpf_refresh_ebay_listings_v1();
