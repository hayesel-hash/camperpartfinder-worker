-- Expose only already-verified GB rows; no queue, price, policy or eBay changes.
-- Existing grants and token check remain unchanged. No tags are stored in the database.
begin;
set local lock_timeout = '3s';
CREATE OR REPLACE FUNCTION rv_private.cpf_listings_json_v1(p_part_id uuid)
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
  select coalesce(jsonb_agg(x.listing order by x.rank,x.store),'[]'::jsonb)
  from (
    select 1 as rank,'amazon-us' as store,jsonb_build_object(
      'store','amazon-us','seller','Amazon US','host','www.amazon.com',
      'market','US','asin',a.asin,'checked_at',a.verified_at) listing
    from rv_private.cpf_amazon_products a where a.part_id=p_part_id and a.market='US'
    union all
    select 1,'amazon-uk',jsonb_build_object(
      'store','amazon-uk','seller','Amazon UK','host','www.amazon.co.uk',
      'market','GB','asin',a.asin,'checked_at',a.verified_at)
    from rv_private.cpf_amazon_products a
    where a.part_id=p_part_id and a.market='GB' and a.verified_at is not null and a.asin ~ '^[A-Z0-9]{10},jsonb_build_object('store','amazon-us','seller','Amazon US',
      'host','www.amazon.com','market','US','asin',l.asin)
    from rv_private.cpf_amazon_legacy l where l.part_id=p_part_id
      and not exists (select 1 from rv_private.cpf_amazon_products a where a.part_id=p_part_id and a.market='US')
    union all
    select case when l.store like 'ebay-%' then 2 else 3 end,l.store,
      jsonb_build_object('store',l.store,'seller',l.seller,'title',l.title,
        'host',substring(l.url from '^https://([^/:]+)'),'marketplace',l.store like 'ebay-%',
        'price',l.price,'currency',l.currency,'condition',l.condition,'image_url',l.image_url,
        'checked_at',case when l.store like 'ebay-%' then l.fetched_at end)
    from rv_private.site_listings_v1 l where l.part_id=p_part_id
  ) x
$function$
    union all
    select 1,'amazon-us',jsonb_build_object('store','amazon-us','seller','Amazon US',
      'host','www.amazon.com','market','US','asin',l.asin)
    from rv_private.cpf_amazon_legacy l where l.part_id=p_part_id
      and not exists (select 1 from rv_private.cpf_amazon_products a where a.part_id=p_part_id and a.market='US')
    union all
    select case when l.store like 'ebay-%' then 2 else 3 end,l.store,
      jsonb_build_object('store',l.store,'seller',l.seller,'title',l.title,
        'host',substring(l.url from '^https://([^/:]+)'),'marketplace',l.store like 'ebay-%',
        'price',l.price,'currency',l.currency,'condition',l.condition,'image_url',l.image_url,
        'checked_at',case when l.store like 'ebay-%' then l.fetched_at end)
    from rv_private.site_listings_v1 l where l.part_id=p_part_id
  ) x
$function$;
CREATE OR REPLACE FUNCTION public.cpf_go_v1(p_token text, p_store text, p_part_id uuid, p_agent text, p_origin text, p_country text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_url text;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  if p_store = 'amazon-uk' then
    select 'https://www.amazon.co.uk/dp/' || a.asin into v_url
    from rv_private.cpf_amazon_products a
    where a.part_id=p_part_id and a.market='GB' and a.verified_at is not null and a.asin ~ '^[A-Z0-9]{10}
  if v_url is null then return jsonb_build_object('error', 'not_found'); end if;
  insert into rv_private.site_clicks_daily_v1 (day, store, part_id, agent, origin, country, n)
  values (current_date, rv_private.cpf_label_v1(p_store), p_part_id, rv_private.cpf_label_v1(p_agent),
          rv_private.cpf_label_v1(p_origin, 12), coalesce(nullif(upper(left(regexp_replace(coalesce(p_country, ''), '[^A-Za-z]', '', 'g'), 2)), ''), '--'), 1)
  on conflict (day, store, part_id, agent, origin, country) do update set n = rv_private.site_clicks_daily_v1.n + 1;
  return jsonb_build_object('url', v_url);
end $function$
    order by a.verified_at desc, a.asin limit 1;
  else
    select l.url into v_url from rv_private.site_listings_v1 l where l.store = p_store and l.part_id = p_part_id;
  end if;
  if v_url is null then return jsonb_build_object('error', 'not_found'); end if;
  insert into rv_private.site_clicks_daily_v1 (day, store, part_id, agent, origin, country, n)
  values (current_date, rv_private.cpf_label_v1(p_store), p_part_id, rv_private.cpf_label_v1(p_agent),
          rv_private.cpf_label_v1(p_origin, 12), coalesce(nullif(upper(left(regexp_replace(coalesce(p_country, ''), '[^A-Za-z]', '', 'g'), 2)), ''), '--'), 1)
  on conflict (day, store, part_id, agent, origin, country) do update set n = rv_private.site_clicks_daily_v1.n + 1;
  return jsonb_build_object('url', v_url);
end $function$;
commit;
