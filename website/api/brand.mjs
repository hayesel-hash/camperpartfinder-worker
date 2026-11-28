import {renderBrandPage, renderBrandIndex, renderNotFound} from './_lib/render.mjs';
import {rpc, pagesToken} from './_lib/db.mjs';
import {SLUG, LIST_CACHE, MISS_CACHE, html, redirect, query, canonicalSlug} from './_lib/http.mjs';

export const PAGE_SIZE = 500;

export default async function handler(request, response) {
  const b = query(request, 'b');
  const page = Math.max(1, Math.min(1000, parseInt(query(request, 'page') || '1', 10) || 1));
  const token = pagesToken();
  if (!token) return html(response, 503, 'no-store', renderNotFound(null));
  if (!b) {
    let data;
    try { data = await rpc('cpf_sitemap_brands_v1', {p_token: token}); } catch { return html(response, 503, 'no-store', renderNotFound(null)); }
    if (!data?.brands?.length) return html(response, 503, 'no-store', renderNotFound(null));
    return html(response, 200, LIST_CACHE, renderBrandIndex(data));
  }
  if (!SLUG.test(b)) {
    const c = canonicalSlug(b);
    return c ? redirect(response, 308, '/parts/' + c + '/') : html(response, 404, MISS_CACHE, renderNotFound(null));
  }
  let data;
  try { data = await rpc('cpf_brand_pages_v1', {p_token: token, p_brand_slug: b, p_offset: (page - 1) * PAGE_SIZE, p_limit: PAGE_SIZE}); }
  catch { return html(response, 503, 'no-store', renderNotFound(null)); }
  if (!data || data.error || !(Number(data.total) > 0) || !data.pages?.length) return html(response, 404, MISS_CACHE, renderNotFound(null));
  return html(response, 200, LIST_CACHE, renderBrandPage(data, b, page, PAGE_SIZE));
}
