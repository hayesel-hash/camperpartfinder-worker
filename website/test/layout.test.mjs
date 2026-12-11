// BoatPartMatch layout, eBay exact-product buttons, private-copy citations and copy-detection tells (29 Nov 2026).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {renderPartPage, renderSearchPage, listingButtons, money, bestPrice, EBAY_NOTE} from '../api/_lib/render.mjs';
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
  assert.match(html, /<body class="light compact">/);
  assert.match(html, /<form class="hsearch-form" action="\/search\/" method="get" role="search">/);
  // Standard cards (Larry, 9 Dec 2026): the main card holds the photo box, the part and where to buy it with the price.
  assert.match(html, /<section class="pcard main hero"><div class="pc-head"><a class="thumb photo" href="\/go\/ebay-us\/00000000-0000-4000-8000-000000000001\/"[^>]*><img [^>]*width="96"/);
  assert.match(html, /<section class="buy-box original-shop"><h2>Where to buy this exact part<\/h2>/);
  assert.match(html, /<a class="buy ebay" href="\/go\/ebay-us\/00000000-0000-4000-8000-000000000001\/"[^>]*><span class="buy-where">[^<]*(<small>[^<]*<\/small>)?<\/span><b class="buy-price">\$[0-9.]+<\/b>/);
  assert.match(html, /<article class="alt part-row pcard[^"]*"><div class="pc-head"><a class="thumb photo"[^>]*><img [^>]*>.*?<b class="buy-price">\$17\.00<\/b>/s);
  assert.ok(html.includes(EBAY_NOTE.replace(/’/g, '’')));
  assert.match(html, /As an eBay Partner, CamperPartFinder may be compensated/);
  assert.ok(!html.includes('"@type":"Product"'));
});

test('all direct replacements appear on the part page with the actual count', () => {
  const alts = [1, 2, 3, 4, 5].map((n) => alt(10 + n, 'Truck-Lite')).concat([alt(20, 'Optronics')]);
  const html = renderPartPage(page(alts), 'grote', '41160');
  const shown = alts.filter((a) => html.includes('<h3>' + a.brand + ' ' + a.number + '</h3>'));
  assert.equal(shown.length, 6);
  assert.match(html, /<h2>6 replacement parts<\/h2>/);
  assert.doesNotMatch(html, /2 more Truck-Lite references/);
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

test('sister site: footer link, marine brands on the manufacturer index, same-part links', async () => {
  const {renderBrandIndex, sisterLine, SISTER_BRANDS} = await import('../api/_lib/render.mjs');
  const html = renderPartPage(page([alt(1)], {sister: {site: 'BoatPartMatch', page: false, url: 'https://boatpartmatch.com/?part=41160'}}), 'grote', '41160');
  assert.match(html, /Our sister site <a href="https:\/\/boatpartmatch\.com\/">BoatPartMatch<\/a>/);
  assert.match(html, /<a href="https:\/\/boatpartmatch\.com\/\?part=41160" rel="nofollow">Grote 41160 on BoatPartMatch<\/a>/);
  assert.match(sisterLine({manufacturer: 'Jabsco', number: '2551', sister: {page: true, url: 'https://boatpartmatch.com/parts/jabsco/2551/'}}), /href="https:\/\/boatpartmatch\.com\/parts\/jabsco\/2551\/">/);
  assert.equal(sisterLine({manufacturer: 'X', number: '1', sister: {url: 'https://evil.example/'}}), '');
  const idx = renderBrandIndex({brands: [{slug: 'grote', name: 'Grote', pages: 3}]});
  for (const [slug] of SISTER_BRANDS) assert.ok(idx.includes('https://boatpartmatch.com/parts/' + slug + '/'));
  const {toLookup} = await import('../api/lookup.mjs');
  const j = toLookup({parts: [{manufacturer: 'Dometic', number: '9600000535', alternatives: [], listings: [], sister: {url: 'https://boatpartmatch.com/?part=9600000535'}}]});
  assert.deepEqual(j.parts[0].also_on, [{site: 'BoatPartMatch (marine parts)', url: 'https://boatpartmatch.com/?part=9600000535', same_part: true}]);
});


test('original offers lead and each replacement row has at most one eBay listing with its matching thumbnail and price', () => {
  const amazon = {store: 'amazon-uk', host: 'www.amazon.co.uk', seller: 'Amazon UK'};
  const secondEbay = {...ebay(3, '8.00'), store: 'ebay-uk', seller: 'eBay UK', currency: 'GBP', image_url: 'https://i.ebayimg.com/uk.jpg'};
  const a = alt(3, 'Truck-Lite', {listings: [ebay(3, '17.00'), secondEbay, amazon]});
  const duplicate = {...a, kind: 'supersession'};
  const kit = alt(5, 'Dometic', {kind: 'conversion_kit_replacement'});
  const html = renderPartPage(page([a, duplicate, alt(4), kit], {listings: [ebay(1), amazon]}), 'grote', '41160');
  const original = html.match(/<section class="buy-box original-shop">.*?<\/section>/s)[0];
  const buttons = original.match(/<div class="part-offers">.*?<\/div>/s)[0];
  // An Amazon listing without a verified ASIN gets no button at all (exact product pages only).
  assert.doesNotMatch(html, /\/go\/amazon-uk\//);
  assert.match(buttons, /\/go\/ebay-us\//);
  assert.ok(html.indexOf(original) < html.indexOf('<h2>2 replacement parts</h2>'));
  const priced = html.match(/<article class="alt part-row pcard(?: best)?"><div class="pc-head">(?:(?!<\/article>).)*?<span class="tier">Manufacturer supersession<\/span>.*?<\/article>/s)[0];
  assert.match(priced, /<a class="thumb photo" href="\/go\/ebay-us\/00000000-0000-4000-8000-000000000003\/[^>]*><img src="https:\/\/i\.ebayimg\.com\/images\/g\/x\/s-l225\.jpg"/);
  assert.match(priced, /<b class="buy-price">\$17\.00<\/b>/);
  assert.doesNotMatch(priced, /\/go\/ebay-uk\/|£8\.00/);
  assert.equal((html.match(/<h3>Truck-Lite TL3<\/h3>/g) || []).length, 1);
  assert.match(html, /<h3>Truck-Lite TL4<\/h3>/);
  assert.match(html, /Conversion kits \(not a direct swap\)/);
});

test('database Amazon offers render exact US links and use only the configured Camper tag', () => {
  const listing = {store: 'amazon-us', host: 'www.amazon.com', asin: 'B000000001', checked_at: '2026-12-03T17:00:00Z'};
  const replacement = alt(3, 'Truck-Lite', {listings: [{...listing, asin: 'B000000002'}]});
  const sellerClaim = alt(4, 'Truck-Lite', {trust: 'seller_stated', listings: [{...listing, asin: 'B000000003'}]});
  const data = page([replacement, sellerClaim], {listings: [ebay(1), listing]});
  const tracked = renderPartPage(data, 'grote', '41160', 'example-camper-20');
  // Tagged offers go through the guarded click-out; the tag is added there, only for genuine clicks.
  assert.match(tracked, /href="\/go\/amazon-us\/[^"\/]+\/\?a=B000000001"/);
  assert.match(tracked, /href="\/go\/amazon-us\/[^"\/]+\/\?a=B000000002"/);
  assert.doesNotMatch(tracked, /tag=example-camper-20/);
  assert.match(tracked, /As an Amazon Associate/);
  assert.match(tracked, /"@type":"Product".*"mpn":"41160"/);
  assert.doesNotMatch(tracked, /B000000003/);
  const direct = renderPartPage(data, 'grote', '41160', 'boatpartmatch-20');
  assert.match(direct, /www\.amazon\.com\/dp\/B000000001"/);
  assert.doesNotMatch(direct, /boatpartmatch-20|As an Amazon Associate/);
});

test('product card: a part with no eBay photo shows a placeholder, no price, and the official Amazon badge', () => {
  const amazon = {store: 'amazon-us', host: 'www.amazon.com', asin: 'B000000001', checked_at: '2026-12-03T17:00:00Z'};
  const html = renderPartPage(page([alt(3, 'Truck-Lite')], {listings: [amazon]}), 'grote', '41160', 'example-camper-20');
  const card = html.match(/<section class="pcard main hero">.*?<\/section><\/section>/s)[0];
  assert.match(card, /<div class="thumb" aria-hidden="true"><svg/);
  assert.doesNotMatch(card, /buy ebay|class="buy-price">\$/);
  assert.match(card, /<a class="buy btn amazon" href="\/go\/amazon-us\/[^"]+\/\?a=B000000001"[^>]*><span class="buy-where"><img src="https:\/\/assets\.ads\.amazon\.com\/is\/image\/amazonads\/available-at-amazon-[^"]*" alt="Available at Amazon"/);
  assert.doesNotMatch(card, /media-amazon|m\.media-amazon|Buy on Amazon US/);
});

test('no Amazon button without a verified ASIN, wherever the listing comes from', () => {
  const noAsin = {store: 'amazon-us', host: 'www.amazon.com', checked_at: '2026-12-03T17:00:00Z'};
  const badAsin = {...noAsin, asin: 'not-an-asin'};
  const html = renderPartPage(page([alt(3, 'Truck-Lite', {listings: [badAsin]})], {listings: [noAsin]}), 'grote', '41160', 'example-camper-20');
  const main = html.match(/<main.*<\/main>/s)[0]; // the page script mentions /go/amazon/ for click tracking only
  assert.doesNotMatch(main, /\/go\/amazon|amazon\.com\/(dp|s)|Available at Amazon|As an Amazon Associate/);
});

test('compact layout: glowing Cheapest card, answer after buyable cards, sharper eBay photo (Larry, 10 Dec 2026)', () => {
  const html = renderPartPage(page([alt(3, 'Truck-Lite', {listings: [ebay(3, '17.00')]}), alt(4, 'Optronics', {listings: [ebay(4, '12.00')]}), alt(5, 'Peterson')]), 'grote', '41160');
  assert.match(html, /<body class="light compact">/);
  assert.match(html, /<h2>3 replacement parts<\/h2><small>Cheapest first<\/small>/);
  assert.equal((html.match(/class="alt part-row pcard best"/g) || []).length, 1);
  const best = html.match(/<article class="alt part-row pcard best">.*?<\/article>/s)[0];
  assert.match(best, /<span class="badge">Cheapest<\/span>/);
  assert.match(best, /\$12\.00/);
  assert.ok(html.indexOf('<p class="answer">') > html.lastIndexOf('<article'), 'answer follows the cards');
  assert.match(html, /srcset="https:\/\/i\.ebayimg\.com\/images\/g\/x\/s-l500\.jpg 2x"/);
  // Nothing to buy: the answer stays above the cards and no card is highlighted.
  const plain = renderPartPage(page([alt(5, 'Peterson')]), 'grote', '41160');
  assert.ok(plain.indexOf('<p class="answer">') < plain.indexOf('<article'));
  assert.doesNotMatch(plain, /pcard best|Cheapest first/);
});

test('Amazon Associates line sits at the foot of the page; no filler sentence (Larry, 10 Dec 2026)', () => {
  const amz = {host: 'www.amazon.com', store: 'amazon-us', seller: 'Amazon US', market: 'US', asin: 'B00ABCDEFG'};
  const html = renderPartPage(page([alt(3, 'Truck-Lite', {listings: [ebay(3, '17.00'), amz]})]), 'grote', '41160', 'camperpartmatch-20');
  const note = html.indexOf('As an Amazon Associate we earn from qualifying purchases.');
  assert.equal((html.match(/As an Amazon Associate/g) || []).length, 1);
  assert.ok(note > html.indexOf('class="fitment"'), 'after the compatibility note');
  const bare = renderPartPage(page([]), 'grote', '41160');
  assert.doesNotMatch(bare.slice(bare.indexOf('<main')), /See the sourced cross-references/);
});


test('UK-only, US-only and dual-market cards use the right market without a quoted Amazon price', () => {
  const uk = {store:'amazon-uk', host:'www.amazon.co.uk', market:'GB', asin:'B00KARSP8C', checked_at:'2026-12-11T13:00:00Z', price: 11.99, currency:'GBP'};
  const us = {store:'amazon-us', host:'www.amazon.com', market:'US', asin:'B000CMH32E', checked_at:'2026-12-11T13:00:00Z'};
  const tag = 'camperpartmatch-20';
  const card = (listings) => renderPartPage(page([alt(3)], {listings}), 'grote', '41160', tag).match(/<main.*<\/main>/s)[0];
  const onlyUk = card([uk]);
  assert.match(onlyUk, /href="\/go\/amazon-uk\/[^"]+\/"/);
  assert.match(onlyUk, /Amazon UK/);
  assert.doesNotMatch(onlyUk, /amazon-us|£11\.99|Cheapest/);
  assert.match(onlyUk, /As an Amazon Associate/);
  assert.match(card([us]), /\/go\/amazon-us\/[^"\/]+\/\?a=B000CMH32E/);
  assert.doesNotMatch(card([us]), /\/go\/amazon-uk\//);
  assert.match(card([uk, us]), /\/go\/amazon-uk\//);
  assert.match(card([uk, us]), /\/go\/amazon-us\//);
  assert.doesNotMatch(card([{...uk, checked_at: null}, {...uk, host: 'www.amazon.com'}]), /\/go\/amazon-uk\//);
});
