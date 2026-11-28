// /search/?part=<number>[&manufacturer=<brand>]: server-rendered results (noindex). Every search is counted
// in rv_private.site_searches_daily_v1 with its outcome, so unmet demand drives which catalogues come next.
import {renderSearchPage} from './_lib/render.mjs';
import {rpc, pagesToken, clientIp} from './_lib/db.mjs';
import {html, redirect, query, visitor} from './_lib/http.mjs';

export default async function handler(request, response) {
  const part = query(request, 'part').replace(/\s+/g, ' ').trim().slice(0, 70);
  const manufacturer = query(request, 'manufacturer').trim().slice(0, 80);
  if (!part) return redirect(response, 302, '/');
  const token = pagesToken();
  if (!token) return html(response, 503, 'no-store', renderSearchPage({error: 'unavailable'}, part));
  const v = visitor(request);
  let data;
  try {
    data = await rpc('cpf_search_v1', {p_token: token, p_client_ip: clientIp(request), p_search_bot: v.searchBot, p_query: part,
      p_manufacturer: manufacturer, p_agent: v.agent, p_origin: v.origin, p_channel: 'web'});
  } catch {
    data = {error: 'unavailable'};
  }
  const status = data?.error === 'rate_limited' ? 429 : data?.error && data.error !== 'query_too_short' ? 503 : 200;
  return html(response, status, 'private, no-store', renderSearchPage(data, part), {'X-Robots-Tag': 'noindex, follow'});
}
