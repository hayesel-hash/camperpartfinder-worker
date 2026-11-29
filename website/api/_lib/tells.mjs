// Copy-detection tells for part pages, ported from BoatPartMatch (28 Nov 2026). Seed: cpf_part_page_v1 "tell" (20261129180000).
//
// Each part page gets a secret per-page seed from the database (HMAC of a Supabase Vault key that never leaves the
// database). Every choice below is between EQUIVALENT presentations; nothing is invented and no part number is ever
// altered, so customers, search engines and AI assistants see the same facts. A site that copies our pages carries
// the seed-driven pattern, which tools/check-tells.mjs can test for. Without a seed, rendering is unchanged.
// Pure functions with no imports, so they are safe in edge middleware bundles too.

// cyrb53: small deterministic string hash (public domain). The secrecy is in the seed, not the hash.
export function cyrb53(str, salt = 0) {
  let h1 = 0xdeadbeef ^ salt, h2 = 0x41c6ce57 ^ salt;
  for (let i = 0; i < str.length; i++) {
    const ch = str.charCodeAt(i);
    h1 = Math.imul(h1 ^ ch, 2654435761);
    h2 = Math.imul(h2 ^ ch, 1597334677);
  }
  h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
  h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
  return 4294967296 * (2097151 & h2) + (h1 >>> 0);
}

export const validSeed = (seed) => typeof seed === 'string' && /^[0-9a-f]{16,64}$/.test(seed);
export const tellRank = (seed, key) => cyrb53(seed + '|' + key);
export const tellBit = (seed, key) => tellRank(seed, key) % 2 === 1;

// T1: order of brand groups (replaces A-Z when a seed is present; A-Z breaks any hash tie).
export function orderBrands(entries, seed) {
  if (!validSeed(seed)) return entries;
  return [...entries].sort((x, y) => tellRank(seed, 'brand:' + x[0]) - tellRank(seed, 'brand:' + y[0]) || x[0].localeCompare(y[0]));
}

// T2: order of the visible cards within one brand (after buy-link priority; never changes WHICH cards are shown).
export const itemRank = (seed, a) => (validSeed(seed) ? tellRank(seed, 'item:' + a.brand + ' ' + a.number) : 0);

// T3: citation page format, "p.12" or "p. 12", chosen per alternative.
export function citationTell(html, seed, a) {
  if (!validSeed(seed) || !tellBit(seed, 'cite:' + a.brand + ' ' + a.number)) return html;
  return String(html).replace(/ p\.(\d)/, ' p. $1');
}

// T4: "including" or "such as" in the answer sentence.
export const leadWord = (seed) => (validSeed(seed) && tellBit(seed, 'lead') ? 'such as' : 'including');

// T5: spacing pattern in the visible answer paragraph only: a no-break space (looks identical) after some of the
// words "has", "from", "including", "such as". Never inside part numbers, titles, meta tags or structured data.
export function tellSpaces(text, seed) {
  if (!validSeed(seed)) return text;
  let i = 0;
  return String(text).replace(/\b(has|from|including|such as) /g, (m, w) => (tellBit(seed, 'sp:' + (i++)) ? w + ' ' : m));
}
