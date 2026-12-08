-- Follow-up to cpf_consumables_priority_v1: vehicle builders' own-numbered parts (Winnebago "SEAL, DOOR", Airstream
-- trim seals) count as consumables by name but have almost no aftermarket, so they are ranked after component makers
-- (Dometic, Truma, Suburban, Thetford ...), whose wear parts aftermarket makers actually replace.
create or replace function rv_private.cpf_is_vehicle_builder_v1(p_name text)
returns boolean language sql immutable set search_path = pg_catalog as $$
  select coalesce(p_name, '') ~* '^(winnebago|airstream|jayco|keystone|forest river|thor|grand design|newmar|tiffin|fleetwood|coachmen|heartland|swift|bailey|elddis|coachman|hymer|knaus|hobby|adria|dethleffs|bürstner|burstner|fendt|tabbert|carado|sunlight|rapido|pilote|chausson|benimar|auto-trail|auto-sleeper|lunar)\M'
$$;

create or replace function rv_private.camper_refresh_source_priorities_v1()
returns jsonb language plpgsql set search_path to 'pg_catalog' as $function$
declare n integer;
begin
if not pg_try_advisory_xact_lock(741920975::bigint) then return '{"busy":true}'::jsonb; end if;
with gap as (
  select manufacturer, sum(gap)::int as consumable_gap from rv_private.consumable_coverage_v1
   where not rv_private.cpf_is_vehicle_builder_v1(manufacturer) group by 1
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
return jsonb_build_object('worklist_rows_scored', n, 'basis', 'unlinked consumable parts, component makers (vehicle builders excluded)');
end $function$;

select rv_private.camper_refresh_source_priorities_v1();
