-- Panther RV: read the whole catalogue (not only MC Enterprises listings) and publish its
-- "Alternate Aftermarket Version: <maker> <number>" field as retailer-stated links
-- (Larry, 29 Nov: retailer-stated tier unlocked; 6 Dec: Panther full catalogue).
-- Direction: the OEM part on the page is the ORIGINAL; the named aftermarket part replaces it.
-- Tier: third_party_compatibility / seller_stated, labelled "Retailer-stated, not verified by either manufacturer".

update rv_private.store_sources_v1
   set product_url_pattern = '^https://(?:www\.)?pantherrvproducts\.com/[a-z0-9-]+/$',
       frontier_loaded_at = null,
       review_note = coalesce(review_note, '') || ' | 6 Dec 2026: whole catalogue (Larry); Alternate Aftermarket Version field read as retailer-stated alternates.'
 where host = 'pantherrvproducts.com';

alter table rv_private.store_products_v1 add column if not exists alt_state text, add column if not exists alt_note text;

create or replace function rv_private.publish_store_alternates_v1(batch integer default 400)
returns jsonb language plpgsql set search_path to 'pg_catalog' as $function$
declare r record; a record; orig uuid; alt uuid; ev uuid; amaker text; omaker text; stmt text;
  claims int := 0; created int := 0; skipped int := 0; notes text[];
begin
  if not pg_try_advisory_xact_lock(741920615::bigint) then return '{"busy":true}'::jsonb; end if;
  for r in
    select p.*, s.publisher, s.authority, s.source_id
      from rv_private.store_products_v1 p
      join rv_private.store_sources_v1 s on s.id = p.store_id and s.enabled and s.review_state = 'reviewed' and s.authority = 'retailer'
     where p.alt_state is null and p.compat::text like '%"ALT|%'
     order by p.staged_at limit batch
  loop
    notes := '{}'; orig := null;
    omaker := coalesce(rv_private.brand_lookup_v1(r.brand), r.brand);
    if r.brand is not null and r.sku is not null then
      select m.part_id into orig from rv_private.aftermarket_oem_match_v1(omaker, r.sku) m
       where m.outcome in ('matched', 'matched_ignoring_letter_prefix') limit 1;
    end if;
    if orig is null then
      update rv_private.store_products_v1 set alt_state = 'none', alt_note = 'listed OEM part not in the database: ' || coalesce(r.brand, '?') || ' ' || coalesce(r.sku, '?')
       where store_id = r.store_id and url = r.url and page_sha256 = r.page_sha256;
      skipped := skipped + 1; continue;
    end if;
    for a in
      select split_part(e, '|', 2) brand, split_part(e, '|', 3) num, e entry
        from jsonb_array_elements_text(r.compat) e where e like 'ALT|%'
    loop
      amaker := rv_private.brand_lookup_v1(a.brand);
      if amaker is null then notes := notes || ('unknown maker ' || a.brand); continue; end if;
      if amaker = (select m.name from rv_private.parts pp join rv_private.manufacturers m on m.id = pp.manufacturer_id where pp.id = orig) then continue; end if;
      stmt := 'Alternate Aftermarket Version: ' || a.brand || ' ' || a.num;
      insert into rv_private.evidence(source_id, source_record_key, document_version, url, pdf_page, printed_page,
                                      position, quote, sha256, hash_kind, observed_at)
      values (r.source_id, r.url || '#alt-' || md5(a.entry), r.page_sha256, r.url, 1, '',
              'product page "Alternate Aftermarket Version" field', left(stmt || ' (listed on ' || coalesce(r.name, r.brand || ' ' || r.sku) || ')', 300),
              r.page_sha256, 'sha256-html-page', r.fetched_at)
      on conflict (source_id, source_record_key, document_version) do nothing returning id into ev;
      if ev is null then
        select id into ev from rv_private.evidence where source_id = r.source_id
           and source_record_key = r.url || '#alt-' || md5(a.entry) and document_version = r.page_sha256;
      end if;
      alt := null;
      select m.part_id into alt from rv_private.aftermarket_oem_match_v1(amaker, a.num) m
       where m.outcome in ('matched', 'matched_ignoring_letter_prefix') limit 1;
      if alt is null then
        -- The retailer lists the aftermarket part under the maker's own number; create that identity
        -- only because it links to an OEM part already in the database (same rule as sku_is_maker_number listings).
        insert into rv_private.manufacturers(name) values (amaker) on conflict (name) do nothing;
        insert into rv_private.parts(manufacturer_id, exact_number, variant, name, category, state)
        values ((select id from rv_private.manufacturers where name = amaker), upper(a.num), '',
                left(amaker || ' ' || upper(a.num) || ' – aftermarket version of ' || coalesce(nullif(btrim(r.name), ''), omaker || ' ' || r.sku), 200),
                (select pp.category from rv_private.parts pp where pp.id = orig), 'published')
        on conflict do nothing returning id into alt;
        if alt is null then
          select p2.id into alt from rv_private.parts p2 join rv_private.manufacturers m2 on m2.id = p2.manufacturer_id
           where m2.name = amaker and p2.exact_number = upper(a.num) and p2.variant = '';
        end if;
        insert into rv_private.identity_evidence(part_id, evidence_id, reviewer) values (alt, ev, 'store-retailer-alternate-v1') on conflict do nothing;
        insert into rv_private.audit_events(action, part_id, reason)
        values ('automated_identity_from_retailer_listing', alt, amaker || ' ' || upper(a.num) || ' as listed by ' || r.publisher || ' (' || r.url || '); evidence ' || ev::text);
        created := created + 1;
      end if;
      if alt = orig then continue; end if;
      if not exists (select 1 from rv_private.relationship_claims z where z.original_part_id = orig and z.replacement_part_id = alt
                      and z.kind in ('third_party_compatibility', 'aftermarket_replacement', 'replacement', 'supersession')
                      and z.state in ('seller_stated', 'verified')) then
        insert into rv_private.relationship_claims(original_part_id, replacement_part_id, evidence_id, kind, authority, state,
                    restrictions, explicit_statement, verification_version)
        values (orig, alt, ev, 'third_party_compatibility', 'third_party', 'seller_stated',
          jsonb_build_object('tier', 'seller_stated_unverified', 'asserted_by', r.publisher, 'seller_url', r.url,
            'seller_role', 'retailer', 'oem_endorsement', 'none implied',
            'trust_label', 'Retailer-stated, not verified by either manufacturer',
            'statement_form', 'alternate_aftermarket_version_field',
            'aftermarket_brand_as_printed', a.brand, 'aftermarket_number_as_printed', a.num,
            'equipment_fitment', 'not independently verified', 'market', 'not established for GB'),
          stmt || ' (on the ' || coalesce(r.name, omaker || ' ' || r.sku) || ' page)', 'store-retailer-alternate-v1');
        claims := claims + 1;
      end if;
    end loop;
    update rv_private.store_products_v1 set alt_state = case when cardinality(notes) > 0 then 'held' else 'done' end,
           alt_note = nullif(left(array_to_string(notes, '; '), 500), '')
     where store_id = r.store_id and url = r.url and page_sha256 = r.page_sha256;
  end loop;
  return jsonb_build_object('retailer_stated_claims', claims, 'aftermarket_parts_created', created, 'pages_without_oem_part', skipped);
end $function$;

select cron.schedule('rv-store-alternates-v1', '4-59/5 * * * *', $$select rv_private.publish_store_alternates_v1()$$);
