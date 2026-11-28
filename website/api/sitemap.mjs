// Sitemaps are built live from the database and cached at the edge for 6 h; a deployment clears that cache.
// /sitemap.xml (index) → /sitemaps/site.xml (home, manufacturers, categories) + /sitemaps/<brand>[/<n>].xml.
// Only indexable part pages are listed: thin pages (no name anywhere, few alternatives) are held back.
import {renderSitemapIndex, renderSiteSitemap, renderBrandSitemap, SITEMAP_CHUNK} from './_lib/render.mjs';
import {rpc, pagesToken} from './_lib/db.mjs';
import {SLUG, send, query} from './_lib/http.mjs';

const XML = 'application/xml; charset=utf-8';
const CACHE = 'public, s-maxage=21600, stale-while-revalidate=86400';
const ERR = '<?xml version="1.0" encoding="UTF-8"?><error/>';

export default async function handler(request, response) {
  const b = query(request, 'b');
  const pq = query(request, 'p');
  const p = pq === '' ? 1 : Number.parseInt(pq, 10);
  const token = pagesToken();
  if (!token) return send(response, 503, XML, 'no-store', ERR);
  try {
    if (!b || b === 'site') {
      const data = await rpc('cpf_sitemap_brands_v1', {p_token: token});
      if (!data?.brands?.length) return send(response, 503, XML, 'no-store', ERR);
      return send(response, 200, XML, CACHE, b === 'site' ? renderSiteSitemap(data) : renderSitemapIndex(data));
    }
    if (!SLUG.test(b) || !Number.isInteger(p) || p < 1 || p > 100) return send(response, 404, XML, 'public, s-maxage=600', ERR);
    const data = await rpc('cpf_brand_pages_v1', {p_token: token, p_brand_slug: b, p_offset: (p - 1) * SITEMAP_CHUNK, p_limit: SITEMAP_CHUNK});
    if (!data?.pages?.length) return send(response, 404, XML, 'public, s-maxage=600', ERR);
    return send(response, 200, XML, CACHE, renderBrandSitemap(data, b));
  } catch {
    return send(response, 503, XML, 'no-store', ERR);
  }
}
