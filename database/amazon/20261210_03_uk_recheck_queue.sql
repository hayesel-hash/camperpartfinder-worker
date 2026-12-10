-- Purpose: Step C. Queue one amazon.co.uk check (GB verify job, same ASIN) for every US-linked part
-- (cpf_amazon_products US + cpf_amazon_legacy) that has no GB row yet. ~1 credit each.
-- New US products are queued automatically by trigger cpf_amazon_queue_gb_check (file 01).
--
-- ROLLBACK (cancel the unsent part of the queue; sent ones already cost their credit):
--   update rv_private.cpf_amazon_jobs set state='rejected' where market='GB' and route='uk_recheck' and state='pending';

insert into rv_private.cpf_amazon_jobs(part_id,kind,asin,route,market)
select s.part_id,'verify',s.asin,'uk_recheck','GB'
from (
  select part_id, asin from rv_private.cpf_amazon_products where market='US'
  union all
  select l.part_id, l.asin from rv_private.cpf_amazon_legacy l
  where not exists (select 1 from rv_private.cpf_amazon_products p where p.market='US' and p.part_id=l.part_id)
) s
where exists (select 1 from rv_private.cpf_amazon_targets t where t.part_id=s.part_id)
  and s.asin ~ '^[A-Z0-9]{10}$'
  and not exists (select 1 from rv_private.cpf_amazon_products g where g.market='GB' and g.part_id=s.part_id)
on conflict do nothing;
