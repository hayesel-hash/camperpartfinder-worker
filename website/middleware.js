// Vercel routing middleware: send alias hosts to the canonical origin, then count the request (classes only:
// visitor type, page kind, referrer platform, country, internal/external). The count is written in the
// background via waitUntil and can never affect the page. Nothing is logged without CPF_PAGES_TOKEN.
import {rpc} from './api/_lib/db.mjs';
import {agentOf, requestKind, referrerPlatform, originOf, countryOf, refuseScraper, botAgentArgs} from './api/_lib/classify.mjs';

export const ORIGIN = 'https://camperpartfinder.com';
export const ALIASES = new Set(['www.camperpartfinder.com', 'camperpartmatch.com', 'www.camperpartmatch.com']);
export const config = {matcher: ['/((?!style\\.css|icon\\.svg|favicon\\.ico).*)']};

export function logArgs(request, token, env = {}) {
  const url = new URL(request.url);
  const get = (n) => request.headers.get(n) || '';
  return {
    p_token: token,
    p_agent: agentOf(get('user-agent')),
    p_kind: requestKind(url.pathname),
    p_referrer: referrerPlatform(get('referer'), request.url),
    p_country: countryOf(get),
    p_origin: originOf(get, env),
  };
}

export const REFUSED = 'Automated bulk access to CamperPartFinder is not permitted. See https://camperpartfinder.com/terms/ '
  + 'and use the documented lookup for individual questions: https://camperpartfinder.com/ai/';

export default function middleware(request, context) {
  let refused = null;
  try {
    const url = new URL(request.url);
    if (ALIASES.has(url.hostname)) return Response.redirect(ORIGIN + url.pathname + url.search, 308);
    // Old-style homepage searches (/?part=…) go to the server-rendered search page.
    if (url.pathname === '/' && url.searchParams.get('part')) {
      return Response.redirect(url.origin + '/search/?part=' + encodeURIComponent(url.searchParams.get('part').slice(0, 70)), 308);
    }
    const ua = request.headers.get('user-agent') || '';
    if (refuseScraper(url.pathname, ua)) {
      refused = new Response(REFUSED, {status: 403, headers: {'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex'}});
    }
    const token = process.env.CPF_PAGES_TOKEN;
    if (!token || token.length < 32 || request.method === 'HEAD') return refused || undefined;
    const writes = [];
    const args = logArgs(request, token, process.env);
    if (args.p_kind !== 'other' && !refused) writes.push(rpc('cpf_log_request_v1', args, fetch, 3000).catch(() => undefined));
    const bot = botAgentArgs(ua, url.pathname, request.headers.get('x-vercel-ip-country'), token, Boolean(refused));
    if (bot) writes.push(rpc('cpf_log_bot_agent_v1', bot, fetch, 3000).catch(() => undefined));
    if (writes.length && context && typeof context.waitUntil === 'function') context.waitUntil(Promise.all(writes));
  } catch {
    // Logging must never affect the page.
  }
  return refused || undefined;
}
