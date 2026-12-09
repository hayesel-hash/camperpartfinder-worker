"""Read makers' own online parts stores (first: Lippert) and STAGE page facts.

Most RV component part numbers are published in makers' web stores, not PDFs.
For each enabled store (config comes from the database via the gateway):
  1. weekly, load product URLs from the store's sitemap into the frontier;
  2. claim product URLs, fetch each page politely, extract SKU, name, brand and
     any "compatible with / replaces / fits" wording, and stage them.
Nothing is published here: rv_private.publish_store_identities_v1 does that,
only for a reviewed store and only for the maker's own brands.

Every fetch goes through rv_master_disk.open_catalogue: host allowlist, robots
rules (all applicable groups), Crawl-delay handling, no cross-host redirects.
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

GATEWAY = "https://dlijhukwzlqwtmiynncg.supabase.co/functions/v1/rv-store-gateway"
AUDIENCE = "rv-store-reader-dlijhukwzlqwtmiynncg"
RUN_SECONDS = 14 * 60       # stop claiming new work after this
PAGE_PAUSE = 1.5            # seconds between page requests to one store
CLAIM = 40
MAX_PAGE = 3_000_000
MAX_SITEMAP = 60_000_000

LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.I)
SKU_TEXT = re.compile(r"\bSKU\s*#?\s*:?\s*([A-Za-z0-9][A-Za-z0-9./-]{2,39})\b", re.I)
BRAND_TEXT = re.compile(r"\bBrand\s*:\s*([A-Za-z][A-Za-z0-9 &'.-]{1,40}?)(?:\s*[®™]|\s{2,}|\s*\||$)", re.M)
COMPAT = re.compile(r"[^.!?\n]*\b(?:compatible with|replaces|replacement for|direct replacement|fits)\b[^.!?\n]*[.!?]?", re.I)
# A retailer's "Alternate Aftermarket Version: <maker> <number>" field on an OEM part's page (Panther RV).
# Staged as 'ALT|<maker>|<number>'; the database decides what, if anything, it means.
# Product pages also list related products, each with its own "Alternate Aftermarket Version" line.
# Only the page's own product counts, so ALT lines are read from the text before the first
# related-products heading (Panther RV, 6 Dec 2026: 10 of 12 first claims came from that section).
RELATED_SECTION = re.compile(r"\b(Related\s+Products|You\s+May\s+Also\s+Like|Customers\s+Also\s+(?:Viewed|Bought)|Frequently\s+Bought\s+Together|Recently\s+Viewed|Similar\s+Products|Other\s+Products)\b", re.I)
OWN_SKU_LABEL = re.compile(r"\bSKU\s*:", re.I)
ALT_VERSION = re.compile(r"Alternate\s+Aftermarket\s+Version\s*:?\s*([A-Za-z][A-Za-z&'.-]*(?:\s+[A-Za-z][A-Za-z&'.-]*){0,3})\s+([A-Za-z0-9][A-Za-z0-9./-]{2,39})\b", re.I)


class _Page(HTMLParser):
    """Collects meta tags, JSON-LD blocks, the first <h1> and visible text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.ld, self.h1, self.text = {}, [], None, []
        self.prose = []           # visible text outside <table> (second, independent pass of the retailer reader)
        self.table_at = []        # character offset in "".join(text) where each table in `tables` started
        self._tab_at = []
        self.tables = []          # [(context_text, [[cell, ...], ...]), ...]
        self._tab = []            # stack of open tables: [context, rows]
        self._cell = None
        self._skip = 0
        self._ld = None
        self._h1 = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = (a.get("property") or a.get("name") or a.get("itemprop") or "").lower()
            if key and a.get("content") is not None and key not in self.meta:
                self.meta[key] = a["content"]
        elif tag == "script":
            if (a.get("type") or "").lower() == "application/ld+json":
                self._ld = []
            else:
                self._skip += 1
        elif tag in ("style", "noscript", "template"):
            self._skip += 1
        elif tag == "h1" and self.h1 is None:
            self._h1 = []
        if tag == "table":
            before = " ".join("".join(self.text[-40:]).split())[-80:]
            self._tab.append([before, []])
            self._tab_at.append(sum(len(x) for x in self.text))
        elif tag == "tr" and self._tab:
            self._tab[-1][1].append([])
        elif tag in ("td", "th") and self._tab:
            if not self._tab[-1][1]:
                self._tab[-1][1].append([])
            self._cell = []
        if tag in ("br", "p", "div", "li", "tr", "td", "th", "dt", "dd", "span", "h2", "h3"):
            self.text.append("\n")
            self.prose.append("\n")

    def handle_endtag(self, tag):
        if tag == "script":
            if self._ld is not None:
                self.ld.append("".join(self._ld))
                self._ld = None
            elif self._skip:
                self._skip -= 1
        elif tag in ("style", "noscript", "template") and self._skip:
            self._skip -= 1
        elif tag == "h1" and self._h1 is not None:
            self.h1 = " ".join("".join(self._h1).split())
            self._h1 = None
        if tag in ("td", "th") and self._tab and self._cell is not None:
            self._tab[-1][1][-1].append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "table" and self._tab:
            ctx, rows = self._tab.pop()
            self.tables.append((ctx, [r for r in rows if any(c for c in r)]))
            self.table_at.append(self._tab_at.pop() if self._tab_at else 0)

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
        elif self._skip:
            return
        else:
            if self._h1 is not None:
                self._h1.append(data)
            if self._cell is not None:
                self._cell.append(data)
            self.text.append(data)
            if not self._tab:
                self.prose.append(data)


def _clean(s):
    return " ".join(html.unescape(s or "").replace("®", "").replace("™", "").split())


def _ld_products(blocks):
    out = []
    for raw in blocks:
        try:
            data = json.loads(raw)
        except ValueError:
            continue
        stack = [data]
        while stack:
            node = stack.pop()
            if isinstance(node, list):
                stack.extend(node)
            elif isinstance(node, dict):
                t = node.get("@type")
                if t == "Product" or (isinstance(t, list) and "Product" in t):
                    out.append(node)
                stack.extend(v for k, v in node.items() if k in ("@graph", "mainEntity", "itemListElement"))
    return out


LABEL_LINE = re.compile(r"(?im)^[ \t]*((?:replaces|replacement for|replaces part numbers?|direct replacement for|cross[- ]?reference|interchanges? with|oem part numbers?)[ \t]*:?)[ \t]*\n")
TABLE_CONTEXT = re.compile(r"replac|cross.?ref|interchange|equivalent|compatib|oem|o\.e\.|supersed", re.I)


def table_entries(tables, limit=4):
    """Small tables that look like a cross-reference ("Direct Replacement Chart": a header row of
    brands over a row of part numbers, or two-column brand | number rows) become one compat entry
    each: 'TABLE|<context>|<header>=<cell>|...'. Only tables whose header, caption or the text just
    before them mentions replacement / cross-reference wording are kept; cells without a digit are
    dropped from the pairs. The database decides what (if anything) a pair means."""
    out = []
    for ctx, rows in tables:
        if len(rows) < 2 or len(rows) > 30:
            continue
        head = rows[0]
        pairs = []
        if TABLE_CONTEXT.search(ctx + " " + " ".join(head)) and 2 <= len(head) <= 10 and all(len(r) == len(head) for r in rows[1:3]):
            for r in rows[1:4]:
                pairs += [f"{_clean(h)}={_clean(c)}" for h, c in zip(head, r) if h and re.search(r"[0-9]", c)]
        if all(len(r) == 2 for r in rows) and TABLE_CONTEXT.search(ctx + " " + " ".join(sum(rows, []))):
            pairs = [f"{_clean(a)}={_clean(b)}" for a, b in rows if a and re.search(r"[0-9]", b)]
        if pairs:
            entry = "TABLE|" + _clean(ctx)[-60:] + "|" + "|".join(pairs)
            out.append(entry[:300])
        if len(out) == limit:
            break
    return out


# ------------------------------------------------- retailer "replaces" statements
# Retailers that print explicit replacement statements in a structured layout (Larry, 8 Dec 2026).
# Each statement is staged as 'RS|<form>|<brand as printed>|<number>|<quote>' only when two
# independent passes over the page agree on the number (and, where both print one, the brand):
#   pass A: labelled fields and two-column table rows ("Supersedes: 33083", "Replaces (OEM) | 520820, 232613",
#           "Suburban OEM Part Number | 521099");
#   pass B: prose outside tables and outside "Label: value" lines, plus the <h1> ("(Replaces 33083)",
#           "Direct replacement for discontinued Thetford 33083").
# Fitment ("fits", "for use with", "application") is never read; negated or "or" statements are dropped;
# "superseded by / to" (the reverse direction) is never read as "replaces". Only the page's own product
# counts: the reader stops at the first related / recommended products heading. The database decides
# what, if anything, a staged statement means (retailer-stated tier only).
RS_HOSTS = {"rvtoiletparts.com", "www.rvtoiletparts.com", "www.rvupgradestore.com", "rvupgradestore.com"}
RS_END = re.compile(r"\b(Related\s+Products|Recommended\s+Products|You\s+May\s+Also\s+Like|Customers\s+(?:Also\s+)?(?:Viewed|Bought)|Frequently\s+Bought\s+Together|Recently\s+Viewed|Similar\s+Products|Other\s+Products|Product\s+Cross-?Sells|Reviews?\s*\(\d)", re.I)
RS_NUM = r"(?=[A-Za-z0-9./-]*[0-9])[A-Za-z0-9][A-Za-z0-9./-]{2,39}"
RS_FIELD = re.compile(r"^([A-Za-z][A-Za-z ()#./&-]{1,48}?)\s*:\s*(.*)$")
RS_LABEL_FORM = [  # exact field labels only ("Will NOT Replace" is never one of them)
    (re.compile(r"^supersedes$", re.I), "supersedes"),
    (re.compile(r"^replaces(?:\s+part\s+numbers?)?(?:\s*\(oem\))?$", re.I), "replaces"),
    (re.compile(r"^(?:direct\s+)?replacement\s+for$", re.I), "replacement_for"),
    (re.compile(r"^direct\s+replacement\s+for$", re.I), "replacement_for"),
    (re.compile(r"^(?:(?P<brand>[A-Za-z][A-Za-z&'.-]*(?:\s+[A-Za-z][A-Za-z&'.-]*){0,2})\s+)?(?:oem|o\.e\.)\s+part\s+(?:numbers?|no\.?|#)$", re.I), "oem_part_number"),
]
RS_TRIGGER = re.compile(r"\b(?:replaces|(?:direct\s+)?replacement\s+for|supersedes|equivalent\s+to|oem\s+part\s+numbers?)\b", re.I)
RS_NEGATED = re.compile(r"\b(?:not|except|exclud\w*|won'?t|cannot|isn'?t|doesn'?t)\b|\bor\b", re.I)
RS_STOP = {"oem", "part", "parts", "number", "numbers", "no", "the", "discontinued", "boards", "board", "and", "genuine"}


def _rs_key(v):
    return re.sub(r"[^A-Z0-9]", "", (v or "").upper())


def _rs_numbers(value, brands):
    """Numbers in a field value or sentence, each with the brand printed before it (from `brands`,
    the brand names the page itself prints), carried forward along the value. None if no brand printed."""
    out, brand = [], None
    low = value.lower()
    marks = sorted((low.find(b.lower()), b) for b in brands if b and re.search(r"(?<![A-Za-z])" + re.escape(b.lower()) + r"(?![A-Za-z])", low))
    for m in re.finditer(RS_NUM, value):
        tok = m.group(0).strip("./-")
        if tok.lower() in RS_STOP or not re.search(r"[0-9]", tok) or re.fullmatch(r"[0-9]{1,2}(?:V|v|vdc|VDC|DC)?", tok):
            continue
        if re.fullmatch(r"[0-9]+(?:V|VDC|VAC|DC|AC|W|A|MM|IN|PSI|GPM)", tok.upper()):  # 12V, 24VAC, 50PSI ...
            continue
        before = [b for pos, b in marks if 0 <= pos < m.start()]
        brand = before[-1] if before else brand
        out.append((brand, tok, m.start()))
    return out


def _rs_fields(page, region_lines, lo=0, hi=None):
    """Pass A source: (label, value) from 'Label: value' lines (value on the same or next line) and
    two-column table rows of tables that start inside the page's own region [lo, hi), in page order."""
    out, i = [], 0
    while i < len(region_lines):
        m = RS_FIELD.match(region_lines[i])
        if m:
            label, val = m.group(1).strip(), m.group(2).strip()
            if not val and i + 1 < len(region_lines) and not RS_FIELD.match(region_lines[i + 1]):
                val, i = region_lines[i + 1], i + 1
            out.append((label, val))
        i += 1
    for (_ctx, rows), at in zip(page.tables, page.table_at):
        if at < lo or (hi is not None and at >= hi):
            continue
        for r in rows:
            if len(r) == 2 and r[0] and r[1]:
                out.append((_clean(r[0]).rstrip(":"), _clean(r[1])))
    return out


def retailer_statements(page, host):
    """Pure function: parsed page -> {'maker', 'number', 'entries'} for a retailer in RS_HOSTS."""
    joined = "".join(page.text)
    h1 = _clean(page.h1)
    # own region: from the <h1> to the first related / recommended products heading (character offsets)
    lo, hi, pos = None, len(joined), 0
    for piece in joined.split("\n"):
        l = _clean(piece)
        if lo is None:
            if h1 and h1 in l:
                lo = pos
        elif l and RS_END.search(l) and len(l) < 60:
            hi = pos
            break
        pos += len(piece) + 1
    if lo is None:
        return {"maker": None, "number": None, "entries": []}  # no <h1> line: not a product page we can bound
    lines = [_clean(l) for l in re.sub(r"[ \t\r\f\v]+", " ", joined[lo:hi]).split("\n")]
    lines = [l for l in lines if l]
    fields = _rs_fields(page, lines, lo, hi)
    get = lambda *names: next((v for l, v in fields if l.lower() in names and v), None)
    maker, oem_brand = get("manufacturer", "brand"), get("oem brand")
    # identity: the maker's own number, printed in a field AND in the <h1>
    number = None
    if maker and oem_brand and _rs_key(maker) != _rs_key(oem_brand):
        number = next((v for l, v in fields if re.fullmatch(r".*aftermarket part (?:number|no\.?|#)", l, re.I)), None)
    else:
        number = get("part number", "mpn", "manufacturer part number")
        sku = get("sku")
        if number and sku and host == "rvtoiletparts.com" and _rs_key(sku) != _rs_key(number):
            number = None
    if not (maker and number and re.fullmatch(RS_NUM, number) and h1 and _rs_key(number) in _rs_key(h1)):
        return {"maker": None, "number": None, "entries": []}
    brands = [b for b in {maker, oem_brand} if b]
    brands += [m.group("brand") for l, _ in fields for m in [RS_LABEL_FORM[-1][0].match(l)] if m and m.group("brand")]
    # pass A: labelled fields
    a = {}
    for label, val in fields:
        form = next((f for rx, f in RS_LABEL_FORM if rx.match(label)), None)
        if not form or RS_NEGATED.search(val) or RS_NEGATED.search(label):
            continue
        lab_brand = None
        if form == "oem_part_number":
            lab_brand = RS_LABEL_FORM[-1][0].match(label).group("brand")
            if not lab_brand or _rs_key(lab_brand) == _rs_key(maker):
                continue  # the product's own number, not a statement
        elif form == "replaces" and "(oem)" in label.lower():
            lab_brand = oem_brand
        for b, n, _pos in _rs_numbers(val, brands):
            if _rs_key(n) != _rs_key(number):
                a.setdefault(_rs_key(n), (form, b or lab_brand, n, f"{label}: {val}"[:200]))
    # pass B: prose sentences (not "Label: value" lines) and the <h1>
    prose = re.sub(r"[ \t\r\f\v]+", " ", "".join(page.prose))
    sentences, stop, started = [h1], False, False
    for l in prose.split("\n"):
        l = _clean(l)
        if not started:
            started = h1 in l
            continue  # menus and breadcrumbs above the product's <h1> are not read
        if l and RS_END.search(l) and len(l) < 60:
            stop = True  # related / recommended products: not this page's product
        if stop or not l or RS_FIELD.match(l):
            continue
        sentences += [x.strip() for x in re.split(r"(?<=[.!?])\s+|\s+\|\s+", l) if x.strip()]
    b_found = {}
    for idx, s in enumerate(sentences):
        hit = RS_TRIGGER.search(s)
        if hit and not RS_NEGATED.search(s):
            for b, n, pos in _rs_numbers(s, brands):
                if pos >= hit.end():
                    b_found.setdefault(_rs_key(n), (b, s[:200]))
        if idx == 0:  # the <h1>: corroborates an OEM-number field when it names "<brand> <number>"
            for b, n, _pos in _rs_numbers(s, brands):
                if b:
                    b_found.setdefault("H1" + _rs_key(n), (b, s[:200]))
    entries = []
    for k, (form, a_brand, n, quote) in a.items():
        hb = b_found.get(k) or (b_found.get("H1" + k) if form == "oem_part_number" else None)
        if not hb:
            continue  # pass B did not see this number
        b_brand = hb[0]
        if a_brand and b_brand and _rs_key(a_brand) != _rs_key(b_brand):
            continue  # the passes disagree on the brand
        brand = a_brand or b_brand
        if not brand:
            continue  # never infer a brand
        entries.append("|".join(["RS", form, brand, n, quote.replace("|", "/")])[:300])
    return {"maker": maker, "number": number, "entries": entries[:8]}


def extract(html_text, url, url_pattern=None):
    """Pure function: product page HTML -> facts. Covered by tests."""
    p = _Page()
    p.feed(html_text)
    p.close()
    host = urllib.parse.urlsplit(url).hostname or ""
    if host in RS_HOSTS:
        # Retailers read by the two-pass statement reader only: no free sentences or tables from the
        # rest of the page (related products there print their own "Replaces ..." titles).
        rs = retailer_statements(p, host)
        return {"sku": rs["number"], "name": _clean(p.h1) or None, "brand": rs["maker"], "compat": rs["entries"], "note": None}
    text = re.sub(r"[ \t\r\f\v]+", " ", "".join(p.text))
    text = re.sub(r"\n\s*\n+", "\n", text)
    # A bare label line ("Replaces", "Replacement for:") followed by the numbers on the next line
    # (BigCommerce/Magento attribute blocks) is joined into one statement.
    text = LABEL_LINE.sub(lambda m: m.group(1).strip() + " ", text)
    ld = (_ld_products(p.ld) or [{}])[0]
    brand = ld.get("brand")
    if isinstance(brand, dict):
        brand = brand.get("name")
    sku = ld.get("sku") or ld.get("mpn") or p.meta.get("product:retailer_item_id")
    if not sku:
        m = SKU_TEXT.search(text)
        sku = m.group(1) if m else None
    name = ld.get("name") or p.h1 or p.meta.get("og:title")
    if not brand:
        brand = p.meta.get("product:brand")
    if not brand:
        m = BRAND_TEXT.search(text)
        brand = m.group(1) if m else None
    sku, name, brand = _clean(sku) or None, _clean(name) or None, _clean(brand) or None
    url_sku = None
    if url_pattern:
        m = re.match(url_pattern, url)
        url_sku = m.group(1) if m and m.groups() else None
    note = None
    if sku and url_sku and sku.upper() != url_sku.upper():
        note = f"page SKU {sku} differs from URL SKU {url_sku}"
        sku = None
    compat = table_entries(p.tables)
    # Start at the page's own "SKU:" label: menus above it can say "Recently Viewed" (Panther RV, 7 Dec 2026).
    # Only a product page qualifies: its title names its own SKU, and a "SKU:" label carrying that SKU marks
    # where its details start. Category pages ("Fan Motors") list many products, so they get none.
    own = None
    _key = lambda v: re.sub(r"[^A-Z0-9]", "", (v or "").upper())
    if sku and name and _key(sku) and _key(sku) in _key(name):
        own = next((m for m in OWN_SKU_LABEL.finditer(text)
                    if text[m.end():m.end() + len(sku) + 3].strip().upper().startswith(sku.upper())), None)
    alts = []
    if own:
        rel = RELATED_SECTION.search(text, own.start())
        alts = list(ALT_VERSION.finditer(text, own.start(), rel.start() if rel else len(text)))
        if not rel:
            alts = alts[:1]  # no related-products heading: trust only the line nearest the page's own SKU
    for m in alts:
        entry = f"ALT|{_clean(m.group(1))}|{_clean(m.group(2))}"
        if entry not in compat:
            compat.append(entry)
    for m in COMPAT.finditer(text):
        s = _clean(m.group(0))
        if 12 <= len(s) <= 300 and s not in compat:
            compat.append(s)
        if len(compat) == 8:
            break
    return {"sku": sku, "name": name, "brand": brand, "compat": compat, "note": note}


# ------------------------------------------------------------------- runtime
def gateway(action, args=None, timeout=120):
    url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    url += ("&" if "?" in url else "?") + urllib.parse.urlencode({"audience": AUDIENCE})
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        jwt = json.load(r)["value"]
    req = urllib.request.Request(GATEWAY, data=json.dumps({"action": action, "args": args or {}}).encode(),
                                 headers={"Authorization": "Bearer " + jwt, "Content-Type": "application/json"},
                                 method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def read(worker, url, limit):
    with worker.open_catalogue(url) as r:
        body = r.read(limit + 1)
    if len(body) > limit:
        raise worker.Held("response too large")
    return body


def _xml(worker, url):
    body = read(worker, url, MAX_SITEMAP)
    if body[:2] == b"\x1f\x8b":
        import gzip
        body = gzip.decompress(body)[:MAX_SITEMAP]
    return html.unescape(body.decode("utf-8", "replace"))


def _same_site(url, host):
    h = urllib.parse.urlsplit(url).hostname or ""
    return h.removeprefix("www.") == host.removeprefix("www.")


def sitemap_roots(worker, store):
    """The configured sitemap URL, or (when it is the literal 'robots') the Sitemap: lines of the
    store's robots.txt on the same host."""
    if store["sitemap_url"] != "robots":
        return [store["sitemap_url"]]
    text = read(worker, f"https://{store['host']}/robots.txt", 500_000).decode("utf-8", "replace")
    roots = [m.strip() for m in re.findall(r"(?im)^\s*sitemap\s*:\s*(\S+)", text)]
    roots = [u for u in roots if _same_site(u, store["host"])]
    if not roots:  # common platform defaults (BigCommerce, then generic)
        roots = [f"https://{store['host']}/xmlsitemap.php", f"https://{store['host']}/sitemap.xml"]
    return roots


def load_frontier(worker, store, max_children=400):
    pattern = re.compile(store["product_url_pattern"])
    todo, seen, urls = sitemap_roots(worker, store), set(), []
    while todo and len(seen) < max_children:
        sm = todo.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            body = _xml(worker, sm)
        except Exception as exc:
            print(json.dumps({"store": store["id"], "sitemap_failed": sm, "error": f"{type(exc).__name__}: {exc}"[:200]}), flush=True)
            continue
        locs = LOC.findall(body)
        if re.search(r"<sitemapindex", body, re.I):
            todo.extend(u for u in locs if _same_site(u, store["host"]) and u not in seen)
        else:
            urls.extend(u for u in locs if pattern.match(u))
        time.sleep(PAGE_PAUSE)
    urls = sorted(set(urls))
    added = 0
    for i in range(0, len(urls), 5000):
        chunk = urls[i:i + 5000]
        added += gateway("frontier", {"store": store["id"], "urls": chunk, "final": i + 5000 >= len(urls)}).get("added", 0)
    print(json.dumps({"store": store["id"], "sitemap_urls": len(urls), "frontier_added": added}), flush=True)


def crawl(worker, store, deadline):
    staged = failed = 0
    while time.monotonic() < deadline:
        claim = gateway("claim", {"store": store["id"], "n": CLAIM})
        urls = claim.get("urls") or []
        if not urls:
            break
        rows = []
        for url in urls:
            row = {"url": url}
            try:
                body = read(worker, url, MAX_PAGE)
                facts = extract(body.decode("utf-8", "replace"), url, store["product_url_pattern"])
                row.update(page_sha256=hashlib.sha256(body).hexdigest(),
                           fetched_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                           sku=facts["sku"], name=facts["name"], brand=facts["brand"], compat=facts["compat"])
                staged += 1
            except Exception as exc:  # recorded per URL; the frontier retries up to 3 times
                row["error"] = f"{type(exc).__name__}: {exc}"[:200]
                failed += 1
            rows.append(row)
            time.sleep(PAGE_PAUSE)
            if time.monotonic() > deadline + 120:
                break
        gateway("stage", {"store": store["id"], "tok": claim["lease"], "rows": rows})
    print(json.dumps({"store": store["id"], "pages_staged": staged, "pages_failed": failed}), flush=True)


def run():
    sys.path.insert(0, os.path.dirname(__file__))
    import rv_master_disk as worker
    import threading
    deadline = time.monotonic() + RUN_SECONDS

    def one(store):
        try:
            if store.get("needs_frontier"):
                load_frontier(worker, store)
            crawl(worker, store, deadline)
        except Exception as exc:  # one store's failure must not stop the others
            print(json.dumps({"store": store["id"], "held": f"{type(exc).__name__}: {exc}"[:300]}), flush=True)

    # Stores are on different hosts, so each gets its own thread; the per-host pause still applies.
    threads = [threading.Thread(target=one, args=(s,)) for s in gateway("config")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        import unittest
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
        result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromName("test_store_reader"))
        sys.exit(0 if result.wasSuccessful() else 1)
    run()
