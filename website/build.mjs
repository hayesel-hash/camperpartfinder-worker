// Build: copy the explicit asset allowlist to dist/, fill the homepage from the live database, render the static
// pages, and write SHA-256 fingerprints to dist/build-manifest.json.
//
// Production safeguard (replaces the old fixture-site block): a production build (VERCEL_ENV=production) fails
// unless CPF_PAGES_TOKEN is set and the live database answers cpf_sitemap_brands_v1 with published
// manufacturers. Preview and local builds may proceed without live data, with empty homepage lists.
import {mkdir, readFile, writeFile, rm, readdir} from 'node:fs/promises';
import {readTesseractFiles} from './vendor-tesseract.mjs';
import {createHash} from 'node:crypto';
import {fillHome, shell, renderNotFound, injectTracker} from './api/_lib/render.mjs';
import {rpc, pagesToken} from './api/_lib/db.mjs';

export const INDEXNOW_KEY = '52c93d621e153d2f661cadf69dbac40a';
import {PAGES, LLMS_TXT, OPENAPI} from './static-pages.mjs';

export async function loadLive(env = process.env, rpcImpl = rpc) {
  const token = pagesToken(env);
  if (!token) return {live: null, reason: 'CPF_PAGES_TOKEN is not set'};
  try {
    const live = await rpcImpl('cpf_sitemap_brands_v1', {p_token: token});
    if (live?.error) return {live: null, reason: 'database refused the token (' + live.error + ')'};
    if (!Array.isArray(live?.brands) || !live.brands.length) return {live: null, reason: 'no published manufacturers'};
    return {live, reason: null};
  } catch (e) {
    return {live: null, reason: 'database unreachable: ' + e.message};
  }
}

export function assertProductionReady(env, result) {
  if (env.VERCEL_ENV === 'production' && !result.live) {
    throw new Error('Refusing production build: live database integration not validated (' + result.reason + ').');
  }
}

async function main() {
  const result = await loadLive();
  assertProductionReady(process.env, result);
  if (result.live) console.log('Live data:', result.live.brands.length, 'manufacturers,', result.live.totals?.pages, 'part pages');
  else console.warn('WARNING: building without live data (' + result.reason + '). Homepage lists will be empty. Not allowed in production.');

  const dist = new URL('./dist/', import.meta.url);
  await rm(dist, {recursive: true, force: true});
  await mkdir(dist, {recursive: true});
  const files = {};
  const put = async (rel, data) => {
    const target = new URL(rel, dist);
    await mkdir(new URL('./', target), {recursive: true});
    await writeFile(target, data);
    files[rel] = createHash('sha256').update(data).digest('hex');
  };
  const home = fillHome(await readFile(new URL('./index.html', import.meta.url), 'utf8'), result.live || {});
  await put('index.html', injectTracker(home));
  for (const asset of ['style.css', 'robots.txt', 'photo-search.mjs']) await put(asset, await readFile(new URL('./' + asset, import.meta.url)));
  await put('icon.svg', await readFile(new URL('./static/icon.svg', import.meta.url)));
  // Fixed illustrations on white (homepage hero, category tiles): Autodoc-style restyle, 8 Dec 2026.
  for (const f of (await readdir(new URL('./static/img/', import.meta.url))).filter((x) => /^[a-z0-9-]+\.(svg|webp|jpg)$/.test(x)).sort()) {
    await put('img/' + f, await readFile(new URL('./static/img/' + f, import.meta.url)));
  }
  // Photo search text reader (8 Dec 2026), served from our own domain; see vendor-tesseract.mjs.
  for (const [rel, data] of await readTesseractFiles()) await put(rel, data);
  // IndexNow key file (Bing, Copilot, ChatGPT search, Yandex): public by design; the database submits changed URLs.
  await put(INDEXNOW_KEY + '.txt', INDEXNOW_KEY);
  for (const [rel, p] of Object.entries(PAGES)) await put(rel, shell({title: p.title, description: p.description, canonical: p.canonical, body: p.body, jsonld: p.jsonld || []}));
  await put('404.html', renderNotFound(null));
  await put('llms.txt', LLMS_TXT);
  await put('openapi.json', JSON.stringify(OPENAPI, null, 2) + '\n');
  const manifest = {built_at: new Date().toISOString(), vercel_env: process.env.VERCEL_ENV || 'local', live_data: Boolean(result.live),
    live_reason: result.reason, refreshed_at: result.live?.refreshed_at || null, totals: result.live?.totals || null, files};
  await writeFile(new URL('build-manifest.json', dist), JSON.stringify(manifest, null, 2) + '\n');
  console.log('Built', Object.keys(files).length, 'files into dist/.');
}

if (import.meta.url === new URL(process.argv[1], 'file://').href) await main();
