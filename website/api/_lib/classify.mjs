// Request classification for analytics. Pure functions (tested in classify.test.mjs). Only classes are stored:
// never IP addresses, full user agents or full referrer URLs. Anything we cannot identify stays "unknown".

// Visitor type from the user agent. Specific tokens before generic ones; an empty user agent is "unknown".
const AGENTS = [
  ['oai-searchbot', /OAI-SearchBot/i], ['chatgpt-user', /ChatGPT-User/i], ['gptbot', /GPTBot/i],
  ['claude-searchbot', /Claude-SearchBot/i], ['claude-user', /Claude-User/i], ['claudebot', /ClaudeBot|anthropic-ai/i],
  ['perplexity-user', /Perplexity-User/i], ['perplexitybot', /PerplexityBot/i],
  ['google-inspection', /Google-InspectionTool/i], ['googleother', /GoogleOther/i], ['googlebot', /Googlebot|Google-Extended/i],
  ['bingbot', /bingbot|BingPreview/i], ['applebot', /Applebot/i], ['duckduckbot', /DuckDuckBot|DuckAssistBot/i],
  ['yandexbot', /YandexBot/i], ['amazonbot', /Amazonbot/i], ['ccbot', /CCBot/i], ['bytespider', /Bytespider/i],
  ['meta-externalagent', /meta-externalagent|FacebookBot|facebookexternalhit/i],
  ['seo-tool', /AhrefsBot|SemrushBot|MJ12bot|DotBot|DataForSeoBot|Screaming Frog/i],
  ['other-bot', /bot\b|crawler|spider|crawl|slurp|python-requests|python-httpx|curl\/|wget|go-http-client|headless|node-fetch|axios|undici/i],
];
export function agentOf(ua) {
  const s = String(ua || '').trim();
  if (!s) return 'unknown';
  for (const [name, re] of AGENTS) if (re.test(s)) return name;
  return /Mozilla\/|Opera\//.test(s) ? 'browser' : 'unknown';
}

// Crawlers that get the higher rate limit (search engines and AI search/answer assistants).
export const SEARCH_BOT = /(Googlebot|bingbot|BingPreview|OAI-SearchBot|ChatGPT-User|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|DuckDuckBot|YandexBot|Applebot(?!-Extended))/i;

// Page kind from the request path (before rewrites). "other" is not logged.
export function requestKind(pathname) {
  const p = String(pathname || '/');
  if (p === '/' || p === '/index.html') return 'home';
  const seg = p.split('/').filter(Boolean);
  switch (seg[0]) {
    case 'parts': return seg.length >= 3 ? 'part' : seg.length === 2 ? 'brand' : 'brands';
    case 'categories': return seg.length >= 2 ? 'category' : 'categories';
    case 'search': return 'search';
    case 'go': return 'go';
    case 'api': return seg[1] === 'lookup' ? 'api-lookup' : 'other';
    case 'sitemaps': case 'sitemap.xml': case 'sitemap-parts.xml': return 'sitemap';
    case 'robots.txt': return 'robots';
    case 'llms.txt': return 'llms';
    case 'openapi.json': return 'openapi';
    case 'ai': return 'ai';
    case 'terms': case 'privacy': return 'legal';
    default: return 'other';
  }
}

// Where a visitor came from. ChatGPT also tags outbound links with utm_source=chatgpt.com.
const REFERRERS = [
  ['chatgpt', ['chatgpt.com', 'chat.openai.com']], ['claude', ['claude.ai']], ['perplexity', ['perplexity.ai']],
  ['gemini', ['gemini.google.com', 'bard.google.com']], ['copilot', ['copilot.microsoft.com']],
  ['duckduckgo', ['duckduckgo.com']], ['bing', ['bing.com']], ['yahoo', ['yahoo.com']], ['ecosia', ['ecosia.org']],
];
const OWN_HOSTS = ['camperpartfinder.com', 'camperpartmatch.com'];
const hostIs = (h, d) => h === d || h.endsWith('.' + d);
export function referrerPlatform(referrer, url) {
  try {
    const src = (new URL(url).searchParams.get('utm_source') || '').toLowerCase();
    if (src) for (const [name, domains] of REFERRERS) if (domains.some((d) => hostIs(src, d) || src === name)) return name;
  } catch {}
  if (!referrer) return 'unknown';
  let h;
  try { h = new URL(referrer).hostname.toLowerCase(); } catch { return 'unknown'; }
  for (const [name, domains] of REFERRERS) if (domains.some((d) => hostIs(h, d))) return name;
  if (/(^|\.)google\.[a-z.]+$/.test(h)) return 'google';
  if (OWN_HOSTS.some((d) => hostIs(h, d)) || h.endsWith('.vercel.app')) return 'internal';
  return 'other:' + h.replace(/^www\./, '').replace(/[^a-z0-9.-]/g, '').slice(0, 60);
}

// Internal traffic: our own monitoring and verification requests. They carry the CPF_INTERNAL_KEY header
// value, or say so in their user agent. Everything else is external.
export function originOf(getHeader, env = {}) {
  const key = String(env.CPF_INTERNAL_KEY || '');
  if (key.length >= 16 && getHeader('x-cpf-internal') === key) return 'internal';
  if (/CamperPartFinder-Internal/i.test(getHeader('user-agent'))) return 'internal';
  return 'external';
}

export function countryOf(getHeader) {
  const c = String(getHeader('x-vercel-ip-country') || '').toUpperCase();
  return /^[A-Z]{2}$/.test(c) ? c : '--';
}
