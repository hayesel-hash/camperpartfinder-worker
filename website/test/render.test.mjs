import {test} from 'node:test';
import assert from 'node:assert/strict';
import {fixture} from './helpers.mjs';
import {renderPartPage, renderSearchPage, renderBrandIndex, renderBrandPage, renderCategoryIndex, renderCategoryPage,
  renderSitemapIndex, renderSiteSitemap, renderBrandSitemap, renderNotFound, fillHome, sourceHref, sourceLabel, sentence,
  tierLabel, restrictionNotes, summarise, esc, ORIGIN, pdfPageOf} from '../api/_lib/render.mjs';

const ldOf = (html) => [...html.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/g)].map((m) => JSON.parse(m[1]));

test('manufacturer replacement page: canonical, title, sections, source links at the cited page', () => {
  const data = fixture('page-air-lift-86001.json');
  const html = renderPartPage(data, 'air-lift', '86001');
  assert.match(html, /<link rel="canonical" href="https:\/\/camperpartfinder\.com\/parts\/air-lift\/86001\/">/);
  assert.match(html, /<title>Air Lift 86001 replacement &amp; cross-reference – Air Lift ProSeries replacement air spring kit/);
  assert.match(html, /<meta name="robots" content="index,follow">/);
  assert.match(html, /Air Lift 86001 is listed as a replacement for/);
  assert.match(html, /Replacement-Air-Springs-Guide\.pdf"/); // PDF page 1 vs printed p.38: no anchor
  assert.match(html, /Air Lift Company catalogue p\.38/);
  assert.match(html, /Component-level service part/);
  assert.match(html, /Market availability: not established for the UK/);
  assert.match(html, /has not independently verified fitment/);
  assert.match(html, /rel="alternate" type="application\/json" href="\/api\/lookup\/\?part=86001&amp;manufacturer=air-lift"/);
  const ld = ldOf(html);
  assert.equal(ld[0]['@type'], 'ItemPage');
  assert.equal(ld[0].url, ORIGIN + '/parts/air-lift/86001/');
  assert.equal(ld[1]['@type'], 'BreadcrumbList');
  assert.ok(!html.includes('"@type":"Product"'), 'no Product markup without offers');
});

test('conversion kits are labelled as not a direct swap, with their conditions', () => {
  const html = renderPartPage(fixture('page-coleman-mach-8330a5221.json'), 'coleman-mach', '8330a5221');
  assert.match(html, /Conversion kit · not a direct swap/);
  assert.match(html, /conversion-kit replacement for/);
  assert.match(html, /Conditions: /);
});

test('standard-designation equivalents are shown as such, not as manufacturer replacements', () => {
  const html = renderPartPage(fixture('page-dexter-031-017-02.json'), 'dexter', '031-017-02');
  assert.match(html, /Same standard designation/);
  assert.match(html, /Brand quality is not asserted to be equal/);
  assert.ok(!/Manufacturer replacements and supersessions/.test(html));
});

test('supersession page says superseded-by / supersedes in the right direction', () => {
  const data = fixture('page-dexter-010-172-00.json');
  const html = renderPartPage(data, 'dexter', '010-172-00');
  const a = data.parts[0].alternatives[0];
  const self = data.parts[0].manufacturer + ' ' + data.parts[0].number;
  assert.ok(html.includes(esc(sentence(self, a))));
  assert.match(sentence(self, a), a.direction === 'replaced_by' ? / is superseded by / : / supersedes /);
});

test('aftermarket interchange: thin page is noindex and placeholder names never appear', () => {
  const data = fixture('page-peterson-manufacturing-337-2.json');
  assert.equal(data.index_hold, true);
  const html = renderPartPage(data, 'peterson-manufacturing', '337-2');
  assert.match(html, /<meta name="robots" content="noindex,follow">/);
  assert.ok(!/as named in|as listed in/i.test(html), 'factory placeholder names must not be shown');
  assert.match(html, /Aftermarket maker’s interchange|is listed as a replacement for/);
});

test('every alternative in every fixture page is rendered with a source', () => {
  for (const f of ['page-air-lift-86001.json', 'page-coleman-mach-8330a5221.json', 'page-dexter-031-017-02.json', 'page-dexter-010-172-00.json', 'page-reverse.json']) {
    const data = fixture(f);
    const p = data.parts[0];
    const html = renderPartPage(data, p.brand_slug, p.page_url.split('/')[3]);
    for (const a of p.alternatives) {
      assert.ok(html.includes(esc(a.brand + ' ' + a.number)), f + ': ' + a.number + ' missing');
      if (a.source_public) assert.ok(html.includes(esc(sourceHref(a.source_url, pdfPageOf(a)))), f + ': source missing for ' + a.number);
    }
  }
});

test('non-public sources are named but not linked', () => {
  const a = {publisher: 'MORryde', source_url: 'https://drive.google.com/x', source_public: false, pdf_page: 3, kind: 'aftermarket_replacement', direction: 'replaced_by', trust: 'verified', brand: 'X', number: '1'};
  const html = renderPartPage({parts: [{manufacturer: 'Y', number: '2', part_id: null, alternatives: [a], listings: []}]}, 'y', '2');
  assert.ok(!html.includes('drive.google.com'));
  assert.match(html, /MORryde document <span class="muted">\(no public copy linked\)/);
});

test('seller-stated claims are labelled and kept apart from verified ones', () => {
  const seller = {publisher: 'RecPro', source_url: 'https://recpro.com/p', source_public: true, kind: 'aftermarket_replacement', direction: 'replaced_by', trust: 'seller_stated', brand: 'RecPro', number: 'RP-1'};
  assert.equal(tierLabel(seller), 'Seller-stated · not verified by either manufacturer');
  const html = renderPartPage({parts: [{manufacturer: 'Lippert', number: '123', alternatives: [seller], listings: []}]}, 'lippert', '123');
  assert.match(html, /Seller-stated alternatives/);
  assert.match(html, /Not verified by either manufacturer/);
  assert.ok(!/Aftermarket alternatives<\/h2>/.test(html));
  assert.deepEqual(summarise('Lippert 123', [seller]), ['Seller-stated alternatives only: RecPro RP-1 (not verified by either manufacturer).']);
});

test('fit & function interchanges explain what they do and do not claim', () => {
  const a = {interchange: 'fit_function', column_header: 'Grote Fit & Function', kind: 'aftermarket_replacement', direction: 'replaced_by', trust: 'verified'};
  assert.match(restrictionNotes(a)[0], /appearance or construction may differ.*Grote Fit & Function/);
});

test('page anchors are dropped when the stored PDF page contradicts the printed page', () => {
  assert.equal(pdfPageOf({pdf_page: 5, printed_page: '248'}), null);
  assert.equal(pdfPageOf({pdf_page: 56, printed_page: '55'}), 56);
  assert.equal(pdfPageOf({pdf_page: 98, printed_page: null}), 98);
  assert.equal(pdfPageOf({pdf_page: 0}), null);
  const html = renderPartPage({parts: [{manufacturer: 'Optronics', number: 'X1', alternatives: [{kind: 'aftermarket_replacement', direction: 'replaced_by', trust: 'verified',
    brand: 'Grote', number: '41160', publisher: 'Grote', source_url: 'https://www.grote.com/c.pdf', source_public: true, pdf_page: 5, printed_page: '248'}], listings: []}]}, 'optronics', 'x1');
  assert.ok(html.includes('href="https://www.grote.com/c.pdf"'));
  assert.ok(!html.includes('c.pdf#page=5'));
  assert.match(html, /Grote catalogue p\.248/);
});

test('source helpers', () => {
  assert.equal(sourceHref('https://x.com/a.pdf', 5), 'https://x.com/a.pdf#page=5');
  assert.equal(sourceHref('https://x.com/a.pdf#page=2', 5), 'https://x.com/a.pdf#page=2');
  assert.equal(sourceHref('https://x.com/page', 5), 'https://x.com/page');
  assert.equal(sourceHref('http://x.com/a.pdf', 5), null);
  assert.equal(sourceHref('javascript:alert(1)', 1), null);
  assert.equal(sourceLabel({publisher: 'Grote', printed_page: '248', pdf_page: 5, source_url: 'https://g/a.pdf'}), 'Grote catalogue p.248');
  assert.equal(sourceLabel({publisher: 'Dexter', printed_page: null, pdf_page: 98, source_url: 'https://d/a.pdf'}), 'Dexter document, PDF page 98');
  assert.equal(sourceLabel({publisher: 'Coleman-Mach', source_url: 'https://library.coleman-mach.com/'}), 'Coleman-Mach website');
  assert.equal(sourceLabel({publisher: 'Progressive Dynamics', printed_page: '11', source_url: 'https://www.progressivedyn.com/'}), 'Progressive Dynamics website (cited: catalogue p.11)');
  assert.equal(sourceLabel({publisher: 'Air Lift', source_url: 'https://airlift.com/help'}), 'Air Lift source page');
});

test('search page: matches, identity-only and not-found with labelled suggestions; never indexed', () => {
  const ok = renderSearchPage(fixture('search-86001.json'), '86001');
  assert.match(ok, /noindex,follow/);
  assert.ok(!ok.includes('rel="canonical"'));
  assert.match(ok, /Results for “86001”/);
  assert.match(ok, /href="\/parts\/air-lift\/86001\/"/);
  const listing = fixture('search-listing.json');
  assert.equal(listing.result, 'identity_only');
  const idHtml = renderSearchPage(listing, listing.query);
  assert.match(idHtml, /No verified replacement found yet/);
  assert.match(idHtml, /href="\/go\/recpro-store\/[0-9a-f-]{36}\/"/);
  assert.match(idHtml, /View at RecPro/);
  const nf = renderSearchPage(fixture('search-notfound.json'), '0310');
  assert.match(nf, /Nothing matches/);
  assert.match(nf, /These are not matches for your number/);
  const limited = renderSearchPage({error: 'rate_limited'}, 'x');
  assert.match(limited, /Too many searches/);
});

test('manufacturer and category pages', () => {
  const sm = fixture('sitemap-brands.json');
  const idx = renderBrandIndex(sm);
  assert.match(idx, /<link rel="canonical" href="https:\/\/camperpartfinder\.com\/parts\/">/);
  for (const b of sm.brands) assert.ok(idx.includes('href="/parts/' + b.slug + '/"'));
  const brand = fixture('brand-grote.json');
  const bp = renderBrandPage(brand, 'grote', 1, 500);
  assert.match(bp, /Grote parts with documented replacements/);
  assert.ok(bp.includes('href="/parts/grote/' + brand.pages[0].slug + '/"'));
  const p2 = renderBrandPage({...brand, total: 1200}, 'grote', 2, 500);
  assert.match(p2, /canonical" href="https:\/\/camperpartfinder\.com\/parts\/grote\/\?page=2"/);
  assert.match(p2, /rel="prev" href="\/parts\/grote\/"/);
  const ci = renderCategoryIndex(sm);
  assert.ok(sm.categories.every((c) => ci.includes('/categories/' + c.slug + '/')));
  const cat = fixture('category.json');
  const cp = renderCategoryPage(cat, 1, 200);
  assert.match(cp, /not a fitment claim/);
  assert.ok(!/as named in|as listed in/i.test(cp));
});

test('sitemaps: index lists only manufacturers with indexable pages; brand sitemap omits held pages', () => {
  const sm = fixture('sitemap-brands.json');
  const idx = renderSitemapIndex(sm);
  assert.match(idx, /<sitemapindex/);
  assert.match(idx, /\/sitemaps\/site\.xml/);
  for (const b of sm.brands) assert.equal(idx.includes('/sitemaps/' + b.slug + '.xml'), Number(b.indexable) > 0, b.slug);
  const site = renderSiteSitemap(sm);
  assert.match(site, /<loc>https:\/\/camperpartfinder\.com\/<\/loc>/);
  const brand = fixture('brand-grote.json');
  const bs = renderBrandSitemap(brand, 'grote');
  for (const p of brand.pages) assert.equal(bs.includes('/parts/grote/' + p.slug + '/'), !p.hold, p.slug);
  assert.ok(!bs.includes('/parts/grote/</loc>'));
});

test('not found pages are noindex and offer search', () => {
  const html = renderNotFound('WF-8935', true);
  assert.match(html, /noindex,follow/);
  assert.match(html, /href="\/search\/\?part=WF-8935"/);
  assert.match(html, /no documented replacement or cross-reference yet/);
});

test('homepage template is filled from live data, and refuses a template missing a slot', () => {
  const sm = fixture('sitemap-brands.json');
  const out = fillHome('<!--HOME_STATS--><!--HOME_BRANDS--><!--HOME_CATEGORIES-->', sm);
  assert.match(out, /manufacturers<\/p>/);
  assert.ok(out.includes('/categories/' + sm.categories[0].slug + '/'));
  assert.throws(() => fillHome('<!--HOME_BRANDS-->', sm), /missing/);
  assert.equal(fillHome('<!--HOME_STATS--><!--HOME_BRANDS--><!--HOME_CATEGORIES-->', {}).includes('All manufacturers'), true);
});

test('HTML escaping of database text', () => {
  const evil = {parts: [{manufacturer: 'A<b>', number: '1"2', name: '<script>alert(1)</script>', alternatives: [], listings: []}]};
  const html = renderPartPage(evil, 'a-b', '1-2');
  assert.ok(!html.includes('<script>alert(1)</script>'));
  assert.ok(html.includes('&lt;script&gt;'));
});

test('search page: word matches when no part number matches exactly', () => {
  const data = {query: 'truma heater', parts: [], suggestions: [], match_total: 9, matches: [
    {manufacturer: 'Truma', number: '30402-02', name: 'Ultraheat additional electric heater', page_url: '/parts/truma/30402-02/'},
    {manufacturer: 'Truma', number: '<b>x', name: null, page_url: null}]};
  const html = renderSearchPage(data, 'truma heater');
  assert.match(html, /9 parts match your words/);
  assert.match(html, /Showing the best 2\./);
  assert.ok(html.indexOf('photo-help') < html.indexOf('part-list'), 'ChatGPT box sits above the list');
  assert.match(html, /<a href="\/parts\/truma\/30402-02\/">Truma 30402-02<\/a> · Ultraheat additional electric heater/);
  assert.match(html, /<a href="\/search\/\?part=%3Cb%3Ex">Truma &lt;b&gt;x<\/a>/);
  assert.doesNotMatch(html, /Nothing matches/);
  assert.match(html, /noindex/);
  assert.match(html, /<a class="photo-search" href="https:\/\/chatgpt\.com\/\?q=[^"]+" target="_blank" rel="noopener noreferrer">ChatGPT photo search<\/a>/);
  assert.match(decodeURIComponent(html.match(/chatgpt\.com\/\?q=([^"]+)/)[1]), /searched camperpartfinder\.com for “truma heater”.*photo of a camper.*camperpartfinder\.com/);
});
