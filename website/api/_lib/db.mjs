// Minimal PostgREST RPC client. The publishable key is public by design; every cpf_*_v1 function additionally
// requires CPF_PAGES_TOKEN (Vercel environment variable, never committed), so the key alone reads nothing.
export const SUPABASE_URL = 'https://dlijhukwzlqwtmiynncg.supabase.co';
export const PUBLISHABLE_KEY = 'sb_publishable_VHIpj0BfWUCCHKVMqSfNvQ_i5F0YTou';

export function pagesToken(env = process.env) {
  const t = String(env.CPF_PAGES_TOKEN || '');
  return t.length >= 32 ? t : null;
}

export async function rpc(name, args, fetchImpl = fetch, timeoutMs = 8000) {
  const res = await fetchImpl(SUPABASE_URL + '/rest/v1/rpc/' + name, {
    method: 'POST',
    headers: {'content-type': 'application/json', apikey: PUBLISHABLE_KEY, authorization: 'Bearer ' + PUBLISHABLE_KEY},
    body: JSON.stringify(args),
    signal: AbortSignal.timeout(timeoutMs),
  });
  if (!res.ok) throw new Error('rpc ' + name + ' failed: ' + res.status);
  const text = await res.text();
  return text ? JSON.parse(text) : null;
}

// Node (Vercel function) request headers are a plain object; Edge/middleware headers are a Headers instance.
export function header(request, name) {
  const h = request?.headers;
  if (!h) return '';
  if (typeof h.get === 'function') return String(h.get(name) || '');
  const v = h[name.toLowerCase()];
  return Array.isArray(v) ? String(v[0] || '') : String(v || '');
}

export function clientIp(request) {
  const real = header(request, 'x-real-ip').trim();
  if (real) return real;
  const fwd = header(request, 'x-forwarded-for');
  return fwd ? fwd.split(',')[0].trim() : 'unknown';
}
