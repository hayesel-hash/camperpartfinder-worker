// Static pages, rendered with the same shell as the live pages at build time (build.mjs).
import {ORIGIN} from './api/_lib/render.mjs';

const UPDATED = '8 December 2026';
const LOOKUP = ORIGIN + '/api/lookup/?part=';

// Operator and contact (Larry, 8 Dec 2026): Michael Pilkington, michael@camperpartfinder.com (Workspace mailbox).
export const OPERATOR = 'Michael Pilkington';
export const CONTACT_EMAIL = 'michael@camperpartfinder.com';
const MAIL = `<a href="mailto:${CONTACT_EMAIL}">${CONTACT_EMAIL}</a>`;
const ORG = {'@type': 'Organization', name: 'CamperPartFinder', url: ORIGIN + '/', logo: ORIGIN + '/icon.svg',
  founder: {'@type': 'Person', name: OPERATOR},
  contactPoint: {'@type': 'ContactPoint', contactType: 'customer support', email: CONTACT_EMAIL, availableLanguage: 'English'}};

export const PAGES = {
  'about/index.html': {
    title: 'About CamperPartFinder | Who we are and how the database is built',
    description: 'Who runs CamperPartFinder, where its part-number cross-references come from, and how each one is checked before it is published.',
    canonical: ORIGIN + '/about/',
    jsonld: [{'@context': 'https://schema.org', '@type': 'AboutPage', url: ORIGIN + '/about/', name: 'About CamperPartFinder', about: ORG}],
    body: `<h1>About CamperPartFinder</h1>
<p class="lead">CamperPartFinder helps caravan, campervan, motorhome and RV owners and technicians find a replacement when a part number is discontinued, out of stock or hard to source, and shows the document that says so.</p>
<h2>Who runs it</h2>
<p>CamperPartFinder is run by ${OPERATOR}. It is a sister site of <a href="https://boatpartmatch.com/">BoatPartMatch</a>, which does the same for marine parts. You can reach us at ${MAIL}.</p>
<h2>Where the data comes from</h2>
<p>We read manufacturers’ parts catalogues, service manuals, supersession lists and interchange charts, aftermarket makers’ cross-reference tables, and dealer and distributor catalogues. Each relationship we publish carries its source: the document, the page and the statement printed there.</p>
<h2>How a replacement gets onto a page</h2>
<ul>
<li><b>Exact part numbers only.</b> We never match numbers because they look alike: a letter or digit of difference is a different part.</li>
<li><b>Typed relationships.</b> A manufacturer’s supersession, an aftermarket maker’s interchange, a conversion kit and a standard designation (such as a bearing size) are listed separately, because they mean different things when you come to fit them.</li>
<li><b>Restrictions travel with the claim.</b> If the source limits a replacement to certain models, serial ranges or voltages, the page says so.</li>
<li><b>Seller-stated claims are labelled.</b> Where the only source is a retailer saying one part replaces another, the page marks it as seller-stated, a lower level of trust.</li>
<li><b>Pages only where there is an answer.</b> A part gets its own page when at least one documented replacement exists.</li>
</ul>
<h2>How we make money</h2>
<p>Some links to sellers are affiliate links (eBay Partner Network and Amazon Associates): if you buy, we may earn a commission at no extra cost to you. Sellers cannot pay to appear, and a commission never decides which replacement is shown.</p>
<h2>Found a mistake?</h2>
<p>Email ${MAIL} with the page address and what is wrong. If you publish one of the documents we cite and want something changed, we will review it promptly. See also our <a href="/contact/">contact page</a>.</p>`,
  },
  'contact/index.html': {
    title: 'Contact CamperPartFinder',
    description: 'How to contact CamperPartFinder about a part, a correction, data licensing or partnerships.',
    canonical: ORIGIN + '/contact/',
    jsonld: [{'@context': 'https://schema.org', '@type': 'ContactPage', url: ORIGIN + '/contact/', name: 'Contact CamperPartFinder', about: ORG}],
    body: `<h1>Contact us</h1>
<p class="lead">Email ${MAIL}. CamperPartFinder is run by ${OPERATOR}.</p>
<h2>What to include</h2>
<ul>
<li><b>A correction:</b> the page address, what is wrong and, if you can, the document that shows the right answer.</li>
<li><b>A part we don’t have:</b> the manufacturer and the exact part number as printed on the part or its label.</li>
<li><b>Manufacturers and distributors:</b> if you publish a catalogue or cross-reference we should cite, or want one of our citations changed.</li>
<li><b>Data licensing and partnerships:</b> bulk access to the database, retailer feeds and affiliate partnerships.</li>
</ul>
<p>We can’t confirm that a part fits your vehicle or appliance: check the cited source against your model, year and serial number, or ask a qualified technician.</p>`,
  },
  'ai/index.html': {
    title: 'CamperPartFinder for AI assistants and developers | Part-number lookup',
    description: 'A documented, read-only JSON lookup for caravan, motorhome and RV part numbers: replacements, supersessions and aftermarket alternatives with their sources.',
    canonical: ORIGIN + '/ai/',
    jsonld: [{'@context': 'https://schema.org', '@type': 'WebAPI', name: 'CamperPartFinder part-number lookup',
      description: 'Look up documented replacements, supersessions and aftermarket alternatives for caravan, motorhome and RV part numbers, each with its source.',
      documentation: ORIGIN + '/ai/', url: ORIGIN + '/api/lookup/', provider: {'@type': 'Organization', name: 'CamperPartFinder', url: ORIGIN + '/'}}],
    body: `<h1>CamperPartFinder for AI assistants</h1>
<p class="lead">CamperPartFinder is a database of caravan, campervan, motorhome and RV part numbers and their documented replacements: manufacturer supersessions and replacements, aftermarket makers’ interchanges, conversion kits and standard-designation equivalents. Every relationship carries the document it comes from.</p>
<h2>Lookup endpoint</h2>
<p><code>GET ${ORIGIN}/api/lookup/?part=&lt;part number&gt;[&amp;manufacturer=&lt;name&gt;]</code></p>
<p>Free, read-only, no key. JSON over HTTPS with <code>Access-Control-Allow-Origin: *</code>. The machine-readable description is at <a href="/openapi.json">/openapi.json</a>. Each part page also links its JSON with <code>&lt;link rel="alternate" type="application/json"&gt;</code>.</p>
<ul>
<li><b>Normalised matching.</b> Spaces, dashes, dots and case are ignored; letters and digits are not (Peterson B835 is not 835). Numbers that only begin with the query come back as <code>suggestions</code>, never as matches.</li>
<li><b>Relationships</b> are typed: <code>superseded_by</code>, <code>supersedes</code>, <code>replaced_by</code>, <code>replaces</code>, <code>aftermarket_replacement</code>, <code>is_aftermarket_replacement_for</code>, <code>conversion_kit_replacement</code>, <code>is_conversion_kit_for</code>, <code>same_standard_designation</code>. Each has a <code>trust</code> value (<code>verified</code> or <code>seller_stated</code>), a source with page number and the printed statement, and any restrictions the source gives.</li>
<li><b>Fitment</b> to a vehicle is never asserted: none is published yet.</li>
<li><b>result</b> is <code>verified_alternatives</code>, <code>identity_only</code> (the part is known but has no documented alternative yet) or <code>not_found</code>.</li>
</ul>
<h2>Examples</h2>
<ul>
<li><a href="${LOOKUP}8935">${LOOKUP}8935</a></li>
<li><a href="${LOOKUP}41160&amp;manufacturer=grote">${LOOKUP}41160&amp;manufacturer=grote</a></li>
</ul>
<h2>Try asking your assistant</h2>
<ul><li>“What replaces WFCO 8935?”</li><li>“Is there an aftermarket alternative to this Grote lamp? Show me the source.”</li><li>“What does Dexter list for this UFP brake number?”</li></ul>
<h2>Limits and licensing</h2>
<p>The lookup is for live questions from people. Requests are rate-limited per network. Bulk or systematic extraction, catalogue reconstruction and model training need a licence: see the <a href="/terms/">terms of use</a>. Part pages may be indexed and cited by search engines and AI search assistants that respect <a href="/robots.txt">robots.txt</a>; please cite the page and its catalogue source.</p>`,
  },
  'terms/index.html': {
    title: 'Terms of use and database rights | CamperPartFinder',
    description: 'Terms of use for CamperPartFinder and its part-number cross-reference database.',
    canonical: ORIGIN + '/terms/',
    body: `<h1>Terms of use and database rights</h1>
<p class="lead">CamperPartFinder helps owners and technicians find documented replacements for caravan, campervan, motorhome and RV part numbers. Please read these terms before using the site.</p>
<h2>Who we are</h2>
<p>CamperPartFinder (camperpartfinder.com) is run by ${OPERATOR}. Contact: ${MAIL}. In these terms “we” and “us” mean the operator of CamperPartFinder.</p>
<h2>1. What the information is</h2>
<p>Each cross-reference cites the catalogue, manufacturer page or seller listing it comes from. A listed replacement is a statement made by that source; it is not a guarantee that a part fits a particular vehicle, appliance, model, year or serial number. Always check the cited source before you buy or fit a part. Do not rely on CamperPartFinder alone for gas, electrical, brake, towing or other safety-critical systems: use a qualified technician.</p>
<h2>2. Our database</h2>
<p>The CamperPartFinder database is the result of substantial investment in obtaining, verifying and presenting its contents. It is protected by the database right (Copyright and Rights in Databases Regulations 1997 in the United Kingdom, and Directive 96/9/EC in the European Union) and by copyright in its selection and arrangement. Individual facts published by manufacturers remain theirs; these terms concern our compilation of them.</p>
<h2>3. What you may do</h2>
<ul><li>Look up parts, read pages and follow the cited sources for your own use or your customers’ use.</li><li>Link to any CamperPartFinder page.</li><li>Quote an individual cross-reference with a link back to the page it came from.</li><li>Index and cite pages through search engines and AI search assistants that respect our robots.txt.</li><li>Use the <a href="/ai/">lookup endpoint</a> for live questions within its limits.</li></ul>
<h2>4. What you may not do</h2>
<ul><li>Extract or re-use all or a substantial part of the database, including by repeated and systematic extraction of insubstantial parts.</li><li>Use scrapers, bots or other automated means to collect pages or data, except search-engine and AI-search crawlers acting within our robots.txt.</li><li>Use our content to train or fine-tune machine-learning models without our written permission.</li><li>Circumvent rate limits, access controls or the robots.txt file.</li></ul>
<p>Our pages carry identifying marks that let us recognise copies of our compilation. Bulk-access tools are refused automatically.</p>
<h2>5. Sellers and links</h2>
<p>Links to sellers open their product page for the exact part number shown. An eBay listing is shown only when its brand and part number match the part exactly; its price and condition are as eBay reported them when last checked and can change. We do not check stock or the seller’s description. eBay links are affiliate links (eBay Partner Network): we may earn a commission if you buy, at no extra cost to you. Amazon links open the Amazon product page for that exact part; as an Amazon Associate we earn from qualifying purchases. Where any other link is an affiliate link we say so beside it.</p>
<h2>6. Sources and corrections</h2>
<p>If you believe a cross-reference is wrong, or you publish one of the sources we cite and want it changed, email ${MAIL} and we will review it promptly.</p>
<h2>7. Liability</h2>
<p>The information is provided “as is”. To the extent the law allows, we are not liable for losses arising from reliance on a cross-reference without checking its source and applicability. Nothing in these terms limits liability that cannot be limited by law.</p>
<h2>8. Changes</h2>
<p>We may update these terms. The version on this page applies from the date shown. Last updated ${UPDATED}.</p>`,
  },
  'privacy/index.html': {
    title: 'Privacy policy | CamperPartFinder',
    description: 'What CamperPartFinder records when you search or browse, and for how long.',
    canonical: ORIGIN + '/privacy/',
    body: `<h1>Privacy policy</h1>
<p class="lead">Updated ${UPDATED}. This covers camperpartfinder.com and its lookup endpoint.</p>
<h2>Who is responsible</h2>
<p>CamperPartFinder is run by ${OPERATOR}, who is responsible for the data described here. Contact: ${MAIL}.</p>
<h2>What we record</h2>
<ul>
<li><b>Searches.</b> The normalised part number searched, whether we found it, the manufacturer and category it matched, and the type of visitor (for example “web browser”, “search engine crawler” or “ChatGPT”), counted per day. We use this to decide which catalogues to add next.</li>
<li><b>Page and click counts.</b> Daily totals by page type, visitor type, referring platform (for example “Google” or “ChatGPT”), country and seller clicked. These totals contain no personal identifiers; a visitor or referrer we cannot identify is counted as “unknown”.</li>
<li><b>Rate limiting.</b> A salted one-way hash of the requesting network address with an hourly request count, deleted automatically within three hours. We do not store the address itself.</li>
</ul>
<ul>
<li><b>Visitor statistics.</b> Vercel Web Analytics counts page views, referring sites, countries and device types. It sets no cookies and does not identify or follow individual visitors across sites.</li>
</ul>
<p>We do not use cookies, accounts or advertising trackers.</p>
<h2>How we use it</h2>
<p>To answer searches, to keep the service available by limiting excessive or automated use, to protect the database from bulk extraction, and to understand demand. We do not build advertising profiles and we do not sell data.</p>
<h2>Sharing</h2>
<p>Our hosting and database providers (Vercel and Supabase) process requests on our behalf. Where a part page shows the “Available at Amazon” badge, your browser loads that image from Amazon’s servers. If you follow a link to a seller, that seller’s privacy policy applies.</p>
<h2>Your rights</h2>
<p>Under UK and EU data protection law you can ask what we hold about you and ask us to correct or delete it: email ${MAIL}. Because we store only daily totals and short-lived hashes, we are unlikely to be able to link any record to you. You can complain to the UK Information Commissioner’s Office (ico.org.uk).</p>`,
  },
};

export const LLMS_TXT = `# CamperPartFinder

> CamperPartFinder is a parts cross-reference for caravans, campervans, motorhomes and RVs: for a part number it lists documented manufacturer replacements and supersessions, aftermarket makers' interchanges, conversion kits and standard-designation equivalents, each cited to the catalogue page it comes from.

A listed replacement is what the cited source says, not a fitment guarantee: check the vehicle or appliance model, year and serial number against the source. CamperPartFinder never infers compatibility from similar-looking part numbers, and labels seller-stated claims separately from verified ones.

## Part pages

- [Browse by manufacturer](${ORIGIN}/parts/)
- [Browse by category](${ORIGIN}/categories/)
- Part pages follow the pattern \`${ORIGIN}/parts/<manufacturer>/<part-number>/\`. Each opens with a one-line summary, then lists the alternatives by type with their source, page and printed statement, and any restrictions.

## For AI assistants

- [Lookup documentation](${ORIGIN}/ai/): \`GET ${ORIGIN}/api/lookup/?part=<number>[&manufacturer=<name>]\` returns typed relationships with sources as JSON. OpenAPI description: ${ORIGIN}/openapi.json
- [Sitemap](${ORIGIN}/sitemap.xml)

## Use and licensing

Public pages may be read, indexed and cited by search engines and AI assistants answering people's questions; please cite the page and its source. Bulk extraction, catalogue reconstruction and model training need a licence: see the [terms of use](${ORIGIN}/terms/).

## Related
- [BoatPartMatch](https://boatpartmatch.com/): the sister site for marine engine and boat equipment parts, built the same way. Where the same maker's part number is in both databases, the lookup's \`also_on\` field links to it.
`;

export const OPENAPI = {
  openapi: '3.1.0',
  info: {title: 'CamperPartFinder part-number lookup', version: '1.0',
    description: 'Read-only lookup of documented replacements and cross-references for caravan, motorhome and RV part numbers. Every relationship includes its source. Fitment to vehicles is not asserted. Rate-limited; see https://camperpartfinder.com/terms/.'},
  servers: [{url: ORIGIN}],
  paths: {'/api/lookup/': {get: {operationId: 'lookupPart', summary: 'Find replacements and cross-references for a part number',
    parameters: [
      {name: 'part', in: 'query', required: true, schema: {type: 'string', maxLength: 70}, description: 'Part number. Spaces, dashes, dots and case are ignored; letters and digits are significant.'},
      {name: 'manufacturer', in: 'query', required: false, schema: {type: 'string', maxLength: 80}, description: 'Optional manufacturer name or slug to disambiguate.'}],
    responses: {
      200: {description: 'Lookup result', content: {'application/json': {schema: {$ref: '#/components/schemas/Lookup'}}}},
      400: {description: 'Missing or too-short part number'}, 429: {description: 'Rate limited'}, 503: {description: 'Temporarily unavailable'}}}}},
  components: {schemas: {
    Lookup: {type: 'object', properties: {
      schema_version: {type: 'string'}, query: {type: 'string'}, normalized: {type: 'string'},
      result: {type: 'string', enum: ['verified_alternatives', 'identity_only', 'not_found']},
      parts: {type: 'array', items: {$ref: '#/components/schemas/Part'}},
      suggestions: {type: 'array', description: 'Different part numbers that begin with the query; not matches.', items: {type: 'object'}},
      notice: {type: 'string'}, documentation: {type: 'string'}, terms: {type: 'string'}}},
    Part: {type: 'object', properties: {
      manufacturer: {type: 'string'}, part_number: {type: 'string'}, name: {type: ['string', 'null']}, category: {type: ['string', 'null']},
      url: {type: ['string', 'null']}, identity_source: {type: ['object', 'null']},
      relationships: {type: 'array', items: {$ref: '#/components/schemas/Relationship'}},
      sellers: {type: 'array', items: {type: 'object', properties: {seller: {type: 'string'}, product_page_via: {type: 'string'}}}}}},
    Relationship: {type: 'object', properties: {
      relationship: {type: 'string', enum: ['superseded_by', 'supersedes', 'replaced_by', 'replaces', 'aftermarket_replacement', 'is_aftermarket_replacement_for', 'conversion_kit_replacement', 'is_conversion_kit_for', 'same_standard_designation']},
      relationship_text: {type: 'string'}, trust: {type: 'string', enum: ['verified', 'seller_stated']}, tier: {type: 'string'},
      manufacturer: {type: 'string'}, part_number: {type: 'string'}, name: {type: ['string', 'null']}, url: {type: ['string', 'null']},
      source: {type: 'object', properties: {publisher: {type: ['string', 'null']}, url: {type: ['string', 'null']}, pdf_page: {type: ['integer', 'null']},
        printed_page: {type: ['string', 'null']}, publicly_linked: {type: 'boolean'}, printed_statement: {type: ['string', 'null']}}},
      restrictions: {type: 'array', items: {type: 'string'}}, interchange: {type: ['string', 'null']}, verified_at: {type: ['string', 'null']}}}}},
};
