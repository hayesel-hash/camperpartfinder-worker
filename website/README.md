# CamperPartFinder website (camperpartfinder.com)

Built 28 Nov 2026 by ClaudeL from BoatPartMatch's `website/` (hayesel-hash/boatpartfinder): same server-rendered
part pages, manufacturer pages, sitemaps, robots policy, request classification and fail-closed token design,
adapted for caravans, campervans, motorhomes and RVs. Node 22, no dependencies.

```
npm test        # 35 tests: rendering, handlers (stubbed RPC), classification, build safeguard, secret scan
npm run build   # dist/ from an explicit allowlist, with SHA-256 fingerprints in dist/build-manifest.json
```

## Data access

The site reads the live CamperPartMatch Supabase project (`dlijhukwzlqwtmiynncg`) only through the public RPCs in
`supabase/migrations/20261128230000_cpf_site_serving_v1.sql`: `cpf_part_page_v1`, `cpf_search_v1`,
`cpf_brand_pages_v1`, `cpf_category_pages_v1`, `cpf_sitemap_brands_v1`, `cpf_go_v1`, `cpf_log_request_v1`.
Each needs the page token (`CPF_PAGES_TOKEN`, Vercel env, sensitive); its SHA-256 lives in
`rv_private.site_policy_v1.pages_token_sha256`. The publishable key in `api/_lib/db.mjs` is public by design and reads
nothing on its own. No service-role key is used anywhere. Without the token every page fails closed (503).

## Production safeguard

`build.mjs` refuses a production build (`VERCEL_ENV=production`) unless the token is set and the live database answers
`cpf_sitemap_brands_v1` with published manufacturers. This replaces the old fixture-site block. There is no fixture or
sample data in the deployed files; `test/fixtures/` holds real RPC outputs captured from an isolated Postgres loaded
with live rows, used by tests only and excluded from `dist/`.

## Routes

| Path | Handler | Notes |
| --- | --- | --- |
| `/` | static `index.html`, filled at build | part-number search is the dominant feature |
| `/search/?part=` | `api/search.mjs` | server-rendered, noindex, every search counted with its outcome |
| `/parts/`, `/parts/<brand>/` | `api/brand.mjs` | manufacturer index and lists |
| `/parts/<brand>/<number>/` | `api/part.mjs` | part page; upper-case URLs 308 to lower case |
| `/categories/`, `/categories/<slug>/` | `api/category.mjs` | grouped by source-catalogue category |
| `/api/lookup/?part=&manufacturer=` | `api/lookup.mjs` | documented JSON for AI tools (`/ai/`, `/openapi.json`) |
| `/go/<store>/<part id>/` | `api/go.mjs` | click-out; URL from the DB, counted; EPN params only if `EPN_CAMPAIGN_ID` |
| `/sitemap.xml`, `/sitemaps/site.xml`, `/sitemaps/<brand>[/<n>].xml` | `api/sitemap.mjs` | indexable pages only |

`middleware.js` 308-redirects `www.camperpartfinder.com` and `camperpartmatch.com` to the canonical origin and counts
each request by class (visitor type, page kind, referrer platform, country, internal/external). Unknown stays unknown.

## Deployment (Vercel, team LarryAdri)

Project `camperpartmatch` in team `larry-adri`: Framework Other, root directory `website`, build
`npm test && npm run build`, output `dist`, Node 22.x. Environment: `CPF_PAGES_TOKEN` (sensitive, production and
preview), optional `CPF_INTERNAL_KEY` (marks our own checks as internal), optional `EPN_CAMPAIGN_ID`.
`*.vercel.app` hosts send `X-Robots-Tag: noindex`.

Release check: `/`, `/search/?part=8935`, a part page, `/parts/`, `/categories/`, `/api/lookup/?part=8935`,
`/sitemap.xml`, `/robots.txt`; confirm canonical tags, noindex on thin pages, and that no `drive.google.com` link appears.

## Rollback

Site: promote the previous Vercel deployment. Database: the migration is additive; to remove it run
`select cron.unschedule('cpf-site-refresh-v1');` and drop the `public.cpf_*_v1` functions and `rv_private.site_*_v1` /
`rv_private.cpf_*_v1` objects. No existing table is altered.
