import {test} from 'node:test';
import assert from 'node:assert/strict';
import {fixture, fakeRequest, fakeResponse, stubRpc, withEnv, TOKEN} from './helpers.mjs';
import part from '../api/part.mjs';
import search from '../api/search.mjs';
import lookup, {toLookup, relationshipOf} from '../api/lookup.mjs';
import brand from '../api/brand.mjs';
import category from '../api/category.mjs';
import sitemap from '../api/sitemap.mjs';
import go, {withAffiliate, withoutAffiliate} from '../api/go.mjs';

// Headers a real browser sends when a person clicks a link.
const CLICK = {'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', 'sec-fetch-mode': 'navigate', 'sec-fetch-user': '?1', 'sec-fetch-site': 'same-origin'};
// What the page tracker adds to a /go/amazon… link when a person clicks it.
const PROOF = (now = Date.now()) => ({ref: 'google', c: now.toString(36)});
import middleware, {logArgs, ALIASES} from '../middleware.js';
import {PUBLISHABLE_KEY} from '../api/_lib/db.mjs';

const env = {CPF_PAGES_TOKEN: TOKEN};

test('part page: 200 from the live RPC with the token, IP and bot flag passed through', () => withEnv(env, async () => {
  const s = stubRpc({cpf_part_page_v1: fixture('page-air-lift-86001.json')});
  try {
    const res = fakeResponse();
    await part(fakeRequest({b: 'air-lift', n: '86001'}, {'user-agent': 'Googlebot/2.1'}), res);
    assert.equal(res.statusCode, 200);
    assert.match(res.headers['cache-control'], /s-maxage=21600/);
    assert.match(res.body, /Air Lift 86001/);
    const c = s.calls[0];
    assert.equal(c.name, 'cpf_part_page_v1');
    assert.deepEqual(c.args, {p_token: TOKEN, p_client_ip: '203.0.113.9', p_search_bot: true, p_brand_slug: 'air-lift', p_number_slug: '86001'});
    assert.equal(c.headers.apikey, PUBLISHABLE_KEY);
  } finally { s.restore(); }
}));

test('part page: unknown, unpublished, rate-limited, refused and down', () => withEnv(env, async () => {
  for (const [answer, status] of [[{error: 'not_found', known_part: true}, 404], [{error: 'rate_limited'}, 429], [{error: 'forbidden'}, 503], [new Error('down'), 503]]) {
    const s = stubRpc({cpf_part_page_v1: answer});
    try {
      const res = fakeResponse();
      await part(fakeRequest({b: 'wfco', n: '8935'}), res);
      assert.equal(res.statusCode, status, JSON.stringify(String(answer)));
      assert.match(res.body, /noindex,follow/);
      if (status === 404) assert.match(res.body, /no documented replacement or cross-reference yet/);
    } finally { s.restore(); }
  }
}));

test('part page: upper-case URLs redirect to the canonical lower-case URL; junk is 404 without a DB call', () => withEnv(env, async () => {
  const s = stubRpc({});
  try {
    let res = fakeResponse();
    await part(fakeRequest({b: 'WFCO', n: 'WF-8935'}), res);
    assert.equal(res.statusCode, 308);
    assert.equal(res.headers.location, '/parts/wfco/wf-8935/');
    res = fakeResponse();
    await part(fakeRequest({b: 'wfco', n: '../../etc'}), res);
    assert.equal(res.statusCode, 404);
    assert.equal(s.calls.length, 0);
  } finally { s.restore(); }
}));

test('no token configured: pages fail closed with 503 and never call the database', () => withEnv({CPF_PAGES_TOKEN: undefined}, async () => {
  const s = stubRpc({});
  try {
    for (const [h, q] of [[part, {b: 'a', n: 'b'}], [search, {part: '8935'}], [lookup, {part: '8935'}], [brand, {}], [category, {}], [sitemap, {}]]) {
      const res = fakeResponse();
      await h(fakeRequest(q), res);
      assert.equal(res.statusCode, 503);
    }
    assert.equal(s.calls.length, 0);
  } finally { s.restore(); }
}));

test('search: logs visitor class and channel, renders results, never cached', () => withEnv(env, async () => {
  const s = stubRpc({cpf_search_v1: fixture('search-86001.json')});
  try {
    const res = fakeResponse();
    await search(fakeRequest({part: '  86001 '}, {'user-agent': 'Mozilla/5.0 (compatible; ChatGPT-User/1.0)'}), res);
    assert.equal(res.statusCode, 200);
    assert.equal(res.headers['cache-control'], 'private, no-store');
    assert.equal(res.headers['x-robots-tag'], 'noindex, follow');
    const a = s.calls[0].args;
    assert.equal(a.p_query, '86001');
    assert.equal(a.p_agent, 'chatgpt-user');
    assert.equal(a.p_origin, 'external');
    assert.equal(a.p_channel, 'web');
    const empty = fakeResponse();
    await search(fakeRequest({}), empty);
    assert.equal(empty.statusCode, 302);
  } finally { s.restore(); }
}));

test('lookup JSON: typed relationships with sources and restrictions; CORS; api channel', () => withEnv(env, async () => {
  const s = stubRpc({cpf_search_v1: fixture('search-86001.json')});
  try {
    const res = fakeResponse();
    await lookup(fakeRequest({part: '86001'}), res);
    assert.equal(res.statusCode, 200);
    assert.equal(res.headers['access-control-allow-origin'], '*');
    assert.match(res.headers['content-type'], /application\/json/);
    const body = JSON.parse(res.body);
    assert.equal(body.schema_version, '1.0');
    assert.equal(body.result, 'verified_alternatives');
    const p = body.parts[0];
    assert.equal(p.url, 'https://camperpartfinder.com/parts/air-lift/86001/');
    assert.ok(p.relationships.length > 0);
    for (const r of p.relationships) {
      assert.ok(['replaces', 'replaced_by', 'superseded_by', 'supersedes', 'aftermarket_replacement', 'is_aftermarket_replacement_for',
        'conversion_kit_replacement', 'is_conversion_kit_for', 'same_standard_designation'].includes(r.relationship));
      assert.ok(r.source.publisher);
      assert.ok(r.source.url === null || r.source.url.startsWith('https://'));
      assert.ok(Array.isArray(r.restrictions));
    }
    assert.match(body.notice, /not verified fitment/);
    assert.equal(s.calls[0].args.p_channel, 'api');
    const bad = fakeResponse();
    await lookup(fakeRequest({}), bad);
    assert.equal(bad.statusCode, 400);
  } finally { s.restore(); }
}));

test('lookup mapping of relationship directions', () => {
  assert.equal(relationshipOf({kind: 'supersession', direction: 'replaced_by'}), 'superseded_by');
  assert.equal(relationshipOf({kind: 'supersession', direction: 'replaces'}), 'supersedes');
  assert.equal(relationshipOf({kind: 'aftermarket_replacement', direction: 'replaces'}), 'is_aftermarket_replacement_for');
  assert.equal(relationshipOf({kind: 'standard_designation_equivalent', direction: 'equivalent'}), 'same_standard_designation');
  const nf = toLookup(fixture('search-notfound.json'));
  assert.equal(nf.result, 'not_found');
  assert.ok(nf.suggestions.every((x) => /not a match/.test(x.note)));
});

test('brand, category and sitemap handlers', () => withEnv(env, async () => {
  const s = stubRpc({cpf_sitemap_brands_v1: fixture('sitemap-brands.json'), cpf_brand_pages_v1: fixture('brand-grote.json'), cpf_category_pages_v1: fixture('category.json')});
  try {
    for (const [h, q, re] of [[brand, {}, /manufacturers/], [brand, {b: 'grote'}, /Grote parts/], [category, {}, /by category/], [category, {c: 'exterior-electrical-equipment'}, /Exterior/]]) {
      const res = fakeResponse();
      await h(fakeRequest(q), res);
      assert.equal(res.statusCode, 200, JSON.stringify(q));
      assert.match(res.body, re);
    }
    for (const [q, re] of [[{}, /<sitemapindex/], [{b: 'site'}, /<urlset/], [{b: 'grote'}, /<urlset/]]) {
      const res = fakeResponse();
      await sitemap(fakeRequest(q), res);
      assert.equal(res.statusCode, 200);
      assert.match(res.headers['content-type'], /xml/);
      assert.match(res.body, re);
    }
    const res = fakeResponse();
    await brand(fakeRequest({b: 'Grote'}), res);
    assert.equal(res.statusCode, 308);
  } finally { s.restore(); }
}));

test('an Amazon click-out opens the exact product and preserves the stored affiliate tag', () => withEnv(env, async () => {
  for (const [url, status] of [
    ['https://www.amazon.co.uk/dp/B000XBGTTC?tag=verified-21', 302],
    ['https://www.amazon.co.uk/s?k=9600000535', 404],
    ['https://elsewhere.example/dp/B000XBGTTC', 404],
  ]) {
    const stub = stubRpc({cpf_go_v1: {url}});
    try {
      const res = fakeResponse();
      await go(fakeRequest({s: 'amazon-uk', p: '00000000-0000-4000-8000-000000000001', ...PROOF()}, CLICK), res);
      assert.equal(res.statusCode, status);
      if (status === 302) assert.equal(res.headers.location, url);
    } finally { stub.restore(); }
  }
}));

test('click-out: destination comes from the database, is counted, and gets EPN parameters only when configured', () => withEnv(env, async () => {
  const s = stubRpc({cpf_go_v1: {url: 'https://recpro.com/product/'}});
  try {
    const id = '0009efb3-ad6b-415b-8559-8124ee59d0ec';
    const res = fakeResponse();
    await go(fakeRequest({s: 'recpro-store', p: id}, {...CLICK, 'x-vercel-ip-country': 'US'}), res);
    assert.equal(res.statusCode, 302);
    assert.equal(res.headers.location, 'https://recpro.com/product/');
    assert.equal(s.calls[0].args.p_country, 'US');
    const bad = fakeResponse();
    await go(fakeRequest({s: 'recpro-store', p: 'https://evil.example'}), bad);
    assert.equal(bad.statusCode, 404);
  } finally { s.restore(); }
  assert.equal(withAffiliate('https://recpro.com/x', {EPN_CAMPAIGN_ID: '1234567890'}), 'https://recpro.com/x');
  assert.match(withAffiliate('https://www.ebay.com/itm/1', {EPN_CAMPAIGN_ID: '1234567890'}), /campid=1234567890/);
  assert.match(withAffiliate('https://www.ebay.com/itm/1', {}), /campid=5339258914/); // shared EPN campaign by default
  assert.equal(withAffiliate('http://x.com', {}), null);
}));

test('middleware: aliases redirect to the canonical origin; logging is background-only and class-only', () => withEnv(env, async () => {
  const r = middleware(new Request('https://www.camperpartfinder.com/parts/wfco/?x=1'));
  assert.equal(r.status, 308);
  assert.equal(r.headers.get('location'), 'https://camperpartfinder.com/parts/wfco/?x=1');
  assert.ok(ALIASES.has('camperpartmatch.com'));
  const s = stubRpc({cpf_log_request_v1: null});
  try {
    const waits = [];
    const out = middleware(new Request('https://camperpartfinder.com/parts/wfco/8935/', {headers: {'user-agent': 'Mozilla/5.0 (compatible; Claude-User/1.0)', referer: 'https://claude.ai/', 'x-vercel-ip-country': 'gb'}}), {waitUntil: (p) => waits.push(p)});
    assert.equal(out, undefined);
    await Promise.all(waits);
    assert.deepEqual(s.calls[0].args, {p_token: TOKEN, p_agent: 'claude-user', p_kind: 'part', p_referrer: 'claude', p_country: 'GB', p_origin: 'external'});
    const args = logArgs(new Request('https://camperpartfinder.com/style.css'), TOKEN);
    assert.equal(args.p_kind, 'other');
  } finally { s.restore(); }
}));

test('click-out: bots, scripts and prefetches reach the product untagged; only a genuine click is tagged', () => withEnv(env, async () => {
  const url = 'https://www.amazon.co.uk/dp/B002XM5G70?tag=camperpartmatch-21';
  const stub = stubRpc({cpf_go_v1: {url}});
  try {
    for (const headers of [
      {'user-agent': CLICK['user-agent'], 'x-vercel-ip-country': 'BR'},
      {'user-agent': CLICK['user-agent'], 'sec-fetch-mode': 'navigate'},
      {...CLICK, 'sec-purpose': 'prefetch'},
      {'user-agent': 'curl/8.4.0', 'sec-fetch-mode': 'navigate', 'sec-fetch-user': '?1'},
    ]) {
      const res = fakeResponse();
      await go({query: {s: 'amazon-uk', p: '00000000-0000-4000-8000-000000000001'}, headers}, res);
      assert.equal(res.statusCode, 302);
      assert.equal(res.headers.location, 'https://www.amazon.co.uk/dp/B002XM5G70');
    }
    const real = fakeResponse();
    await go(fakeRequest({s: 'amazon-uk', p: '00000000-0000-4000-8000-000000000001', ...PROOF()}, CLICK), real);
    assert.equal(real.headers.location, url);
  } finally { stub.restore(); }
  const ebay = new URL(withoutAffiliate(withAffiliate('https://www.ebay.com/itm/1', {})));
  for (const k of ['campid', 'mkcid', 'mkrid', 'toolid', 'mkevt']) assert.equal(ebay.searchParams.get(k), null);
}));

test('part-page Amazon buttons go through /go/amazon-us/ so only genuine clicks are tagged', () => withEnv({...env, CAMPER_AMAZON_US_ASSOCIATE_TAG: 'camperpartmatch-20'}, async () => {
  const id = '00000000-0000-4000-8000-000000000001';
  const real = fakeResponse();
  await go(fakeRequest({s: 'amazon-us', p: id, a: 'B002XM5G70', ...PROOF()}, CLICK), real);
  assert.equal(real.statusCode, 302);
  assert.equal(real.headers.location, 'https://www.amazon.com/dp/B002XM5G70?tag=camperpartmatch-20');
  const bot = fakeResponse();
  await go(fakeRequest({s: 'amazon-us', p: id, a: 'B002XM5G70'}), bot);
  assert.equal(bot.headers.location, 'https://www.amazon.com/dp/B002XM5G70');
  for (const a of ['', 'https://evil.example', 'b002xm5g70', 'B002XM5G7']) {
    const r = fakeResponse();
    await go(fakeRequest({s: 'amazon-us', p: id, a}, CLICK), r);
    assert.equal(r.statusCode, 404);
  }
}));

test('lookup sellers: Amazon only with a verified US ASIN, linked with ?a= so /go/amazon-us/ resolves', async () => {
  const {sellerVia} = await import('../api/lookup.mjs');
  const id = '22ed2589-cec2-40a0-b85d-3deb3b0d80e3';
  assert.equal(sellerVia({store: 'amazon-us', asin: 'B0006H934G'}, id), 'https://camperpartfinder.com/go/amazon-us/' + id + '/?a=B0006H934G');
  assert.equal(sellerVia({store: 'amazon-us'}, id), null);
  assert.equal(sellerVia({store: 'amazon', asin: 'B0006H934G'}, id), null);
  assert.equal(sellerVia({store: 'ebay-us'}, id), 'https://camperpartfinder.com/go/ebay-us/' + id + '/');
});

test('Amazon click-outs are tagged only with the page script\'s click proof; eBay needs only a genuine click', () => withEnv({...env, CAMPER_AMAZON_US_ASSOCIATE_TAG: 'camperpartmatch-20'}, async () => {
  const id = '00000000-0000-4000-8000-000000000001';
  const tagged = 'https://www.amazon.com/dp/B002XM5G70?tag=camperpartmatch-20';
  const now = Date.now();
  // Genuine-looking browser navigation but no proof, bad referrer class, stale or future click time: untagged.
  for (const extra of [{}, {ref: 'google'}, {c: now.toString(36)}, {ref: 'evil', c: now.toString(36)},
    {ref: 'google', c: (now - 16 * 60 * 1000).toString(36)}, {ref: 'google', c: (now + 3 * 60 * 1000).toString(36)}, {ref: 'google', c: 'ZZZ'}]) {
    const r = fakeResponse();
    await go(fakeRequest({s: 'amazon-us', p: id, a: 'B002XM5G70', ...extra}, CLICK), r);
    assert.equal(r.statusCode, 302);
    assert.equal(r.headers.location, 'https://www.amazon.com/dp/B002XM5G70', JSON.stringify(extra));
  }
  // Proof without a genuine click (a script replaying a link): untagged.
  const replay = fakeResponse();
  await go(fakeRequest({s: 'amazon-us', p: id, a: 'B002XM5G70', ...PROOF()}), replay);
  assert.equal(replay.headers.location, 'https://www.amazon.com/dp/B002XM5G70');
  const ok = fakeResponse();
  await go(fakeRequest({s: 'amazon-us', p: id, a: 'B002XM5G70', ...PROOF()}, CLICK), ok);
  assert.equal(ok.headers.location, tagged);
  // UK Amazon via the database: same rule.
  const uk = 'https://www.amazon.co.uk/dp/B002XM5G70?tag=camperpartmatch-21';
  const stub = stubRpc({cpf_go_v1: {url: uk}});
  try {
    const bare = fakeResponse();
    await go(fakeRequest({s: 'amazon-uk', p: id}, CLICK), bare);
    assert.equal(bare.headers.location, 'https://www.amazon.co.uk/dp/B002XM5G70');
  } finally { stub.restore(); }
  // eBay: a genuine click is enough (no page proof needed).
  const s2 = stubRpc({cpf_go_v1: {url: 'https://www.ebay.com/itm/1'}});
  try {
    const e = fakeResponse();
    await go(fakeRequest({s: 'ebay', p: id}, CLICK), e);
    assert.equal(new URL(e.headers.location).searchParams.get('campid'), '5339258914');
  } finally { s2.restore(); }
}));
