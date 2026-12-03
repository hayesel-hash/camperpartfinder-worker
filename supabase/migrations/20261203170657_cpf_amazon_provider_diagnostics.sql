create or replace function rv_private.cpf_amazon_tick()
returns text language plpgsql set search_path='' as $$
declare
  c rv_private.cpf_amazon_control%rowtype;
  a rv_private.cpf_amazon_attempts%rowtype;
  j rv_private.cpf_amazon_jobs%rowtype;
  t rv_private.cpf_amazon_targets%rowtype;
  r net._http_response%rowtype;
  doc jsonb; http integer; submitted bigint; reason text; runner text;
  is_skip boolean; is_retry boolean; refund integer; candidate_count integer;
begin
  select * into c from rv_private.cpf_amazon_control where id for update;
  update rv_private.cpf_amazon_control set last_tick=now() where id;
  if c.enabled and c.stop_reason='provider_circuit_breaker' and c.next_dispatch<=now() then
    update rv_private.cpf_amazon_control set failures=0,stop_reason=null where id returning * into c;
  end if;
  select * into a from rv_private.cpf_amazon_attempts where finished_at is null;
  if found then
    select * into r from net._http_response where id=a.id;
    if not found and a.started_at>now()-interval '100 seconds' then return 'in_flight'; end if;
    if r.status_code=200 and r.content is not null then
      begin
        doc := r.content::jsonb;
      exception when invalid_text_representation then
        doc := null;
      end;
    end if;
    select * into strict j from rv_private.cpf_amazon_jobs where id=a.job_id;
    http := coalesce((doc->>'status')::integer,r.status_code,0);
    is_skip := coalesce((doc->>'skipped')::boolean,false);
    reason := coalesce(doc->>'reason',case when doc is null then 'broker_timeout_or_error' end);
    if http=200 and reason is null and j.kind='search' and jsonb_typeof(doc->'results')='array' then
      candidate_count := rv_private.cpf_amazon_add_candidates(j.part_id,doc->'results');
      reason := 'search_complete';
      doc := doc || jsonb_build_object('candidates_added',candidate_count);
    elsif http=200 and reason is null and j.kind='verify' and jsonb_typeof(doc->'product')='object' then
      reason := rv_private.cpf_amazon_verify(j.part_id,j.asin,doc->'product');
    end if;
    reason := coalesce(reason,'unexpected_broker_response');
    refund := case when is_skip or (doc is not null and http in (400,401,403,410,429,500,502,503,504))
      then 1 else 0 end;
    is_retry := not is_skip and (http in (0,429,500,502,503,504)
      or (j.kind='verify' and reason='provider_retrieval_400'))
      and reason not in ('provider_auth','provider_quota','missing_provider_secret')
      and j.tries<2;
    update rv_private.cpf_amazon_attempts set finished_at=now(),status=http,outcome=reason,
      credits=1-refund,evidence=doc where id=a.id;
    update rv_private.cpf_amazon_jobs set
      state=case when is_skip or is_retry then 'pending'
        when reason in ('verified','search_complete','already_covered') then 'done' else 'rejected' end,
      tries=tries-is_skip::integer,
      not_before=case when is_retry then now()+interval '5 minutes' else not_before end
      where id=j.id;
    update rv_private.cpf_amazon_control set
      credits_committed=credits_committed-refund,
      account=case when doc->'account' is not null then doc->'account' else account end,
      failures=case when reason='account_concurrency' then failures
        when http in (0,401,403,429) or http>=500 or
             reason in ('broker_timeout_or_error','unclassified_http_error','invalid_json','unexpected_broker_response')
          then failures+1 else 0 end,
      next_dispatch=case when reason='account_concurrency' then now()+interval '20 seconds'
        when http=429 then now()+make_interval(secs=>greatest(90,least(3600,coalesce((doc->>'retry_after')::int,0))))
        when reason='account_limits_unconfirmed' then now()+interval '20 seconds'
        else next_dispatch end,
      stop_reason=case when reason in ('account_reserve','provider_auth','provider_quota',
        'missing_provider_secret','invalid_job') then reason
        when http=200 and not is_skip and (doc->'account'->>'used')::int>(doc->'account_before'->>'used')::int
          + 5 + ceil(extract(epoch from now()-a.started_at)/10)
          then 'unexpected_shared_credit_delta'
        else stop_reason end
      where id;
    select * into c from rv_private.cpf_amazon_control where id;
  end if;
  if not c.enabled or c.stop_reason is not null or c.expires_at<=now() or c.credits_committed>=c.credit_cap
    then return coalesce(c.stop_reason,'disabled_or_budget_exhausted'); end if;
  if c.failures>=4 then
    update rv_private.cpf_amazon_control set stop_reason='provider_circuit_breaker',next_dispatch=now()+interval '15 minutes' where id;
    return 'provider_circuit_breaker';
  end if;
  if c.last_dispatch+c.min_interval>now() or c.next_dispatch>now() then return 'paced'; end if;
  perform rv_private.cpf_amazon_refill() where not exists (
    select 1 from rv_private.cpf_amazon_jobs where state='pending');
  select x.* into j from rv_private.cpf_amazon_jobs x
  join rv_private.cpf_amazon_targets target on target.part_id=x.part_id
  where x.state='pending' and x.not_before<=now()
    and not exists (select 1 from rv_private.cpf_amazon_products p where p.part_id=x.part_id)
  order by (x.kind='verify') desc,target.priority desc,x.id limit 1;
  if not found then
    update rv_private.cpf_amazon_jobs q set state='done'
    where state='pending' and exists(select 1 from rv_private.cpf_amazon_products p where p.part_id=q.part_id);
    if c.pilot_limit is null then perform rv_private.cpf_amazon_refill(); end if;
    return 'queue_idle';
  end if;
  select * into strict t from rv_private.cpf_amazon_targets where part_id=j.part_id;
  select decrypted_secret into runner from vault.decrypted_secrets where name='cpf_amazon_broker_v1';
  if runner is null then return 'missing_broker_secret'; end if;
  submitted := net.http_post(
    url:='https://xsbdogruzwuoyqbwegnw.supabase.co/functions/v1/cpf-amazon-broker',
    headers:=jsonb_build_object('Content-Type','application/json','x-cpf-amazon-runner',runner),
    body:=jsonb_build_object('kind',j.kind,'query',t.query,'asin',j.asin,'reserve_floor',c.reserve_floor,'retry',j.tries>0),
    timeout_milliseconds:=80000);
  insert into rv_private.cpf_amazon_attempts(id,job_id) values(submitted,j.id);
  update rv_private.cpf_amazon_jobs set state='sent',tries=tries+1 where id=j.id;
  update rv_private.cpf_amazon_control set credits_committed=credits_committed+1,last_dispatch=now() where id;
  return 'dispatched_'||j.kind;
end
$$;


create view rv_private.cpf_amazon_unbranded_candidates with (security_invoker=true) as
select t.part_id,t.maker,t.part_number,t.category,listing->>'asin' asin,
       listing->>'title' title,a.started_at as searched_at
from rv_private.cpf_amazon_attempts a join rv_private.cpf_amazon_jobs j on j.id=a.job_id
join rv_private.cpf_amazon_targets t on t.part_id=j.part_id
cross join lateral jsonb_array_elements(
  case when jsonb_typeof(a.evidence->'results')='array' then a.evidence->'results' else '[]'::jsonb end) listing
where j.kind='search' and a.outcome='search_complete'
  and a.started_at>=now()-interval '14 days'
  and rv_private.cpf_amazon_number_in(listing->>'title',t.part_number)
  and not rv_private.cpf_amazon_brand_ok(t.maker,listing->>'title',true)
  and not exists(select 1 from rv_private.cpf_amazon_products p where p.part_id=t.part_id)
  and not exists(select 1 from rv_private.cpf_amazon_jobs v where v.kind='verify' and v.asin=listing->>'asin');
;