// Photo search (8 Dec 2026): checks the part numbers and barcodes read from a visitor's photo (read on their own
// phone; no image reaches us) against published parts. Exact matches only; at most 15 numbers and 5 barcodes.
import {rpc, pagesToken, clientIp} from './_lib/db.mjs';
import {visitor} from './_lib/http.mjs';

export const PAGE_URL = /^\/parts\/[a-z0-9-]{1,80}\/[a-z0-9-]{1,80}\/$/;
export const SEARCH_URL = /^\/search\/\?part=[A-Za-z0-9%._-]{1,80}$/;
export function cleanInput(body) {
  let b = body;
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch { b = {}; } }
  const strs = (a, n) => (Array.isArray(a) ? a : []).filter((s) => typeof s === 'string').map((s) => s.trim().slice(0, 40)).filter(Boolean).slice(0, n);
  const numbers = strs(b?.numbers, 15).filter((s) => /[0-9].*[0-9]/.test(s) && s.replace(/[^a-z0-9]/gi, '').length >= 4);
  const gtins = strs(b?.gtins, 5).map((s) => s.replace(/\D/g, '')).filter((s) => /^(\d{8}|\d{12,14})$/.test(s));
  return {numbers, gtins};
}
export function cleanMatches(data) {
  return (Array.isArray(data?.matches) ? data.matches : [])
    .filter((m) => m && typeof m.manufacturer === 'string' && typeof m.number === 'string' && (PAGE_URL.test(m.page_url || '') || SEARCH_URL.test(m.page_url || '')))
    .slice(0, 8)
    .map((m) => ({manufacturer: m.manufacturer, number: m.number, name: typeof m.name === 'string' ? m.name : null, page_url: m.page_url, via: m.via === 'barcode' ? 'barcode' : 'number'}));
}
export default async function handler(request, response, fetchImpl = fetch) {
  response.setHeader('Cache-Control', 'no-store');
  if (request.method !== 'POST') return response.status(405).end();
  const {numbers, gtins} = cleanInput(request.body);
  if (!numbers.length && !gtins.length) return response.status(200).json({matches: []});
  const token = pagesToken();
  if (!token) return response.status(503).json({error: 'unavailable'});
  try {
    const data = await rpc('cpf_photo_match_v1', {p_token: token, p_client_ip: clientIp(request), p_search_bot: visitor(request).searchBot,
      p_numbers: numbers, p_gtins: gtins}, fetchImpl, 5000);
    if (data?.error === 'rate_limited') return response.status(429).json({error: 'rate_limited'});
    if (data?.error) throw new Error(data.error);
    return response.status(200).json({matches: cleanMatches(data)});
  } catch {
    return response.status(503).json({error: 'unavailable'});
  }
}
