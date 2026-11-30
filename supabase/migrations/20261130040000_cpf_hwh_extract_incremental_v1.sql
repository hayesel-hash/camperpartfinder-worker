-- HWH extractor: make it incremental (whole-manual scan timed out once ~740 pages were read).
create table if not exists rv_private.hwh_extracted_pages_v1 (page int primary key, extracted_at timestamptz not null default now());
-- Pages up to 700 were extracted by the full scans before the timeouts began (re-reading is harmless: inserts are on conflict do nothing).
insert into rv_private.hwh_extracted_pages_v1 (page)
select page from rv_private.camper_range_pilot_pages_v1 where catalogue_id = 'archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c' and page <= 700
on conflict do nothing;

create or replace function rv_private.cpf_hwh_extract_v1()
 returns jsonb language plpgsql security definer set search_path to '' as $function$
declare n int; n2 int; v_pages int[];
begin
  -- Incremental: only pages not yet extracted (the whole-manual scan hit the statement timeout at ~740 pages).
  select coalesce(array_agg(page order by page), '{}') into v_pages from (
    select p.page from rv_private.camper_range_pilot_pages_v1 p
     where p.catalogue_id = 'archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c'
       and not exists (select 1 from rv_private.hwh_extracted_pages_v1 e where e.page = p.page)
     order by p.page limit 40) q;
  with pg as (
    select p.page, i.ord, i.it->>0 str, (i.it->>1)::numeric x, (i.it->>2)::numeric y
    from rv_private.camper_range_pilot_pages_v1 p
    cross join lateral jsonb_array_elements(p.positioned_items) with ordinality i(it, ord)
    where p.catalogue_id = 'archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c' and p.page = any(v_pages)),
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

  -- Layout 2: "(REPLACES X)" under the description of the part on the row above.
  with pg as (
    select p.page, i.it->>0 str, (i.it->>1)::numeric x, (i.it->>2)::numeric y
    from rv_private.camper_range_pilot_pages_v1 p
    cross join lateral jsonb_array_elements(p.positioned_items) i(it)
    where p.catalogue_id = 'archive-cat-49cd25ef33d7e9854bb05b2ab9136b6c' and p.page = any(v_pages)),
  rep as (select page, x, y, btrim(str) str,
                 (regexp_match(str, '^\(?\s*REPLACES\s+([A-Z]{0,4}[0-9]{3,7}[A-Z]{0,3}(?:-[A-Z0-9]{1,4})?)\s*\)?\s*$', 'i'))[1] orig
          from pg where str ~* '^\(?\s*REPLACES\s+[A-Z]{0,4}[0-9]{3,7}[A-Z]{0,3}(-[A-Z0-9]{1,4})?\s*\)?\s*$'),
  num as (select page, x, y, btrim(str) str from pg where btrim(str) ~ '^[A-Z]{0,4}[0-9]{3,7}[A-Z]{0,3}(-[A-Z0-9]{1,4})?$'),
  pair as (select r.page, r.x rx, r.y, upper(r.orig) existing, n.str replacement, n.x nx, n.y ny, r.str rs
           from rep r cross join lateral (
             select n.* from num n where n.page = r.page and r.x - n.x between 70 and 110 and n.y > r.y and n.y - r.y <= 35
             order by n.y - r.y limit 1) n),
  rowtext as (select pr.*,
                (select string_agg(btrim(q.str), ' ' order by q.y desc, q.x) from pg q
                  where q.page = pr.page and q.x between pr.nx - 2 and pr.rx + 160 and q.y <= pr.ny + 2.5 and q.y >= pr.y - 0.5
                    and (q.x >= pr.rx - 2 or abs(q.y - pr.ny) <= 2.5)) row_text,
                (select string_agg(distinct btrim(q.str), ' ') from pg q where q.page = pr.page and btrim(q.str) ~ '^MR[0-9]{2}\.[0-9]{3,4}$') section
              from pair pr where pr.existing <> pr.replacement)
  insert into rv_private.hwh_replacement_rows_v1 (page, y, existing, replacement, row_text, section, layout, status)
  select page, y, existing, replacement, left(row_text, 600), section, 'parenthetical', 'review' from rowtext
  on conflict do nothing;
  get diagnostics n2 = row_count;

  insert into rv_private.hwh_extracted_pages_v1 (page) select unnest(v_pages) on conflict do nothing;

  update rv_private.hwh_replacement_rows_v1 r set
    original_part_id = (select p.id from rv_private.parts p join rv_private.manufacturers m on m.id = p.manufacturer_id
                        where m.name = 'HWH' and p.state = 'published' and rv_private.cpf_norm_v1(p.exact_number) = rv_private.cpf_norm_v1(r.existing) limit 1),
    replacement_part_id = (select p.id from rv_private.parts p join rv_private.manufacturers m on m.id = p.manufacturer_id
                        where m.name = 'HWH' and p.state = 'published' and rv_private.cpf_norm_v1(p.exact_number) = rv_private.cpf_norm_v1(r.replacement) limit 1)
  where r.status in ('extracted', 'review');
  -- The first parenthetical batch waits in 'review' for a human spot-check (done 30 Nov 00:00 UTC); later rows flow.
  update rv_private.hwh_replacement_rows_v1 set status = 'extracted'
   where status = 'review' and layout = 'parenthetical'
     and exists (select 1 from rv_private.hwh_replacement_rows_v1 x where x.layout = 'parenthetical' and x.status in ('extracted','published'));
  return jsonb_build_object('pages_done', cardinality(v_pages), 'new_rows', n, 'new_parenthetical_rows', n2, 'rows', (select count(*) from rv_private.hwh_replacement_rows_v1),
    'both_in_db', (select count(*) from rv_private.hwh_replacement_rows_v1 where original_part_id is not null and replacement_part_id is not null and existing <> replacement));
end $function$;

