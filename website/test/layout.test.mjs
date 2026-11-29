// BoatPartMatch layout, eBay exact-product buttons, private-copy citations and copy-detection tells (29 Nov 2026).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {renderPartPage, renderSearchPage, listingButtons, money, bestPrice, EBAY_NOTE, PER_BRAND} from '../api/_lib/render.mjs';
import {tellSpaces, leadWord} from '../api/_lib/tells.mjs';

const ID = (n) => '00000000-0000-4000-8000-' + String(n).padStart(12, '0');
const ebay = (n, price = '21.49') => ({store: 'ebay-us', seller: 'eBay US', title: 'Grote 41160 Red LED Stop Tail Light', marketplace: true,
  price, currency: 'USD', condition: 'New', image_url: 'https://i.ebayimg.com/images/g/x/s-l225.jpg', checked_at: '2026-11-29T18:00:00Z'});
const alt = (n, brand = 'Truck-Lite', extra = {}) => ({part_id: ID(n), brand, number: 'TL' + n, kind: 'aftermarket_replacement', direction: 'replaced_by',
  trust: 'verified', publisher: brand, source_url: 'https://example.com/cat.pdf', source_public: true, printed_page: '12', listings: [], ...extra});
const page = (alts, extra = {}) => ({parts: [{part_id: ID(1), manufacturer: 'Grote', number: '41160', brand_slug: 'grote', alternatives: alts, listings: [], ...extra}]});

test('eBay buttons: exact listings only, priced, sponsored, through /go/', () => {
  const html = listingButtons(ID(2), [ebay(2), {store: 'recpro', seller: 'RecPro'}]);
  assert.match(html, /^<a class="btn primary shop" href="\/go\/ebay-us\/00000000-0000-4000-8000-000000000002\/" rel="nofollow sponsored noopener" target="_blank">Buy on eBay US · \$21\.49<\/a>/);
  assert.match(html, /rel="nofollow noopener" target="_blank">View at RecPro<\/a>/);
  assert.equal(listingButtons('not-a-uuid', [ebay(2)]), '');
  assert.equal(money('0', 'USD'), '');
  assert.equal(money('12.5', 'GBP'), '£12.50');
  assert.deepEqual(bestPrice([ebay(1, '30'), {...ebay(2, '19.99'), seller: 'eBay UK', currency: 'GBP'}]), {text: '£19.99', seller: 'eBay UK', condition: 'New'});
});

test('part page: own exact eBay listing gives the photo and a buy box; alternatives show price; disclosure shown', () => {
  const html = renderPartPage(page([alt(3, 'Truck-Lite', {listings: [ebay(3, '17.00')]})], {listings: [ebay(1)]}), 'grote', '41160');
  assert.match(html, /<body class="light">/);
  assert.match(html, /<a class="hsearch" href="\/">Search a part number<\/a>/);
  assert.match(html, /class="thumb photo" href="\/go\/ebay-us\/00000000-0000-4000-8000-000000000001\/"/);
  assert.match(html, /<section class="buy-box listings"><h2>Buy Grote 41160<\/h2>/);
  assert.match(html, /<div class="price"><b>\$17\.00<\/b>/);
  assert.ok(html.includes(EBAY_NOTE.replace(/’/g, '’')));
  assert.match(html, /As an eBay Partner, CamperPartFinder may be compensated/);
  assert.ok(!html.includes('"@type":"Product"'));
});

test('replacements are grouped by brand, ' + PER_BRAND + ' shown per brand, the rest in the full search', () => {
  const alts = [1, 2, 3, 4, 5].map((n) => alt(10 + n, 'Truck-Lite')).concat([alt(20, 'Optronics')]);
  const html = renderPartPage(page(alts), 'grote', '41160');
  const shown = alts.filter((a) => html.includes('<h3>' + a.brand + ' ' + a.number + '</h3>'));
  assert.equal(shown.length, PER_BRAND + 1);
  assert.match(html, /<a href="\/search\/\?part=41160">2 more Truck-Lite references<\/a> in the full search\./);
  assert.match(html, /Grote 41160 has 6 documented alternatives from 2 brands\./);
  const search = renderSearchPage({parts: page(alts).parts}, '41160');
  for (const a of alts) assert.ok(search.includes('<h3>' + a.brand + ' ' + a.number + '</h3>'), 'full search shows ' + a.number);
});

test('a manufacturer document held only as a private copy is cited by title and page, never linked', () => {
  const a = alt(5, 'Dometic', {kind: 'replacement', source_url: null, source_public: false, source_label: 'Dometic Anywhere RV catalogue 2025', printed_page: '214'});
  const html = renderPartPage(page([a]), 'grote', '41160');
  assert.match(html, /Dometic Anywhere RV catalogue 2025, p\.214 <span class="muted">\(no public copy linked\)<\/span>/);
  assert.ok(!/drive\.google|docs\.google/.test(html));
});

test('tells: seeded variations change spacing and wording only; never the facts, title or structured data', () => {
  const alts = [alt(1), alt(2, 'Optronics')];
  const plain = renderPartPage(page(alts), 'grote', '41160');
  const seeds = ['0123456789abcdef0123456789abcdef', 'fedcba9876543210fedcba9876543210', 'a1b2c3d4e5f60718293a4b5c6d7e8f90'];
  const variants = seeds.map((tell) => renderPartPage({...page(alts), tell}, 'grote', '41160'));
  const strip = (h) => h.replace(/ /g, ' ').replace(/ p\. (\d)/g, ' p.$1').replace(/such as/g, 'including');
  for (const v of variants) {
    assert.equal(v.match(/<title>.*?<\/title>/)[0], plain.match(/<title>.*?<\/title>/)[0]);
    assert.equal(v.match(/<script type="application\/ld\+json">.*?<\/script>/)[0], plain.match(/<script type="application\/ld\+json">.*?<\/script>/)[0]);
    for (const a of alts) assert.ok(v.includes(a.brand + ' ' + a.number));
  }
  assert.ok(variants.some((v) => v !== plain), 'at least one seed changes the page');
  assert.equal(tellSpaces('Grote has 2 from 1', null), 'Grote has 2 from 1');
  assert.ok(['including', 'such as'].includes(leadWord(seeds[0])));
  assert.ok(variants.every((v) => strip(v).length > 0));
  assert.match(plain, /"@id":"https:\/\/camperpartfinder\.com\/parts\/grote\/41160\/#page"/);
});
