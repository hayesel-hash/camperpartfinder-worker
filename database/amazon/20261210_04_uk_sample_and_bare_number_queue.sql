-- Purpose: queue Step E (200-part Amazon UK search sample, European makers, moved up the
-- order for about an hour) and Step D (US bare-number re-searches, held 48 h so Larry's
-- "<Maker> <number>" re-run goes first). Larry approved spending the ~80k credits that expire 2 Jan 2027.
--
-- ROLLBACK (no data loss; only stops queued work and restores priorities):
--   update rv_private.cpf_amazon_targets t set priority=b.priority
--     from rv_private.cpf_amazon_priority_bump_20261210 b where b.part_id=t.part_id;
--   update rv_private.cpf_amazon_jobs set state='rejected'
--     where state='pending' and route in ('uk_search_sample_20261210','us_bare_number_20261210');
--   -- dropping rv_private.cpf_amazon_priority_bump_20261210 afterwards needs Larry's OK.

-- 1. Step E sample: 200 European-maker targets with no GB link yet.
create table if not exists rv_private.cpf_amazon_priority_bump_20261210 (
  part_id uuid primary key, priority numeric not null, bumped_at timestamptz default now());

with quota(maker, n) as (values ('AL-KO',40),('BPW',40),('Truma',20),('Whale',20),('Fiat',15),
  ('Mercedes-Benz',15),('Suspa',10),('Bosch',10),('Errevi',10),('HELLA PAGID',10),('Knott',10)),
pick as (
  select t.part_id, t.priority from (
    select t.*, row_number() over (partition by t.maker order by random()) rn
    from rv_private.cpf_amazon_targets t
    where not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=t.part_id and p.market='GB')
  ) t join quota q on q.maker=t.maker and t.rn<=q.n),
saved as (
  insert into rv_private.cpf_amazon_priority_bump_20261210(part_id, priority)
  select part_id, priority from pick on conflict do nothing returning part_id)
insert into rv_private.cpf_amazon_jobs(part_id, kind, state, not_before, tries, route, market)
select part_id, 'search', 'pending', now(), 0, 'uk_search_sample_20261210', 'GB' from saved
on conflict do nothing;

update rv_private.cpf_amazon_targets t set priority=t.priority+10000
  from rv_private.cpf_amazon_priority_bump_20261210 b where b.part_id=t.part_id and t.priority<10000;
-- Restore after the sample has run (the first line of the rollback above).

-- 2. Step D: US bare-number searches for targets still without a US link, numbers of 6+
--    characters only (shorter bare numbers are mostly noise). Parts linked by the re-run in
--    the meantime are skipped by the tick, which never picks a part already linked in that market.
insert into rv_private.cpf_amazon_jobs(part_id, kind, state, not_before, tries, route, market, query)
select t.part_id, 'search', 'pending', now()+interval '48 hours', 0, 'us_bare_number_20261210', 'US', t.part_number
from rv_private.cpf_amazon_targets t
where length(t.number_norm)>=6
  and not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=t.part_id and p.market='US')
on conflict do nothing;
