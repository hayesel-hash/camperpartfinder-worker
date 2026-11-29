-- Priority makers for Drive intake (Larry, 29 Nov 2026 19:31): aftermarket makers that
-- publish number-for-number replacement statements jump the intake queue.
-- Lower priority value = claimed sooner. Existing values run 10..90.

create table if not exists rv_private.drive_priority_makers_v1 (
  maker text primary key,
  pattern text not null,       -- case-insensitive regex matched against file title
  priority int not null,
  note text
);

insert into rv_private.drive_priority_makers_v1 (maker, pattern, priority, note) values
  ('Maypole', '\mmaypole\M', 1, 'Knott/AL-KO compatible brake shoes; instructions give Knott refs'),
  ('URB', '\murb\M', 1, 'E-marked Knott/AL-KO compatible brake shoes'),
  ('Dinosaur Electronics', '\mdinosaur\M', 2, 'Dometic/Norcold/Atwood/Suburban board cross-reference charts'),
  ('MC Enterprises', '\mmc[ -]?enterprises\M|\mmcenterprises\M', 3, 'Suburban/Atwood furnace and water-heater parts'),
  ('Leisure Coachworks', 'leisure[ -]?coachworks', 3, 'Atwood/Suburban furnace motors'),
  ('Micro-Air', 'micro[ -]?air|easy[ -]?touch', 4, 'EasyTouch thermostat replacement lists'),
  ('Progressive Dynamics', 'progressive[ -]?dynamics|\mpd[0-9]{4}', 4, 'Converter replacement sections'),
  ('Seaflo', '\mseaflo\M', 5, 'Shurflo/Flojet compatible pumps'),
  ('Remco', '\mremco\M', 5, 'Compatible pumps'),
  ('Vintage Trailer Supply', 'vintage[ -]?trailer[ -]?supply|\mvts[- ]?[0-9]', 5, 'Reproduction Airstream parts')
on conflict (maker) do update set pattern=excluded.pattern, priority=excluded.priority, note=excluded.note;

create or replace function rv_private.drive_intake_priority_trg_v1()
returns trigger language plpgsql as $$
declare m record;
begin
  select maker, priority into m
    from rv_private.drive_priority_makers_v1
   where coalesce(new.title,'') ~* pattern
   order by priority limit 1;
  if found and (new.priority is null or new.priority > m.priority) then
    new.priority := m.priority;
    if new.lane is null or new.lane not in ('aftermarket_xref') then
      new.note := trim(both ' ' from coalesce(new.note,'') || ' [priority maker: ' || m.maker || ']');
    end if;
  end if;
  return new;
end $$;

drop trigger if exists drive_intake_priority_v1 on rv_private.drive_intake_v1;
create trigger drive_intake_priority_v1
  before insert or update of title, priority on rv_private.drive_intake_v1
  for each row execute function rv_private.drive_intake_priority_trg_v1();

-- Claim in priority order first, then the existing lane order.
create or replace function rv_private.claim_drive_intake_v1(p_session text, p_lane text default null, p_limit integer default 1)
returns setof rv_private.drive_intake_v1 language sql as $function$
  update rv_private.drive_intake_v1 d
     set status='claimed', claimed_by=p_session, claimed_at=now(), updated_at=now()
   where d.drive_file_id in (
     select drive_file_id from rv_private.drive_intake_v1
      where (status='new' or (status='claimed' and claimed_at < now() - interval '3 hours'))
        and (p_lane is null or lane = p_lane)
      order by coalesce(priority, 50),
               case lane when 'aftermarket_xref' then 0 when 'oem_parts_list' then 1 when 'oem_parts_book' then 2 else 3 end,
               title
      limit p_limit for update skip locked)
  returning d.*;
$function$;

-- Re-rank anything already registered (including held files from these makers).
update rv_private.drive_intake_v1 set title = title
 where exists (select 1 from rv_private.drive_priority_makers_v1 p where title ~* p.pattern);

create or replace view rv_private.drive_priority_queue_v1 as
select d.priority, p.maker, d.status, d.lane, d.title, d.updated_at
  from rv_private.drive_intake_v1 d
  join lateral (select maker from rv_private.drive_priority_makers_v1 pm
                 where d.title ~* pm.pattern order by pm.priority limit 1) p on true
 order by d.priority, d.title;
