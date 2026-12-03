create view rv_private.cpf_amazon_pilot_readiness with (security_invoker=true) as
with searched as (
  select count(distinct j.part_id) parts_searched, count(distinct t.category) categories_searched
  from rv_private.cpf_amazon_attempts a join rv_private.cpf_amazon_jobs j on j.id=a.job_id
  join rv_private.cpf_amazon_targets t on t.part_id=j.part_id where a.outcome='search_complete'
), acquired as (
  select count(*) new_parts from rv_private.cpf_amazon_products
)
select c.pilot_limit,c.enabled,c.stop_reason,s.parts_searched,s.categories_searched,a.new_parts,
  round(c.credits_committed::numeric/nullif(a.new_parts,0),2) credits_per_new_part,
  coalesce(c.enabled and c.pilot_limit is not null and c.stop_reason is null
    and c.expires_at>now() and c.account->>'status'='200'
    and (c.account->>'remaining')::int>c.reserve_floor
    and s.parts_searched>=50 and s.categories_searched>=3
    and a.new_parts>=10 and c.credits_committed<=8*a.new_parts,false) ready_to_expand
from rv_private.cpf_amazon_control c cross join searched s cross join acquired a where c.id;

create function rv_private.cpf_amazon_expand_if_ready() returns text
language plpgsql set search_path='' as $$
begin
  perform 1 from rv_private.cpf_amazon_control where id for update;
  if not (select ready_to_expand from rv_private.cpf_amazon_pilot_readiness)
    then return 'pilot'; end if;
  update rv_private.cpf_amazon_control set pilot_limit=null,credit_cap=60000 where id;
  return 'production';
end
$$;
revoke execute on function rv_private.cpf_amazon_expand_if_ready() from public,anon,authenticated;

select cron.schedule('cpf-amazon-pilot-rollout-v1','* * * * *','select rv_private.cpf_amazon_expand_if_ready()');;