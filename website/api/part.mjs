import {renderPartPage, renderNotFound} from './_lib/render.mjs';
import {rpc, pagesToken, clientIp} from './_lib/db.mjs';
import {SLUG, PAGE_CACHE, MISS_CACHE, html, redirect, query, visitor, canonicalSlug} from './_lib/http.mjs';

export const RETRY_MS = 400;

export default async function handler(request, response) {
  const b = query(request, 'b'), n = query(request, 'n');
  if (!SLUG.test(b) || !SLUG.test(n)) {
    const cb = SLUG.test(b) ? b : canonicalSlug(b), cn = SLUG.test(n) ? n : canonicalSlug(n);
    if (cb && cn) return redirect(response, 308, '/parts/' + cb + '/' + cn + '/');
    return html(response, 404, MISS_CACHE, renderNotFound(null));
  }
  const token = pagesToken();
  if (!token) return html(response, 503, 'no-store', renderNotFound(n.toUpperCase()));
  const v = visitor(request);
  const args = {p_token: token, p_client_ip: clientIp(request), p_search_bot: v.searchBot, p_brand_slug: b, p_number_slug: n};
  // One quick retry turns most transient database timeouts into a 200 rather than a 5xx recorded by crawlers.
  let data;
  try {
    data = await rpc('cpf_part_page_v1', args).catch(() => new Promise((r) => setTimeout(r, RETRY_MS)).then(() => rpc('cpf_part_page_v1', args)));
  } catch {
    return html(response, 503, 'no-store', renderNotFound(n.toUpperCase()), {'Retry-After': '120'});
  }
  if (data?.error === 'rate_limited') return html(response, 429, 'no-store', renderNotFound(n.toUpperCase()), {'Retry-After': '300'});
  if (data?.error === 'forbidden') return html(response, 503, 'no-store', renderNotFound(n.toUpperCase()));
  if (!data || data.error || !Array.isArray(data.parts) || !data.parts.length) {
    return html(response, 404, MISS_CACHE, renderNotFound(n.toUpperCase(), data?.known_part === true));
  }
  return html(response, 200, PAGE_CACHE, renderPartPage(data, b, n, process.env.CAMPER_AMAZON_US_ASSOCIATE_TAG));
}
