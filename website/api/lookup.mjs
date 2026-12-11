// Documented, read-only JSON lookup for AI assistants and developers (see /ai/ and /openapi.json):
//   GET /api/lookup/?part=<part number>[&manufacturer=<name or slug>]
// Returns the matching part identities and every served relationship with its type, trust tier, source and
// stated restrictions. Rate-limited per network; bulk extraction is not permitted (see /terms/).
import {rpc, pagesToken, clientIp} from './_lib/db.mjs';
import {ORIGIN, sentence, tierLabel, restrictionNotes, sourceHref, pdfPageOf} from './_lib/render.mjs';
import {query, visitor, send} from './_lib/http.mjs';

// Click-out address for a seller. Amazon follows the part-page rule (owner, 7 Dec 2026): only a verified market-specific ASIN gets
// a link, and /go/amazon-us/ needs that ASIN (?a=) or it answers 404, so Amazon listings without one are left out.
export function sellerVia(l, partId) {
  if (/^amazon(?:-|$)/.test(String(l.store || ''))) {
    if (l.store === 'amazon-uk' && l.market === 'GB' && l.checked_at
      && /^(www\.)?amazon\.co\.uk$/.test(String(l.host || '')) && /^[A-Z0-9]{10}$/.test(String(l.asin || ''))) {
      return ORIGIN + '/go/amazon-uk/' + partId + '/';
    }
    return l.store === 'amazon-us' && /^[A-Z0-9]{10}$/.test(String(l.asin || ''))
      ? ORIGIN + '/go/amazon-us/' + partId + '/?a=' + l.asin : null;
  }
  return ORIGIN + '/go/' + l.store + '/' + partId + '/';
}

export const SCHEMA_VERSION = '1.0';
const NOTICE = 'Each relationship is what the cited source states. CamperPartFinder has not verified fitment to any vehicle: check model, year and serial number against the source before buying. Seller-stated relationships are not verified by either manufacturer.';

export function relationshipOf(a) {
  if (a.direction === 'equivalent') return 'same_standard_designation';
  const fwd = a.direction === 'replaced_by';
  switch (a.kind) {
    case 'supersession': return fwd ? 'superseded_by' : 'supersedes';
    case 'replacement': return fwd ? 'replaced_by' : 'replaces';
    case 'aftermarket_replacement': return fwd ? 'aftermarket_replacement' : 'is_aftermarket_replacement_for';
    case 'conversion_kit_replacement': return fwd ? 'conversion_kit_replacement' : 'is_conversion_kit_for';
    default: return fwd ? 'replaced_by' : 'replaces';
  }
}

const abs = (path) => (/^\/parts\/[a-z0-9-]+\/[a-z0-9-]+\/$/.test(String(path || '')) ? ORIGIN + path : null);

export function toLookup(data) {
  const parts = (data.parts || []).map((p) => {
    const self = p.manufacturer + ' ' + p.number;
    return {
      manufacturer: p.manufacturer, part_number: p.number, name: p.name || null, category: p.category_label || null,
      url: abs(p.page_url),
      identity_source: p.identity ? {publisher: p.identity.publisher, url: sourceHref(p.identity.source_url, pdfPageOf(p.identity)),
        pdf_page: pdfPageOf(p.identity), printed_page: p.identity.printed_page || null} : null,
      relationships: (p.alternatives || []).map((a) => ({
        relationship: relationshipOf(a), relationship_text: sentence(self, a), trust: a.trust, tier: tierLabel(a),
        manufacturer: a.brand, part_number: a.number, name: a.name || null, url: abs(a.page_url),
        source: {publisher: a.publisher || null, url: a.source_public === false ? null : sourceHref(a.source_url, pdfPageOf(a)),
          pdf_page: pdfPageOf(a), printed_page: a.printed_page || null, publicly_linked: a.source_public !== false,
          printed_statement: a.statement || null},
        restrictions: restrictionNotes(a), interchange: a.interchange || null, verified_at: a.verified_at || null,
      })),
      sellers: (p.listings || []).filter((l) => l && sellerVia(l, p.part_id)).map((l) => ({seller: l.seller, product_page_via: sellerVia(l, p.part_id),
        ...(l.marketplace === true ? {exact_product_listing: true, price: l.price ?? null, currency: l.currency || null,
          condition: l.condition || null, checked_at: l.checked_at || null} : {})})),
      also_on: p.sister && /^https:\/\/boatpartmatch\.com\//.test(String(p.sister.url || ''))
        ? [{site: 'BoatPartMatch (marine parts)', url: p.sister.url, same_part: true}] : [],
    };
  });
  return {
    schema_version: SCHEMA_VERSION, query: data.query ?? null, normalized: data.normalized ?? null, result: data.result ?? null,
    parts, suggestions: (data.suggestions || []).map((s) => ({manufacturer: s.manufacturer, part_number: s.number, name: s.name || null, url: abs(s.page_url),
      note: 'Different part number that begins with the query; not a match.'})),
    notice: NOTICE, documentation: ORIGIN + '/ai/', terms: ORIGIN + '/terms/',
  };
}

export default async function handler(request, response) {
  const cors = {'Access-Control-Allow-Origin': '*', 'X-Robots-Tag': 'noindex'};
  const JSONT = 'application/json; charset=utf-8';
  const part = query(request, 'part').replace(/\s+/g, ' ').trim().slice(0, 70);
  const manufacturer = query(request, 'manufacturer').trim().slice(0, 80);
  if (!part) return send(response, 400, JSONT, 'public, s-maxage=3600', JSON.stringify({error: 'missing_part', documentation: ORIGIN + '/ai/'}), cors);
  const token = pagesToken();
  if (!token) return send(response, 503, JSONT, 'no-store', JSON.stringify({error: 'unavailable'}), cors);
  const v = visitor(request);
  let data;
  try {
    data = await rpc('cpf_search_v1', {p_token: token, p_client_ip: clientIp(request), p_search_bot: v.searchBot, p_query: part,
      p_manufacturer: manufacturer, p_agent: v.agent, p_origin: v.origin, p_channel: 'api'});
  } catch {
    return send(response, 503, JSONT, 'no-store', JSON.stringify({error: 'unavailable'}), {...cors, 'Retry-After': '60'});
  }
  if (data?.error) {
    const status = data.error === 'rate_limited' ? 429 : data.error === 'query_too_short' ? 400 : 503;
    return send(response, status, JSONT, 'no-store', JSON.stringify({error: data.error, documentation: ORIGIN + '/ai/'}), cors);
  }
  return send(response, 200, JSONT, 'private, no-store', JSON.stringify(toLookup(data)), cors);
}
