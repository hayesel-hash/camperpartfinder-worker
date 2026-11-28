// Shared bits for the Vercel Node functions.
import {header} from './db.mjs';
import {agentOf, originOf, countryOf, SEARCH_BOT} from './classify.mjs';

export const SLUG = /^[a-z0-9-]{1,80}$/;
export const PAGE_CACHE = 'public, s-maxage=21600, stale-while-revalidate=86400';
export const LIST_CACHE = 'public, s-maxage=21600, stale-while-revalidate=86400';
export const MISS_CACHE = 'public, s-maxage=600';

export function visitor(request, env = process.env) {
  const get = (n) => header(request, n);
  const ua = get('user-agent');
  return {agent: agentOf(ua), origin: originOf(get, env), country: countryOf(get), searchBot: SEARCH_BOT.test(ua)};
}

export function query(request, name) {
  const q = request.query?.[name];
  return Array.isArray(q) ? String(q[0] ?? '') : String(q ?? '');
}

export function send(response, status, type, cache, body, extra = {}) {
  response.setHeader('Content-Type', type);
  response.setHeader('Cache-Control', cache);
  for (const [k, v] of Object.entries(extra)) response.setHeader(k, v);
  return response.status(status).send(body);
}
export const html = (response, status, cache, body, extra) => send(response, status, 'text/html; charset=utf-8', cache, body, extra);

export function redirect(response, status, location) {
  response.setHeader('Location', location);
  response.setHeader('Cache-Control', status === 308 || status === 301 ? 'public, s-maxage=86400' : 'private, no-store');
  return response.status(status).end();
}

// A lower-case version of a slug that is otherwise valid: lets /parts/WFCO/WF-8735/ redirect to the canonical URL.
export function canonicalSlug(s) {
  const lower = String(s || '').toLowerCase();
  return lower !== s && SLUG.test(lower) ? lower : null;
}
