// Vercel routing middleware: send alias hosts to the canonical origin, then count the request (classes only:
// visitor type, page kind, referrer platform, country, internal/external). The count is written in the
// background via waitUntil and can never affect the page. Nothing is logged without CPF_PAGES_TOKEN.
import {rpc} from './api/_lib/db.mjs';
import {agentOf, requestKind, referrerPlatform, originOf, countryOf} from './api/_lib/classify.mjs';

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

export default function middleware(request, context) {
  try {
    const url = new URL(request.url);
    if (ALIASES.has(url.hostname)) return Response.redirect(ORIGIN + url.pathname + url.search, 308);
    const token = process.env.CPF_PAGES_TOKEN;
    if (!token || token.length < 32 || request.method === 'HEAD') return;
    const args = logArgs(request, token, process.env);
    if (args.p_kind === 'other') return;
    const write = rpc('cpf_log_request_v1', args, fetch, 3000).catch(() => undefined);
    if (context && typeof context.waitUntil === 'function') context.waitUntil(write);
  } catch {
    // Logging must never affect the page.
  }
}
