-- Consumables first (Larry, 8 Dec 2026: "THIS IS A PRIORITY — configure the database factory for this").
-- Wear and consumable parts (filters, seals, bearings, anodes, brake wear, ignition, sensors, boards, elements,
-- valves, pumps, fans/motors, fuses/bulbs, hoses, wipers) are what owners search for, and only ~6% of them had a
-- documented replacement on 8 Dec. This migration:
--   1. classifies parts as consumables by name (cpf_consumable_class_v1) and reports the gap
--      (consumable_coverage_v1, consumable_coverage_summary_v1);
--   2. ranks the manufacturer source worklist by each publisher's UNLINKED CONSUMABLE parts, not all unlinked
--      parts (which put the Winnebago body-trim catalogue first);
--   3. widens the store reader's consumable keyword ordering;
--   4. adds the base_vehicle category (scope approved by Larry 29 Nov: Ducato / Transit / Sprinter filter and
--      brake cross-references), which was the only blocker on the held base-vehicle filter and brake catalogues,
--      and re-queues those files ahead of everything else;
--   5. moves new Drive files that look like consumable cross-references or gap-maker spares lists up the queue.
-- Trust rules are unchanged: every claim still needs its printed source; nothing is inferred.

-- 1. Classifier and gap report ----------------------------------------------------------------------------------
create or replace function rv_private.cpf_consumable_class_v1(p_name text)
returns text language sql immutable parallel safe set search_path = pg_catalog as $$
  select case
    when p_name is null then null
    when p_name ~* '\manode' then 'anode'
    when p_name ~* '\m(filter|filtre|cartridge)' then 'filter'
    when p_name ~* '\mbearings?\M' then 'bearing'
    when p_name ~* '\mbrake\M.*\m(shoe|lining|pad|magnet|drum|cable)' or p_name ~* '\m(brake shoe|brake pad|brake lining|brake magnet)' then 'brake_wear'
    when p_name ~* '\m(seals?|gaskets?|o-?rings?|grommets?|bellows)\M' then 'seal_gasket'
    when p_name ~* '\m(igniter|ignitor|electrode|thermocouple|flame sensor|spark|piezo)' then 'ignition'
    when p_name ~* '\m(control board|circuit board|pc board|pcb|ignition board|power board|igniter board)\M' then 'control_board'
    when p_name ~* '\m(thermistor|thermostat|sensor|probe|limit switch|thermal cut|eco switch|thermal fuse)' then 'sensor_thermostat'
    when p_name ~* '\m(heating element|elements?)\M' then 'heating_element'
    when p_name ~* '\m(valves?)\M' then 'valve'
    when p_name ~* '\m(pump|impeller|diaphragm)' then 'pump'
    when p_name ~* '\m(fan|blower|motor)\M' then 'motor_fan'
    when p_name ~* '\m(fuses?|bulbs?|lamps?)\M' then 'fuse_bulb'
    when p_name ~* '\m(wipers?|wiper blades?)\M' then 'wiper'
    when p_name ~* '\m(hoses?)\M' then 'hose'
  end
$$;

create or replace view rv_private.consumable_coverage_v1 as
with linked as (
  select original_part_id as id from rv_private.relationship_claims where state in ('verified', 'seller_stated')
  union
  select replacement_part_id from rv_private.relationship_claims where state in ('verified', 'seller_stated')
)
select m.name as manufacturer, rv_private.cpf_consumable_class_v1(p.name) as klass,
       count(*) as parts, count(l.id) as covered, count(*) - count(l.id) as gap
  from rv_private.parts p
  join rv_private.manufacturers m on m.id = p.manufacturer_id
  left join linked l on l.id = p.id
 where p.state = 'published' and rv_private.cpf_consumable_class_v1(p.name) is not null
 group by 1, 2;

create or replace view rv_private.consumable_coverage_summary_v1 as
select sum(parts)::int as consumable_parts, sum(covered)::int as covered,
       round(100.0 * sum(covered) / nullif(sum(parts), 0), 1) as pct_covered
  from rv_private.consumable_coverage_v1;

-- 2. Source worklist ranked by the consumable gap ----------------------------------------------------------------
create or replace function rv_private.camper_refresh_source_priorities_v1()
returns jsonb language plpgsql set search_path to 'pg_catalog' as $function$
declare n integer;
begin
if not pg_try_advisory_xact_lock(741920975::bigint) then return '{"busy":true}'::jsonb; end if;
with gap as (
  select manufacturer, sum(gap)::int as consumable_gap from rv_private.consumable_coverage_v1 group by 1
), choices as (
  select w.catalogue_id, w.publisher, g.consumable_gap,
         row_number() over (partition by w.publisher order by
           (case when coalesce(w.title, '') || ' ' || w.source_url ~* '(cross.?reference|interchange|supersess|replacement|spare.?parts|parts.?list|service.?parts|filter|seal|bearing|anode|igniter|board)' then 1 else 0 end) desc,
           w.page_count desc nulls last, w.catalogue_id) as brand_rank
    from rv_private.camper_input_worklist_v1 w
    join gap g on g.manufacturer = w.publisher
   where w.authority = 'manufacturer' and w.status <> 'blocked' and g.consumable_gap > 0
), top as (
  select catalogue_id, publisher, consumable_gap,
         row_number() over (order by consumable_gap desc, publisher) as overall_rank
    from choices where brand_rank = 1
)
update rv_private.camper_input_worklist_v1 w
   set priority_score = case when t.overall_rank <= 15 then t.consumable_gap else 0 end,
       priority_reason = case when t.overall_rank <= 15 then
         'Consumables first (8 Dec 2026): ' || t.publisher || ' has ' || t.consumable_gap::text
         || ' wear/consumable parts with no documented replacement; look for its replacement, supersession and '
         || 'cross-reference material; an existing catalogue alone is not evidence of interchange' else null end,
       updated_at = now()
  from (select w2.catalogue_id, top.overall_rank, top.consumable_gap, top.publisher
          from rv_private.camper_input_worklist_v1 w2 left join top on top.catalogue_id = w2.catalogue_id) t
 where t.catalogue_id = w.catalogue_id;
get diagnostics n = row_count;
return jsonb_build_object('worklist_rows_scored', n, 'basis', 'unlinked consumable parts');
end $function$;

-- 3. Store reader: consumables first -----------------------------------------------------------------------------
create or replace function public.rv_store_claim(store text, n integer)
returns jsonb language plpgsql security definer set search_path to 'pg_catalog' as $function$
declare tok uuid := gen_random_uuid(); urls jsonb;
begin
  with c as (
    select url from rv_private.store_frontier_v1
     where store_id = store
       and (state = 'pending'
            or (state = 'failed' and attempts < 3 and coalesce(fetched_at, first_seen) < now() - interval '1 hour')
            or (state = 'leased' and lease_until < now()))
     order by state,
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

-- 4. Base-vehicle category -----------------------------------------------------------------------------------------
alter table rv_private.parts drop constraint parts_category_check;
alter table rv_private.parts add constraint parts_category_check check (category = any (array['refrigeration','sanitation',
  'water','windows_doors','heating','body_trim','external_equipment','running_gear','base_vehicle']));
alter table rv_private.aftermarket_assertions_v1 drop constraint aftermarket_assertions_v1_category_check;
alter table rv_private.aftermarket_assertions_v1 add constraint aftermarket_assertions_v1_category_check check (
  category = any (array['refrigeration','sanitation','water','windows_doors','heating','body_trim','external_equipment',
  'running_gear','base_vehicle']));
insert into rv_private.site_categories_v1 (category, slug, label, blurb, sort)
values ('base_vehicle', 'base-vehicle-van-parts', 'Base vehicle (Ducato, Transit, Sprinter)',
        'Filters, brake pads and discs and other service parts for the van a motorhome is built on', 90)
on conflict do nothing;

-- Held only for the missing category: back to the front of the queue.
update rv_private.drive_intake_v1
   set status = 'new', priority = 1, updated_at = now(),
       note = trim(both ' ' from coalesce(note, '') || ' [8 Dec 2026: base_vehicle category now exists (scope approved by Larry 29 Nov); '
              || 'requeued at priority 1 under consumables-first. Base-vehicle parts go in category base_vehicle. Other rules unchanged.]')
 where status = 'held'
   and title ~* '(bosch|\mufi\M|mann[ -]?filter|mahle|purflux|\mfram\M|ashika|hella pagid|errevi|ferodo|\mtrw\M|brembo|textar)'
   and title ~* '(ducato|transit|sprinter|filter|brake|\mOE\M)'
   and coalesce(note, '') ~* '(base.?vehicle)';

-- 5. New Drive files: consumable cross-references and gap makers' spares lists first ------------------------------
update rv_private.drive_intake_v1
   set priority = least(coalesce(priority, 50), 20), updated_at = now(),
       note = trim(both ' ' from coalesce(note, '') || ' [8 Dec 2026: consumables-first priority]')
 where status = 'new'
   and (title ~* '(cross.?ref|interchange|replac|supersed|filter|seal|bearing|anode|igniter|ignitor|electrode|thermocouple|thermistor|board|element|brake shoe|brake pad|pump|fuse|bulb|wiper)'
        or title ~* '\m(dometic|truma|alde|suburban|thetford|norcold|atwood|webasto|eberspächer|eberspacher|valterra|whale|dexter|al-ko|knott)\M.*(spare|parts|service)');

select rv_private.camper_refresh_source_priorities_v1();
