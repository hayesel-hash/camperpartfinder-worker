// Retailer click-out: /go/<store>/<part id>/. The destination comes from the database (exact-part product
// pages matched by the store readers), never from the request, so this is not an open redirect. Each click
// is counted in rv_private.site_clicks_daily_v1. eBay links use the eBay Partner Network campaign shared with
// BoatPartMatch (public: it appears in every link); EPN_CAMPAIGN_ID overrides it.
import {rpc, pagesToken} from './_lib/db.mjs';
import {query, visitor, send} from './_lib/http.mjs';

const STORE = /^[a-z0-9-]{2,40}$/;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

export const EPN_CAMPAIGN = '5339258914';
const ASIN = /^[A-Z0-9]{10}$/;
// Same rule as the part page: a US Associates tag (…-20) that is not the sister site's.
export function amazonUsTag(env = {}) {
  const t = String(env.CAMPER_AMAZON_US_ASSOCIATE_TAG || '');
  return /^[a-z0-9][a-z0-9-]{1,60}-20$/i.test(t) && !/^boatpartmatch-20$/i.test(t) ? t : '';
}

export function withAffiliate(url, env = {}) {
  let u;
  try { u = new URL(url); } catch { return null; }
  if (u.protocol !== 'https:') return null;
  const campaign = String(env.EPN_CAMPAIGN_ID || EPN_CAMPAIGN);
  if (/^\d{6,12}$/.test(campaign) && /(^|\.)ebay\.(com|co\.uk)$/.test(u.hostname)) {
    const gb = u.hostname.endsWith('ebay.co.uk');
    u.searchParams.set('mkcid', '1');
    u.searchParams.set('mkrid', gb ? '710-53481-19255-0' : '711-53200-19255-0');
    u.searchParams.set('siteid', gb ? '3' : '0');
    u.searchParams.set('campid', campaign);
    u.searchParams.set('toolid', '10001');
    u.searchParams.set('mkevt', '1');
  }
  return u.href;
}

// Affiliate parameters that make a click count for us (Amazon tag; eBay Partner Network campaign fields).
const AFFILIATE_PARAMS = ['tag', 'campid', 'customid', 'mkcid', 'mkrid', 'toolid', 'mkevt'];
export function withoutAffiliate(href) {
  const u = new URL(href);
  for (const k of AFFILIATE_PARAMS) u.searchParams.delete(k);
  return u.href;
}

// A genuine click: a browser navigation the visitor started. Browsers send Sec-Fetch-User: ?1 only for
// user-activated navigations; prefetches, scripts and scrapers do not. Larry asked 7 Dec 2026, after a
// residential-proxy scraper sent ~230 tagged Amazon clicks a day (zero orders) through the sister site.
export function isGenuineClick(request) {
  const h = (n) => String(request.headers?.[n] ?? '');
  const prefetch = /prefetch|prerender/i.test(h('purpose') + ' ' + h('sec-purpose'));
  return (request.method || 'GET') === 'GET' && visitor(request).agent === 'browser' && !prefetch
    && h('sec-fetch-mode') === 'navigate' && h('sec-fetch-user') === '?1';
}

// Referrer classes the page tracker reports (TRACKER_SCRIPT in _lib/render.mjs).
const REFERRALS = ['direct', 'internal', 'google', 'bing', 'chatgpt', 'claude', 'perplexity', 'gemini', 'copilot', 'other'];
const PROOF_MAX_AGE_MS = 15 * 60 * 1000;
const PROOF_MAX_SKEW_MS = 2 * 60 * 1000;
// Proof that our page script saw a trusted click on the button: it adds ref (referrer class) and c (click time,
// base 36) to the /go/amazon… link at the moment of the click. Automation-flagged browsers and anything that does
// not run the page script never get them. Same rule as BoatPartMatch (Larry, 9 Dec 2026, applied here 11 Dec 2026):
// a residential-proxy browser bot there passed the Sec-Fetch checks and sent ~200 tagged Amazon clicks a day.
export function hasPageProof(request, now = Date.now()) {
  if (!REFERRALS.includes(query(request, 'ref'))) return false;
  const c = query(request, 'c');
  if (!/^[0-9a-z]{6,10}$/.test(c)) return false;
  const age = now - parseInt(c, 36);
  return age >= -PROOF_MAX_SKEW_MS && age <= PROOF_MAX_AGE_MS;
}
// Amazon tags need a genuine click and the page script's proof; eBay needs only the genuine click.
export const isTaggedAmazonClick = (request, now = Date.now()) => isGenuineClick(request) && hasPageProof(request, now);

export default async function handler(request, response) {
  const store = query(request, 's'), part = query(request, 'p');
  const noindex = {'X-Robots-Tag': 'noindex, nofollow'};
  if (!STORE.test(store) || !UUID.test(part)) return send(response, 404, 'text/plain; charset=utf-8', 'private, no-store', 'Not found', noindex);
  // Verified US Amazon product (part pages link /go/amazon-us/<part>/?a=<ASIN>): the destination can only be an
  // amazon.com product page, tagged with our own Associates ID.
  if (store === 'amazon-us') {
    const asin = query(request, 'a');
    if (!ASIN.test(asin)) return send(response, 404, 'text/plain; charset=utf-8', 'private, no-store', 'Not found', noindex);
    const tag = amazonUsTag(process.env);
    const target = 'https://www.amazon.com/dp/' + asin + (tag ? '?tag=' + encodeURIComponent(tag) : '');
    response.setHeader('Location', isTaggedAmazonClick(request) ? target : withoutAffiliate(target));
    response.setHeader('Cache-Control', 'private, no-store');
    response.setHeader('X-Robots-Tag', 'noindex, nofollow');
    return response.status(302).end();
  }
  const token = pagesToken();
  if (!token) return send(response, 503, 'text/plain; charset=utf-8', 'no-store', 'Unavailable', noindex);
  const v = visitor(request);
  let data;
  try { data = await rpc('cpf_go_v1', {p_token: token, p_store: store, p_part_id: part, p_agent: v.agent, p_origin: v.origin, p_country: v.country}); }
  catch { return send(response, 503, 'text/plain; charset=utf-8', 'no-store', 'Unavailable', noindex); }
  const target = data?.url ? withAffiliate(data.url, process.env) : null;
  const amazonStore = /^amazon(?:-|$)/.test(store);
  const exactAmazonProduct = /^https:\/\/(?:www\.)?amazon\.(?:com|co\.uk)\/(?:dp|gp\/product)\/[A-Z0-9]{10}(?:[/?#]|$)/;
  if (!target || (amazonStore && !exactAmazonProduct.test(target))) return send(response, 404, 'text/plain; charset=utf-8', 'private, no-store', 'Not found', noindex);
  // Bots and scripts still reach the product, but untagged, so they never count as our affiliate clicks.
  const tagged = amazonStore ? isTaggedAmazonClick(request) : isGenuineClick(request);
  response.setHeader('Location', tagged ? target : withoutAffiliate(target));
  response.setHeader('Cache-Control', 'private, no-store');
  response.setHeader('X-Robots-Tag', 'noindex, nofollow');
  return response.status(302).end();
}
