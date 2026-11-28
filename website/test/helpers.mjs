// Test helpers. Fixtures in test/fixtures/ are real RPC outputs captured from an isolated Postgres loaded with a
// sample of live CamperPartMatch rows (28 Nov 2026). They are test inputs only and are never deployed.
import {readFileSync} from 'node:fs';

export const fixture = (name) => JSON.parse(readFileSync(new URL('./fixtures/' + name, import.meta.url), 'utf8'));
export const TOKEN = 'test-token-0123456789abcdef0123456789abcdef';

export function fakeResponse() {
  const r = {statusCode: 0, headers: {}, body: undefined, ended: false};
  r.setHeader = (k, v) => { r.headers[k.toLowerCase()] = v; };
  r.status = (s) => { r.statusCode = s; return r; };
  r.send = (b) => { r.body = b; r.ended = true; return r; };
  r.end = () => { r.ended = true; return r; };
  return r;
}

export function fakeRequest(query = {}, headers = {}) {
  return {query, headers: {'user-agent': 'Mozilla/5.0 (test)', 'x-real-ip': '203.0.113.9', ...headers}};
}

// Replace global fetch with a PostgREST stub: answers[name] is a value or a function of the args.
export function stubRpc(answers) {
  const calls = [];
  const original = globalThis.fetch;
  globalThis.fetch = async (url, opts) => {
    const name = String(url).split('/rpc/')[1];
    const args = JSON.parse(opts.body);
    calls.push({name, args, headers: opts.headers});
    const a = answers[name];
    if (a === undefined) return new Response('not found', {status: 404});
    if (a instanceof Error) throw a;
    const value = typeof a === 'function' ? a(args) : a;
    return new Response(JSON.stringify(value), {status: 200, headers: {'content-type': 'application/json'}});
  };
  return {calls, restore: () => { globalThis.fetch = original; }};
}

export function withEnv(vars, fn) {
  const saved = {};
  for (const k of Object.keys(vars)) { saved[k] = process.env[k]; if (vars[k] === undefined) delete process.env[k]; else process.env[k] = vars[k]; }
  const restore = () => { for (const k of Object.keys(saved)) { if (saved[k] === undefined) delete process.env[k]; else process.env[k] = saved[k]; } };
  try {
    const out = fn();
    if (out && typeof out.then === 'function') return out.finally(restore);
    restore();
    return out;
  } catch (e) { restore(); throw e; }
}
