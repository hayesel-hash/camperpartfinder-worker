// Server-side HTML for CamperPartFinder: part pages, search results, manufacturer and category pages, sitemaps.
// Pure functions: no network, no environment. Tested in render.test.mjs.
//
// Presentation rules (brief, 28 Nov 2026):
//  * every relationship shown is one the database holds as verified from a cited source, or is labelled as
//    seller-stated; nothing is inferred from look-alike numbers;
//  * manufacturer replacements/supersessions, aftermarket makers' interchanges, conversion kits and
//    standard-designation equivalents are shown separately, each with its source and stated restrictions;
//  * fitment to a vehicle is never asserted: the database holds no verified vehicle fitment yet.
// Layout follows BoatPartMatch (owner, 27 Nov 2026: "as close as possible ... we've done all the thinking there"):
// light theme, exact original offers first, and all direct replacements grouped by brand,
// buy buttons only for listings matched to the exact part (eBay exact-product validation, 20261129190000), and
// copy-detection tells seeded per page by the database (tells.mjs).
import {orderBrands, itemRank, citationTell, leadWord, tellSpaces} from './tells.mjs';

export const ORIGIN = 'https://camperpartfinder.com';
export const SITE = 'CamperPartFinder';
export const SITEMAP_CHUNK = 5000;
export const PER_BRAND = 3;

export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (k) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[k]));
const json = (o) => JSON.stringify(o).replace(/</g, '\\u003c');
export const fmt = (n) => String(Number(n) || 0).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
export const plural = (n, one, many) => fmt(n) + ' ' + (Number(n) === 1 ? one : many);
const listJoin = (xs) => xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1];
const SLUG = /^[a-z0-9-]{1,80}$/;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

// Dates shown as "27 Nov 2026" (UTC); machine-readable as YYYY-MM-DD.
export function isoDate(v) {
  const d = v ? new Date(v) : null;
  return d && !isNaN(d) ? d.toISOString().slice(0, 10) : null;
}
export function dateLabel(v) {
  const iso = isoDate(v);
  return iso ? new Date(iso + 'T00:00:00Z').toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'}) : null;
}

// A cited PDF opens at the cited page (#page=N); other sources link as given.
export function sourceHref(url, pdfPage) {
  const u = String(url || '');
  const n = Number(pdfPage);
  if (!/^https:\/\//.test(u)) return null;
  if (!Number.isInteger(n) || n < 1 || u.includes('#') || !/\.pdf(\?|$)/i.test(u)) return u;
  return u + '#page=' + n;
}
const isPdf = (u) => /\.pdf(\?|#|$)/i.test(String(u || ''));
// The PDF page to open, or null. Some factory evidence stores the page index inside an extracted excerpt rather
// than inside the full document at the URL (Grote/Peterson interchanges: PDF page 5 vs printed p.248). When the
// stored PDF page and the printed page disagree by more than a cover's worth, no page anchor is trusted.
export function pdfPageOf(x) {
  const n = Number(x?.pdf_page);
  if (!Number.isInteger(n) || n < 1) return null;
  const printed = /^[0-9]{1,4}$/.test(String(x?.printed_page || '')) ? Number(x.printed_page) : null;
  return printed !== null && Math.abs(n - printed) > 20 ? null : n;
}
export function sourceLabel(x) {
  const pub = x.publisher || 'Source';
  const printed = /^[0-9]{1,4}[A-Za-z]?$/.test(String(x.printed_page || '')) ? x.printed_page : null;
  // Some citations only record the publisher's home page: say so rather than imply the link opens the document.
  if (/^https:\/\/[^/?#]+\/?$/.test(String(x.source_url || ''))) return pub + ' website' + (printed ? ' (cited: catalogue p.' + printed + ')' : '');
  if (printed) return pub + ' catalogue p.' + printed;
  if (isPdf(x.source_url) && pdfPageOf(x)) return pub + ' document, PDF page ' + pdfPageOf(x);
  if (isPdf(x.source_url)) return pub + ' document';
  return pub + ' source page';
}
export function sourceLink(x) {
  const href = x.source_public === false ? null : sourceHref(x.source_url, pdfPageOf(x));
  if (!href) {
    const printed = /^[0-9]{1,4}[A-Za-z]?$/.test(String(x.printed_page || '')) ? x.printed_page : null;
    const page = printed ? ' p.' + printed : (pdfPageOf(x) ? ', PDF page ' + pdfPageOf(x) : '');
    const name = x.source_label ? x.source_label + (page ? (printed ? ',' : '') + page : '') : (x.publisher || 'Source') + ' document' + (printed ? ' p.' + printed : '');
    return esc(name) + ' <span class="muted">(no public copy linked)</span>';
  }
  return '<a href="' + esc(href) + '" rel="nofollow noopener noreferrer" target="_blank">' + esc(sourceLabel(x)) + '</a>';
}

// --- Relationship semantics, from the viewpoint of the page's own part ------------------------------------
export const isSeller = (a) => a.trust !== 'verified';
export const isOemForward = (a) => !isSeller(a) && ['replacement', 'supersession'].includes(a.kind) && a.direction === 'replaced_by';
export const isAftermarketForward = (a) => !isSeller(a) && a.kind === 'aftermarket_replacement' && a.direction === 'replaced_by';
export const isKitForward = (a) => !isSeller(a) && a.kind === 'conversion_kit_replacement' && a.direction === 'replaced_by';
export const isEquivalent = (a) => !isSeller(a) && a.direction === 'equivalent';
export const isReverse = (a) => !isSeller(a) && a.direction === 'replaces';

const INTERCHANGE = {
  fit_function: 'Fit & function interchange: listed as fitting and doing the same job; appearance or construction may differ.',
  form_fit_function: 'Form, fit & function interchange: listed as a direct equivalent.',
};
const SCOPE = {
  component_service_part: 'Component-level service part: it replaces the named component, not the whole assembly.',
  legacy_renumbering: 'Same product, renumbered by its maker.',
};

export function tierLabel(a) {
  if (isSeller(a)) return 'Seller-stated · not verified by either manufacturer';
  switch (a.kind) {
    case 'supersession': return 'Manufacturer supersession';
    case 'replacement': return 'Manufacturer replacement';
    case 'aftermarket_replacement': return 'Aftermarket maker’s interchange';
    case 'conversion_kit_replacement': return 'Conversion kit · not a direct swap';
    case 'standard_designation_equivalent': return 'Same standard designation';
    default: return 'Documented cross-reference';
  }
}

export function sentence(self, a) {
  const other = a.brand + ' ' + a.number;
  const pub = a.publisher || 'The source';
  if (a.direction === 'equivalent') {
    return 'Both makers’ own catalogues give ' + self + ' and ' + other + ' the same standard designation'
      + (a.designation ? ' (' + a.designation + ')' : '') + '.';
  }
  if (a.kind === 'supersession') {
    return a.direction === 'replaced_by' ? self + ' is superseded by ' + other + ' (' + pub + ').' : self + ' supersedes ' + other + ' (' + pub + ').';
  }
  if (a.kind === 'conversion_kit_replacement') {
    return a.direction === 'replaced_by' ? pub + ' lists ' + other + ' as a conversion-kit replacement for ' + self + '.'
      : pub + ' lists ' + self + ' as a conversion-kit replacement for ' + other + '.';
  }
  if (a.kind === 'aftermarket_replacement') {
    return a.direction === 'replaced_by' ? pub + '’s own interchange lists ' + other + ' as a replacement for ' + self + '.'
      : pub + '’s own interchange lists ' + self + ' as a replacement for ' + other + '.';
  }
  if (isSeller(a)) return pub + ' states that ' + (a.direction === 'replaced_by' ? other + ' replaces ' + self : self + ' replaces ' + other) + '.';
  return a.direction === 'replaced_by' ? pub + ' lists ' + other + ' as a replacement for ' + self + '.'
    : pub + ' lists ' + self + ' as a replacement for ' + other + '.';
}

export function restrictionNotes(a) {
  const notes = [];
  if (a.kind === 'conversion_kit_replacement' && a.conditions) notes.push('Conditions: ' + a.conditions);
  if (INTERCHANGE[a.interchange]) notes.push(INTERCHANGE[a.interchange] + (a.column_header ? ' (column “' + a.column_header + '”)' : ''));
  if (SCOPE[a.scope]) notes.push(SCOPE[a.scope]);
  if (a.note && !(a.kind === 'conversion_kit_replacement' && a.note === a.conditions)) notes.push(a.note);
  if (a.market && /not established/i.test(a.market)) notes.push('Market availability: ' + a.market.replace(/^not established for GB$/i, 'not established for the UK') + '.');
  return notes;
}

// Retailer listings matched to this exact part (maker's brand and number). eBay listings are shown only when the
// database validated them as the exact product (never "fits" or "replacement for" listings); they carry a price.
const CURRENCY = {USD: '$', GBP: '£', EUR: '€', CAD: 'CA$', AUD: 'A$'};
export function money(price, currency) {
  const n = Number(price);
  if (!(n > 0) || !/^[A-Z]{3}$/.test(String(currency || ''))) return '';
  return CURRENCY[currency] ? CURRENCY[currency] + n.toFixed(2) : n.toFixed(2) + ' ' + currency;
}
const usable = (partId, listings, limit = 5) => UUID.test(String(partId || '')) && Array.isArray(listings)
  ? listings.filter((l) => l && SLUG.test(String(l.store || ''))).sort((x, y) => (y.marketplace === true) - (x.marketplace === true)).slice(0, limit) : [];
const goHref = (l, partId) => '/go/' + esc(l.store) + '/' + esc(partId) + '/';
const goRel = (l) => l.marketplace === true ? 'nofollow sponsored noopener' : 'nofollow noopener';
export function listingButtons(partId, listings) {
  return usable(partId, listings).filter((l) => !isAmazon(l)).map((l) => {
    const price = l.marketplace === true ? money(l.price, l.currency) : '';
    const label = l.marketplace === true ? 'Buy on ' + (l.seller || 'eBay') + (price ? ' · ' + price : '') : 'View at ' + (l.seller || l.store);
    return '<a class="btn ' + (l.marketplace === true ? 'primary' : 'ghost') + ' shop" href="' + goHref(l, partId) + '" rel="' + goRel(l) + '" target="_blank">' + esc(label) + '</a>';
  }).join('');
}
const ebayImage = (l) => /^https:\/\/i\.ebayimg\.com\//.test(String(l.image_url || ''));
const isAmazon = (l) => /^amazon(?:-|$)/.test(l.store) && /^(www\.)?amazon\.(com|co\.uk)$/.test(String(l.host || ''));
// Amazon's official "Available at Amazon" logo (owner decision 7 Dec 2026, same as BoatPartMatch). Associates may use
// the badge; it is Amazon's own artwork, unaltered, served from Amazon's brand-asset CDN, linking through our tagged link.
// If the image fails to load the link falls back to the words "Available at Amazon".
export const AMAZON_BADGE_SRC = 'https://assets.ads.amazon.com/is/image/amazonads/available-at-amazon-us-stacked-logo-rgb-squid-ink?scl=1&fmt=png-alpha';
const isUkAmazon = (l) => l.store === 'amazon-uk' && l.market === 'GB' && /^(www\.)?amazon\.co\.uk$/.test(String(l.host || '')) && /^[A-Z0-9]{10}$/.test(String(l.asin || '')) && Boolean(l.checked_at);
const amazonUkButton = (partId) => '<a class="buy btn amazon" data-amazon-market="GB" href="/go/amazon-uk/' + esc(partId) + '/" rel="nofollow sponsored noopener" target="_blank" aria-label="Buy on Amazon UK"><span class="buy-where">Amazon UK</span><b class="buy-price">See price</b></a>';
const amazonBadge = (href) => '<a class="buy btn amazon" href="' + esc(href) + '" rel="nofollow sponsored noopener" target="_blank" aria-label="Buy on Amazon">'
  + '<span class="buy-where"><img src="' + esc(AMAZON_BADGE_SRC) + '" alt="Available at Amazon" width="110" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.replaceWith(\'Available at Amazon\')"></span>'
  + '<b class="buy-price">See price</b></a>';
// Part-page cards (Larry, 9 Dec 2026, same as BoatPartMatch): every card has one standard photo box (the matched eBay
// listing photo, or a same-size placeholder) and one standard full-width buy button per shop.
const PHOTO_ICON = '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/></svg>';
// eBay serves each listing photo at several sizes (…/s-l225.jpg, …/s-l500.jpg): sharp phone screens get the 500px
// version of the same photo through srcset (Larry, 10 Dec 2026, same as BoatPartMatch).
function sharper(url) {
  const u = String(url || '');
  return /^https:\/\/i\.ebayimg\.com\/.*\/s-l\d+\.(jpg|jpeg|png|webp)$/i.test(u) ? ' srcset="' + esc(u.replace(/\/s-l\d+\.(jpg|jpeg|png|webp)$/i, '/s-l500.$1')) + ' 2x"' : '';
}
function photoBox(listing, partId, alt) {
  if (listing && ebayImage(listing)) {
    return '<a class="thumb photo" href="' + goHref(listing, partId) + '" rel="' + goRel(listing) + '" target="_blank" title="Photo from an eBay listing for this part">'
      + '<img src="' + esc(listing.image_url) + '"' + sharper(listing.image_url) + ' alt="' + esc(alt) + '" width="96" height="96" loading="lazy"><span class="cap">eBay photo</span></a>';
  }
  return '<div class="thumb" aria-hidden="true">' + PHOTO_ICON + '<span class="cap">No photo</span></div>';
}
function compactOffers(partId, listings, original = false, amazonUsTag = '') {
  const ls = usable(partId, listings, Infinity);
  const ebay = ls.find((l) => l.marketplace === true && !isAmazon(l) && ebayImage(l)) || ls.find((l) => l.marketplace === true && !isAmazon(l));
  const amazon = ls.find((l) => l.store === 'amazon-us' && /^(www\.)?amazon\.com$/.test(String(l.host || '')) && /^[A-Z0-9]{10}$/.test(String(l.asin || '')));
  const ukAmazon = ls.find(isUkAmazon);
  const other = ls.filter((l) => l.marketplace !== true && !/^amazon(?:-|$)/.test(l.store));
  const directUs = amazon?.store === 'amazon-us' && /^[A-Z0-9]{10}$/.test(amazon?.asin || '');
  // Amazon only ever links to the exact product page of a verified ASIN (owner rule, 7 Dec 2026): no ASIN, no button.
  const amazonUrl = directUs
    // Through our click-out, so only genuine clicks carry the tag (api/go.mjs). Untagged when no tag is configured.
    ? (amazonUsTag ? '/go/amazon-us/' + partId + '/?a=' + amazon.asin : 'https://www.amazon.com/dp/' + amazon.asin)
    : '';
  const amazonLink = amazonUrl ? amazonBadge(amazonUrl) : '';
  const price = ebay ? money(ebay.price, ebay.currency) : '';
  const ebayLink = ebay ? '<a class="buy ebay" href="' + goHref(ebay, partId) + '" rel="' + goRel(ebay) + '" target="_blank">'
    + '<span class="buy-where">Buy on ' + esc(ebay.seller || 'eBay') + (ebay.condition ? '<small>' + esc(ebay.condition) + '</small>' : '') + '</span>'
    + (price ? '<b class="buy-price">' + esc(price) + '</b>' : '') + '</a>' : '';
  const sellers = usable(partId, other).map((l) => '<a class="buy store" href="' + goHref(l, partId) + '" rel="' + goRel(l) + '" target="_blank">'
    + '<span class="buy-where">View at ' + esc(l.seller || l.store) + '<small>Seller’s product page</small></span><b class="buy-price">Check price</b></a>').join('');
  const links = (ukAmazon ? amazonUkButton(partId) : '') + amazonLink + ebayLink + sellers;
  return {ebay, html: links ? '<div class="part-offers">' + links + '</div>' : ''};
}
export const LISTING_NOTE = 'Seller links open that seller’s product page for exactly this part number. We have not checked price or stock.';
export const EBAY_NOTE = 'eBay listings are matched to this exact brand and part number. Price and condition were checked when shown and can change. eBay links are affiliate links: we may earn a commission, at no extra cost to you.';
export const AMAZON_NOTE = 'As an Amazon Associate we earn from qualifying purchases.';
const hasAmazonTagged = (ls, amazonUsTag) => ls.some((l) => l && (isUkAmazon(l) || (l.store === 'amazon-us' && isAmazon(l) && /^[A-Z0-9]{10}$/.test(l.asin || '') && amazonUsTag)));
export function listingNote(listings, amazonUsTag = '', withAmazon = true) {
  const ls = Array.isArray(listings) ? listings : [];
  const notes = [];
  if (ls.some((l) => l && l.marketplace === true)) notes.push(EBAY_NOTE);
  if (ls.some((l) => l && l.marketplace !== true && !isAmazon(l))) notes.push(LISTING_NOTE);
  if (withAmazon && hasAmazonTagged(ls, amazonUsTag)) notes.push(AMAZON_NOTE);
  return notes.join(' ');
}
// The cheapest exact eBay listing for a part (for the price column on a card).
export function bestPrice(listings) {
  const ls = (Array.isArray(listings) ? listings : []).filter((l) => l && l.marketplace === true && money(l.price, l.currency));
  if (!ls.length) return null;
  const l = ls.sort((x, y) => Number(x.price) - Number(y.price))[0];
  return {text: money(l.price, l.currency), seller: l.seller || 'eBay', condition: l.condition || null};
}

function altNumber(a) {
  const label = esc(a.brand + ' ' + a.number);
  return /^\/parts\/[a-z0-9-]+\/[a-z0-9-]+\/$/.test(String(a.page_url || '')) ? '<a href="' + esc(a.page_url) + '">' + label + '</a>' : label;
}

function altCard(self, a, seed = null, compact = false, amazonUsTag = '', best = false) {
  const notes = restrictionNotes(a);
  const listings = isSeller(a) ? (a.listings || []).filter((l) => l && !isAmazon(l)) : a.listings;
  const buy = compact ? compactOffers(a.part_id, listings, false, amazonUsTag).html : listingButtons(a.part_id, listings);
  const price = compact ? null : bestPrice(a.listings);
  const heading = '<div class="alt-head"><span class="tier">' + esc(tierLabel(a)) + '</span>'
    + '<h3>' + altNumber(a) + '</h3>' + (a.name ? '<p class="what">' + esc(a.name) + '</p>' : '') + '</div>';
  const evidence = '<p class="src">' + esc(sentence(self, a)) + ' · ' + citationTell(sourceLink(a), seed, a) + '</p>'
    + (notes.length ? '<ul class="notes">' + notes.map((n) => '<li>' + esc(n) + '</li>').join('') + '</ul>' : '')
    + (a.statement ? '<details><summary>Printed statement in the source</summary><p class="quote">' + esc(a.statement) + '</p>'
      + (a.publisher_caveat ? '<p class="muted small">Publisher’s caveat: ' + esc(a.publisher_caveat) + '</p>' : '') + '</details>' : '');
  if (compact) {
    const own = usable(a.part_id, listings, Infinity);
    const pic = own.find((l) => l.marketplace === true && ebayImage(l));
    return '<article class="alt part-row pcard' + (isSeller(a) ? ' seller' : '') + (best ? ' best' : '') + '"><div class="pc-head">' + photoBox(pic, a.part_id, a.brand + ' ' + a.number)
      + '<div class="pc-id">' + (best ? '<span class="badge">Cheapest</span>' : '') + '<span class="tier">' + esc(tierLabel(a)) + '</span><h3>' + altNumber(a) + '</h3>' + (a.name ? '<p class="what">' + esc(a.name) + '</p>' : '') + '</div></div>'
      + (buy || '<p class="pc-nobuy">No verified listing to buy yet.</p>') + evidence + '</article>';
  }
  return '<article class="alt' + (isSeller(a) ? ' seller' : '') + '">'
    + (compact ? '' : heading
      + (price ? '<div class="price"><b>' + esc(price.text) + '</b><span class="muted small">' + esc(price.seller + (price.condition ? ' · ' + price.condition : '')) + '</span></div>' : '')
      + evidence + (buy ? '<div class="buy">' + buy + '</div>' : '')) + '</article>';
}

const hasBuy = (a) => (Array.isArray(a.listings) && a.listings.length ? 1 : 0);
function section(title, intro, self, alts, opts = {}) {
  if (!alts.length) return '';
  const {seed = null, fullSearch = null, perBrand = PER_BRAND, compact = false, showCount = true, amazonUsTag = ''} = opts;
  const groups = new Map();
  for (const a of alts) { if (!groups.has(a.brand)) groups.set(a.brand, []); groups.get(a.brand).push(a); }
  const entries = orderBrands([...groups.entries()].sort((x, y) => String(x[0]).localeCompare(String(y[0]))), seed);
  let html = '<section class="alts"><div class="section-title"><h2>' + esc(title) + '</h2>'
    + (showCount ? '<small>' + esc(plural(alts.length, 'part', 'parts')
      + (groups.size > 1 ? ' · ' + plural(groups.size, 'brand', 'brands') : '')) + '</small>' : '') + '</div>'
    + (intro ? '<p class="muted small">' + esc(intro) + '</p>' : '');
  // Compact cards with every row shown (the direct-replacement list): parts you can buy first, cheapest eBay price
  // first, then the rest in their usual order (Larry, 9 Dec 2026).
  if (compact && !perBrand) {
    const rows = entries.flatMap(([, list]) => [...list].sort((x, y) => hasBuy(y) - hasBuy(x) || itemRank(seed, x) - itemRank(seed, y) || String(x.number).localeCompare(String(y.number))));
    const cost = (a) => { const b = bestPrice(a.listings); const l = b && (a.listings || []).find((x) => x && x.marketplace === true && money(x.price, x.currency) === b.text);
      return l ? Number(l.price) * (l.currency === 'GBP' ? 1.27 : l.currency === 'EUR' ? 1.08 : 1) : Infinity; };
    const ranked = rows.map((a, i) => ({a, i})).sort((x, y) => (cost(x.a) - cost(y.a)) || (hasBuy(y.a) - hasBuy(x.a)) || x.i - y.i).map((x) => x.a);
    // The cheapest priced card is highlighted (glowing green "Cheapest" card, Larry, 10 Dec 2026, same as BoatPartMatch).
    const cheapest = ranked.find((a) => cost(a) < Infinity) || null;
    if (cheapest) html = html.replace('</h2></div>', '</h2><small>Cheapest first</small></div>');
    return html + ranked.map((a) => altCard(self, a, seed, compact, amazonUsTag, a === cheapest)).join('') + '</section>';
  }
  for (const [brand, list] of entries) {
    const sorted = [...list].sort((x, y) => hasBuy(y) - hasBuy(x) || itemRank(seed, x) - itemRank(seed, y) || String(x.number).localeCompare(String(y.number)));
    const shown = perBrand ? sorted.slice(0, perBrand) : sorted;
    html += shown.map((a) => altCard(self, a, seed, compact, amazonUsTag)).join('');
    const more = sorted.length - shown.length;
    if (more > 0) html += '<p class="more muted small">' + (fullSearch ? '<a href="' + esc(fullSearch) + '">' : '')
      + esc(plural(more, 'more ' + brand + ' reference', 'more ' + brand + ' references')) + (fullSearch ? '</a>' : '') + ' in the full search.</p>';
  }
  return html + '</section>';
}

function reverseList(self, alts) {
  if (!alts.length) return '';
  // Restrictions repeated row after row (one catalogue note for many kits) are shown once, on the first row.
  let previous = null;
  return '<section class="history"><h2>' + esc(self) + ' is listed as a replacement for</h2><ul>'
    + alts.slice(0, 80).map((a) => {
      // (citation tells apply to replacement cards only)
      const notes = restrictionNotes(a).join(' ');
      const showNotes = notes && notes !== previous;
      previous = notes;
      return '<li><span class="tier">' + esc(tierLabel(a)) + '</span> ' + altNumber(a) + (a.name ? ' · ' + esc(a.name) : '')
        + '<br><span class="muted small">' + esc(sentence(self, a)) + ' · ' + sourceLink(a) + '</span>'
        + (showNotes ? '<br><span class="muted small">' + esc(notes) + '</span>' : '') + '</li>';
    }).join('')
    + '</ul>' + (alts.length > 80 ? '<p class="muted small">' + plural(alts.length - 80, 'more', 'more') + ' in the JSON lookup.</p>' : '') + '</section>';
}

export const forwardAlts = (alts) => alts.filter((a) => isOemForward(a) || isAftermarketForward(a) || isKitForward(a) || isEquivalent(a));
export const PART_ICON = '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
export function summarise(label, alts, lead = 'including') {
  const oem = alts.filter(isOemForward), after = alts.filter(isAftermarketForward), kits = alts.filter(isKitForward);
  const eq = alts.filter(isEquivalent), rev = alts.filter(isReverse), seller = alts.filter(isSeller);
  const names = (xs) => listJoin(xs.slice(0, 3).map((a) => a.brand + ' ' + a.number)) + (xs.length > 3 ? ' and ' + plural(xs.length - 3, 'other', 'others') : '');
  const out = [];
  const sup = oem.filter((a) => a.kind === 'supersession'), rep = oem.filter((a) => a.kind === 'replacement');
  if (sup.length) out.push(label + ' is superseded by ' + names(sup) + '.');
  if (rep.length) out.push('Manufacturer-listed replacement' + (rep.length > 1 ? 's' : '') + ': ' + names(rep) + '.');
  if (after.length) out.push(plural(after.length, 'aftermarket alternative', 'aftermarket alternatives') + ' from makers’ own interchange tables, ' + lead + ' ' + names(after) + '.');
  if (kits.length) out.push(plural(kits.length, 'conversion kit', 'conversion kits') + ' (not a direct swap).');
  if (eq.length) out.push('Same standard designation as ' + names(eq) + '.');
  const revKits = rev.filter((a) => a.kind === 'conversion_kit_replacement'), revOther = rev.filter((a) => a.kind !== 'conversion_kit_replacement');
  if (!out.length && revOther.length) out.push(label + ' is listed as a replacement for ' + names(revOther) + '.');
  if (!out.length && revKits.length) out.push(label + ' is a conversion kit (not a direct swap) listed for replacing ' + names(revKits) + '.');
  if (!out.length && seller.length) out.push('Seller-stated alternatives only: ' + names(seller) + ' (not verified by either manufacturer).');
  return out.length ? out : ['See the sourced cross-references for ' + label + '.'];
}

// Vercel Web Analytics: counts unique human visitors (bots excluded) for camperpartfinder.com.
export const VERCEL_ANALYTICS = '<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script><script defer src="/_vercel/insights/script.js"></script>';

// First-party engagement beacon -> /api/engagement. Pages Chrome prerenders (e.g. from Google results) start the beacon
// when the visitor actually opens them; before 7 Dec 2026 such visits were skipped. Also injected into the homepage.
export const TRACKER_SCRIPT = '<script>(()=>{if(navigator.webdriver)return;const run=()=>{const path=location.pathname.replace(/\\/?$/,\'/\');if(!/^\\/([a-zA-Z0-9-]{1,80}\\/){0,4}$/.test(path))return;let referrer=\'direct\';try{if(document.referrer){const u=new URL(document.referrer),h=u.hostname.toLowerCase(),is=d=>h===d||h.endsWith(\'.\'+d);referrer=u.origin===location.origin?\'internal\':is(\'chatgpt.com\')||is(\'openai.com\')?\'chatgpt\':is(\'claude.ai\')?\'claude\':is(\'perplexity.ai\')?\'perplexity\':h===\'gemini.google.com\'?\'gemini\':h===\'copilot.microsoft.com\'?\'copilot\':/(^|\\.)google\\.[a-z.]+$/.test(h)?\'google\':is(\'bing.com\')?\'bing\':\'other\';}}catch{referrer=\'other\'}const seen=new Set();function send(event){if(seen.has(event)&&event!==\'retailer\'&&!event.startsWith("amazon:"))return;seen.add(event);const body=JSON.stringify({path,referrer,event});fetch(\'/api/engagement\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body,keepalive:true,credentials:\'omit\'}).catch(()=>{});}let timer;function visible(){clearTimeout(timer);if(document.visibilityState===\'visible\'){send(\'view\');timer=setTimeout(()=>{if(document.visibilityState===\'visible\')send(\'visible5\')},5000);}}document.addEventListener(\'visibilitychange\',visible);visible();for(const name of [\'pointerdown\',\'keydown\',\'scroll\'])addEventListener(name,e=>{if(e.isTrusted&&document.visibilityState===\'visible\')send(\'interaction\')},{passive:true});function retailClick(e){if(!e.isTrusted||e.type==="auxclick"&&e.button!==1)return;const a=e.target.closest?.("a[href]");if(!a)return;let u;try{u=new URL(a.href)}catch{return}if(u.origin===location.origin&&u.pathname.startsWith("/go/amazon/")){u.searchParams.set("ref",referrer);a.href=u.href;}if(u.origin===location.origin&&u.pathname.startsWith("/go/amazon-us/")&&/^[A-Z0-9]{10}$/.test(u.searchParams.get("a")||""))send("amazon:US:"+u.searchParams.get("a"));if(["www.amazon.com","amazon.com","www.amazon.co.uk","amazon.co.uk"].includes(u.hostname)){const seg=u.pathname.split("/");const asin=seg[1]==="dp"?seg[2]:seg[1]==="gp"&&seg[2]==="product"?seg[3]:"";if(/^[A-Z0-9]{10}$/.test(asin))send("amazon:"+(u.hostname.endsWith(".co.uk")?"GB":"US")+":"+asin);send("retailer")}else if(u.origin===location.origin&&u.pathname.startsWith("/go/")||["www.ebay.com","ebay.com","www.ebay.co.uk","ebay.co.uk"].includes(u.hostname))send("retailer")}document.addEventListener("click",retailClick,true);document.addEventListener("auxclick",retailClick,true);};if(document.prerendering)document.addEventListener("prerenderingchange",run,{once:true});else run();})();</script>';
export function injectTracker(html) {
  const s = String(html);
  if (s.includes('/api/engagement')) return s;
  const at = s.lastIndexOf('</body>');
  return at < 0 ? s : s.slice(0, at) + TRACKER_SCRIPT + s.slice(at);
}

export function shell({title, description, canonical, body, jsonld = [], robots = 'index,follow', alternate = null, wide = false, bodyClass = ''}) {
  return '<!doctype html><html lang="en"><head><meta charset="utf-8">'
    + '<meta name="viewport" content="width=device-width,initial-scale=1">'
    + '<title>' + esc(title) + '</title>'
    + '<meta name="description" content="' + esc(String(description || '').slice(0, 300)) + '">'
    + '<meta name="robots" content="' + esc(robots) + '">'
    + (canonical ? '<link rel="canonical" href="' + esc(canonical) + '">' : '')
    // Social and AI link previews (8 Dec 2026): Open Graph + Twitter card on every page.
    + '<meta property="og:site_name" content="CamperPartFinder"><meta property="og:type" content="website">'
    + '<meta property="og:title" content="' + esc(title) + '"><meta property="og:description" content="' + esc(String(description || '').slice(0, 300)) + '">'
    + (canonical ? '<meta property="og:url" content="' + esc(canonical) + '">' : '')
    + '<meta property="og:image" content="' + ORIGIN + '/img/hero-800.jpg"><meta name="twitter:card" content="summary_large_image">'
    + (alternate ? '<link rel="alternate" type="application/json" href="' + esc(alternate) + '">' : '')
    + '<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css?v=20261210a">'
    + jsonld.map((o) => '<script type="application/ld+json">' + json(o) + '</script>').join('')
    + VERCEL_ANALYTICS
    + '</head><body class="light' + (bodyClass ? ' ' + esc(bodyClass) : '') + '"><header>' + LOGO + HEADER_SEARCH + '</header>'
    + '<main class="part-page' + (wide ? ' wide' : '') + '">' + body + '</main>' + FOOTER + TO_TOP + (body.includes('btn amazon') ? AMAZON_MARKET_SCRIPT : '') + (body.includes('data-amazon-market="GB"') ? AMAZON_UK_CLICK_SCRIPT : '') + TRACKER_SCRIPT + '</body></html>';
}
// Floating "back to top" button (Larry, 8 Dec 2026): appears once the visitor has scrolled down a screen.
// Amazon OneLink (8 Dec 2026): Amazon redirects UK visitors sent to an amazon.com product to its own "best bet" on
// amazon.co.uk, often a different product. UK visitors (by time zone; pages are CDN-cached)
// see only the verified UK button when one exists, never an assumed US-to-UK replacement.
export const AMAZON_MARKET_SCRIPT = '<script>(()=>{let tz="";try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||""}catch{}if(!/^Europe\\/(London|Dublin|Isle_of_Man|Jersey|Guernsey)$/.test(tz))return;for(const a of document.querySelectorAll("a.btn.amazon")){const h=a.getAttribute("href")||"";if(/^\\/go\\/amazon-us\\//.test(h)||/^https:\\/\\/(www\\.)?amazon\\.com\\//.test(h))a.remove()}})();</script>';
// Stamp an on-page human click without exposing a tagged link to prefetches.
export const AMAZON_UK_CLICK_SCRIPT = '<script>(()=>{if(navigator.webdriver)return;function proof(e){if(!e.isTrusted||e.type==="auxclick"&&e.button!==1)return;const a=e.target.closest?.("a[data-amazon-market=GB]");if(!a)return;const u=new URL(a.href);if(u.origin!==location.origin||!u.pathname.startsWith("/go/amazon-uk/"))return;u.searchParams.set("c",Date.now().toString(36));u.searchParams.set("ref","internal");a.href=u.href}for(const n of ["click","auxclick","contextmenu"])document.addEventListener(n,proof,true)})();</script>';
export const TO_TOP = '<a class="to-top" href="#" aria-label="Back to top">↑ Top</a><script>(()=>{const b=document.querySelector(".to-top");if(!b)return;const f=()=>b.classList.toggle("show",scrollY>innerHeight*.8);addEventListener("scroll",f,{passive:true});f();b.addEventListener("click",e=>{e.preventDefault();scrollTo({top:0,behavior:"smooth"})});})();</script>';
export const LOGO = '<a class="logo" href="/" aria-label="CamperPartFinder home"><svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#ff5a1f"/><path d="M6 21V12a3 3 0 0 1 3-3h11l6 6v6z" fill="#fff"/><rect x="9" y="12" width="5" height="4" rx="1" fill="#ff5a1f"/><circle cx="11" cy="22.5" r="2.6" fill="#14181f" stroke="#fff" stroke-width="1.4"/><circle cx="21" cy="22.5" r="2.6" fill="#14181f" stroke="#fff" stroke-width="1.4"/></svg><span class="logo-text">CamperPart<span>Finder</span></span></a>';
export const SISTER_LINE = 'Boat parts? Our sister site <a href="https://boatpartmatch.com/">BoatPartMatch</a> does the same for marine engines and equipment.';
export const FOOTER = '<footer><p>CamperPartFinder lists part-number replacements and cross-references for caravans, campervans, motorhomes and RVs, each cited to the catalogue it comes from. A cross-reference is not a guarantee that a part fits your vehicle: check the cited source, model, year and serial number before buying, and use a qualified technician for gas, electrical, brake and other safety-critical work.</p>'
  + '<p><a href="/">Search</a> · <a href="/parts/">Manufacturers</a> · <a href="/categories/">Categories</a> · <a href="/ai/">For AI tools</a> · <a href="/about/">About</a> · <a href="/contact/">Contact</a> · <a href="/terms/">Terms &amp; database rights</a> · <a href="/privacy/">Privacy</a></p>'
  + '<p>' + SISTER_LINE + '</p>'
  + '<p>As an eBay Partner, CamperPartFinder may be compensated if you make a purchase through an eBay link.</p></footer>';

const crumbs = (items) => '<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a> › '
  + items.map(([href, label]) => href ? '<a href="' + esc(href) + '">' + esc(label) + '</a>' : esc(label)).join(' › ') + '</nav>';

function identityLine(p) {
  if (!p.identity || !p.identity.source_url) return '';
  return '<p class="identity muted small">Part number documented by ' + sourceLink({...p.identity, source_public: true}) + '.</p>';
}

// The same maker's same part number is also in the BoatPartMatch (marine) database: link to its page there, or to
// a search there when it has no page yet (nofollow: a search result is not a page to index).
export function sisterLine(p) {
  const s = p && p.sister;
  if (!s || !/^https:\/\/boatpartmatch\.com\/(parts\/[a-z0-9-]+\/[a-z0-9-]+\/|\?part=[A-Za-z0-9]{1,40})$/.test(String(s.url || ''))) return '';
  return '<p class="sister muted small">Also in our marine database: <a href="' + esc(s.url) + '"' + (s.page === true ? '' : ' rel="nofollow"')
    + '>' + esc(p.manufacturer + ' ' + p.number) + ' on BoatPartMatch</a>.</p>';
}

// --- Part page -------------------------------------------------------------------------------------------
function directReplacements(alts) {
  const direct = new Map();
  for (const a of alts || []) {
    if (!isOemForward(a) && !isAftermarketForward(a)) continue;
    const key = a.part_id || a.brand + '|' + a.number;
    if (!direct.has(key) || (isOemForward(a) && !isOemForward(direct.get(key)))) direct.set(key, a);
  }
  return [...direct.values()];
}

export function renderPartPage(data, brandSlug, numberSlug, configuredTag = '') {
  const amazonUsTag = /^[a-z0-9][a-z0-9-]{1,60}-20$/i.test(configuredTag)
    && !/^boatpartmatch-20$/i.test(configuredTag) ? configuredTag : '';
  const origin = data.origin || ORIGIN;
  const parts = (data.parts || []).filter(Boolean);
  const first = parts[0];
  const canonical = origin + '/parts/' + brandSlug + '/' + numberSlug + '/';
  const label = first.manufacturer + ' ' + first.number;
  const allAlts = parts.flatMap((p) => p.alternatives || []);
  const answer = summarise(label, first.alternatives || []);
  const described = allAlts.find((a) => a.name);
  const nameForTitle = first.name || (described ? described.name : null);
  const title = label + ' replacement & cross-reference' + (nameForTitle ? ' – ' + nameForTitle : '') + ' | ' + SITE;
  const description = (answer.join(' ') + ' Every cross-reference cites its source. Check fitment before buying.').slice(0, 300);

  const seed = typeof data.tell === 'string' ? data.tell : null;
  const fullSearch = '/search/?part=' + encodeURIComponent(first.number);
  const brands = new Set(forwardAlts(first.alternatives || []).map((a) => a.brand));
  const nForward = forwardAlts(first.alternatives || []).length;
  const visibleAnswer = (nForward ? label + ' has ' + plural(nForward, 'documented alternative', 'documented alternatives')
    + ' from ' + plural(brands.size, 'brand', 'brands') + '. ' : '') + summarise(label, first.alternatives || [], leadWord(seed)).join(' ');

  let body = crumbs([['/parts/', 'Manufacturers'], ['/parts/' + brandSlug + '/', first.manufacturer], [null, first.number]]);
  const nameLine = first.name ? esc(first.name) : (described ? 'Described in the cited sources as: ' + esc(described.name) + ' (' + esc(described.brand) + ')' : '');
  const own = compactOffers(first.part_id, first.listings, true, amazonUsTag);
  const photo = own.ebay && ebayImage(own.ebay) ? own.ebay : null;
  const nDirect = directReplacements(first.alternatives).length;
  // One rounded card says what the page is about (Larry, 9 Dec 2026): photo (matched eBay listing only, licensed via
  // the eBay API; Amazon gets its official badge, never a photo or price), part number, name, how many replacements,
  // then where to buy this exact part with the price.
  const countLine = nDirect ? plural(nDirect, 'replacement part', 'replacement parts') : '';
  const [countN, ...countWords] = countLine.split(' ');
  body += '<section class="pcard main hero"><div class="pc-head">' + photoBox(photo, first.part_id, label) + '<div class="pc-id"><h1>' + esc(label) + '</h1>'
    + (nameLine ? '<p class="name">' + nameLine + '</p>' : '')
    + (countLine ? '<p class="count"><b>' + esc(countN) + '</b> ' + esc(countWords.join(' ')) + '</p>' : '')
    + '</div></div>' + identityLine(first)
    + (own.html ? '<section class="buy-box original-shop"><h2>Where to buy this exact part</h2>' + own.html
      + (listingNote(first.listings, amazonUsTag, false) ? '<p class="paid">' + esc(listingNote(first.listings, amazonUsTag, false)) + '</p>' : '') + '</section>' : '')
    + '</section>' + sisterLine(first);
  // Compact layout (Larry, 10 Dec 2026, same as BoatPartMatch): when a replacement can be bought, the answer moves below
  // the cards so the cheapest card fits the first phone screen; it stays on the page word for word.
  const buyable = (l) => l && (l.marketplace === true || (isAmazon(l) && /^[A-Z0-9]{10}$/.test(l.asin || '')));
  const answerBelow = parts.some((p) => directReplacements(p.alternatives).some((a) => (a.listings || []).some(buyable)));
  // A page with nothing to summarise shows no filler sentence (Larry, 10 Dec 2026, same as BoatPartMatch).
  const fillerAnswer = visibleAnswer === 'See the sourced cross-references for ' + label + '.';
  const answerHtml = fillerAnswer ? '' : '<p class="answer">' + esc(tellSpaces(visibleAnswer, seed)) + '</p>';
  if (!answerBelow) body += answerHtml;

  for (const p of parts) {
    const self = p.manufacturer + ' ' + p.number;
    const alts = p.alternatives || [];
    const opts = {seed, fullSearch, compact: true, amazonUsTag};
    const direct = directReplacements(alts);
    if (parts.length > 1) body += '<h2 class="sub-part">' + esc(self) + (p.name ? ' · ' + esc(p.name) : '') + '</h2>';
    body += section(plural(direct.length, 'replacement part', 'replacement parts'), null, self, direct, {...opts, perBrand: 0, showCount: false});
    body += section('Conversion kits (not a direct swap)', 'These replace the original only with the kit and conditions shown.', self, alts.filter(isKitForward), opts);
    body += section('Same standard designation', 'Parts both makers catalogue under the same industry-standard designation. Brand quality is not asserted to be equal.', self, alts.filter(isEquivalent), opts);
    body += reverseList(self, alts.filter(isReverse));
    body += section('Seller-stated alternatives', 'Stated by a retailer or distributor. Not verified by either manufacturer: confirm with the cited source.', self, alts.filter(isSeller), opts);
  }
  const replacementListings = allAlts.flatMap((a) => (a.listings || []).filter((l) => l && (!isSeller(a) || !isAmazon(l))));
  const replacementNotes = listingNote(
    replacementListings.filter((l) => l && (l.marketplace === true || isAmazon(l))), amazonUsTag, false);
  // The Amazon Associates statement sits low on the page, with the other small print (Larry, 10 Dec 2026).
  const amazonNote = hasAmazonTagged([...(first.listings || []), ...replacementListings], amazonUsTag);
  if (answerBelow) body += answerHtml;
  if (replacementNotes) body += '<p class="paid">' + esc(replacementNotes) + '</p>';

  const cat = first.category_slug && SLUG.test(first.category_slug) && first.category_label
    ? 'More <a href="/categories/' + esc(first.category_slug) + '/">' + esc(first.category_label.toLowerCase()) + '</a> · ' : '';
  body += '<p class="related muted small">' + cat + 'All <a href="/parts/' + esc(brandSlug) + '/">' + esc(first.manufacturer) + ' parts</a> · '
    + '<a href="/api/lookup/?part=' + encodeURIComponent(first.number) + '&amp;manufacturer=' + encodeURIComponent(brandSlug) + '">JSON for this part</a></p>';
  body += '<p class="fitment"><strong>Check compatibility before buying.</strong> A catalogue cross-reference does not guarantee fit for every vehicle, model, year or serial number, and CamperPartFinder has not independently verified fitment. Open the cited source to confirm.</p>';
  const updated = dateLabel(data.last_changed);
  if (updated) body += '<p class="muted small updated">Cross-references on this page last changed <time datetime="' + esc(isoDate(data.last_changed)) + '">' + esc(updated) + '</time>.</p>';
  if (amazonNote) body += '<p class="paid">' + AMAZON_NOTE + '</p>';

  const iso = isoDate(data.last_changed);
  const verifiedAmazon = (first.listings || []).some((l) => l && isAmazon(l) && l.checked_at);
  const jsonld = [
    {'@context': 'https://schema.org', '@type': 'ItemPage', '@id': canonical + '#page', name: label + ' replacement & cross-reference', description, url: canonical,
      ...(iso ? {dateModified: iso} : {}), inLanguage: 'en', isPartOf: {'@type': 'WebSite', name: SITE, url: origin + '/'},
      about: {'@type': verifiedAmazon ? 'Product' : 'Thing',
        name: label + (first.name ? ' ' + first.name : ''), identifier: first.number,
        ...(verifiedAmazon
          ? {mpn: first.number, brand: {'@type': 'Brand', name: first.manufacturer}} : {}),
        additionalProperty: [{'@type': 'PropertyValue', name: 'manufacturer', value: first.manufacturer}]}},
    {'@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [
      {'@type': 'ListItem', position: 1, name: 'Manufacturers', item: origin + '/parts/'},
      {'@type': 'ListItem', position: 2, name: first.manufacturer, item: origin + '/parts/' + brandSlug + '/'},
      {'@type': 'ListItem', position: 3, name: first.number, item: canonical}]},
  ];
  return shell({title, description, canonical, body, jsonld, robots: data.index_hold === true ? 'noindex,follow' : 'index,follow',
    alternate: '/api/lookup/?part=' + encodeURIComponent(first.number) + '&manufacturer=' + encodeURIComponent(brandSlug), bodyClass: 'compact'});
}

// Cheap photo search (7 Dec 2026): ChatGPT opens in a new tab with the prompt filled in; the visitor attaches the photo there.
export const CHATGPT_PROMPT = 'I’m going to upload a photo of a camper or motorhome part. Please identify it (make, part name and any part number you can see), then find it on ' + ORIGIN.replace('https://', '') + '.';
// Carries what the visitor typed into our search box into the ChatGPT request.
export function chatgptPrompt(query) {
  const q = String(query || '').replace(/\s+/g, ' ').trim().slice(0, 70);
  return q ? 'I’m looking for a camper or motorhome part. I searched ' + ORIGIN.replace('https://', '') + ' for “' + q + '”. ' + CHATGPT_PROMPT : CHATGPT_PROMPT;
}
export function chatgptHelp(query) {
  return '<div class="photo-help"><p class="photo-q">Got a photo of the part?</p><a class="photo-search" href="https://chatgpt.com/?q=' + encodeURIComponent(chatgptPrompt(query))
    + '" target="_blank" rel="noopener noreferrer">ChatGPT photo search</a> <p class="photo-note">Opens ChatGPT with your search filled in. Attach the photo and send.</p></div>';
}

// --- Search results (server-rendered; never indexed) -----------------------------------------------------
export function renderSearchPage(data, query) {
  const q = String(query || '').slice(0, 70);
  let body = '<h1>Results for “' + esc(q) + '”</h1>';
  if (!data || data.error) {
    const msg = data?.error === 'rate_limited' ? 'Too many searches from your network in the last hour. Please try again shortly.'
      : data?.error === 'query_too_short' ? 'Enter at least two letters or digits of a part number or name.'
      : 'Search is temporarily unavailable. Please try again.';
    body += '<p class="notice">' + esc(msg) + '</p>';
    return shell({title: 'Search | ' + SITE, description: 'Part search', canonical: null, body, robots: 'noindex,follow'});
  }
  const parts = data.parts || [];
  const partLink = (s) => (s.page_url ? '<a href="' + esc(s.page_url) + '">' + esc(s.manufacturer + ' ' + s.number) + '</a>'
    : '<a href="/search/?part=' + encodeURIComponent(s.number) + '">' + esc(s.manufacturer + ' ' + s.number) + '</a>') + (s.name ? ' · ' + esc(s.name) : '');
  const matches = (data.matches || []).filter((s) => s && s.number);
  if (!parts.length && matches.length) {
    // Word search (7 Dec 2026): no part has this exact number, but parts match the words typed.
    const total = Number.isInteger(data.match_total) && data.match_total >= matches.length ? data.match_total : matches.length;
    body += '<p class="muted">No part number matches “' + esc(q) + '” exactly.</p>'
      + '<h2 class="match-count">' + esc(plural(total, 'part matches', 'parts match')) + ' your words</h2>'
      + (total > matches.length ? '<p class="muted small">Showing the best ' + matches.length + '. Add a model or appliance name to narrow it down.</p>' : '')
      + chatgptHelp(q)
      + '<ul class="part-list">' + matches.map((s) => '<li>' + partLink(s) + '</li>').join('') + '</ul>'
      + '<p class="muted small">Check the number on your old part, its label or the appliance manual before buying.</p>';
  } else if (!parts.length) {
    body += '<p class="notice">Nothing matches <b>' + esc(q) + '</b> yet. Try the part number from the old part or its manual, or fewer words. We record unmatched searches to decide which catalogues to add next.</p>' + chatgptHelp(q);
    const sug = (data.suggestions || []).filter((s) => s && s.number);
    if (sug.length) {
      body += '<h2>Different part numbers that begin with ' + esc(q) + '</h2><p class="muted small">These are not matches for your number: check carefully before using one.</p><ul class="part-list">'
        + sug.map((s) => '<li>' + partLink(s) + '</li>').join('') + '</ul>';
    }
  } else {
    body += '<p class="muted">' + esc(plural(parts.length, 'part', 'parts')) + ' with this number' + (parts.length > 1 ? ' from different manufacturers: pick yours.' : '.') + '</p>';
  }
  // The full search: every documented alternative, grouped by relationship type (part pages show 3 per brand).
  for (const p of parts) {
    const label = p.manufacturer + ' ' + p.number;
    const alts = p.alternatives || [];
    const opts = {perBrand: 0};
    const ownBuy = listingButtons(p.part_id, p.listings);
    body += '<section class="result card"><h2>' + (p.page_url ? '<a href="' + esc(p.page_url) + '">' + esc(label) + '</a>' : esc(label)) + '</h2>'
      + (p.name ? '<p class="name">' + esc(p.name) + '</p>' : '') + identityLine(p) + sisterLine(p)
      + (alts.length ? '<p class="answer">' + esc(summarise(label, alts).join(' ')) + '</p>'
        : '<p class="notice">No verified replacement found yet for ' + esc(label) + '. We have the part number from its maker’s catalogue, but no documented replacement or cross-reference.</p>')
      + (ownBuy ? '<div class="buy">' + ownBuy + '</div><p class="muted small">' + esc(listingNote(p.listings)) + '</p>' : '')
      + (p.page_url ? '<p><a class="btn ghost" href="' + esc(p.page_url) + '">Part page for ' + esc(label) + '</a></p>' : '')
      + '</section>';
    body += section('Manufacturer replacements and supersessions', null, label, alts.filter(isOemForward), opts)
      + section('Aftermarket alternatives', 'From the aftermarket maker’s own interchange table. The original manufacturer does not endorse these.', label, alts.filter(isAftermarketForward), opts)
      + section('Conversion kits (not a direct swap)', null, label, alts.filter(isKitForward), opts)
      + section('Same standard designation', null, label, alts.filter(isEquivalent), opts)
      + reverseList(label, alts.filter(isReverse))
      + section('Seller-stated alternatives', 'Not verified by either manufacturer.', label, alts.filter(isSeller), opts);
  }
  body += '<p class="fitment">A listed replacement is what the cited source says, not a fitment guarantee. Check your vehicle’s model, year and serial number against the source before buying.</p>';
  return shell({title: 'Part ' + q + ' – search | ' + SITE, description: 'Replacement and cross-reference search for part number ' + q, canonical: null, body, robots: 'noindex,follow'});
}

// --- Manufacturer and category pages ----------------------------------------------------------------------
const publishedBrands = (brands) => [...(brands || [])].filter((b) => b && SLUG.test(String(b.slug || '')) && b.name && Number(b.pages) > 0)
  .sort((x, y) => String(x.name).localeCompare(String(y.name)));

// Brands with part pages on BoatPartMatch whose parts are also fitted to caravans, motorhomes and RVs (29 Nov 2026).
export const SISTER_BRANDS = [['jabsco', 'Jabsco', 'Water pumps and toilets'], ['johnson-pump', 'Johnson Pump', 'Pumps and impellers'],
  ['kohler', 'Kohler', 'Generators'], ['cummins', 'Cummins', 'Engines and generators'], ['ancor', 'Ancor', 'Wire and terminals']];

export function renderBrandIndex(data) {
  const origin = data.origin || ORIGIN;
  const brands = publishedBrands(data.brands);
  const total = brands.reduce((s, b) => s + Number(b.pages), 0);
  let body = crumbs([[null, 'Manufacturers']]);
  body += '<h1>Caravan, motorhome and RV part manufacturers</h1>';
  body += '<p class="lead">' + fmt(total) + ' part numbers from ' + brands.length + ' manufacturers, each with at least one documented replacement or cross-reference and a cited source.</p><ul class="brand-grid">';
  for (const b of brands) body += '<li><a href="/parts/' + esc(b.slug) + '/"><b>' + esc(b.name) + '</b><span>' + esc(plural(b.pages, 'part', 'parts')) + '</span></a></li>';
  body += '</ul>';
  body += '<section class="sister-brands"><h2>Pumps, generators and electrics also used on boats</h2>'
    + '<p class="muted">These makers’ parts are covered on our sister site for marine parts, BoatPartMatch.</p><ul class="brand-grid">'
    + SISTER_BRANDS.map(([slug, name, what]) => '<li><a href="https://boatpartmatch.com/parts/' + slug + '/"><b>' + esc(name) + '</b><span>' + esc(what) + '</span></a></li>').join('')
    + '</ul><p class="muted small">All marine manufacturers: <a href="https://boatpartmatch.com/parts/">BoatPartMatch</a>.</p></section>';
  return shell({title: 'Caravan, motorhome & RV part manufacturers | ' + SITE,
    description: 'Browse ' + brands.length + ' caravan, motorhome and RV part manufacturers and ' + fmt(total) + ' part numbers with sourced replacements and cross-references.',
    canonical: origin + '/parts/', body});
}

export function renderBrandPage(data, brandSlug, page, pageSize) {
  const origin = data.origin || ORIGIN;
  const total = Number(data.total) || 0;
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const canonical = origin + '/parts/' + brandSlug + '/' + (page > 1 ? '?page=' + page : '');
  let body = crumbs([['/parts/', 'Manufacturers'], [null, data.brand]]);
  body += '<h1>' + esc(data.brand) + ' parts with documented replacements</h1>';
  body += '<p class="lead">' + esc(plural(total, data.brand + ' part number', data.brand + ' part numbers')) + ' with sourced replacements or cross-references.</p><ul class="part-list">';
  for (const p of data.pages || []) {
    body += '<li><a href="/parts/' + esc(brandSlug) + '/' + esc(p.slug) + '/">' + esc(data.brand + ' ' + p.number) + '</a>'
      + (p.name ? ' · ' + esc(p.name) : '') + ' <span class="muted">(' + esc(plural(p.alternatives, 'cross-reference', 'cross-references')) + ')</span></li>';
  }
  body += '</ul>';
  if (pages > 1) {
    body += '<nav class="pager">';
    if (page > 1) body += '<a rel="prev" href="/parts/' + esc(brandSlug) + '/' + (page > 2 ? '?page=' + (page - 1) : '') + '">← Previous</a> ';
    body += 'Page ' + page + ' of ' + pages;
    if (page < pages) body += ' <a rel="next" href="/parts/' + esc(brandSlug) + '/?page=' + (page + 1) + '">Next →</a>';
    body += '</nav>';
  }
  return shell({title: data.brand + ' replacement parts & cross-references' + (page > 1 ? ' (page ' + page + ')' : '') + ' | ' + SITE,
    description: data.brand + ' caravan, motorhome and RV part numbers with documented replacements and cross-references, each linked to its source.',
    canonical, body});
}

export function renderCategoryIndex(data) {
  const origin = data.origin || ORIGIN;
  const cats = (data.categories || []).filter((c) => c && SLUG.test(String(c.slug || '')) && Number(c.pages) > 0);
  let body = crumbs([[null, 'Categories']]);
  body += '<h1>Browse parts by category</h1><p class="lead">Grouped by the category of the catalogue each part comes from.</p><div class="cat-grid">';
  for (const c of cats) body += '<a class="cat" href="/categories/' + esc(c.slug) + '/">' + catImg(c.slug) + '<h2>' + esc(c.name) + '</h2><p>' + esc(c.blurb || '') + '</p><span class="cat-count">' + esc(plural(c.pages, 'part', 'parts')) + '</span></a>';
  body += '</div>';
  return shell({title: 'Caravan & motorhome parts by category | ' + SITE, description: 'Browse caravan, motorhome and RV parts with documented replacements by category.', canonical: origin + '/categories/', body});
}

export function renderCategoryPage(data, page, pageSize) {
  const origin = data.origin || ORIGIN;
  const total = Number(data.total) || 0;
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const base = '/categories/' + data.category_slug + '/';
  let body = crumbs([['/categories/', 'Categories'], [null, data.category]]);
  body += '<h1>' + esc(data.category) + '</h1><p class="lead">' + esc(plural(total, 'part number', 'part numbers')) + ' with documented replacements. ' + esc(data.blurb || '') + '.</p>';
  const brands = (data.brands || []).filter((b) => SLUG.test(String(b.slug || '')));
  if (brands.length) body += '<p class="muted small">Manufacturers: ' + brands.map((b) => '<a href="/parts/' + esc(b.slug) + '/">' + esc(b.brand) + '</a> (' + fmt(b.pages) + ')').join(' · ') + '</p>';
  body += '<ul class="part-list">' + (data.pages || []).map((p) => '<li><a href="/parts/' + esc(p.brand_slug) + '/' + esc(p.slug) + '/">' + esc(p.manufacturer + ' ' + p.number) + '</a>'
    + (p.name ? ' · ' + esc(p.name) : '') + ' <span class="muted">(' + esc(plural(p.alternatives, 'cross-reference', 'cross-references')) + ')</span></li>').join('') + '</ul>';
  if (pages > 1) {
    body += '<nav class="pager">' + (page > 1 ? '<a rel="prev" href="' + base + (page > 2 ? '?page=' + (page - 1) : '') + '">← Previous</a> ' : '')
      + 'Page ' + page + ' of ' + pages + (page < pages ? ' <a rel="next" href="' + base + '?page=' + (page + 1) + '">Next →</a>' : '') + '</nav>';
  }
  body += '<p class="muted small">Grouped using the category of the source catalogue. A category is a browsing aid, not a fitment claim.</p>';
  return shell({title: data.category + ' parts: replacements & cross-references' + (page > 1 ? ' (page ' + page + ')' : '') + ' | ' + SITE,
    description: data.category + ' for caravans, motorhomes and RVs: ' + plural(total, 'part number', 'part numbers') + ' with sourced replacements.',
    canonical: origin + base + (page > 1 ? '?page=' + page : ''), body});
}

export function renderNotFound(numberHint, knownPart = false) {
  const hint = String(numberHint || '').slice(0, 70);
  const body = '<h1>Part page not available</h1><p class="lead">' + (knownPart
    ? 'We have this part number from its maker’s catalogue, but no documented replacement or cross-reference yet, so it has no page.'
    : 'We do not have a published cross-reference page at this address.') + '</p>'
    + (hint ? '<p><a class="btn primary" href="/search/?part=' + encodeURIComponent(hint) + '">Search for ' + esc(hint) + '</a></p>' : '<p><a href="/">Search CamperPartFinder</a></p>');
  return shell({title: 'Page not found | ' + SITE, description: 'Part page not available.', canonical: null, body, robots: 'noindex,follow'});
}

// --- Homepage blocks (inserted at build time) ---------------------------------------------------------------
export function renderHomeBrands(brands) {
  const list = publishedBrands(brands).sort((x, y) => Number(y.pages) - Number(x.pages)).slice(0, 18).sort((x, y) => String(x.name).localeCompare(String(y.name)));
  if (!list.length) return '<p><a href="/parts/">All manufacturers</a></p>';
  return '<ul class="brand-grid">' + list.map((b) => '<li><a href="/parts/' + esc(b.slug) + '/"><b>' + esc(b.name) + '</b><span>' + esc(plural(b.pages, 'part', 'parts')) + '</span></a></li>').join('') + '</ul>';
}
// Category illustrations (static/img/cat-<slug>.svg): fixed, generic, on white.
export const CAT_IMAGES = new Set(['exterior-electrical-equipment', 'running-gear-axles-brakes', 'water-systems', 'heating-air-conditioning',
  'refrigeration', 'toilets-sanitation', 'windows-doors', 'body-trim', 'base-vehicle-van-parts']);
export const catImg = (slug) => CAT_IMAGES.has(slug) ? '<img class="cat-img" src="/img/cat-' + slug + '.svg" alt="" width="160" height="110" loading="lazy">' : '';
export const HEADER_SEARCH = '<form class="hsearch-form" action="/search/" method="get" role="search"><input name="part" aria-label="Part number or name" placeholder="Part number or name" maxlength="70" required autocomplete="off" spellcheck="false"><button>Search</button></form>';
export function renderHomeCategories(categories) {
  const list = (categories || []).filter((c) => c && SLUG.test(String(c.slug || '')) && Number(c.pages) > 0);
  if (!list.length) return '<p><a href="/categories/">All categories</a></p>';
  return '<div class="cat-grid">' + list.map((c) => '<a class="cat" href="/categories/' + esc(c.slug) + '/">' + catImg(c.slug) + '<h3>' + esc(c.name) + '</h3><p>' + esc(c.blurb || '') + '</p><span class="cat-count">' + esc(plural(c.pages, 'part', 'parts')) + '</span></a>').join('') + '</div>';
}
export function renderHomeStats(data) {
  const t = data?.totals || {};
  const brands = publishedBrands(data?.brands).length;
  if (!(Number(t.pages) > 0)) return '';
  return '<p class="stats">' + esc(fmt(data.searchable_parts)) + ' part numbers searchable · ' + esc(fmt(t.pages)) + ' with documented replacements · ' + esc(fmt(brands)) + ' manufacturers</p>';
}
export function fillHome(html, data) {
  const blocks = {'<!--HOME_BRANDS-->': renderHomeBrands(data?.brands), '<!--HOME_CATEGORIES-->': renderHomeCategories(data?.categories), '<!--HOME_STATS-->': renderHomeStats(data)};
  for (const k of Object.keys(blocks)) {
    if (!html.includes(k)) throw new Error('homepage template is missing ' + k);
    html = html.replace(k, blocks[k]);
  }
  return html;
}

// --- Sitemaps -----------------------------------------------------------------------------------------------
const xmlUrls = (urls) => '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + urls.map(([u, lm]) => '<url><loc>' + esc(u) + '</loc>' + (lm ? '<lastmod>' + lm + '</lastmod>' : '') + '</url>').join('\n') + '\n</urlset>\n';

export function renderSitemapIndex(data) {
  const origin = data.origin || ORIGIN;
  const rows = ['<sitemap><loc>' + esc(origin + '/sitemaps/site.xml') + '</loc></sitemap>'];
  for (const b of publishedBrands(data.brands)) {
    if (!(Number(b.indexable) > 0)) continue;
    const lm = isoDate(b.lastmod) ? '<lastmod>' + isoDate(b.lastmod) + '</lastmod>' : '';
    const chunks = Math.max(1, Math.ceil(Number(b.pages) / SITEMAP_CHUNK));
    for (let c = 1; c <= chunks; c++) rows.push('<sitemap><loc>' + esc(origin + '/sitemaps/' + b.slug + (c > 1 ? '/' + c : '') + '.xml') + '</loc>' + lm + '</sitemap>');
  }
  return '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows.join('\n') + '\n</sitemapindex>\n';
}

export function renderSiteSitemap(data) {
  const origin = data.origin || ORIGIN;
  const urls = [[origin + '/'], [origin + '/parts/'], [origin + '/categories/'], [origin + '/ai/'], [origin + '/about/'], [origin + '/contact/']];
  for (const c of (data.categories || []).filter((x) => SLUG.test(String(x.slug || '')) && Number(x.pages) > 0)) urls.push([origin + '/categories/' + c.slug + '/']);
  for (const b of publishedBrands(data.brands)) urls.push([origin + '/parts/' + b.slug + '/', isoDate(b.lastmod)]);
  return xmlUrls(urls);
}

// Thin pages (index hold) are left out until they improve.
export function renderBrandSitemap(data, brandSlug) {
  const origin = data.origin || ORIGIN;
  return xmlUrls((data.pages || []).filter((p) => !p.hold && SLUG.test(String(p.slug || '')))
    .map((p) => [origin + '/parts/' + brandSlug + '/' + p.slug + '/', isoDate(p.lastmod)]));
}
