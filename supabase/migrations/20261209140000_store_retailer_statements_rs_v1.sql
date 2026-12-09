-- Retailer "replaces" reader (Larry, 8 Dec 2026: "more replacements" option 4; built 8 Dec, switched on 9 Dec on Larry's
-- "make it happen"). The store reader stages structured retailer statements as 'RS|<form>|<brand as printed>|<number>|<quote>'
-- only after two extraction passes on the page agree (scripts/store_reader.py: retailer_statements).
-- 1. xref_pairs_v1 reads RS entries as one pair each (form 'retailer_<form>').
-- 2. publish_store_replacements_v1:
--    - retailer stores' claims carry the trust label "Retailer-stated, not verified by either manufacturer";
--    - a retailer's own structured "Supersedes / Replaces" field may link two parts of the same maker
--      (still retailer-stated, still only to an OEM part already in the database);
--    - RS evidence keys include brand and number (one field can name several numbers).
-- 3. rv_store_claim: toilets / sanitation URLs first, then fast-movers (standing decision, 8 Dec 2026).
-- 4. RV Upgrades prints "Manufacturer: NBK Parts": alias NBK Parts -> NBK, and the 3 parts filed under "NBK Parts"
--    (20276K, 20341K, 20566; none exists under NBK) move to NBK, so the reader cannot create NBK duplicates.
-- Checked 9 Dec 2026 against the live definitions: each function below is the live one plus only the RS changes
-- (Panther ALT entries are published by publish_store_alternates_v1 and are not touched).
-- Nothing else changes for the existing stores: they never stage RS entries.

CREATE OR REPLACE FUNCTION rv_private.xref_pairs_v1(entry text)
 RETURNS TABLE(brand text, num text, statement text, form text)
 LANGUAGE plpgsql
 STABLE
 SET search_path TO 'pg_catalog'
AS $function$
declare parts text[]; cell text; h text; v text; b text; n text; s text; i int;
  hits record; prev_b text; prev_pos int; seg text;
begin
  if entry like 'RS|%' then
    -- retailer field statement, already agreed by two passes on the page: one pair, brand as printed
    parts := string_to_array(entry, '|');
    if array_length(parts,1) < 4 or parts[2] not in ('supersedes','replaces','replacement_for','oem_part_number')
       or coalesce(btrim(parts[3]),'') = '' or coalesce(parts[4],'') !~ '^[A-Za-z0-9][A-Za-z0-9./-]{2,39}$' then
      return;
    end if;
    brand := coalesce(rv_private.brand_lookup_v1(btrim(parts[3])), btrim(parts[3]));
    num := parts[4];
    statement := left(coalesce(nullif(btrim(parts[5]), ''), parts[2] || ': ' || parts[3] || ' ' || parts[4]), 300);
    form := 'retailer_' || parts[2];
    return next;
    return;
  end if;
  if entry like 'TABLE|%' then
    parts := string_to_array(entry, '|');
    if array_length(parts,1) < 3 then return; end if;
    for i in 3 .. array_length(parts,1) loop
      cell := parts[i];
      h := btrim(split_part(cell, '=', 1)); v := btrim(substr(cell, length(split_part(cell,'=',1)) + 2));
      b := rv_private.brand_lookup_v1(h);
      if b is null and h ~ '^[A-Za-z][A-Za-z &''.-]{1,24}$'
         and lower(h) !~ '^(part|parts|part ?(no|number|#)|model|models|brand|size|description|sku|item|number|no|oem|oe|replaces|replacement|application|qty|price|type|voltage|gpm|psi|fits|series|year|years|length|width|height|weight|color|colour|notes?)\.?$'
         and (entry ~* '^TABLE\|[^|]*(replac|cross|interchange|equivalent|compatib)') then
        b := h;
      end if;
      if b is null then continue; end if;
      for n in select * from rv_private.xref_numbers_v1(v) loop
        brand := b; num := n; statement := left(entry, 300); form := 'table'; return next;
      end loop;
    end loop;
    return;
  end if;
  s := entry;
  if s !~* '(replaces|replacement (for|of)|direct replacement|cross[- ]?referenc|interchang|equivalent (to|of)|\moem\M\s*(part)?\s*(#|no\.?|number))' then return; end if;
  if s ~* '^\s*fits\M' then return; end if;
  if s ~* '(except|exclud|not compatible|not for use|does not fit|will not fit|won''t fit)' then return; end if;
  prev_b := null; prev_pos := null;
  for hits in
    with names as (
      select a.alias nm, a.manufacturer_name mf from rv_private.aftermarket_brand_aliases_v1 a
      union select m.name, m.name from rv_private.manufacturers m where length(m.name) >= 3)
    select distinct on (pos) mf, pos, len from (
      select nn.mf, length(nn.nm) len,
             position(lower(nn.nm) in lower(s)) pos
        from names nn
       where position(lower(nn.nm) in lower(s)) > 0
         and s ~* ('(^|[^A-Za-z])' || regexp_replace(nn.nm, '([.^$*+?()\[\]{}|\\-])', '\\\1', 'g') || '($|[^A-Za-z])')) z
    order by pos, len desc
  loop
    if prev_b is not null then
      seg := substr(s, prev_pos, hits.pos - prev_pos);
      for n in select * from rv_private.xref_numbers_v1(seg) loop
        brand := prev_b; num := n; statement := left(s, 300); form := 'sentence'; return next;
      end loop;
    end if;
    prev_b := hits.mf; prev_pos := hits.pos + hits.len;
  end loop;
  if prev_b is not null then
    seg := substr(s, prev_pos);
    for n in select * from rv_private.xref_numbers_v1(seg) loop
      brand := prev_b; num := n; statement := left(s, 300); form := 'sentence'; return next;
    end loop;
  end if;
end;
$function$;

CREATE OR REPLACE FUNCTION rv_private.publish_store_replacements_v1(batch integer DEFAULT 400)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO 'pg_catalog'
AS $function$
declare r record; x record; prod uuid; own boolean; mres record; op uuid; ev uuid; mname text; evkey text;
  certified int := 0; seller int := 0; created int := 0; held int := 0; noid int := 0; newprod int := 0; notes text[];
begin
  if not pg_try_advisory_xact_lock(741920614::bigint) then return '{"busy":true}'::jsonb; end if;
  for r in
    select p.*, s.publisher, s.authority, s.brand_allowlist, s.source_id, s.sku_is_maker_number
      from rv_private.store_products_v1 p
      join rv_private.store_sources_v1 s on s.id = p.store_id and s.enabled and s.review_state = 'reviewed'
      join rv_private.sources src on src.id = s.source_id
       and src.access_state in ('PUBLIC_FACTS','DOCUMENT_PROCESSING_APPROVED','LICENSED_BULK')
     where p.xref_state is null and p.status in ('published','held')
       and jsonb_array_length(p.compat) > 0
     order by p.staged_at limit batch
  loop
    notes := '{}';
    own := r.authority = 'manufacturer' and r.part_id is not null and r.status = 'published';
    prod := case when own then r.part_id end;
    if prod is null and r.brand is not null and r.sku is not null then
      select m.part_id into prod from rv_private.aftermarket_oem_match_v1(coalesce(rv_private.brand_lookup_v1(r.brand), r.brand), r.sku) m
       where m.outcome in ('matched','matched_ignoring_letter_prefix');
    end if;
    if prod is null and (own or not r.sku_is_maker_number or r.brand is null or coalesce(r.sku,'') !~ '^[A-Za-z0-9][A-Za-z0-9./-]{2,39}$'
                         or lower(r.brand) in (lower(r.publisher), 'generic', 'unbranded', 'universal')) then
      update rv_private.store_products_v1 set xref_state = 'none', xref_note = 'product identity not in the database'
       where store_id = r.store_id and url = r.url and page_sha256 = r.page_sha256;
      noid := noid + 1; continue;
    end if;

    for x in
      select distinct on (upper(regexp_replace(q.num,'[^0-9A-Za-z]','','g')), q.brand) q.*
        from jsonb_array_elements_text(r.compat) e, lateral rv_private.xref_pairs_v1(e) q
    loop
      if not own and rv_private.brand_lookup_v1(x.brand) is null then continue; end if;
      if x.form = 'sentence' and (select count(distinct p2.url) from rv_private.store_products_v1 p2,
             jsonb_array_elements_text(p2.compat) e2 where p2.store_id = r.store_id and e2 = x.statement) >= 3 then
        notes := notes || ('boilerplate sentence on 3+ products: ' || left(x.statement, 80));
        held := held + 1; continue;
      end if;
      -- Same maker on both sides: skipped, except a retailer's own structured "Supersedes / Replaces" field
      -- (two-pass reader, 8 Dec 2026), kept as a retailer-stated link like any other retailer statement.
      if coalesce(rv_private.brand_lookup_v1(x.brand), x.brand) = coalesce(
         (select m.name from rv_private.parts pp join rv_private.manufacturers m on m.id = pp.manufacturer_id where pp.id = prod),
         rv_private.brand_lookup_v1(r.brand), r.brand)
         and not (r.authority = 'retailer' and x.form in ('retailer_supersedes','retailer_replaces','retailer_replacement_for')) then
        continue;
      end if;
      select * into mres from rv_private.aftermarket_oem_match_v1(x.brand, x.num) limit 1;
      op := mres.part_id;
      if op = prod then continue; end if;
      if op is null and not (own and mres.outcome = 'create') then
        notes := notes || (x.brand || ' ' || x.num || ': ' || mres.outcome);
        held := held + 1; continue;
      end if;

      evkey := r.url || '#xref-' || md5(x.statement || case when x.form like 'retailer_%' then '|' || x.brand || '|' || x.num else '' end);
      insert into rv_private.evidence(source_id, source_record_key, document_version, url, pdf_page, printed_page,
                                      position, quote, sha256, hash_kind, observed_at)
      values (r.source_id, evkey, r.page_sha256, r.url, 1, '',
              'product page ' || x.form || ' statement', left(x.statement, 300), r.page_sha256, 'sha256-html-page', r.fetched_at)
      on conflict (source_id, source_record_key, document_version) do nothing returning id into ev;
      if ev is null then
        select id into ev from rv_private.evidence where source_id = r.source_id
           and source_record_key = evkey and document_version = r.page_sha256;
      end if;

      if prod is null then
        mname := coalesce(rv_private.brand_lookup_v1(r.brand), r.brand);
        insert into rv_private.manufacturers(name) values (mname) on conflict (name) do nothing;
        insert into rv_private.parts(manufacturer_id, exact_number, variant, name, category, state)
        values ((select id from rv_private.manufacturers where name = mname), upper(r.sku), '',
                left(coalesce(nullif(btrim(r.name),''), mname || ' ' || r.sku), 200),
                (select pp.category from rv_private.parts pp where pp.id = op), 'published')
        on conflict do nothing returning id into prod;
        if prod is null then
          select p2.id into prod from rv_private.parts p2 join rv_private.manufacturers m2 on m2.id = p2.manufacturer_id
           where m2.name = mname and p2.exact_number = upper(r.sku) and p2.variant = '';
        end if;
        insert into rv_private.identity_evidence(part_id, evidence_id, reviewer) values (prod, ev, 'store-retailer-listing-v1') on conflict do nothing;
        insert into rv_private.audit_events(action, part_id, reason)
        values ('automated_identity_from_retailer_listing', prod, mname || ' ' || r.sku || ' as listed by ' || r.publisher || ' (' || r.url || '); evidence ' || ev::text);
        newprod := newprod + 1;
      end if;
      if op is null then
        op := rv_private.aftermarket_oem_create_v1(x.brand, x.num, r.publisher,
                (select pp.category from rv_private.parts pp where pp.id = prod), ev, x.statement);
        created := created + 1;
      end if;
      if own then
        if not exists (select 1 from rv_private.relationship_claims z where z.original_part_id = op and z.replacement_part_id = prod
                        and z.kind = 'aftermarket_replacement' and z.state = 'verified') then
          insert into rv_private.relationship_claims(original_part_id, replacement_part_id, evidence_id, kind, authority, state,
                      restrictions, explicit_statement, verification_version, verified_at)
          values (op, prod, ev, 'aftermarket_replacement', 'manufacturer', 'verified',
            jsonb_build_object('tier','manufacturer_certified_aftermarket','asserted_by', r.publisher,
              'oem_endorsement','none implied','source_page', r.url, 'statement_form', x.form,
              'oem_brand_as_printed', x.brand, 'oem_number_as_printed', x.num,
              'oem_identity_basis', rv_private.aftermarket_oem_basis_v1(op),
              'oem_catalogue_variants', to_jsonb(rv_private.aftermarket_oem_variants_v1(x.brand, x.num)),
              'equipment_fitment','not independently verified','market','not established for GB'),
            x.statement, 'store-page-xref-v1', now());
          certified := certified + 1;
        end if;
      else
        if not exists (select 1 from rv_private.relationship_claims z where z.original_part_id = op and z.replacement_part_id = prod
                        and z.kind in ('third_party_compatibility','aftermarket_replacement','replacement','supersession')
                        and z.state in ('seller_stated','verified')) then
          insert into rv_private.relationship_claims(original_part_id, replacement_part_id, evidence_id, kind, authority, state,
                      restrictions, explicit_statement, verification_version)
          values (op, prod, ev, 'third_party_compatibility', 'third_party', 'seller_stated',
            jsonb_build_object('tier','seller_stated_unverified','asserted_by', r.publisher, 'seller_url', r.url,
              'seller_role', r.authority, 'oem_endorsement','none implied',
              'trust_label', case when r.authority = 'retailer' then 'Retailer-stated, not verified by either manufacturer'
                                  else 'Seller-stated, not verified by either manufacturer' end,
              'statement_form', x.form, 'oem_brand_as_printed', x.brand, 'oem_number_as_printed', x.num,
              'equipment_fitment','not independently verified','market','not established for GB'),
            x.statement, case when x.form like 'retailer_%' then 'store-retailer-stated-v1' else 'store-seller-stated-v1' end);
          seller := seller + 1;
        end if;
      end if;
    end loop;
    update rv_private.store_products_v1 set xref_state = case when prod is null then 'none' when cardinality(notes) > 0 then 'held' else 'done' end,
           xref_note = nullif(left(array_to_string(notes, '; '), 500), '')
     where store_id = r.store_id and url = r.url and page_sha256 = r.page_sha256;
  end loop;
  return jsonb_build_object('certified_claims', certified, 'seller_stated_claims', seller, 'oem_parts_created', created,
                            'pairs_held', held, 'products_without_identity', noid, 'retailer_products_created', newprod);
end;
$function$;

-- Frontier: toilets / sanitation first, then fast-movers (Larry's standing decision, 8 Dec 2026).
CREATE OR REPLACE FUNCTION public.rv_store_claim(store text, n integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'pg_catalog'
AS $function$
declare tok uuid := gen_random_uuid(); urls jsonb;
begin
  with c as (
    select url from rv_private.store_frontier_v1
     where store_id = store
       and (state = 'pending'
            or (state = 'failed' and attempts < 3 and coalesce(fetched_at, first_seen) < now() - interval '1 hour')
            or (state = 'leased' and lease_until < now()))
     order by state,
              (url !~* '(toilet|sanitation|cassette|flush|holding-tank|waste|black-tank|grey-tank|gray-tank|macerator|sealand|aqua-magic|porta-potti|vacuflush|tecma|bravura)'),
              (url !~* '(filter|cartridge|seal|gasket|o-ring|bearing|anode|brake|shoe|magnet|igniter|ignitor|ignit|electrode|thermocouple|thermistor|thermostat|sensor|board|pcb|element|valve|pump|impeller|diaphragm|motor|fan|blower|fuse|bulb|lamp|hose|wiper|replacement|replaces|kit)'),
              (url !~* '(module|relay|switch|control|mc/|regulator|door|latch)'),
              first_seen, url
     limit least(greatest(n, 1), 200)
     for update skip locked)
  update rv_private.store_frontier_v1 f
     set state = 'leased', lease = tok, lease_until = now() + interval '30 minutes', attempts = f.attempts + 1
    from c where f.store_id = store and f.url = c.url;
  select coalesce(jsonb_agg(url), '[]'::jsonb) into urls from rv_private.store_frontier_v1 where store_id = store and lease = tok;
  return jsonb_build_object('lease', tok, 'urls', urls);
end;
$function$;

-- NBK: one manufacturer, whatever the retailer prints.
insert into rv_private.aftermarket_brand_aliases_v1(alias, manufacturer_name)
select 'NBK Parts', 'NBK'
 where not exists (select 1 from rv_private.aftermarket_brand_aliases_v1 where lower(alias) = 'nbk parts');
update rv_private.parts p set manufacturer_id = (select id from rv_private.manufacturers where name = 'NBK')
 where p.manufacturer_id = (select id from rv_private.manufacturers where name = 'NBK Parts')
   and not exists (select 1 from rv_private.parts q where q.manufacturer_id = (select id from rv_private.manufacturers where name = 'NBK')
                     and q.exact_number = p.exact_number and q.variant = p.variant);
