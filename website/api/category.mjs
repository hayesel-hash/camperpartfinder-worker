import {renderCategoryIndex, renderCategoryPage, renderNotFound} from './_lib/render.mjs';
import {rpc, pagesToken} from './_lib/db.mjs';
import {SLUG, LIST_CACHE, MISS_CACHE, html, query} from './_lib/http.mjs';

export const PAGE_SIZE = 200;

export default async function handler(request, response) {
  const c = query(request, 'c');
  const page = Math.max(1, Math.min(1000, parseInt(query(request, 'page') || '1', 10) || 1));
  const token = pagesToken();
  if (!token) return html(response, 503, 'no-store', renderNotFound(null));
  if (c && !SLUG.test(c)) return html(response, 404, MISS_CACHE, renderNotFound(null));
  let data;
  try {
    data = c ? await rpc('cpf_category_pages_v1', {p_token: token, p_category_slug: c, p_offset: (page - 1) * PAGE_SIZE, p_limit: PAGE_SIZE})
      : await rpc('cpf_sitemap_brands_v1', {p_token: token});
  } catch { return html(response, 503, 'no-store', renderNotFound(null)); }
  if (!c) return data?.categories?.length ? html(response, 200, LIST_CACHE, renderCategoryIndex(data)) : html(response, 503, 'no-store', renderNotFound(null));
  if (!data || data.error || !(Number(data.total) > 0)) return html(response, 404, MISS_CACHE, renderNotFound(null));
  return html(response, 200, LIST_CACHE, renderCategoryPage(data, page, PAGE_SIZE));
}
