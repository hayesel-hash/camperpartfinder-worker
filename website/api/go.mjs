// Retailer click-out: /go/<store>/<part id>/. The destination comes from the database (exact-part product
// pages matched by the store readers), never from the request, so this is not an open redirect. Each click
// is counted in rv_private.site_clicks_daily_v1. eBay links use the eBay Partner Network campaign shared with
// BoatPartMatch (public: it appears in every link); EPN_CAMPAIGN_ID overrides it.
import {rpc, pagesToken} from './_lib/db.mjs';
import {query, visitor, send} from './_lib/http.mjs';

const STORE = /^[a-z0-9-]{2,40}$/;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

export const EPN_CAMPAIGN = '5339258914';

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

export default async function handler(request, response) {
  const store = query(request, 's'), part = query(request, 'p');
  const noindex = {'X-Robots-Tag': 'noindex, nofollow'};
  if (!STORE.test(store) || !UUID.test(part)) return send(response, 404, 'text/plain; charset=utf-8', 'private, no-store', 'Not found', noindex);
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
  response.setHeader('Location', target);
  response.setHeader('Cache-Control', 'private, no-store');
  response.setHeader('X-Robots-Tag', 'noindex, nofollow');
  return response.status(302).end();
}
