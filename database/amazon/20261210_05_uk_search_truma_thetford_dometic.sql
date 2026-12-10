-- Purpose: Step E continuation. The UK sample (file 04) found Truma at 1/20 (5%, above the 2% bar);
-- AL-KO 0/40, Whale 0/20, Knott 0/10, Suspa 0/10, HELLA PAGID 0/10 (Amazon UK mostly returns
-- no results for those numbers). Queue UK searches for every Truma, Thetford and Dometic target
-- with no GB link yet, at normal priority.
--
-- ROLLBACK: update rv_private.cpf_amazon_jobs set state='rejected'
--             where state='pending' and route='uk_search_eu_20261210';
insert into rv_private.cpf_amazon_jobs(part_id, kind, state, not_before, tries, route, market)
select t.part_id, 'search', 'pending', now(), 0, 'uk_search_eu_20261210', 'GB'
from rv_private.cpf_amazon_targets t
where t.maker in ('Truma','Thetford','Dometic')
  and not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=t.part_id and p.market='GB')
on conflict do nothing;
