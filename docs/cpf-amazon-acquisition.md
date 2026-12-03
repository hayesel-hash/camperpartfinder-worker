# CamperPartMatch Amazon acquisition

The Camper Supabase project owns the private queue, request ledger, stock verification, reporting and website serving. The BoatPartMatch project hosts the authenticated `cpf-amazon-broker` Edge Function, which uses its existing `SCRAPINGDOG_API_KEY` and shares the live Scrapingdog account limits. The broker does not claim or update BoatPartMatch jobs.

Use a 32-byte random token in Camper's Vault as `cpf_amazon_broker_v1`. Inject its SHA-256 hex digest in place of `__BROKER_AUTH_SHA256__` when deploying the broker. The raw token belongs in Vault. The worker uses the provider's US Search and Product endpoints and conservatively reserves one credit before dispatch, releasing reservations only for known unbilled outcomes. The account counter is shared across projects.

The production database scheduler runs `select rv_private.cpf_amazon_tick()` every ten seconds under the cron job `cpf-amazon-acquisition-v1`. The control row separately governs dispatch cadence, the 2 January 2027 cutoff, account credit floor, and pilot cap. The initial pilot configuration is 75 parts and 250 credits. A control row lock and an in-flight ledger enforce one outstanding Camper request. `stop_reason` records circuit breaker and budget-related blocks.

Query the private views `cpf_amazon_report`, `cpf_amazon_efficiency`, `cpf_amazon_coverage` and `cpf_amazon_yield` to monitor operation. The live page RPC exposes ASIN and verification time for new offers. It also preserves five pre-existing direct links in a separate table. The server-rendered site uses `CAMPER_AMAZON_US_ASSOCIATE_TAG` for US links.
