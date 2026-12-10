-- Purpose: Step A (no credits). Re-judge every past US verify rejection with stored product evidence
-- using cpf_amazon_judge_v5 (Larry's 9 Dec rules + buyable rule) and publish what now passes.
-- Publishing goes through cpf_amazon_verify_v5, so each new US product also queues a UK check (trigger).
--
-- ROLLBACK (removes only the links this step added; needs Larry's OK as it deletes rows):
--   delete from rv_private.cpf_amazon_jobs where market='GB' and route='uk_recheck' and state='pending'
--     and part_id in (select part_id from rv_private.cpf_amazon_products where evidence ? 'rescored_20261210');
--   delete from rv_private.cpf_amazon_products where market='US' and evidence ? 'rescored_20261210';

-- Dry run (what would change):
-- with r as (...same CTE as below...) select outcome, split_part(v,'|',1), count(*) from rs group by 1,2;

do $$
declare rec record; res text; n int := 0;
begin
  for rec in
    with r as (
      select distinct on (j.id) j.id, j.part_id, j.asin, a.id attempt_id, a.evidence->'product' p
      from rv_private.cpf_amazon_jobs j join rv_private.cpf_amazon_attempts a on a.job_id=j.id
      where j.kind='verify' and j.market='US'
        and a.outcome in ('stock_unconfirmed','number_mismatch','aftermarket_review','aftermarket_or_metadata_review','manufacturer_mismatch')
        and jsonb_typeof(a.evidence->'product')='object'
      order by j.id, a.started_at desc)
    select r.*, t.maker, t.part_number from r join rv_private.cpf_amazon_targets t using(part_id)
    where not exists (select 1 from rv_private.cpf_amazon_products x where x.market='US' and (x.part_id=r.part_id or x.asin=r.asin))
      and rv_private.cpf_amazon_judge_v5(t.maker,t.part_number,r.p) like 'verified|%'
  loop
    res := rv_private.cpf_amazon_verify_v5(rec.part_id, rec.asin, rec.p, 'US');
    if res='verified' then
      update rv_private.cpf_amazon_products set evidence=evidence||jsonb_build_object('rescored_20261210',true,'rescored_from_attempt',rec.attempt_id)
        where market='US' and part_id=rec.part_id;
      update rv_private.cpf_amazon_jobs set state='done' where id=rec.id;
      n := n+1;
    end if;
  end loop;
  raise notice 'rescored and published: %', n;
end $$;
