import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, readdirSync, statSync} from 'node:fs';
import {fixture, TOKEN} from './helpers.mjs';
import {loadLive, assertProductionReady} from '../build.mjs';

test('production builds require a validated live database; previews may build without it', async () => {
  const none = await loadLive({});
  assert.equal(none.live, null);
  assert.throws(() => assertProductionReady({VERCEL_ENV: 'production'}, none), /Refusing production build/);
  assert.doesNotThrow(() => assertProductionReady({VERCEL_ENV: 'preview'}, none));
  const refused = await loadLive({CPF_PAGES_TOKEN: TOKEN}, async () => ({error: 'forbidden'}));
  assert.throws(() => assertProductionReady({VERCEL_ENV: 'production'}, refused), /refused the token/);
  const down = await loadLive({CPF_PAGES_TOKEN: TOKEN}, async () => { throw new Error('timeout'); });
  assert.throws(() => assertProductionReady({VERCEL_ENV: 'production'}, down), /unreachable/);
  const empty = await loadLive({CPF_PAGES_TOKEN: TOKEN}, async () => ({brands: []}));
  assert.throws(() => assertProductionReady({VERCEL_ENV: 'production'}, empty), /no published manufacturers/);
  const ok = await loadLive({CPF_PAGES_TOKEN: TOKEN}, async () => fixture('sitemap-brands.json'));
  assert.doesNotThrow(() => assertProductionReady({VERCEL_ENV: 'production'}, ok));
});

// Source files that are deployed (everything except tests) must not contain secrets or fixture data.
function files(dir) {
  return readdirSync(dir).flatMap((f) => {
    const p = dir + '/' + f;
    if (['node_modules', 'dist', 'test', '.vercel'].includes(f)) return [];
    return statSync(p).isDirectory() ? files(p) : [p];
  });
}
const root = new URL('..', import.meta.url).pathname.replace(/\/$/, '');

test('no secrets in deployed source', () => {
  for (const f of files(root)) {
    const s = readFileSync(f, 'utf8');
    assert.ok(!/service_role|sb_secret_|SUPABASE_SERVICE|eyJhbGciOi/.test(s), 'secret-like string in ' + f);
    assert.ok(!/CPF_PAGES_TOKEN\s*[:=]\s*['"][^'"]{8,}/.test(s), 'hard-coded page token in ' + f);
  }
});

test('no fixture or sample data in deployed source', () => {
  for (const f of files(root)) {
    const s = readFileSync(f, 'utf8');
    if (f.endsWith('.md')) continue; // documentation is not deployed
    assert.ok(!/fixtures?\//.test(s), 'fixture reference in ' + f);
  }
});
