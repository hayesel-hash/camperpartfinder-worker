-- eBay matcher at full throttle (Larry, 6 Dec 2026 20:49): every part with a page is now a target.
-- The shared Browse allowance (5,000/day with BoatPartMatch) is still protected: the matcher stops
-- when fewer than 1,200 calls remain, and the camper side never uses more than 2,200 a day.
update rv_private.site_policy_v1 set
  ebay_target_parts = 100000,
  ebay_daily_call_cap = 2200,
  ebay_parts_per_run = 20,
  ebay_details_per_run = 40,
  updated_at = now()
where id;

select cron.alter_job(
  (select jobid from cron.job where jobname = 'cpf-ebay-matcher-v1'),
  schedule := '3,13,23,33,43,53 * * * *',
  command := $cmd$
  select net.http_post(
    url := 'https://xsbdogruzwuoyqbwegnw.supabase.co/functions/v1/cpf-ebay-matcher',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-cpf-ebay-token', (select decrypted_secret from vault.decrypted_secrets where name = 'cpf_ebay_matcher_token_v1')),
    body := '{"limit":20,"details":40}'::jsonb,
    timeout_milliseconds := 150000)
$cmd$);
