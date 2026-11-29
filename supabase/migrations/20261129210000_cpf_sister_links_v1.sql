-- Sister-site links to BoatPartMatch (29 Nov 2026, ClaudeL; Larry: link to boatpartmatch.com and link parts that are on
-- both sites). A camper part is linked only when BoatPartMatch holds the SAME maker's SAME part number (normalised),
-- matched by brand family: Dometic, Go Power (Dometic), Jabsco, Cummins Onan (BPM "Onan" and "Cummins").
-- Snapshot taken from the BoatPartMatch database on 29 Nov 2026: 292 Dometic parts are in both databases; none has a
-- part page on either site yet (no replacements), so they link to a BoatPartMatch search, not a page. Re-run the match
-- when either side publishes pages for shared parts (see engineering/website-v3 doc).
create table if not exists rv_private.site_sister_links_v1 (
  part_id uuid primary key,
  site text not null default 'boatpartmatch',
  bpm_family text not null,
  bpm_norm text not null,
  bpm_page text,
  matched_at timestamptz not null default now()
);
alter table rv_private.site_sister_links_v1 enable row level security;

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
    'listings', rv_private.cpf_listings_json_v1(sp.part_id),
    'sister', case when sl.part_id is not null then jsonb_build_object('site', 'BoatPartMatch',
       'page', sl.bpm_page is not null,
       'url', case when sl.bpm_page ~ '^[a-z0-9-]+/[a-z0-9-]+$' then 'https://boatpartmatch.com/parts/' || sl.bpm_page || '/'
                   else 'https://boatpartmatch.com/?part=' || sl.bpm_norm end) end)
  from rv_private.site_parts_v1 sp
  left join rv_private.site_categories_v1 cat on cat.category = sp.category
  left join rv_private.site_sister_links_v1 sl on sl.part_id = sp.part_id
  where sp.part_id = p_part_id
$$;
revoke all on function rv_private.cpf_part_json_v1(uuid) from public, anon, authenticated;
