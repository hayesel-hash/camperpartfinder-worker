# CamperPartMatch Amazon acquisition

Camper Supabase owns the private queue, request ledger, verification, reporting and public site integration. The BoatPartMatch Supabase project hosts the independent `cpf-amazon-broker` Edge Function, which uses that project's existing `SCRAPINGDOG_API_KEY`. The broker never claims or updates BoatPartMatch jobs.

Store a 32-byte random token in Camper's Vault under `cpf_amazon_broker_v1`. Inject only its SHA-256 hex digest in place of `__BROKER_AUTH_SHA256__` at broker deployment. Results and logs exclude the raw credential, provider error body and account identifiers.

The `cpf-amazon-acquisition-v1` job calls `rv_private.cpf_amazon_tick()` every ten seconds. One control row and a unique in-flight attempt limit Camper to one outstanding request. The dispatcher reserves a credit before dispatch and releases the reservation only on known unbilled outcomes. The broker checks the shared account balance and concurrency before paid requests. A reported negative thread count triggers one fresh reading, then backoff if the provider still cannot confirm headroom. The budget expires on 2 January 2027.

The 90-part pilot is capped at 250 credits. The `cpf-amazon-pilot-rollout-v1` cron job checks for at least 50 successfully searched parts across three categories, at least ten new parts, at most eight credits per new part, a healthy recent account reading and remaining shared headroom. The rollover opens the existing 60,000-credit allocation and enables continuous queue refill under the same dispatch limits. Pilots that miss these criteria remain capped until reviewed.

Private monitoring views include `cpf_amazon_report`, `cpf_amazon_pilot_readiness`, `cpf_amazon_efficiency`, `cpf_amazon_coverage`, `cpf_amazon_yield`, `cpf_amazon_forecast` and `cpf_amazon_unbranded_candidates`. The live RPC exposes the ASIN and check time for verified offers. It separately preserves five older direct links. The site uses `CAMPER_AMAZON_US_ASSOCIATE_TAG` and displays the affiliate disclosure. The UK tag is configured for the later UK rollout.
