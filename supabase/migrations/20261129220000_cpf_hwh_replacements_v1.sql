-- HWH replacement tables (29 Nov 2026, ClaudeL). Larry/ChatGPT: HWH's own parts manual lists EXISTING NO. ->
-- REPLACEMENT NO. (e.g. control box AP10050 -> RAP90017); both numbers are already in the database for thousands of HWH
-- parts with no replacement. Source: the HWH Parts Manual (ML11428 sections, page codes MRxx) as hosted by My RV Works
-- (master catalogue archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c, sha256 694347ac...). Pages are read with positioned
-- text by the range reader (rv-range-reader-pilot); a row is taken only when its two numbers sit on the same printed
-- line under the EXISTING and REPLACEMENT column headings of the same table, and both are HWH parts in the database.
-- The rest of the printed row (cable length, description such as OBSOLETE, applications) is kept as the restriction.

create table if not exists rv_private.hwh_replacement_rows_v1 (
  page int not null,
  y numeric not null,
  existing text not null,
  replacement text not null,
  row_text text not null,
  section text,
  original_part_id uuid,
  replacement_part_id uuid,
  claim_id uuid,
  status text not null default 'extracted',
  created_at timestamptz not null default now(),
  primary key (page, y, existing, replacement)
);
alter table rv_private.hwh_replacement_rows_v1 enable row level security;

create or replace function rv_private.cpf_hwh_extract_v1() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  with pg as (
    select p.page, i.ord, i.it->>0 str, (i.it->>1)::numeric x, (i.it->>2)::numeric y
    from rv_private.camper_range_pilot_pages_v1 p
    cross join lateral jsonb_array_elements(p.positioned_items) with ordinality i(it, ord)
    where p.catalogue_id = 'archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c'),
  hdr as (select page, x, y, case when str ~* '^\*?\s*(existing|old)\M' then 'e' else 'r' end col
          from pg where str ~* '^\*?\s*(existing|old)\s*(no\.?|number|part|#)?\s*$' or str ~* '^replace(ment)?\s*(no\.?|number|part|#)?\s*$'),
  num as (select page, x, y, btrim(str) str from pg where btrim(str) ~ '^[A-Z]{0,4}[0-9]{3,7}[A-Z]{0,3}(-[A-Z0-9]{1,4})?$'),
  cls as (select n.*, h.col, h.y hy
          from num n cross join lateral (select h.col, h.y from hdr h where h.page = n.page and h.y > n.y and h.y - n.y < 520
                                          and abs(h.x - n.x) < 45 order by h.y - n.y limit 1) h),
  pairs as (select e.page, e.y, e.str existing, r.str replacement
            from cls e join cls r on r.page = e.page and e.col = 'e' and r.col = 'r' and abs(r.y - e.y) <= 2.5
              and abs(r.hy - e.hy) <= 20 and r.x > e.x),
  rowtext as (select pr.*, (select string_agg(btrim(q.str), ' | ' order by q.x) from pg q where q.page = pr.page and abs(q.y - pr.y) <= 2.5) row_text,
                     (select string_agg(distinct btrim(q.str), ' ') from pg q where q.page = pr.page and btrim(q.str) ~ '^MR[0-9]{2}\.[0-9]{3,4}$') section
              from pairs pr)
  insert into rv_private.hwh_replacement_rows_v1 (page, y, existing, replacement, row_text, section)
  select page, y, existing, replacement, left(row_text, 600), section from rowtext
  on conflict do nothing;
  get diagnostics n = row_count;
  update rv_private.hwh_replacement_rows_v1 r set
    original_part_id = (select p.id from rv_private.parts p join rv_private.manufacturers m on m.id = p.manufacturer_id
                        where m.name = 'HWH' and p.state = 'published' and rv_private.cpf_norm_v1(p.exact_number) = rv_private.cpf_norm_v1(r.existing) limit 1),
    replacement_part_id = (select p.id from rv_private.parts p join rv_private.manufacturers m on m.id = p.manufacturer_id
                        where m.name = 'HWH' and p.state = 'published' and rv_private.cpf_norm_v1(p.exact_number) = rv_private.cpf_norm_v1(r.replacement) limit 1)
  where r.status = 'extracted';
  return jsonb_build_object('new_rows', n, 'rows', (select count(*) from rv_private.hwh_replacement_rows_v1),
    'both_in_db', (select count(*) from rv_private.hwh_replacement_rows_v1 where original_part_id is not null and replacement_part_id is not null and existing <> replacement));
end $$;

insert into rv_private.sources (id, publisher, url, access_state, metadata) values
 ('hwh-parts-manual-myrvworks-copy', 'HWH Corporation', 'https://myrvworks.com/wp-content/uploads/2019/04/Parts-Catalog.pdf', 'PUBLIC_FACTS',
  '{"kind":"manufacturer","title":"HWH Parts Manual (ML11428 sections, copy hosted by My RV Works)","hosted_by":"My RV Works","document_format":"pdf","catalogue_id":"archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c","note":"HWH-authored manual pages (page codes MRxx.xxxx); EXISTING NO. -> REPLACEMENT NO. tables"}')
on conflict (id) do nothing;

-- One evidence row and one verified manufacturer 'replacement' claim per extracted table row (both parts HWH, distinct).
create or replace function rv_private.cpf_hwh_publish_v1() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r record; v_ev uuid; v_claim uuid; n int := 0;
  v_sha text := (select sha256 from rv_private.master_catalogues where id = 'archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c');
begin
  for r in select * from rv_private.hwh_replacement_rows_v1
           where status = 'extracted' and original_part_id is not null and replacement_part_id is not null
             and original_part_id <> replacement_part_id order by page, y desc loop
    insert into rv_private.evidence (source_id, source_record_key, document_version, url, pdf_page, printed_page, position, quote, sha256, hash_kind, observed_at)
    values ('hwh-parts-manual-myrvworks-copy', 'p' || r.page || '-' || r.existing || '-' || r.replacement, v_sha,
            'https://myrvworks.com/wp-content/uploads/2019/04/Parts-Catalog.pdf', r.page, r.section,
            'EXISTING NO. / REPLACEMENT NO. table row on PDF page ' || r.page || coalesce(' (' || r.section || ')', ''),
            r.row_text, v_sha, 'sha256-pdf', now())
    on conflict (source_id, source_record_key, document_version) do update set quote = excluded.quote
    returning id into v_ev;
    insert into rv_private.relationship_claims (original_part_id, replacement_part_id, evidence_id, kind, authority, state, restrictions,
      explicit_statement, verification_version, verified_at)
    values (r.original_part_id, r.replacement_part_id, v_ev, 'replacement', 'manufacturer', 'verified',
      jsonb_build_object('scope', 'manufacturer_replacement_table', 'catalogue', 'HWH Parts Manual (copy hosted by My RV Works)',
        'section', r.section, 'printed_row', r.row_text,
        'note', 'HWH replacement table, row: ' || r.row_text || '. Check the length, description or application printed on the row against your existing part.'),
      'HWH EXISTING NO. ' || r.existing || ' -> REPLACEMENT NO. ' || r.replacement || ' (' || r.row_text || ')',
      'hwh-positioned-table-v1', now())
    on conflict do nothing
    returning id into v_claim;
    update rv_private.hwh_replacement_rows_v1 set status = case when v_claim is null then 'duplicate' else 'published' end, claim_id = v_claim
    where page = r.page and y = r.y and existing = r.existing and replacement = r.replacement;
    if v_claim is not null then n := n + 1; end if;
    v_claim := null;
  end loop;
  return jsonb_build_object('published', n);
end $$;
-- Run periodically while the range reader works through the manual:
--   select rv_private.cpf_hwh_extract_v1(); select rv_private.cpf_hwh_publish_v1();
