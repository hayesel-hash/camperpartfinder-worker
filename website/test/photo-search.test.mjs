import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {candidatesFromText, isGtin, gtinsFromText} from '../photo-search.mjs';
import handler, {cleanInput, cleanMatches} from '../api/photo-match.mjs';

test('photo search: part numbers from OCR text', () => {
  assert.deepEqual(candidatesFromText('SIERRA\n\nWATER PUMP KIT\n\npart No. 18-3104-1\n\nRepl\n\naces OEM 47-89984\n'), ['18-3104-1', '47-89984']);
  assert.ok(candidatesFromText('YAMAHA 6G1-44352-00-00').includes('6G1-44352-00-00'));
  assert.ok(candidatesFromText('18 3104').includes('18-3104'), 'adjacent numeric parts joined');
  assert.deepEqual(candidatesFromText('MADE IN 2024'), [], 'a bare year is not a part number');
  assert.deepEqual(candidatesFromText('WATER PUMP KIT'), []);
  assert.ok(candidatesFromText(Array.from({length: 40}, (_, i) => 'AB' + (1000 + i)).join(' ')).length <= 15);
});

test('photo search: barcodes need a valid check digit', () => {
  assert.equal(isGtin('5012345678900'), true);
  assert.equal(isGtin('5012345678901'), false);
  assert.equal(isGtin('780848334641'), true);
  assert.deepEqual(gtinsFromText('5 012345 678900'), ['5012345678900']);
});

test('photo match API: input limits and output shape', async () => {
  const many = Array.from({length: 30}, (_, i) => 'AB-' + (1000 + i));
  const c = cleanInput({numbers: [...many, 'x', 12, '1'], gtins: ['5012345678900', 'abc', '123']});
  assert.equal(c.numbers.length, 15);
  assert.deepEqual(c.gtins, ['5012345678900']);
  assert.deepEqual(cleanInput('not json'), {numbers: [], gtins: []});
  const m = cleanMatches({matches: [
    {manufacturer: 'Sierra', number: '18-3104-1', name: 'Kit', page_url: '/parts/sierra/18-3104-1/', via: 'number'},
    {manufacturer: 'X', number: 'Y', page_url: 'https://evil.example/'},
    {manufacturer: 'Grote', number: '41160', page_url: '/search/?part=41160', via: 'barcode'}]});
  assert.deepEqual(m.map((x) => x.page_url), ['/parts/sierra/18-3104-1/', '/search/?part=41160']);
  const res = {headers: {}, code: 0, body: null, setHeader(k, v) { this.headers[k] = v; }, status(c) { this.code = c; return this; }, json(b) { this.body = b; return this; }, end() { return this; }};
  await handler({method: 'GET', headers: {}}, res);
  assert.equal(res.code, 405);
  const prev = process.env.CPF_PAGES_TOKEN; process.env.CPF_PAGES_TOKEN = 't'.repeat(40);
  let sent = null;
  await handler({method: 'POST', headers: {}, body: {numbers: ['18-3104-1']}}, res, async (url, opts) => { sent = JSON.parse(opts.body); const out = {matches: [{manufacturer: 'Sierra', number: '18-3104-1', page_url: '/parts/sierra/18-3104-1/'}]}; return {ok: true, json: async () => out, text: async () => JSON.stringify(out)}; });
  if (prev === undefined) delete process.env.CPF_PAGES_TOKEN; else process.env.CPF_PAGES_TOKEN = prev;
  assert.deepEqual(sent, {p_token: 't'.repeat(40), p_client_ip: 'unknown', p_search_bot: false, p_numbers: ['18-3104-1'], p_gtins: []});
  assert.equal(res.headers['Cache-Control'], 'no-store');
  assert.equal(res.body.matches[0].page_url, '/parts/sierra/18-3104-1/');
});

test('photo search: homepage tile keeps the ChatGPT link as the no-JavaScript fallback', async () => {
  const home = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  assert.match(home, /<a class="photo-tile" href="https:\/\/chatgpt\.com\/\?q=[^"]+"[^>]* data-photo-search data-prompt="I’m adding a photo of a caravan, motorhome or RV part/);
  assert.ok(home.includes('<script type="module" src="/photo-search.mjs"></script>'));
});
