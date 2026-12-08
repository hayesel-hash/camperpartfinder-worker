-- Photo search (8 Dec 2026): exact match of part numbers / barcodes read from a visitor's photo (on their own phone;
-- no image reaches us) against published parts. Additive only. Counts against the per-network search limit.
-- Rollback: drop function public.cpf_photo_match_v1(text, text, boolean, text[], text[]);
create or replace function public.cpf_photo_match_v1(p_token text, p_client_ip text, p_search_bot boolean, p_numbers text[], p_gtins text[] default '{}')
returns jsonb language plpgsql security definer set search_path to '' as $function$
declare v jsonb;
begin
  if not rv_private.cpf_token_ok_v1(p_token) then return jsonb_build_object('error', 'forbidden'); end if;
  if not rv_private.cpf_rate_ok_v1(p_client_ip, p_search_bot, 'search') then return jsonb_build_object('error', 'rate_limited'); end if;
  with c as (
    select distinct rv_private.cpf_norm_v1(x) n
    from unnest((coalesce(p_numbers, '{}'::text[]))[1:15]) x),
  g as (
    select distinct ltrim(regexp_replace(x, '[^0-9]', '', 'g'), '0') g
    from unnest((coalesce(p_gtins, '{}'::text[]))[1:5]) x where regexp_replace(x, '[^0-9]', '', 'g') ~ '^([0-9]{8}|[0-9]{12,14})$'),
  hits as (
    select sp.part_id, 'number'::text via from c join rv_private.site_parts_v1 sp on sp.norm = c.n
      where length(c.n) between 4 and 24 and c.n ~ '[0-9].*[0-9]'
    union
    select o.part_id, 'barcode' from g
      join rv_private.ebay_item_details_v1 d on ltrim(d.gtin, '0') = g.g
      join rv_private.ebay_offers_v1 o on o.item_id = d.item_id and o.marketplace = d.marketplace and o.validation_status = 'exact_product'
  ),
  m as (
    select distinct on (sp.part_id) sp.manufacturer, sp.number, sp.name, sp.has_page, sp.brand_slug, sp.number_slug, h.via
    from hits h join rv_private.site_parts_v1 sp on sp.part_id = h.part_id
    order by sp.part_id, (h.via = 'barcode') desc
  )
  select coalesce(jsonb_agg(jsonb_build_object('manufacturer', m.manufacturer, 'number', m.number, 'name', m.name,
           'page_url', case when m.has_page then '/parts/' || m.brand_slug || '/' || m.number_slug || '/'
                            else '/search/?part=' || replace(m.number, ' ', '') end, 'via', m.via)
         order by m.has_page desc, (m.via = 'barcode') desc, m.manufacturer), '[]'::jsonb)
    into v from (select * from m order by has_page desc limit 8) m;
  return jsonb_build_object('matches', v);
end $function$;
revoke all on function public.cpf_photo_match_v1(text, text, boolean, text[], text[]) from public;
grant execute on function public.cpf_photo_match_v1(text, text, boolean, text[], text[]) to anon, authenticated;
