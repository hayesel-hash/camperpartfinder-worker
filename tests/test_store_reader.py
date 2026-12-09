"""Store reader page extraction.

Fixtures are short, hand-written pages in the shape of a Magento product page
(Lippert's store) and a JSON-LD product page. They test the extraction rules;
the first live run is reviewed against real pages before the store is marked
reviewed.
"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import store_reader as sr

PATTERN = r"^https://www\.lippert\.com/[a-z0-9-]+-(v?[0-9]{5,10})-\1$"
URL = "https://www.lippert.com/solera-universal-vinyl-replacement-fabric-for-16ft-rv-awning-blue-fade-v000334402-v000334402"

MAGENTO = """<html><head>
<meta property="og:title" content="Solera Universal Vinyl Replacement Fabric for 16ft RV Awning - Blue Fade">
<meta property="product:retailer_item_id" content="V000334402">
<script>var dataLayer = {"sku":"WRONG"};</script>
<style>.x{color:red}</style>
</head><body>
<h1 class="page-title"><span>Solera&reg; Universal Vinyl Replacement Fabric for 16ft RV Awning - Blue Fade</span></h1>
<div class="product-info"><div>SKU #: V000334402</div><div>Brand: Solera&reg;</div></div>
<div class="quick-facts"><ul>
<li>Compatible with Dometic&reg;, Carefree&reg;, and Solera awnings (but not compatible with Solera 2000 Series)</li>
<li>Fits multiple awning sizes ranging from 10' to 21'</li>
</ul></div>
<div class="description"><p>Durable vinyl. Replaces worn fabric quickly.</p></div>
</body></html>"""

JSONLD = """<html><head>
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[
 {"@type":"BreadcrumbList"},
 {"@type":"Product","name":"Kwikee 25 Series Step Motor","sku":"379608","brand":{"@type":"Brand","name":"Kwikee"}}]}</script>
</head><body><h1>Kwikee 25 Series Step Motor</h1><p>Direct replacement for Kwikee step motors 1101070 and 909525.</p></body></html>"""


class Magento(unittest.TestCase):
    facts = sr.extract(MAGENTO, URL, PATTERN)

    def test_sku_name_brand(self):
        self.assertEqual(self.facts["sku"], "V000334402")
        self.assertEqual(self.facts["brand"], "Solera")
        self.assertTrue(self.facts["name"].startswith("Solera Universal Vinyl Replacement Fabric"))
        self.assertNotIn("®", self.facts["name"])

    def test_scripts_ignored(self):
        self.assertNotEqual(self.facts["sku"], "WRONG")

    def test_compatibility_wording_kept(self):
        joined = " | ".join(self.facts["compat"])
        self.assertIn("Compatible with Dometic, Carefree, and Solera awnings", joined)
        self.assertIn("Fits multiple awning sizes", joined)
        self.assertIn("Replaces worn fabric quickly", joined)


class JsonLd(unittest.TestCase):
    def test_product_from_graph(self):
        f = sr.extract(JSONLD, "https://store.example/kwikee-step-motor-379608")
        self.assertEqual((f["sku"], f["brand"], f["name"]), ("379608", "Kwikee", "Kwikee 25 Series Step Motor"))
        self.assertIn("Direct replacement for Kwikee step motors 1101070 and 909525.", f["compat"])


class Guards(unittest.TestCase):
    def test_sku_mismatch_with_url_is_not_trusted(self):
        page = MAGENTO.replace("V000334402", "V000999999")
        f = sr.extract(page, URL, PATTERN)
        self.assertIsNone(f["sku"])
        self.assertIn("differs from URL SKU", f["note"])

    def test_page_without_sku(self):
        f = sr.extract("<html><body><h1>Awning arms</h1><p>Category page</p></body></html>", "https://www.lippert.com/awnings", PATTERN)
        self.assertIsNone(f["sku"])

    def test_sitemap_locs(self):
        xml = "<urlset><url><loc>" + URL + "</loc></url><url><loc>https://www.lippert.com/rv-awnings</loc></url></urlset>"
        import re
        self.assertEqual([u for u in sr.LOC.findall(xml) if re.match(PATTERN, u)], [URL])


RECPRO = """<html><head><script type="application/ld+json">{"@type":"Product","name":"RecPro RV Water Pump 12V 3 Chamber","sku":"RP-1004","brand":{"@type":"Brand","name":"RecPro"}}</script></head>
<body><h1>RecPro RV Water Pump 12V 3 Chamber</h1>
<p>Direct replacement for Flojet, Shurflo and WFCO/Arterra: Flomax equivalent.</p>
<h3>Direct Replacement Chart</h3>
<table><tr><th>Shurflo</th><th>WFCO</th><th>Flojet</th><th>Flow Max</th><th>Seaflo</th></tr>
<tr><td>4008-101-A65</td><td>PDS3B-130-1260E</td><td>03526-144A</td><td>689052</td><td>SFDP1-030-045-33</td></tr></table>
<h3>Specifications</h3><table><tr><td>Voltage</td><td>12V</td></tr><tr><td>Weight</td><td>4 lb</td></tr></table>
</body></html>"""

ETRAILER = """<html><body><h1>Replacement Control Panel for Atwood Water Heaters</h1>
<div>Replaces Dometic Atwood Control Boards 91349, 91420, 91504, 93254, 93307, 93865</div></body></html>"""


class Tables(unittest.TestCase):
    def test_replacement_chart_row(self):
        f = sr.extract(RECPRO, "https://www.recpro.com/recpro-12v-electric-3-chamber-rv-water-pump/")
        self.assertEqual(f["sku"], "RP-1004")
        t = [c for c in f["compat"] if c.startswith("TABLE|")]
        self.assertEqual(len(t), 1, f["compat"])
        self.assertIn("|Shurflo=4008-101-A65|WFCO=PDS3B-130-1260E|Flojet=03526-144A|Flow Max=689052|Seaflo=SFDP1-030-045-33", t[0])
        self.assertIn("Direct Replacement Chart", t[0])

    def test_spec_table_is_not_a_cross_reference(self):
        f = sr.extract(RECPRO, "https://www.recpro.com/x/")
        self.assertFalse(any("Voltage" in c for c in f["compat"]))

    def test_number_list_sentence_kept(self):
        f = sr.extract(ETRAILER, "https://www.etrailer.com/p-AT91367.html")
        self.assertIn("Replaces Dometic Atwood Control Boards 91349, 91420, 91504, 93254, 93307, 93865", f["compat"])


class Labels(unittest.TestCase):
    def test_label_line_joined_to_numbers(self):
        page = "<html><body><h1>MC Enterprise 521099MC Igniter Board</h1><div><dt>Replaces</dt><dd>Suburban Boards: 230483, 230587, 520741</dd></div></body></html>"
        f = sr.extract(page, "https://pantherrvproducts.com/521099mc/")
        self.assertIn("Replaces Suburban Boards: 230483, 230587, 520741", f["compat"])


class Sitemaps(unittest.TestCase):
    def test_alternate_aftermarket_version(self):
        page = ("<html><body><h6>Dometic</h6><h1>Dometic Atwood 93866 OEM RV Water Heater Thermal Cut Off</h1>"
                "<p>SKU: 93866</p><p>Alternate Aftermarket Version:</p><p><a href='/93866mc/'>MC Enterprise 93866MC</a></p>"
                "</body></html>")
        f = sr.extract(page, "https://pantherrvproducts.com/93866/")
        self.assertIn("ALT|MC Enterprise|93866MC", f["compat"])

    def test_index_children_with_query_strings(self):
        pages = {
            "https://s.example/xmlsitemap.php": "<sitemapindex><sitemap><loc>https://s.example/xmlsitemap.php?type=products&amp;page=1</loc></sitemap>"
                                                "<sitemap><loc>https://other.example/x.xml</loc></sitemap></sitemapindex>",
            "https://s.example/xmlsitemap.php?type=products&page=1": "<urlset><url><loc>https://s.example/pump-a/</loc></url><url><loc>https://s.example/blog/x</loc></url></urlset>",
        }
        sent = []

        class W:
            Held = Exception
        orig_read, orig_gw, orig_sleep = sr.read, sr.gateway, sr.time.sleep
        sr.read = lambda w, u, l: pages[u].encode()
        sr.gateway = lambda a, args=None, timeout=120: sent.append(args) or {"added": len(args["urls"])}
        sr.time.sleep = lambda s: None
        try:
            sr.load_frontier(W, {"id": "t", "host": "s.example", "sitemap_url": "https://s.example/xmlsitemap.php",
                                 "product_url_pattern": r"^https://s\.example/[a-z0-9-]+/$"})
        finally:
            sr.read, sr.gateway, sr.time.sleep = orig_read, orig_gw, orig_sleep
        self.assertEqual(sent[0]["urls"], ["https://s.example/pump-a/"])


class RelatedProductsAltTest(unittest.TestCase):
    def test_related_products_alt_lines_ignored(self):
        html = """<html><head><title>Dometic Atwood 37021 OEM Limit Switch</title></head><body>
<script type="application/ld+json">{"@type":"Product","name":"Dometic Atwood 37021","sku":"37021","brand":{"@type":"Brand","name":"Dometic"}}</script>
<nav><a href="/recent">Recently Viewed</a></nav>
<h1>Dometic Atwood 37021 OEM Furnace High Temperature Limit Switch</h1>
<div>SKU: 37021</div><div>Alternate Aftermarket Version:</div><div>MC Enterprise 37021MC</div>
<div>Other Alternate Aftermarket Version:</div><div>NBK 20297</div>
<h2>Related Products</h2>
<div>Dometic Atwood 31091</div><div>Alternate Aftermarket Version:</div><div>MC Enterprise 31091MC</div>
</body></html>"""
        f = sr.extract(html, "https://pantherrvproducts.com/dometic-atwood-37021-oem-rv-furnace-high-temperature-limit-switch/")
        self.assertIn("ALT|MC Enterprise|37021MC", f["compat"])
        self.assertIn("ALT|NBK|20297", f["compat"])
        self.assertNotIn("ALT|MC Enterprise|31091MC", f["compat"])

    def test_category_page_reads_no_alt_lines(self):
        html = """<html><body><h1>Furnace Parts</h1>
<div>SKU: 31091</div><div>Alternate Aftermarket Version:</div><div>MC Enterprise 31091MC</div></body></html>"""
        f = sr.extract(html, "https://pantherrvproducts.com/furnace-parts/")
        self.assertFalse([e for e in f["compat"] if e.startswith("ALT|")])


# Retailer "replaces" reader (8 Dec 2026). Fixtures follow the layouts read on 8 Dec:
# rvtoiletparts.com (BigCommerce spec list + prose) and rvupgradestore.com (Part Identification table).
RVTP = """<html><head><meta property="og:title" content="Thetford 50559 Waste Holding Tank Flange"></head><body>
<nav><a>Thetford</a><a>Replaces Thetford 99999 menu</a></nav>
<div class="breadcrumbs"><a>Home</a> <a>Thetford</a></div>
<h1 class="productView-title">Thetford 50559 Waste Holding Tank Flange (Replaces 33083) | White ABS | For Thetford Fiberglass Holding Tanks - SPECIAL ORDER</h1>
<dl><dt>SKU:</dt><dd>50559</dd><dt>UPC:</dt><dd></dd><dt>Condition:</dt><dd>New</dd></dl>
<div class="desc"><p>The Thetford 50559 supersedes the discontinued Thetford 33083 waste holding tank flange.</p>
<ul><li>Direct replacement for discontinued Thetford 33083</li><li>Genuine Thetford OEM replacement part</li></ul>
<ul><li>Manufacturer: Thetford</li><li>Part Number: 50559</li><li>Supersedes: 33083</li><li>Application: Connects waste valve to fiberglass holding tank</li></ul>
<h3>Fits</h3><p>Fits Thetford fiberglass holding tanks. Replaces Thetford part 33083.</p></div>
<h2>Recommended Products</h2>
<div><a>Thetford 20063974 (Superseded by 50526) Portable Waste Holding Tank</a></div>
<div><a>Thetford 12345 Seal - Replaces Thetford 31705</a></div>
</body></html>"""

RVUP = """<html><body>
<h1>Suburban 521099 12V DC 3G DSI Fan Control Board for SF and NT Series RV Furnaces - NBK 20210</h1>
<div>Part Number: 521099</div><div>Manufacturer: NBK Parts</div>
<p>The 521099 (3G) replaces the earlier 520820 and 232613 boards across a wide range of Suburban SF and NT furnace models.</p>
<p>Replaces Suburban OEM part numbers 520820 and 232613. It will NOT replace 24V AC control boards.</p>
<h3>Part Identification</h3>
<table><tr><td>Suburban OEM Part Number</td><td>521099</td></tr><tr><td>NBK Aftermarket Part Number</td><td>20210</td></tr>
<tr><td>SKU</td><td>80-8552</td></tr><tr><td>Replaces (OEM)</td><td>520820, 232613</td></tr>
<tr><td>Manufacturer</td><td>NBK Parts</td></tr><tr><td>OEM Brand</td><td>Suburban</td></tr></table>
<h3>Fitment Notes</h3>
<table><tr><td>Direct Replacement For</td><td>Suburban 520820 and 232613 boards</td></tr>
<tr><td>Will NOT Replace</td><td>24V AC Suburban furnace boards</td></tr>
<tr><td>Will NOT Replace</td><td>Atwood/Dometic furnace control boards</td></tr></table>
<h2>Related Products</h2>
<table><tr><td>Replaces (OEM)</td><td>8641</td></tr></table>
<div>NBK Parts 21184 RV Gas Valve - Replaces Camco 8641, Robertshaw 110-507</div>
</body></html>"""


def rs(entries):
    return sorted(tuple(e.split("|")[1:4]) for e in entries if e.startswith("RS|"))


class RetailerStatements(unittest.TestCase):
    def test_toilet_supersedes_field_agrees_with_prose(self):
        f = sr.extract(RVTP, "https://rvtoiletparts.com/thetford-50559-waste-holding-tank-flange-replaces-33083/")
        self.assertEqual((f["sku"], f["brand"]), ("50559", "Thetford"))
        self.assertEqual(rs(f["compat"]), [("supersedes", "Thetford", "33083")])
        self.assertTrue(all(e.startswith("RS|") for e in f["compat"]), f["compat"])  # no free sentences / menus

    def test_recommended_products_never_read(self):
        f = sr.extract(RVTP, "https://rvtoiletparts.com/x/")
        self.assertFalse(any("31705" in e or "50526" in e or "99999" in e for e in f["compat"]))

    def test_field_without_prose_agreement_is_dropped(self):
        page = RVTP.replace("(Replaces 33083)", "").replace("Direct replacement for discontinued Thetford 33083", "Flange") \
                   .replace("supersedes the discontinued Thetford 33083", "is a flange").replace("Replaces Thetford part 33083.", "")
        f = sr.extract(page, "https://rvtoiletparts.com/x/")
        self.assertEqual(rs(f["compat"]), [])

    def test_sku_must_equal_part_number(self):
        f = sr.extract(RVTP.replace("<dd>50559</dd>", "<dd>50560</dd>"), "https://rvtoiletparts.com/x/")
        self.assertIsNone(f["sku"])
        self.assertEqual(f["compat"], [])

    def test_superseded_by_is_not_replaces(self):
        page = RVTP.replace("Supersedes: 33083", "Superseded By: 33083")
        f = sr.extract(page, "https://rvtoiletparts.com/x/")
        self.assertEqual(rs(f["compat"]), [])

    def test_aftermarket_board_oem_number_and_replaces(self):
        f = sr.extract(RVUP, "https://www.rvupgradestore.com/Suburban-521099-3G-Fan-Control-Board-p/80-8552.htm")
        self.assertEqual((f["sku"], f["brand"]), ("20210", "NBK Parts"))
        self.assertEqual(rs(f["compat"]), [("oem_part_number", "Suburban", "521099"),
                                           ("replaces", "Suburban", "232613"), ("replaces", "Suburban", "520820")])

    def test_will_not_replace_and_related_products_ignored(self):
        f = sr.extract(RVUP, "https://www.rvupgradestore.com/x-p/80-8552.htm")
        joined = " ".join(f["compat"])
        self.assertNotIn("8641", joined)
        self.assertNotIn("24V", joined)
        self.assertNotIn("Atwood", joined)

    def test_fitment_only_page_gives_nothing(self):
        page = ("<html><body><h1>Dometic 385311641 Water Valve Kit</h1><div>Manufacturer: Dometic</div><div>Part Number: 385311641</div>"
                "<p>Fits Dometic 300, 310 and 320 toilets.</p><div>Application: 310 toilets</div></body></html>")
        f = sr.extract(page, "https://rvtoiletparts.com/y/")
        self.assertEqual((f["sku"], f["compat"]), ("385311641", []))

    def test_or_alternatives_held(self):
        page = RVTP.replace("Supersedes: 33083", "Supersedes: 33083 or 33084")
        f = sr.extract(page, "https://rvtoiletparts.com/x/")
        self.assertEqual(rs(f["compat"]), [])

    def test_other_stores_unchanged(self):
        f = sr.extract(RVUP, "https://pantherrvproducts.com/x/")
        self.assertFalse(any(e.startswith("RS|") for e in f["compat"]))


if __name__ == "__main__":
    unittest.main()
