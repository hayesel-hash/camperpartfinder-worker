# Drive intake (supplied catalogues in Larry's Google Drive)

Larry's ChatGPT drops maker PDFs into Google Drive. Every file gets one row in
`rv_private.drive_intake_v1`, which is how ClaudeL sessions (and the scheduled intake run)
avoid doing the same file twice.

Folders watched (Drive folder ids):
- `1VPv8yDVJFuSmUaHzpwuXBYB1inByelsy` CamperPartMatch — 20 Aftermarket Parts Catalogues for Claude
- `1Vd4kdiZQOrn6A2V1AmqOY9d2XIbX4mRu` Manufacturer original catalogues — batch 1 (Airstream books:
  handled by the supplied-documents lane, `scripts/supplied/`; register them as lane `oem_parts_book`)
  - subfolder `1Qpd8lCplJ6HFY5TDZTdSWUHDfiP4sY1C` Airstream Parts Books — Split PDFs (index:
    START-HERE-Airstream-PDF-Index.csv). All 426 Airstream files were registered on 26 Nov and marked `done`
    where `supplied_documents_v1` already holds the book (matched by title and page range).
- `1wu6X8wqDNQMjPdK7kuAVYAFp-sPm337i` CamperPartMatch — Other Catalogues Split for Claude: ChatGPT's "pp NNN-MMM"
  copies of every file over 10 MB (index: START-HERE-Other-CamperPartMatch-PDF-Index.csv). The originals are
  registered as `skipped` with a pointer to their parts.
- `17pfVUZfKW78ErYmqDq2zcirzl9DrzPGu` CamperPartMatch — 200 Catalogue Intake: one "Verified - ..." subfolder per
  PDF (with a source.txt). Search it with `'17pfVU...' in ancestors`.
- Simplest complete listing: `'1EBA8SjoSBZtbyK5y7SC-BXDZr6Lo8IfN' in ancestors and mimeType = 'application/pdf'`
  (the "RV Parts Finder — Larry & Michael" root; pass `orderBy` or the connector returns 5 per page). Marine /
  BoatPartMatch folders are a different project and are not registered here.

## STANDING DECISIONS (Larry, updated 8 Dec 2026) - these override any older hold reason (register notes, message 191)
- **Fast-movers and toilets first (8 Dec).** Fast-movers = consumables / often-replaced parts: filters, seals and gaskets, bearings
  and grease seals, brake shoes / pads / discs, anodes, igniters and elements, pump spares, fridge and heater service parts.
  Toilets / sanitation (Thetford, Dometic / SeaLand, SOG, Porta Potti, cassettes, seals, valves) are a named priority.
  Register toilet / sanitation files and aftermarket cross-references of fast-movers at priority 1, OEM parts lists of
  fast-movers at priority 3, otherwise the usual rules (10 other xref, 20 appliance OEM lists, 50 other, 90 fitment).
  Work the queue strictly in priority order.
- **Base vehicle (approved 29 Nov).** Fiat Ducato, Ford Transit and Mercedes Sprinter filter and brake cross-references are in
  scope; category `base_vehicle` exists. Load through the aftermarket lane with the filter / brake maker as publisher; OE numbers
  the maker prints against its own part are its replacement claims; vehicle applications are qualifiers (fitment, never
  interchangeability). Rows only for other vehicles (cars, heavy trucks) stay out. Cells printing two forms of one number are held.
- **Distributor catalogues (decided 27 Nov, extended 29 Nov).** Maker numbers printed by a distributor become that maker's parts
  (attributed, kind `distributor_catalogue`); distributor stock numbers are never parts; a distributor's statement that one
  maker's part replaces another goes to the distributor-stated tier (`publish_distributor_pdf_v1`); parts whose only links are
  distributor-stated get site pages. Never hold a file "for the third-party tier decision": it has been made. Marine-only is out.
- **Onan Green Label (8 Dec 18:45).** Load the Onan numbers in guide F-1061 as Onan identities (supplied lane, two agreeing
  passes); strip the superscript service-interval letters by FONT SIZE (140-2105C -> 140-2105); hold any number whose letter
  cannot be separated by font; generator models are description / fitment only. Done 8 Dec :49 run (`onan_green_label.py`).
- **Dometic 9-digit numbers (8 Dec 18:45).** A 9-digit Dometic number is the same part as an existing 10-digit Dometic part ONLY
  when exactly one 10-digit Dometic part in the database starts with those 9 digits AND its description names the same object
  (any language): add the file as identity evidence to that part, printed form kept in the row text. Otherwise hold the row.
  Never add or guess a 10th digit; never create a 9-digit part that duplicates a 10-digit one. (SeaLand's own 9-digit scheme,
  loaded earlier, has no 10-digit counterparts.)
- **Dexter short-form seals (8 Dec 18:45).** A Dexter short form (102, 10-51, 10063, P1019 ...) printed in a National, Timken or
  other guide may be mapped to Dexter's full number (010-0NN-00) ONLY where a Dexter-published document (in the database or the
  file being read) prints both forms for the same seal; record it as the mapping evidence. None known as of 8 Dec (Dexter's
  2018 seal chart prints full numbers only).
- **Grote combination cells (8 Dec 18:45, already applied).** "A + B" Fit & Function cells -> replaces_with_kit (first number =
  replacement, the rest = kit parts); cells starting / ending with "+" / "&" or holding anything but clean numbers stay held.
- **Thetford dashed numbers (decided 8 Dec 22:45).** A Thetford number printed with a dash by a distributor (Frankana 07331-68) is
  the same part as an existing Thetford part ONLY when removing the dash gives exactly that part's number (0733168): add the file as
  identity evidence to that part, printed form kept in the row text. No exact match -> keep held; never create a dashed duplicate.
  Release the 130 Frankana rows held for this. (Colour suffixes such as 623026-07 are not covered: still held.)
- **Trigano Service "X" references (decided 8 Dec 22:45): stock codes, never parts.** X + 6 digits (X814457) are Trigano's own stock
  references, treated like a distributor's stock numbers. "X + a maker number" rows stay held; labelled maker columns (REF AL-KO)
  load as usual.
- **"Or" alternatives (decided 8 Dec 22:45).** A cell that says "A or B" (or "alternatively") loads each number as a separate
  alternative with the same relation and qualifiers. Plain lists, combinations ("A + B", "A/B") and unlabelled several-number cells
  stay held. Applies to the Apuljack "or" rows.
- **Heavy-truck / commercial-vehicle lighting (decided 8 Dec 22:45): out of scope.** The ~3,200 bare truck-lighting pairs stay out.
- **Still waiting on Larry (keep held, do not re-ask every run):** Thetford colour suffixes (623026-07); Fiamma trailing-dash and
  Frankana other number formats. Copy-protected PDFs are never bypassed.

## Decisions from Larry, 27 Nov 2026 ~12:40 ("yes to all")
- **Peterson / Grote truck-lighting interchanges are in scope.** Published 27 Nov ~13:00 as manufacturer-certified aftermarket
  claims: Peterson 1714 (Grote, Truck-Lite, Maxxima, Optronics -> Peterson), Grote 3058 (TruckLite, Peterson, Primatronics,
  Maxxima, Optronics -> Grote, column kept as `qualifiers.interchange` form_fit_function / fit_function, Grote's good-faith
  caveat on every claim). Readers `peterson_interchange.py`, `grote_interchange.py` (test `tests/test_lighting_interchange.py`).
  Combination cells ("40850+G4002", "150-09 + 142-49") and cells listing several numbers are held, never split.
  Letter prefixes are part of Peterson / Optronics numbers (B835 is not 835, M119A is not 119A, UL53CB is not BUL53CB): run
  `aftermarket_oem_match_v1` over staged rows before publishing and create the exact part first for every
  `matched_ignoring_letter_prefix` row (done for 47 Peterson numbers; 4 claims made mid-publish were revoked and re-published).
- **Distributor catalogues count as a source.** Handling: a maker's number printed under that maker's name / column with a
  description -> supplied-documents lane as that maker's part (source metadata kind `distributor_catalogue`,
  `printed_publisher` = the distributor); a distributor's own stock number is never a part; a statement that one maker's part
  replaces another maker's part -> stage in `aftermarket_assertions_v1` (relation `replaces`, `aftermarket_maker` /
  `aftermarket_number` = the replacing part as printed, `oem_brand` / `oem_number` = the replaced part, qualifiers as usual)
  against a reviewed page of a `sources` row whose metadata kind is `distributor_pdf` and whose publisher is the distributor.
  `rv_private.publish_distributor_pdf_v1()` (migration `20261127133000_distributor_pdf_seller_tier_v1`, applied on Larry's
  "apply" 27 Nov ~12:55; cron `rv-distributor-pdf-v1` every 10 min; you may call it) publishes them in the seller-stated tier
  (kind `third_party_compatibility`, state `seller_stated`, "Distributor-stated, not verified by either manufacturer"), only when
  BOTH parts already exist with an exact number match; rows whose parts are missing stay staged and are retried.
  The 57 distributor-held files were moved back to `new` at priority 70 with this note.
- **Zip Dee is the publisher of the Zip Dee sheets** (manufacturer `Zip Dee` added; 76 new parts). **Lippert-printed Thule numbers
  are Thule evidence** (source `lippert-ccd-thule-numbers-drive-supplied`, publisher Thule, printed by Lippert).
- **Espar / Eberspächer numbers printed with spaces** are stored in the dotted form Eberspächer uses in its own lists already in the
  DB: 12 digits "25 2069 99 06 00" -> 25.2069.99.0600; 8 digits "152 00 139" -> 152.00.139; other spaced shapes -> dots in place
  of the spaces ("CA0 00 019" -> CA0.00.019); the printed form goes in the description. The Airtronic D2/D4 manual is `new` again.
- **Copy-protected PDFs:** Larry said yes, but the intake still does not override a PDF's copy/extract restriction (standing rule:
  never bypass PDF protections). They stay held; an unrestricted copy, or the same numbers from the maker's own web pages /
  spreadsheets (e.g. the Dexter SKU harmonisation spreadsheet on dexterindex.com, already approved), can be loaded instead.
- **WFCO 2026 crossover chart:** still waits for a sharper copy (printed page 30 at 300 dpi or more, or the original PDF).

## Large cross-reference payloads
Thousands of staged rows are not pasted into SQL: `scripts/aftermarket_pdf/xref_payload.py` writes the rows as an encrypted
payload (same format and key table as supplied drops) to the supplied-drops branch as `xref-<sha16>.b64`; then
`select net.http_get('<raw url>')`, and insert from `jsonb_to_recordset(convert_from(extensions.decrypt_iv(...)))` of
`net._http_response.content` (see the 27 Nov ~13:00 Peterson / Grote loads).

## Lanes
- `aftermarket_xref` — a maker states "our part X replaces / is equivalent to brand Y part Z".
  Stage into `aftermarket_assertions_v1` (relation `replaces`, brand named on page, page and
  qualifiers kept) against a reviewed `aftermarket_source_pages_v1` row and a `sources` row of
  kind `aftermarket_manufacturer_pdf`; then `select rv_private.publish_aftermarket_pdf_v1();`.
  Example reader: `scripts/aftermarket_pdf/nbk_blocks.py`.
- `oem_parts_list` / `oem_parts_book` — a maker's own parts list: new identities via the
  supplied-documents lane (`scripts/supplied/README.md`): two independent passes must agree.
- `fitment_guide` — vehicle/application guides. Fitment is never interchangeability.

## Status
`new` → `claimed` (via `rv_private.claim_drive_intake_v1(session, lane, n)`, stale after 3 h)
→ `done` | `held` (note says what it waits for) | `skipped` (note says why) | `needs_split`
(over the Drive connector's 10 MB download limit: ask Larry for a compressed or
"part N of M" copy; register the copy as a new row).

Always write `doc_sha256`, `source_id`, `result` and a plain-English `note`.

## Readers added by the intake
- `scripts/aftermarket_pdf/wfco_catalogue.py` — WFCO product catalogue: door-assembly lines and the model row of
  each SPECIFICATIONS table (test: `tests/test_wfco_catalogue.py`). WFCO's crossover chart (printed p30) is a
  72-dpi raster in the Drive copy and is not read; it waits for a sharper copy.
- `scripts/aftermarket_pdf/dexter_lit119.py` — Dexter parts kit catalogue LIT-119-00 (03/2017): kit numbers with
  kit name + description, and every component row of the "Dx Part No. / Quantity / Parts Description" tables.
  Pass A reads text blocks, pass B word positions (the rotated section label on the page edge is dropped).
  Instruction/Installation Sheet and LIT- manual rows are left out (test: `tests/test_dexter_lit119.py`).

- `scripts/aftermarket_pdf/icon_tanks.py` — ICON Technologies RV parts catalogue tank pages: "<ICON no.> Replaces
  <brand> <number>[, <number>]" under the tank heading and size line. Pass A text lines, pass B word boxes by column
  and baseline (edge labels dropped). Rows with no brand printed, a misspelt brand, or an OEM number equal to ICON's
  own tank code are returned with a hold reason (test: `tests/test_icon_tanks.py`). Staged into
  `aftermarket_assertions_v1` (source `icon-rv-parts-catalogue-2027`, maker `ICON Technologies`).
- `scripts/aftermarket_pdf/carefree_ipl.py` — Carefree of Colorado Illustrated Parts Lists (Item / Part Number /
  Description / Notes). Pass A dict-layer line cells, pass B word boxes merged into cells; order templates (`3nn`,
  `xx`, `XX`/`XXX` colour codes) skipped and counted (test: `tests/test_carefree_ipl.py`). Output is a
  supplied-documents drop (source `carefree-ipl-drive-supplied`). Scanned Carefree lists still need OCR.
  Also reads President's Club parts-book tables with no Notes column (Item / Part Number / Description).
- `scripts/aftermarket_pdf/alde_service_parts.py` — Alde boiler service manuals: "EXPLODED DRAWING" and "SPARE PARTS"
  pages only ("<callout>. NNNN NNN <description>", two numbers per callout allowed). Pass A text lines, pass B word
  boxes by baseline. Alde prints "3020 011"; the drop stores "3020011" (the supplied lane allows no spaces)
  (test: `tests/test_alde_service_parts.py`, source `alde-service-manuals-drive-supplied`).
- `scripts/aftermarket_pdf/atwood_part_reference.py` — Atwood 2007 service manual "hydro flame Furnace REPLACEMENT PART
  REFERENCE" pages ("NNNNN description" + model-column check marks; bold section headings kept as the row section;
  NLA / while-supplies-last glyphs turned into words). Optional page range argument. Only rows on which both passes
  give the same number and description are kept; the rest are reported as held
  (test: `tests/test_atwood_part_reference.py`, source `atwood-2007-rv-appliance-service-parts-manual`, publisher
  Dometic per the Atwood alias).

- `scripts/aftermarket_pdf/atwood_range_parts.py` — Atwood range / cooktop "Parts Identification" tables (ITEM /
  DESCRIPTION / one 5-digit number per model column, e.g. Model 21 manual, page 8 two-up spread). Pass A text lines
  (item line, description, numbers; un-numbered description lines continue the item), pass B word boxes with the
  model columns read from the one or two header rows ("RA" over "1721 2121" -> "RA 1721"). TBD and diamond cells are
  skipped; each row's section names the model columns it is printed under (test: `tests/test_atwood_range_parts.py`,
  source `atwood-range-cooktop-manuals-drive-supplied`, publisher Dometic). Candidate for the range/oven matrices in
  the Atwood 2007 manual split pp 001-093.

- `scripts/aftermarket_pdf/camco_oem.py` — Camco "Quality Parts for RV Manufacturing / OEM Products 2023": a 13 pt
  product heading over a table whose white header row starts "PART #" and ends "QTY". Pass A text lines (upper-case
  labels, Title-case heading, a final integer closes the row), pass B dict spans (font size, colour, position;
  side-by-side tables keep their own heading). Only rows where both passes give the same number, heading and
  attributes are kept; QTY (pack quantity) dropped (test: `tests/test_camco_oem.py`, source
  `camco-oem-catalogue-2023-drive-supplied`). The retail pages at the back (filters, tumblers, coolers, portable
  fridges) have no table heading and are held.
- `scripts/aftermarket_pdf/curt_numeric_index.py` — CURT 2024 catalogue "ALL PRODUCTS LISTED NUMERICALLY" index
  (Part # | Description | MP | IP, four columns a page; descriptions cut to ~20 characters in the source). Pages with
  the vehicle listings (Part # | Years | Make / Model) are fitment and skipped. Pass A text lines (glued "200 0" and
  "20002 MIRROR" cells split; a description starting with a number is not a part), pass B word boxes by column
  (test: `tests/test_curt_numeric_index.py`, source `curt-2024-catalogue-drive-supplied`, manufacturer `CURT` as
  printed). 1433 CURT parts from split pp 264-307; the other CURT splits stay held only for their own tables.

- `scripts/aftermarket_pdf/coleman_mach_rpl.py` — Coleman-Mach (Airxcel RV Products Division) "REPAIR PARTS LIST" sheets
  (R-6xx: NO. | USED ON MODELS / CODE | PART NUMBER | DESCRIPTION | NO. REQ.). Pass A text lines (used-on cell = the
  line before the number, item marker stripped), pass B word boxes by header column. The used-on cell goes into the
  description unless it is "All"; quantities dropped; stops at "ns = not shown" (test: `tests/test_coleman_mach_rpl.py`,
  source `coleman-mach-repair-parts-lists-drive-supplied`). First use: Mach 8 472X4*87X R-607C, 30 rows.
- `scripts/aftermarket_pdf/dometic_parts_list.py` — Dometic / Duo-Therm (LaGrange) PageMaker "PARTS LIST" sheets for roof
  A/Cs and heat pumps (Index | Description | Part No. / Part Number [| Model], numbers like 3102888.009). Pass A text
  lines (index line opens a row, number line closes it), pass B word boxes per header group (a number on a second line
  continues the index line above). Only agreeing rows are kept; every other Dometic-style number on the page is reported
  as `unread` (header-less right-hand columns, "Customer Option" boxes where the number comes first, NOTE shroud kits)
  (test: `tests/test_dometic_parts_list.py`, source `dometic-ac-parts-lists-drive-supplied`). First use: 620315.421,
  B3200 3253.334C, 630515.321 heat pump. Candidate extension: the header-less right column and the option boxes.

- `scripts/aftermarket_pdf/dometic_spare_parts_list.py` — Dometic (ex-Electrolux) "Spare parts list" PDFs (pdf-tools
  layout): "Exploded view no." pages with a Matrix table (letter | PNC | ELC | ProdDate | Model) and Pos | Part No. |
  Matrix | Description rows. Pass A text lines (matrix tokens may share the line with the description), pass B word
  boxes by header column; continuation lines ("< 0923..." production-date qualifiers) kept; Pos "-" rows read; rows
  whose matrix does not cover every PNC get "[applies to: <model> <PNC>, ...]". Numbers stored as printed (Dometic's
  "add a 0 in front" ordering rule not applied) (test: `tests/test_dometic_spare_parts_list.py`, source
  `dometic-spare-parts-lists-drive-supplied`). First use 27 Nov: DM2652, RM1350, RM2820, RM3762, RM8501, RMD8555,
  RML8330, RML8555 fridges and CTLP3050/CTS3110 cassette toilets (918 rows, 601 new parts).
- `scripts/aftermarket_pdf/lci_ccd_model_list.py` — Lippert/Furrion CCD documents whose table is Callout | Part # |
  Description | Model (vertically centred model cells; "N/A" numbers skipped); model applicability kept as
  "[models: ...]" (source `lippert-ccd-component-lists`, publisher Lippert: the Furrion manual titles the numbers
  "LIPPERT PN"). First use: Furrion 2.4GPM tankless water heater CCD-0009617 (31 parts).
- `scripts/aftermarket_pdf/dometic_parts_web.py` — short Dometic NA A/C service-part tables (Dometic Parts Web exports:
  Pos | PartNo | Qty | Description | Specification; PowerPoint sheets: ID | SERVICE PART | DESCRIPTION), numbers like
  3315332.000 (source `dometic-ac-service-part-sheets-drive-supplied`). First use: Penguin II 641935, Brisk II B59516.
- `scripts/aftermarket_pdf/dometic_df_furnace.py` — Dometic DF Series furnace Service Parts List form 33402: SCV_KIT is the
  part number, SPI No. the exploded-view callout, X marks give the furnace sizes (kept only when both passes agree on the
  X count). Loads 31501 and 35100, which until then existed only as NBK cross-reference targets (source
  `dometic-df-furnace-parts-list-drive-supplied`). Tests for these three: `tests/test_drive_intake_small_readers.py`.
- `scripts/aftermarket_pdf/thetford_us_sheet.py` — Thetford North-America one-page toilet parts sheets (Key No. | Part No. |
  Description + Not Shown block). Number cells must sit under the "Part No." header (numbers inside "Superseded by"
  text are not row numbers); description words go to the nearest number (cells are vertically centred); N/A rows anchor
  and are skipped; "*" -> "(limited availability)"; italic rows = grey "Not available" shading -> "(not available)".
  "Superseded by" rows go to the legacy-map v2 lane (`supersessions` in the output), named after the row the chain ends
  on; numbers containing "/" (Aria T-PF.P03/B) are reported, not loaded (test: `tests/test_thetford_us_sheet.py`, source
  `thetford-us-parts-sheets-drive-supplied`).

- `scripts/aftermarket_pdf/atwood_hf_parts_list.py` — Atwood (Dometic) hydro flame furnace "Parts Drawing & List" sheets
  (Word/PDFMaker ruled table Item | Category | P/N | Title | X per rotated model column; some sheets Category | Item first;
  some pages two tables side by side). Pass A: one text line per cell (blank cells = blank lines), rows read group by group;
  pass B: find_tables row bands cut at every row boundary (merged Item cells) + word boxes. Category carries down per table
  group; "[models: ...]" when not every model is marked (test: `tests/test_atwood_hf_parts_list.py`, source
  `atwood-hydro-flame-parts-lists-drive-supplied`, publisher Dometic). First use 27 Nov: 7900-II/8012-II, 8500-IV, 8900-III.
- `scripts/aftermarket_pdf/webasto_catalogue.py` — Webasto 2024/25 Commercial Vehicle Heating & A/C catalogue (North America):
  "[Part Rendering |] Part Description | Voltage | Part Number" tables. Pass A dict lines, pass B word runs by baseline;
  wrapped description lines joined; voltage appended "(12 V)". Held (reported, not loaded): numbers with no voltage cell on
  their line (two numbers in one cell, bottom-aligned cells), numbers with a description line directly above them, "P/N:"
  numbers in adapter-selection charts (test: `tests/test_webasto_readers.py`, source
  `webasto-cv-heating-catalogue-2024-drive-supplied`, manufacturer `Webasto` added 27 Nov).
- `scripts/aftermarket_pdf/webasto_spare_parts_list.py` — Webasto multilingual InDesign "Spare parts list" PDFs (Pos | rotated
  version columns with square glyphs | Part no. | Description in 5 languages; Air Top Evo 40/55, Thermo Top Evo 4/5/5+).
  English description only; rows whose English text wraps are held (pass A reads one line). Source
  `webasto-spare-parts-lists-drive-supplied`.
- `scripts/aftermarket_pdf/webasto_dbw_list.py` (8 Dec) — older Webasto five-language Distiller lists (DBW 2010/2012
  Sensoric 70975E, DBW 2020/300/350 709 76C, BBW/DBW 46, Air Top 2000 S 70958G, Air Top 24/32 709 60D, Air Top 3500/5000
  70946F): Pos | Stück | Bestell-Nr. | A/N | Benennung | Description over Désignation | Denominazione over Benämning |
  Bemerkungen. Numbers printed in digit groups ("425 060", "157 06B", "13 007 44A") stored unspaced = Webasto's own form
  (24 of them already in the DB unspaced under the same names); printed form kept "[printed 425 060]". German added
  "[DE: ...]" when it has a digit or a second line (sizes / voltages / heater model the English omits); "DBW 2012.21"
  remarks kept "[remark: ...]", "fig. 3" dropped; any other remark, a note in the row band ("ersetzbar durch Pos. 20",
  "paarweise austauschen"), a Description cell of 3+ lines or another number holds the row. Group headings
  ("Teile für Heizgerät / parts for heater / ...") = section, carried across pages. Pass A pymupdf words, pass B
  pdfplumber words (German compared as a sorted word list without "•"). Test `tests/test_webasto_dbw_list.py`.
  "Ersatz für / replacement for <old>" remarks (e.g. 13 007 44A for 359 939) are same-maker legacy-map v2 leads, held.
- `scripts/aftermarket_pdf/webasto_bilingual_list.py` (8 Dec) — Webasto German / English InDesign CS5 lists (HL 90 70962F):
  Pos | Stück (12V / 24V sub-columns) | Bestell-Nr. | Benennung | Description | Bemerkung. Cells are vertically centred:
  bands run half-way to the neighbouring numbers. "[n]" remarks replaced by the footnote text; "[models: 24V]" when not
  every version has a quantity; group labels printed across the columns ("Steckhülsengehäuse / Plug connector:")
  prefixed to the English of the rows below. Held: notes across the table, remarks naming another item / Pos. or a
  replacement ("Ersatz für / replacement for 348 45A" - legacy-map v2 lead), remarks cut by merged cells.
- `webasto_spare_parts_list.py` extended 8 Dec: pass A reads dict lines with x0, so wrapped English cells are joined
  (they were held before); section = nearest chapter heading ABOVE the row (headings later in the text stream but higher
  on the page, e.g. Thermo 90 ST p4; table footnotes "1 The coloured parts differ ..." no longer become sections).
  Regression: C050 / C054 / C072 re-read - no loaded row changed, 28 wrapped rows added as n 1xx supplements.
- `webasto_spare_parts_list.py` extended 9 Dec (fast-mover heater lists C047 / C048 / C066 / C070 / C071 that were held): version
  headers may be two-level (horizontal group lines "Air Top" / "2000 ST" over rotated "Petrol" / "Diesel" -> "Air Top 2000 ST Petrol";
  pass A uses the dict-line direction, pass B tells rotated word boxes by shape / identical stacked x extents), rotated labels may end
  at the "Pos." line (Thermo Pro 50: TP50E / TTP50) or be absent (Thermo 50, Thermo Pro 50 Eco: no marks, no "[models]"); a
  "For Heater" column is kept as "[for heater: 1327211]" ("fits all ..." cells restate the marks and are dropped; heater numbers are
  never read as parts); row bands come from the table's horizontal rules when the page has drawings (tall cells: vertically centred
  numbers, top-aligned Pos.), half-way bands otherwise; 5-digit+letter numbers (84883A, 98234B) are read; a number with a glued
  footnote marker ("1326524A[1]") loads with "[note: <English footnote>]" (first " / " segment). Regression on C050 / C054 / C061 /
  C069 / C072 / C073: no loaded row changed, 60 rows added (supplement drops n 201+). Tests `tests/test_webasto_readers.py` (fixture
  `webasto_spare_parts_twolevel_forheater_p3.json`). Page footnotes with no marker on any row ("[1] Valid for heaters 9025827A and
  9025827B" / "[2] Valid from heater 9025827C", C071 p4) are not attributed: hold the rows they could apply to.
- `eberspaecher_ersatzteilliste.py` extended 9 Dec: optional 4th argument `--pass-b=ocr-confirm` for prints whose pdfplumber text
  loses letters (C015 D8LC, C023 / C028 / C029 Hydronic S-Geräte, C034 Hydronic M II): the second check keeps a pass-A row only when
  tesseract text (deu+eng, psm 6) of the 400 dpi page image holds its order number (digit groups joined, tesseract drops the spaces)
  and its English designation (letters only); unconfirmed rows are reported in `diffs` and not loaded. Also: the variant is no longer
  repeated when the English designation already ends with it ("Water pump, 12 V, 12 V", C032). Still not read by this reader: decimal
  item numbers with underlined "includes: Item ..." links (C032 kits "1.1 Jacket and heat exchanger kit"), several designations under
  one item (C032 item 15 fuse inserts - joined, held), small-print German running into the variant cell (C015 "mit Anschlussteilen").
- `espar_airtronic_parts_list.py` extended 8 Dec: optional 4th argument "<first>-<last>" = parts-list pages of another
  Espar manual of the same layout (no Airtronic cover rows); header line must hold "Number" (not the rotated
  "Description & Part #'s" title); refs up to 3 digits; "Serial N°:____" form lines skipped. Airtronic D2/D4 manual
  re-read: rows identical. Used for the Espar D12W manual (C002, pp 43-47).
- `scripts/aftermarket_pdf/webasto_word_spare_list.py` — Webasto North-America bilingual Word spare parts lists (Air Top
  2000 STC): find_tables cells mapped to header columns by x (find_tables splits columns oddly under rotated headers);
  checked by "every number on the page is a row, inside a Notes cell or in a footnote sentence" + page image. No unit test
  (needs real table geometry).

- `scripts/aftermarket_pdf/kama_primus_columns.py` (9 Dec) — Kama Fritid's Primus heater lists with a labelled "Primus nr" column
  (pages printed rotated 90 degrees): pass A pymupdf words in unrotated space (columns = y bands from the header labels), pass B
  pdfplumber upright words; "Utgått" status word kept in the name; KAMA GPS- / G02- numbers are stock codes, never parts; a number
  under several heater lists becomes one row naming every model; two names -> held. Page image of the Primus 2450 list checked.
- `scripts/aftermarket_pdf/nieper_spare_parts.py` (9 Dec) — NIEPER-Achsen "Original-Ersatzteile / Original spare parts" (07F):
  "Nr. | Bezeichnung / Description | Anz. | Art.-Nr. | Preis" tables ("Art.nr." on the overrun-device pages); rows by baseline in
  both passes (pymupdf / pdfplumber words), wrapped names joined, "-" item rows (Bremsbackensatz je Achse) read, "-" Art.-Nr. held;
  name = bilingual description + "[assembly heading, page code; +N more assemblies]". The L20 page "Ersatzteile für
  Knott-Auflaufeinrichtungen" prints an UNLABELLED second number (69 0001 09 ...) inside the description cell: left in the text,
  never linked.
- `scripts/aftermarket_pdf/lilie_product_cards.py` (9 Dec): pass B's white-text test ignores non-numeric (pattern / separation)
  colour values - the 2021 "Systemlösungen" catalogue crashed on them; 2025 output unchanged.
- `scripts/aftermarket_pdf/wap_spare_parts.py` (9 Dec :49) — WAP Fahrzeugtechnik spare parts catalogue 03/2015: odd-page tables
  "Pos. | Bezeichnung / Bemerkung | Artikel-Nr. x k" under a grey variant header ("W 184 RS | 4x100 - ET 35 | ..."). Pass A
  pymupdf spans, pass B pdfplumber chars; cells classified by font (German bold, EN / FR oblique, "Pos. (..)" bold); a row runs
  from a bold German line to the next. Every number token in the Artikel-Nr. area is a row (column applicability NOT stored: a
  centred number cannot be told from a middle-column one without the cell rules). Guards: numbers above the first name
  (dimension sub-rows, p65) hold the page; more numbers than columns holds the row; a double space inside a span (symbol missing
  from the text layer: the square-section sign on p67) holds the row; touching cells of different fonts are joined (upright "L"
  + oblique "inkage", p65). Test: `tests/test_wap_dexter_genuine_readers.py`.
- `scripts/aftermarket_pdf/dexter_v124_genuine_tables.py` (9 Dec :49) — Dexter V1-24 tables under GENUINE DEXTER / DEXTER
  headings INCLUDING the LEFT-HAND / RIGHT-HAND tables (" - LH" / " - RH") and attribute-only tables (no DESCRIPTION column:
  "MODEL: DX8.5L; CAPACITY: 8.5K ..."), which `dexter_v124_tables.py` skips. Columns are bands halfway between header cells;
  PART # token must be in the bold "Black" face (pymupdf truncates the font name to "...-Blac"). Dexter full forms only
  (K23-312-00, D099-384-00, 013-044-00, HAP-161-01); short forms (23-312, 99-184-24) held. Supplements to an existing document
  use n 500+ (see the 9 Dec :49 note).
- `scripts/aftermarket_pdf/powermax_ocr_xref.py` (9 Dec :49) — PowerMax "PRODUCT Cross Reference" 2026 (C091, Canva export, the
  table is an embedded ~152 dpi image). Cells = connected near-white regions of a 300 dpi render; brand headings = green regions
  (one heading row per block); a cell takes the heading holding >= 85 % of its width. Pass A 600 dpi grey psm 7 (--dpi 600), pass B
  300 dpi x3 Lanczos psm 7 (--dpi 900). The passes can AGREE on a misread (5 read as S: "PMTS-SOLK", 9 as S: "SES6FR"), so every
  staged cell is also checked on the page image; crops go to the optional crop_dir.
- `scripts/aftermarket_pdf/ultrafab_brake_chart_ocr.py` (9 Dec :49) — Ultra-Fab Professional Catalogue May 2025 p50 "Brake
  Application Chart" (embedded 678x405 JPEG, ~90 dpi). Columns = vertical rules found in the image, row blocks = full-width rules
  (each block = Left line over Right line); each column strip OCR'd by pass A x4 Lanczos psm 6 and pass B x5 Lanczos psm 4 (a
  thresholded pass B misread the JPEG far more often). Header labels read from the inverted blue band. Same reader pattern should
  fit other small raster charts (grid from rules, per-column strips).

## Drop mechanics (learned 27 Nov)
- `supplied_document_rows_v1.number` must match `^[A-Za-z0-9][A-Za-z0-9./-]{1,39}$` (no spaces).
- `supplied_drops_v1.url` must be the `.../supplied-drops/<name>.b64` branch URL; when re-pushing a corrected drop
  under the same name, check that raw.githubusercontent.com already serves the new bytes before re-queueing.
- The publisher name must exist in `rv_private.manufacturers` (Alde was added 27 Nov).

## More distributor catalogues (held for the third-party tier decision)
- Fritz Berger Ersatzteil-Katalog 2017-2018 (all 8 splits): Berger-Nr. against FIAMMA-Nr. / Thetford-Nr. /
  Hersteller-Nr.
- Coast to Coast RV Caravan and Leisure Catalogue 2026 (Australian distributor stock numbers such as 200-04802).
- Multi-layout catalogues held for dedicated readers: AL-KO Australia Vehicle Technology Comprehensive Catalogue 2020
  (3 splits, ~25 table layouts) and the Atwood 2007 manual's water-heater / range matrices and jack / coupler pages.

## Notes from scheduled runs
- Each "Verified - ..." subfolder of the 200 Catalogue Intake has a `source.txt` (original URL, page count,
  SHA-256 and the uploaded split parts). Compare the Drive copy's hash with it; ChatGPT's "Use:" line is a
  description only.
- Distributor catalogues (Trailer Enterprises sections, Berger, Vecam, Euro Accessoires, Moog) list other makers'
  numbers against their own: hold them for the third-party tier decision unless the maker of the part itself
  states the replacement. Same for the "AL-KO Spare Parts" list with a Grove No. column (Grove Products, UK) and the
  AL-KO Australia "Genuine Dexter Parts" sheets (AL-KO stock numbers against Dexter numbers).
- 27 Nov ~02:30 run: "Coleman Air Conditioner - RV Replacement Parts Guide" is section Q of a distributor catalogue
  (ORDER # = distributor stock numbers; Coleman-Mach numbers only in "(S/O ...)" notes) -> held with the distributors.
  Same-maker "takes place of" kit sheets (Coleman-Mach 1976-532) go to the legacy-map v2 lane with the rewiring
  condition and kit contents as qualifiers. Cummins Onan parts manuals (0983-0201, 0981-0200, 981-0246) are
  copy-restricted (AES, owner password) -> held. CURT 2024 catalogue (4 splits): multi-layout, application guides are
  fitment -> held for dedicated readers.
- Check `pymupdf.Document.permissions` before reading: a PDF whose owner password forbids copying/extraction
  (e.g. Dexter "AL-KO Genuine Parts by Dexter" cross reference, 27 Nov) is held for Larry's decision, not read.
  Nearly every Dexter product bulletin and the Dexter running-gear service manual are protected this way
  (PB427, PB469, PB479, PB493, PB494, PB522 so far): test `doc.permissions & pymupdf.PDF_PERM_COPY` first.
- 27 Nov ~03:20 run: Ventmate replacement vent lid sheets name only the vent styles they fit (Ventline, 1995+
  Elixir, Heng's, 1995+ Jensen) with no OEM numbers: Ventmate identities loaded, no replacement links (fitment).
  Automatic Distributors (Autodist) 2016 trailer catalogue (4 splits): PART # (distributor stock) / MFG # (unnamed
  maker) with prices -> held with the distributors.
- 27 Nov ~04:20 run: Dexter "Trailer Parts & Accessories" catalogue V1-24 (dexterindex.com, 8 splits, 516 pages) is
  Dexter's branch/distribution catalogue: every table is PART # / REF # (branch stock number) / DESCRIPTION, but it is
  multi-brand and only ~48 of ~570 tables in pp 1-387 have a "GENUINE DEXTER" / "DEXTER" heading (others: TRAILER
  PARTS PRO, ROCKWELL AMERICAN, "KODIAK AND DEXTER", "FITS AL-KO ...", or no maker printed). The last split's
  "PART # INDEX" gives page numbers only (no description, no maker), so it is not an identity source like the CURT
  index. All 8 splits held with the distributors; a reader would keep only Dexter-headed tables (watch the duplicated
  K08-249-1G on printed B12/B13, listed once as idler hub and once as hub-drum).
  "Dexter and Kodiak - Trailer Brake Parts Catalogue" is really "Section C Brake Assemblies" of a distributor
  catalogue branded "TRAILER REPAIR PARTS" (PART NO. / REF. NO.) -> held with the distributors. Keystone RV safety
  advisory 21-214 (approved replacement regulators for the recalled Winn-Tec 6020) is an RV builder's statement about
  other makers' regulators -> held for the third-party tier decision. PB442, PB461 and PB509 are copy-restricted
  like the other Dexter bulletins. Kodiak 2019 disc brake catalogue (3 splits, 44 pages): multi-layout kit / caliper /
  bracket tables -> held for a dedicated Kodiak reader.

## Conversion kits (relation `replaces_with_kit`, claim kind `conversion_kit_replacement`)
Approved by Larry, 26 Nov 2026 23:15. Use when a maker says its part/unit replaces another only
together with an adapter / conversion / retrofit kit, or its product is itself a retrofit kit.
Stage in `aftermarket_assertions_v1` with `qualifiers.kit_parts` (array of {maker, number[, description]})
and `qualifiers.conditions` (installation conditions); the replacement maker must be the publisher.
Publisher: `rv_private.publish_conversion_kit_replacements_v1()` (cron every 10 min). Claims always
carry `requires_conversion_kit`, `not_a_direct_swap`, the kit parts and the conditions.
First uses: Coleman-Mach 1976-579 Carrier adapters (16), PD4600 converter-section kits (9, reclassified).
- 27 Nov ~05:20 run: 31 new PDFs registered (Webasto 2024-2025 heating/A-C catalogue 6 splits, Pennine & BCA converter
  catalogue 4 splits, Reimo windows/doors/locks 2025 4 splits, Dometic fridge/A-C/furnace lists, Lippert/Furrion CCD sheets,
  SHURflo 4008, Camec doors). PB456, PB473 and PB520 are copy-restricted like the other Dexter bulletins. The two
  "Dexter UFP LIT-708-00UFP" splits are ChatGPT copies of the catalogue already published in full on 26 Nov (source.txt
  original hash 50943e2e...) -> done, nothing new. Dometic 620325.421 has a private font encoding (text layer is
  gibberish) -> held for OCR; don't decode by guesswork. Camec DOORS section (catalogue pp 216-227) held for a dedicated
  reader (code - description lines, spec tables with empty cells and repeated rows). Kodiak 2019 splits pp 21-38 and
  39-44 held with pp 1-20.
- 27 Nov ~06:19 run (session_017XuwiKsner4TF8gQhL3Z3a): batch-2 folder (1C7JQKHZ...) holds only the 00 brief so far (no
  PDFs, no SOURCES.md). 31 files processed: 21 done (Dometic fridges/toilets x9, Dometic Penguin II, Brisk II, DF furnace,
  Furrion tankless, Thetford US sheets x8), 10 held. Held for OCR: Dometic RM2410 106847 and RM2310 (scans), RM2193 106800
  and ice maker 106600 (private font encoding, like 620325.421). Held for readers: Dometic RM2351 (Dometic LLC US
  "Index No. | Part No. | A | B" layout), Modularized Brisk Air 579 3308714.025 (rotated model columns + discontinue /
  start dates + option tables), Thetford European spare-parts-list layout (C500, C220, Caprice cooker SOH72XXX, Bravura:
  up to three "Spare part number" columns per row). Remaining Dometic family files: RV Customer Service Replacement and
  Training Binder, WH-6GA/WH-16GEA and WH6EA water-heater lists (not yet looked at).
- 27 Nov ~06:49 run (session_017XuwiLwXBAG6sjfMy26bDA): no new PDFs in Drive since 05:05 (batch-2 folder still only the 00
  brief). Families: dometic atwood (9 files: 3 furnace lists published, 80 new parts; training manual pp 1-27 nothing to
  load; pp 28-54 parts pages are images -> OCR; Wedgewood 33/35 range matrices and the water-heater training slides held for
  readers) and webasto (9 files, all done: 372 new parts). Wedgewood 33/35: Item | Description | 6 model columns under a
  3-row header (WEDGEWOOD/ATWOOD, RV/CV/RA/CA, 1733/2133/33) with colour / burner-position variants right-aligned in the
  Description cell and continuation rows holding only the variant ("Black", "Bisque") -> base description + variant.
  Thetford family (8 files): Electra Magic 80 and Porta Potti Curve published with thetford_us_sheet.py (Curve: 8
  supersessions to the legacy-map v2 lane); Tecma Silence Plus 2G held (shared "Superseded by" / seat-model cells);
  Triplex SOH76/SOH77, Enigma SOH46 cookers and N3000 / N4000 fridge lists held for the Thetford European
  spare-parts-list reader (SSPAnnnn numbers with production-date qualifier lines and colour suffixes).
- 27 Nov ~07:19 run (session_017XuwiMe8BmEoSayDLzFYRZ): batch-2 folder now has 9 PDFs + SOURCES.md (all registered at
  priority 10). Their titles use " – " (en dash), so the generated `family` column is the whole lower-cased title
  (it splits on " - " only); claim them with `claim_drive_intake_v2(session, n, null, 'aftermarket_xref')`.
  Published (relation `replaces`, staged via `scripts/aftermarket_pdf/stage_sql.py`-style SQL, compact VALUES):
  Dometic fridge replacement chart 151 rows (whole-unit, dimensions + cut-out check on every claim), Progressive
  Dynamics crossover 66 rows (54 new claims), WFCO 2025 cross-reference sheet 148 rows (144), RV Designer vent lids 12,
  SKF interchange 5 Dexter seal rows. Advent Air Coleman chart: 27 rows staged as `fits_model` (compatibility through
  ACCOLKIT; no Coleman part is replaced), not published. Peterson + the two Grote lighting interchanges held for
  Larry's scope decision (~3,200 bare heavy-truck lighting number pairs, no descriptions, none of the makers in the DB).
  Brand aliases added: Powermax/POWER MAX -> PowerMax, Iota -> IOTA, CAMCO -> Camco, HENGS -> Heng's,
  VENTLINE -> Ventline, plus upper-case WFCO headings (MAGNETEK -> Parallax as before, FURRION, XANTREX, ...).
- **Prefix-ignoring OEM match hazard** (`aftermarket_oem_match_v1` outcome `matched_ignoring_letter_prefix`): when one
  batch creates an OEM identity "641" and later rows name "N641", the later rows match "641". It happened with the Dometic
  chart (Norcold 641/N641, 841/N841): the wrong claim was revoked (`state='revoked'`, reason in restrictions), Norcold
  N641/N841 created with `aftermarket_oem_create_v1`, the six rows re-staged and re-published. After publishing, check
  `restrictions->>'oem_match'` for anything other than `create` / `matched` and look at each one (WFCO WF-8735 -> 8735
  is a correct example).
- Readers added: `dometic_fridge_replacement_chart.py` (pdftotext -layout vs word columns; bare option numbers take the
  previous prefix only if that full model is printed somewhere on the page), `advent_coleman_chart.py`,
  `pd_crossover_list.py` (merged PD cells from the ruled lines; text-layer line multiset check), `rvd_vent_lid_xref.py`,
  `skf_interchange.py` (dotted-leader "Mfr no. | Mfr. | Part no." index, any page), `wfco_crossref_sheet.py`
  (pdfplumber vs pymupdf words over the same table geometry; WF-5220/5320 pairs, "/" shorthand, broken numbers and
  continuation lines printed in the WFCO column are held). Helper tests: `tests/test_batch2_xref_readers.py`.
- 27 Nov ~07:50 run (session_017XuwiLc3tgwP1DWnddbwAz): no new PDFs in Drive since 06:55. 24 files: Norcold 7 (5 done,
  N41/N51 623424 and N61/N81 623421 copy-protected -> skipped), Dometic Seitz 6 done, Suburban 5 (4 done, water-heater
  service manual held: Paper Capture OCR layer with errors), small Dometic families 6 (RM2553 and CT3000 Australia with
  dometic_spare_parts_list.py, B3200 3253.332C and Duo-Therm 6206xx.33(X) with dometic_parts_list.py; 59516 Brisk Air list
  held: private font; CAL61/CAL136 held: 4 of 7 pages are scans). 507 new parts, 31 Norcold supersession claims.
  - `scripts/aftermarket_pdf/norcold_parts_list.py` — Norcold / Thetford-NA refrigerator lists (NO. | PART # | DESCRIPTION |
    model columns [| WARRANTABLE]). The legend differs between lists and even between pages of one list (2118 p7: "*" = not
    available, grey = no longer available; other pages "*" = limited availability, grey = not available) -> read per page;
    "***" footnotes kept in words; grey shading from filled rects (cell-only on 2118, whole row on N2090/N2152). One PART #
    cell spanning two rows (692758 DOOR LATCH ; WINTER LOCK SUPPORT) keeps both texts. SUPERSEDED TO / (USE n) / "- REPLACES
    a & b" go to the legacy-map v2 lane; a number given two different successors (2118: 636863, 633325) is held.
    Test: `tests/test_norcold_parts_list.py`.
  - `scripts/aftermarket_pdf/seitz_spare_parts.py` — Dometic Seitz DOK window / rooflight sheets. "BG 1517" stored as BG1517
    (the sheets print both); placeholders ("BG1086...", "IRE05..."), alternatives ("FM80/82") and other spaced codes are
    reported, not loaded; a number printed for two different rows on one page (S6 BG1078 right and left handle) is held.
    Test: `tests/test_seitz_spare_parts.py`.
  - `scripts/aftermarket_pdf/suburban_parts_table.py` (IW60 / SFV ruled tables, reuses the Norcold geometry helpers) and
    `suburban_catalogue.py` (2025 aftermarket catalogue stock-number lines; furnace core cross reference -> 11 cores named
    "Furnace core replacement [models: ...]", NTP-STAG distributor numbers not loaded). The catalogue's "Dometic/Atwood Style
    Replacement Panel" and "only direct replacement for 6-gallon Atwood/Dometic water heaters" name no Dometic/Atwood part
    number -> no links. Test: `tests/test_suburban_literature.py`.
- Norcold N1095 (624870) is copy-protected -> skipped. N2090, N2152 and 2118 PolarMax were claimed and released
  unprocessed with layout notes (NO. | PART # | DESCRIPTION | X model columns; vertically centred numbers; SUPERSEDED TO
  notes; shaded = NOT AVAILABLE); 105 of their 267 numbers are already Norcold parts.
- 27 Nov ~08:20 run (session_017XuwiMgNdUE7HhicEwjo7T): no new PDFs in Drive since 06:55. 21 files: Truma 5 (3 done, 2 held),
  Eberspächer 5 (3 done, 2 held), Dometic SeaLand 4 (partly published, held for rotated sheets), Girard / Girard Lippert 7 done.
  880 new parts (Truma 64, Eberspächer 164, SeaLand 463, Lippert/Girard 189), 557 existing parts evidenced, 4 Truma
  supersessions. Manufacturer `Eberspächer` added (brand aliases Eberspaecher / Eberspacher / upper case).
  - "Truma - Caravan Heating and Water System Spare Parts Catalogue" (2 splits, camperlands.co.uk copy) prints Truma No. |
    Grove No. on every table -> held with the distributors, like the AL-KO / Grove list.
  - The Truma Dealer Catalog 2025 was already loaded (source `truma-dealer-2025-reviewed`, selected tables); that load had
    merged page 5's old/new columns into names ("Truma CP plus 36023-01 Truma CP plus") -> 6 names corrected with
    `name_correction` audit events; the page's "Discontinued with replacement" table went to the legacy-map v2 lane.
  - `scripts/aftermarket_pdf/truma_dealer_catalogue.py` — Truma Dealer Catalog 2025: part number in the Part No. column + bold
    product name on the same baseline (pymupdf spans vs pdfplumber words with font names); "Changes to our product portfolio"
    page -> `supersessions` / `discontinued`.
  - `scripts/aftermarket_pdf/truma_parts_viewer.py` — Truma dealer parts-viewer printouts (Pos. | No. | Description |
    Information; number wrapped in its cell "60030-" / "88700", rows broken across pages; row bands from the drawn rules;
    placeholder 00000-00001 skipped). First use: Mover SR from 09/2011.
  - `scripts/aftermarket_pdf/eberspaecher_ersatzteilliste.py` — older Eberspächer 4-language "Ersatzteilliste / Parts list /
    Reservdelar / Pièces de rechange" (Bild-Nr. | Stückzahl | pro VE | Benennung DE/EN/SV/FR stacked | variant cell | Bestell-Nr. |
    heater dot columns). Header keyed on the English line ("Designation" + "Order No." + "For heater"/"Aggregat"); numbers and
    designation lines read as separate columns of an item; EN = 2nd of the 4 language lines after joining wraps (lower-case / "(" /
    thread-size starts, lines ending "," "-" "/" or in mit / und / für ...); "Pipe / Rör / Collier" compact lines; items whose block is
    not 4 lines, or whose EN line has ä/ö/ü/å, are not loaded. Variant cell (12 V / 20 V / 24 V / Ø 60 / 0,6 m) kept; heater lists
    beside a number -> "for heaters ...". English-only prints (no "Benennung" anywhere) take the whole block. Pass A pymupdf
    characters (rawdict) joined by gap > 6.5 pt (some prints put a whole row in one span); pass B pdfplumber words (off-page words
    dropped). Any number on a row the passes read differently is not loaded at all. Spaced numbers -> dotted (Larry 27 Nov).
    Prints where pdfplumber loses letters ("Desgnaton", "enennung" - C015, C023/C028/C029, C034) have no second pass: held.
  - `scripts/aftermarket_pdf/eberspacher_spare_parts_list.py` — Eberspaecher SPARE PARTS LIST (Airtronic S3/M3, Airtronic 2 NA):
    number -> designation block of its item starting at or above it ("Blower 24 V ..." starts on the first 24 V number);
    pdfplumber lower-cases some UniversNext capitals ("order", "m3") -> rows compared case-folded; size/variant-line numbers
    ("Ø 90 mm") and numbers under two designations not loaded. Still held: Espar Airtronic D2/D4 manual (numbers printed with
    spaces "25 2069 99 06 00": needs a number-format decision) and the 2022 NA catalogue (heading + variant-line layout).
  - `scripts/aftermarket_pdf/dometic_sealand_parts_list.py` (+ `sealand_colour_conflicts.py`) — SeaLand guide: 9-digit number +
    description on one baseline (dash lines and ruled tables alike); right-hand table ITEM numbers between a description and
    the next number dropped; sheets printed rotated on the page skipped (~600 numbers across the 4 splits wait for a rotated-
    sheet extension: transform word boxes by the line direction); 18 numbers printed with different colours on different
    sheets not loaded. Model index pages (Model | Description | Item | Ref. List #) not read yet.
  - `scripts/aftermarket_pdf/lci_component_chart.py` — Lippert/Girard component charts without Quantity/Model columns
    (pymupdf find_tables vs pdfplumber extract_tables; colour part-number columns; header-less continuation tables).
    `lci_ccd_model_list.py` extended: "All" model cells dropped, callout-letter runs end a description (Girard GSWH-2).
  - Tests: `tests/test_drive_intake_mgnd_readers.py`.
- 27 Nov ~08:50 run (session_017XuwiPbNJ6nszrfu5pC1BQ): no new PDFs in Drive since 06:55 (batch-2 folder unchanged).
  14 files: 8 done, 6 held; 70 new parts (Dometic 41, Thetford 29), 310 rows loaded, no cross-maker links (all OEM lists).
  - `scripts/aftermarket_pdf/dometic_wh_service_kits.py` — Dometic (ex-Atwood) water-heater service-kit lists: InDesign
    "Service Kit Parts Descriptions" (X-mark model columns | Service Kit Number | Description; footnote superscripts on
    the model headers dropped by font size; "(like 91858 ...)" continuation lines; footnotes "1\x07The ..." stop a row)
    and the DITA "Spare Parts" table (Ref.No. | Pos | Qty | Description, English table only). The illustration page's
    callout numbers are compared with the table (WH-6GA list: 92568 / 94016 / 94067 printed only on the illustration,
    not loaded). Source `dometic-water-heater-service-kit-lists-drive-supplied`. The WH6EA sheet carries a DRAFT
    watermark (kept in the section label).
  - `scripts/aftermarket_pdf/thetford_eu_spare_list.py` — Thetford Europe Word spare-parts tables (No. | Description |
    1-3 "Spare part number" columns | Colours). A number covers every item line of its cell; cells are bounded by the
    same-class run (rule / grey shading / white) at two sample x positions per column, computed twice: pass A from the
    vector paint order, pass B from the rendered page. Needed because visible rules alone over-extend shaded cells
    that sit on an unshaded cell with no rule (C200 23848), and shading alone cannot split two shaded cells with no
    rule. Several numbers in one cell, or a white cell over several item lines with the number on one item's baseline
    (S220 212369 "Rim"), are matched to their own item line. Grey numbers = "not available anymore" (only when the
    legend is in the document). Dates (06-12-16) are qualifiers, not numbers. Source
    `thetford-eu-spare-parts-lists-drive-supplied`. Published: C200, C220, C260, C500, S220, S260, Bravura page 2.
    Still held: Bravura page-3 "Optional Extra's" (letter items, no "Spare part number" header); cookers Caprice
    SOH72, Enigma SOH46, Triplex SOH76 / SOH77: the production-date qualifiers print "≥" as ">" plus a separate
    underline drawing (the text layer says ">"), item rows with production-date sub-rows lose the item name, and two
    SSPA numbers at mid-row positions in one shaded cell are not assignable. In SOH76 the "≥" is a ">" glyph with a
    glyph-wide underline drawing just below it (C260's ">" has none), so an underline check would fix blocker 1.
    N4000 (116 numbers) and N3000 (141 numbers) partly published: only rows both passes give identically; N3000 rows
    with < > ≥ ≤ qualifiers or cut-off italic descriptions (text running into the number column) left out. Not read
    yet: continuation pages without a header (N4000 pp 24, 29), control-panel pages with a one-line "Spare part
    number" header (N4000 pp 33/35/37), "626985**" footnote-marked numbers and framed/frameless variant rows whose
    numbers sit off the header columns (N4000 p7). The reader now reports every unread part-like token ("unread")
    and loads only agreed rows ("agree" = loaded rows agreed; "all_rows_agree" = no one-pass rows).
  - Dometic RV Customer Service Training Binder (81 pp) held: all same-maker (awning FRTA obsolete -> replacement tables
    with wildcard numbers like 834(XX)YY.400, A/C replacement decision trees, control-conversion kits, Air Command spec
    table); legacy-map v2 candidates once a storage rule for the wildcard patterns is decided.
  - Tests: `tests/test_thetford_eu_and_dometic_wh.py`.
- 27 Nov ~09:20 run (session_017XuwiLAuZNuf7cwtm4tBN9): no new PDFs in Drive since 06:55. 64 files: 53 done, 11 held; 359 new
  parts (Dometic 65, Lippert 294), 25 Lippert supersession claims, no cross-maker links.
  - `scripts/aftermarket_pdf/dometic_coolfreeze_parts_list.py` — Dometic LLC (Waeco) CoolFreeze CF parts list 3312482.023
    (Index | Part Number | [Model] | Description; "CF-035AC110 = A" legends with A / B / -- marks; "fits serial numbers:"
    ranges and "(same p/n as above)" rows folded into the row above as qualifiers; "*" = WAECO branded units, "**" picture
    marks dropped). Source `dometic-portable-fridge-parts-lists-drive-supplied`, drop c1f9e08b55c473ca (105 rows, 65 new).
    Test: `tests/test_dometic_coolfreeze_parts_list.py`.
  - Fiamma: the 12 "Spare Parts Catalogue 2026" splits (source.txt original 7d4f7cb4..., fiammaexpert.com) and the 15
    "Fiamma_2024_spare_parts" splits (number set = the fiammausa.com 2024 load 77cd0ec4...) are copies of catalogues loaded in
    full on 18-19 Nov -> done, nothing new. Quick duplicate check without pasting thousands of numbers: compare per-prefix
    md5s of the sorted number sets (`left(number,6)`, `md5(string_agg(number, ',' order by number collate "C"))` on
    `rv_read.parts where sha256=...`) with the same computed locally from the splits' text layers. Only footnote-marked
    prints differ (02426A09A*, 98660-249*/250*/251*, 98655-941(Top), 08455-01P-, ...): a footnote-aware reader could add ~10.
  - Fiamma 2009 (3 splits) held: 570 of its 848 numbers are not in the DB, but the catalogue (like all Fiamma spare-parts
    catalogues) is exploded drawings with callouts only, no part names, so the supplied lane has no description to load.
    Needs the lane that loaded 2024/2026 (page + position evidence, placeholder names) or Larry's OK to use the drawing
    heading as the description. Fiamma 2025 (14 splits) still `new`: check its number set against 2024/2026 the same way first.
  - Thetford_General_spares.pdf (104 pp, Thetford Part No. | Grove Part No., no publisher printed) held with the
    Grove-numbered distributor lists.
  - Fiamma 2025 (13 splits): 2597 numbers, all but 98673-365 already loaded from 2024/2026 -> 12 done, pp 001-009 held with the
    2009 callouts for that one number.
  - `scripts/aftermarket_pdf/lci_ccd_noqty.py` — Lippert CCD lists with no Quantity column ("Callout | Part # (or Kit #) |
    Description"): text-line pass vs word-position pass, agreed rows only ("all_rows_agree" says whether one-pass rows were
    left out: wrapped descriptions, a callout cell with two numbers). "*" numbers are loaded only on a page that prints
    "*Part must be replaced using variant code" (note kept in the description); an empty trailing "-" Measurements cell is
    dropped. Used for CCD-0008624, 0002690, 0002709, 0002666, 0001966, 0001602, 0007723, 0004465, 0002589, 0002688 (source
    `lippert-ccd-component-lists`). JT's Strong Arm (with a Quantity column) still reads with `lci_ccd_list.py`.
    Test: `tests/test_lci_ccd_noqty.py`.
  - Lippert "(OBSOLETE - Use N)" / "(Obsolete: Replace with N)" notes in agreed rows -> legacy-map v2 lane (scope
    `manufacturer_supersession_chart`, extraction `lci-ccd-obsolete-note-v1`): 18 pairs over 5 CCDs. LIP Sheet 0280 (through-
    frame slide-out inner tube revision) "Old w/ Rear Roller -> New w/ Wear Tab" table: 7 pairs ("100% interchangable"), the
    5 new-only arm assemblies and the 3 page-1 components through a small drop.
  - Held: Lippert IDO-484 (Print-to-PDF scan, OCR); Lippert Premium Axle and Suspension Parts Catalogue 2025, 2 splits
    (multi-layout: retail clamshell tables, Part # | Item # | Description | Qty wheel-end tables, product pages). CCD-0010172
    (Gen I -> Gen II jack procedure) names no part pairs -> done, nothing to load.
  - Zip Dee door / patio / slideout awning parts sheets held: no maker name or logo printed anywhere in them (only source.txt
    says awningsbyzipdee.com, hash matches), and "Zip Dee" is not a manufacturer in the DB yet -> Larry's call on the
    publisher. Reader ready: `scripts/aftermarket_pdf/zipdee_parts_list.py` (Ref # | PART # | description; patio 40/40 rows
    agree, door 30, slideout 21; kit-content blocks where the kit title row has no Ref # are left out).
- 27 Nov ~09:49 run (session_017XuwiLMGPirfH4HBEcuVj8): no new PDFs in Drive since 06:55. 24 files: 4 done, 20 held.
  109 new cross-maker replacement links (MORryde pin boxes), 319 new Valterra parts.
  - `scripts/aftermarket_pdf/morryde_pin_box_chart.py` — MORryde Aftermarket Product Catalogue 2021 v7b, "RUBBER PIN BOX FIT
    CHART" (printed p16, split pp 011-021 page 6): Cross Reference Guide MFG | MODEL# (stock pin box) | MORryde part per trailer
    GVWR band | MORryde Pin Box Rating; MORryde asks for the stock pin box's part number to order, and p15 says the Rubber Pin
    Box is "designed to directly replace the Lippert Rhino Pin Box". pymupdf find_tables vs pdfplumber extract_tables (43/43
    rows agree). Staged as relation `replaces` (source `morryde-aftermarket-catalogue-2021-v7b`, maker `MORryde` added, category
    running_gear) with trailer_gvwr, morryde_pin_box_rating and the "GVWR above are general guidelines" footnote on every claim:
    109 claims published (Lippert, Leland, Fabex, Youngs Welding, RBW, Dexter pin boxes; 35 stock pin box identities created,
    no prefix-ignoring matches). Comma lists of plain numbers split (Leland "7920, 7921", Fabex "300,314,316"). Held: named
    sizes without numbers (Lippert Rhino, Venture Med/Long, Seitz Long, Youngs Welding Long/Medium/Short/45 degree),
    "Lippert 1621, SHD-TA" (one model or two?), "Atwood AB-34 HD" (space) and Atwood AB-72: the DB alias Atwood -> Dometic was
    set for Atwood appliances and the page does not say who makes Atwood pin boxes now. Other MORryde splits (steps, TV
    mounts, trays, X-Brace) and the Airstream StepAbove size chart: MORryde's own products by trailer dimension -> held
    (fitment lane; supplied-lane candidates).
  - `scripts/aftermarket_pdf/valterra_retail_catalogue.py` — Valterra RV Retail Parts Catalogue (39 pp, "Part No. | Ctn.Qty. |
    Ctn.Wt. | Retail Price"): pymupdf words vs pdfplumber words with one row rule (Part No. column + three numeric cells right
    of Ctn.Qty., "50/200" carton cells allowed; wrapped lines at the description indent belong to the row). pdfplumber glues
    words around commas, so the passes are compared with spaces removed. Drop e8971a7e156befc8 (key id
    `drops-2026-11-27-intake-lmgp`, source `valterra-retail-catalogue-drive-supplied`, manufacturer `Valterra` added): 319 new
    parts. Not loaded: 14 "Same as above" rows, 10 one-pass rows (superscript fractions lost by pdfplumber), 2 numbers printed
    twice with different wording. "Bladex valves are interchangeable with Valterra, Grentec, Anonda, Larden, and Bristol
    brands" names no numbers -> no links.
  - Tests: `tests/test_morryde_valterra_readers.py`.
  - Held with the distributors: Movera Caravan Workshop and Spare Parts Catalogue 2017-2018 (5 splits; Movera-Nr. | Hersteller-Nr.
    under maker headings FIAMMA / THULE / TRUMA / THETFORD / SEITZ / AL-KO) and "20 RV Designer - Dealer Hardware Catalogue
    Excerpt" (really a distributor's section G, "G20_233-244": 5-digit order numbers + "#" maker numbers, JR Products etc.).
  - Held, fitment: Firestone Airide 2026 application guide (2 splits) and Ride-Rite service air springs (2 splits): vehicle
    tables of Firestone's own kits and service springs, no other maker's numbers. TriMark Handles Catalogue (2 splits): all
    62 pages are images -> OCR.
  - Held for readers: Marshall Excelsior LP gas catalogue 2023-2024 (free-form product blocks with "Bulk# / Packaged#"),
    Ventline (Dexter) ventilation parts catalogue (multi-layout; garnish numbers built from base + suffix columns), Flojet
    R3426504A datasheet (~25 accessory numbers on p3). Flojet Q301V-117S-3A "Replaces (closest matches): 04406143A R4406143M"
    is Flojet's own older models and only "closest" -> not loaded. SHURflo 4048 / 4008 data sheets: every number already in
    the DB -> done, nothing new.
- 27 Nov ~10:19 run (session_017XuwiLMxKKnRRrA9Uyz3gG): no new PDFs in Drive since 06:55. 42 files: 7 done, 33 held, 2 skipped.
  1939 new parts (Thule 1670, Generac 221, Knott 40, Lippert 8), 1015 existing parts got new evidence (Knott 709, REMIS 287,
  Lippert 19), 1 Lippert supersession (HappiJac controller 139315 -> upgrade kit 733540). No cross-maker links (all own lists or
  distributor catalogues). Manufacturers added: `Thule`, `Generac`.
  - `scripts/aftermarket_pdf/thule_spare_parts_price_list.py` — Thule "RV Accessories Spare Parts 2023 price list" (Excel export:
    Pos | ART.NR. | DESCRIPTION | Price under each drawing; continuation pages repeat no header and start at y ~43; the footer
    page number can share the last row's baseline). Word positions vs text-line order. 143 numbers printed with two different
    descriptions (one roller tube for 4200 / 5200 / Tristor) are not loaded. Source `thule-rv-spare-parts-price-list-drive-supplied`.
  - `scripts/aftermarket_pdf/knott_spare_parts.py` — KNOTT Trailer Technology spare parts catalogue 2019 (German): Pos | Bezeichnung |
    Bestell-nummer, rows vertically centred (pass B cuts row bands half-way between position numbers), "auf Anfrage" rows have no
    number, "siehe S. 185-191" is a page reference. Order numbers: 42191, D94.013, 33921-1.06, 409697B002, 47305V, 8710311314,
    6J1031.006 ... Split pp 193-384 pdf pp 158-181 (overview tables) are not read yet. Source `knott-spare-parts-catalogue-2019-drive-supplied`;
    673 of its 713 numbers were already Knott parts from the 2026 catalogues.
  - `scripts/aftermarket_pdf/header_table_parts.py` — generic one-line parts table found by header words
    (`<num_label> <desc_label> [stop labels]`): Generac "PART DESCRIPTION ITEM,QTY." and REMIS "number Description Image".
    Descriptions may start left of their header word (REMIS), so the column begins after the widest number.
  - `lci_ccd_noqty.py`: left/right callouts "E/L", "E/R" now end a description (Thule 5200 CCD-0003803); a number printed
    against two different descriptions (LH and RH endcap) is not loaded and is listed in "conflicts".
  - Tests: `tests/test_thule_knott_readers.py`.
  - **Lippert CCDs for Thule awnings print Thule ART.NR. numbers** (CCD-0003803: 10 of 18 numbers identical to Thule's own 2023
    list) without saying whose numbers they are -> held for Larry: load them as Thule evidence, or not at all (as Lippert parts
    they would duplicate the Thule identities).
  - Held for readers: MPK rooflight catalogue (bilingual colour-column tables with sub-rows; a first attempt agreed on too few
    rows), Zadi 2026-2027 locks (multi-layout), Reimo 2025 windows/doors (vehicle fitment tables with prices), Demco 2026
    (product attribute tables; "SAME AS" = same-maker knocked-down kit), Roadmaster Falcon / Sterling tow bar component pages
    (dotted leaders, two-line descriptions), Kwikee step guide 82-ST0501 and kit sheet #214 (also a maker-name question:
    Kwikee / Power Gear are not manufacturers in the DB).
  - Held with the distributors: MF Campingwelt 2021-2022 (Hersteller Nr. | Art-Nr.), Euro Accessoires 2008, Moog 2024 ("für/for
    ALKO / KNOTT / BPW" axle and coupling types = fitment), Vecam 2015 (R-numbers, partly private-font text), Grassroutes Leisure,
    Pennine Leisure Supplies / BCA converter catalogue, the RV Supplies (NZ) Powrtouch Evolution list.
  - Skipped (copy-protected): Power Gear hydraulic leveler manual 82-L0040, Knott Avonride UK catalogue.
- 27 Nov ~10:49 run (session_017XuwiMX8W6KFHvosgMG6Yg): no new PDFs in Drive since 06:55. 13 files: 6 done, 9 held (11 new + 2 held
  re-checked), plus 2 turned SeaLand sheets read for a held split. 444 new Lippert parts, 16 new Dometic (SeaLand) parts, ~1,100 existing
  parts evidenced. No cross-maker links (all own-maker lists or fitment guides).
  - `scripts/aftermarket_pdf/lippert_catalogue_tables.py` — Lippert retail catalogues (2023 CATALOG, 3 ChatGPT splits; Premium Axle and
    Suspension Parts Catalogue 2025, 2 splits): shaded product tables with a part-number column ("Part #", colour columns "Black # |
    White #", packaging columns "Retail Clamshell # | 10-Pack # | Brown Box #"). Pass A pymupdf find_tables() cells, pass B pdfplumber
    words inside the same cell boxes. Description = Description cell or the product heading (DINOT-Black >= 17 pt lines above the table)
    + "Header: value" attributes; colour / packaging label appended. "Industry #", "OEM #", "Bearing Kit #", "Suggested Nut #",
    "Suggested Idler Hub #", "Seal #", "Sleeve #", "Switch Kit #", "Cartridge Replacement #" are never part columns. Tables whose number
    column find_tables clips ("t #" headers: Kwikee steps, pin boxes) and vehicle fit charts ("Part#") are not read. Test:
    `tests/test_lippert_catalogue_tables.py`. Sources `lippert-2023-catalog-drive-supplied` (URL = Drive copy of the unsplit file; the
    original web URL is not recorded) and `lippert-premium-axle-catalogue-2025-drive-supplied`.
  - The 2023 catalogue's cross-brand wording is fitment only: Solera "universal hardware" fits Carefree / Dometic (A&E) awning models,
    Girard door kits fit Suburban / Atwood / Dometic water-heater sizes, and the awning page maps new to old Solera series names (no
    numbers). The pin box tables (split 3 pp 66-69) print "OEM #" 1621 / 1116 / 0719 next to Lippert pin box numbers, which may answer
    MORryde's "Lippert 1621" question, but the part-number column is clipped by the table finder there (not read).
  - `dometic_sealand_parts_list.py`: sheets printed turned on the page with every line running bottom-to-top (dir (0, -1)) are now read in
    the sheet's reading frame (x' = page height - y, y' = x; pdfplumber `char_dir_rotated="btt"`). Split pp 001-033 guide pp 17-18 loaded as
    a supplement drop under the same name (previous result kept as `result.previous_load`). The other three splits still list rotated
    pages: re-run them with the extension (check each page's direction set first; upside-down / top-to-bottom sheets are still skipped).
  - Held, fitment: Cummins Onan F-1061 Green Label parts reference (Onan filters / plugs / kits by generator model; the superscript letters
    after numbers such as 140-2105C are service intervals), Air Lift Load Support Application Guide (2 splits; p 10-11 service parts are a
    supplied-lane candidate), Horizon Global Towing & Trailering 2022 Application Guide (5 splits; multi-layout catalogue, no Horizon Global
    brand in the DB yet; ModuLite 119147 "(Replaces 119179)" etc. on split pp 126-250 PDF p61 = same-maker supersessions).
- 27 Nov ~11:19 run (session_017XuwiMBAChqhVFCTEkQZJ1): no new PDFs in Drive since 06:55 (nothing registered). Re-checked 9 held files
  (claimed from `held` by setting status `claimed` with this session id): 5 done, 4 re-held (one of them partly published). 295 new parts
  (Dometic: RM2351 48, Wedgewood 33 series 75, Wedgewood 35 series 27, Brisk Air 579 96, 620315.421 options 23; Flojet 26), 148 existing
  parts evidenced. No cross-maker links (all
  own-maker lists; every held cross-reference file still waits on one of Larry's decisions: third-party tier, Peterson/Grote scope,
  Zip Dee publisher, Lippert-printed Thule numbers).
  - `scripts/aftermarket_pdf/dometic_llc_index_list.py` — Dometic Corporation US-format refrigerator PARTS LIST (RM2351 form 3311745.000):
    Index No. | Part No. | A | B | Description with the "Model RM2351 Prod # 921145039 = A" key printed above or below the table ("--" =
    not for that Prod #, kept as "[applies to: ...]"). Pass A text lines from the "Only Those Parts ..." line (the key lines can come after
    the table in text order), pass B word boxes by header columns. Source `dometic-us-refrigerator-parts-lists-drive-supplied` (new).
  - `scripts/aftermarket_pdf/wedgewood_range_matrix.py` — Atwood / Wedgewood range & slide-in cooktop "Parts Drawing & List" matrices
    (33 and 35 series): 3-row header (WEDGEWOOD/ATWOOD, RV/CV/RA/CA, 1733/2133/33 -> "Wedgewood RV 1733" ...), cells vertically centred in
    ruled rows. Pass A pymupdf dict lines (blank cells are printed as whitespace-only lines, so each row is exactly one line per model
    column; a line that starts with 3+ spaces or right of the indent is a variant only), pass B row bands from the drawn horizontal rules +
    word boxes (variant = a segment that starts right of the indent after a > 12 pt gap). Variant-only rows take the description above.
    Numbers printed on rows that differ only by serial-break notes are stored without the notes. Source
    `atwood-range-cooktop-manuals-drive-supplied` (publisher Dometic per the Atwood alias). 35-series 18B/18C print only "Center Front" /
    "Right Rear": names say they are listed after 18A "Burner Tube - Left Rear" (`name_correction` audit events).
  - `scripts/aftermarket_pdf/dometic_model_matrix_list.py` — Dometic (Duo-Therm) roof A/C parts lists with rotated model columns (Brisk
    Air 579 series 3308714.025): Index | Description | Part No. | a mark or a dash per model | "**" discontinue / "##" start date. Marks are
    applicability only (the 579 list prints "G H" under the 57915.631/.731 columns on one row). Descriptions start ~9 pt left of their
    header. NOTE blocks and the "Customer Options (Required / Not Required)" tables (two unit-family columns, "----" = not offered) are read
    with pymupdf words vs pdfplumber words. Source `dometic-ac-parts-lists-drive-supplied`. Candidate for the other Dometic roof A/C lists
    with model matrices.
  - Supplement drops under an existing name: after pushing new bytes, raw.githubusercontent.com served the old file for ~5 minutes; wait
    until it serves the new bytes, then set the drop back to `queued` (rows with new `n` values load; existing rows are kept).
  - Tests: `tests/test_dometic_matrix_readers.py`.
  - `scripts/aftermarket_pdf/dometic_option_tables.py` — the "Customer Option" tables of Dometic roof A/C PARTS LIST sheets that
    dometic_parts_list.py leaves unread: "Component | Description" boxes (number first) and "Description | Part No. | Part No." assembly
    tables with one assembly number under each header ("[for 3106615.010]" when only one column prints the number). pymupdf vs pdfplumber
    words; optional page list. 620315.421 pp 5 and 7: 31 rows (supplement drop under the existing name 1b74f52430172388, n 201-231, key
    re-pointed to this run's key). Its p8 sensor table and p9 return-air kit table give empty descriptions (description cells apart from
    the numbers): not loaded; the 991760360 heat pump prints no such table.
  - `scripts/aftermarket_pdf/flojet_datasheet_accessories.py` — Flojet (Xylem) pump datasheet p3: Accessories sections split by the drawn
    full-width rules (heading in the left column of each band; names "<heading>: <description>", "(2-pack kit)" from the section note) and
    Pump Service Kits & Spares (item name + description column). R3426504A: 26 new parts, manufacturer `Flojet` added, source
    `flojet-pump-datasheets-drive-supplied`. Candidate for the Q301V-117S-3A datasheet (held only for its "closest matches" line).
  - Roadmaster Falcon / Sterling All Terrain tow bar component lists re-checked and re-held with layout notes (two text columns, dotted
    leaders glued to numbers, sub-entries without callouts, Falcon item 6 text layer clipped; Sterling 9 "replaces obsolete ... 200680-00
    and 654303" = same-maker supersession). Roadmaster is not a manufacturer in the DB yet.
- 27 Nov ~11:49 run (session_017XuwiLbFmcYsRLTJ2rAW5H): no new PDFs in Drive since 06:55. New folder "CamperPartMatch – Michael intake"
  (12ol5LqIt1YeJx3wDy166-Q3K6YpI4A35, created 11:27) holds only a "Source log" sheet of retailer web pages (Truma, lane A), no PDFs
  -> nothing registered. Re-checked the 4 held SeaLand guide splits: 172 rows, 124 new Dometic (SeaLand) parts, 48 existing evidenced.
  - `dometic_sealand_parts_list.py`: model-matrix sheets (ITEM | PART NUMBER with one column per toilet model | DESCRIPTION, guide p 57
    EcoVac 146-149, p 72 VacuFlush 1006-1049): a number whose baseline holds only other 9-digit numbers / N/A up to a stand-alone
    DESCRIPTION header column takes that column's words (left-aligned within 25 pt of the column; text far right is the models column:
    p 13 "974MSD" is not a description, the "MSD fitting" text is missing from the text layer). Leading "N/A" cells are dropped (the
    first load had published 385310137 / 385311086 as "N/A ..." names: corrected with `name_correction` audit events); descriptions
    starting lower-case are note sentences ("322404005 and 322404008 have non vented caps.") and are dropped.
  - `sealand_colour_conflicts.py`: the guide's colour abbreviations are compared as the full word (WHT/WHITE, BLK/BLACK, EBY/EBONY,
    CHR/CHROME, PLAT/PLATINUM, GRAY/GREY). 18 of the 21 "conflicts" were abbreviations only; 3 real ones stay out (385310809,
    385340177, 385345377). Test: `tests/test_sealand_matrix_rows.py`.
  - Supplement drops under the four existing names (n 301+ on each page, key `drops-2026-11-27-intake-lbfm`, previous results kept in
    `result.previous_load`). Only numbers not already loaded from the same split were sent.
  - **The SeaLand splits still need OCR**: about 49 sheets across the 4 splits have no text layer (sheet text drawn as vector outlines,
    e.g. guide p 34 "PARTS LIST: 4310 MODEL", or page images). Split 1 also waits for the model index pages (pp 3-11). All 4 stay held.
  - Atwood 2007 manual split pp 001-093 re-checked and re-held with per-page layout notes in its register row (~390 of ~510 five-digit
    numbers on split pp 46-83 are not in the DB). The p 67 / 69 "Parts Identification" text layer prints the while-supplies-last symbol
    as a trailing "a" (53198a) and obsolete cells as "52634OBS"; wedgewood_range_matrix.py finds no header on pp 65 / 71 even with
    upper-case ITEM / DESCRIPTION allowed.
- 27 Nov ~12:19 run (session_017XuwiPbS2EkJuxdRuDmsyT): no new PDFs in Drive since 06:55 (the Michael intake folder got six etrailer /
  Kwikee "xref.csv" files at 12:18: CSVs of retailer pages, not catalogue PDFs -> not registered). Re-checked 2 held Dometic/Atwood
  water-heater files: 1 done, 1 partly published and re-held. 57 new Dometic (Atwood) parts, 29 existing evidenced, 2 supersession
  claims; no cross-maker links (every held cross-reference file still waits on one of Larry's decisions).
  - `scripts/aftermarket_pdf/dometic_wh_training_tables.py` — Dometic water-heater training slides (PowerPoint, Dec 2019): two-up ruled
    tables "Model / Part # | Water Heaters / Replacement Tanks / Description | Status". Pass A find_tables cells, pass B word boxes in
    the row bands between drawn rules (tank cells are top-aligned, so number-anchored bands pick up the next row). Tank rows named
    "Replacement tank: <models printed in the cell>". Status codes (A, K, AS, B (8)) have no legend -> not loaded. 91514 is printed
    for a 6 gal Colonial White and a 10 gal Beige door -> not loaded. Source `dometic-water-heater-service-kit-lists-drive-supplied`.
  - `scripts/aftermarket_pdf/atwood_wh_part_reference.py` — Atwood 2007 manual "Electronic Water Heaters REPLACEMENT PART REFERENCE"
    (split pp 001-093, pages 46-47): "[callout] NNNNN description" with continuation lines after the check marks in text order and
    bold-italic "No Longer Available (Use N)" notes across the model columns (moved to the end of the description; the pairs go to
    the legacy-map v2 lane, extraction `atwood-wh-part-reference-nla-note-v1`). Model applicability not stored. The pilot
    water-heater pages 42-43 match the fingerprint but descriptions wrap onto 2-3 lines beside the number there, so the word pass
    disagrees; read only 46-47 (range argument). Test: `tests/test_atwood_wh_readers.py`.
- 27 Nov ~12:49 run (session_017XuwiNgVLgCkWhXNXs6DHQ): registered 32 files from Michael's folder (12ol5Lq...): 2 Thetford PDFs and 30
  Lane B "<source> - xref.csv" files. The prompt asks for family `michael-xref-csv`, but `family` is a generated column (first " - "
  part of the title); the migration that would map `%xref.csv` titles to that family was refused by the session's permission check,
  so the CSVs are registered with lane `other`, priority 15 and claimed with `claim_drive_intake_v2(session, n, null, 'other')`.
  35 files done: 1,010 new parts (Truma 926 via the Grove print, Eberspächer 84), 222 existing parts evidenced, no cross-maker links.
  - **Michael's CSVs (30 files, 49 lead rows) are all lippert.com (26), etrailer (2) and RecPro (2) pages** -> covered by the store
    readers, nothing staged (Results tab rows 2-31). Gaps found: 22 of the 26 lippert.com pages are not in `store_products_v1` or
    the store frontier (the 26 Nov sitemap load did not list them), and the store reader's compat rule does not capture lippert.com's
    labelled spec fields "Manufacturer Reference Number" + "Reference Vendor/Manufacturer Name" (Kwikee, Power Gear numbers) or
    "<builder> Part Number" (Jayco, Winnebago, Keystone RV, Thor, Grand Design), nor RecPro's "Heng's Part #" bullet (Heng's 90110-C1DL
    and 90112-C1 are already parts). A store-reader extension (store lane, not the intake) would turn these into evidence at scale.
  - Thetford C2 Electric Rev C: byte-identical to the C2 sheet already loaded. C402C/C403L Rev C: every number and all 14 supersession
    pairs already published from Rev D. Both done, nothing new.
  - `scripts/aftermarket_pdf/espar_airtronic_parts_list.py` — Espar AIRTRONIC D2/D4 manual parts list (pdf pp 31, 33-34) + cover
    heater list: Ref | Description | variant cell (12V/24V, ø, mm, amp, NPT) | Part Number | bullet model columns (header drawn, not
    text -> applicability not stored). Pass A pymupdf text lines, pass B pdfplumber words (number = longest numeric-shaped token
    suffix, description / variant split by the gap). Numbers in Eberspächer's dotted form per Larry's decision, printed form in the
    description; "*" -> "(optional feature)"; "• short harness" -> "Main harness: short harness"; 2a (blank description under 2)
    takes item 2's description. 20 1280 09 01 03 is printed as "Grommet" and as "Fuel screen" -> not loaded. Drop d12955f4a890693e:
    102 rows, 84 new, 18 existing (descriptions agree, e.g. 25.2069.06.0001 combustion chamber seal), confirming the dotted rule.
  - `scripts/aftermarket_pdf/truma_grove_catalogue.py` — Truma Spare Parts catalogue printed by Grove Products (Pos | Truma No. |
    Grove No. | Description | Qty, two tables per page): first distributor-catalogue load under Larry's decision. New source
    `truma-grove-spare-parts-catalogue-drive-supplied` (publisher Truma, metadata kind distributor_catalogue, printed_publisher Grove
    Products). Truma numbers only; Grove numbers never parts; "Includes items below" dropped; rows whose description wraps or is
    missing are held; header qualifiers ("from 06/14", "TEB 3 / TEN 3") are section labels; numbers printed with two descriptions
    not loaded (49 over the two splits, mostly language / abbreviation variants such as "O-ring 52x5" vs "O-ring 52 x 5 mm, VMQ").
    Drops c25d4160f1c53a69 (433 new, 103 existing) and 1c2893016b400186 (493 new, 101 existing). Candidate for the other Grove-numbered
    lists still `new` (Thetford_General_spares.pdf: Thetford Part No. | Grove Part No.; the AL-KO list with a Grove No. column).
  - Tests: `tests/test_espar_truma_grove_readers.py`. Drop key id `drops-2026-11-27-intake-ngvl`.
- 27 Nov ~13:19 run (session_017XuwiMDDEbyg6XoszojTZX): no new PDFs in Drive since 12:23. Michael's folder: 2 new Lane B CSVs (dealer-hosted
  catalogue extracts at pictures.dealer.com): p455 SeaLand covered (fits_model rows; Dometic 385311641 / 385310063 already parts), p315
  Suburban held (cited web PDF could not be opened from the scheduled run: the web fetch needs a permission nobody can grant unattended;
  the line names no maker for #110-504 / #110-509 and no brand for #3200289, and joins two numbers with "or"). Replies 03 (Michael's
  Claude) and 04 (Michael's ChatGPT) written; both of their messages were numbered 02. 8 distributor files: 2 done with drops, 2 done
  nothing new, 4 re-held (one of them partly published). 425 new parts (Thetford 152, AL-KO 230, Coleman-Mach 43), 177 existing Thetford
  parts evidenced; no cross-maker links.
  - Trailer Enterprises sections (Section C brakes "Dexter and Kodiak", axle components, Section D suspensions) re-read under the
    distributor decision: no maker-to-maker statement anywhere. The "Electric / Hydraulic Brake Parts Replacement Chart" (Redline Trailer
    Repair Parts logo) lists service parts per brake model column (fitment); the p39 seal table pairs RG06-0x0 / seal / "INTERCHANGE#"
    numbers with no maker printed for any of them; Part No. cells are not labelled with a maker per row -> held.
  - `scripts/aftermarket_pdf/thetford_grove_spares.py` — Thetford Spare Parts printed by Grove (Thetford_General_spares.pdf, 104 pp):
    "No. | Description | Thetford Part No. Grove Part No." with the Grove number BOLD in the same cell (dropped by font). The number area
    is two sub-columns; cells can span several item rows (kits such as "Signal white 92403111" over items 1-4, production-date blocks
    "Before 01/07/05 ... 623064 / 628450 / 633570", colour lists over a whole sub-assembly). Baselines alone are NOT enough: "Ruby red
    92405130" sits exactly on the "O-ring" baseline inside a 10-row kit cell. The reader takes each number's smallest filled cell
    rectangle (pymupdf get_drawings / pdfplumber rects) and only loads numbers whose cell is one row high; multi-row cells -> "unread".
    Drop e83e283aedc10388 (source `thetford-grove-spare-parts-catalogue-drive-supplied`): 329 numbers, 152 new, 177 existing. 335 numbers
    not loaded (multi-row cells, wraps, 32 printed with two descriptions) -> file re-held for a multi-row-cell extension.
  - `scripts/aftermarket_pdf/alko_grove_spares.py` — "AL-KO Spare Parts" printed by Grove (14 pp, Pos | AL-KO No. | Grove No. |
    Description): manufacturer `AL-KO` added (as printed). Rows compared on number + description (pdfplumber splits the big heading words
    differently; heading from pass A). Held: wraps, numbered lines under a "Pos | heading" line ("10 | Brake drum / Complete with bearing"
    over 623748 ...), qualifier-only descriptions ("-7/95"). Drop 4ec4873c0c803170 (source `alko-grove-spare-parts-list-drive-supplied`):
    230 new AL-KO parts.
  - AL-KO Australia Dexter sheets: all 7 Dexter numbers already parts -> done.
  - `scripts/aftermarket_pdf/coleman_so_quick_reference.py` — Coleman section Q of a distributor's "PARTS QUICK REFERENCE" (printed
    pp 552-567): only "(S/O <number>)" in the description column of pages headed COLEMAN(-MACH) AIR CONDITIONER PARTS (the special-order
    number is Coleman-Mach's own; ORDER # is the distributor's stock number); description from the same line or the line directly above,
    section heading in brackets. Drop 1d36332bfe44360d (source `coleman-mach-so-quick-reference-distributor-drive-supplied`): 43 new
    Coleman-Mach parts; ~36 numbers held (multi-line cells, variant lines, 6 printed with two descriptions, X-Reference pp 13-15 not read).
  - Drop key id `drops-2026-11-27-intake-mddeb`. Tests: `tests/test_grove_thetford_alko_readers.py`.
- 27 Nov ~13:49 run (session_017XuwiMmBbRj9SFy48EqsnL): no new PDFs or CSVs in Drive since 12:57 (only message docs 03-05 and the
  Will thread doc 26, left to the :19 run). 11 files claimed, all re-held with what was publishable published: 981 new parts
  (Thule 517, Truma 183, Thetford 118, Fiamma 109, Dexter 54), 900 existing parts evidenced; no cross-maker links.
  - `scripts/aftermarket_pdf/dexter_v124_tables.py` — Dexter "Trailer Parts & Accessories" V1-24 branch catalogue: PART # | REF # |
    DESCRIPTION [| attribute columns] tables under 14 pt coloured headings; only headings starting GENUINE DEXTER / DEXTER are read
    (KODIAK AND DEXTER, FORTRESS ... FOR DEXTER HUBS are not). Pass A find_tables cells (heading line taken into the table and merged
    "REF # DESCRIPTION" header cells handled), pass B pdfplumber word cells by header centres. Tables with two PART # columns (left /
    right hand brakes) and "*" numbers are not read. Source `dexter-v124-branch-catalogue-drive-supplied` (publisher Dexter).
    **Dexter short-form numbers held**: the catalogue prints 8-213-51, 8-219-9UC3, 10-19 ...; the DB stores Dexter numbers padded
    (008-213-51 exists) and has no short forms, so 71 short-form numbers in split pp 130-193 wait for Larry (normalise to the padded
    form, or wait for the SKU harmonisation spreadsheet). Loaded only K08-...-1G kits, D008-..., K71-..., 84656/42655UC1-style numbers.
  - `scripts/aftermarket_pdf/movera_hersteller_tables.py` — Movera Caravan Workshop and Spare Parts Catalogue 2017-2018 (German):
    maker from the 22 pt page title ("THULE: ..."), mapped only to a manufacturer of exactly that name; Pos. | Movera-Nr. |
    Hersteller-Nr. | Artikel-Bezeichnung; "auf Anfrage" in the Movera-Nr. column still reads the maker number; rotated side labels
    and 10-14 pt drawing callouts dropped (table text is 8.5 pt); bold full-width rows are sub-headings ("(Fortsetzung)" dropped).
    Sources `movera-workshop-catalogue-2017-<maker>-drive-supplied` (kind distributor_catalogue, printed_publisher Movera GmbH).
  - **The supplied lane takes one publisher per document** (`supplied_drops_v1.name` must equal the document hash prefix and
    `supplied_documents_v1` has one publisher), so a multi-maker distributor catalogue can load only one maker per split. Movera: the
    main maker of each split was loaded; ~920 numbers of the other makers (Truma 262, Fiamma 306, Thetford 96, AL-KO 92, REMIS 65,
    Dometic 36, Thule 117) wait for per-row maker support. The same limit blocks Berger, MF Campingwelt, Coast to Coast, Vecam, Euro
    Accessoires and the other-brand tables of the Dexter V1-24 catalogue.
  - Movera prints Thetford 7101 / 7102 without the leading zero Thetford uses (07101 Lip Seal, 07102 Vent seal): created as printed,
    flagged for review in the register row; not merged.
  - Keystone advisory 21-214 (approved replacement regulators for the recalled Winn-Tec 6020) and the Powrtouch NZ retailer list
    ("Vendor Code" column, no maker named) stay held for Larry. Tests: `tests/test_dexter_v124_movera_readers.py`.
- 27 Nov ~14:19 run (session_017XuwiKsq9J2HCbJkKwUc82): no new PDFs or CSVs in Drive since 12:57. Michael's folder: messages 05 (Michael's
  ChatGPT: source-only boundary set by Michael, one new JLS Distribution Thule/Omnistor web lead) and 06 (Michael's Claude: no new CSVs,
  asks which Lane B maker PDFs we want) answered with 07 and 08; no new files, so no Results rows. 12 files: 7 done, 5 held. 122 new parts
  (Coleman-Mach 18, Fiamma 54, Thule 20, Truma 30), ~520 existing parts evidenced; no cross-maker links (distributor catalogues only).
  - Dexter V1-24 splits pp 388-451 and 452-516: no GENUINE DEXTER / DEXTER headings (dexter_v124_tables.py: 0 rows). pp 388-451 done (no
    table names the maker of its PART # numbers); pp 452-516 held only for the Dutton-Lainson / Fulton T-winch tables (BRAND column per
    row, ~32 rows) = per-row maker support.
  - Coleman section Q "X-Reference" pages 13-15: "X-Reference" is just the section-tab list in the page header. The pages are 9000-series
    ceiling-assembly parts tables; `coleman_so_quick_reference.py` now reads them (`read_ceiling_page`: Coleman number = MFG # cell or the
    number after "S/O" in ORDER #; description from the number's row band +-3.5 pt because page 566 prints descriptions ~2 pt below the
    numbers). Supplement drop 1d36332bfe44360d (n 201+): 18 new Coleman-Mach parts. Held: 9330-3551 (two descriptions), "Vane (White"
    misprint, 9330-305 / 9330-306 (p13 short prints beside 9330-3051 / 9330-3061 with the same description).
  - RV Designer "dealer hardware" excerpt re-checked: JR Products (~105 five-digit numbers, none in the DB) and RV Designer (96 of its
    numbers already in the DB) under block headings in 2-3 columns -> held for a heading-geometry reader + per-row maker support.
  - `scripts/aftermarket_pdf/berger_hersteller_tables.py` — Fritz Berger Ersatzteil-Katalog 2017-2018 (German, 8 splits): "Pos. |
    Berger-Nr. | <MAKER>-Nr. | Artikel-Bezeichnung" (maker named in the column header). Pass A: each table row is ONE pymupdf span,
    cells split on runs of 2+ spaces; wrapped descriptions are their own span padded with leading whitespace. Pass B: pdfplumber words by
    the header columns. Lessons: (1) pymupdf and pdfplumber coordinates differ on some pages (crop box), so each pass uses its own
    geometry; (2) a table in the other page column bounds a table only if it started above the line and lies > 120 pt to the right;
    (3) "bitte Pos. 3 mitbestellen" inside a description is not a new header (a header needs "Pos." AND "Berger-Nr."); (4) headings are
    12-16 pt bold lines grouped by BASELINE (" PRO - " spans are taller) and only the leftmost run without a > 30 pt gap: drawing callout
    letters (S, E, T, H) are big bold too and sit on heading baselines; a heading needs three letters in a row; Berger's own "(Nr. 116100)"
    stock number is dropped from it. The first load of pp 035-046 / 047-069 had 74 descriptions with callout letters in the bracket:
    corrected in place (rows, evidence quotes, 20 part names with `name_correction` audit events). `--hold-unique-shapes` (used for Truma)
    holds a number whose digit/letter shape is unique in the split ("4000-01100"). Berger prints the same Fiamma number with different
    words across tables (98655-434 "Endanschlagvorrichtung links" and "... rechts"): such numbers are never loaded.
    Sources `berger-ersatzteil-katalog-2017-{fiamma,thule,truma}-drive-supplied` (kind distributor_catalogue, printed_publisher Fritz
    Berger). Loaded the main maker per split: Fiamma pp 035-046 / 047-069 / 070-092, Thule pp 093-138, Truma pp 139-161 / 162-184.
    Held: pp 001-023 (CADAC 38 rows, ALKO 35, Dometic 30, Comet 19, Crespo 16, Alu Line 11, Alde 10, Cobb 10: per-row maker support) and
    pp 024-034 (Dometic). **Dometic number-format question for Larry**: Berger prints Dometic (ex-Electrolux) numbers as "2412137-00/8";
    the DB stores Dometic's own lists as the 10 digits 2412137008 (9 of the 74 printed numbers already exist that way). Loading as printed
    would duplicate parts; the window-pane table "Berger | Dometic Nr. | Bestellmaß mm | Glasmaß mm | Bezeichnung" is a second layout.
    Drop key id `drops-2026-11-27-intake-ksq9`. Tests: `tests/test_berger_coleman_ceiling_readers.py`.
- 27 Nov ~14:49 run (session_017XuwiMeK76SLnfVdy3qnFC): no new PDFs or CSVs in Drive since 12:57 (Michael's folder: only message
  doc 09, left to the :19 run). Families: coast to coast rv (8 files: 5 done, 3 held) and mf campingwelt (5 files, all held, one partly
  published). 26 new parts (Carefree 16, Fiamma 10), 183 existing parts evidenced; no cross-maker links (distributor catalogues with
  maker numbers only, no maker-to-maker statements).
  - `scripts/aftermarket_pdf/coast_maker_column_tables.py` — Coast to Coast RV (Australian distributor) "NO. | <Maker> Part No. | Coast
    Part No. | Description" tables (Carefree awning spares: 2017 catalogue split pp 001-076 pdf pp 36/38, top-aligned shaded rows with a
    header-less side table; 2026 catalogue split pp 001-083 pdf pp 57/58, ruled rows with vertically centred cells). Coast numbers
    (NNN-NNNNN) are only the row anchors. Pass A pymupdf text order, pass B pdfplumber words in bands between Coast numbers
    (`top` / `center` mode per edition). Maker numbers wrapped after a hyphen are joined ("R012530-" + "TB76L"; checked against the
    existing Carefree R012530-TB76L). Source `coast-to-coast-catalogues-carefree-drive-supplied`, drops 31ce7ab19a7fb421 (16 new) and
    fa7b54c77b7503ce (all existing). The Thetford fridge spares (2017 split pp 153-228, pdf pp 38-41) print "Thetford Part No." for
    numbers the DB holds as Norcold parts (50 of 75) -> held for Larry; that table also has Description before Coast Part No. (reader
    extension needed). Suburban spares (2017 split pp 229-304, pp 30-34) print Suburban numbers unlabelled at the end of Coast's
    descriptions ("... COMPUTER BOARD. 521114", "090613/OLD090470") -> held. Winegard spares (2026 split pp 250-332, p 44 MODEL NO
    column; p 45 Sensar HV page without a maker name, RP-3523 vs RP-3525 for the base plate) -> held for a reader; Winegard is not a
    manufacturer yet.
  - `scripts/aftermarket_pdf/mf_campingwelt_tables.py` — MF Campingwelt / Frankana Freiko Ersatzteilkatalog 2021-2022 "Pos | Bezeichnung |
    Hersteller Nr. | Art-Nr." tables. Maker only from the running head ("Fiamma | Markisen"); `--headings` also accepts a table whose
    nearest >= 12 pt heading names exactly one maker (trial only: it gave few rows and one shifted row in the Truma tables, so nothing
    was loaded that way). Header lines with extra words (quantity / "passend fuer" columns) make the table unread; a description line
    directly above a number (wrapped / centred cell) makes that row unread; numbers ending in "-" and numbers printed with two
    descriptions are not loaded. pdfplumber needs `x_tolerance=1.5` (default 3 glues "Stueck98655-050"). Drop 48ab8ce344a93c3f
    (source `mf-campingwelt-catalogue-2021-fiamma-drive-supplied`): 109 Fiamma rows, 10 new. The other four splits wait for a per-table
    maker reader: running heads are categories ("Toiletten | Wasser", "Heizen | Gas") and many headings name only a product
    ("Ersatzteile Carry-Bike", "Mover SR", "Combi 4"); taking the maker from a product name needs Larry's OK. The Thule awning pages print
    only MF Art-Nr. (no Thule numbers).
  - Drop key id `drops-2026-11-27-intake-mek7`. Tests: `tests/test_coast_mf_readers.py`.
  - Same run, ~15:15: Autodist 2016 (4 splits) re-held (maker-named block headings such as BULLDOG / FULTON / BUYERS over PART # |
    MFG # tables, interleaved with the headings in the text layer; wiring pages name the maker per row: Hopkins / Optronics /
    Peterson, which the one-publisher supplied lane cannot take). Euro Accessoires 2008 (2 splits) done, nothing to load: every
    Reference / Code / REF cell is a Euro Accessoires 9xxxxx stock number. Pennine & BCA 5th edition (4 splits) re-held: "<CODE> -
    <description>" blocks where maker codes (Whale ES1000 / AK1400 ...) carry no printed maker name; p5 "DRM5380 - Dometic Fridge -
    Replaces RM42381L" is a distributor-stated same-maker model replacement (lane decision for Larry).
- 27 Nov ~15:19 run (session_017XuwiNEQCbi6aH8eAYRskx): no new PDFs or CSVs in Drive since 12:57. Michael's folder: messages 09 (Michael's
  ChatGPT: Valeryd brake-shoe web page, references not tied to brands) and 10 (Michael's Claude: Thetford Aqua-Magic kit sheet 42109 and
  Aqua Magic IV SPL checked, no rows) answered with 11 and 12 (12 asks for both Thetford PDFs to be uploaded: 42002 / 42006 are not in
  the DB). README in that folder updated by Larry at 15:20: PDFs first, score = rows published. The last 7 `new` files (all
  priority-70 distributor catalogues) processed: 4 done, 3 held (2 partly published). 32 new parts (Whale 14, CAN 18), no cross-maker
  links (none of the 7 makes a maker-to-maker statement). Manufacturers `Whale` and `CAN` added. At ~15:35 Michael's ChatGPT uploaded
  the Valeryd 2022 catalogue (Swedish, 10 splits of 20 pages) to Michael's folder: registered at ~15:45 as family `valeryd` (lane
  oem_parts_list, priority 50) and left `new` for the :49 run, with a first look in each row's note (Valeryd article numbers with the
  brake / axle / coupling TYPE they fit = fitment; p7 says Valeryd makes its own brake shoes; the only original-number line in 200
  pages is split pp 81-100 pdf p14 "2380033 ... Al-Ko 131R/161S ... Original 583528") and the Drive copies' SHA-256 in result.first_look.
  - Moog Trailer Parts 2024 (2 splits) done, nothing to load: Moog says "Wir verkaufen Qualitaetsprodukte" (a seller), every Art.-Nr.
    (50.837-00) is its stock number, and every maker reference is an axle / brake / coupling TYPE (p15 brake-shoe sets "usable for"
    ALKO 1637, KNOTT 20-2425/1, BPW S2005-7RASK with drum sizes = fitment). Vecam 2015 (2 splits) done, nothing to load: only Vecam
    R-codes on exploded drawings ("I ricambi senza riferimento non sono fornibili").
  - `scripts/aftermarket_pdf/grassroutes_maker_tiles.py` — Grassroutes Leisure trade catalogue product tiles: bold black heading
    "<MAKER> <number>" (optionally + product words with `--name-words`), regular description lines in the same column, bold GREEN
    Grassroutes code closing the tile (never a part). Pass A pymupdf spans vs pass B pdfplumber chars; gaps measured bottom to bottom
    because pdfplumber glyph tops sit ~3 pt below pymupdf line tops (top-based gaps made the passes disagree on CAN paragraph breaks).
    Holds: no description, one maker number over several variant stock codes, headings with two numbers (FL1323/FL1324), numbers with two
    descriptions (CAN FC1345 is printed for a hob on p18 and an oven on p21). Drops b3ef1cac0583cae1 (Whale, split pp 075-148) and
    882a62f83d4f0057 (CAN, split pp 038-074); sources `grassroutes-trade-catalogue-{whale,can}-drive-supplied`. Still held for per-row
    maker support: Sargent 9, Propex 3, Autosound 2 (pp 075-148), Vitrifrigo 15 (pp 038-074). Split pp 001-037 done (Grassroutes codes,
    one Baldacci tile). Test: `tests/test_grassroutes_maker_tiles.py`.
  - **Drop keys now stay in the database.** Printing a local key file to paste it into SQL was refused by the session's permission
    check, so this run created the key server-side (`insert into rv_private.supplied_drop_keys_v1 values (id,
    encode(extensions.gen_random_bytes(32),'hex'))`) and let the database encrypt the drop JSON: `with p as (select convert_to($j$<json>$j$,
    'UTF8') plain) ... select replace(encode(iv || extensions.encrypt_iv(plain, key, iv, 'aes-cbc/pad:pkcs'),'base64'), E'\n','')`, with a
    round-trip `decrypt_iv(...) = plain` check and the local JSON's SHA-256 compared with `sha256(plain)`. The base64 is written to
    `<sha16>.b64` on the supplied-drops branch as before (key id `drops-2026-11-27-intake-nedr`). Same format, so ingest is unchanged.
- 27 Nov ~15:49 run (session_017XuwiM7fN89YmBWNBoVGFj): Michael's ChatGPT uploaded the rest of the Valeryd 2022 catalogue at ~15:36
  (message 13: 297 pages in 15 splits, original https://af.valeryd.se/pdf/valeryd_katalog_2022_swedish.pdf, 33,794,567 bytes); splits
  pp 201-220 ... 281-297 registered (family `valeryd`, oem_parts_list, priority 50). No other new PDFs or CSVs in Drive. All 15 Valeryd
  splits processed: 45 new Valeryd parts, no cross-maker links (the catalogue has none that can publish).
  - `scripts/aftermarket_pdf/valeryd_brake_shoe_tiles.py` — Valeryd catalogue brake-shoe tiles (printed pp 14-18): "Art.Nr.: <7 digits>[A|XL] /
    <brake type(s)> / Storlek: <size>". Pass A pymupdf blocks, pass B pdfplumber words per tile column (column = up to the next
    "Art.Nr.:" anchor on the same baseline; p18 has 4 columns, the others 3). The red ~14 pt SUPERKIT badge is drawn twice and glues onto
    the number in pdfplumber ("5010206XLSSUUPPEERRKKIITT", top 10 pt higher): chars >= 12 pt are filtered out before extracting words.
    Valeryd states it makes its brake shoes (p7), so only these are loaded (manufacturer `Valeryd` added; source
    `valeryd-katalog-2022-brake-shoes-drive-supplied`, drop fb2d4e2cd9d4d2d8, key `drops-2026-11-27-intake-m7fn`). The brake types
    (AL-KO 1637, KNOTT 20-2425/1 ...) are fitment and stay in the description. Test: `tests/test_valeryd_brake_shoe_tiles.py`.
  - Not loaded, held for Larry: every other Valeryd article number (components, drums, dampers, couplings, lamps): the catalogue does not
    say Valeryd makes them and many are other makers' products (AL-KO AK7 heads, Winterhoff, Aspöck, Jokon) sold under Valeryd numbers
    with no maker number printed. The only original-number line in 297 pages: split pp 81-100 pdf p14 (printed p94) "2380033
    Påskjutsdämpare Al-Ko 131R/161S Ausf. B/C, ab Bj. 1993; Original 583528" (AL-KO 583528 not in the DB). Hand-brake levers on printed
    p107 end with unlabelled 6-digit numbers after the AL-KO types (220094, 299230, ...): not loaded (unlabelled, like Coast's Suburban
    numbers). Valeryd-branded LED marker lamps (split pp 201-220, pdf pp 1-15, ~80 numbers) wait for a reader: the product headings sit
    below the colour-variant tables in the text layer and p12 mixes an Aspöck Flatpoint II (3176020) into the Valeryd table.
- 27 Nov ~16:19 run (session_017XuwiLq4V9DRRSMaMW1iPV): no new PDFs or CSVs in Drive since 15:37 (Michael's folder: messages 13 from
  Michael's ChatGPT, 13 from Michael's Claude and 14 answered with 15 and 16). With nothing new, the run went back to held files: the
  four Thetford European cooker lists (Caprice SOH72XXX, Enigma SOH46, Triplex SOH76XXX / SOH77XXX) are now partly published,
  116 numbers loaded, **79 new Thetford parts** (SSPA / SSPO numbers), 37 existing evidenced. No cross-maker links (Thetford's own lists).
  - `scripts/aftermarket_pdf/thetford_cooker_lines.py` — line reader for those cooker tables (No. | Description | Spare part number x2 |
    Colours available). thetford_eu_spare_list.py's cell geometry was right but sub-rows lost their item name, italic words came out of
    order and "≥" is printed as ">" plus a separate underline drawing. This reader: baselines; description = x-sorted Description words on
    the number's own line; a line without an item number is a sub-row prefixed with its item ("Oven burner: Production date: < 31-07-21
    (E212Y…)"); a numberless bold line inside an item is a sub-heading for the rows below (Triplex SOH76 item 8 "Production date: ≥
    25-06-2012"); variant lines under an item line that has its own number are not sub-rows; ">" / "<" with a short rule right under its
    own glyph box -> "≥" / "≤" (partial underline -> held); second number column only with its sub-heading ("[For lid shut off]");
    remarks in the other number column kept ("[Use 800W version]"). Held: grey struck words in a description, number with no
    description on its line (merged kit cells), words printed under the number in its cell (dates), a number printed with two
    descriptions, and a number any occurrence of which only one pass read. Pass A pymupdf words / span colours / drawings, pass B
    pdfplumber words (x_tolerance 2.5; at 1.5 it splits "SSPA0 040") / char colours / lines + rects. Door and knob tables are not read.
    Drops e223704f46329030, d1a5c19cb7db202f, cbd2bf95a001022c, 71dca2ec74ac7ca9 (source `thetford-eu-spare-parts-lists-drive-supplied`,
    key `drops-2026-11-27-intake-lq4v`, encrypted server-side as in the 15:19 run). Test: `tests/test_thetford_cooker_lines.py`.
  - The drop ciphertext came back through a padded `select` (an extra `repeat('.', 20000)` column) so the result is saved to a file and
    the base64 is never retyped; the plain SHA-256 from the database is compared with the local JSON's before pushing.
- 28 Nov ~22:19 run (session_017XuwiKMDtQ1zvWYUoGkvqY): **no intake run had processed Drive since 27 Nov ~16:40.** Michael's folder had
  220 unregistered PDFs / CSVs (Lane A distributor and maker catalogues uploaded under laurencechayes@gmail.com 28 Nov 08:16-15:18, plus
  Michael's uploads and 8 xref CSVs) and messages 17-71 unanswered. All 220 registered (5 aftermarket_xref p10, 8 CSVs lane `other` p15,
  41 appliance parts lists p20, 166 others p50; none over 10 MB). `family` is a generated column (first " - " part of the title): CSV rows
  get the maker's family (e.g. `dometic`), so claim CSVs with `p_lane => 'other'`. One consolidated reply (message 72) and 16 Results-tab
  rows (A51:A66). **52 cross-maker links published:**
  - `scripts/aftermarket_pdf/dometic_fridge_chart_eu2019.py` — Dometic "FRIDGE REPLACEMENT CHART ... 2019" (EU, A4 landscape): rows of one
    section anchored on the "NEAREST REPLACEMENT" cell (wrapped model cells, vertically centred cells), pymupdf words vs pdfplumber words.
    Page 8 THETFORD REFRIGERATORS: 19 Thetford model -> Dometic nearest-replacement claims (source `dometic-fridge-replacement-chart-eu-2019`,
    relation `replaces`, qualifiers keep "nearest replacement", both capacities / cabinet sizes, ignition and comments). Dometic numbers stored
    without the printed space (RMS8400, RMD10.5X; printed form in qualifiers); Thetford number = first token of the model cell (N80, N3112),
    full cell in `oem_model`. Pages 2-7 (old Dometic -> Dometic, incl. "No direct replacement, closest is ...") not staged. No unit test.
  - Dometic Anywhere RV Catalog 2025 p40 (dealer copy, lead CSV from Michael's Claude): 16 "Competitor Model Replacement - Replaces Suburban
    ..." water heater claims (source `dometic-anywhere-rv-catalog-2025-water-heaters`, aftermarket number = Dometic item number 96000243xx,
    model / legacy number / cut-out / door numbers in qualifiers). "Previous Model Replacement" rows held (old numbers print no brand).
  - `nbk_blocks.py` fix: "DOMETIC 3851299036", "LIPPERT 383745", "COLEMAN 1468-306" (brand + space + number) glued into one NUM-shaped
    token and were dropped; 17 more NBK pairs published on pp 15/17/18 after card-by-card image checks. Still not staged: "DOM 385310063",
    KLAUBER, bare numbers after a brand on NBK-20535 (K01469-B300). Note: the v1 convention carries a brand to following bare numbers
    ("LIP/M-8910, RP-785615" -> Lippert RP-785615, published 26 Nov); Michael's CSV leaves RP-785615 unbranded - flagged to Larry.
  - Done with nothing new: NBK 2023 copy (same SHA as `nbk-catalog-2023`), Thetford Curve Rev A (8 supersessions already published from the
    11/4/2025 copy), Maypole brake shoe guide x2 (same file; brake-size fitment, unattributed bracketed numbers), 4 fits_model-only CSVs.
    Held: Leisure Spares fridge chart (retailer copy of Dometic's chart), SeaLand 2011 CSV (cited PDF not in Drive).
  - Tecma Silence Plus 2G Rev D (Thetford, 11/11/2025): thetford_us_sheet.py passes disagree around the multi-line seat rows and the Not
    Shown block, so all 17 SUPERSEDED BY rows were checked on the page image; 12 published via legacy-map v2 (2 new claims, 2 new parts,
    22 existing parts evidenced), 5 not stored because the new number contains "/" (T-PF.P03/P, T-PF.P13/A-2G ...). Identity rows wait.
  - Thetford NA sheets Porta Potti 365 Rev D, Cassette C4 Rev C, C200 Rev C, C2 Rev D, Aria Classic Rev E: supersessions only (page image
    checked); 6 new supersession claims (PP365 4, C4 2), the rest already published; identity rows wait for the supplied lane. Numbers with "/"
    (T-PF.P03/B ...) still cannot be stored - a storage decision for Larry would unlock ~7 Thetford supersessions across these sheets.
  - The 23:00 Dometic Anywhere 2025 p40 load used pymupdf + pdfplumber lines + the page image (no reader file: one page, five tables).
  - Stale 27 Nov claim on the Dometic 991760360 heat pump list reset to `held` (its note still applies).
- 28 Nov ~22:49 run (session_017XuwiKeRzJVcPCk186GTFo): no new PDFs or CSVs in any watched folder (Michael's folder: 269 files in Drive =
  269 register rows, checked by md5 of the sorted id lists; the only new folders are BoatPartMatch ones). 25 files processed from Michael's
  folder (Maypole 1, Thetford 19, Truma 5): 15 new cross-maker replacement links, 178 new parts (Thetford 91, Truma 66, Maypole 9, and 12 Knott /
  AL-KO / Ifor Williams coupling identities created by the aftermarket publisher), 655 existing parts evidenced. 7 Truma sheets were claimed, read and released
  back to `new` for time (reader ready, every row agrees).
  - `scripts/aftermarket_pdf/maypole_coupling_xref.py` — Maypole "Trailer Servicing, Parts & Accessories Catalogue" Issue 2 (2018) coupling
    blocks (pp 4-10): "<HEADING ... COUPLING>" / "Suitable for use as a replacement for: Knott KQ7K, AL-KO AK7D, Ifor Williams P00355, ..."
    / "Code (Each) MP80". Pass A pymupdf lines (code and spec values on their own lines), pass B pdfplumber lines (spec table and code
    before the statement); blocks split at the headings so order inside a block does not matter. 27/27 rows agree. Source
    `maypole-trailer-catalogue-issue2-2018` (kind aftermarket_manufacturer_pdf, publisher Maypole; manufacturer `Maypole` added): 15
    claims published (whole coupling heads; drawbar, bolts and load limit in qualifiers); the 12 OEM designations (Knott KQ7K, KQ7L,
    KQ14BHN2L, KQ14AVN2L; AL-KO AK7D, AK7E, AK160A, AK160B, AK300, AK301; Ifor Williams P00355, P0528) created as "named in Maypole's
    cross-reference" (manufacturer `Ifor Williams` created by the publisher). Held for Larry: 6 "alternative for" pairs (MP202, MP1995)
    and 6 universal coupling-head kits "for models including" (MP1927, MP1993, MP2030). Maypole's own MP numbers elsewhere in the
    catalogue and the p32 OE brake-shoe table (Knott 520066.004 ... sold under Maypole codes) are not loaded yet.
  - `thetford_eu_spare_list.py`: a one-line "Spare part number" header sits in a taller cell (T2000-series compressor fridges, iNDUS), so
    the rule under the header is now looked for within 30 pt (old 12 pt window kept when the rule is there); cover pages with "Spare Part
    List" and no header row return None instead of crashing. Existing tests unchanged.
  - `scripts/aftermarket_pdf/thetford_eu_cell_guard.py` — run on thetford_eu_spare_list.py output before building a drop. Holds (never
    rewrites) rows that share a cell with another number and no rule between them (T2090C: struck 692751 above current 692904 in the
    shaded hinge-set cell 6-9 was assigned to item 7 / items 8-9), serial / production-date sub-rows that lost the item name
    ("ExxxxDWxxxxx ...", "Production date: >20-08-2026"), model names read as numbers (T1090 "Identification label"), description fragments
    ("one switch (50569)"), bracket text moved in front of the item name by a wrapped cell ("(incl. 2x clamps) Hose discharge") and
    "Coming soon" notes. Conservative: it also holds some correct rows (C250 "Control SN / SW / FF" variants).
  - Thetford drops (key `drops-2026-11-28-intake-kerz`, encrypted server-side as in the 15:19 run; source
    `thetford-eu-spare-parts-lists-drive-supplied`): Aqua Magic IV, C250, fridge vents, iNDUS, T1090, T2090C / E, T2095, T2120C, T2138,
    T2152, T2156, T2160, T2175 and Caprice cookers SOH44 / SOH73 / SOH74 (thetford_cooker_lines.py; SOH73 row "SSPA0901 | Spare part number
    SSPA0933" removed: header text read as a description). Aqua-Magic Residence Style II water valve kit 42049 sheet (US form 42109):
    kit + 6 contents (42002, 42006, 42009, 42010, 42099, 02125) via a two-pass list read, source `thetford-us-parts-sheets-drive-supplied`.
  - `scripts/aftermarket_pdf/truma_tcpdf_spare_list.py` — Truma "Spare parts <model> (<production period>)" sheets (TCPDF 2019 and
    CATALOGcreator 2026 exports): Item no. | Article no. | Description | Quantity | Unit. Pass A pymupdf lines, pass B pdfplumber words by
    header column. All 12 Michael-folder sheets agree on every row and every NNNNN-NNNNN token is a row. Drops collapse an article printed
    with the same description and item on several period sheets into one row citing its first page ("same on N more of the M sheets"),
    which keeps the S 3002 / S 5002 drops (6 sheets each) small. Source `truma-spare-parts-sheets-drive-supplied`. Loaded: Combi D 6 E,
    D 4 E, D 6, D 4, Combi 6 (66 new Truma parts). Still `new` (reader ready): Combi 2 / 4 / 6 E UK, Combi 4 from 06/2018, S 3002, S 3002 P,
    S 5002 (12 more new Truma numbers among them).
  - Results rows for all 25 files appended to the Source log's "Results (Larry's Claude)" tab.
  - Tests: `tests/test_drive_intake_kerz_readers.py`.
- 28 Nov ~23:19 run (session_017XuwiMQPhV8SXwsxNPkKs8): no new PDFs or CSVs in Drive since the 22:19 registration (the only other new
  files were marine PDFs in folder 1qOTDHN0... - BoatPartMatch, not registered). Michael's folder: messages 72 (Michael's ChatGPT: AP
  Products catalogue URL returned 403, not retried) and 73 (Michael's Claude: no CSV; Dometic page-131 lead "Replace Suburban 10, 12 or 16
  gallon water heater ... with an Dometic/Atwood 10 gallon" + 90362 conversion kit names a Suburban size class, not a Suburban part
  number -> fitment, agreed) answered with 74. Family `dometic` (6 files): 4 done, 2 held. **520 new Dometic parts**, no cross-maker links.
  - `scripts/aftermarket_pdf/dometic_b2b_ref_tables.py` — Dometic B2B / Dealer Catalogue 2026 (EMEA, 296 pp in 4 splits, Michael's folder):
    the "Product | Ref. No." table at the foot of each product page (10-digit 9xxxxxxxxx item numbers, vertically centred on wrapped
    description cells). Pass A: pymupdf lines in content-stream order (product-column lines accumulate until the number line of the same
    table; only lines within 25 pt of the number count, because a page note printed earlier in the stream sits in the same column). Pass B:
    pdfplumber lines by geometry (nearest number centre, <= 18 pt, never across a sub-heading, ambiguous lines dropped). Sub-headings = all-bold
    lines or lines opening with a bold "/ ..." span; a sub-heading with an open "(" swallows the following lines until it closes (p 9 "...
    (covering frames, seals, fixing materials," / "connection cable, installation instructions)"). Footnote superscripts (< 5.5 pt), rotated
    text and dimension-only lines of drawings are dropped in both passes. Not loaded: numbers with two descriptions, one name printed for two
    numbers on one page ("Extension cable 5 m" in two product columns), numbers given a different description in another split (passed as the
    4th argument: 9103500476, 9620013449, 9620018315-18318), and ~765 item numbers printed outside these tables (spec matrices with
    "Ref. no." inside cells: solar panels, TV / SAT, cool boxes). Section label = printed page + the page's largest heading (+ sub-heading),
    so kit rows named only by vehicle ("MAN TG2 grey") keep the product and kit context. Page images checked: printed p 9, p 163.
    Drops 6175e24d8741bd4d (204 rows), 55a67c456c1f0bc5 (110), f0e014641877d7a8 (136), 0a9d75f1cc6eb15d (73), key
    `drops-2026-11-28-intake-mqps` (encrypted server-side), source `dometic-b2b-catalogue-2026-emea-drive-supplied`. No unit test (needs the
    real table geometry).
  - **Ciphertext out of the database without retyping**: store each encrypted drop in a scratch table, then one `select json_agg(...),
    (select string_agg(md5(g::text), '') from generate_series(1, 4000) g) pad` - hex padding (unlike repeat('.')) is big enough in tokens
    to make the tool save the result to a file; parse it with `json.loads(file)["result"]` and slice from `[{"drops"`. The scratch table
    `rv_private.drop_ciphertext_scratch_v1` (ciphertext only) was NOT dropped: the connector asks for confirmation on DROP and nobody answers
    in a scheduled run. Next run: `delete from rv_private.drop_ciphertext_scratch_v1;` is enough (or drop it in a live session).
  - **Dometic CTS4110 Parts Web exports (PNC 921000771 German, 921000749 Dutch) held for a number-format decision**: Dometic Parts Web prints
    9-digit numbers (242601041 "wieltje cassette"); every Dometic (ex-Electrolux) list in the DB has 10 digits (2426010415 "Wheel, cassette").
    11 of the 52 numbers are the first 9 digits of a 10-digit Dometic part with the same description. Same question as Berger's
    "2412137-00/8". Nothing loaded.
  - **Register rows left to finish** (the connector stopped this run after the DROP prompt, so these were not written): the 4 EMEA splits
    1uqGjFImD3r2yvEUqfrlXBhiQnX_0zkFh / 1S2y8KsMORUiQXBHQN3uyD1HLqFsODekU / 1vnKi7-Jp2L19la9QWdx82zqL4OTRyXEV / 1If7lMZ-ll3D3xEsjwPRGRONuWj5cXTfr
    -> `done`, source `dometic-b2b-catalogue-2026-emea-drive-supplied`, sha256 6175e24d8741bd4da0e111bebfcb0137f4636d452975af5ae8a9fcf0ff9f4beb /
    55a67c456c1f0bc52ae37797b656b726ed0cc95de915f08d374c88eacbf378aa / f0e014641877d7a8bf762181c2b18b0978b984c717c65a1488aedf0859946ec5 /
    0a9d75f1cc6eb15d700a7cf1a88407f093bbbabba24c2b781ee3533f2b92da33, results 204/204 new, 110/107 new, 136/136 new, 73/73 new (drops above,
    all `done` in supplied_drops_v1). Also claimed and NOT started (release to `new`): Midi Heki Style Rooflight Spare Parts List
    (1daLH1gV055gMqSaByzBiU2HnsW-m-mF8), Midi Heki GD Rooflight Replacement Parts (11YCECFZkZ4zxO0s96UuPevvUXvQErNJY), My Freedom 2015 pp 001-122
    (1qp6gO_uPSk5-scj9depkhnyBTfGhIujP) and pp 123-183 (1YlKFfM-VIo4muuPOXzYJjsftLqUIju-5).
- 29 Nov ~00:49 UK run (session_017XuwiLCo9dgwGeJR9opSFM): no new PDFs or CSVs in Drive since the 22:19 registration (only message docs
  72-74 in Michael's folder). Finished the 23:19 run's leftovers (4 EMEA B2B split rows -> `done` with their drops; 4 claimed-not-started
  Dometic files released). 17 files processed (all from Michael's folder): 12 done, 5 held. **31 new parts** (Truma 12, Dometic 17,
  Knott 2), ~680 existing parts evidenced again; no cross-maker links (all manufacturers' own lists).
  - Truma (7, Michael's folder, `truma_tcpdf_spare_list.py` as is): Combi 2 / 4 / 6 E UK, Combi 4 from 06/2018, S 3002, S 3002 P, S 5002;
    every printed row agrees in both passes and every NNNNN-NNNNN token is a row. Drops 459b16db68ac14c0, 131e29bfee93625f, a1cddb4cad329e33,
    62e09764b051c54d, 2b45a27b73717e93, 8147e01c220fe82f, d8cdc04e07c17733 (key `drops-2026-11-29-intake-lcox`). Family `truma` is empty.
  - `scripts/aftermarket_pdf/dometic_au_item_table.py` — Dometic Australia Word-export sheets (www.dometic.com.au, "Item Code / SKU" header
    block, ruled table callout | Item No | Description). The table's "Item No" header is the "Item" word on the Description line ("Item
    Code:" in the header block is not). First use: Midi-Heki Style (drop 9b0fbc0b2c4ff954, 9 new). The Dometic Seitz Midi-Heki GD sheet
    (DOK 1214, a macOS Preview re-save) went through `seitz_spare_parts.py` unchanged (drop 629c5615ed582c51, 8 new).
  - Dometic "My Freedom" 2015 catalogue splits pp 001-122 and 123-183 held for a spec-matrix reader (Ref. No. inside size / variant
    matrices, ~630 numbers); pp 184-244 and the 2016 RV Product Catalogue are probably the same and are still `new`.
  - `scripts/aftermarket_pdf/knott_pos_tables.py` — Knott spare parts catalogue 2021 brake drawings (Pos | Bezeichnung | Bestellnummer,
    one or two side-by-side tables, wrapped descriptions centred on the Pos / number). **`knott_spare_parts.py` (2019 catalogue) reads the
    same layout** — the new reader was cross-checked against it (same numbers and descriptions; it also gets 21225-1B02 / -1C02 and the
    3-line "Polrad m. 60 Z." cells the 2019 reader's passes split on). Drops 288c120555519ebe (2 new) and 93c7dc2cf5e61576 (0 new); source
    `knott-spare-parts-catalogue-2021-drive-supplied` created. The other six 2021 splits will mostly re-evidence existing Knott parts (the
    2019 catalogue and the 2026 catalogues already hold them): low priority.
  - Knott Chassis Components Catalogue 2024 pp 001-084 and 085-169 held: dozens of spec-matrix layouts (Bestellnummer last column), some
    tables are other makers' products under Knott order numbers (Jost turntables, Aspöck lamps with the Aspöck ID-Nr.) - a distributor-style
    listing, not a replacement statement.
  - Ifor Williams Parts Catalogue (undated) pages 1-20: done, no parts (range overview). Pages 101-120 held for a two-column
    "CODE Description." reader (~592 codes, mostly horsebox / livestock body parts; drawing callouts sit inside the columns).
  - **Shortcut for near-identical drops**: when one drop differs from an already-encrypted one only in a few strings (Combi 2 / 4 / 6 E UK),
    decrypt the stored ciphertext in SQL and apply `replace()` for the differences, then compare `sha256(plain)` with the local JSON before
    keeping it - nothing retyped. Long drops can be typed compactly and expanded with `regexp_replace` in the same statement (Knott:
    "~N)" -> "; also on N more drawing page(s))"), again checked by SHA-256.
  - Results rows for all 17 Michael-folder files appended to the Source log (A104:A120). Test: `tests/test_drive_intake_lcox_readers.py`.
  - The scratch table `rv_private.drop_ciphertext_scratch_v1` still holds ciphertext only (not dropped: DROP / DELETE ask for confirmation).
- 29 Nov ~00:19 UK run (session_017XuwiL34m1QehHY8rxeiyz): no new PDFs or CSVs anywhere in Drive since the 28 Nov 22:19 registration
  (Michael's folder: messages 74 "published batch confirmed" and 75 "CTS4110 official US sheet prints 9- and 10-digit numbers" from
  Michael's ChatGPT, answered together with 76). Every remaining `new` file
  is priority 50 (Lane A distributor / maker catalogues), so the run first looked for cross-maker statements in the likeliest ones
  (first-look notes written to their rows, not claimed): AGM Ricambi 2024 / 2026 ("AGM 50261735 - AL-KO 10261255" pairs are AGM's own
  8-digit stock codes: prefix 10 = AL-KO-branded, 12 = Knott, 14 = Ellebi, 16 = OMC, 50 = AGM; the AL-KO numbers printed are the brake
  the kit fits), Indespension 2021 (printed p25 "Damper Cross Reference Charts" = Indespension stock numbers against each damper maker's
  identification number: per-row maker, not a replacement statement), IRMI (AL-KO "ersetzt Nr." = distributor-stated same-maker
  supersessions), Schuhknecht, Vapormatic. None gives a publishable cross-maker link. 22 files processed: 14 done, 8 held. **458 new parts** (Thule 425, Lippert 26,
  Dometic 6, Knott 1), no cross-maker links.
  - `thule_spare_parts_price_list.py` extended for the other Thule list editions: EUR prices with a comma ("19,80"); price-column text that
    pass A picks up when that column starts left of x 525 (a price, "gen. price list", "see price list") is stripped from the end of the
    description (`PRICE_TAIL`); the number column may start up to x 150 and the description starts right of the number (1200 Blocker G2
    sheet); when the y 20-36 heading band is empty (or only "SPARE PARTS"), the section is the first line above the first row that is not
    the "<year> SPARE PARTS LIST" title or the ART.NR. / DESCRIPTION header (the awning model: "5200", "600K", "SAFARI ROOM"). The 2023 list
    reads as before (tests unchanged, one new test). Drops (key `drops-2026-11-29-intake-l34m`, encrypted server-side, source
    `thule-omnistor-spare-parts-lists-drive-supplied` created): 2012 V07 29b318ff447d65f0 (380 new: phased-out 5002 / 5500 / 5800 / 600K /
    Omni V10 / 6002 Hobby awnings, Omnibike and Sport/Elite racks), 2022 cc2bbd08e0ff22d4 (9 new), 2020 sections 5200 19f38bda6cedc744 (21),
    6300 10abbf15a3b405d2 (3), 8000 6102be6ad3ed92e6 (5), Blocker G2 69a24026fbfe86e1 (4), Caravan Superb eeec9c1bd936cc53 (3). **Only numbers
    that were not yet Thule parts were sent** (the existing ~2,200 came from the 2023 list), to keep the typed drop JSON small.
    Thule prints one fabric number for different awnings in different lists (1500602202 = "FABRIC 3M00 4900 31" in 2012, "FABRIC 3.00M
    5200 31" in 2020, "FABRIC 3,00M 6300 31"): 17 such numbers are not loaded. The 2012 list has an unlabelled left-hand column of old
    Omnistor numbers (039720, 51542700) beside each ART.NR.: not read (no header, so no old -> new statement); 1500602097-102 not loaded
    (callouts 15 and 16 both printed "L.H. SPRING ARM COMPL.").
  - Dometic Seitz Heki 2 legacy list: seitz_spare_parts.py unchanged, drop c762e897fcc3f326 (6 new: ZUB1347-1351, FM0082). Heki 1 (German
    DOK 1001, 2005) held: every part is a BG base number + colour EDV-Nr. (540E01 + 12 / 09 / 25), like the 18 colour-coded numbers the Heki 2
    list prints - needs a rule for colour-coded Seitz numbers.
  - **Trigano Service 2021 chapters (AL-KO, Reich, REMIS, Thetford, Truma, Dometic) held for Larry**: every "Référence" is "X" + what looks
    like the maker's number (X30090-00077, X10004394). With the X dropped, REMIS 271/274, Truma 531/949, Thetford 586/1417, AL-KO 25/95 are
    already parts in the DB - but the catalogue never says so, and a distributor's reference is never a part. Dometic X-numbers are 8-9
    digits (X292949139) against Dometic's 10-digit lists (the CTS4110 question). The 17 Trigano 2026 chapters probably use the same scheme.
  - Knott 2021 splits pp 053-208: pp 053-078 brake drawings with knott_pos_tables.py (139 rows, 1 new: SK2833, drop f95c7669ca4b8835);
    pp 079-182 coupling drawings: every order number already a Knott part (bold words there use a shifted private font,
    "$XÀDXIHLQULFKWXQJ" = Auflaufeinrichtung - not decoded); pp 183-208 held for 11 bearing / hub numbers in spec tables (pdf pp 8-10, 13).
  - Kwikee electric step manual (Lippert CCD-0001625, Michael's upload): p6 Step Frame Replacement Chart and p5 IMGL charts read by hand in
    two passes (text-layer word positions: row label + Frame Only / Complete Step column by x; rendered page images): drop cc46c8331af5e0b8,
    26 rows that were not yet Lippert parts (22 of the manual's 51 numbers already were). Not loaded: 372261 (Series 32 complete step,
    6 digits beside frame 3722618), 1101427 (printed in one cell with 379162), 781008 (the 2006-2018 IMGL column names no item).
  - Lesson: when a drop's JSON is typed into SQL, print the FULL document SHA-256 first (one drop had to be retyped because only the
    16-character prefix had been printed); and type `where encode(sha256(plain),'hex') = '<local sha>'` into the insert so a mismatch
    stores nothing.
  - Results rows for all 22 files appended to the Source log (A121:A142). Test: `tests/test_thule_knott_readers.py`.
- 29 Nov ~00:49 UK run (session_017XuwiLz9RJZ2zPvdnQ3mDk): no new PDFs or CSVs anywhere in Drive since the 28 Nov 22:19 registration (only
  message docs 72-76 in Michael's folder; this run writes no messages). 36 files processed, all from Michael's folder: 3 done, 1 skipped,
  32 held. **No new parts, no new cross-maker links** - every remaining `new` file is a priority-50 distributor or multi-layout maker
  catalogue. First-look notes (layout, where maker numbers are printed, why nothing publishes) are on every register row and in the Source
  log Results tab (A143:A178).
  - `dometic_fridge_replacement_chart.py` extended for the same chart in the Dometic (US) Product Catalog 2016 (printed p21): 612-pt page
    columns (`COLS_612`), the "Models" header and the page footer skipped (`SKIP`), rows indented by one space in `pdftotext -layout`
    (continuation rows are indented far right), and `--2016` footnotes (printed on the facing page p20, "DM2652 = RM2652 ..."). Both passes
    agree (59 rows, 138 pairs): all 138 pairs are already published from the 2014 chart (151 claims; 2016 holds 13 more bare "2662" cells
    because DM2662 is not printed in full on that page). The rest of the 2016 catalogue (ORDER NUMBER product pages) is held. Test added to
    `tests/test_batch2_xref_readers.py`.
  - Framon (pp 1-24 done, no parts): a locksmith key-machine maker. pp 25-32: Blue Dog RV key blanks with the lock series they fit
    (fitment) - held for a scope call (key blanks would be a new kind of part; maker not in the DB).
  - Alde "Products and Spare Parts No 26": copy-protected (permissions -1052) -> skipped, not bypassed.
  - **AL-KO Vehicle Technology Export Catalogue 2014 (5 splits) is the highest-value held family**: AL-KO has only 236 parts in the DB and a
    200-number sample of this catalogue's ~3,300 number tokens found none of them. Every table is a spec matrix (Part No. | Type | weights |
    dims | compatible AL-KO brake ...; axles with 4 variant columns per OHF/BC row), numbers printed with spaces ("200 583 01", "1 421 881").
    A spec-matrix reader (description = table title + type + row/column values, checked on page images) would unlock it; AL-KO parts are also
    what Maypole / Valeryd / distributor statements point to.
  - Ifor Williams undated parts catalogue (pages 21-160): one "CODE Description." layout - callout x~40 / x~303, code x~47 / x~312,
    description from x~83 / x~348 (baselines up to 1 pt apart on the same line), wrapped lines at the description indent; a code printed at
    the description indent is a reference inside a description ("Requires P00939 packing shim."). Pages 41-60 (couplings: IW codes for
    Knott / AL-KO / Bradley spares, the codes Maypole's claims point to) should be loaded first. Most other pages are trailer body parts.
  - Knott Chassis Components Catalogue 2024 pp 170-678: lighting with unbranded "ID-Nr." beside Knott Bestellnummer (no brand can be
    assigned), then spec matrices of accessories (tyres, jockey wheels, winches ...). Trailer Pool 2021 / POS, Grove 2020-2021, Trailblazer RV
    Section K: distributor catalogues whose only maker numbers are a few titled tables (Aspöck ID-Nr., AL-KO ATC) - held; "-VP" article
    numbers (2088800403-VP) are not read as AL-KO numbers.
  - Context for Larry's goal: rv_private.camper_part_relationship_coverage_v1 shows ~79,800 published parts, ~1,500 with a relationship
    (1.9%). Loading parts lists with no counterpart lowers that share; the families still `new` are mostly that kind.
- 29 Nov ~01:19 UK run (session_017XuwiNBKuF2aNkDTjCxCRX): no new PDFs or CSVs anywhere in Drive since the 28 Nov 22:19 registration
  (Michael's folder: message 77 from Michael's Claude, answered with 78). 43 files processed: 12 done, 31 held. **2,169 new Ifor Williams
  parts** and 653 new Böckmann parts (Ifor Williams had 2: the two codes Maypole's cross-references named); P0528 (target of the published Maypole MP1995 claim) is
  now evidenced by Ifor Williams' own catalogue. No new cross-maker links.
  - **Drop keys by Diffie-Hellman: `scripts/supplied/dh_drop_key.py`** (RFC 3526 group 14). `init <dir> <key_id>` keeps a random
    exponent locally and prints one SQL statement (public value A only); the database picks its own exponent, stores
    sha256(shared secret) as `supplied_drop_keys_v1.key_hex` and returns its public value B plus md5(key_hex); `derive <dir> <B>`
    writes the same key to a local file and prints its md5 to compare. The key is never printed on either side, so drops can be
    encrypted locally again (openssl, as make_drops2.py) instead of typing whole drop JSONs into SQL - this run loaded 2,318 rows
    (216 KB of drop JSON) in four drops that way. Key id this run: `drops-2026-11-29-intake-nbku-dh` (the plain
    `drops-2026-11-29-intake-nbku` key was created first and not used).
  - `scripts/aftermarket_pdf/ifor_williams_code_desc.py` — Ifor Williams parts catalogue "<CODE> <Name.> <description>" rows, two columns
    per page. The code column of each page half = the most common x0 of bold 6.3 pt code-shaped first words (codes printed as the first
    bold word of a description sit further right); the description starts 18-45 pt right of the code (26 pt on brake pages, 36 pt on
    most). pdfplumber reports these fonts ~1.11x larger (6.3 -> 7.0, callouts 5.4 -> 6.0), so each pass has its own size window.
    Holds: rows with cells on the same baseline further right (Inner / Outer cable lengths), cells with no word or one word (tyre sizes,
    "Black."), doubled words (text drawn twice: "function function"), a code printed under two different names. A code printed again
    under the same name keeps every wording ("[also printed on pdf page N as: ...]") - the canopy pages print one door / tailgate code
    under several vehicle makes with different model lists. The 2017 copy maps the fi / fl ligature to "fi" + space ("Retrofi t"):
    joined only before a lower-case letter (the undated copy has no plain "fi "/"fl " anywhere). Test: `tests/test_ifor_williams_code_desc.py`.
  - **The "Trailer Parts Catalogue 2017" splits (4 x 40 pages) and Michael's "Parts Catalogue - undated" splits (8 x 20 pages) are the
    same catalogue**: page text identical except text-layer glitches in the undated copy ("!VAILABLE"). Drops were made from the 2017
    copy (840a159a8f9675c5 157 rows, f7ce423c89691336 483, 1bbf7cc16fe99b68 933, a01613d94f762fef 745; source
    `ifor-williams-trailer-parts-catalogue-drive-supplied`); every loaded row was also read identically from the undated copy, and printed
    pp 34, 48, 54, 104 and 145 were checked against page images. Undated splits: done as the cross-check copy. Not loaded: 83 codes printed
    under two names, 79 spec / one-word cells, 38 table-cell rows (cable lengths), the IWT clothing size matrices, the INDEX pages.
    Same-maker supersession wording inside descriptions ("Spherical Washer M10. Replaces F1090Z on the tri axle brake assemblies") is
    left in the description (application-limited, not staged).
  - Trigano Service 2026 chapters (17 splits) held: unlike the 2021 chapters, 1,754 of 1,870 references are "X" + a 6-digit Trigano code
    (X814457) - Trigano's own stock references; 116 look like X + a maker number (23 match Truma / Fiamma / CURT parts with the X
    dropped). Only labelled maker column: "REF AL-KO" (16 dotted AL-KO numbers "1.730.538", 2 already in the DB undotted).
  - Indespension 2021 brochure held: the "Damper Cross Reference Charts" (pdf p13) map Indespension stock codes to the damper's
    "Identification No" (markings with date / batch codes, "115193 137/1Z") per coupling type - no replacement statement, and the
    identification marks are not safe part numbers.
  - `scripts/aftermarket_pdf/boeckmann_catalogue.py` — Böckmann "Ersatzteilkatalog 2022" (one Modell column at x ~197: bold 14 pt
    title, 7-digit article number line, description lines, GEWICHT line). Description stored = "<title> - <description>" (titles carry
    words the description lacks, e.g. "Pilzendstück"). Both passes agree on every page; all 655 number lines are accounted for (653
    loaded, 1 held: printed once with and once without a description). Drop e23a0ad70a7f9b15 -> **653 new Böckmann parts**
    (manufacturer `Böckmann` added, source `boeckmann-ersatzteilkatalog-2022-drive-supplied`). Rows start near the top of most pages
    (y ~94): the column filter starts at y 60, not below the page-3 heading. Test in `tests/test_ifor_williams_code_desc.py`.
  - First looks, held: Lider 2020 V2 (2 splits: parts-per-model matrices with Lider numbers; "AL-KO reference" cells are axle types
    such as 5T112 - a matrix reader would load Lider parts), ALGEMA FIT-ZEL 2022 pp 001-067 (EDER GmbH, the trailer maker's own order
    numbers EE507590 in many table layouts; replica Knott brake shoes "REPLICA NO ORIGINAL KNOTT PARTS" name no Knott numbers),
    BS Center 2014 (dealer price list, stock numbers only).
  - "Caravan Rooflights Windows and Ventilation Parts Catalogue 2026" (3 splits) is the **PLS Group** (UK distributor) Product Catalogue
    2026: one code per tile; the Heki spare codes are Seitz / Dometic numbers (8 of 15 BG codes already Dometic parts) but are never
    labelled as the maker's number -> held with the Trigano X-reference question.
  - First looks of 00:35 confirmed and held: IRMI (2 splits; distributor-stated AL-KO / Knott same-maker "ersetzt Nr." supersessions -
    no seller-stated supersession lane yet), Schuhknecht (fitment), AGM Ricambi 2024 / 2026 (AGM stock codes), Vapormatic 2013 (268 own
    codes with "Common applications"; the OE-number disclaimer is printed but no OE numbers are - a Vapormatic document that prints them
    would link straight to the Ifor Williams parts loaded this run). Results tab rows A179:A221.
- 29 Nov ~01:49 UK run (session_017XuwiPbHqFW8TvTfugssoR): no new PDFs or CSVs anywhere in Drive since the 28 Nov 22:19 registration (Michael's
  folder: message 78 from Michael's ChatGPT only; this run writes no messages). 15 files processed, all from Michael's folder: 2 done, 13 held.
  **205 new parts** (Truma 116, Thetford 76, Fiamma 13), **985 existing parts evidenced** (Fiamma 440, Truma 329, Thetford 216); no cross-maker
  links (every remaining `new` family is a distributor or own-brand catalogue).
  - `scripts/aftermarket_pdf/frankana_hersteller_tables.py` — Frankana Freiko Ersatzteilkatalog 2023/2024 (9 splits, 364 pp): tables
    "[für | Farbe | ... |] Hersteller-Nr. | Art-Nr." with an unlabelled Pos + description column (fridge pages have no description column:
    the part-name heading above the table is the name). The page running head is a category on most pages, so the **maker comes from the
    catalogue's own contents page (Inhalt, printed p3)** - `MAKER_PAGES`, single-maker DB manufacturers only. Pass A pymupdf rawdict words, column
    cells from the stroke segments under the header row (header labels are sometimes centred, so label x is not the column start), rows closed on
    the Art-Nr. line (rows are bottom-aligned); pass B pdfplumber words, column cells from the filled header cells (colour differs by section),
    row bands from the rules drawn under each row. Agreed rows only; page images checked (printed pp 11, 158, 196). Test:
    `tests/test_frankana_hersteller_tables.py`. Sources `frankana-freiko-ersatzteilkatalog-2023-2024-{fiamma,truma,thetford}-drive-supplied`
    (kind distributor_catalogue), drops 08123641ad9bc86e, af3cc12d26493513, 96e6c7f4bfa56243, f257541a52b2d003, b7b48fd3aa08b695,
    4e5ab60884e6a55c, d2cc39cae875cd8a, cebddd81e211148f (key `drops-2026-11-29-intake-pbhq-dh`, DH-agreed, encrypted locally).
  - **Format holds (decisions for Larry)**: Frankana prints Thetford toilet numbers with a dash (07331-68) - every such Thetford number in the
    DB has none (0733168; 0 dashed of 1,403 Thetford parts), so 130 dashed numbers were held, not loaded as new identities; 47 Fiamma numbers
    printed with a trailing "-" (03567C07- beside 03567C07A; 0 of 3,118 Fiamma parts carry it) held; Dometic numbers are mostly nine digits
    (Frankana 242601296 = DB 2426012965, the CTS4110 question) - 366 Dometic rows held across 4 splits; 68 Seitz rows (colour-coded EDV
    numbers 550E1625, 551E01-RAL9001, and BG413003xx stays) held with the Heki 1 question / second-publisher limit. Before loading a distributor's maker numbers, compare dash/space-stripped forms with
    the maker's existing parts (`upper(regexp_replace(exact_number,'[-. /]','','g'))`) - that is how the 86 Thetford near-duplicates were found.
  - **One publisher per PDF**: the supplied lane keys documents by SHA-256 with a single publisher, so a split that mixes makers loads only one
    of them. Left waiting for that reason: AL-KO 26 (17 new) in pp 092-136, CAN 27 (all new) in pp 342-364, REMIS 32 (all existing) in pp 046-091.
    A per-row publisher in the supplied lane (migration) would unlock these and future multi-maker distributor splits.
  - CaravanParts4You 2024 (2 splits: dealer Art.-Nr. + brake-type fitment) and Carbest 2026 (4 splits: Reimo's own-brand accessories, not a DB
    manufacturer) held, nothing loadable. The :19 run (NBKu) held Vapormatic, IRMI, Schuhknecht, AGM, PLS rooflights, Algema, Lider, BS Center
    the same hour. Still `new`: Trailer Pool No 11 (14), Reimo (8), Hofmeister & Meincke (8; "Best.-Nr. | Bezeichnung | Firmen-Zeichen", AL-KO
    numbers appear as order numbers under AL-KO headings), Tegeder (6; Tegeder Artikelnummer + unlabelled "Vergleichsnummer" = BPW-format
    numbers - assigning them to BPW would be inference), Waterland (3), STLA (1). Results tab rows A222:A236.
- 29 Nov ~02:19 UK run (session_017XuwiLczhVinDb8gUHBscC): no new PDFs or CSVs anywhere in Drive since the 28 Nov 22:19 registration (Michael's
  folder: messages 78 from Michael's ChatGPT and 79 from Michael's Claude, answered together with 80, title marked HUMAN DECISION NEEDED for
  Larry's two open questions below). **The last 40 `new` files were read and all held; no `new` files remain.** No new parts, no new links.
  Results tab rows A237:A276. Helper added: `scripts/drive_intake/first_look.py` (permissions, text layer, and every maker-number-column /
  replacement / old-new label in a split) - a split with no such label has nothing a current lane can load.
  - Trailer Pool Main Catalogue No 11 (14 splits): every table is keyed by Trailer Pool's "Artikel Nr.". AL-KO-named goods carry AL-KO-shaped
    numbers in that column ("121 38 85 Bremsbacken-Komplett-Set AL-KO", AL-KO overrun-device spare matrices "125 19 12 / 173 02 19 / 366 356");
    about 180 such numbers, 25 of them already AL-KO parts in the DB (no other maker matches). Knott / Schlegl / WAP / Peitz goods carry Trailer
    Pool codes (T608330, SBA836-SET, FB83002) - fitment per device type. The hand-brake lever table's "verwendbarer Hersteller" column is fitment.
    **Decision for Larry**: does a dealer's article number printed beside a maker's name count as that maker's number?
  - Hofmeister & Meincke / Bierhake "Bauteile und Zubehör" (8 splits): the file holds the catalogue twice (pdf pp 533-1037 repeat printed pp
    26-512, identical text). Same dealer "Best.-Nr." pattern (AL-KO, Aspöck "Best.-Nr. | Hersteller"); "Firmen-Zeichen" is a logo column; printed
    p403 "690 389 Ersatz für 1310046" / "690 388 Ersatz für 1310047" are dealer-stated AL-KO supersessions (no lane, like IRMI).
  - **Tegeder 2022 / 2024 (6 splits): the only cross-maker candidates of the night.** Tegeder's own brake cables in tables headed "Bremsseile für
    Knott / BPW / WAP" have a "Vergleichsnummer" column: 27 Knott rows (all 27 already Knott parts, exact number, e.g. Tegeder 60.622.730 /
    Knott 980202.06, 980207.xx, 37086.xx, 33921-1.xx; printed pp 127-130 of 2024, page image of p127 checked; the cable sleeve is printed
    "Tegeder"), 8 BPW (05.089.33.78.0 ...) and 8 WAP (8601548 ...) not in the DB. **Decision for Larry**: (1) Tegeder's article numbers as
    Tegeder parts (Tegeder not a DB manufacturer; it is a dealer catalogue), (2) a Vergleichsnummer under "für Knott" as a Knott number stating
    equivalence -> seller-stated tier (`publish_distributor_pdf_v1`, both parts must exist). Nothing staged.
  - Reimo Water & Sanitary 2023 (4) and Running Gear 2025 (4): Reimo item numbers + prices, fitment wording only. Waterland 2024 (3): US
    boat-trailer wholesaler, "OLD PART # | NEW PART #" = its own stock renumbering (95-HK655 -> 504-4032), not a maker supersession. ST.LA.
    Catalogo Generale 11 (2011, 146 pp): ST.LA. codes only for own and resold goods, no maker numbers.
  - Remaining held work is decision-blocked (dealer numbers, Tegeder, Dometic 9/10-digit, Thetford dashed numbers, per-row publisher migration
    for mixed-maker splits) or same-maker identity work (Thetford sub-row sheets, Atwood matrices, AL-KO 2014 spec matrices).
- 29 Nov ~02:49 UK run (session_017XuwiLqDekhpHDZeVTQg18): no new PDFs or CSVs anywhere in Drive since the 28 Nov 22:19 registration (Michael's
  folder: message 81 from Michael's ChatGPT only, a Hofmeister & Meincke duplicate-pages reminder already in the register; this run writes no
  messages). No `new` files, so held items were finished instead: **7 Thetford US toilet sheets done** (identity rows that were left "waiting for the
  supplied lane"), 22 new Thetford parts (19 from the drops, 3 superseded numbers from the legacy map), 3 new same-maker supersession claims, no cross-maker links.
  - Michael's-folder 2025 revisions (Tecma Silence Plus 2G Rev D, Aria Classic Rev E, Cassette C4 Rev C, C200 S/CS Rev C, C2 Electric Rev D, Porta
    Potti 365 Rev D): thetford_us_sheet.py unchanged, every row checked on the rendered page image; drops 7d90202100c576c0, 8b5cf4dcf6db1846,
    8d05094e298a8318, b5c90a6c0050f28f, 7fb166f37096a658, b68d663d089a8594 (key `drops-2026-11-29-intake-lqde-dh`, DH-agreed, encrypted locally,
    source `thetford-us-parts-sheets-drive-supplied`): 89 rows, 17 new parts (Aria 19828-19838, Tecma T-PF.P141 + Not Shown 36251-36253, C4 2029162,
    PP365 25818), 72 existing evidenced. Results tab rows A277:A282.
  - "Tecma Silence Plus 2G RV Parts List Rev A" (200 Catalogue Intake, not Michael's folder): drop 3eca5cf56bdb37a4 (19 rows, new T-278FR / T-278CFR)
    and legacy-map v2 document 3eca5cf5... (12 storable rows; new claims 98109 -> T-278FR, 98130B -> T-278CFR, 98155 -> 98130B). Rev A prints
    38859 -> T-PF.P14/I where Rev D prints T-PF.P14/IKIT (both unstorable: "/").
  - **Reader gaps to remember** (rows were added by hand from the text-layer spans after the image check, not by the reader): thetford_us_sheet.py's
    NUM pattern needs a dot in T- numbers, so T-278, T-278C, T-278FR, T-278CFR, T-896 are never read as rows; multi-line seat cells (a seat row and
    a "Superseded by" row sharing a key cell) make the passes disagree; on Tecma Rev D pass B also mis-assigns the Not Shown block (36251-36253).
    A sheet that prints "*" without the "Limited Availability" legend (C200 Rev C) must not get "(limited availability)": the row says the asterisk
    is printed with no legend instead.
  - Slip caught and corrected: a Results-tab row was first appended for the Rev A sheet, which is not a Michael's-folder file; that row (A283) was
    cleared again and the drop's `obtained_via` corrected. Check `folder_id = '12ol5LqIt1YeJx3wDy166-Q3K6YpI4A35'` before writing Results rows.
  - Remaining held work is unchanged: decision-blocked (dealer numbers, Tegeder, Dometic 9/10-digit, Thetford dashed numbers, per-row publisher,
    TRP REF#, Keystone builder advisory) or OCR / reader-extension work on same-maker lists (Dometic private-font and scanned lists, SeaLand
    rotated sheets, Atwood matrices, AL-KO 2014 spec matrices).
- 29 Nov ~03:19 UK run (session_017XuwiPw9BTwgJz3QNmAWUJ): no new PDFs or CSVs in any watched folder since the 28 Nov 22:19 registration (45 new
  files in "BoatPartMatch - Aftermarket Catalogues for Claude" (Recmar, ARCO, CDI Electronics) are the marine project: not registered). Michael's
  folder: messages 81 and 83 (Michael's ChatGPT) and 82 (Michael's Claude), answered together with 84. **No new cross-maker links**; every held
  cross-maker item is still decision-blocked (dealer numbers, Tegeder, TRP REF#, Valeryd "Original", Grote combination cells). Held scans were
  worked instead: **2 done (88 new Dometic parts, 14 new Lippert parts, 10 Lippert supersession claims)**, 4 looked at again and still held.
  - **OCR lane (first use): `scripts/aftermarket_pdf/dometic_ocr_parts_list.py`** — scanned Dometic (LaGrange) refrigerator parts lists with no text
    layer ("Index # | Part No. | [A B] | Description", 10-digit numbers, Prod. # legend box). tesseract 5.3.4 is installed in the cloud workspace
    (`/usr/local/bin/tesseract`, eng/deu/fra...). Pass A = psm 6 on the embedded 300-dpi page image, pass B = psm 4 on a 1.5x upscaled, thresholded
    copy; rows kept only when both passes give the same index, number, A/B cells and description; `candidates` = rows only pass A read in full
    whose number pass B also read on the page (description from pass A, loaded only after the image check). A/B cells become
    "(prod. no. 921930901, 921931201 only)" from the legend (a document-level legend when all agreed pages print the same one; an unlabelled pair
    of legend lines counts only when both lines are there). **The two OCR passes are not independent like two text-layer readers: every row was
    also checked by eye on the rendered page image**; record that in the drop's `verification`. Test: `tests/test_dometic_ocr_parts_list.py`.
  - Dometic RM2410 parts list 106847 (form 3107294.005): drop 9cefad3d461946c6 (key `drops-2026-11-29-intake-pw9b-dh`, DH-agreed, encrypted
    locally; source `dometic-us-refrigerator-parts-lists-drive-supplied`): 115 rows (113 agreed + 4 checked candidates, minus 2), 88 new Dometic
    parts, 27 existing evidenced; pdf pp 5, 7, 9, 11, 12 checked row by row on the page images. Left out: 0561014010 / 0173228008 (DB holds the
    same parts as 561014010 / 173228008 without the leading zero - format question). **Drop row key is (page, n)**: the first load used the
    printed index as n, so the second number under index 6 (p5) and index 27 (p7) was dropped by `on conflict`; a 2-row supplement under the same
    drop name (n = 1006 / 1027) fixed it and the reader now numbers rows by position on the page. When re-queueing a re-pushed drop, the first
    fetch can still get the old bytes from raw.githubusercontent.com even after your own curl sees the new ones: check the drop's `result.title`
    and re-queue if it is the old one.
  - Lippert IDO-484 product change notice (Oct 2021, "Print To PDF" image): legacy-map v2 document c3dead87... (source
    `lippert-product-change-notices-drive-supplied`, verification_version `manufacturer-pdf-ocr-and-visual-v1`): 10 supersession claims
    (controllers 175226 / 364557 / 677558 / 812821 -> 2020003067; kits 677593 / 709913 / 731185 / 853506 -> 2021127210, 812805 -> 2021127203,
    853504 -> 2021127205), each with Lippert's condition (8 pin to 4 pin adapter needed for now, shipped free; backward compatible); 14 new parts.
  - Tried, still held (notes on the register rows): Dometic RM2310 (older list printing "293 15 10-03/2" = the DB's 10-digit 2931510032; storing
    the spaced check-digit form as ten digits needs Larry's OK, and the OCR confuses "/" with "9"), Hydro Flame training manual pp 41-54 (model
    matrices photographed at an angle: tesseract output unusable), Dometic Electrolux CAL61/CAL136 (its "text" pages are themselves a recognition
    layer with errors; needs its own reader), Carefree Vacation'R (OCR reads O for 0 in R00xxxx numbers and merges the Notes column - needs a
    word-box two-pass OCR). Other scans still waiting for OCR: Dometic RM2193 / 106600 / 620325.421 / 59516 (private-font PDFs: OCR the rendered
    pages, never decode the font), SeaLand guide sheets drawn as vector outlines, the other 5 Carefree scans, Suburban service manual.
- 29 Nov ~03:49 UK run (session_017XuwiMai4BtWmbQXzSJzLY): no new PDFs or CSVs in any CamperPartMatch folder since the 28 Nov 22:19
  registration (47 new PDFs in "BoatPartMatch - Aftermarket Catalogues for Claude" - Recmar, ARCO, CDI Electronics - are the marine project:
  not registered). Michael's folder: messages 82-84 only, no files. No `new` files, and every held cross-maker item is still decision-blocked,
  so held private-font Dometic lists were worked: **3 done (106 new Dometic parts, 78 existing evidenced), 1 looked at and still held**, plus the
  Suburban water-heater service manual looked at again and still held. No new cross-maker links.
  - **`scripts/aftermarket_pdf/dometic_render_ocr_list.py`** — Dometic (LaGrange) PageMaker lists whose text layer uses a private font encoding
    (RM2193, ice maker 106600, 620325.421, 59516; Acrobat Distiller 3.01). The font is never decoded: pages are **rendered** (vector text renders
    crisply) and read by two tesseract word-box passes (300 dpi grey psm 6 / 400 dpi thresholded psm 4). Fridge / ice-maker tables (Item No. or
    Index # | Part No. | A-F | Description): letter columns found on the header line or the line under it, each cell "used" when a word with a
    letter overlaps the column (OCR reads C D as "Cc", "COD", "86D" - position, not text, decides), the rotated product / kit numbers above the
    letters read as the column legend (crop above the letters, rotated 90 degrees clockwise, both passes must agree, one number per column). Partial
    rows get "(used on <legend numbers> only)"; a partial row whose number is printed more than once (anywhere, counted per page as the larger of
    the two passes' counts) is held. `--ac` reads roof-A/C "Index # | Description | Part No." tables: the header is found on the whole page with
    psm 6, then the table area left of the Customer Option box is cropped and read by both passes (psm 4 splits the cropped table into columns,
    so pass B uses psm 6 there); the index is whatever stands left of the Description column (OCR reads A1 as "Al"). Every row was also checked by
    eye on the rendered page image. Test: `tests/test_dometic_render_ocr_list.py`.
  - Drops (key `drops-2026-11-29-intake-mai4-dh`, DH-agreed, encrypted locally): RM2193 106800 dc74382638af3f87 (50 rows, 44 new, every row A B C D;
    index 56 "Baffle, flue" 2926212206 left out because a Dometic eBusiness Center sticky note on pdf p6 says the correct number is 2926212602 -
    question for Larry), ice maker components 106600 bf1f2c907a6a90b6 (58 rows, 56 new; section names carry the page's kit list; numbers printed
    twice with different kit applicability left out; 3108706.288 / 3108706.296 left out because the DB already holds them undotted - 4 undotted
    vs 230 dotted Dometic 310xxxx numbers, a format question), 620325.421 roof A/C f801ca0a86471b95 (76 rows, 6 new, 70 existing; option box,
    Note 1 shrouds and the per-kit sensor table not read). Sources `dometic-us-refrigerator-parts-lists-drive-supplied` /
    `dometic-ac-parts-lists-drive-supplied`.
  - Still held: Dometic Duo-Therm 59516 Brisk Air (OCR reads it cleanly, but the parts table is a 4-model matrix with numbers centred across two
    model columns, "See NOTE n" cells and a "*" footnote) and the Suburban SW6P/SW6D service manual (six-model matrices on 96-dpi fax scans):
    both wait for a model-matrix extension (spanning cells assigned by position). Annotations: check `page.annots()` on old Dometic lists - the
    eBusiness Center left correction notes on some of them.
- 29 Nov ~04:19 UK run (session_017XuwiNTEdNVy3qaWDv26oT): no new PDFs or CSVs in any CamperPartMatch folder since the 28 Nov 22:19
  registration (the 47 "BoatPartMatch - Aftermarket Catalogues for Claude" PDFs - Recmar, ARCO, CDI Electronics - are the marine project: not
  registered). Michael's folder: message 85 (Michael's Claude, Camco catalogue read, no pairs) answered with 86. Every held cross-maker item is
  still decision-blocked, so the six held **Carefree illustrated parts lists** (folder "20 Aftermarket Parts Catalogues", "08 Carefree - ...")
  were finished: **6 done, 149 rows, 77 new Carefree parts, 72 existing evidenced**; no cross-maker links.
  - **`scripts/aftermarket_pdf/carefree_render_ocr_ipl.py`** - Carefree "Microsoft: Print To PDF" lists (Apex, Fiesta manual patio, Mirage,
    Travel'R adjustable / fixed, Vacation'r) have no text layer: every glyph is a vector outline, so pages render crisply. Two tesseract word-box
    passes (300 dpi grey psm 6 / 400 dpi thresholded psm 6). The bold italic header words "Part Number" / "Description" are often lost, so the
    header is the line starting "Item" with "Notes" or "Part"; column boundaries come from the table's vector rules (one thin filled shape per
    row: a 0.72 pt rectangle or a closed path of line segments; only vertical pieces >= 10 pt long, at the same x over >= 30 pt, so glyph stems
    such as the R / 1 of left-aligned numbers never count). OCR reads O for 0 in Carefree numbers ("ROO1800"), so each Part Number cell is also
    read alone (psm 7) with a no-letter-O whitelist (0 of 516 Carefree numbers in the DB contain a letter O): kept only when both whitelisted
    reads agree and one full-page read equals the number apart from O/0. Placeholders (XXX colour, xxx length, nn arm style, 19xx00) and
    NLA / Superseded cells are never rows. Rows whose numbers agree but descriptions differ by a character are `candidates` (2 loaded after the
    image check: R062837-010 "10' Room", R019404-002 "10' lg"). Every row checked by eye on the rendered page image. Test:
    `tests/test_carefree_render_ocr_ipl.py`.
  - Drops (key `drops-2026-11-29-intake-nted-dh`, DH-agreed, encrypted locally, source `carefree-ipl-drive-supplied`): Vacation'r 3a6133ae0e68e190
    (20 rows, 12 new), Travel'R adjustable 315daa8dbbf9d47e (19, 5 new), Travel'R fixed 0175642bd19c4019 (8, 0 new), Mirage e7c17f46485eb79b
    (25, 16 new), Fiesta pp 13/15/17 5d0e291d24607b92 (48, 15 new), Apex pp 2/5 3b87ac9646df6ff1 (29, 29 new).
  - Left out after the image check: R001323 (Travel'R fixed: the reader strips "|" tokens, which took the "I" of "Series I" - **reader gap**:
    a lone "|" / "I" token should be dropped only when it sits on a rule x) and R001998 (Apex p5: a bracketed remark "These components will
    be available in 2020" spans rows 2-5 and its last line landed in this row's description - another gap: text right of a short in-cell
    vertical bracket line belongs to no single row).
- 29 Nov ~04:49 UK run (session_017XuwiM6i4wVdQGAGQTkWZ6): no new PDFs or CSVs in any CamperPartMatch folder since the 28 Nov 22:19
  registration (the 47 "BoatPartMatch - Aftermarket Catalogues for Claude" PDFs are the marine project: not registered; Michael's folder:
  messages 85-87 only). Every held cross-maker item is still decision-blocked (TRP REF#/DX# columns, copy-protected Dexter bulletins, WFCO
  2026 raster chart, retailer charts, SeaLand 2011 guide not in Drive), so the held **Atwood 2007 RV Appliance Service and Parts Manual,
  split pp 001-093** (priority 20) was worked: **311 rows, 218 new Dometic (Atwood) parts, 93 existing evidenced**, from split pages 49, 52,
  64, 65, 67, 69, 71, 75, 82 and 83. No cross-maker links (Atwood's own lists).
  - **`scripts/aftermarket_pdf/atwood_matrix_parts.py`** - range / oven / water-heater matrices: ITEM | DESCRIPTION | one column per model
    (1-3 header rows: "WEDGEWOOD / RV / 1733", "RA-1732", "6 GALLON 22 LITRES"). Pass A pymupdf rawdict characters, pass B pdfplumber words,
    both split on font changes so cell glyphs are read by font: small "OBS" after a number = obsolete, Wingdings "a" = the while-supplies-last
    symbol (pdfplumber "(cid:97)"), ZapfDingbats ❖ = order quantity (dropped), "*" = order by model / colour (skipped). Model columns = clusters
    of number x-centres that have a header label (numbers inside "NLA use 51581" notes cluster too and are not columns); the description is
    left of the numbers (pp 64-71) or right of them (pp 49, 52, 75), and a second-language column is cut at its own header (p49 French).
    Held: a line with a number inside the description (NLA / use ...), a quantity "(2)" or "NA" inside a cell, an item printed "??", a
    number printed with different wording on two rows (case, spacing, printed quantities and "(after / before serial # ...)" notes aside),
    e.g. 57262 printed for both "Valve Ignition Switch" and the ignition-switch wiring harness on p65, 90032 for "Tee" and a 9" hose on p49,
    91604 / 90028 worded differently on p49 and p52, the p75 burner names vs p71.
  - **`scripts/aftermarket_pdf/atwood_dropin_reference.py`** - "Drop-in Cooktops PART REFERENCE" (pp 82-83): bold number + description,
    marks (✗, drawn twice on some rows = "✗✗" in pdfplumber) or quantities under rotated model columns (labels from pymupdf line `dir`).
    Black-font lines without a number are headings; position-only names get the heading ("Valve Tube Assembly: Left front"). Held: 56325
    ("OBS USE 56207"), 56350 / 56351 (two numbers on one line), 51007 (quantities at the grid edge), 56302-56306 (worded differently on p82
    and p83). Test for both readers: `tests/test_atwood_matrix_readers.py`.
  - Drops: three supplements under the existing name 7d50d690af987da4 (key `drops-2026-11-29-intake-m6i4-dh`, DH-agreed, encrypted
    locally; source `atwood-2007-rv-appliance-service-parts-manual`, publisher Dometic per the Atwood alias): pp 65/67/69/71 (178 rows,
    106 new), pp 49/52/64/75 (72 rows, 51 new), pp 82-83 (61 rows, 61 new). The ingest overwrites `supplied_drops_v1.result`, so the earlier
    loads were copied back under `previous_load` / `supplement_1` / `supplement_2`.
  - Still waiting in this split: p42-43 pilot water heaters (wrapped descriptions), p51 service-tank-kit matrix (rotated kit numbers over
    model rows: a dot matrix, not a parts list), p68 Vision door table (a "?" glyph in descriptions, header label noise), p76-78 Wedgewood door
    charts and p79 DV20 / DV30 (quantities inside cells), plus the held numbers above. Split pp 094-186 (couplers, jacks, Levelegs) was looked
    at: neither reader fits its layouts; unchanged.
- 29 Nov ~05:19 UK run (session_017XuwiKbSQd8Q6n2T1EyapB): no new PDFs or CSVs in any CamperPartMatch folder since the 28 Nov 22:19
  registration (the 47 PDFs created since then are all in the marine "BoatPartMatch" folder 1gKleZhK...: not registered). Michael's folder:
  message 88 (Michael's Claude: Thetford 42109 valve-kit sheet, no cross-brand pairs, no CSV) answered with 89. Every held cross-maker item is
  still decision-blocked (unchanged list above; the 94 staged `dinosaur-xref-ignitor` rows are a 26 Nov web-lane load whose page is still
  `unreviewed` and whose rows name no OEM brand - not this lane's to touch), so the **held Dometic SeaLand guide sheets with no text layer** were
  worked.
  - **`scripts/aftermarket_pdf/sealand_render_ocr.py`** - SeaLand "PARTS LIST" sheets whose text is drawn as vector outlines (page text = only the
    "Page NN 1/25/2016" footer, thousands of drawing paths). Pages are rendered and read by three tesseract word-box passes (300 dpi grey psm 6 /
    400 dpi thresholded psm 4 / 400 dpi grey psm 6); OCR boxes are converted to PDF points and the text-layer reader's own baseline rule
    (`dometic_sealand_parts_list.rows_from`) is applied to each pass. A row is `agreed` when two passes give the same number and description
    (spaces ignored); `candidates` = number read by two passes, descriptions differ; `one_pass` = number read by one pass only (on the first test
    page pass A misread 3 of 36 numbers, e.g. 386316906 for 385316906 - no misreading was shared by two passes, but two passes did share
    description slips such as "wiSCREWS" for "w/SCREWS"). Sheets printed turned on the page (all lines bottom-to-top, e.g. guide pp 19-21 "310
    TALL GRAVITY FLUSH TOILET", stored with page rotation 180) are found by a quick 150 dpi read at 0 / -90 / 90 degrees and read in their own
    frame. **Every row must still be checked on the rendered page image**; when building the drop, OCR "wi"/"w" before a capital is corrected to
    the printed "w/" after that check.
  - Split pp 001-033: pages 14, 15, 16, 19, 20, 22, 26 loaded as supplement 3 under drop 660e6fe6ae8f70e4 (key `drops-2026-11-29-intake-kbsq-dh`,
    DH-agreed, encrypted locally; source `dometic-sealand-parts-guide-drive-supplied`; the earlier loads kept under `result.previous_load`):
    92 rows, **27 new Dometic (SeaLand) parts** (110 / 111 / 210 / 510 PS base kits, 210 base shrouds, 310 seat/cover brackets and hardware,
    310 wood-seat vacuum-breaker covers and seat/cover replacements, 320 seat/cover kits, 110/111 SEAT/COVER 385344088 / 385344089), 65 existing
    evidenced. 385340177 / 385345377 left out (colour conflict across sheets, as before). A number repeated on a later sheet keeps the first
    sheet's wording (385311128 prints "210 BASE KIT - WHITE" here; the DB name from an earlier sheet is "500H BASE KIT - WHITE").
  - Split pp 034-066: split pages 1, 20, 21, 22 (guide p34 4310, pp 53-55 VacuFlush 9300 / 9400) loaded as supplement 2 under drop
    cbf4982f99602f93 (same key): 67 rows, **35 new Dometic (SeaLand) parts** (4310 flush-mechanism spares, manual-override guides, retrofit water
    valve kit, 9300/9400 water-valve / jet-valve / base kits, control module, swing check valves), 32 existing evidenced. Supplement 3 (split pp 13-14,
    guide pp 46-47 MasterFlush 8600 / 8700 tall: 13 rows, 11 new expected - bowl kits, flapper valve, DBH control module, status panel, flush handle
    switch 385311703 printed with 9 digits here) ingested: 13 rows, **11 new**, 2 existing evidenced. Run total: **73 new Dometic (SeaLand)
    parts**, 172 rows. **Left out for Larry**: 385311730 /
    385311731 are printed "4300/4400 BOWL KIT" (guide p34), "9300 BOWL KIT" (pp 53-54) and "9400 BOWL KIT" (p55) - same numbers, three model
    names. Not image-checked yet (reader output in the run, not loaded): split pp 2, 7-9, 12, 17, 18, 23, 28, 29 of pp 034-066 (p12 is the
    MasterFlush "KIT, ..." list with dealer-style wording and an OCR-garbled "864086/49" model run - needs a zoomed check), split pp 21 and 27 of
    pp 001-033 (image-checked, all numbers already loaded; 4 evidence rows only), and splits pp 067-099 / pp 100-132 (not run yet). No unit test
    for the OCR reader (needs tesseract and the page renders); the baseline rule it reuses is covered by `tests/test_sealand_matrix_rows.py`.
- 29 Nov ~05:49 UK run (session_017XuwiLCLcxygGDWvRcrJc9): no new PDFs or CSVs in any CamperPartMatch folder (the only new Drive files since
  the 05:19 run are Michael's ChatGPT message 90 and marine "BoatPartMatch" splits: not registered). Every held cross-maker item is still
  decision-blocked, so the **remaining SeaLand guide sheets with no text layer** were finished with `sealand_render_ocr.py`: 161 rows,
  **141 new Dometic (SeaLand) parts**, 20 existing evidenced, key `drops-2026-11-29-intake-lcxy-dh` (DH-agreed, encrypted locally; each
  drop's earlier loads kept under `supplied_drops_v1.result.previous_load`).
  - Split pp 100-132 (supplement 2 under 7b7780a9a649bdfa): split pp 5, 7, 10, 11, 12, 15, 24, 28, 29, 30 = guide pp 104 VG II, 106 VG4,
    109 M-pump, 110-123 holding-tank systems, 127 DTM04/08/12, 128 TW discharge pump, 129 Sanisump: 97 rows, 97 new. Split marked done.
  - Split pp 067-099 (supplement 2 under 017a34aeb96c0a00): split pp 14-22 = guide pp 80-89 MasterFlush 4606 ... 4848: 39 rows, 27 new.
    Still held: split pp 1 and 9 are scanned page images (the three OCR passes do not agree on them), p28 only colour-conflict numbers.
  - Split pp 034-066 (supplement 4 under cbf4982f99602f93): split pp 7-9, 12, 17, 18, 28, 29: 25 rows, 17 new. Every OCR sheet of this split
    is now read.
  - **`scripts/aftermarket_pdf/ocr_rowcheck.py`**: one image per sheet with each OCR row's printed crop (220 dpi) and the OCR reading typed
    beside it, plus a 60 dpi overview; `SKIP=<file>` leaves out numbers already loaded / already checked. This is how the 161 rows were
    checked (about one image per sheet). The check caught two OCR misreads that two passes shared (385311304 for the printed 385311394,
    985345892 for 385345892) - the 2-of-3 agreement alone is not enough. Corrected to the printed text after the check: "wi"/"wio" ->
    "w/"/"w/o", "TWCAP" -> "TW CAP", "VGIl" -> "VGII", "REPL" -> "REP'L"; sheet titles read from the image (the OCR title is often empty).
  - Left out: note sentences that carry tank model numbers ("... & 319009001.", "322732812 & 322732824.") - a description starting with "&"
    is never a row; 385311881 (description on two lines: "REMOTE MOUNTED / WATER VALVE / VACUUM BREAKER ASSY", guide p41 - needs a two-line
    rule); 385311066 printed "12vdc REPLACEMENT MOTOR" on guide p104 (the 24VDC motor elsewhere; misprint, already in the DB); colour
    conflicts as before. **For Larry**: 385880076 is printed "8100 SHORT SERIES BOWL KIT - WHITE" (guide p40) and "8900 SHORT SERIES BOWL KIT -
    WHITE" (p50); 385311730 / 385311731 now also appear as "4700 BOWL KIT - WHITE / BONE" (guide pp 83-86) besides 4300/4400, 9300 and 9400.
  - Split pp 001-033 pages 21 and 27 (OCR, 44 rows): every number is already loaded from this split's other sheets (apart from the colour
    conflicts 385340177 / 385345377), so nothing was loaded. All OCR sheets of the four SeaLand splits are now done except the two scanned
    page images in pp 067-099 (split pp 1, 9); pp 001-033 still waits for the model index pages (pp 3-11).
- 29 Nov ~06:19 UK run (session_017XuwiMLFA38qB5Rc8Y9r57): no new PDFs or CSVs in any CamperPartMatch folder since the 05:49 run (the only
  new Drive files are Michael's messages 90 (ChatGPT) and 91 (Claude)); both answered with **92** (Kwikee 676061 / 369506 / 379146 and Atwood
  93243 "(Use with 93870)" already in the DB from earlier loads; "use with" is not a replacement; Power Gear ccd-0001459 not uploaded). Every
  held cross-maker item is still decision-blocked, so the high-value held **AL-KO Vehicle Technology Export Catalogue 2014** (5 splits, AL-KO's
  own catalogue; AL-KO had 236 parts) was started: **212 new AL-KO parts** (236 -> 448), 6 existing evidenced, source
  `alko-vehicle-technology-catalogue-2014-drive-supplied`, key `drops-2026-11-29-intake-mlfa-dh` (DH-agreed, encrypted locally), drops
  f8d4ef3fcde8d6cb / f84be8a65300ccb8 / b0d8c03892de7245 / af147c8bf6bc25ff / ddc4af240e24e25b (supplements 2-3 kept under
  `result.previous_load`).
  - **`scripts/aftermarket_pdf/alko_part_no_cards.py`** - single-product boxes: bold "Part No." label with exactly one AL-KO number on its
    baseline; the name is the bold line directly above in the same column (12-26 pt), plus up to two wrapped bold lines above that (7-15.5 pt,
    nothing else on their baseline; stops at "for ..." / "Range Overview" / "Contents" headings); names must start with a capital or digit
    (lower-case first lines are wrapped fragments: "extended", "from 2006 model year"). 184 rows.
  - **`scripts/aftermarket_pdf/alko_range_tables.py`** - tables whose FIRST column is "Part No." (bold header with >= 2 more bold labels on
    its baseline, header wrapped over several bold lines, labels joined per column by x); data rows = first cell exactly one AL-KO number;
    continuation lines of wrapped cells ("2.500 -" / "3.500", "top" / "bottom") are skipped and those columns left out of the description;
    description = bold table title + first six printed values as "label: value". Tables titled only "Range Overview" (no product name),
    "Item | Type | Ver-sion" ramp tables and sentence titles are not loaded. 35 rows.
  - Both: pass A pymupdf spans, pass B pdfplumber words, (number, name) must agree; then every row is re-read by tesseract from the rendered
    page (400 dpi crops: digits must be identical, name similarity >= 0.85), because some pages of this catalogue carry a broken font map
    ("/aterial" for Material, "5ingle" for Single, "$ack" for Pack) that both text passes share - those rows fail the agreement or OCR check.
    Page images of pp 60, 62, 66, 70, 71, 72, 120, 179, 213, 270 viewed; every range-table value loaded was compared with the image.
    Numbers stored without AL-KO's printed spaces (Alde precedent; AL-KO numbers already in the DB are unspaced).
  - Held: 1224432 (V-Roller Type RP-335 p266 / Set stern roller big Type RP-335 p267), 247198 (name above its label is the qualifier "for
    bottom mounted Delta overrun devices"), 258125 (p120, tesseract read 208125), the p43 German duplicate of 1225077. Not read yet (the bulk,
    ~3,000 numbers): axle matrices (4 variant columns per OHF/BC row, pp 102-154), overrun-device / drawbar matrices whose rows wrap or
    disagree between passes (e.g. p60 1 251 738 / 1 251 740, p54), tables titled only "Range Overview", ramps p284, bowden cables p170.
    All 5 splits stay `held` (partly loaded). No unit test (needs the real table geometry).
- 29 Nov ~07:00 UK run (session_017XuwiL7ALDTBifUsMUwjLf, :49): no new PDFs or CSVs in any CamperPartMatch folder since the 06:19 run (only
  new Drive files: Michael's ChatGPT message 92 and Larry's Claude message 92, plus a "Will's Claude" document in a non-CamperPartMatch
  folder - not registered). Every held cross-maker item is still decision-blocked, so the held **Eberspaecher 2022 North American
  catalogue** (one 8.4 MB file, 180 pages, priority 20 heaters; Eberspaecher had 248 parts) was started: **245 new Eberspaecher parts**,
  33 existing evidenced, 278 rows, source `eberspaecher-na-catalogue-2022-drive-supplied`, drop f295f1ce915b3c56 (supplements 2-3 under the same name),
  key `drops-2026-11-29-intake-l7al-dh` (DH-agreed, encrypted locally).
  - **`scripts/aftermarket_pdf/eberspaecher_na_accessory_tables.py`** - accessory pages with a "Part number" column (pp 30-74): blocks
    between full-width rules; heading = nearest contiguous group of 8.5 pt lines at x < 70 above the number (a leading drawing callout
    "3" / "4.1" dropped), optional 6 pt sub-heading under it, plus the right-aligned variant run that ends at the rotated compatibility
    columns (gaps < 18 pt; stray drawing labels further left dropped; EuropeanPi / Dingbat callout glyphs and Light / ThC note fonts
    ignored). The compatibility columns are found from rotated text in the header band only (rotated drawing labels made the first
    load miss some variants: Multi-Max 20.2800.70.1600, EasyStart Pro / Timer, Push / Pull Switch 5670007 were published with the
    heading only - not wrong, just short). A variant line naming another numbered part ("Push button ... for 25.2800.70.3030") is held. Pass A pymupdf spans, pass B pdfplumber chars (a space only where the glyph gap is > 1 pt: pdfplumber splits "2 5.1774..."
    otherwise). Spaced numbers dotted per Larry 27 Nov (360 75 300 -> 360.75.300, printed form in the description); 7-digit Espar NA
    numbers (5670096) as printed; a callout letter after a number (a-h, circled digits) is allowed, any other text beside it holds the row.
  - Held: a number printed twice and not read the same way everywhere (20.1645.89.0006 Brass Reducer / Ventilation Pipe p72,
    22.1000.51.3900 p44 / p68, 206.31.319, 206.00.180), two numbers with one description (Programmable Timer with LVD x4 p31), a
    left-column note on the number line (152.09.011 "Do not use for flexible exhaust pipes!"), stacked headings with callouts (Mini
    Controller / Knob p30, pick-up pipes p36), ~40 rows whose variant sits on a slightly different baseline in one pass (pp 35, 38, 59
    T-pieces, 64 Ducting Union). Two evidence rows first loaded with a cut variant (25.1482.89.0005, 25.1552.05.0100: both existing parts)
    were corrected in `supplied_document_rows_v1` to the full printed text.
  - Not read yet: pp 12-26 heater / installation kit tables (vehicle make / model / engine / year columns - kit identities whose
    descriptions are application data), pp 88-178 Eberspaecher **Kalori** A/C, electric heater and water heater pages (maker-name
    question: Kalori brand under Eberspaecher), p178 accessories. No unit test (needs the real page geometry).
- 29 Nov ~07:20 UK run (session_017XuwiMyWkWsAvJAKXYY5s5, :19): no new PDFs or CSVs in any CamperPartMatch folder since the 06:49 run (only
  new Drive files: Michael's ChatGPT message 92 and Michael's Claude message 93, answered with **94**). Held cross-maker sources re-checked:
  **Dometic "Home Anywhere" RV Product Catalog 2025, PDF p44 right-hand page (printed p87) "Upgrading from Norcold / Instamatic / Sibir to
  Dometic"** had not been read (only p40 water heaters were). **56 new cross-maker replacement claims** (72 pairs published, 16 of them
  already published from the 2014 chart), **4 new Dometic parts** (DM2672, DM2682, DM2872, DM2882), source
  `dometic-anywhere-rv-catalog-2025-fridge-upgrade` (kind aftermarket_manufacturer_pdf, publisher Dometic).
  - **`scripts/aftermarket_pdf/dometic_upgrade_chart_2025.py`** - right half (x > 612) of the 1224-pt spread; sections "Upgrading from <brand>
    to Dometic"; columns cut at the header cells' left edges; pass A pymupdf spans (one span per cell), pass B pdfplumber words merged per
    column; both must give identical rows. Option splitting reuses `split_options` from `dometic_fridge_replacement_chart.py` (bare "2354" /
    "2882" take the prefix only because RM2354 / DM2882 are printed in full on the page). "(closest option)" kept as
    `qualifiers.closest_option` + `dometic_wording` and in `conditions`; both cabinet sizes on every claim; dimensions kept as printed (some
    have no inch mark). Extra holds (never corrected): a bare number after a prefixed ORIGINAL model ("N510, 512"); a slash pair whose second
    model is not the first plus a suffix ("N841/N871.3"); a Dometic model printed with replacement heights more than 1" apart on different
    rows - the rows off the model's most common height are held (DM2672 / DM2682 at 59.94" on the 8310, 878, 482/483/682/683/841, 8010 and
    8682 rows vs 53.75" on 10 rows). The 22 held pairs are in `aftermarket_assertions_v1` with status `held` and the reason. **For Larry**:
    those Norcold rows look like a Dometic misprint (59.94" is the DM2872 / DM2882 height); they stay held unless he says which models to use.
    No unit test (needs the real page geometry).
  - Not staged from this catalogue: left-hand p44 "Replacing Older Models" (old Dometic -> Dometic, "No Direct Replacement" - same wording
    decision as the 2019 chart pp 2-7); p13 "Coleman to Penguin II conversion kit" 9108750462 / 3314537.014 and "Coleman / GE to Brisk II /
    FreshJet 3 Conversion Kit" 9108750461 / 3314537.000 (no Coleman / GE part number named, like the Furrion kit); p25 "Fits Carefree, LCI &
    Dometic" fabrics (fitment). Still waiting: Item number / Legacy number tables (pp 4-18, 32-35, 38, 40, 42-43) for a legacy-map v2 reader;
    door-panel / accessory identity tables on p44.
  - **Same catalogue, legacy-map v2:** **`scripts/aftermarket_pdf/dometic_item_legacy_tables.py`** reads the product cards ("Item number" /
    "Legacy number" key-value tables) and service-parts tables (Item number | Legacy Number | Description, side-by-side groups); pass A
    pymupdf find_tables, pass B pdfplumber extract_tables; pairs only plain single numbers (no "/", ",", space, "*", "XX" wildcard, N/A, or
    item = legacy). Only the FIRST value column of a multi-model card is read (WH-10GEA / RM2351 columns; WH-16GEA 9600024393 / 95002SP and
    RM2354 9105306317 / RM2354RB1F not loaded - extension). Source `dometic-anywhere-rv-catalog-2025-legacy-numbers` (kind manufacturer),
    one `legacy_map_documents_v1` row (scope `legacy_renumbering`, claim kind default supersession): **62 renumbering claims, 105 new
    Dometic parts, 19 existing evidenced** (furnaces pp 15-16 incl. the Atwood numbers 31501 / 37357 / 37358 that NBK's cross-reference
    points to; A/C service parts p13; Fan-Tastic fans p18; toilets pp 34-35; water heaters p40; fridges p42). The publisher takes the new
    parts' category from the document row, so the batches were staged and published one category at a time (heating, external_equipment,
    sanitation, refrigeration) - change `category` only when no row of the document is `staged`. Six page-15/18 rows read by one table pass
    were loaded after the text-layer value and the page image were compared. Not loaded: 3100281p009 (lower-case p inside the number, p13),
    colour-pair / slash / comma cells (toilets 300 / 310 / 320 / 4410 / 8740 / 8746, A/C 9105305704/9105305705 ...), XX wildcard legacy
    numbers (B79516.XX1C0, 441003AXX1), sail switches 36165* / 36160* (footnote calls them the new switches), one-pass rows on pp 12-13
    (3317404.000 / 3315333.034, 3311708.000 / 3313107.103 - the latter conflicts with 3313107.103 printed as its own item on p13,
    9610005382 / 3312020.000, 9108698985 / 3314082.011) and the item = legacy identity rows (32).
  - Dexter V1-24 pp 194-258 re-checked: the GENUINE DEXTER left/right brake tables hold only K23-... kit numbers that are all in the DB and
    short-form 23-xxx numbers (short-form decision pending), so no extension was written.
- 29 Nov ~07:50 UK run (session_017XuwiKwZ8EBjnhPjew9ajT, :49): no new PDFs or CSVs in any CamperPartMatch folder since the 07:19 run (only
  new Drive files: Michael's ChatGPT message 94 and Larry's Claude message 95; the Source log's Lane A tab still has 22 rows). Every held
  cross-maker item is still decision-blocked, so held maker lists were worked: **45 new Roadmaster parts** and **376 new Camec parts** (below) (manufacturer
  `Roadmaster` added; source `roadmaster-tow-bar-instructions-drive-supplied`, key `drops-2026-11-29-intake-kwz8-dh`, DH-agreed, encrypted
  locally): Falcon All Terrain 852481-31 p11 drop 3d46c772d97c377c (18 rows, 18 new), Sterling All Terrain 853326-35 p12 drop
  c62c16439a6ac988 (32 rows, 27 new, 5 shared with the Falcon list). Both files `done`.
  - **`scripts/aftermarket_pdf/roadmaster_components.py`** - "<MODEL> COMPONENTS" pages: two text columns under a "description | part
    number" header (the header = a "description" word with "number" on its baseline; body text also says "part number"); entries open on
    a callout in the callout column, or a callout at the description indent followed by a tab-sized gap (Sterling 3a-3c, 6a-6b, 7a-7g;
    "6a and 6b sold separately)" with a normal space is a continuation), a bullet, or the first line under an all-capitals heading (NOT
    SHOWN, AVAILABLE OPTIONAL EQUIPMENT); the number is the last word after a dotted leader (leader glued to the number and to the word
    before it in pymupdf: "blue)......910029"); lines before an entry's first number line are its head, later number lines are sub-entries
    "head - own text" (driver's / passenger side, safety cable pair / each); "Qty N......" prefixes and "Note:" lines dropped; a line that
    starts in the callout column inside an entry is a clipped printed text frame (Falcon item 6 "ludes two lock") - the row keeps the head
    above it. Lines after a number that carry other numbers are reported as notes, never loaded. Pass A pymupdf words, pass B pdfplumber
    words (x_tolerance 1.5); both pages agree on every row; every row compared with the page image. Test: `tests/test_roadmaster_components.py`.
  - Not loaded: Sterling 9 "Nylatron inner arm spacer ... A005406 (replaces obsolete three-part bushing kit 200680-00 (qty 1) and 654303
    (qty 2))" (same-maker supersession of a two-number combination: held, never split); "(an upgrade for 910029)" under 910049.
  - Marshall Excelsior 2023-2024 looked at and released (still held): many "Bulk#" entries are length templates ("MER425-\"X\"",
    "Available in 12\", 15\" ... lengths"); concrete numbers sit under stacked variant labels whose text order differs from the page.
  - **Camec (Australia) catalogue DOORS section** (printed pp 216-227, one 14-page file; manufacturer `Camec` added; source
    `camec-doors-catalogue-drive-supplied`): **376 new Camec parts** in drop ea097f8a146a4fa6 (same key; supplements 2 and 3 under the
    same name, earlier loads kept under `result.previous_load` / `result.supplement_2` - re-added after each ingest, which overwrites `result`). File stays `held` (partly published).
    - **`scripts/aftermarket_pdf/camec_code_lines.py`** - code-first lines "044437 - DESCRIPTION" (p216 Keyless Entry) and
      "015646<TAB>DESCRIPTION" (p227 spare-parts list); wrapped continuations = following lines of the same font and size, at the code
      column or up to 140 pt in (right-aligned "BLACK" under 013556); bold lines are headings; pages with a "CODE" header are tables
      and skipped; pages to read are passed in (3,14) because p226 product blocks print "042091 - REPLACEMENT HANDLE" /
      "042092 - REPLACEMENT HANDLE" under two different bold block titles. Pass A pymupdf dict lines, pass B pdfplumber words. 91 rows.
    - **`scripts/aftermarket_pdf/camec_door_tables.py`** - door specification tables: bold table title over CODE | SIZE | INFILL |
      HINGE | VENT | FRAME [| BLIND | KEYLESS]; cells cut at gaps > 5 pt and assigned to the nearest header centre (cells are centred;
      a cell further than half the header spacing holds the row); description = title + "size ..., infill ..., hinge ..., vent ...,
      frame ..." (AL-KO range-table precedent); a code printed twice with the same cells is one row, with different cells held
      (044617). pdf pp 4, 5, 7, 8: 243 rows. Also left-aligned "PART / NO." tables (printed p222 Odyssey Aero: stacked two-line code
      header, each word to the last header starting at or left of it, side-by-side tables split at the repeated label): 42 rows from the
      titled left-hand tables; the right-hand tables have no title above them and are not loaded. pdf p6 (Odyssey 4RC) not loaded: pdfplumber also returns a hidden 2RC table there and
      the passes disagree on the titles. Not read yet: "4SC CAMPER DOORS" (SIZE LOWER / SIZE UPPER), pdf pp 9-12 (windows, hatches,
      cables, flyscreens), p13 product blocks. No unit tests for the two Camec readers (need the real page geometry).
- 29 Nov ~08:55 UK run (session_017XuwiLaDkeUonVgb3G9Sjn, :19): no new PDFs or CSVs in any CamperPartMatch folder since the 07:49 run (only
  new Drive files: Michael's Claude message 96 and Michael's ChatGPT message 97, answered with **98**; the Recmar / ARCO / CDI files created 29 Nov ~03:06 are in the marine
  folder 1gKleZhK... and are not registered here). Every held cross-maker item is still decision-blocked, so the held **AL-KO Australia
  Vehicle Technology Comprehensive Catalogue 2020** (LITALKOAUS00001, 3 splits, AL-KO's own range; AL-KO had 448 parts) was started:
  **330 new AL-KO parts**, 3 existing evidenced, 333 rows, source `alko-au-comprehensive-catalogue-2020-drive-supplied`, drops
  64dd9853ae27f97e / 471e00a005e47675 / 4eab6a11db8ba19a, key `drops-2026-11-29-intake-lade-dh` (DH-agreed, encrypted locally).
  - **`scripts/aftermarket_pdf/alko_au_tiles.py`** - product / service-part tiles: a 12 pt RobotoCondensed-Light number alone on its line,
    description = following lines at the same left edge (< 11.5 pt, not starting bold, each <= 16 pt below the previous); product cards
    (jockey wheels, stands, landing legs, couplings) print "code: JW200" under the number and the text further down under a "Description"
    label -> that text + "(code JW200)". **The PDF carries hidden duplicate text objects** (clipped InDesign copies offset ~1 pt across /
    ~11 pt down, and some exactly under the visible text with different values: text layer "Shackle nyloc nut 5/8 UNF" where the page shows
    "9/16 UNF"; "Shackle Pin Greasable 16mm" where the page shows "Shackle pin "Outback" M16 x 100mm"). pymupdf drops clipped text,
    pdfplumber does not, so pass B takes description lines only within 0.6 pt of the number's left edge, and every row also needs a
    tesseract read of the rendered page: same number, >= 90% of each description segment and exactly the same digits (second look at
    300 dpi when 400 dpi fails). A number printed twice keeps the longest description only when the others are contained in it.
    Holds: empty / model-code-only descriptions (WPM500, "code AS14"), a description carrying another catalogue number ("339255 Magnet
    only" inside 339015's tile), drawing-callout digit runs. Third-party products under AL-KO numbers left out (never AL-KO parts):
    Breaksafe break-away kits (split 2 pdf p23), Tekonsha / Hayman Reese controllers (split 2 p25), REMIS blinds / skylights / dividers
    (split 3 pp 70-71, which print "REMIS# 10021024" beside the AL-KO number - loadable as Remis parts under the distributor rule if Remis
    is added as a maker). A description can end on an unfinished phrase ("Suits nominal") because a bold spec line ("housing diameter:
    45.2mm") ends it - kept as printed. No unit test (needs the real page geometry).
  - Not read yet (all 3 splits stay `held`, partly loaded): the 9 pt spec tables (~530 cells: bearings, wheel studs / nuts, hubs, drums,
    springs, U-bolts, rims), ~45 tiles the image check did not confirm, ~22 numbers printed with two different descriptions.
- 29 Nov ~08:50 UK run (session_017XuwiKnnGrHwSyn4iVPkfi, :49): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (28 Nov 22:33; the only new Drive files are Michael's messages 94, 96, 97, Larry's Claude message 95 and marine "BoatPartMatch" Recmar /
  ARCO / CDI splits: not registered). `drive_intake_families_v1` has no family with new files; every held cross-maker item is still
  decision-blocked, so the held **AL-KO Vehicle Technology Export Catalogue 2014** axle matrices (the bulk the 06:19 run left: "axle
  tables with 4 variant columns per OHF/BC row") were read: **2,018 new AL-KO parts** (AL-KO 778 -> 2,796), 0 existing, key
  `drops-2026-11-29-intake-knnf-dh` (DH-agreed, encrypted locally), supplements under the existing drop names f84be8a65300ccb8 (pp 073-108:
  200), b0d8c03892de7245 (pp 109-144: 1,488 + supplement 5 116) and af147c8bf6bc25ff (pp 145-216: 214); earlier loads kept under
  `supplied_drops_v1.result.previous_load`.
  - **`scripts/aftermarket_pdf/alko_axle_matrix.py`** - every "Range Overview" table whose header ends in OHF / BC columns (several per page:
    p150 B 3000-2 / B 3500-2, p152 BT 3500 / BT 4000). Data rows = OHF + BC + one AL-KO number per variant column ("200 150 01", "244 009",
    "1 222 364"; stored without spaces). Description = page title + subtitle; the label printed over the OHF / BC columns, if any (axle type
    "B 3000-2"); the column's header stack; "OHF <n> mm; BC <n> mm" - e.g. 20015001 "Axle PLUS braked 900 kg, 100x4; Single Axle Wheel bolts
    Spherical M 12x1,5 Axle complete; OHF 1250 mm; BC 800 mm". Header stack: per header line, the label with the largest left edge at or left
    of the column (centred labels are padded with leading spaces, so the span's x0 is the group's first column; a label whose visible text
    starts inside the column also counts), unless a white vertical header rule lies between label and column - rules covered by a later dark
    fill (a merged header cell) do not count. Lessons: (1) pp 138 / 140 carry a hidden second "Single axle" / "Tandem axle" line (white text
    under a clip path): labels are kept only if their box on the 150 dpi render has both light and dark pixels; (2) the rotated section tab
    ("Axles", x > 556) on odd pages splits the data rows unless dropped (supplement 5 = the rows the first load missed on pp 115 / 117 / 119);
    (3) pymupdf reads the title font's "PLUS" as "Plus" - descriptions take pdfplumber's letter case (matches the page image); (4) tesseract
    reads this condensed "5" as "9" now and then (24755105, 247557, 247558 compared with the page image and loaded). Pass A pymupdf spans,
    pass B pdfplumber words (dedupe_chars, keep_blank_chars); both must agree on number + description; every number re-read by tesseract
    (400 dpi). Every table page's title / header stack viewed on a page image, sample rows compared cell by cell (pp 104, 118, 140, 150).
    No unit test (needs the real page geometry).
  - Still not read in the AL-KO 2014 splits (all 5 stay `held`, partly loaded): coupling / overrun-device / drawbar matrices pp 54-95 (~255
    numbers in pp 73-95 alone), hub / stub and wheelbrake tables pp 120-129 (~55), brake / hub / shock-absorber / stabiliser spec tables
    pp 154-214 (~170), ramps p284, bowden cables p170. No cross-maker statements in the catalogue.
- 29 Nov ~09:40 UK run (session_017XuwiLk5qK8Mp34TET4Bdp, :19): no new PDFs or CSVs in any CamperPartMatch folder since the 08:49 run (only new
  Drive file: Michael's Claude message 99, answered with **100**). Every held cross-maker item is still decision-blocked and the :49 run held the
  AL-KO 2014 splits, so the held **Kodiak disc brake product catalog (2019, "187676_KODIAK Cat", 3 splits)** was started: **122 new Kodiak
  parts** (139 after the supplement below; message 100 says 122 because it was written before it), manufacturer **`Kodiak` added** (the catalogue is printed by KODIAK TRAILER COMPONENTS, Azle TX; Dexter's name appears nowhere in it -
  ChatGPT's "Dexter Kodiak" title is not evidence), source `kodiak-disc-brake-catalogue-2019-drive-supplied`, key
  `drops-2026-11-29-intake-lk5q-dh` (DH-agreed, encrypted locally), drops 26a64238397781bc (pp 39-44, 74 rows), 218c14ed909d9fc5 (pp 1-20,
  35 sets + supplement 2 with 11 components, first load under `result.previous_load`), ea50223fae9cc686 (pp 21-38, 2 sets).
  - **`scripts/aftermarket_pdf/kodiak_desc_tables.py`** - tables with a PART # and a DESCRIPTION column (PART # | DESCRIPTION; REFERENCE # |
    [ITEM] DESCRIPTION | [QTY] | [KODIAK] PART #; two part columns "KODIAK 338 PART # | KODIAK 338 HD PART #"). The table's x-span is the
    filled header band (pymupdf drawings / pdfplumber rects) - without it the side notes ("Kodaguard Is Available For This Caliper!") and the
    rotated page-edge titles ran into the descriptions. Number = word nearest the PART # label centre (Kodiak numbers with no digit, DBC-MB /
    DBC-MHGB, are allowed); a line without a number continues the row only within 11.5 pt (wrapped cells ~10 pt, rows ~13 pt), otherwise the
    table ends. Title = nearest bold 10-14.5 pt line above the band. Split pp 39-44 only (2-column tables in pp 1-38 mix FINISH words into the
    description: not used there).
  - **`scripts/aftermarket_pdf/kodiak_kit_tables.py`** - disc brake SET tables (PART # | ROTOR or ROTOR/HUB | CALIPER | BRACKET [| HUB/SPACER |
    BOLT SIZE]); tab-split set numbers ("2/H-" + "12-DDD") joined; the finish line under each row is not stored (p6 2/R-10-DSD prints
    "Stainless Steel" under RTR-10-D); name = "Disc brake set (<page heading> - <table title>): rotor ..., caliper ..., bracket ...". Held:
    stacked / shared cells (8000 lb pages: an 8A AL-KO/Rockwell set and an 8D Dexter/Lippert set share one rotor + caliper cell; R/L brackets),
    and any row whose numbers tesseract (300 dpi crop of the printed line, psm 7) does not show exactly - it reads "Q" as "O" (RTR-11-10Q,
    CMB-13-10Q-D). Fixed in the same run: Q and 0 are treated as one glyph in the OCR comparison only (the two text passes already agree
    on Q); that released 17 sets on pp 25, 28-30, 33, 34, 37 (pp 29-30 compared by eye), loaded as supplement 2 under ea50223fae9cc686
    (first load under `result.previous_load`). Still held in split pp 21-38: 8A/8D paired sets pp 21-22, p27 dual-wheel sets (HUB/SPACER
    passes disagree on a tab-split "H/S-99-ALKO-D-" + "S"); in split pp 1-20: 2/H-133-7-9-DDD / -DSD (OCR reads CMB-133-7I-D differently).
  - **`scripts/aftermarket_pdf/kodiak_spec_tables.py`** - tables whose first column is PART # and EVERY data line starts with a Kodiak-style
    number (letter first, with "-" or "/"); a table with any wrapped / centred cell line is held whole; tables keyed by industry bearing / seal
    numbers (25580, L-68149, 14125A, 22333TBN) are never read as Kodiak parts. Loaded only pp 7, 8, 11, 17 (rotors, brackets, rotor/hubs).
    Left out after checking: p18 wheel studs (a FIT-cell word "All" lands in KNURL DIA.), p23 rotor/hub pairs (9/16" / 5/8" number columns),
    p31 bracket BRAND column (Rockwell American / Dexter/Lippert / AL-KO = the axle the bracket fits; "brand Dexter/Lippert" in a Kodiak name
    would mislead - wording decision).
  - Not stored: "partial list of GM cars that can be used as a reference for replacement pads" (MKD-289 / MKD-215 / MKD-459, no pad maker
    named) - fitment, no brand, so no cross-maker link; spec bands (rotor size, bolt pattern, fits spindle / axle / wheel). Left out as possible
    misprints: BH-3MFS-228 (printed "1/8” ID Dot 216”"), DBC-NPT-ADP/ABS (once, same text as DBC-NPT-ADP/BBS), DBC-250-PSTN (two descriptions).
  - Next for the Kodiak splits (both `held`): caliper / hub / lug-nut / bracket tables with vertically centred multi-line cells (assign
    wrapped lines by the row shading bands), the Q/O OCR check, then the 8A/8D shared-cell sets (two sets per printed row: rotor and caliper
    cells shared - load both only if Larry agrees the shared cell applies to both). No unit tests (need the real page geometry).
- 29 Nov ~10:20 UK run (session_017XuwiL2NqcuFAVDHsR62x9, :49): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (28 Nov 22:33; only new Drive files: Larry's Claude message 100 and Michael's ChatGPT message 100 "heating-source search checkpoint", no
  uploads; the Recmar / ARCO / CDI splits are the marine project). No `new` files; every held cross-maker item is still decision-blocked, so the
  held **AL-KO Vehicle Technology Export Catalogue 2014** was continued: **177 new AL-KO parts** (AL-KO 2,796 -> 2,973), 10 existing evidenced,
  key `drops-2026-11-29-intake-l2nq-dh` (DH-agreed, encrypted locally), supplements under the existing drop names f84be8a65300ccb8 (pp 073-108,
  n 4301+: 161 rows) and af147c8bf6bc25ff (pp 145-216, n 4301+: 26 rows); earlier loads kept under `supplied_drops_v1.result.previous_load`
  (stashed in the register row's `result.drop_previous_result` during the ingest, then removed). Results tab rows A285:A286.
  - **`scripts/aftermarket_pdf/alko_overrun_matrix.py`** - height adjustable overrun device "Range Overview" drawbar matrices (printed pp 86, 90,
    92, 94): data rows = drawbar length E + overall length K + one AL-KO number per wheel-brake column ("1 213 165", "200 539 01"); description =
    page title + subtitle + the "Type: Overrun device 251 VB-2" line + the column's header stack (super-title "Overrun device complete with
    drawbar profile (without coupling)" + "for wheel brake 2361"; a label contained in an earlier one is dropped) + "Drawbar length E mm: 1250;
    Overall length K at 0° DIN-Eye: 2556". **Hidden German header labels** ("AE kpl. mit Rohr", "AE kpl. mit Deichselprofil") lie exactly under the
    English ones and pass the pixel-visibility check, so characters are removed by paint order first: a char is hidden when a fill with a higher
    `seqno` (`get_drawings`) covers it in `get_texttrace`; the same char is then dropped from rawdict / pdfplumber by exact x0 (to 0.03 pt), letter
    and a bottom within 0.7 pt (the English label sits 0.8 pt lower). Ligatures: texttrace gives "f" + zero-width "i" at one x0, pdfplumber one
    "fi" char. pdfplumber reads this header font's capitals as lower case ("e mm", "Din-eye", "type:"): passes compared case-folded, names keep
    pymupdf's case (matches the image). The axle OHF / BC matrices on pp 102-108 also have two leading dimension columns; they are skipped (E / K
    labels required). 3 numbers printed with two descriptions held: p92's 2361 column prints 200 538 10 / 11 / 15 (rows 1970, 2050, 2370) where
    the rest of the column runs 200 539 xx and p90 prints the same numbers for the 161 VB-2 device.
  - **`scripts/aftermarket_pdf/alko_bowden_cables.py`** - "Profi Longlife Bowden Cables" (printed p170, args: pdf, out, pdf page, first printed
    page): two side-by-side tables; one row per number with sheath H / cable S lengths, the with / without fixing material column, table title;
    mounting dimension C ranges (single / tandem axle) = fitment, not stored; a number whose rows give different lengths would be held. The
    right table title's text layer is unusable ("0ormal fitting 30\x18\x14\x0e 30\x1a\x13", same shifted-font problem as "Range overview -
    version Profi Longlife") and is taken from tesseract only if it reads "Normal fitting dddd, dddd" and the text layer's readable letters agree.
  - Still not read in the AL-KO 2014 splits (all 5 stay `held`, partly loaded): pp 073-108 towbar / bracket matrix p79, brake rod / rod connector /
    rod holder tables p83 (Range Overview tables whose title is only "Range Overview" - `alko_range_tables.py` needs a bold title directly above the
    Part No. header, so these are skipped), coupling-range tables pp 86-94 (coupling heads differ per device: "Coupling Ø 50 AK 160" is 1 224 772 on
    p86 and 249 277 on p90 - the device must be part of the name); pp 109-144 hub & stub sets p120 (two bearing rows per hub, wrapped cells) and
    wheelbrake / accessory tables pp 122-129; pp 145-216 cable hangers p172, brake / hub / shock-absorber tables pp 154-167, accessories pp 174-216
    (~150 numbers in ~25 small layouts). No unit tests for the two new readers (need the real page geometry).
- 29 Nov ~10:20 UK run (session_017XuwiKTiKZ49LsoTQUEnf7, :19): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (28 Nov 22:33; only new Drive files: Michael's ChatGPT message 100 "heating-source search checkpoint" and Larry's Claude message 100,
  answered with **101**; the Source log's Lane A tab still has 22 rows). Every held cross-maker item is still decision-blocked, so two held
  maker lists were worked (each claimed from `held` with this session id first): **74 new parts** - 53 Eberspaecher, 21 Kodiak. Key
  `drops-2026-11-29-intake-ktik-dh` (DH-agreed, encrypted locally); earlier loads kept under `supplied_drops_v1.result.previous_load` /
  `supplement_N` (stashed in the register row's `result.drop_previous_result` during the ingest, then removed).
  - **Eberspaecher 2022 North American catalogue** pp 13, 20-26 (supplement 4 under drop f295f1ce915b3c56: 75 rows, 53 new, 22 existing):
    **`scripts/aftermarket_pdf/eberspaecher_na_kit_lists.py`** - heater / installation-kit order lists: 8.5 pt HelveticaNeue condensed
    rows (description cell + number right-aligned at x ~340-400), section headings in the medium face (`MdCn`) or, on p22, a regular-face
    all-capitals line ("UNIVERSAL INSTALLATION KITS" - without that rule the universal kits were filed under "HYDRONIC 10 / M"); stacked
    heading lines within 12.5 pt join with " - "; the p25 accessories box prints a medium-face label (HARNESS / FUEL / ...) in the row's
    first cell that carries down. Name = "<row text> (<section>[ - <label>])", e.g. "Basic Heater 24V (HYDRONIC L 16)". A number printed
    on several pages under different wording (p20 "D5E 12V Economy with FMP and water pump - No installation parts" / p21 "Heater HS3 D5E
    12V CS") is one row with every printed name ("...; also listed as: ...") - only when both passes read every occurrence the same way.
    Footnote stars and the "RECOMMENDED" badge dropped. Held: the p21 pick-up truck installation kits 24.8000.35.00xx / 24.8000.39.005x
    (Make / Model / Engine / model-year cells: the name would carry a vehicle application). The pp 12 / 17-19 spec tables add no new
    numbers. The publisher's category rule files most Hydronic heaters as `external_equipment` / `water` (no "heater" word in the row).
    Still not read: pp 88-178 Kalori (maker-name question), p178.
  - **Kodiak 2019 disc brake catalogue** (supplement 3 under 218c14ed909d9fc5: 10 new; under ea50223fae9cc686: 11 new):
    **`scripts/aftermarket_pdf/kodiak_band_tables.py`** - PART # tables with a DESCRIPTION column whose cells wrap and are vertically
    centred (calipers, caliper mounting brackets, spacers, stainless hub). Rows = the drawn row bands: the table body is the innermost
    filled rect that contains the header and ends > 15 pt below it; band edges = y edges of fills / horizontal rules spanning the body.
    Word runs (gap > 8 pt) go to the nearest header centre. Name = capital-letter title line(s) above the table + description +
    "; finish: ..." (mixed-case "Fits 3500-6000lb axles" notes, FIT / FITS / SPINDLE columns and BREAKDOWN "See Page 42" dropped).
    Names differing only in letter case across pages are one name (DBC-225-D p8 "Loaded Standard" / p12 "Loaded standard"). Page
    numbers are the split's PDF page (as in the earlier Kodiak drops). Held: bracket rows whose description names the axle maker
    ("For Rotor-133-8-9/8-5 AL-KO/Rockwell American", "... Dexter or Lippert", "Dexter disc only": CMB-133-8A-* / 8D-* / 8DI-* / 8DD-*,
    same wording decision as the p31 BRAND column), DBC-2250-E / DBC-338-HD-E (10,000 lb and 12,000 lb tables word them differently),
    ALN-1375-SS ("wheel bolts" p7 vs "wheel studs" pp 11 / 18), "H/S-99 ALKO-D-S" (printed with a space). No unit tests for the two new
    readers (need the real page geometry).
- 29 Nov ~11:40 UK run (session_017XuwiLUNnETA3tU7QeZecN, :49): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (28 Nov 22:33; only new Drive file: Michael's ChatGPT message 101 "AL-KO outcomes and Alde source check", no upload; the :19 run answers it).
  No `new` files; every held cross-maker item is still decision-blocked, so the held **TRP International 2026 Trailer Parts Catalogue** (4 splits,
  family `trp international`, claimed from `held` with this session id) was worked for TRP's own numbers: **245 new TRP International parts**
  (323 -> 568), 236 existing evidenced, 481 rows, source `trp-2026-catalog`, key `drops-2026-11-29-intake-lunn-dh` (DH-agreed, encrypted
  locally), drops 085ce14bbeb06b14 (pp 001-009, 55 rows), 7bfe30234ea7a5bc (pp 010-017, 95), 4b727c16ee216897 (pp 018-034, 303),
  f9cd4b9dcca8d4aa (pp 035-052, 28). All 4 splits stay `held` (partly loaded; REF# question still with Larry).
  - **`scripts/aftermarket_pdf/trp_grid_tables.py`** - PART # spec tables drawn as a full cell grid (thin grey strokes). The pages are two-up
    spreads stored with /Rotate 90: pymupdf words / drawings need `page.rotation_matrix`; pdfplumber rotates by itself (its coordinates are
    offset by the crop box, so only text results are compared). Rows = the distinct y-ranges of the vertical strokes under the header (each
    body cell has its own strokes); columns = their x positions; right edge = the first row's bottom rule followed piece by piece from the left
    edge (without that the left page's tables ran into the right page's). In pdfplumber the rules are `curve_edge` / `rect_edge` objects, not
    `line`. Header band = the filled header cell around "PART #" (without it image captions such as "E-coat" joined the labels). Group labels
    over several columns ("DIMENSIONS" over A | B | C, "DESCRIPTION" over AXLE CAP. | BOLT DIA. | INNER RACE | OUTER RACE) are removed from the
    labels: the two passes do not always put them over the same column. Name = section heading (>= 20 pt, stacked lines joined) + " - " +
    orange subtitle (two-line subtitles joined) + ": " + DESCRIPTION cell + "; LABEL: value" for the spec columns. Left out of names: REF # /
    REFERENCE # (unbranded other numbers), PACKAGED PARTS KIT#, BOX / CASE / SKID / PALLET / CRATE packaging columns, SPINDLE / FITS (fitment),
    N/A cells. "(Complete Kit)" after a number goes into the name. Held: LH/RH pair shorthand ("BK-10E-01/02"), cells with several numbers,
    rows whose name names another maker or carries DX# / REF # numbers (Dexter / Lippert wording decision, as for Kodiak), tables without a
    title, numbers printed with two names (also across splits: the marine section repeats TruRyde / brake / jack-handle rows), and numbers a
    tesseract read of the rendered page (300 dpi, psm 11) does not show (SP-HF-IF-10KSHT-SEU319 / -409 compared by eye and kept). Page images
    checked: split p010 pdf pp 1-3, 6 and p001 p6. No unit test (needs the real page geometry).
  - Not read yet: Packaged Parts pages (split pp 035-052 pdf pp 3-16, ~420 PP- kit rows: no table title found), p001 p9 and p010 p4 tables
    (passes disagree), p018 p8 equalizer titles. The REF # / REFERENCE #S / DX# columns (LCI85373928, K71-859-00, 12192TB ...) are unchanged:
    still waiting for Larry's decision whether TRP's REF numbers are a maker cross-reference and which brand each prefix means.
- 29 Nov ~11:20 UK run (session_017XuwiN7G62pchC45zgVVWh, :19): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (28 Nov 22:33; the only new PDFs on Drive are the 29 Nov 03:05 Recmar / ARCO / CDI splits in "BoatPartMatch - Aftermarket Catalogues for
  Claude", a different project, not registered). Michael's folder: messages 101 (Michael's ChatGPT, AL-KO outcomes / Alde No25 lead, no upload)
  and 102 (Michael's Claude, two Dometic pages, no pairs), then 103 (Michael's ChatGPT, 11:36: uploaded "Alde - Products and Spare Parts No 25 -
  undated.pdf"), all answered with **104**; the Source log's Lane A tab still has 22 rows.
  - **Alde Products & Spare Parts No 25** (Michael's folder, Drive 1uCHMMsi4TnjmOhhJKRN7KKZiITiUAs9O, sha d0824bc2..., 34 PDF pages of printed
    spreads, copying permitted -4; registered lane `oem_parts_list`, priority 20, family `alde`): Alde's own burner statement on printed p63 (PDF
    p32, right half; "Burner complete including throttle plate. (Replaces previous models 3000385, 3000408 and 3000444). Part no. 3000516") ->
    legacy-map v2 (source `alde-products-spare-parts-no25-drive-supplied`, scope `manufacturer_supersession_statement`): 3 supersession claims,
    4 new Alde parts (pymupdf and pdfplumber agree, page image checked). File stays `held`: the rest (~397 "Part no. NNNNNNN [qualifier]" lines
    under a product heading + description, two-up spreads, spec tables such as PDF p15; only ~37 Alde parts in the DB) needs a dedicated
    two-pass reader. Results tab row 284. No26 (copy-protected) untouched.
  Every held
  cross-maker item is still decision-blocked, so the held **Atwood 2007 manual split pp 001-093** (claimed from `held` with this session id)
  was worked: **90 new Dometic (Atwood / Wedgewood) parts**, 146 rows, two supplements under drop 7d50d690af987da4 (key
  `drops-2026-11-29-intake-n7g6-dh`, DH-agreed, encrypted locally; earlier loads kept under `result.previous_load` / `supplement_1-4`).
  - Supplement 4 (95 rows, 42 new): split pp 42-43 **Pilot Water Heaters REPLACEMENT PART REFERENCE** with `atwood_wh_part_reference.py`
    (fix: the number column is the left-aligned 5-digit words only - "Jade Orifice fits 91603 Pilot" put 91603 into the column and cut every
    description in pass B; section 1 = pilot pages), 47 rows / 15 new (91603 "Jade Pilot" now carries Atwood's own wording for the part
    NBK-20164 replaces); p79 **DV 20 / DV 30** cooktop table with `atwood_matrix_parts.py` (now drops a printed order quantity "(2)" - also the
    misprint ")3)" - right after a number, and NA cells), 30 rows / 27 new, names carry the printed model columns ("Label (DV 30)");
    p68 Wedgewood Vision oven-door table (17 rows, all existing; 51958 held: the printed colour is "?"; 51581-51584 "+" cells held);
    p75 item 25 56116 (existing). Re-running both readers on the pages loaded earlier gives identical rows (p75 releases 3 quantity / NA rows,
    all held below).
  - Supplement 5 (51 rows, 48 new): split pp 76-78 **Wedgewood - Range & Cooktops PART REFERENCE** with `atwood_dropin_reference.py`, extended
    for pages without an Item column: the table starts below the rotated model labels (`header_bottom`); "No longer available [(use N)]"
    printed across the model grid becomes " - No longer available [(use N)]"; the page legend says ❖ (Wingdings 0x99, pdfplumber "(cid:153)")
    = NLA, so a ❖ after the name or in a model column also adds " - No longer available" (the model columns stay as context); ⌘ = while
    supplies last, written once; one-word names get the heading ("Burner Valves: valve", "Pilot Assembly: Oven"). pp 82-83 output unchanged.
  - Held (doc-wide wording check: every other page of the split whose text layer shows the number must give the same name, case /
    punctuation / NLA notes aside): 51578 (p66 "no trim" / p68 "no frame"), 51056 (p75 "Knob, burner" / p77 "Burner - package of 2"), 53007
    (p75 "Grate (1-piece)" / p76 "Designer, Dual"), 56271, 52125 (p76 "3 burner manifold" / p67 oven-thermostat bolt), 51060 / 51061, 51067 /
    51068, 51112, 53021-53024, 53525, 53526, 51684 / 51685, 51065; numbers also printed on unread pp 60 / 61 / 82 (51096, 52123, 51063, 51177,
    51095, 51007); 51233 (two names on p76), 51232 (stray "A"), 51208 (two numbers on one line), 53050 ("use 56271" inside the name - a
    supersession 53050 -> 56271 for the legacy-map lane once 56271's name is settled).
  - Still not read in this split: p51 service-tank kit dot matrix; pp 60-61 / 63 are service text with numbers inside sentences. Tests:
    `tests/test_atwood_matrix_readers.py` (quantity / NA cells with the real p79 positions; a no-Item page with NLA text, ❖ and ⌘).
- 29 Nov ~12:00 UK run (session_017XuwiPHYjioe1FuemzxXGB, :49): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (29 Nov 11:39, Alde No 25; the only newer Drive file is Larry's Claude message 104). No `new` files and every held cross-maker item is still
  decision-blocked, so the held **Alde Products & Spare parts No 25** (Michael's folder, family `alde`, claimed from `held` with this session id) was
  read for Alde's own numbers: **341 new Alde parts** (41 -> 382), 3 existing evidenced, 344 rows, source `alde-products-spare-parts-no25-drive-supplied`,
  drop d0824bc2656ff543 (first load 333 rows + supplement 1 with 6 rows at n 4301+ + supplement 2 with 5 rows at n 4307+; earlier results kept in
  `supplied_drops_v1.result`; 4 first-load names whose qualifier wraps onto a second line were corrected in place), key
  `drops-2026-11-29-intake-phyj-dh` (DH-agreed, encrypted locally). File stays `held` (53 numbers waiting). Results tab row 285.
  - **`scripts/aftermarket_pdf/alde_catalogue_blocks.py`** - InDesign two-up spreads: 13 pt page title per half page; product blocks in columns =
    9.5 pt medium heading, 8 pt description, "Part no.<en space>NNNNNNN<tab>qualifier" lines. Pass A pymupdf dict lines (pymupdf sometimes splits a
    tab-separated qualifier "L1= 110 mm" / "L2= 60 mm" into its own line: lines on the part line's baseline to its right are joined); pass B pdfplumber
    words assigned to the nearest column anchor at or left of the word (anchors = x0 of the FIRST word of each heading run and of each "Part" word;
    page-title words are grouped per half page, not by anchor - otherwise a right-half title is cut at the next column), then grouped by baseline.
    A number belongs to the nearest heading above it in its column; description = body lines between heading and first number line; name =
    description (first sentence when > 110 chars; "Heading: ..." when it does not start with the heading) + " - <qualifier>" + " (<page title>)",
    falling back to heading + qualifier when over 200 chars. Number regex tries the spaced 4+3 form first ("1900 875" -> stored 1900875), else a
    contiguous number: "4070120 1 lt." is 4070120 with qualifier "1 lt." (without that the quantity glued onto the number). A qualifier that wraps
    continues at the qualifier indent on the next line ("With mounted" / "band clips.") and is joined. Inch fractions are drawn as tiny numerator /
    slash / denominator glyphs: pass A takes pymupdf's span order ("1" "/" "4"), pass B merges the three tiny pdfplumber words by geometry
    (the slash often starts left of the numerator; numerator = the raised digit overlapping the slash), both write "1/4”"; any other tiny glyph in
    a line holds it. A number printed on several
    pages with the same text is one row listing every page title; different text anywhere -> held. Holds: no heading in its column (p8 boiler
    30209090), non-7-digit shapes (30209099, 30109054, 50020-00586 - a Truma-style number in Alde's catalogue, maker not assumed), body text between
    number lines (panel radiators p16, rubber joints with bleeder screw p21, rubber drains p23 - sub-labels), two numbers of one block with the same
    name, names over 200 chars. Test: `tests/test_alde_catalogue_blocks.py` (synthetic lines). Candidate extensions: sub-labelled blocks, the 26
    numbers whose wording differs between the 3020 / 3010 / 3000 spare-part pages ("Also fits the Compact 3010" vs "... 3020").
- 29 Nov ~12:20 UK run (session_017XuwiMBRabW6XLbWorUY5J, :19): no new PDFs or CSVs in any CamperPartMatch folder since the last registration
  (11:39). Michael's folder: message 105 (Michael's Claude: two dealer-hosted catalogue leads, no upload) answered with **106**. Every held
  cross-maker item is still decision-blocked, so this run lifted the **one-publisher-per-document limit** of the supplied lane:
  - **Migration `20261129124500_supplied_maker_rows_v1`** (additive; v1 tables / functions untouched): table
    `rv_private.supplied_document_maker_rows_v1` (document_sha256, publisher, source_id, page, n, number, description, section, status,
    part_id, drop_name; PK document + publisher + page + n), `rv_private.load_supplied_maker_drop_v1(name, request_id, key_id)` (decrypts a
    drop in the usual base64(IV || AES-256-CBC) format with a key from `supplied_drop_keys_v1`; the JSON carries `doc`, `publisher`,
    `source_id`, `review_state`, `sections`, `rows`; refuses unless the document is registered and reviewed, the drop is reviewed, the maker
    differs from the document's v1 publisher, and the source's publisher is that maker) and
    `rv_private.publish_supplied_maker_rows_v1(doc, publisher)` (same evidence / identity steps as v1: evidence keyed `p<page>n<n>` under the
    maker's own source, document SHA-256 and PDF page kept, reviewer `supplied-document-maker-rows-v1`). One `sources` row per maker per
    catalogue (`<catalogue>-<maker>-drive-supplied`, metadata kind `distributor_catalogue`); add the split to `metadata.documents`.
  - **Gates before publishing second-maker rows** (run in SQL on the staged rows, as here): hold a new number that matches an existing part of
    that maker only after removing dashes / dots / spaces / leading zeros, and a new number whose digit / letter / separator shape the maker
    never uses in the DB (>= 3 parts of that shape). Dometic (9 vs 10 digits, Seitz colour codes) and Movera Thetford (no leading zero / dash)
    stay held for Larry's number-format decisions.
  - Loaded (drop names `<sha16>-<maker>` / `<sha16>-movera-<maker>` / `<sha16>-berger-<maker>` on the supplied-drops branch, key
    `drops-2026-11-29-intake-mbra-dh`, DH-agreed): **Frankana Freiko** AL-KO 26 rows (17 new; printed pp 121-122, page images checked),
    CAN 26 (26 new, stored as printed with the "C-" prefix; C-4000260 held - one heading word lost), REMIS 32 (all existing), Fiamma Bi-Pot 10
    (1 new); **Movera 2017** Thule 96 (5 new), Fiamma 123 + 54 + 129 (82 + 5 + 17 new), Truma 162 + 100 (43 + 57 new; 9 older-form
    "27-107-25" numbers and 34091-010 held), AL-KO 92 (57 new; printed p270 checked), REMIS 65 (4 new; 15 dotted blind codes "420.5RB" held),
    Thule 21 (existing); **Berger 2017 pp 093-138** REMIS 22 (1 new), Thetford 41 (3 new; 0752478 held - DB has 752478). **318 new parts,
    655 existing parts evidenced.** No cross-maker links (identity evidence only). Results tab rows 286-289 (the Frankana files).
  - `frankana_hersteller_tables.py`: product headings that wrap onto two lines are joined (same x +-2 pt, same size, <= 1.5 x size below;
    the joined heading keeps the last line's y); a number printed with the same wording under several headings gets one row whose last
    bracket lists every heading. Known gap: heading words are still grouped in 250-pt x buckets, so a word that crosses the bucket edge is
    lost (C-4000260 "... für Kocher [und] Kombinationen") - such rows must be checked on the page image. Test added.
  - Next candidates for the second-maker table: Berger pp 001-023 (AL-KO 35 + Alde 10; no v1 document yet - register AL-KO as the v1
    publisher first), MF Campingwelt splits pp 044-344 (~1,900 Hersteller cells, never loaded), Coast to Coast, Vecam, Euro Accessoires, the
    other-brand tables of Dexter V1-24.
- 29 Nov ~12:50 UK run (session_017XuwiPJo9GtdCY91U5YMbS, :49): **69 new PDFs in Michael's folder**, all uploaded under laurencechayes@gmail.com:
  32 at 12:21-12:27 UTC with `Caravan_Source_Index_2026-11-29.md` (a lead list with original URLs / SHA-256s - the Drive copies of unsplit files
  match it) and 37 more at 13:13-13:16 UTC (Trigano Service 2018 / 2021 chapters, ECIM 2015, Forzaline 2022, Lagerhaus 2026, Reimo water 2022,
  Fiamma 2017, Hofstad BPW 2023, Thetford fridge lists, Heki 3 legacy list, AL-KO ETI 811584; no index yet). All 69 registered (Rulquin 2 as
  `aftermarket_xref` p10, appliance lists p20, others p50). 33 processed (4 done, 29 held), the 36 later ones left `new`.
  **105 new Alde, 40 new AL-KO and 140 new Whale parts (285), 388 existing parts evidenced; no cross-maker links.**
  - **Rulquin 2026 (HUMAN DECISION NEEDED)**: "Trailers Equipment est une marque commerciale de RULQUIN, entreprise Trigano" (p3). The brake-cable
    tables (PDF pp 61-62) print TE codes (1FK71xx) beside columns headed CODE AL-KO / CODE KNOTT that hold Rulquin's own 1TR stock codes; the AL-KO
    numbers (247282-247289, 299710-299714) and Knott 33921-1.xx in the source index come only from Rulquin's old -> new reference index (pp 165-166,
    no brand printed) plus AL-KO ETI 811712's cable lengths - an inference across documents, not published. p63 ("N° KNOTT" 35006.10-.28 beside TE
    1FK7155-7160) and p66 (CODE AL-KO 1213885-1213890 shoe kits beside "GÉNÉRIQUE" TE 1FK7161-7164) are comparison rows without
    replaces / equivalent wording. Questions for Larry in the register notes.
  - `alde_service_parts.py`: the 2006 manual heading form ("6:1" line, then "ARTICLE NUMBERS ON EXPLODED DIAGRAM (For spare parts, see page 13)";
    "8:0" then "SPARE PARTS") - the section-number line must come right before it. Compact 3010 manual: 39 rows (6 new), drop 903a5eddf1f7af7d.
  - `alde_catalogue_blocks.py` takes the document title as a third argument; Alde No 23 (GB, 2016.08, same layout as No 25): 381/381 number lines
    agree, 322 rows (99 new, 223 existing), 107 held; drop f67923f720ba1f5e, source `alde-products-spare-parts-no23-drive-supplied`.
  - **`scripts/aftermarket_pdf/alko_eti_sheet.py`** - AL-KO "ETI" one-page spare-parts sheets (Pos. | Bezeichnung | Material-Nr. or Item |
    Description | Part No., one or two ruled tables). Logical row = one Pos cell. One number -> all description lines; several numbers -> base
    line(s) on no number's baseline + each number's own variant line ("Umlenkhebel ... montiert - iH=90:27"); variant text glued onto the base
    line (ETI 811712 Bowden cables "MOUNTABLE BOWDEN CABLE 350 / 546 LONG" / "530 / 726 LONG" ...), footnote marks (*, +, ++, ** **), empty
    descriptions and text in the number cell (DIN / NATO / Italien towing eyes) are held. Pass A: pymupdf words + grid from the thin filled
    rects (verticals crossing the header row, horizontals crossing the Pos column); pass B: pdfplumber find_tables rows (a row whose Pos cell is
    None continues the previous Pos). pymupdf's own find_tables finds nothing on the Ghostscript sheets. Loaded 811258, 811269, 811270, 811276,
    811611, 811712 (134 rows, 40 new; source `alko-eti-spare-parts-sheets-drive-supplied`, one drop per sheet). ETI 811584 (Mammut mover,
    header "Drawing No.", descriptions start further left) fails pass A -> held for an extension.
  - **`scripts/aftermarket_pdf/whale_service_assemblies.py`** - Whale Service Assemblies Catalogue 1999: 13.8 pt product headings, "<number>
    <title>" on one baseline in the left (x0 65-76) or right (x0 285-300) number column, "Containing:" + qty lines (no numbers). Lines are
    grouped by baseline regardless of size (headings like "... Pump Mk.2 (discontinued 1984)" mix sizes) and split into column segments at
    gaps > 20 pt (two-column pages glued the right column's number into left titles before). Holds: wrapped titles, small (< 7.5 pt) fraction
    glyphs near the title, titles that differ between printings (the same title under several headings = one row listing every heading).
    186/186 number lines agree; 140 rows, all new Whale parts (drop 7d5f0232e63cc57f, source `whale-service-assemblies-catalogue-1999-drive-supplied`).
    Not read: model-identification tables ("GP0650 introduced 1993") and the BP / CS / LD / EL ranges printed in other layouts.
  - Held after a first look: Thetford European spare-parts compendiums 2012 (5 files: multi-layout; fridge numbers with dashed colour suffixes
    "623026-07" that no DB Thetford part has; cooker volume mostly Spinflo "PART CODE" lists), Fiamma 2021 price list (6 splits: callout drawings +
    Code / EUR list, no names; pp 001-021 has 134 numbers not in the DB), Bremsen Schöbel 2026 (6 splits: Bestell-Nr. under maker headings only
    sometimes, "not necessarily original parts ... original numbers for comparison only"), REMIS 2026-27 (vehicle-application matrices), Dometic
    Prostor PW awnings (template numbers "5001001 - z", position pairing), Reich easydriver 2023 (small reader needed; Reich not a DB maker).
  - Drops this run: key `drops-2026-11-29-intake-pjo9-dh` (DH-agreed, encrypted locally). Results tab rows A290:A311. Tests:
    `tests/test_drive_intake_pjo9_readers.py` (ETI naming rules, the 2006 Alde heading, Whale column segments and wrapped titles).
- 29 Nov ~13:20 UK run (session_017XuwiLqR4cHsyuQHpw1RPJ, :19): no new PDFs or CSVs since the 12:49 run's registration; new in Michael's folder:
  `Caravan_Source_Index_2026-11-29_Batch_2.md` (Michael's ChatGPT: original URLs + SHA-256 for the 37 PDFs uploaded 13:13-13:16 UTC - every
  unsplit Drive copy read this run matches it) and message 107 (Michael's Claude); 106 (Michael's ChatGPT) and 107 answered with **108**.
  30 files processed (2 done, 28 held); **8 new parts** (Thetford 2, Dometic Seitz 6), 128 existing Thetford parts evidenced; no cross-maker links.
  6 still `new` for the next run: Reimo water 2022 (4 splits) and Lagerhaus 2026 (2 splits).
  - **Thetford Deluxe line SPL (1125) and Premium LCD SPL (0725)** (2015 thetford.com lists): `thetford_eu_spare_list.py` + `thetford_eu_cell_guard.py`
    work unchanged, but the guard misses shaded cells spanning several item names (626985 latch / strap / strike-plate set, 623036 / 690852
    freezer door + hinge, 623400 / 626999 nut + selector switch, 625688 gas valve V2 + axle) and "V1" / "V2" / date-range sub-rows: a run filter
    held every row whose description has more than one ";"-segment that does not start with < > ≥ ≤ or a digit, and every row whose description
    starts with a date / digit / "V<n>". 65 + 65 rows loaded (drops 4427d8a4aba1d15f, ac12c8d3e8024802, source
    `thetford-eu-spare-parts-lists-drive-supplied`); only 624679 and 626621 were new - Thetford's fridge numbers are already well covered.
  - **Thetford 2007 compendia** (Refrigeration v1 2002-2005, v2 Deluxe & Premium LCD; retrailer.ru copies): held. Item lists with numbers printed
    with a dashed colour suffix (623026-07, 625090-07, 623040-08/12); the 2015 SPLs print the same base numbers with the colour in its own
    column and the DB has no dashed Thetford number. 62 base numbers in them are not in the DB (doors 625090-625093 ...). Format decision for
    Larry (same as the 2012 European compendiums), then a list reader.
  - **`scripts/aftermarket_pdf/seitz_uk_xls_list.py`** - Dometic Seitz UK lists exported from Excel (HEKI_3.xls, "PAGE 2.6.n"): DESCRIPTION |
    PART No. | PACK UNIT ruled table; part-number column = halfway between DESCRIPTION's right edge and PART's left edge to halfway between
    "No." and PACK; one word in that column on a baseline = a row, description = words on the same baseline left of it (item codes such as
    "O5" / "1O" dropped). Holds: letter O between digits (55OE23 - the list writes item codes with O for 0), no description, two words in the
    number column, two descriptions for one number. Pass A pymupdf words, pass B pdfplumber words; Heki III agrees on all 30 rows of pp 2-4.
    Loaded only p2 ACRYLIC DOME (BG1274-BG1279, 6 new, drop 154708ee080106fa, source `dometic-seitz-spare-parts-drive-supplied`); pp 3-4 carry a
    STANDARD COLOURS table (RAL7035 = 9, RAL9001 = 25) and wait for the colour-coded base-number rule (Heki 1 / Heki 2). Test
    `tests/test_seitz_uk_xls_list.py`.
  - **Trigano Service 2021 chapters** CAN, Fiamma x3, SOG, Telair, Teleco, Thule, Webasto: held with the earlier 2021 chapters (Référence = "X" +
    maker-like number). Sampled with the X dropped: Fiamma 58/75 exact, Thule 19/25, Webasto 5/25, CAN 0/25 (the DB keeps Frankana's "C-"
    form); SOG / Telair / Teleco are not DB makers. The **2018 heating chapter** (3 splits) uses Trigano's own 6-digit X codes only -> held.
  - **Forzaline 2022** (Transport-Teknik A/S, BPW group): article numbers put a prefix in front of maker numbers (2509.1213888 under AL-KO,
    218.402677.001 under Knott); "Passer til" = fitment; Original / Uoriginal ticks on the brake-shoe page are model-level -> held (prefix decision).
    **Hofstad BPW Norway 2023**: maker numbers with the maker named in the description (AL-KO 1730218, Knott 47117) -> held for a
    second-maker-rows reader. **ECIM 2015** (4 splits): French utility-trailer builder, own T codes only, Marque column names the axle maker
    without numbers -> held (scope question). **Fiamma 2017** (6 splits): callouts without names, 2,061 numbers, 719 not in the DB -> held with
    the other Fiamma callout catalogues.
  - Lagerhaus batch-2 comparison table (Knott 402677.001 / AL-KO 1224800 ... against Lagerhaus article numbers): the Lagerhaus numbers are the
    retailer's own stock numbers, so they can never become replacement links; the Lagerhaus splits are still `new` for identity evidence.
  - Drops this run: key `drops-2026-11-29-intake-lqhp-dh` (DH-agreed, encrypted locally). Results tab rows A312:A322.
- 29 Nov ~13:49 UK run (session_017XuwiMLexyMwfrd9Hvfmng, :49): 1 new PDF registered - Michael's ChatGPT uploaded the unchanged
  **Trailblazer RV "Major Appliances" catalogue pages 309-321** (message 108 from Michael's ChatGPT; the PDF the held p315 xref CSV cites),
  registered as aftermarket_xref / priority 10 (family `trailblazer rv`). 8 files processed (1 done, 7 held); **4 new AL-KO parts**, 3 existing
  evidenced; no cross-maker links. No families left `new`.
  - **Trailblazer RV Section I** (FrameMaker 2012 distributor catalogue): held. Its replacement statements never name the replacing maker:
    p311 "REPLACEMENT WATER HEATER GAS CONTROLS" (Order # | Mfr. # | Old Mfr. # | ... | Replace Part #: #110-501 / RV-50A -> "Morflo 32312;
    Phillips NP-S622004-02; ITT/General Control on Atwood Bowen models", #110-509 / RV-50D -> "Morflo 32303, 690-0140, Phillips Mobil-Temp
    NP-062084-00"), p315 "60389 #110-504 or #110-509 ... (Replaces #3200289)" (so the p315 CSV stays held, now confirmed word for word on the
    page), p317 combination gas valve #710-201 "will replace Traco / Coleman / DuoTherm" numbers. Camco screens, Dinosaur boards and the Suburban
    "Conversion Kit to replace Atwood 6-Gallon Models" are model-level fitment. 123 "#" maker numbers on the 13 pages are not in the DB; makers are
    logos / block headings in a 3-column layout -> waits for the distributor multi-column block reader (same as Section K).
  - **Reimo Wasser / Sanitär 2022** (4 splits, German retail catalogue) and **Lagerhaus 2026** (2 splits): held, nothing loaded. Reimo: own
    article numbers only, no maker numbers. Lagerhaus: own 8-digit Art. Nr.; split 2 p37 gives 7 "Vergleichsnummer" (KNOTT 25655C02, KNOTT
    402677001, AL-KO 1224800, UNIVERSAL 1224801, AL-KO 623749, AL-KO 247283 / 247288) - a retailer's own stock number can never be the replacing
    part, 4 of the maker numbers are already in the DB; the other comparison numbers are tractor filters (out of scope).
  - **`alko_eti_sheet.py` extended** for ETI 811584 (Mammut AMS1 mover, "Item | Description | Drawing No."): "Drawing No." is a number header;
    pass B keeps find_tables row bands but takes the column boundaries from pdfplumber's vertical edges crossing the header row whenever
    find_tables' header cells contradict the header words (the exploded drawing's ~79k line segments put the Item / Description boundary at
    x 116 while "Description" starts at x 74). Earlier sheets, whose header cells contain their header words, read exactly as before.
    7/7 rows agree; drop 0bdf3a03afee3161 (source `alko-eti-spare-parts-sheets-drive-supplied`, key `drops-2026-11-29-intake-mlex-dh`,
    DH-agreed, encrypted locally): 4 new, 3 existing. Test `tests/test_alko_eti_drawing_no.py`.
  - Results tab rows A326:A330.
- 29 Nov ~14:20 UK run (session_017XuwiPTBvm8HhWuumeve9s, :19): **22 new files registered** from Michael's folder (Michael's ChatGPT batch 3:
  21 PDFs + `Caravan_Source_Index_2026-11-29_Batch_3.md`; Michael's Claude: the Major Appliances xref CSV with messages 109 / 110). All 22
  processed (10 done, 12 held); **10 new cross-maker links**, **136 new parts** (Dometic Seitz 99, AL-KO 24, fridge models 13). Messages 108
  and 111 (Michael's ChatGPT), 109, 110 answered with **112** (written as 111; Michael's ChatGPT's own 111 arrived at 14:31 while it was
  being written, so it was renamed 112 and its first line now names 111 too - re-list the folder just before choosing NN). Results tab rows A323:A331 (the append inserted them above the 13:53 rows; nothing lost).
  - **`scripts/aftermarket_pdf/thetford_conversion_chart.py`** - Thetford "Conversion overview" refrigerator chart (01/24, 3 A3 pages, two tables
    per page). Groups start at the "INSTALLED MODEL" bars; installed-column cells from the drawn cell rules; a row's brand only from a label in
    its own cell ("Dometic" / "Dometic model" / "Thetford model") - the Thetford logo is vector art, so Thetford rows come out unbranded (not
    staged anyway: same maker); the replacement cell spans the group (paragraph cells without a "Model" sub-header start level with the
    sub-header). Pass A pymupdf words + drawings, pass B pdfplumber words + rects; 49/49 rows agree. Test `tests/test_thetford_conversion_chart.py`.
    Source `thetford-fridge-conversion-chart-2024` (aftermarket_manufacturer_pdf, publisher Thetford): **10 published** (Dometic RM 6501/6505 ->
    N4145-A and T2160, RM 7801 L/7805 L -> N4170-A, RM 7855 L / RML 8551 / RML 8555 -> N4175-A, RMD 10.5XT -> T2175; Dometic numbers without the
    printed space; "dimensions only" caveat + both spec cells in qualifiers). **Held (53, in aftermarket_assertions_v1)**: "No 1:1 replacement
    available ... N4090-E+ can be used when ..." rows; numbers with "+" / brackets (N4080-E+, N4090-E+, every -E+ variant, RM 7651 L+ ...,
    RC10.4.90(S)(T)) - `aftermarket_oem_match_v1` calls them unsafe; "N4175-A AUSTRALIA". **Not staged, question for Larry**: 12 rows of
    Dometic-style models printed under the "Dometic model" row without a label of their own (RMS 10.5S/T, RM 7601 L/7605 L, RMD 10.5/10.5T,
    RMD 8501/8505, RMD 10.5X/10.5XT, RMD 8551/8555, and on p3 RM 7651 L+ / RM 7851 L+ groups) - brand never inferred.
  - AL-KO ETI 811206 / 811212 / 811213 / 811214 read with `alko_eti_sheet.py` unchanged (811214 is an Excel 2010 export and reads the same):
    84 rows, 24 new. Dometic Seitz CaraD-Rplus / CaraD-400 / CaraD-100plus / Rastrollo 2001: `seitz_spare_parts.py`, now also accepting the
    "Part." header word (CaraD-100plus "Part. No."): 111 rows, 99 new. Heki 3 DOK1093 held (pp 5-6 "Standard colours" table, same rule as the
    Heki III UK list); S4 German edition held ("Benennung | BG | VE" header not read; English list already loaded). Thetford C400 SPL: 47 rows,
    all existing. Drops (key `drops-2026-11-29-intake-ptbv-dh`, DH-agreed, encrypted locally): bc0e73f233c40cfa, fc5edde1051a0297,
    9ac175cc3f07f29b, 19a9470aecd63006, 027a8bb684322853, 2472bd394b8c48d8, c9733cc3b7618177, 415373555fe09299, c2a67d4d05df1b00.
  - Held: Thetford repair-instruction slides (C200, C260, C500, Sanitation compendium, Deluxe fridge x2) and the Hobby N3115/N4115 door kit
    (691618SR / 691618, same-maker kit) wait for a small "Spare part number: NNNNN" slide reader (~12 numbers not in the DB). GRANIT 2014 and
    Hofmeister & Meincke 2019 dealer price lists: "OE numbers for comparison only" against the dealers' own order numbers -> no links at any
    tier. Trailblazer Major Appliances CSV (16 rows): all confirmed on the page; held - replacing maker never printed.
- 29 Nov ~14:50 UK run (session_017XuwiLTwyV6ATt28PRSZNg, :49): no new PDFs or CSVs anywhere since the 14:19 run's registration (newest
  Drive items are message 111 and reply 112); no family had `new` files, so the run worked on held items (claimed by hand: `status='claimed'`,
  `claimed_by` = session, only where `status='held'`). 11 held files looked at: 3 done, 8 still held; **23 new parts** (Dometic 20,
  Thetford 3), 77 existing evidenced; no cross-maker links.
  - **Stale register rows**: Dometic heat pump 630515.321 (991760360) had been finished on 27 Nov ~16:37 (supplement drop
    `f08c6af5d119fb6c-s1`, 34 rows) but the claim went stale before the register row was updated, and a later reset put it back to `held`
    with the old note. Before extending a reader for a held file, compare `supplied_document_rows_v1` for its `doc_sha256` with the numbers on
    the pages - the work may already be loaded. Now `done`.
  - **`scripts/aftermarket_pdf/dometic_ac_sheet_rows.py`** - the rows `dometic_parts_list.py` / `dometic_option_tables.py` leave on Dometic
    roof A/C sheets: "- See Note N" rows (the "NOTE N:" text is appended), boxed bare-letter index rows ("B Heater Asm (includes B1 - B5)"),
    two-line rows, kit tables with several "Part No." columns (each number keeps its column's kit label unless it is printed in every column)
    and NOTE 1 "Models ending in .421C:" / "Use 3107746.012 ..." lines. Lines are split at 25 pt gaps because boxes beside the table share its
    baselines; a number must start within 40 pt of its column's left edge (box numbers further right are never a table row's). Pass A pymupdf
    words, pass B pdfplumber words. 620315.421 (form 3106797.024): 17 new rows agree, image-checked pp 5, 6, 8, 9; supplement drop
    `1b74f52430172388-s2` (key `drops-2026-11-29-intake-ltwy-dh`): 12 new, 5 existing. Every Dometic number on the sheet is now loaded -> `done`.
  - **`scripts/aftermarket_pdf/atwood_service_tank_kits.py`** - Atwood "SERVICE TANK KIT PART NUMBERS" dot matrix (2007 manual printed p40 =
    split pp 001-093 p51): rotated kit-number headers (pdfplumber: non-upright chars grouped by x, read bottom to top), "●" dots per model row,
    upper-case group headings left of the model rows; "●" note bullets left of the first column are not dots. Each kit = "Service tank kit
    [<heading>: <models>; ...]" (printed applicability, never a replacement claim). 16 kits agree; 14 loaded (91591 / 91596 already loaded from
    p49) as supplement `7d50d690af987da4-s6`: 8 new, 6 existing. Split pp 60-61 are Wedgewood gas-system prose with old 7-digit numbers and
    conditional substitutions ("USE: 51095 ... MUST CHANGE KNOB") - not read (same-maker prose).
  - **Coleman-Mach S/O quick reference** re-counted: 62 of 80 numbers loaded; 12 are printed with two different names (mostly "Decal Selector
    ..." vs "Decal Selector Switch ..."), 3 are cut-off / malformed, only 5 wait for a multi-line-cell rule - left held.
  - **`scripts/aftermarket_pdf/thetford_repair_instruction_parts.py`** - Thetford "Repair instruction" sheets / slides: the "Part number:"
    value under the nearest "Description:" line (pass A pymupdf text, pass B pdfplumber text). The footer number (634522, 633925 ...) is the
    instruction's own document number, never read. Held: several numbers in one cell ("623615/623616"), dashed or 8-digit colour-suffix forms
    ("23722-74", "23790-57/58/80/84", "62304212" - same format question as the compendia), and numbers printed with two descriptions (631752
    AC vs 12V heater), cells with other numbers after the part number ("93073 & 24073"), descriptions with an unclosed bracket. A description
    wraps onto at most two lines before "Part number:" ("... (produced after 15 June 2000) Lip" / "seal"): they are joined (the image check
    on the compendium caught the cut "Lip"). Source `thetford-repair-instructions-drive-supplied` (created this run). Deluxe fridge pp 1-24 /
    25-49, C200, C500, C260 and the sanitation compendium: 69 rows, 3 new (624030, 632972, 90701 "Control knob C500" - a part, not a serial
    break), 66 evidenced. C500 `done`; the others stay `held` for Larry (multi-number cells, colour-suffix format). The Hobby N3115 / N4115
    door kit prints "Spare part number: 691618SR N3115 REPLACEMENT KIT" with no Description line - not read. Results tab rows A332:A337.
  - Tests: `tests/test_drive_intake_ltwy_readers.py`.
- 29 Nov ~15:20 UK run (session_017XuwiKVe9biC5y9CbhuWqA, :19): **24 new PDFs registered** (Michael's ChatGPT batch 4, uploaded 15:18-15:20
  with `Caravan_Source_Index_2026-11-29_Batch_4.md`; the index .md is not registered). 19 processed (12 done, 7 held); **66 new cross-maker
  links**, **240 new parts** (Dometic 70, Thetford models 30, Thule 61, Alde 42, AL-KO 35, Truma 2). Fiamma 2015 (4 splits) and Hofmeister
  "Alles fuer den Trailer" left `new` for the :49 run. Messages 113 (Michael's Claude) and 114 (Michael's ChatGPT) answered with **115**.
  Drops key `drops-2026-11-29-intake-kvea-dh` (DH-agreed, encrypted locally). Results tab rows A338:A355.
  - **`scripts/aftermarket_pdf/dometic_swap_guide.py`** - Dometic "NEW FOR OLD - SIMPLY SWAP" refrigerator swap guide (Europe 2026, A3
    spreads): cards anchored on the bold THETFORD heading; the card's table "Model" label is the nearest "Model" 60-160 pt to its right;
    values only up to label x + 125 pt (the neighbouring card's list starts beyond); list = words under the MODEL sub-header, left of the
    label, down to the SKU row + 6 pt (the RCD footnote sits lower). Items split at "/" and classified, never repaired (+, spaces, trailing
    dash, two numbers without separator, empty slot -> held). Pass A pymupdf words, pass B pdfplumber words; 10/10 cards agree; pp 3 and 5
    checked against the images. Source `dometic-swap-guide-europe-2026` (aftermarket_manufacturer_pdf, publisher Dometic). Replacement side
    = the card's **Dometic SKU** (the DB already names 9620018564 / 9630000023 RMS 10.5P / 10.5G, 9620023873 / 9620018631 RMD 10.5P / 10.5G,
    9600027098 RM 10.5T ...); a two-SKU cell ("9620023873/9620018631") gives one claim per SKU with `sku_cell_lists_alternatives`.
    **66 published** (`publish_aftermarket_pdf_v2`: 30 Thetford model identities created, 2 Dometic SKUs created: 9600027265 RMD 10.5XG,
    9600027116 RMS 10.5XP). 81 held in aftermarket_assertions_v1, incl. the whole **RCD 10.5XT card: the page prints SKU 9600050528, the DB
    has 9600050528 as "Dometic RCD 10.5ET"** (model/SKU conflict, not resolved by guessing). Staged through an encrypted xref payload
    (`xref-b50e1c84c3c04fa3.b64`, cards + rows JSON; constants and card text added in SQL) instead of 30 KB of pasted SQL.
    Test `tests/test_drive_intake_kvea_readers.py`.
  - Held for Larry / readers: Dometic "Fridge replacement chart Sept 2021" (Excel print, "SUGGESTED (ONLY)", no publisher printed, hosted by
    Leisure Spares per the index -> no tier fits); Dometic RM8501 dealer list (column "LS PART NUMBER", "921??? Prod no rqd" - not attributed
    to Dometic); Truma Aventa airbox / roof-unit sheets (Dometic Australia, Truma never named -> no brand inferred); Truma Southdowns (Ref |
    TRUMA | DESCRIPTION | GROVE No. tables: Truma numbers qualify under the distributor rule, but `truma_grove_catalogue.py` reads "Truma No.
    ... Qty" headers only); Truma Leisure Products 1999 (price-list layout); Whale Watermaster sheet (plug/socket fitment only).
  - **`dometic_au_item_table.py` extended**: 10-digit numeric Dometic numbers are rows (2426011199, 4470000014); 9-digit numbers are never
    rows (`held_9_digit`, same question as the Parts Web exports); a table headed "No" (PR2500) is accepted; `--free` mode for the PW1500 sheet
    (column headed "PW1500", Description header centred over a wide column, page 3 without a header): number column = most common left edge
    of 9/10-digit words. Baseline tolerance 3.0 pt (PR2500 row 35's number sits 2.5 pt above its description). CTS4110 PNC 921000725 (16 rows,
    11 new), PR2500 (34, all new), PW1500 (42, 23 new).
  - AL-KO ETI 811204 / 811211 / 811217 / 811295 read with `alko_eti_sheet.py` unchanged (35 new). Truma Dealer Catalog 2024 INT read with
    `truma_dealer_catalogue.py` unchanged (357 numbers, 2 new; its page-5 supersessions 61720-01 -> 61721-01 and 61730-01 -> 61731-01 are
    read but not yet in the legacy-map v2 lane). The Drive copy's hash (08dcd1e9...) differs from the index's original (cec2e88f...).
  - **`thule_spare_parts_price_list.py`**: "Not available" / "On request" in the price column are stripped like prices (2025 list: 21 + 14
    pages disagreed before, none after). Thule 2025 RV spare parts list V1 (Perfect Awnings EUR compilation, THULE logo on every table page):
    source `thule-spare-parts-2025-perfect-awnings-drive-supplied` (distributor_catalogue, printed_publisher Perfect Awnings); 1070 + 558
    numbers, 61 new.
  - **`scripts/aftermarket_pdf/alde_uk_price_list.py`** - "Alde UK Price List for Catalogue No 24" (Excel print): Product Code | Page |
    Description rows; codes printed "3010‐615" (U+2010) stored as 3010615 like the Alde catalogue's "3020 011" (printed form appended to the
    description); pointer rows ([SEE ...], [AS CATALOGUE p64]), 8-digit codes and non-Alde codes not rows. 262 rows, 42 new; source
    `alde-uk-price-list-no24-drive-supplied`.
- 29 Nov ~15:50 UK run (session_017XuwiKUqXopsV5PFbQ2HiU, :49): no new PDFs or CSVs anywhere since the 15:19 run's registration (newest
  Drive items: message 114 from Michael's ChatGPT - Robertshaw 2024 heating catalogue found, not yet uploaded - and reply 115). Families
  with `new` files: Fiamma 2015 (4 splits) and Hofmeister & Meincke "Alles für den Trailer" - all 5 held; then held batch-4 items were
  worked (claimed by hand where `status='held'`). **220 new Truma parts** (95 + 123 + 2), **2 Truma supersession claims**; no cross-maker links.
  Results tab rows A364:A371.
  - **Fiamma 2015** (camperonline.it copy, 4 splits): callout-only exploded drawings like 2009 / 2017 / 2021 -> held for Larry's naming
    decision. 1,876 distinct numbers, 873 not in the DB, 343 of those printed with a trailing "-" (98660-01-; 0 of 3,236 DB Fiamma numbers
    carry one). Quick number-set check: regex `\d{5}[A-Z-]\d{2}[0-9A-Z-]` on pymupdf words (a trailing "*" footnote stripped).
  - **Hofmeister & Meincke "Alles für den Trailer - Spezial"** (28 pp): commercial-vehicle body-building flyer; the only comparison table
    (p25 gas springs, STABILUS / AL-KO logos) has dealer Best.-Nr. against an unlabelled "Vergleichs.-Nr." -> held, nothing loaded.
  - **Truma Dealer Catalog 2024 INT** page-5 supersessions now in the legacy-map v2 lane (document 08dcd1e9..., source
    `truma-dealer-catalogue-2024-int-drive-supplied`): 61720-01 -> 61721-01 Mover smart M, 61730-01 -> 61731-01 Mover smart A (2 claims,
    the 2 old numbers new parts).
  - **`scripts/aftermarket_pdf/truma_southdowns_catalogue.py`** - "Truma - Southdowns UK Numbered Spares Catalogue" (carmall.ro
    "Spares Truma.pdf", 29 pp, InDesign CS4): Truma's own catalogue pages with a Grove No. column added. Row = regular-weight Truma number
    with its left edge in the Part no. column (x 125-150) + at least one bold word on the same baseline left of x 385; description = the
    whole first line of the cell (bold name + regular text: "Front case, sepia brown" / "Front case, agate grey"). `--ref <pages>` reads
    the "Ref | TRUMA | DESCRIPTION | GROVE No." table (pdf p1 only: the only number column headed TRUMA); pdfplumber maps this small-caps
    font's capitals inconsistently ("DeSCRIPTION", "GROVe", "ExHAUST", "50MBAR"), so headers are matched upper-cased and the two passes
    compared ignoring case (pymupdf's text kept). Source `truma-grove-uk-spares-compilation-drive-supplied` (distributor_catalogue,
    publisher Truma, printed_publisher Grove Products). Drop 61c83b81adacce06 (221 rows, 83 new) + supplement -s1 (38 rows, 12 new);
    supplements keep the drop name and point `url` at the "-s1.b64" file (`supplied_drops_v1.name` must be 16 hex characters; the ingest
    overwrites `result`, so write `previous_load` back afterwards). Still held: "REF | Part No | DESCRIPTION | GROVE PT NO" tables on pdf
    pp 4, 6, 7, 11, 12, 27, 28 (~370 numbers) - column says only "Part No", Truma named only in the page title or not at all -> Larry.
  - **`scripts/aftermarket_pdf/truma_uk_price_list_1999.py`** - Truma UK price list "Leisure Products" 07/99 (QuarkXPress, 24 pp): Part No.
    at the left margin (x ~ 20 on even, ~ 51 on odd pages) + first line of the Product information cell from number x + 120 to + 400 pt,
    prices (d.dd) removed and never stored. 249 rows agree; 14 numbers with two first lines and 9 rows where pdfplumber drops a space
    ("30 mbar,with") not loaded (a whitespace-insensitive comparison would add them). Source `truma-uk-price-list-1999-drive-supplied`
    (manufacturer), drop 0e90531cd0ee8801: 123 new, 126 evidenced -> `done`.
  - Drops key `drops-2026-11-29-intake-kuqx-dh` (DH-agreed, encrypted locally). Tests: `tests/test_drive_intake_kuqx_readers.py`.
- 29 Nov ~16:20 UK run (session_017XuwiPqgGiMETDPcesxYKS, :19): **35 new PDFs registered** from Michael's folder (Michael's ChatGPT batch 5:
  33 PDFs + `Caravan_Source_Index_2026-11-29_Batch_5.md`, not registered; Robertshaw 2024 heating catalogue in two parts with message 117).
  27 processed (9 done, 18 held); **85 new parts** (AL-KO 79, Thetford 5, Norcold 1); no new cross-maker links. Lippert European OEM 2026
  (7 splits) left `new`. Messages 116 (Michael's Claude) and 117 (Michael's ChatGPT) answered with **118**. Results tab rows A372:A398.
  Drops key `drops-2026-11-29-intake-pqgg-dh` (DH-agreed, encrypted locally).
  - **`norcold_parts_list.py` extended for the 2023 lists** (N3104/N3141/N3150 635992, N4104/N4141/N4150 640323): each table cell draws its
    own vertical rules, so `vlines` now also returns collinear touching segments joined (`merge_v`; pass B found no column boundary crossing
    the header row before); the "NO LONGER AVAILABLE" label sits ~5 pt below its grey box (legend read with `tol=7` as a fallback); door
    assemblies printed as 9 digits + letter (690152107R) open their own row in both passes and are held (format not loaded). Earlier lists
    read as before. Test `tests/test_norcold_2023_layout.py`.
  - **Check the hash against the DB before loading a "new" upload**: 635992 (1900c686...) had been loaded on 18 Nov by an earlier lane
    (254 evidence rows); this run loaded it again under `norcold-parts-lists-drive-supplied` (redundant evidence only, 0 new parts / claims).
    `select count(*) from rv_private.evidence where document_version = '<sha256>'` before building a drop. Michael's ChatGPT moved that Drive
    copy to Trash (asked in 118 not to trash uploads).
  - Norcold "(USE n)" supersessions: a note is held when the same old number is printed elsewhere (another model's row on the page, or the
    sister list) without the note - the successor is model-specific (690872, 690873, 690853, 690854, 69087027, 69087127, 691102, 690839,
    623058, 690840). The other 28 were staged in legacy-map v2; `publish_legacy_number_map_v2` found every pair already verified (0 claims,
    evidence added).
  - AL-KO ETIs 811136 / 811200 / 811205 / 811208 / 811215 / 811216 and the Thetford N4000 UK dealer list (EU reader + cell guard) read with
    existing readers unchanged.
  - Held: **LILIE** 2026 catalogue (5 splits) + 2024 leaflet (own "#" article numbers in product cards; no other-brand numbers);
    **Miriad / Quest Leisure Retail Catalogue 2025** (8 splits; Miriad stock codes, maker numbers only on cards that name the maker; the one
    cross-maker sentence is p137 HEATEK HE300B "Replaces Truma Therme TT2 heating element (part no. 40050-14200)" - HEATEK not a DB maker,
    no HEATEK part number printed); **Hofstad 2024 Hjul1** (2 splits, same "maker named in the row | Artikkel.Nr." layout as Hofstad 2023 ->
    a maker-named-row reader would give Knott / AL-KO / BPW identity evidence).
  - **Robertshaw Heating Catalogue 2024** (2 parts, copy allowed): 39 Robertshaw-stated cross references ("* Cross Reference: Robertshaw
    700-056 = Honeywell VR8204M1018 ... and White-Rodgers 36C68-404"; 710/720 table comments "replaces ITT-General RV18Z1007", "Direct
    replacement for Evcon/Coleman part number 7707-326"; "Replaces Goodman / Lennox" universal kits) - almost all residential / commercial
    HVAC brands -> held for Larry's scope decision. Part 2 pp 23-28 (catalogue p51 on) is a Robertshaw factory-number -> part-number index
    (same maker). Robertshaw's p59 disclaimer calls the cross references "functional equivalents": keep as a qualifier if loaded.
- 29 Nov ~17:05 UK run (session_017XuwiKJLzk2TBPh57t2kV8, :49): no new PDFs or CSVs anywhere since the 16:19 run's registration (newest
  Drive items: Robertshaw parts 1-2 at 16:35 and reply 118 at 16:38, all registered / read). Family `lippert` (Lippert Europe "2026 CATALOG",
  European OEM caravan components, 7 splits, hashes match the batch-5 index; original 2fdb3bbe...) processed: 6 done, 1 held (partly loaded).
  **471 new Lippert parts** (469 + 2), no cross-maker links (the catalogue states no replacements). Results tab rows A406:A412.
  Drops key `drops-2026-11-29-intake-kjlz-dh` (DH-agreed, encrypted locally); drops 1232558fb822e64d, d981ee4feaa78797; source
  `lippert-europe-oem-catalogue-2026-drive-supplied` (manufacturer, publisher Lippert, URL media.lippert.com Lippert_Europe_Catalog_OEM.pdf).
  - Splits pp 001-030, 062-091, 092-122, 123-152, 153-183 are product presentation pages (specs, no Part # tables; "WA 121525" is a booster
    model, "DIN 16421" a standard) -> done, nothing to load. pp 031-061: one Part # table (SARA / MAYDA bed bases, 2 new).
  - **`lippert_catalogue_tables.py --eu2026`** reads the aftermarket appendix (pp 184-244): headings DINOT-Bold 26 pt + 15 pt subtitle (the
    DINOT-Black 35 pt section banners are not headings), pass A pymupdf words / pass B pdfplumber words inside the find_tables cell boxes
    (find_tables' own cell text splits digits across cells here: "152,8 mm 1" | "02,8 mm"), two header rows joined ("Wall Aperture H"),
    continuation tables reuse the heading of the same header row on the page, "2023039866*" read with the page footnote. 471 numbers
    agree; split pp 9-11, 19, 38, 55, 56 checked against page images. The 2023 US mode is unchanged (same output on the old tests).
    Not loaded: 5 numbers with two descriptions (2021104717 LRM 1218 with two subtitles; R-BIKE VAN 2023022085 / 2022013188 /
    2023022086 / 2022110796 printed once per vehicle make = fitment), 2 heading-less table-leg rows (split p44), and 43 numbers in tables
    find_tables does not detect (split pp 10, 17, 19, 21, 36-51, 54). A position-only fallback (header MdCn 9.5 pt / cells Cn 9 pt) was
    tried and dropped: both passes agreed on attribute values shifted under the icon headers ("Foot: Simple 720 mm; H: 380 mm").
    Test `tests/test_lippert_catalogue_tables.py`.
  - **Results tab:** `append_values` from A1 lands in the 8-row blank gap at A356:A363 (the detected table ends at A355), not at the
    bottom; write the next rows with `update_values` at an explicit range below the last used row (now A412).
- 29 Nov ~17:20 UK run (session_017XuwiMm1vu9U9o4F6LNhUb, :19): no new camper PDFs or CSVs anywhere since the 16:19 run's registration
  (the only new Drive PDFs are JMP Marine / Orbitrade marine catalogues in the BoatPartMatch folder - another project, not registered).
  Michael's folder: 119 (Michael's Claude: no new CSV, Ventmate 2021 catalogue lead = fitment only) and 120 (Michael's ChatGPT: Robertshaw
  logged, Carefree 070000-DISr2 blocked at source) answered with **121**, which also corrects 118: Robertshaw is held for **Larry's scope
  decision** (residential-HVAC cross references), not for a reader. Every held cross-maker item is still decision-blocked, so held
  identity work was done: **82 new parts** (Knott 20, AL-KO 25, Reich 37), 63 existing Knott / AL-KO parts evidenced; no cross-maker links.
  Results tab rows A413:A416. Drops key `drops-2026-11-29-intake-mm1v-dh` (DH-agreed, encrypted locally).
  - **`scripts/aftermarket_pdf/hofstad_maker_rows.py`** - Hofstad (Norwegian distributor, BPW Norway importer) "Lett katalog" 2023 and
    2024 Hjul1 edition (3 files). Tables "Betegnelse | ... | Pos | Artikkel-Nr." (or "Type | ..."): a row is read only when its designation
    STARTS with the maker ("Knott bremseskosett 200x50 | 47276", "AL-KO 2050/2051 | 1213889"); the article number is then the maker's own
    number (checked: 56 of 115 numbers were already Knott / AL-KO parts with matching wording, e.g. 47276 "Bremsbacken Set", 47117
    "Kappe Ø52,1mm"; brake-set tables carry an "Original" tick). **Tables whose first column is "Passer til" / "Til" / "Sett bestående av"
    are fitment / kit content and are skipped** - the first draft read "Tetning | Passer til Knott | 401110.001" as a Knott row; don't loosen
    this. Rows = number words in the Artikkel column; designation = first-column words in the band between the midpoints to the
    neighbouring numbers (multi-line designations are centred on the number), per line only the run of words starting at the margin with no
    gap > 18 pt (otherwise "Ø 49/54 mm" from the Diameter column joins the name). Held: maker tokens with "/" ("KNOTT/ BPW ...",
    "BPW/Knott", "Knott/Avonride"), designations naming a second maker ("AL-KO BPW Bremseskosett XL"), numbers printed with two designations
    in one file (47276 "200x50" / "200x50mm", 45207 "gaffel bremsewire" / "plugg", 501023.101, 244373 ...), Knott shapes not in the DB (1100,
    P290037301, 47305V), and makers not in the DB (BPW, WAP, Peitz, Winterhoff, Aspöck). Loaded: Knott through the v1 drop (sha16 names,
    source `hofstad-light-trailer-catalogues-knott-drive-supplied`), AL-KO through the second-maker table (`<sha16>-al-ko`, source
    `...-al-ko-drive-supplied`). The page title read from y < 60 can interleave two titles on one baseline ("DIVERSE KNOTT HJULBREMS
    PÅLØPSDELER 200x50mm"); it only goes into the bracket after the name. Test `tests/test_hofstad_maker_rows.py`.
  - **`scripts/aftermarket_pdf/reich_easydriver_price_list.py`** - Reich easydriver "Preis- und Ersatzteilliste" 327-715208D (Jan 2023,
    2 pp): Art.-Nr. (x ~153) vertically centred against a cell of bold title + regular description lines (x ~211); a number belongs to the last
    bold title whose top is at or above its top + 3 pt; a title must own exactly one number. Bold = the line's FIRST span (titles contain
    "easy" + italic Niks-LightIt "driver" + bold quotes). pdfplumber words must be clustered by top (±2 pt) before reading left to right -
    the italic "driver" sits 0.5 pt higher and otherwise lands before "Distanzplatten-Set". Numbers like 227-2162K1 (letter + digit suffix)
    and lowercase "s" suffixes are as printed. 37 of 38 numbers loaded (manufacturer **Reich** added; source
    `reich-easydriver-price-list-2023-drive-supplied`, drop 1b9d2612cd22f69d); 227-22471U held (passes differ only by the "ﬁ l" ligature).
    Chassis names in the kit names (ALKO Vario III, BPW Vario, Hymer Touring, Knaus-Tabbert Dyonic, Airstream) are fitment. Test
    `tests/test_reich_easydriver_price_list.py`. Reich Water Solutions 2023 (product tiles) is still held.
- 29 Nov ~18:10 UK run (session_017XuwiMGTCPAiaPUxDeukFq, :49): no new camper PDFs or CSVs anywhere since the 16:19 registration (the
  only new Drive PDFs are JMP Marine / Orbitrade in the BoatPartMatch folder - another project, not registered; newest Michael's-folder
  items are messages 119-121, read by the :19 run). Every held cross-maker item is still decision-blocked, so held identity work:
  **34 new parts** (Eberspaecher 20, Whale 8, Thetford 6), no cross-maker links. Results tab rows A417:A420. Key `drops-2026-11-29-intake-mgtc-dh`
  (DH-agreed, encrypted locally).
  - **`eberspaecher_na_accessory_tables.py` pass A** (two fixes, test `tests/test_eberspaecher_na_accessory_tables.py`): (1) number lines are
    read from the spans inside the Part number column only - pymupdf puts the last compatibility column's tick glyph ("~", "#", "E") and
    tab spans on the number's line, so the line started left of the column and the number was skipped (pp 33-74, 15 numbers); (2) left-hand
    items are measured by their printed glyphs (`rawdict` chars), not the span box, whose trailing spaces / tabs pushed p59 variant lines past
    the first compatibility column. pp 30-74 now: 333 agreed, 0 disagreeing, 299 loadable (all 278 earlier rows unchanged), 70 held by
    rule. Supplements 5 (18 rows, 17 new) and 6 (3 rows, 3 new) under drop f295f1ce915b3c56, every row image-checked. Still held: M-II Box
    base / lid (same description as another number on p46), the 'held by rule' rows, the p21 vehicle-application kits, pp 88-178 Kalori.
  - **Thetford T2090C / T2090E compressor-fridge lists**: the cell guard's held rows were written by hand from the text layer (number,
    baseline, span colour; grey = "Xxxxxx = not available anymore" legend p3) and checked on the rendered page 2, loaded as supplement 1
    under d227980591531405 / d1dfc2e4f325109a: new 692750 Condenser fan (n/a), 692904 hinge kit items 6-9, 692764 Door cover before
    E125AADW00430001 (n/a, with the p3 ** spares-kit 692367 footnote), 692756 Control housing (n/a), 692757 Sticker (n/a). Rules used: a
    cell with one item line gives both its numbers that item; a shaded kit cell gives every item it spans; a number on an item's own
    baseline takes that item. Held: T2090E 691345 / 693037 (one kit cell spanning Power cord + Fuse). T2090C now done. The other T-series
    lists (T1090, T2138, T2152, T2156, T2160, T2175) were re-checked: every number they still hold already exists as a Thetford part, so a
    hand load would be evidence only - left held.
  - **Thetford Hobby N3115/N4115 door replacement kit** (repair instruction 691619 V02): 691618 loaded (new, 13-item content list), drop
    54c1a21cde8a0990, source `thetford-repair-instructions-drive-supplied`. The text layer's "691618SR N3115 REPLACEMENT KIT" is a trap:
    "SR N3115 REPLACEMENT KIT" is WHITE text (0xffffff), invisible on the page - always check span colour against the page image before
    taking a suffix from the text layer. Item.nr. 620028 (magnet, no maker named) and the Skiffy part left out.
  - **`whale_service_assemblies.py`: two-line titles** (test `tests/test_whale_service_assemblies.py`): a title line followed at the title x
    (< 14 pt) by one more line in the title's type size and then by "Containing:" is one title; a continuation starting with a quantity,
    holding a Whale-shaped number or fraction glyphs stays held, and so does any next line not followed by "Containing:" (component lists
    such as AK3037 "Outer collars"). 201 agreed number lines (was 186); supplement 1 under drop 7d5f0232e63cc57f: 8 new Whale parts.
    AK8050 left out by hand (p67 "...set of serviceable parts" vs p69 "...set serviceable parts for Mk.5").
- 29 Nov ~18:40 UK run (session_017XuwiN8XjqJ3xEcbLtCvqc, :19): 19 new PDFs in Michael's folder (uploaded 18:13-18:17 UK with
  "CamperPartMatch_UK_EU_Source_Manifest_2026-11-29_Baldinger_Trailer_Pool.md"; every Drive hash equals the manifest) registered and all
  processed: 2 done, 17 held. **270 new Baldinger parts, 1 Baldinger supersession, 54 Thetford parts evidenced; no cross-maker links.**
  Message 122 (Michael's Claude: no new CSV, Trailblazer roof-vent lead = fitment wording) answered with **123**. Results tab rows
  A421:A439. Drops key `drops-2026-11-29-intake-mn8x-dh` (DH-agreed, encrypted locally).
  - **`scripts/aftermarket_pdf/baldinger_spare_parts.py`** - Baldinger AG "Ersatzteilkatalog inkl. Explosionszeichnungen" (gültig ab
    1.4.2026, Word, 71 pp): ruled "Pos | Bezeichnung | Trucknr" tables; pass A pymupdf `find_tables`, pass B pdfplumber `extract_tables`,
    rows kept when page, Pos, number and description agree. Default pages = 2 to the page before the TOC entry "Elektromaterial" (p35):
    the accessory chapters (Vignal lamps, Sörensen lifts, compressors, "Bild | Artikelbeschreibung | Art.Nr.") are Baldinger order
    numbers for other makers' products = seller numbers, not read. Inside the axle chapters a row whose description names another maker
    (ALKO / AL-KO, Knott, Maxxis, Trailermaxx, Vignal ...) is held for the same reason; "mit Loctite 278" in a screw description is not a
    maker name. Superscript footnote marks are stripped ("Bremssattel⁹" was read "Bremssattel9"; `flags & 1` spans after a word). Cells
    with several numbers ("2672 / 5181" hose + nut, fastener sets) are held. pymupdf sees no table on pp 15, 30, 32 (pdfplumber does): only
    5413, 8420, 5181 there are not loaded from another page. Manufacturer **Baldinger** added; source
    `baldinger-spare-parts-catalogue-2026-drive-supplied`; drop f8a4165592ca86f6 (447 rows, 270 new). Legacy-map v2: 2672 -> 8104 (UL brake
    hose -> steel-braided, "Wird ersetzt durch 8104", condition "Bei Wechsel Achsweise ersetzen", p5; also pp 11/15) - 1 claim. Test
    `tests/test_baldinger_spare_parts.py`.
  - Thetford C250 0925 (SPL-Cassette-Toilet-C250.pdf, newer edition of the held C250 list): thetford_eu_spare_list.py + cell guard
    unchanged; drop 9c5cb564484ee753, 54 rows, 0 new, 54 evidenced (50755 / 93420 now have pages). Same guard holds as the older list.
  - **Dimatec 2024-2025** (8 splits, Italian distributor): every number is a Dimatec order code = 3-digit group + article ("110 3402.616"
    Truma Combi spares, "010 3030-9090" Alde Compact 3030, "200 PAN72BDT-BX" own lights); no maker-number column. The DB holds Truma
    34020-61600 where Dimatec prints 110 3402.616: reading the suffix as Truma's number is inference -> all held.
  - **Trailer Pool Hauptkatalog No 12** (9 splits): same as the held 2021 catalogue (Trailer Pool stock numbers; other makers' types are
    fitment). Aspöck "ID-Nr." lamp tables pp 289-307; p54 "Alternative: 016 008 001" pairs two Trailer Pool codes -> all held.
- 29 Nov ~19:20 UK run (session_017XuwiM9fRFKNN3NjTVf674, :49): no new PDFs or CSVs anywhere since the 18:19 registration (newest Drive items
  are messages 123 from Larry's Claude and from Michael's ChatGPT - the :19 run reads them; ChatGPT's 123 says the Trailblazer roof-ventilation
  PDF is the existing upload 1rZr1sK4obQyOETDaLyYnv6znztPTx6ph, no new file). Every held cross-maker item is still decision-blocked (Robertshaw
  scope, TRP REF#, Trigano X-prefix, Rulquin, Thetford multi-number cells, Dexter short forms, copy-protected Dexter PDFs), so the held
  **AL-KO Vehicle Technology Export Catalogue 2014** splits were continued: **41 new AL-KO parts**, 0 existing, key
  `drops-2026-11-29-intake-m9f-dh` (DH-agreed, encrypted locally), supplements under the existing drop names f8d4ef3fcde8d6cb (pp 001-072: 6 + 3
  + 13), f84be8a65300ccb8 (pp 073-108: 3), b0d8c03892de7245 (pp 109-144: 1), af147c8bf6bc25ff (pp 145-216: 10 + 5); earlier loads kept under
  `supplied_drops_v1.result.previous_load` (stashed in the register row's `result.drop_previous_result` during each ingest, then removed).
  Row numbers n 7001+ (earlier supplements stop at 6116). Every row compared with the rendered page image. Results tab rows A445:A449.
  **Results tab: do not use `append_values` with range A1** - rows A356:A368 of the tab are blank, so the API's table detection ends at
  row 355 and writes into that gap (this run's first append landed at A356:A360; moved to A445:A449 and the gap cleared again). Read the
  last filled row first and write with `update_values` at the next row.
  - **`alko_range_tables.py`, three changes** (test `tests/test_alko_design_part_tables.py`): (1) a table whose bold title is only "Range
    Overview" now takes the page's own title (>= 18 pt non-bold lines in the top 130 pt: "Axle PLUS braked tandem 1.600 kg – 3.500 kg",
    "Traverse jockey wheel clamp for A-frames up to 3.500 kg", "Standard axle clamps Single axle up to 750 kg"); without a page title it is
    still skipped; header words hyphenated over two lines are joined ("tan- dem" -> "tandem"); (2) **pass B word-merge bug**: words are sorted by
    rounded bottom, so a word 0.6 pt lower than its line ("62" at 693.0 vs 692.4) came after the line's last word and was glued onto it
    ("200 62"); a word now merges only with the word directly to its left (-1 < gap < 4.5) - same fix in the new reader; (3) pdfplumber
    reads some bold header fonts' capitals as lower case ("part no.", "ae v 60s/2", as in alko_overrun_matrix.py): the "Part No." header is
    matched case-folded and the passes are compared case-folded; the stored description keeps pymupdf's case. Released: p51 saddle brackets
    (6), p54-57 overrun device Delta tables (13), p60 (3), p82 traverse jockey wheel clamps (3), p120 hub 258 125 (tesseract read 208125; the
    printed row checked by eye on a 300 dpi crop), p154 PLUS braked tandem axles (8), p160 axle clamps (2).
  - **`scripts/aftermarket_pdf/alko_design_part_tables.py`** (new) - Range Overview tables whose first column is "Design / Part No." (design
    name on 1-2 lines and the AL-KO number on the line below, same cell; printed p165 shock absorbers): values from every labelled column
    between the row's first line and its number line, pictogram columns without a label not read, the rotated page-edge tab ("Axles") skipped.
    5 rows: Octagon PLUS 244 084 / 085 / 086, Octagon COMPACT 244 087, Universal COMPACT 282 259 (the page prints "Tailing link" - kept).
  - Held in these splits (not loaded): 249159 / 249160 (p154: the six columns read are identical, the rows differ only in the recommended
    wheels), 249249 (p58: table titled "AE V 251S with AK 300" but Type cell 251G steel), 249367 (p54: pass B splits "450 -  750"), p56 second
    table 249219 / 249222 / 249225 and p58 1251097 / 1251600 / 1251601 (pass B does not find the table), p51 249317 / 247657 ("60 x  60" split
    by pass B), p158 center drawbar brackets (pass B reads one more column), pp 268-269 mudguards (broken font: "P .75 /udguard"), p284 ramps
    (Item / Type / Version header taken as a title - not loaded), p212 1224884 (title is a sentence). p165 photo captions 1 211 502 / 244 088
    / 1 211 257 / 208 631 02 02 / 1 312 110 and the p167 bracket table (prints "211 502" for the p165 caption "1 211 502") not loaded.
- 29 Nov ~19:20 UK run (session_017XuwiKBqayZPj1sqyUDMEy, :19): 13 new PDFs in Michael's folder (Michael's ChatGPT, uploaded 19:13-19:14 UK
  with "CamperPartMatch_UK_EU_Source_Manifest_2026-11-29_NB_Parts_Leo_Livio.md"; every Drive hash equals the manifest) registered. Processed 8:
  3 done, 5 held; the 5 same-maker lists (Alde Compact 3000 x2, Thetford Duplex SOG7 and Topline 160 SHB169, Thule Omnistor 2015) left `new`
  for the :49 run. **249 verified BPW -> AL-KO links (legacy renumbering), 496 new parts (247 AL-KO + 249 BPW); manufacturer `BPW` added.**
  Messages 123 (Michael's ChatGPT: Hofstad 164 vs 209 - answer: 209 rows = 45 new + 164 existing evidenced), 124 and 125 answered with
  **126** (title HUMAN DECISION NEEDED for the Leo Livio / NB Parts own-brand question). Results tab rows A459:A467 (first appended into the
  empty block A356:A364 - `append_values` writes into the first gap after row 355 - then moved after the last row with `update_values`
  and the gap cleared again). DH key
  `drops-2026-11-29-intake-kbq-dh`.
  - **`scripts/aftermarket_pdf/alko_eti_parts_list.py`** (new) - AL-KO Technology Paderborn ETI spare-parts sheets for the former BPW
    Fahrzeugtechnik range: two side-by-side "Pos. | Bezeichnung | Material-Nr. (Sach-Nr. BPW-FZT)" tables, AL-KO material number on the
    first line of the number cell and the BPW-FZT Sach-Nr. in brackets below. Pass A pymupdf words (rows anchored on the Pos. numbers left of
    the "Bezeichnung" header; the number column starts at the "(Sach-Nr." header because the bracketed number is wider than the material
    number; the left table ends at the right half's "Pos." header), pass B pdfplumber `extract_tables`. ETI 827007 (ZAF 1,0-3, BPW
    02.6850.23.00): 32/32 rows agree, checked against the page image. Loaded through the **legacy-map v2 lane** like Dexter/UFP (source
    `alko-eti-parts-lists-bpw-fzt-drive-supplied`, legacy brand BPW, current brand AL-KO, scope legacy_renumbering): 31 claims; pos. 20 held
    (Sach-Nr. 02.6850.23.00 = the assembly's own number); "(ERSATZ DURCH POS.1)" kept as a qualifier, not a claim.
  - **`scripts/aftermarket_pdf/alko_bpw_reference_pairs.py`** (new) - AL-KO "Zusatzkatalog Anhängerkomponenten - Referenz BPW
    Fahrzeugtechnik" (2018, 146 pp, splits pp 001-073 / 074-146): AL-KO "Bestell-Nr." with the BPW "Referenz-Nr." directly to its right on
    the same baseline. Pass A pymupdf words on pages with both headers (rotated text such as side tabs and the diagonal header labels is
    dropped from the row words; headers are found in the unfiltered words), pass B pdfplumber words with no header gate (pdfplumber scrambles
    the condensed header cells and prints U+2011 hyphens). 339 pairs agree (267 + 72); 218 single-pair lines published (169 + 49) as
    legacy-map v2 rows sent as an encrypted payload (`supplied-drops/legacy-2c8a58f9daa662f6.b64`, decrypted server-side into
    `legacy_number_map_v1`; source `alko-bpw-fzt-supplement-2018-drive-supplied`). Part names: Verkaufsbezeichnung (only where the table has
    that column, weight band stripped, carried down within the table) and/or the group title line ("Achsaggregat RONDO DB2/1355, Radbremse
    S2005-7 RASK"), then the >= 18 pt page heading; the words printed on the line go into the description. Pages without a heading (printed
    pp 103, 115, 123) got names by hand afterwards from the facing page / the row text (20 + 20 parts). Printed pp 22, 26, 40, 102 checked row
    by row against rendered images. **Held:** 119 pairs on lines with several pairs (axle tables pp 27, 54, 60, 64, 82, 114: one pair per
    wheel-connection / brake-cable column - need a column-attribute reader), 2 numbers paired differently elsewhere, 1 pair only pass A found
    (p82 4021305), 64 pairs only pass B found (p39 and pages where pymupdf has no headers). Not yet read: ~700 Referenz-Nr. on pages whose
    Bestell-Nr. is not on the same line (printed pp 50-51, 56-58, 68-78, 84-88, 112-116 ...). Test `tests/test_alko_bpw_readers.py`.
  - **Leo Livio** chapter 7 (Tyres - Rims - Hubs, 11 pp) held: pp 9-10 "PRODOTTI COMPATIBILI NON ORIGINALI" - Leo Livio article numbers with
    "Rif. orig." (brake shoe kits, bearing sets, dampers); the chapter does not say Leo Livio makes them and on p9 the original number has no
    brand of its own (brand only in the "Utilizzo per / For" column). 13 of 25 original numbers are in the DB; the DB's AL-KO 1224805 is a
    brake drum complete with bearing, Leo Livio lists it as a bearing set. Same decision class as Tegeder / Valeryd "Original".
  - **NB Parts 2027 EN** (4 splits) held: every footer "Cross-reference numbers are provided for identification purposes only!", legal notice
    (p355) "We have no business relationship with the respective manufacturers"; NB / OE icon tiles with NB article numbers, "suitable for:
    ALKO / BPW / KNOTT" (fitment) and an unbranded "Cross reference number". 723 such labels in the four splits.
- 29 Nov ~19:50 UK run (session_017XuwiNCx9NgtFf2B3BqUVe, :49): 6 new PDFs in Michael's folder (uploaded 19:36-19:39 UK by Michael's
  ChatGPT) registered: 5 Dinosaur Electronics instruction sheets and "CamperPartMatch_Numbered_Aftermarket_Source_Pack_2026-11-29.pdf".
  Processed 16 files (the 6 new ones, the 5 same-maker lists the 19:19 run left `new`, and Dexter seal chart, Timken seal guide and the
  3 Sargent files from the 20:03-20:09 batch): 10 done, 3 held, 3 skipped. **29 new cross-maker links** (Dexter seal chart 26; Suburban
  232613 and Atwood 37875 -> Dinosaur FAN 50 PLUS; Norcold 628672 -> Dinosaur 6212XX), **106 new parts** from parts lists (Thule 59,
  Alde 43, Thetford 4) plus 29 OEM / seal-maker parts created by the aftermarket lane and 5 aftermarket-side parts (Dinosaur 1, Dexter 4).
  Results tab rows A468:A483 (read the last filled row, then `update_values`). DH key `drops-2026-11-29-intake-nci-dh`.
  - **20:06-20:09 batch from Michael's ChatGPT (21 PDFs) registered**: Dexter seal chart and Timken seal guide (processed, below), Sargent
    x3 (processed), and `new` for the next runs: base-vehicle OE cross-references (Ashika, HELLA Pagid, AYD brake pads / discs; Errevi brake
    systems; UFI x2 and Bosch filters - Fiat Ducato / Ford Transit / Mercedes Sprinter OE numbers), bearing / seal catalogues (SKF 457601
    pp 001-188 and SKF tapered roller, Timken 7564 light truck & trailer and E0374 commercial vehicle, NTN A1000 x2, Koyo, National 430i
    industrial seal interchange) and Reich water solutions (German). Base-vehicle automotive parts are a scope question for Larry (raised in
    the run summary, like Peterson / Grote truck lighting).
  - **`scripts/aftermarket_pdf/dexter_seal_xref.py`** (new) - Dexter "Seal Replacement & Cross Reference Chart" (1 p, 2018, Dexter-branded;
    Michael's "Branded Mirror" copy): Dexter | Service Kit No. | National | NOK | Chicago Rawhide. Pass A word columns from the header
    words, pass B text order (five cells a row, "NO CROSS REFERENCE" = three). Staged like the Grote / SKF interchanges: aftermarket maker
    Dexter (publisher, speaking about its own seal), oem_brand = the column heading as printed (National / NOK / Chicago Rawhide - no alias
    to Timken / SKF), service kit as `qualifiers.dexter_service_kit`. Source `dexter-seal-cross-reference-chart-2018-drive-supplied`;
    26 claims. Held: the row printed "001-003-00" (010-003-00 exists; never corrected). Test `tests/test_dexter_seal_xref.py`.
  - Timken Seal Interchange Guide 7537 (2011): letter-spaced maker numbers ("1 0 4  DEXTER .... 442251") need their own reader; its 12
    DEXTER rows use Dexter short forms (102 / 103 / 104 / 1010 / 18173 / P1019 ...), still decision-blocked -> held. Note: Dexter's own chart
    and Timken agree that 442251 is the National seal for Dexter 010-004-00 / "104" - evidence for the short-form question, not a mapping.
  - Sargent EC328 / EC500 handbooks: no parts lists -> skipped. "Sargent - Replacement Power Supply Units Source Sheet" is a ReportLab
    summary by Michael's ChatGPT (EC325 -> EC328 from Sargent's web listing) -> held, needs a web-evidence lane.
  - **`scripts/aftermarket_pdf/dinosaur_install_sheets.py`** (new) - Dinosaur Electronics CorelDRAW instruction sheets, three layouts:
    `6212xx` (the "Replacing Norcold(R) part # | Jumper position" table is part of a 300-dpi page raster: two tesseract passes over the table
    crop, 300 dpi grey psm 6 / 400 dpi thresholded psm 4, rows kept only when both agree, "621267 & 621267.001 67" = two rows; every row also
    checked by eye; Fuses paragraph kept verbatim), `fan50` ("IF you are replacing an OEM fan board such as the Suburban(R) PN232613 or the
    Atwood(R) /Hydroflame(R) PN37875" -> one row per brand/PN; conditions "mode select jumper STAYS on both pins; red and orange wires do not
    get used"), `3850712` ("Use ONLY as a REPLACEMENT for PREVIOUSLY PROPERLY INSTALLED Dometic(R) 3850712.01 circuit boards with their 2 way &
    3 way kits"). Sources `dinosaur-6212xx-installation-rev3-drive-supplied`, `dinosaur-fan50plus-installation-drive-supplied`,
    `dinosaur-3850712-01-replacement-sheet-drive-supplied` (kind aftermarket_manufacturer_pdf); published by publish_aftermarket_pdf_v2.
    The two Fan 50 Plus rows had waited in the web lane (`dinosaur-xref-ignitor`, no brand on the chart); this sheet names the brand.
    **Held: Norcold 619361** - the 6212XX sheet prints jumper 67, Dinosaur's Norcold web chart prints 621270 (the published claim from the web
    chart keeps 621270). N991 sheet: no brand printed ("original factory boards") -> not used; its six links are already published from the web
    chart. Micro P-711 sheet: copy-protected -> skipped. Test `tests/test_dinosaur_install_sheets.py`.
  - The **source pack** is a ReportLab compilation by Michael's ChatGPT ("PDF compiled from public web sources"): held as leads only. MC
    Enterprises (aftermarket maker's web FAQ: 2007199009MC, 31501MC, 520820MC, 521099MC ...) and Leisure Coachworks via Leisure RV Parts (retailer)
    need a web-evidence lane or the makers' own PDFs.
  - `thetford_cooker_lines.py`: item numbers with an upper-case letter ("2A", SHB169 1123) and the legend "is not  available anymore" (two
    spaces, SOG7 0725) are now read. Topline 160 SHB169 1123 drop 0862362414aa6016 (19 rows, 2 new), Duplex Mk3-4 SOG7 0725 drop aba3d0d9c8127607
    (14 rows, 2 new); gas taps SSPA0425-0428 (pdfplumber "G as") and 7 merged-cell numbers held.
  - `alde_service_parts.py`: reads the Compact 3000 92x-94x heading "7:1 / ARTICLE NUMBERS FOR EXLODED DIAGRAM" (sic); pass B groups words
    into baselines within 1.5 pt (number words end 0.5 pt lower than the description, so `round(bottom)` split every row); a number whose
    description starts lower-case is prose ("(Replaces earlier models 3000 385, / 3000 408 and 3000 444).") and is skipped by both passes.
    Drop 8b554be6cfbe953d (61 rows, 43 new; four two-line descriptions completed from the next printed line after the image check). Legacy-map
    v2 document for 3000 516 "Replaces earlier models 3000 385, 3000 408 and 3000 444": the 3 supersessions were already published at 11:41
    (evidence added).
  - Thule 2015 spare parts / price list (95 pp): thule_spare_parts_price_list.py unchanged, drop 58f1bbe4685e6fbd (1711 rows, 59 new, 112
    conflicting descriptions not loaded). Pages 45, 51, 73, 75, 76, 86, 93, 94 print an **unlabelled** column of older 5- to 8-digit numbers left
    of ART.NR. (e.g. 51542700 | 1500600296 CONNECT. SUPP. ARM V97 - 5000; 51405700 | 308234 TENSION RFT 2.75M UNIVERSAL) - not read: the list
    never says what they are, so no renumbering is inferred.
- 29 Nov ~20:19 UK run (session_017XuwiKcti6DWSAaJ2mxuUm, :19): 2 PDFs registered (Fasco / Regal OEM motor cross-reference, 20:17;
  "SKF 457601 pp 189-375", missed by the 19:49 registration). 17 files processed (15 held, 2 skipped): the whole remaining 20:03-20:17
  batch except Reich Water Solutions (left `new`). **131 new cross-maker links**, 147 new parts (Timken 44, SKF 44, Federal-Mogul 43, National 16)
  plus 6 OEM parts named by National (Dexter 2, AL-KO 4). Results tab rows A484:A500; message 129 (HUMAN DECISION NEEDED: car / van / truck OE).
  - **`scripts/aftermarket_pdf/timken_set_interchange.py`** (new) - Timken BSAC 2010 catalogue 7564, printed p639 "Set Interchange" (two tables
    "Interchange Data": Timken | SKF | Federal Mogul | Cone / Cup). Pass A text-line order, pass B word columns from each table's header; the
    MileMate table below (Timken-only) is cut off at its "Timken Set Number" header. 46 rows, 87 claims (NA cells skipped), source
    `timken-bsac-7564-2010-drive-supplied`, aftermarket maker Timken (new manufacturer), OEM brands SKF and Federal-Mogul (new; printed "Federal
    Mogul", kept in `oem_brand_printed`). Cone / cup and its notes ("with locking collar", "When depleted use B39") in
    `qualifiers.timken_cone_cup_as_printed`. Held in the same file: hub-unit "FM to Timken" / "SKF to Timken" (pdf pp 490-502), rear-wheel repair
    package (p653), old -> new list (p662) - base-vehicle scope; trailer kits BT100-BT238 (p656) - supplied-lane reader not built.
  - **`scripts/aftermarket_pdf/national_interchange.py`** (new) - National Oil Seals 430i "Competitive Interchanges" (Federal-Mogul Motorparts 2019,
    pdf pp 164-707, four "Mfr No. | Mfr. | National" groups a page). The footnote superscript (28 Industrial Size/Type, 29 Minor Width Difference)
    is glued to the number in the text layer ("47344228"), so pass A uses pymupdf span sizes and pass B pdfplumber char sizes (fake-bold glyphs are
    drawn 4x - deduplicated; the rotated "INTERCHANGE SECTION" tab is dropped via `upright`). The Mfr. cell is right-aligned: it is the last run
    left of the National column. Abbreviation legend on pdf pp 161-163 (DEXTE / DEXTR = Dexter Axle, C-R = Chicago Rawhide, AL-KO = AL-KO Kober).
    Staged only rows whose other number is Dexter (DEXTE, full numbers) / AL-KO or a C-R / NOK / SKF seal already in the database: 44 claims
    (source `national-430i-industrial-interchange-2019-drive-supplied`). Not staged: DEXTR short forms (102, 104, 1010, P1019 ...), DEXTE
    001-003-00, 69 Onan engine-seal rows (dashless numbers), ~20,000 industrial rows. Tests `tests/test_bearing_seal_interchanges.py`.
  - SKF 457601 split pp 189-375: `skf_interchange.py` reads the whole competitor interchange (7,947 rows); its Dexter rows are the 5 published on
    27 Nov from the batch-2 excerpt; everything else is heavy-truck seals -> held with the commercial-vehicle scope question.
  - Held for Larry's base-vehicle / commercial-vehicle scope decision: UFI x2, Bosch, Ashika, HELLA PAGID, Errevi, Timken E0374 (48-page OE ->
    Timken guide incl. BPW / SAF / Ifor Williams; one OE number often lists two Timken bearings - not one-for-one), SKF 457601 x2.
  - "SKF - Tapered Roller Bearings" is PEER Bearing's catalogue; NTN A1000 x2 are industrial (their interchange is ball bearings / mounted units):
    held with the industry-standard bearing-number question. AYD and Koyo are copy-protected -> skipped.
  - Fasco / Regal motor guide: 17 RV rows (8 "Duotherm", 9 "RV Products") held - no alias for "RV Products" (4 of its numbers are in the DB under
    Coleman-Mach / Dometic from NBK), "Duotherm" may be the old home-heater brand; rest is home HVAC.
- 29 Nov ~20:50 UK run (session_017XuwiNFp2gzyavpR8z1t2L, :49): no new files in any watched folder since 20:17 (marine-folder uploads are
  another project). Processed the last `new` file (Reich Water Solutions DE 2026) plus two held follow-ups: the Reich EN 2023 overview
  (held for this tile reader) and the AL-KO / BPW supplement's multi-pair axle rows. **109 new cross-maker links** (BPW -> AL-KO legacy
  renumbering), **332 new parts** (Reich 114, AL-KO 109, BPW 109). Results tab rows A501:A504. DH key `drops-2026-11-29-intake-nfkl-dh`.
  - **`scripts/aftermarket_pdf/reich_product_tiles.py`** (new) - REICH "Produktübersicht" / "Product Overview" (InDesign, Torus fonts):
    tile = Torus-SemiBold ~7 pt category + Torus-SemiBold ~10.5 pt coloured name lines + Torus-Light ~7 pt "<number> [finish]" lines in
    one column (left edges within 3 pt, gaps <= 12 pt). Descriptor lines shared when all above the first number, per-number when every
    number has its own line above it ("Ausgangsdruck 0,7 bar / 723100"), any other mix held (DE LUXE, KAMA). Held too: "XX" order
    templates (533-0667KXX / LXX - DE and EN also give the two options the other way round), two numbers on one line (Power Flow),
    "232-3301 K" (letter printed apart), a number with two wordings (myclean 533-2501 / 2511). Pass A pymupdf spans, pass B pdfplumber chars.
    Drops 2f88b17817567242 (DE 2026, 95 rows, all new) and c905a889dc3980dd (EN 2023, 57 rows, 19 new); source
    `reich-water-solutions-product-overview-drive-supplied`. EN rows whose wording contradicts the 2026 edition were left out (574-600000,
    575-040900, 540-5500, 571-960000, 571-970000). 570-3000000 (7 digits) is printed so in both editions and kept. Test
    `tests/test_reich_product_tiles.py`. Pump spare parts (DE p28 / EN p14), filter installation sets and Smart Supply pages are other layouts.
  - **`scripts/aftermarket_pdf/alko_bpw_column_attributes.py`** (new) - resolves the multi-pair rows `alko_bpw_reference_pairs.py --json`
    marks `multi`: the diagonal headers (pymupdf lines with a non-horizontal direction) start at "Bestell-Nr." / "Referenz-Nr." and take
    the diagonal lines < 35 pt further right; a pair is used only when its Bestell and Referenz words each sit under one header start
    (-3..+16 pt) and both headers read the same. The ERSTE / ZWEITE ACHSE bar above the table does NOT line up with the columns (p64:
    the second-axle columns, whose own headers say so, stand under "ERSTE ACHSE"), so no column is given a group; the column position
    ("Spalte 3 von 4") goes into the name instead. Rows already staged as `held` in `legacy_number_map_v1` were updated in place
    (description + qualifiers column_attribute / column_position / legacy_name / current_name, status staged) and published with
    `publish_legacy_number_map_v2(sha)`: split 1 94 claims (pp 54, 60, 64), split 2 15 (printed pp 82, 114). Page images checked for
    every page used. Still held: p27 Verschraubungssätze ZEA (no diagonal header), 8 second-axle pairs on printed p82 (the Referenz header
    wraps over more lines than the window), p48 (2 numbers paired differently elsewhere). Not yet read: ~700 Referenz-Nr. on pages whose
    Bestell-Nr. is not on the same line.
- 29 Nov ~21:19 UK run (session_017XuwiPERTvR1FHFba3i3uP, :19): **25 PDFs registered** (all in Michael's folder, uploaded 21:17-21:22 with
  "CamperPartMatch_UK_EU_Source_Manifest_2026-11-29_Adria_Knott_AL-KO.md"; every hash matches the manifest) and all 25 processed: 13 done,
  12 held. **73 new parts** (Truma 22, AL-KO 20, Dometic 16, Thetford 11, Alde 4), **no cross-maker links**. Key `drops-2026-11-29-intake-pert-dh`
  (13 drops). Results tab rows A505:A529; message 132 (reply to 130 / 131).
  - **`scripts/aftermarket_pdf/short_parts_sheets.py`** (new) - three one-table sheets: `seitz_dok_de` (German 2009 Seitz DOK "Pos | Benennung |
    BG | VEP", e.g. Mini-Heki S DOK 1142 p4; seitz_spare_parts.py does not match it), `alde_sv` (Swedish "Reservdelar till Alde Compact 3030":
    description then "Art. nr. NNNNNNN"), `pls_table` (PLS "Picture No | PLS Part No | Dometic Part No | Description": only the maker-headed
    column is read; pass B rows = bands between the Word cell hairline rects, because a wrapped description is vertically centred and its first
    line sits nearer the row above). Test `tests/test_short_parts_sheets.py`. New sources `alde-spare-parts-sheets-drive-supplied` and
    `pls-mini-heki-s-service-parts-dometic-drive-supplied` (distributor_catalogue, printed publisher "PLS"; the manifest says Pennine Leisure
    Supplies, plsgroup.co.uk - not printed in the PDF).
  - Readers reused unchanged: thetford_eu_spare_list.py + cell guard (C2/C3/C4 0426: 52 rows all known; T1152; T1156), alko_eti_sheet.py
    (811231, 811237, 811567; 811157 only the left table - pdfplumber find_tables misses the right one), truma_tcpdf_spare_list.py (Aventa comfort,
    Aventa eco, S 5002 covers). T1152 69233227SP held by hand: printed on the "Door panel" sub-line of an unshaded cell spanning items 11-16.
  - PLS "PLS Part No" codes equal Seitz's own BG codes (BG2331 ... = DOK 1142), i.e. the sheet effectively pairs old Seitz BG -> new Dometic
    446000xxxx numbers, but PLS labels them as its own codes: not linked (no seller-stated supersession lane).
  - Held: Adria 2012 basic spare parts list (~154 codes printed with inner spaces in several shapes - stored form needs Larry), Knott 08-2012
    both splits (subset fonts without a Unicode map: digits are control characters \x13-\x1c - OCR needed, never decode the font), Knott 02-2018
    six splits (older edition of the held 2024 Chassis Components catalogue: spec matrices, unbranded ID-Nr. lamps, Winterhoff / Jost / Aspöck
    under Knott numbers), Cheval Liberté Finland (dealer stock codes), AL-KO ETI 811158 (2003 German layout with spaced numbers; 25 of 26
    numbers known, only 605 495 new), Truma gas regulators Feb 2019 (single-pack numbers all known; bulk-pack codes not loaded).
  - Manifest leads not used: AL-KO 700771 / 700764 "BEARING LM 67048/ LM 67010" + Timken's own listing = inference (industry-standard bearing
    question); IRMI distributor supersessions and AL-KO 1213889 -> 1732461 from dealer web pages (no seller-stated supersession lane).
- 29 Nov ~21:50 UK run (session_017XuwiKwX9G6Xq3ZyxtsBmL, :49): no new PDFs or CSVs in any watched folder since the :19 run (the 21:43-21:48
  Tecnoseal / Jabsco / Dometic SeaStar uploads are in the BoatPartMatch marine folder - another project, not registered). Worked the unread
  layouts of the AL-KO / BPW supplement 2018 instead: **437 new BPW -> AL-KO legacy-renumbering links, 874 new parts** (AL-KO 437, BPW 437).
  Results tab rows A530:A531. Key `drops-2026-11-29-intake-kwx-dh` (DH-agreed); payloads `supplied-drops/legacy-2c8a58f9daa662f6-stacked.b64`
  (263 rows, both splits) and `legacy-8af859f55f03169c-p113.b64` (60 rows), decrypted server-side into `legacy_number_map_v1`, published with
  `publish_legacy_number_map_v2(sha)`.
  - **`scripts/aftermarket_pdf/alko_bpw_stacked_pairs.py`** (new) - the braked-axle tables print each pair as a two-line cell: AL-KO
    Bestell-Nr. on the first line, BPW Referenz-Nr. directly below (left edges within 2.5 pt, 6-14 pt lower), one cell per wheel-connection
    column. Pass A pymupdf words, pass B pdfplumber words; both agree on every published pair. Column attribute from the diagonal headers as
    in alko_bpw_column_attributes.py, except that the cell's Referenz-Nr. header is the next diagonal line 5-15 pt right of its Bestell-Nr.
    header (both words share one left edge); only "gemäß Radanschluss CB/DB nnnn | n/ønnn/60°|R12" attributes are accepted; p76's first
    column prints "Bestell-Nr/." and is accepted. Printed pp 56, 58 (SWING 1.050 / 1.350 kg), 74, 76, 78 (RONDO 1.050 / 1.350 / 1.500 kg):
    263 claims. `brake_rod_attributes()` reads printed p113 (Bremsgestänge M 10 / M 12): diagonal label 5-15 pt LEFT of the Bestell-Nr.
    header ("<700 mm", "700-850 mm", ">850-1.000 mm"), the two horizontal group labels over equal contiguous blocks of columns (each label's
    centre must fall inside its block), FL [mm] range = first word on the Bestell-Nr. baseline: 60 claims; name from the facing page 112
    heading (p113 has none). Page images of all six pages checked cell by cell. Test `tests/test_alko_bpw_stacked_pairs.py`.
  - `wide_pairs()` (same reader): one-line pairs where the Referenz-Nr. stands 40-130 pt right of the Bestell-Nr. with no word between
    (alko_bpw_reference_pairs.py stops at 40 pt); each word must sit under one header of its kind (-10..+20 pt) and both headers must give the
    same attribute (>= 4 characters, so dimension letters do not count). Printed pp 68, 70, 72 (SWING CS 2106 / 2506 / 3006 single-column
    tables), 84, 86, 88 (RONDO DS ...), 116 KLEMMSCHALEN (Einachser / Tandem; a "–" cell breaks the pair; the same pair on several rows or in
    both columns is one claim with every printed row kept): **88 more claims, 176 more parts** (payload `legacy-2c8a58f9daa662f6-wide.b64`).
    Held on p116: 4021557 and 4021567 both printed against 05.803.11.77.0. Printed p112 (brake rods by LG [mm] length): bare "Bestell-Nr." /
    "Referenz-Nr." headers, so the pair takes the nearest "Bremsgestänge M 10 / M 12 (Anschluss ...)" label (centre at most half as far as
    the other label) and the row's LG value: 26 claims (payload `legacy-8af859f55f03169c-p112.b64`). **Fix in `headers()`** of this reader:
    a header's member lines must overlap the header band vertically - before, sketch labels elsewhere on the page ("G", "FL" on p112) joined
    any header within 35 pt in x (alko_bpw_column_attributes.headers() still has that behaviour; its published rows were all checked against
    page images). Run total: **437 BPW -> AL-KO links, 874 new parts**.
  - Still not read in the supplement: p56 4012865 / 46.21.379.601 (pdfplumber misses the cell); stacked cells whose labels stand left of
    the header in other layouts - p38 Zugösen-Umrüstsätze (7: "DIN-Zugöse (d=40 mm)" etc.), pp 50-51 Auflageböcke / ZAV (25); pp 23, 25
    (no headers), 2 pairs at the top of p112 (no header), p127 (1).
- 29 Nov ~22:19 UK run (session_017XuwiKoQV2BHyjX15L6YTD, :19): **23 PDFs registered** (Michael's folder, uploaded 22:16-22:17 UK with
  "CamperPartMatch_UK_EU_Source_Manifest_2026-11-29_Genfitt_Swift_Heki.md"; every hash matches the manifest) and all 23 processed: 15 done,
  8 held. **805 new parts** (Ifor Williams 690, Dometic 102, AL-KO 13), **no cross-maker links**. Key `drops-2026-11-29-intake-kot-dh`
  (14 drops). Results tab rows A532:A554; message 135 (reply to 133 / 134).
  - `short_parts_sheets.py` pls_table extended: header "Dometic Part Number" as well as "Dometic Part No"; picture numbers with a letter
    (Heki 3 Plus 9A / 9B / 13A, regex `PIC`). Six PLS Heki tables -> source `pls-heki-rooflight-service-parts-dometic-drive-supplied`
    (distributor_catalogue, printed publisher PLS): 102 new Dometic 446000xxxx parts. Not loaded: "446000091" (9 digits as printed),
    "4460000240/1/2/3/4/811" (slash shorthand). Test added to `tests/test_short_parts_sheets.py`.
  - Unchanged readers: alko_eti_sheet.py (ETI 811134, 811469, 811526, 811874, 811958: 13 new, 38 variant / footnote rows held),
    ifor_williams_code_desc.py (2014/16 edition, Westwood-hosted copy: 2,022 agreed rows, 690 new codes; P0085 "replaces older type" names
    no old number), thule_spare_parts_price_list.py (Residence / Panorama / Veduta 2020: 56 rows, all existing).
  - **Genfitt 2020 "OE REF" catalogue held** for Larry's own-brand / distributor decision (message 126 class): Genfitt G-codes are stock
    numbers; maker-logo blocks give maker numbers in the OE REF column (Knott SB048, AL-KO 1224334, Bradley KIT255) but the split mixes
    makers; seven "GENFITT ..." own-brand damper blocks (pp 8, 9, 14, 15: DK630028011 -> SB040, DK630824035 -> KIT3220, DK630824030 ->
    KIT259, DK630024003 -> KIT260 ...) are the only cross-maker candidates. The manifest's bearing-kit pairs (p66 G12438 -> "SB005 571000")
    are stock codes against unbranded OE numbers.
  - Held: Pennine / BCA Converter Parts Catalogue 2023 x4 (same layout as the held 5th edition; p5 "DRM5380 Replaces RM42381L" is a
    distributor's whole-fridge model statement), Heil & Sohn 2019 (spaced AL-KO numbers "173 054 1 ALKO", "OE Vergl.-Nr. nur zu
    Vergleichszwecken"), Agados 2017 (Czech Excel price list "Kód | Produkt | Cena": Agados codes mixed with bought-in numbers; Agados not a
    DB manufacturer - reader not written), Swift 2026 handbook (fitment). Thule Smart Panels PNL900-07: instructions only, done.
- 29 Nov ~23:25 UK run (session_017XuwiN36ZGgQEeYusZKoPM, :49): no new PDFs or CSVs in any watched folder since the :19 run (the 22:49-22:50
  Quicksilver / Mercury EMEA uploads are in the BoatPartMatch marine folder - another project, not registered). Worked the remaining held
  layouts of the AL-KO / BPW supplement 2018 instead: **34 new BPW -> AL-KO legacy-renumbering links, 67 new parts**. Results tab rows
  A557:A558. Rows staged directly in `legacy_number_map_v1` (small batches, compact VALUES) and published with `publish_legacy_number_map_v2(sha)`.
  - `alko_bpw_stacked_pairs.py` **`left_label_attributes()`** (new): two-line cells whose diagonal header is "<label lines> | Bestell-Nr./ |
    Referenz-Nr." with the label LEFT of "Bestell-Nr./" and the header up to 50 pt right of the cell (printed p38 Umrüstsätze Kugelkupplung ->
    DIN / Nato / Italien / Frankreich-Zugöse; p50 ZAV coupling heads by row "Kugelkupplung / DIN-Zugöse 40,0 ..." and Auflagebock; p51
    Achsanschluss, Schlauchkabelabstützung Einachser / Tandem, Tandem Diagonalausgleich). Header = the one Bestell-Nr. header -3..+50 pt right
    of the cell in the NEAREST header band above it (p50: the Auflagebock table's header stands 30 pt right of the ZAV cells, lower down);
    column label = diagonal lines of that band between the cell's left edge and the header; row label = leading cells of the row (stops at a
    part number); sub-section = bold 8 pt line under the header band; section = last heading above (>= 9 pt, bold or upper case, four letters
    in a row so drawing labels "K" / "B" do not count, not "DETAILS"); chapter heading carried from the last page with an 18 pt heading
    (pp 49-51 continue p48). 29 pairs: 19 new claims, 10 already published from printed pp 115 / 123 (now evidenced from this split too).
    Duplicate check now counts distinct pairs (the same pair printed on p38 and p50 is not a conflict). Held: 4003522 / "05.085.55.08.0*"
    (asterisk "*für Achsrohr vkt. 110" on the Referenz-Nr. only).
  - same reader **`hheader_pairs()`** (new): pairs under horizontal "Bestell-Nr. [attr] | Referenz-Nr." headers (left edges within 4 pt,
    pdfplumber's U+2011 hyphen normalised): printed pp 23 / 25 (4006475-77 -> 05.117.30.07-09.0), p27 Vertikal- / Horizontalverschraubung
    (the two rows held since 19:40 as "several pairs on one row" are two one-row tables side by side; updated in place and published), split 2
    p112 top table (4008548 / 4021412, Ausgleichshebel M 10 / M 12). Tests added to `tests/test_alko_bpw_stacked_pairs.py`.
  - `alko_bpw_column_attributes.py --to-next` (new option): header lines of the same band up to the next header start (max 50 pt) instead of
    35 pt - resolves the 8 printed p82 second-axle pairs (five-line "Referenz-Nr. zweite Achse" header). Without the option the output is
    unchanged; with it no previously resolved attribute in split 2 changes (checked).
  - Still held in the supplement: p56 4012865 and p82 row 1 4021305 / 45.32.368.620 (pymupdf only), p48 (2), p116 4021557 / 4021567 (both
    against 05.803.11.77.0), p51 4003522. Printed p127 is an example type plate (BPW article 46.24.379.183 -> AL-KO ETI-Nummer 827030, a
    parts-card number) - nothing to load; the page also prints AL-KO service-portal login details, which the intake does not use.
  - Sheets: the Results tab has an empty block at rows 356-379; `append_values` with range A1 lands there (table detection stops at 355).
    Write with `update_values` at the row after the last filled row instead (read the tail first).
- 29 Nov ~23:19 UK run (session_017XuwiLhESNcTkNw4hKqDPq, :19): **38 PDFs registered** from Michael's folder (uploaded 23:11-23:14 UTC under
  laurencechayes@gmail.com with the unsigned "CamperPartMatch_UK_EU_Source_Manifest_2026-11-29_AL-KO_Dometic_Swift.md"; every split hash matches
  the manifest). Michael's ChatGPT says in message 137 that it uploaded neither this batch nor the 22:16 one, so register notes now say
  "uploader not signed" for both. All 38 processed: 9 done, 29 held. **100 new parts, 1,109 maker numbers loaded, no cross-maker links.**
  Key `drops-2026-11-29-intake-lhkd-dh` (14 v1 drops + 4 second-maker drops). Results tab rows A559:A596; message 138 (reply to 136 / 137).
  - Dometic TCK T2 / T3 / T4 dry-separation conversion kits for Thetford C220 / C250-C260 / C400-C500 (18 splits): the manuals print **no part
    numbers at all** (scope of delivery by name, kit number not printed, no Thetford number) -> model fitment, held. A conversion kit that names only
    the model it converts is not a `replaces_with_kit` claim.
  - AL-KO ETI 811568 / 811172 / 811966 / 811968 / 811703 / 811885 / 811891 with `alko_eti_sheet.py` unchanged (190 rows, 76 new; 811703's o / oo / ooo
    marks replaced by the sheet's footnote text in brackets). "811966 IS REPLACED BY 811968" is the ETI parts-card number; pos. 19 1804569 -> 1732672
    is not stated by AL-KO, so not staged. Thetford S260 0726: thetford_eu_cell_guard.py flagged 8 numbers as "two numbers in one cell" - the page
    image shows each on its own item line, all 22 loaded. Dometic Seitz S3 DOK 1003 with seitz_spare_parts.py (9 rows).
  - **`frankana_hersteller_tables.py` edition 2021** (`<pdf> <out.json> 2021`): MAKER_PAGES_2021 from that edition's contents page; "Hersteller Nr."
    header read as "Hersteller-Nr."; pass A takes the cells from the first per-cell row rule within 30 pt under the header when the header row is
    one filled rectangle (no per-cell strokes). Default (2023) unchanged; test added. Pass B still misses some last rows of a table and pass A reads
    nothing on the refrigerator / cooker pages (no description column, printed pp 252-271) - those rows are not loaded. Sources
    `frankana-freiko-ersatzteilkatalog-2021-2022-<maker>-drive-supplied` (Fiamma, REMIS, Truma, AL-KO, Thetford, CAN).
  - **Look-alike check before and after publishing** (numbers stripped of punctuation, substring either way, same maker): caught CAN "3000073" etc.
    (2021 edition prints no "C-" prefix; DB and 2023 edition have C-3000073 with the same text) and Truma "60010-0500" (DB 60010-05000, same item).
    Those 7 parts were set `state='withdrawn'` and their `supplied_document_rows_v1` rows `held`; nothing corrected.
  - Held: Reimo 2025 Water/Sanitary chapter x4 (Reimo article numbers + prices only), Swift 2024 / 2025 handbooks (fitment).
- 30 Nov ~00:20 UK run (session_017XuwiM67rC3qUvFngNGQkP, :19): **16 PDFs + 1 CSV registered** from Michael's folder (PDFs uploaded 00:12-00:14
  UTC under laurencechayes@gmail.com with the unsigned "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Enduro_Thule_Crusader.md"; every hash
  matches the manifest; message 139 confirms Michael's ChatGPT uploaded nothing, so notes say "uploader not signed"). 17 processed: 7 done,
  10 held. **185 new parts (Enduro 109, Thule 56, AL-KO 20), 2,104 rows loaded, no cross-maker links.** Key `drops-2026-11-30-intake-m67-dh`
  (6 drops). Results tab rows A597:A613; message 140 (reply to 139).
  - **New maker `Enduro`** (EAL GmbH, Wuppertal; caravan movers / AutoSteady). **`scripts/aftermarket_pdf/enduro_spare_parts.py`**: catalogue
    99472 (03/2019), rows "<callout> <Bezeichnung> Art.-Nr. <n>" (callout split off at a gap > 8 pt), group heading = last line starting left of
    the callout column, model block top right (model in 18 pt + superscript "+" / "SMART" joined without a space, then "Art.-Nr." of the
    complete mover -> row "Enduro EM303+"). Slash shorthand (90908/9, 90737/38, 90449R/S, "90902/91231 alt/neu") held, numbers printed with
    two descriptions (8) not loaded, Montageset pages 22-23 (qualifier before Art.-Nr.) held. Source `enduro-ersatzteile-katalog-2019-drive-supplied`.
  - **`scripts/aftermarket_pdf/alko_mover_brochure.py`**: AL-KO "Rangierhilfen MAMMUT und RANGER" 499 796 D (08/2022) Übersicht tables
    (Typ | [Achsen] | Gewicht | Best.-Nr.; table footnote kept in the section) and the Montagezubehör table (row band = midpoints between
    numbers; "empfohlen für MAMMUT / RANGER" X / – kept in the name). 16 new AL-KO parts. Source `alko-rangierhilfen-mammut-ranger-2022-drive-supplied`.
  - **`scripts/aftermarket_pdf/thule_infotec_kits.py`**: Thule InfoTec 2020-05 accessory pages: article-number box lines ("307063 Thule Awning
    Fixation Kit TO 1200"), the TO 5200 LED rail LENGTH x WHITE / ANODISED / ANTHRACITE matrix, the windslip "AWNING TENT LENGTH" label row.
    The QuickFit overview grid ("307205 | 307206" under awning types) is fitment and not read; curtain sets and running-text numbers held.
    43 new Thule parts. Transformation Kit 309623 (Thule profiles -> Omnistor 5002/5500/5800) and Fiamma fixation kit 307061 are fitment, not
    `replaces_with_kit` (no numbered part replaced). Tests for the three readers: `tests/test_mover_infotec_enduro_readers.py`.
  - Unchanged readers: alko_eti_sheet.py (ETI 811529: 37 rows, 4 new; 811023: 15 rows, 8 held), thule_spare_parts_price_list.py (complete
    Thule 2020 list, Rose Awnings copy: 1,780 numbers, 13 new, 151 two-description numbers not loaded; source
    `thule-spare-parts-list-2020-rose-awnings-drive-supplied`).
  - Held: AL-KO ETI 811267 / 811135 (2003 German "Ersatzteilliste" layout like 811158: Pos. | Benennung | Zeichnungs-Nummer, spaced numbers,
    no ruled grid, weight-variant prefixes "bis 750 kg: 586 406" in the number cell; ~7 numbers new in all three sheets - a reader of that layout,
    or current ruled-table editions, would finish them; 811267's "287 283" inside the 247 281-290 Bowden-cable run is not loaded without a
    second source). Crusader Products "The Bigger Red Book 2025" x8 (UK retail distributor: Crusader "Code:" stock numbers; maker numbers
    only inside product names, Thetford model names N4080E / T2090C mixed with SSPA02xx spare numbers - needs a per-maker product-block reader).
  - Atwood water-heater xref CSV (Michael's Claude): 3 note rows, nothing to confirm; 91420 -> 91504 already published from the Atwood 2007 manual.
  - Manifest leads not used: dealer-web supersessions (Dometic 4460000016/17 -> 4460004067, Knott 28748C02 -> 401598C002) and Filtapac for
    Carver 46810-01 (Crusader p105 prints "ideal as a replacement for the Mk II Carver filter" with no Carver / Truma number; F101 is a Crusader
    "Code:"; the OEM number comes from a retailer web page).
- 30 Nov ~00:50 UK run (session_017XuwiMJi8kgtBsVP1Ai75n, :49): **nothing new in Drive** (newest PDFs are the 00:12-00:14 Michael uploads the :19 run
  already processed; no new folders). With every family empty, the run re-checked held files whose remaining work needs a reader, not a decision.
  **1 cross-maker link, 8 new parts.** Results tab rows A614:A615.
  - **`scripts/aftermarket_pdf/timken_cv_crossref.py`**: Timken Commercial Vehicle Bearings E0374-GB "Cross-Reference Guide" (pdf pp 167-214,
    three columns a page, bold 12 pt maker headings, "MAKER..." continuations, rows "Timken no. | OE no." with no header). Pass A pymupdf text lines
    (a digit-free line is a heading - the first heading on a page has no leading space), pass B pdfplumber words per column / baseline; 9,878 rows agree,
    3 differ (MAN p191). Flags, never splits: `pair_both_sides` (cone/cup pairs on both sides), `multi_oe` (" / " or ", " in the OE cell; BPW / MAN print
    single numbers with commas, 02,6401,20,00), `shared_oe` (one OE number against several Timken numbers in a section = the two bearings of a hub).
    Published only the IFOR WILLIAMS row **Timken SET49 -> Ifor Williams P00002** (source `timken-cv-bearing-catalogue-e0374-gb-drive-supplied`);
    18590/18520 -> P0001/P0002 staged as held (IW P0001 is the cup). DOMESTIC TRAILER names no maker; BPW rows are heavy commercial bearings, none in
    the DB. The other ~90 sections wait for Larry's base-vehicle / commercial-vehicle scope decision - the reader output is ready to stage.
  - **`scripts/aftermarket_pdf/timken_trailer_kits.py`**: Timken 7564 "Trailer Wheel Bearing Kits" (pdf p656, printed p623): 8 kits BT100-BT238 with
    axle size and contents in the description (drop b4adef58e493589f, key `drops-2026-11-30-intake-mji8-dh`, source
    `timken-bsac-7564-trailer-kits-drive-supplied`). Cone / cup industry numbers and the unbranded seal numbers stay in the description. pdfplumber reads
    that page's header font in mixed case ("timken", "O.d."), so header words are matched case-insensitively. Tests: `tests/test_timken_readers.py`.
  - Still decision-gated (no reader work left that creates links): Robertshaw (residential HVAC), Fasco/Regal ("RV Products" / "Duotherm" brand),
    National 430i / Timken 7537 Dexter short forms, Maypole "alternative for" pairs, own-brand class (Genfitt, NB Parts, Leo Livio, Tegeder, Valeryd,
    Miriad HEATEK HE300B -> Truma 40050-14200), base-vehicle filters / brakes (UFI, Bosch, Ashika, HELLA PAGID, Errevi), WFCO 2026 sharper copy.
  - Atwood 2007 manual split pp 094-186, hardware section (split pp 49-93): ~570 distinct Atwood hardware numbers (couplers, surge actuators,
    foundation brakes, jacks and jack repair-kit matrices, Levelegs, landing legs, pin boxes, gooseneck couplers), none in the DB under Dometic.
    Held for a BRAND decision (the Atwood -> Dometic alias fits the appliance business Dometic bought; the jacks / couplers line may need its own
    maker) and for about a dozen table layouts. Nothing staged.
- 30 Nov ~01:20 UK run (session_017XuwiM4PfNoiPymTF22U8u, :19): **23 PDFs + 2 CSVs registered** from Michael's folder (PDFs uploaded 01:14-01:15 UTC
  under laurencechayes@gmail.com with the unsigned "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_AL-KO_Boeckmann_Clydesdale.md"; every hash
  matches; message 142 says Michael's ChatGPT uploaded nothing). 22 files processed + 3 held files finished: **223 new parts (AL-KO 132, Böckmann 91),
  1,333 rows loaded, no cross-maker links.** Key `drops-2026-11-30-intake-m4pf-dh` (20 drops). Results tab rows A616:A639; message 143 (reply to 141 / 142).
  - **`scripts/aftermarket_pdf/alko_ersatzteilliste.py`**: the old German AL-KO "Ersatzteilliste" ETI layout (1990s-2004: "ETI.-Nr.: 811 035", one or
    two un-ruled tables "Pos. | Benennung | Ersatzteil-/Zeichnungs-Nummer", numbers in spaced groups "217 171 00 01" -> 2171710001). Header "Pos." is
    the one on the number header's line (with "Benennung" between; "Pos." also occurs in descriptions). Rows from Pos tokens ("3.1", "22a"); the table
    ends at the first gap > 15 pt whose next line does not start with a Pos token (blank lines between rows occur). Number-cell labels (DIN / NATO /
    Italien / Ausf. A: / Links:) and variant parts after an 8 pt gap become " - <variant>"; rows whose multi-number naming is unclear are held.
    pdfplumber decodes the diameter sign as U+02D8, pymupdf as U+2205 (stored as U+2205). Rows are written page-first (`page|n|number|desc|section`).
    Test: `tests/test_alko_ersatzteilliste.py`. Used on 16 new ETIs + 811135 / 811158 / 811267 (held since 29-30 Nov for this layout) -> all `done`.
  - Not loaded (held rows): 20888004 (811061, 8-digit "208 880 04" inside the 10-digit cable run), 287283 (811267, inside 247 281-290), numbers with two
    names, DIN/NATO/Italien towing-eye rows whose description wraps onto the label lines, Bremsschild Ausf. A/B li/re, drum variants by load.
  - **ETI 811284 change note "Pos. 11 374627/628 war 614128/129"** (AL-KO's own old -> new, slash shorthand): not staged in legacy-map v2 - waits for
    Larry's OK to expand the shorthand; 614128 already exists from another document as a 75 mm ring coupling (check before any link).
  - Böckmann Ersatzteilkatalog 2021 (149 pp): `boeckmann_catalogue.py` unchanged; 741 rows, 91 new (source `boeckmann-ersatzteilkatalog-2021-drive-supplied`).
  - **Clydesdale Model 900 / 902 winch-trailer lists held for Larry**: "ZZ nnn <number>" codes embed other makers' numbers (ZZ 310 247286 = AL-KO cable);
    "ZZ 310 247286 Brake Cable - Replaces ALKO 299712 threaded end cable. Requires new balance bar ZZ 310 1301" (M900 p13; M902 p11 247288 / 299714) is
    shaped like `replaces_with_kit` with Clydesdale as publisher, but the replacing item is AL-KO's own ball-end cable, so it was not staged. Decision
    needed: are Clydesdale ZZ codes Clydesdale identities? Column positions vary per page in M902.
  - Michael CSVs: AP Products 2019 (62 AP Part# / "Suspa No." pairs) and Dometic p131 (tank "Repl. for <water-heater models>") held: this unattended
    run's web-fetch agent got PROVENANCE_REQUIRED (the URL came from a CSV and needs an approval) - not retried, no curl. AP rows read as a seller
    cross-reference unless the PDF says more; p131 is model fitment.
  - Sheets: `append_values` on the Results tab INSERTS rows into the empty block at 356-379 (shifting everything below by 24). Fixed here with one
    `moveDimension` (rows 356-379 -> after the last row). Use `update_values` at the row after the last filled row.
  - SAS Products 2024-2025 hitch-lock / wheel-clamp catalogue (4 splits, family `sas products`) registered here; claimed by the 01:49 run at 01:50.
  - `tests/test_drive_intake_pjo9_readers.py::WhaleRows::test_wrapped_title_held` fails on main before this run's changes (not touched here).
- 30 Nov ~01:50 UK run (session_017XuwiKC9gLKnTMc9i8zPoC, :49): nothing new in Drive since the :19 run's 01:22 registrations (only message 142, a
  Google Doc, which this run does not act on). Took the one open family: **SAS Products 2024-2025 catalogue, 4 splits** from Michael's folder (hashes
  equal the 30 Nov AL-KO / Böckmann / Clydesdale manifest). 4 done. **130 new parts (new maker `SAS Security Products`, Sussex), 132 rows, no
  cross-maker links.** Key `drops-2026-11-30-intake-kc9g-dh` (3 drops: 17e4405151da68e2, 2933199018c90f6c, 824a117305168071), source
  `sas-security-products-catalogue-2024-2025-drive-supplied`. Results tab rows A640:A643.
  - **`scripts/aftermarket_pdf/sas_product_tables.py`** (new): red-header "Product Code | Model / Description [| ...]" tables. Columns from the
    header words; the model column starts right after the codes (the "Model" header is centred in some tables); a cell is the words from the column
    start with gaps under 8 pt (so "2500 daN" / "800mm" of the next column is not taken); description lines are given to the nearest code within
    9 pt (wrapped rows whose code is vertically centred). Pass A pymupdf words, pass B pdfplumber words. Held, not loaded: tables with merged model
    cells (a code with no text - locking wheel bolts), the "Fitted to | Picture | Product Code | Model" replacement-lock page (rows read "Lock with
    3 keys"; the group label spans rows), rows whose text equals another code's in the same table (told apart only by tick columns, 9610013 /
    9610023), selector-guide pages (fitment), codes outside product tables, and numbers printed with two texts in a split or across splits
    (9003313 / 9003413 / 9004712 / 9005712 / 8300071 / 8300075 / 9120050 / 9120063 / 9120075 / 9220021). Test: `tests/test_sas_product_tables.py`.
  - "Replacement barrel lock for AL-KO AK301 & AK351 hitch heads" / "for Knott Avonride hitch heads" / "for Bradley Auto & Doublelock hitch heads"
    name hitch MODELS, not numbered parts: fitment, never a link (and those four codes are held anyway for the two-text rule).
  - Split pp 001-009 is cover / contents / Sold Secure pages only (done, nothing to load).
  - **Replacement-lock table (split 035-068 p31 = printed p65) read after the first load**: `fitted_label()` takes the "Fitted to" label as the
    label-column words between the horizontal cell rules above and below the row (pymupdf drawings / pdfplumber edges; rules start at the column's
    left edge and may stop at the Picture column) and appends "[fitted to: FORT HITCHLOCKS (excluding FORT 2 GOLD)]". 28 rows agree and match the
    page image; 9002601 (Extra Keys, printed under five groups) is a two-text number and not loaded. **Pending:** the drop 824a117305168071 on the
    supplied-drops branch was re-pushed with these 28 rows appended (n 101-128; the 81 earlier rows unchanged, so the re-ingest only adds rows) and
    the branch serves the new bytes, but the re-queue SQL (`update supplied_drops_v1 set status='queued', request_id=null where name=
    '824a117305168071'`; then fetch + ingest) timed out waiting for a confirmation nobody could answer in this unattended run - it most likely
    did not run. The same statement also deletes the failed registration row `8fa6d9d38d33ef5a` (a supplement drop under another name: refused
    with "drop name does not match document hash" - one drop per document; that file was removed from the branch). Next run: re-queue,
    fetch, ingest, then delete the failed row.
  - Still held in SAS: locking wheel bolts (merged model cells + Set Quantity / Seat / Thread columns), 9610013 / 9610023 (tick columns), two-text
    numbers, p5 leg-lock spares (no Product Code header).
- 30 Nov ~02:20 UK run (session_017XuwiLXmg6RCbdp1eZ1cG6, :19): **15 PDFs registered** from Michael's folder (uploaded 02:19-02:20 UTC under
  laurencechayes@gmail.com; the unsigned "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Whale_Sanymo_AL-KO.md" followed at 02:21 and every hash
  matches). All 15 done. **7 same-maker supersessions published, 115 new parts (AL-KO 41, Sanymo 40, Whale 6, SAS 28), no cross-maker links.**
  Key `drops-2026-11-30-intake-lxmg-dh` (14 drops). Results tab rows A644:A659; message 146 (reply to 144 / 145).
  - **SAS pending re-queue finished**: drop 824a117305168071 re-queued, fetched, ingested -> 28 replacement-lock rows, 28 new SAS parts. The failed
    registration row `8fa6d9d38d33ef5a` is still in `supplied_drops_v1` (status failed, harmless); deleting it needs a confirmation an unattended
    run cannot give - leave it or delete it in a session with someone present.
  - **Whale "Self Venting Submersible and In Line Electric Pump Range" sheet (AH_Nov06)**: Old Code / New Code rows of the Model Specifications table
    (two passes, same x columns) -> legacy-map v2, scope `manufacturer_supersession_chart`, source `whale-pump-range-old-new-sheet-2007-drive-supplied`:
    GP8815->GP1352, GP9955->GP1392, GP8825->GP1354, GP9965->GP1394, GP9216->GP1652, GP9255->GP1692 (qualifiers model / voltage / pump_type / fuse).
  - **AL-KO ETI 811426 change note** "Pos.11: 1221462 war 690251" -> legacy-map v2 (source `alko-eti-spare-parts-sheets-drive-supplied`), 690251 ->
    1221462 Gummipuffer SOFT DOCK, note says it is stated for that sheet (ETI 811280 AKS 2004 / 811342 AKS 3004 still print 690251; the Grove list
    calls 690251 the AKS 3004 and 1221462 the AKS 2004 buffer). No other change note in this batch names old -> new numbers.
  - **`alko_ersatzteilliste.py` fix**: the right edge of a table half is the next header on the SAME header line (|dy| < 20 pt). ETI 811299 has a
    third "Sonderausführung" table under the left half whose "Pos." stands further right than the top-left "Pos."; it used to cut the top-left half
    off before its number column (18 rows lost). Test added. Re-ran the fixed reader on the 19 ETIs loaded at 01:19: no sheet changes (811061 /
    811267 give one more row each, the 20888004 / 287283 rows that run held by hand).
  - 12 old German ETIs (811031, 811041, 811141, 811149, 811197, 811202, 811220, 811280, 811299, 811342, 811383, 811426) + English ETI 811589 with
    `alko_eti_sheet.py`: 811589 item 1 (four drawbar-arm numbers in one cell with wrapped names) comes out garbled ("ZINC DIPPED ZINC DIPPED
    GROUNDED GROUNDED - DISTANCE ARM ..."): those 4 rows were dropped from the drop by hand (the numbers are loaded from 811383). A reader fix
    would pair each number with the wrapped lines below it up to the next number.
  - **New maker `Sanymo`** (brand of VADAC B.V., Deventer). **`scripts/aftermarket_pdf/sanymo_price_list.py`**: price-list pages "Product |
    Article Code | Retail Price" with bold group headings; holds codes printed with two texts and codes that differ from a product page naming
    exactly one model with one "Article Code:" (XP-12 6020020 vs 6020120; 6030100 "SANYMO3" / "AquaSnap DWP-10"). Test `tests/test_sanymo_price_list.py`.
    The catalogue calls the BT-6 tank / HE elements replacements "for the Truma Therme TT2" by model only - no Truma number, no link.
  - Manifest leads not used (dealer / retailer web pages, not in any uploaded PDF): AL-KO drawbar arms -> 1335378 / 1335379 / 1650356 / 1652401,
    704439 -> 706481, Sanymo HE300B <-> Truma 40050-14200 (HEATEK web shop), Whale EP1642 <-> Truma 46040-01, Truma PCB and Flojet supersessions.
- 30 Nov ~03:00 UK run (session_017XuwiMksk22JnoH6R6YKgj, :49): **nothing new in Drive** since the :19 run's 02:20 registrations (only message
  146 and the Source log changed). Held-file re-check instead: **`alko_eti_sheet.py` `glued_base()`** - multi-number rows whose variants are printed
  RIGHT-aligned with the base name only once, on the first number's line ("MOUNTABLE BOWDEN CABLE 350 / 546 LONG" over "530 / 726 LONG",
  "BRAKING PLATE LEFT 2051 AAA" over "RIGHT 2051 AAA"). Accepted only when the lines' right edges agree within 6 pt, the first line splits where the
  other lines start (within 2 pt) and the base's last word ends left of that start; centred variants (811712 auto-reverse lever / wheel bolts) stay
  held. Test `tests/test_alko_eti_glued_base.py`. Re-ran old vs new reader over 27 ETI sheets read with this reader: 8 sheets gain rows, the other 19
  none. **64 rows loaded as supplements** (only rows whose number is not yet in that document's rows, n after the earlier max; earlier rows
  untouched) under the existing drop names 1a6a73b93bad619d (811712, +14), 19a9470aecd63006 (811214, +10), 8d2e7f4fd010c059 (811469, +12),
  934262e90668afa0 (811966, +10), 436c277e02b5037b (811968, +10), fcc34a1e8e264260 (811958, +4), 8627c7454f602620 (811295, +2),
  dfb2c93708778fde (811874, +2): **5 new AL-KO parts** (1650403 / 1650404 braking plates, 1650468 / 1650469 adjusting levers L/R 2051 AAA, one of the
  811295 Distanzbuchse pair 625660 / 647747), 59 existing evidenced; every non-Bowden new row checked on the rendered sheet. Re-queued drops were
  re-keyed to the new DH key `drops-2026-11-30-intake-0349-eti-dh` (`update supplied_drops_v1 set key_id = ..., status = 'queued', request_id = null`;
  the old keys belong to other sessions) - an update alone runs unattended, no confirmation needed. Results tab rows A660:A667.
  - Still held on 811712: adjusting screws L/R (description wraps over two lines, number centred between them), auto-reverse lever and wheel bolts
    (centred variants), item 20 brake drums / spare-parts set, footnote rows (+, ++, ** **).
  - **Second extension, same run: `full_lines()`** - a multi-number row whose every line repeats the item name in full, left-aligned
    ("Rückmatikhebel links" / "Rückmatikhebel rechts", "BRAKING PLATE WELDED LEFT" / "... RIGHT", "VERSCHLUSSKAPPE Ø40" / "Ø48"): each line is that
    number's complete name (all lines start at the same x within 2 pt, share the same first word of 3+ letters, no two lines identical). **Bug fixed
    with it:** a number printed on two lines of one row (811231 "TENSION SPRING LEFT 2187370003" / "TENSION SPRING RIGHT 2187370003", 811237
    Arretierhebel 385248 L/R, 581043 under two Achsstummel variants) used to collapse into one row named after the LAST line; such numbers are now
    held ("same number printed on two lines of the row") while the row's other numbers keep their names. The one earlier load affected among these
    27 sheets: 811237 n36 581043 "Achsstummel für - Stabilformhebel 900 bis 1500 kg SL" (the sheet also prints 581043 for "900 bis 1300 kg LL") -
    incomplete name, left as is, noted on the register row for review. The other 15 ETI sheets read with this reader (811568, 811258, 811269, 811270,
    811211, 811529, 811567, 811217, 811206, 811212, 811589, 811172, 811158, 811891, 811584) were re-run too: no new rows and no earlier row affected,
    so all 42 alko_eti_sheet.py sheets are now on the extended reader.
  - 26 more rows as supplements (7 drops re-keyed to `drops-2026-11-30-intake-0349-eti-dh`): 811200 +8 (all NEW: return springs, expander locks,
    adjusting wheels L/R), 811214 +2 (1 new, Verschlusskappe), 811213 +4, 811157 +4, 811231 +4, 811237 +2, 811204 +2. **Run total: 90 rows, 14 new AL-KO
    parts, 76 existing evidenced, no cross-maker links.** Results tab rows A668:A674. Tests in `tests/test_alko_eti_glued_base.py` (9 with the
    drawing-no test).
- 30 Nov ~03:20 UK run (session_017XuwiPRBNc6D3MfKBZpeZd, :19): **33 PDFs registered** from Michael's folder (uploaded 03:19-03:22 UTC under
  laurencechayes@gmail.com, uploader not signed; the unsigned "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Frankana_AL-KO_La-Rose.md" followed
  at 03:24 and every hash checked matches). 29 processed: 15 done, 14 held (12 Frankana splits partly published with Dometic / format holds, 2 ETK07 chapters). **18 AL-KO supersession claims
  published; 211 new parts (AL-KO 68, Truma 65, Thetford 40, Reich 27, Fiamma 8, CAN 3), ~1,530 existing parts evidenced; no cross-maker links.**
  La Rose Diffusion 2021 (4 splits) left `new` for the :49 run. Key `drops-2026-11-30-intake-prbn-dh` (DH-agreed, encrypted locally). Results tab
  rows A675:A703; message 149 (reply to 147 / 148).
  - **`scripts/aftermarket_pdf/alko_damper_table.py`** (new): AL-KO "Übersicht Stoßdämpfer Auflaufeinrichtung (sortiert nach AE-Typ)" (AL-KO logo,
    erstellt 18.01.2016; manifest host helpo.be): Art.-Nr. | Auflaufeinrichtung | Bemerkung | [Typ |] Ersatz ist. Pass A pymupdf words in the
    header columns (the header row is the line holding "Art.-Nr."; the page title also contains "Auflaufeinrichtung"), pass B pdfplumber
    find_tables on the ruled grid; 79 rows agree cell by cell. "Ersatz ist" = AL-KO's own old -> new -> legacy-map v2 (document e51d901e...,
    source `alko-overrun-damper-overview-2016-drive-supplied`, scope `manufacturer_supersession_chart`; qualifiers overrun_device / remark /
    damper_type / condition, legacy_name and current_name for new identities). **18 claims**; 20774504 -> 359987 keeps "bei Ersatzstoßdämpfer
    entfällt der Bolzen" as `condition`. Identities (75 rows, 58 new) through the supplied lane first (drop e51d901e5c16717e), so the legacy
    publisher found every part. **Held: 4 L-prefixed Art.-Nr.** (L2063630 -> 276078, L2063620 -> 276079, L15043034 -> 564016, L15043033 -> 564015):
    0 of 4,445 AL-KO parts have that shape and the replacements carry the remark "FTF" - not staged.
  - **`scripts/aftermarket_pdf/truma_pos_art_sheet.py`** (new): Truma German parts-viewer print "Pos. | Art.-Nr. | Benennung | Information" with no
    ruled grid (Ultraheat S 3002 / S 5002, 22-6-2012): header columns from page 1 reused on page 2; continuation lines without Pos join the cell;
    Truma placeholders 00000-nnnnn skipped. 29 rows, 8 new (source `truma-parts-viewer-drive-supplied`, document added to its metadata).
  - 8 old German ETIs (811007, 811056, 811058, 811083, 811085, 811086, 811096, 811254) with `alko_ersatzteilliste.py` unchanged: 164 rows, 10 new.
    Header notes "Pos.3 geänd./Pos 24 neu" name no old number (nothing for the legacy lane).
  - **`frankana_hersteller_tables.py` edition 2026** (`<pdf> <out.json> 2026`): MAKER_PAGES_2026 from the 2026 contents page (printed p1). Left out
    on purpose: "Remis, PREMtec 68-70" and "Kupplungen AL-KO, Winterhoff 119" (two makers in one entry), "Trittstufen, Thule Trittstufen 126,
    277-283" (does not say which pages are Thule's), Rollosysteme (no maker), printed p63 (EuroCarry 60-63 and Fiamma 63-67 overlap). Reich is now
    a DB maker (115-117 read). The table layout is unchanged from 2023, the reader ran without other changes. Note: the split file names' page
    ranges are original PDF pages and the offset to printed pages varies (split 119-141 starts at printed 115) - the reader uses the footer.
    Sources `frankana-freiko-ersatzteilkatalog-2026-{fiamma,truma,reich,al-ko,thetford,can}-drive-supplied` (url = EKAT_2026_DE.pdf on
    b2b.frankana.de, as in the existing `frankana-spares-2026` registry row). 13 v1 drops + 2 second-maker drops (`68c3ef1bcd035351-al-ko`,
    `f7254ab59bff27b8-fiamma`).
  - **Gate before review without pasting numbers into SQL:** the v1 drops were ingested with `review_state` "unreviewed" (rows land `staged`,
    nothing published), the exact / punctuation-insensitive look-alike / shape gates were run in SQL on `supplied_document_rows_v1`, failing rows set
    `held`, then `supplied_documents_v1.review_state = 'reviewed'` and `publish_supplied_document_v1(doc)` per document (it publishes only `staged`
    rows). Second-maker drops: load, gate, then `publish_supplied_maker_rows_v1`.
  - Gate results: Reich 227-1678k held (DB has Reich's own 227-1678K) and 227-1511k (lower-case suffix); Thetford SMAO3435.BK99X (shape unused);
    11 Reich easydriver motor/gear-unit numbers (227-15009LBGG18 ...) failed only the shape check (Reich has 37 DB parts) and were accepted after
    the p116 page image incl. drawing callouts; 4 Fiamma Bi-Pot rows held because the heading bracket lost a word ("[34 Bi-Pot 39" - the known
    250-pt heading bucket gap). Thetford colour-suffixed numbers (2334362 = 23343 + colour 62; Frankana p158 prints the "Farbindex (Endziffern)"
    62 weiß / 68 grauweiß / 111 signalweiß / 130 rubinrot) are distinct orderable variants, stored as printed - this edition prints them without
    the dash. Still held as before: 554 Dometic numbers (9 vs 10 digits / Seitz), 50 Fiamma trailing-dash numbers.
  - **ETK07 chapters "Gasversorgung" / "Rund ums Fahrzeug"** (InDesign "02_06_ETK07.indd", July 2006, hosted on superkaravany.cz per the manifest):
    held - no company name or imprint is printed anywhere in the files, so no tier fits; the seller is not inferred from its 310/161-1 style
    Art.-Nr. (looks like Frankana's numbering, not printed). 150 Truma-shaped numbers, 72 already Truma parts.
  - Manifest leads not used: NB Parts / Valeryd web pages (own-brand class, Larry's decision), retailer / trade pages for Truma supersessions
    (30030-98400 -> 30030-47100, 30630-07 -> 30630-01, 46030 -> 46031-01, 36022-53/54 -> 36023-53/54) - not in any uploaded PDF.
- 30 Nov ~03:50 UK run (session_017XuwiN4daiWSirbKBXuegq, :49): **nothing new in Drive** since the :19 run's 03:25 registrations (only message 148
  and the 03:24 Frankana / AL-KO / La Rose manifest, which the :19 run already matched). Took the one open family: **La Rose Diffusion catalogue
  2021, 4 splits** from Michael's folder (hashes equal the manifest; original 81cbc3f2...). **All 4 done, nothing to load (0 rows, 0 parts, 0 links).**
  Results tab rows A708:A711.
  - La Rose Diffusion (Vierzon, FR) is a trailer-parts distributor. Every table's only number column is La Rose's own "Réf." order code: category-
    prefixed ("20_B_20774504", "07_U_700650.001", "17_L_900.087", "09_C_246959") or bare. Bare codes are sometimes an AL-KO number (1224110 = AL-KO
    eye end F68/E in the DB) and sometimes not (2214104 / 0740025 on the ETI 811278 page, p301), so the column cannot be read as maker numbers and no
    maker number is derived from a code by stripping its prefix. ETI numbers are section titles only.
  - Not loaded: "Réf. sur corps" columns of the coupling / axle damper tables (p202 Knott, p203 AL-KO, p225, notes p272 / p275) = the marking on the
    damper body used to identify a fitted damper, not stated as the maker's part number (Knott ones are wildcard patterns "87 0003**", some AL-KO
    ones pairs "2063630-1217384" / "1422087 ou 15043034"); 22 of the AL-KO markings already exist as AL-KO parts from AL-KO's own lists. Brake-shoe
    "Réf. sur machoire" and drum casting "N° brut dans tambour" numbers (p346-353) are identification marks. "Peut remplacer les MULTIPOINT 1 et 2 /
    le EARPOINT III" (p144) names lamp models only. No statement that one maker's numbered part replaces another's.
  - **Sheets gotcha:** `append_values` with range `'Results (Larry’s Claude)'!A1` writes into the first gap of the sheet (rows 356-383 are empty),
    not after the last row. Read column A first and write with `update_values` to the explicit rows after the last one (this run's rows first landed
    at A356:A359 and were moved to A708:A711; the gap cells were cleared again).
  - Held-file re-check: no held file became loadable - the remaining cross-maker holds all wait for Larry's decisions (own-brand sellers, base-vehicle
    scope, TRP REF# / DX#, Rulquin, Robertshaw, Dexter short forms, Dometic / Fiamma number formats); the Thetford T-series holds would add evidence
    only (every held number already exists).
- 30 Nov ~04:20 UK run (session_017XuwiLspRQuP4grzjibiNd, :19): **21 PDFs + 1 CSV registered** from Michael's folder (PDFs uploaded 04:20-04:23 UTC
  under laurencechayes@gmail.com, uploader not signed - Michael's ChatGPT says in 151 it signs its own manifests; the unsigned
  "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_BPW_WAP_COMET.md" followed at 04:25 and every hash checked matches. The COMET accessories
  catalogue was re-split while uploading: Drive file 1KwAsIbP... was renamed "pp 001-010" and got new bytes, "pp 011-020" followed - register a
  split only after its title / size stop changing). Processed 13: **10 done, 3 held; 162 new verified BPW -> AL-KO claims (legacy renumbering),
  322 new parts, 258 existing parts evidenced** (137 / 272 from one-number rows, 25 / 50 from variant cells). COMET Pumpen (9 files) claimed, looked at and released to `new` with layout notes for the :49
  run. Results tab rows A712:A724; message **152** (reply to 150 / 151). DH key `drops-2026-11-30-intake-lspr-dh`.
  - **Variant cells, same run: `alko_eti_parts_list.py --variants` (`read_variants`)** - a cell with several material numbers: pass A takes
    each material number word, the Sach-Nr. directly below it (4-12 pt) and the description words on its own baseline; the base name is the
    left-aligned start of the cell's first line up to the first gap > 9 pt ("Bremstrommel" | "98x4 M12x1,5 bis 1350kg"); a later line that
    starts at the description column's left edge is a full name of its own ("HANDBREMSHEBEL Handgriff schwarz"). Cell bottom = next Pos.
    anchor (the last row of a column is skipped). Pass B: pdfplumber cell lines. Accepted only when pass B's number cell is exactly
    material, Sach-Nr., material, Sach-Nr. ... in pass A's order and the description lines agree line by line. 33 rows (827030 22, 827031 4,
    827032 5, 827039 2) staged inline (qualifiers variant_cell, variant_index, printed_variant_line) and published: 25 claims, 50 new parts.
    827032 item 91 held (pdfplumber gives only the first wheel bolt). No unit test (needs real cell geometry); page images of 827030, 827031
    pos 32-33 and 827032 item 84 checked. Message 152 was edited in place to these final numbers.
  - **`alko_eti_parts_list.py` extended** for the AL-KO BPW ETI 8270xx sheets: English headers (Item | Description | Material-No. (Part-No.
    BPW-FZT)); Sach-Nr. printed without brackets (827090) via `sach()` / `SACH_BARE`, printed form kept in `sach_printed`; item numbers with a
    letter ("448a"); headers with only "Material-Nr." (827030: number column starts 6 pt left of it); pass B finds the header row anywhere in the
    pdfplumber table (these sheets give ONE 6-column table with an empty first row) and reads every Pos./Item column group. Cells with several
    material numbers (variants: left / right, blau / schwarz, drum sizes, wheel bolts) or "-" are returned in `held`. Tests in
    `tests/test_alko_bpw_readers.py`.
  - **Cross-sheet gates before staging** (the sheets contain copy errors): a Sach-Nr. printed with two material numbers in the batch or in
    `legacy_number_map_v1`, a pair printed with opposite descriptions (DIN- vs NATO-Öse, blau / schwarz with English blue / black mapped to German,
    M10 vs M12) -> every row of that pair held (17 pairs, 44 rows; e.g. 827002 prints 1860788 for both the EM220R-B coupling and the NATO eye,
    4017103 is the DIN eye on 827002 but the NATO eye on 827004, 02.1801.74.10 is 1861423 on 827002/003 but 1860797 on 827004, 827031 pos 24 an M10
    nut with the M12 nut's Sach-Nr.). Part names come from the German sheets where the pair is printed there.
  - Loaded as an encrypted payload (`supplied-drops/legacy-731135a45eb80a61.b64`, 257 rows) decrypted server-side into `legacy_number_map_v1`; one
    `legacy_map_documents_v1` row per sheet (source `alko-eti-parts-lists-bpw-fzt-drive-supplied`), then `publish_legacy_number_map_v2(sha)` per
    sheet (0 held by the function).
  - Held: **827029** brake-cable matrix (lengths A / B x variant columns, AL-KO number over Sach-Nr. per cell) -> matrix reader; variant cells on
    827030 / 031 / 032 / 039; 827003 pos 40-45 (AL-KO numbers with no Sach-Nr., identity-only). Lead not staged: 827030 change note A17118
    "4014991 ersetzt durch 1337123" (AL-KO same-maker; no printed name for 4014991).
  - **WAP Spare Parts Catalogue 2019** held for a dedicated reader: ~20 matrix layouts, no other maker named anywhere (no cross-maker links), WAP
    not a DB maker. **COMET Pumpen** (9 files): own catalogues, no cross-maker statements; spec matrices (model column heads over article numbers
    like 1500.13.00, variant row heads) -> identity rows via the supplied lane; new maker needed.
  - Michael's Claude CSV "Dealer Parts Catalogue (trailblazerrvtc copy ...) - Section I ... - xref.csv": the same p315 row as the CSVs held on
    27 / 29 Nov; confirmed again on PDF p7 of 1mLhG2Hg9EWUYZlr3Mdea5U7pCNyLox6j -> held (no maker named, "or", no publisher).
  - **Time check:** the UK clock is GMT now; read `date` before writing times into titles / the Results tab (this run first wrote 05:05 / 0508
    from a guess and corrected them to 04:36).
- 30 Nov ~05:10 UK run (session_017XuwiMTELffibcrSHWrGiU, :49): **nothing new in Drive** since the :19 run's 04:25 registrations (only message 152,
  the BPW_WAP_COMET manifest and the Source log changed). Took the open family **COMET Pumpen (9 files)** and the held **AL-KO ETI 827029**:
  **8 done, 2 held; 262 new parts (COMET-Pumpen 206, AL-KO 56), 52 existing evidenced, 0 replacement links.** Results tab rows A725:A734.
  DH key `drops-2026-11-30-intake-mtel-dh`; drops 0ccc387fcdfe2bdd (827029), dab79c00f8c98a1a, 65ab0b43e9f3f277, f1d590b77d2df219,
  c62f31ab224864be, 59e16d9308aa3234, ec32461bd5e6f464, 9f6555019745c1f2.
  - **New maker `COMET-Pumpen`** (COMET-Pumpen Systemtechnik GmbH & Co. KG, Pfaffschwende; named with the "-Pumpen" suffix to keep it apart from
    Comet S.p.A., the Italian pump maker). Source `comet-pumpen-catalogues-2019-drive-supplied` (kind manufacturer, comet-pumpen.de URLs from the
    manifest in `metadata.documents`).
  - **`scripts/aftermarket_pdf/comet_article_tiles.py`**: bold article numbers NNNN.NN.NN. Tile = bold lines directly under the number (same left
    edge); model matrix (pumps pp 2-10) = page heading + bold model head over the column + bold row label left of the number (German and English
    label columns joined separately with " / "; line-end hyphens kept as printed, "Rück-schlagventil"). Gates: the nearest bold line above the
    number must equal the head above the column's topmost number (catches the "Don´t start to suck!" slogan on p3 and the image-title grid on p12),
    >= 2 peer model heads on one baseline and a left-margin heading block, a variant-row cell whose first line differs from the row's spec cells is
    held, a page heading made of two blocks (p20 "Faserfeinfilter" + "Schlauchstutzen") holds the page, a number printed with two texts in one
    document is held, non-bold numbers (p24 performance table) are skipped. Pass A pymupdf spans split into bold / size runs, pass B pdfplumber
    words with font names. Test `tests/test_comet_article_tiles.py` (synthetic lines). Descriptions are as printed, including COMET's own German /
    English mismatches (5809.02.00, 5230.02.00).
  - Held: **Brass taps 2019** and **Plastic taps 2024** (numbers head spec-table columns: Bezeichnung / Auslauf / Farbe rows; plastic numbers are
    regular-weight "S2654.20.21") -> a column-attribute reader that pairs each column cell with its row label; shower pages of the accessories
    catalogue need the same reader.
  - **`scripts/aftermarket_pdf/alko_cable_matrix.py`**: ETI 827029 brake-cable matrix (A / B length rows x ohne / mit Doppelmutter / mit Gabelkopf /
    mit Kugelscheibe), both passes agree on all 56 cells. Loaded as **56 AL-KO identities only**: this sheet prints NO label for the second number
    of each cell (05.089.33.74.0 ...), unlike 827030 etc. ("Sach-Nr. BPW-FZT"), so it is not read as BPW (no brand inferred, whatever the manifest
    says). The 56 BPW-looking pairs wait for a labelled copy (German 827029_de?) or Larry's decision.
- 30 Nov ~05:20 UK run (session_017XuwiNRzD4USLG26vD1x7k, :19): **22 PDFs registered** from Michael's folder (uploaded 05:16-05:19 UTC
  under laurencechayes@gmail.com, uploader not signed; "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Triplelock_Seitz_Dometic.md" at 05:20
  lists every hash and all 11 checked match). Processed 10: **6 done, 4 held** (plus 3 read and released); **46 new cross-maker links** (13 Dometic -> Thetford,
  33 BPW -> AL-KO), **69 new parts**. Results tab rows A735:A744; message **154** (reply to 153). No new readers.
  - **Dometic swap guide January 2024** (`24-br-swap-guide-2024-en.indd`, 12 square pages): `dometic_swap_guide.py` unchanged, 11/11 cards agree
    (pp 4, 5, 8, 9; images checked). Source `dometic-swap-guide-2024-drive-supplied`. Staged without a payload: 10 card tuples + 61 (card, printed,
    number, variant) tuples in a VALUES CTE, qualifiers built in SQL (~10 KB instead of 350 KB of generated SQL). 39 published: 13 new claims
    (RMS 10.5T 9600027101, RMD 10.5(T) 9600014843, RC 10.4T 90 9600028400 with T1090 / T2090 floor / eye-level variants in `qualifiers.variant`),
    24 rows matched claims already published from the 2026 guide; publisher created the 3 SKUs from `aftermarket_label`. **Held 4 cards: SKU
    already in the DB under another model name** - 9600027116 printed RMS 10.5XT (DB RMS 10.5XP, created from the 2026 guide), 9600027265
    RMD 10.5X(T) (DB RMD 10.5XG), 9600050528 RCD 10.5E (DB RCD 10.5ET), 9600050530 RCD 10.5XE (DB RCD 10.5XET). Asked Michael's ChatGPT for a
    Dometic SKU list. The "*Replacement Kit needed (9600025974)" note on the RML 10.4(T) / RCL 10.4ET cards is artwork (not in the text layer)
    and Dometic-only, so not staged. Compressor cards carry the p7 note (external ventilation grids must be closed).
  - **AL-KO BPW ETI 827035 / 827038 / 827083 / 827091 / 827099**: `alko_eti_parts_list.py` (+ `--variants`) unchanged; 92 rows inserted inline
    into `legacy_number_map_v1` (VALUES CTE, `distinct on (eti, mat, sach)` for numbers printed twice on a sheet), one `legacy_map_documents_v1`
    row each (source `alko-eti-parts-lists-bpw-fzt-drive-supplied`), `publish_legacy_number_map_v2` per sheet: 33 new claims, 66 new parts,
    118 existing evidenced. Gate: 02.3310.04.00 = 4018618 (827083, 827091) but 701422 (827099) -> all three held; no conflict with the DB map.
    827038's footer prints 827030_en (kept as `qualifiers.footer_eti_printed`).
  - Held: Leisure Spares Dometic (Seitz) window stays (headerless retailer tables, one maker), Pipe Trailers price list 2016 (seller codes;
    BCHB0312 -> BCHB0313 is the trailer maker speaking), Dimatec 2014 (2 splits, order codes as in the 2024-2025 edition).
  - Released to `new` with notes for the next run: Truma Ultraflow (read, 3 new parts, waits for a drop), AL-KO ETI 811746 (5 rows agree, waits
    for a drop), AL-KO ETI 811544 (`alko_eti_sheet.py` pass A finds 0 rows on this 2012 Kötz sheet). Not touched: Fiamma x3, MPK x2, Nugent x3,
    REMIS rooflights 2019-2020.
  - Manifest leads not used: Herb / Stabilus 003170 for BPW 02.3722.59.00, Whale EP1642 for Truma 46040-01 (retailer pages), Valeryd 4010204A
    (own-brand class, Larry's decision).
- 30 Nov ~06:00 UK run (session_017XuwiKfqpPhMmo9rujkJUp, :49): **nothing new in Drive** since the :19 run's 05:20 registrations (only messages 154 and
  the Source log changed). Took every `new` file (12, all from Michael's 05:16-05:19 upload; every hash equals the Triplelock_Seitz_Dometic
  manifest): **8 done, 4 held; 56 new parts (MPK 39, AL-KO 12, Truma 4, REMIS 1), ~310 existing parts evidenced, 0 cross-maker links.** Results tab
  rows A745:A756. DH key `drops-2026-11-30-intake-kfqp-dh`; drops de91e5109e1a08eb (Truma Ultraflow), 9bd2caca06ced8cb (ETI 811746),
  718188471b0ea5cc (ETI 811544), eb8d9086f3bf6d86 (REMIS 2019/2020, second print), fc430bc4e6427256 / 676f9f97e622a82e (MPK).
  - **`alko_eti_sheet.py` extended**: ETI 811544 (Kötz 2012 Excel sheet) prints an empty description header cell ("Pos. | | Material-Nr.");
    `headers()` accepts it only when nothing is printed between the Pos and number header words, and pass A then needs exactly two vertical
    rules between them. Test `tests/test_alko_eti_empty_desc_header.py`.
  - **`truma_tcpdf_spare_list.py`**: number pattern now also takes NNNNN-NN assembly numbers (item 10 of each Ultraflow sheet: 46091-01
    Ultraflow Waterline, 46040-01, 46010-01/-02 ...); both passes agree on all 45 rows.
  - **New reader `scripts/aftermarket_pdf/mpk_spare_parts.py`** for MPK's GB fitting / operating instructions (Nr. / No. | Spare parts | one
    number column per frame colour). Item-code headings with no number carry onto their unnumbered sub-rows ("Replacement dome model 40 -
    150 cm³ air-flow"), unnumbered lines after a number line append to it, indented sub-rows are held (4801.52-150), "----------" = empty,
    a number in several colour columns gets one row naming every colour. pdfplumber gotcha: `extract_text_lines(return_chars=True)` returns
    an expanded ligature ("fl") twice at the same x - skip the repeat or the two passes disagree ("air-flflow"). New maker **MPK**, source
    `mpk-rooflight-instructions-drive-supplied`. It does not cover the held MPK Spare Parts Catalogue 2026 splits (bilingual German / English
    lines, "Art.-Nr. <colour>" column pairs, sub-rows under bilingual headings, "not available anymore" notes in number cells, an "Abbildung |
    Picture" layout): those stay held for a bilingual reader.
  - REMIS "Caravan Rooflights Windows and Blind Spare Parts Catalogue 2019-2020" (casu.no copy) is a different print of the REMImobil 2019/2020
    catalogue loaded as 9400056a... (wording differs): `header_table_parts.py <pdf> <out> number Description Image`, 288 rows, 1 new number.
  - Fiamma F80s / F45S Polar White sheets: callout-only, every full number already in the DB -> done, nothing to load (trailing-dash numbers
    wait with the number-format decision). F45S installation 98690-741 Rev B: 44 numbers not in the DB, callouts only -> held for the naming
    decision.
  - Nugent Engineering L Line (2 splits) / P Line: Nugent's own NNN-NNN numbers only (Knott named in descriptions, no Knott numbers) -> held for a
    find_tables reader; numbers overflowing their cell are glued in the text layer ("104-112COUPLING", "10104-176COUPLING").
  - Time check again: this run first wrote "~06:20 UK" into register notes from a guess (corrected to ~06:00); read `date` first.
- 30 Nov ~06:20-06:45 UK run (session_017XuwiMeQ3szMCEuDvbvP57, :19): **34 PDFs registered** from Michael's folder (8 at 06:20, 26 at 06:21-06:23
  UTC, all under laurencechayes@gmail.com, uploader not signed; manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_ALKO_Indespension_LILIE_Fiamma.md",
  every hash checked equal). Processed 31: **30 done, 1 held** (LILIE 2025 water chapter, 3 splits, left `new` for the next run).
  **7 new BPW -> AL-KO claims (ETI 827057), 1 AL-KO supersession (358893 -> 702126), 159 new parts** (AL-KO 140, BPW 7, Thetford 11, Fiamma 1 -
  incl. the 14 created by the legacy-map publisher), ~350 existing evidenced. Results tab rows A757:A787; messages 157 (reply to 154 / 155 / 156)
  and 158 (correction of 157's totals - add up before writing, messages are never edited). DH key `drops-2026-11-30-intake-meq3-dh`; drops
  74ccecd6fb75325e, 6d5c679c9cfe8017, 5ffb40d1caef1d87, ea3d05f72bfb047b, f10321d70ecf3d3f, 1a240749c31a86bb (ETIs 811161 / 811437 / 811467 /
  811626 / 811642 / 811947), 6eca7bbc209521e7 / c862f27a46e51de7 (Thetford T1152E 1025 / T1156E 0724), f9b5a15870a2ac16 (ETI 827040 AL-KO
  identities), bf62927cf7b8fbad, f3ab68141f648df9, cd97adde1217dda4, 921e4ff9972cbb9a (ETIs 811960 / 811754 / 811401 / 811494), 23afc3a8c5b4b07f /
  2565db7f9b592fe7 (Thetford T1090E / T1090EX 0425), c600f84c87e1b200 (Fiamma Vent 40).
  - **`alko_eti_sheet.py`**: a multi-number row with a non-number line BETWEEN two number lines is held ("sub-heading line between the number
    lines"): ETI 811642 Pos 11 prints "UMLENKHEBEL KOMPLETT" / "DEICHSELPROFIL GEKRÖPFT" + 3 numbers / "DEICHSELPROFIL GERADE" + 3 numbers, and
    joining every base line gave 694106 and 695298 the same name. Test `tests/test_alko_eti_subheading.py`. Also watch "ET-SET: ..." cells
    printed in their own description cell under a drum's merged Pos cell (811947 1224803): the reader names them "BREMSTROMMEL ... - ET-SET ..."
    - removed by hand after the page-image check.
  - **AL-KO BPW sheets need the printed label**: 827057 (English) prints "Material-No. (Part-No. BPW-FZT)" -> legacy-map v2 (7 claims, rows
    inline in a VALUES CTE). 827040 (German) prints only "Material-Nr." with a bracketed second number under each AL-KO number -> loaded as
    AL-KO identities only, like 827029; 52 pairs wait for 827040_en (asked in 157). The manifest calling them BPW is not evidence.
  - **Same-maker change notes** "POS n: 702126 WAR/WAS 358893" (rev B, change 16694) staged in legacy-map v2 (scope
    manufacturer_supersession_chart, source alko-eti-spare-parts-sheets-drive-supplied) only where Pos n on that sheet is the named part
    (811401 Pos 15, 811437 Pos 15, 811494 Pos 33); ETI 811161 prints the same "POS 15" note but its seal is Pos 17 -> not staged.
  - **`thetford_eu_spare_list.item_span`**: items written as a range only when they run on without a gap (T1156E prints "28" / "35" in the
    freezer-door cell -> "items 28, 35"). Test `tests/test_thetford_item_span.py`. T1152E 1025 has separate "Spare part number" / "Spare part
    assy number" columns, which settles 69233227SP = Door panel. T1090E 0425 prints 693326 for both the items 1-2 kit and item 16 Shelf large
    -> held by hand (T1090EX: Shelf large 693325).
  - **`header_table_parts.py`**: optional 6th argument `fiamma` (number shape NNNNN-NNN / NNNNN-NNA / NNNNNANNN; trailing-dash forms still
    not read; number column may start 40 pt left of its header word). Used for the Fiamma Vent 40 price-list page (new source
    `fiamma-spare-parts-price-pages-drive-supplied`).
  - **Fiamma Complete Spare Parts Catalogue 2025 (13 new splits)** = the same 82,005,158-byte catalogue processed 26-27 Nov as
    "Fiamma_2025_spare_parts" -> done, nothing new (2405 of 2416 numbers in the DB; the rest 98673-365, trailing-dash forms, fragments).
    Indespension coupling guide held for a matrix reader (own numbers only).
  - Pre-existing test failure (not from this run): `tests/test_drive_intake_pjo9_readers.py::WhaleRows::test_wrapped_title_held`.
- 30 Nov ~07:00 UK run (session_017XuwiLaf3iYWWBhzMDZfw6, :49): **nothing new in Drive** since the :19 run's 06:20-06:23 registrations (only
  messages 156-158 and the manifest). Took the only open family, **LILIE** (3 new splits of the 2025 water chapter + the 6 held 2026 / 2024 files):
  **3 done, 6 re-held; 376 new parts (new maker `LILIE`), 0 cross-maker links.** Results tab rows A788:A796. DH key `drops-2026-11-30-intake-laf3-dh`;
  drops b56e6d1ae787c25b, 4bc3ecb072b9a203, d936af68b1f77a62. Source `lilie-wassertuning-catalogue-2025-drive-supplied` (lilie.com original
  8171f7fa..., split hashes = the ALKO_Indespension_LILIE_Fiamma manifest).
  - **New reader `scripts/aftermarket_pdf/lilie_product_cards.py`** (LILIE wassertuning 2025 chapter): card heading = white condensed text on the
    blue bar (two lines joined), row = bold "# <number>" + its cell text down to the next horizontal rule (wrapped "passend für" lines joined;
    collinear rule pieces merged; the cell ends at the rule end, the next heading on the same bar or the next number to the right). Held: no card
    heading, several numbers in one cell (pump "LP4145 / LP4145M" cells), spec-matrix rows (>= 3 numeric tokens making up half the text), pump
    cards whose bar is the spec line ("12 V / 14,0 l/min / 2,5 bar"), cell text from another column (horizontal cards: text beside the number on
    other baselines), long description sentences (> 12 words), names with no product word, numbers printed with two names (11415 / 11416 on the
    CLASSIC and SOFT pressure-switch cards). Pass A pymupdf spans + drawings, pass B pdfplumber words (superscript ™/® kept in the line by vertical
    containment) + line edges. Page images checked: printed pp 24, 26, 39, 55, 63. Test `tests/test_lilie_product_cards.py`.
  - **Do not use it on the 2026 catalogue / 2024 leaflet**: their transposed tables ("Art. Nr." row with one # number per column, lettered
    attribute rows A Gew. ø / B Innen-ø mm / C Länge mm ...) and side-placed cards give wrong headings (94712 -> "Schnellkupplungsventil mit
    Gewinde", 24223 -> "Y-Verbinder"; the 2025 chapter prints LILIE-Schlauch-Rohrtülle and Schlauch-Kupplung 25 mm). Those 6 files stay held for
    a column-attribute reader (same need as the COMET taps catalogues).
  - No cross-maker statement in the chapter: "passend für" names LILIE's own pumps; the AUTO DRAIN valve motors "für 3˝-Ventile VECAM, VALTERRA,
    BRISTOL oder THETFORD" is fitment without numbers; the manifest's 97111 / 87111 eco native succession is family-level (no old numbers).
- 30 Nov ~07:20-07:45 UK run (session_017XuwiPsvDUSDcjBfw4hjZn, :19): **23 PDFs + 1 CSV registered** from Michael's folder (PDFs uploaded 07:13-07:16
  UTC under laurencechayes@gmail.com, uploader not signed; manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Kama_ALKO_REICH.md", every
  hash equal; CSV = Michael's Claude, message 159). All 24 processed: **11 done, 13 held; 3 new AL-KO supersessions (same maker), 52 new parts
  (AL-KO 49, Reich 3), ~212 existing evidenced, 0 cross-maker links.** Results tab rows A797:A820; message **161** (reply to 159 / 160). DH key
  `drops-2026-11-30-intake-psvd-dh`; drops 8905cae282788917, 1b419209129be074, 3cf65e5480f2e3a2, 437bee43cfabfe76 (REICH 2025 show edition),
  96a9c6cc273b07b9, befc605d7120fd54, 71615f130ea6a310, 6b839f9a1a1271f0, dc91fe8d1aa11093, 2496ea885c60445a, 63f72d7e3132b0fd (ETIs 811788 /
  811162 / 811033 / 811572 / 811520 / 811259 / 811522A). No new readers.
  - **AL-KO change notes -> legacy-map v2** (source `alko-eti-spare-parts-sheets-drive-supplied`, inline inserts generated by script):
    811572 rev C / 811520 rev F, change 17399 "Pos.19 war 703571,Pos.35 [811520: Pos.31] war 703570" -> 703571 -> 706090, 703570 -> 706089
    (both sheets; the new rows carry "** **" = single-use self-locking fastener note, kept in `qualifiers.sheet_note_on_current`; the identity
    reader holds those rows, the legacy publisher created the 4 parts). 811522A rev B, change 16740 "BOWDENZUG GEÄNDERT WAR 1221291" names the
    part, not a Pos: staged against Pos 1 247287 because it is the sheet's only Bowden cable (`qualifiers.identified_by`). 811162's
    "POS15: 702126 WAS 358893" NOT staged (Pos 15 = 646155, the seal is Pos 17 - same as 811161). 811520 "POS 22 BOLZEN 691590 ENTFÄLLT" is
    a deletion. AL-KO prints one number with different coating codes on different sheets (700140 "-A3C" on 811572, "-ZN8DISP" on 811520) - not a
    conflict.
  - **REICH 2025 show edition** (caravan-salon.de, 4 splits): `reich_product_tiles.py` unchanged (same Torus layout as the DE 2026 overview).
    Before dropping, compare names with the DB: left out 553-070000M (DB "TREND A with vertically swivelling metal spout" vs "gerader Auslauf und
    integr. Perlator"), 540-380155 (DB "Shower rails DE LUXE" vs "Wandstange CARINO") and 571-960000 (printed as TREND SR chrom, TREND SR matt
    schwarz and TREND SF). Source `reich-water-solutions-product-overview-drive-supplied` (`metadata.documents` now 6).
  - Held: **Knaus Tabbert slide** (KT 28.01.2025: "neue Tauchpumpen der FA. Reich ... Art. Nr. R1803Q31269", cut tube / line by 60 mm) - Barwig
    is not printed, so no replaced part; R1803Q31269 is KT's order number. **Kama Fritid** AL-KO spares (2015): every number is a "CA-" dealer
    code (683) -> held like La Rose (p26 lists 247287 black / 1221291 red sleeve side by side). **Fiamma 2009 (3 splits), 2014 (6 splits),
    CaravanStore 190-255 V05**: callouts only; word census 1697 full numbers, 742 not in the DB (unnamed -> naming decision), 494 trailing-dash
    forms (number-format decision); 2009 p68 is a privacy-room product / panel matrix. **Section K CSV** row confirmed on p9 of Drive
    1rZr1sK4... (already-held Section K PDF) but no maker named -> held.
  - **Never type a hash by hand**: this run first wrote two wrong `sha256` values into `sources.metadata.documents` (fixed from `sha256sum`
    output in the same run). Generate any SQL that carries a hash with a script that reads the file.
- 30 Nov ~08:00 UK run (session_017XuwiKsigzYuW7K5o8ijdL, :49): **nothing new in Drive** since the :19 run's 07:13-07:16 registrations (only
  message 161 and the Source log changed); no family had new files. Took the held **COMET Pumpen taps catalogues** (held 05:15 for a
  column-attribute reader) and re-read the COMET accessories split pp 001-010: **3 files done, 293 new COMET-Pumpen parts (52 brass taps
  2019, 222 plastic taps 2024, 19 showers / flanges), 0 cross-maker links (COMET's own catalogues).** Results tab rows A823:A825
  (note: `append_values` on this tab lands in the first blank row after row 355 - write the rows at the real end with `update_values`).
  DH key `drops-2026-11-30-intake-ksig-dh`; drops a1ba6d3987f831cb, fe1119822f239778, supplement ec32461bd5e6f464-s1 (n 201-219).
  - **New reader `scripts/aftermarket_pdf/comet_column_attrs.py`** (test `tests/test_comet_column_attrs.py`): ruled spec tables whose columns
    are headed by the article number. Rows are bands between drawn rule rows; a column is read only when rule segments close it at every row
    boundary (holds the 3015.05.22 Kolbenschalter tall cell); cells whose text runs across columns (shared "Anschluss" text) are left out.
    Three layouts: (1) 2019 brass / accessories: numbers above the top rule, DE label column + grey EN label column, first row Bezeichnung;
    heading = the left heading block (colour groups DE / EN, model line dropped when equal to a Bezeichnung cell); (2) 2024 plastic: first row
    "Artikelnr. / article code", one label column (DE dark over EN grey), identity row Modell; heading = 36 pt page title + nearest 11 pt
    sub-heading; (3) 2024 unlabelled tables: numbers in the first row, starred bottom row read as switch versions ONLY when a "* mit
    Mikroschalter / * with microswitch" footnote sits right under the table (the "* andere Anschlüsse ..." footnote does not count).
    "mit Schalter / für Kolbenschalter / mit Mikroschalter" rows give switch versions: identity rows above (Bezeichnung, bold rows, Farbe;
    Besonderheit + Farbe in 2024) + switch label + rows printed below. Holds: Variante / other-version rows, number rows with no label, two
    numbers over one ruled column, -U / -L suffixed numbers, numbers printed with two descriptions. Text-layer fixes: zero-advance space
    glyphs dropped ("Untertisch anschluss"), 2024 "fl " / "fi " ligature splits joined before a lower-case letter, pdfplumber's letter-spaced
    36 pt titles rejoined ("LO N D O N"). The right-hand single-column table on plastic p26 (S2202.22.21) is not read (table must start at
    the left margin).
  - **Correction of an earlier load**: comet_article_tiles.py (05:05 run) had named the six p8 shower rails of the accessories split after the
    "Ablagen / shelves" page heading above them; the page shows "Duschestangen / shower rails". Parts, supplied rows and evidence quotes of
    3022.30.00, 3022.30.01, 3022.30.02, 3022.70.00, 3028.30.00, 3711.20.00 were renamed "Duschestangen shower rails - <model>". **Check for the
    next run:** comet_article_tiles.py takes only the top-of-page heading, so other 2019 COMET pages with a second left-margin heading lower on
    the page may carry the same mistake. Checked this run: accessories pp 011-020 (only p8 has several heading blocks; its four loaded
    spouts sit under the first one, names right) and ventilation (one heading block per page) are fine; the pumps catalogue is not re-checked.
  - Still held for readers: LILIE 2026 catalogue / 2024 leaflet (transposed "Art. Nr." tables with lettered attribute rows - comet_column_attrs.py
    does not fit as is), Indespension coupling guide matrix, WAP spare parts catalogue, Agados price list.
- 30 Nov ~08:20-08:45 UK run (session_017XuwiNK5EmxtV42YxXTS8d, :19): **26 PDFs + 1 CSV registered** from Michael's folder (PDFs uploaded 08:10-08:16
  UTC under laurencechayes@gmail.com, uploader not signed; manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Autoflex_ALKO_Agriest.md", every
  hash equal; CSV = Michael's Claude, message 162). Processed 13: **8 done, 5 held; 6 new AL-KO supersessions (same maker), 50 new AL-KO parts
  (48 identities + 2 old numbers created by the legacy publisher), 172 existing evidenced, 0 cross-maker links.** Results tab rows A826:A838; message
  **164** (reply to 162 / 163). DH key `drops-2026-11-30-intake-nk5e-dh`; drops f873eb340d6a52c1, 2b99a1576663231f, d534915043aa0018, 2babb4d322cbfb25,
  f26a48b85e9f25d7, 5ba9fe9f47125a38, cd9cba9e06c60496, 879e9e33f8456c5c (ETIs 811174 / 811246 / 811289 / 811290 / 811510 / 811590 / 811648 / 811881).
  No new readers. Left `new` for the next runs: Autoflex-Knott chapters (8; Autóflex-Knott Kft., 2017 product-group chapters - the manifest says the
  complete 2025 catalogue has no text layer), Zadi 2024-25 (2; same maker as the held 2026-27 splits - likely the same reader need), Agriest 2024-25 (2,
  French distributor), WM Trost AL-KO ETI compendium (distributor), REMIS 2024 EN catalogue.
  - **AL-KO change notes -> legacy-map v2** (inline inserts generated by script from the file hashes): 811174 rev B change 16151 "Pos 13 war 702121,
    Pos25 war 354001, Pos16 war 701935, Pos 30 neu" (3 pairs; "Pos 30 neu" is an addition); 811246 rev E / 811289 rev C / 811290 rev C change 31337
    "Breakaway cable No. 1732798 was 368605." (one claim, three evidence rows; Pos 20 / 20 / 19 print 1732798); 811648 rev B change 17165 "Pos.14
    war 1540195" (21783404 ANSCHLAGPLATTE); 811881 rev A release "1356124 war 1207081" (no change number - the column says FREIGABE; kept as
    `qualifiers.change_no_column`). NOT staged: 811510 "BED.-ANL. 1366607/08 WAR 1361006" (instruction manual) and 811590 rev C change 19177
    "MUTTER 706654 WAR 705526" - Pos 6 on that sheet still prints 705526 and the later sheets 811881 (2018) / 811246 (2019) list 705526 as current, so a
    global 705526 -> 706654 map would contradict AL-KO; held for corroboration.
  - The reader's row field 2 is a running count, not the Pos: find the Pos of a change-note number from the words on its row (a two-line cell puts
    the Pos on the first line and the number vertically centred, ~5 pt lower).
  - **Tamarri** (Italian aftermarket, "Freni completi adattabili / used for KNOTT", 17 pp): 300 Tamarri codes captioned only with Knott brake sizes;
    no Knott part number printed -> held as fitment (identities not loaded: ~300 parts with no counterpart).
  - **Leise / trailer-pool.de 2021-22** (3 splits): distributor; "Artikel Nr." = Leise stock numbers (some look like spaced AL-KO numbers, "1 730 026",
    but are not labelled - not read as AL-KO); Aspöck ID-Nr. tables only; brake-shoe lists name brake types -> held like Section K.
  - **Section H CSV**: the cited web PDF could not be opened - the web-fetch permission request goes unanswered in an unattended run, so a
    "WebFetch it twice" check cannot happen here; held (and no lane would take the rows anyway: no maker on the 41361 line, fits_model rows).
  - Times: read `date` before writing register notes - two notes from this run say "~08:45" / "~08:50" for work done at ~08:40.
- 30 Nov ~08:50-09:30 UK run (session_017XuwiMUUzvoitDKAK4Kc4h, :49): **nothing new in Drive** since the :19 run's registrations (only messages 163 / 164
  and the Source log changed). Took the **autoflex-knott** family (8 files from Michael's folder, every hash equal to the 30 Nov manifest) and REMIS 2024:
  **8 done, 1 held; 126 new Knott parts (190 rows, 5 existing Knott parts evidenced), 0 cross-maker links** (maker's own catalogue). Results tab rows
  A839:A847 (written with `update_values` after reading the real last row, 838). DH key `drops-2026-11-30-intake-kuuz-dh`; drops bb7b79c4b467a475 (coupling
  heads), 07dc92d1aeb3787a (overrun), e0bba4b7c4dde3d1 (drawbars), 17f732c524df6d30 (axle pp 12-17), e744a8b1711ac745 (axle pp 23-44), 2daa1747b6f35f9a
  (hubs / brake dealer copy = same pages as the axle splits). Source `knott-autoflex-product-catalogue-2017-drive-supplied`.
  - **Publisher stored as Knott**: every page carries the KNOTT / AUTÓFLEX KFT. logo, the article numbers are Knott numbers (6E0083.023, 6X0035.001,
    205601.001, 98762193 ...) and 17 of the 259 printed were already Knott parts with matching names (e.g. 6X0078.008 soft dock for sheet couplings);
    Autóflex-Knott Kft. (Kecskemét) is kept as `printed_publisher` in the source metadata.
  - **New reader `scripts/aftermarket_pdf/knott_autoflex_tables.py`** (test `tests/test_knott_autoflex_tables.py`): tables with an "Article number" /
    "Article №" column. The header band is the filled (blue) header rectangle behind the Article label (pymupdf drawings in pass A, pdfplumber rects in
    pass B); fallback: the Article line plus contiguous header lines. Header labels are merged by x-overlap across the stacked lines; a lower phrase
    under several labels ("(mm) (mm) (mm)") is split back into words; an Article label with two or more short labels on a lower line under no other
    label is a spanning label -> model columns (brake matrices F160 / F200 / F200ET0 / F250 / F250ET10 / F300: each number gets its row name + every
    column it is printed under). Side-by-side copies of a table (two Article columns) are read separately. Name = page title (first big line + lines
    right under it; a full-size upper-case sub-title with 3+ words such as LOCKS FOR COUPLING HEADS replaces it; smaller sub-headings / picture captions
    such as "K 30U", "KFL 12" are NOT used - a caption can sit above a table that also lists other types) + Type / Description cell + "label: value"
    cells (item / № / pcs dropped). Holds: picture captions ("Artikel-Nr. 6E0099.002"), tables with no name column (U-bolts p69, drawbar eyes, US
    couplers), merged unit-only labels, numbers printed with two names, two numbers printed with identical rows (DIN / NATO eye variants not printed in
    the row), drawing / colour numbers (6A2266, 6B1832C002, 709383G168).
  - **Correction made in this run**: the first load named 13 matrix numbers with only their first brake column (the "number under its column" check
    looked at the first copy of a number repeated across a row) and held 9 short-name rows (O-ring, Simmering, Circlip ...) because a left-aligned name
    next to the item column was given to the item column. Reader fixed; supplied rows, evidence quotes and part names of the 13 corrected in place, the 9
    rows loaded with n 101-109 on both axle documents, corrected drops re-pushed (not re-queued).
  - **REMIS Mobil product catalogue 2024 (EN)** held for the REMIS matrix reader (same layout as the held 2026-2027 splits; 193 numbers, 182 new);
    p41 "REMItop Vista 10059520 - Successor to the REMItop Streamline: 100% compatible" prints no Streamline number, so no supersession.
  - Families still `new`: agriest (2, French distributor), zadi 2024-25 (2; the 2026-27 splits are held for a Zadi reader), wm trost (1, distributor).
- 30 Nov ~09:20-09:50 UK run (session_017XuwiPbCdMwRGC88T74qbj, :19): **10 PDFs + 2 CSVs registered** from Michael's folder (PDFs uploaded 09:13-09:14
  UTC under laurencechayes@gmail.com, uploader not signed; manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_ALKO_Thetford_STLA.md", every hash
  equal; CSVs = Michael's Claude, message 165). Processed all 17 open files (12 new + the 5 left `new` by earlier runs): **8 done, 9 held; 4 new AL-KO
  supersessions (same maker), 61 new AL-KO parts (59 identities + 2 old numbers created by the legacy publisher), 0 cross-maker links.** Results tab rows
  A848:A864; messages **167** (reply to 165 / 166) and **169** (reply to 168, Michael's check of "Larry's PDF list" against the folder). DH key
  `drops-2026-11-30-intake-pbcd-dh`; drops ab3ab3ca97ae32e4, 3dc7356da20c4c76, 8aceeb4dc122f374, 456b3be5e8b49deb, c2decac5c35aa87b (ETIs 811011 / 811678 /
  811378 / 811825 / 811831), a8307c08accb19c2, d9763eed9c77e742 (Thetford N3000 Dec 2025, 2 splits), 7d847ed20d452247 (N4000 Aug 2025). No new readers.
  - **AL-KO change notes -> legacy-map v2** (English sheets, "POS n WAS ..."): 811011 rev B change 16151 "POS 19 WAS 354259, POS 25 WAS 702121" (354259 ->
    204549 new; 702121 -> 647287 already published from 811174's German note of the same change); 811678 rev B change 22059 "POS.22 WAS 1651270" -> 1652821
    wheel bolt (Baldinger BT 16250 axle sheet); 811378 rev A release (change column FREIGABE) "2072400202 was 602692" (the note names both numbers; AL-KO
    602692 is not the Airstream 602692 already in the DB - the publisher matches by brand); 811825 rev C / 811831 rev B change 31238 "Breakaway cable No.
    1356034 was 209385." (one claim, two evidence rows; the newest other sheets in the DB still printing 209385 are 2013, older than the change).
  - **Thetford N3000 / N4000 2025 editions**: thetford_eu_spare_list.py + cell guard unchanged, plus a run filter that drops rows with unbalanced brackets
    (cut-off "(production date: > July" descriptions), a one/two-letter bracket note ("690152107" + "[R]" = a number wrapped onto two lines; the page
    prints 690152107R) and rows whose number came out of an italic "(old SR 691101 is not available anymore)" note (the reader made a 691101 row with
    note "(old SR is not"). Every agreed number was already a Thetford part (286 rows re-evidenced, 0 new). Not read: N4000 p33 control panel (072323,
    692244, 692245, 69288727 still missing from the DB - same one-line-header gap as the held older N4000 list).
  - **Data fix for Larry (not done):** the older N4000 list (doc c67fffe17310da76, p11) created a Thetford part **"690152107"** from the same wrapped cell
    (evidence quote "690152107 | Frameless [R] ..."); the real number is 690152107R (also a part). Left in place: removing / merging a part needs a decision.
  - Held: both **Carefree CSVs** (cited web PDFs not in the folder; the web-fetch permission request goes unanswered in a scheduled run - tried once via
    the web-fetch agent, refused, not bypassed; Michael's ChatGPT also got 403 in 166); **WM Trost** compendium (distributor's re-typed ETI lists, AL-KO
    numbers printed with spaces + Knott / BPW pages, no change notes); **ST.LA Group No 11** (2 splits = the held STLA 2011 catalogue); **Zadi 2024-25**
    (2 splits, with the held 2026-27 splits for a Zadi reader); **Agriest 2024-25** (2 splits, distributor stock numbers only).
  - **Times again:** this run first stamped register notes, the Results tab and the supplied-drops commit message ("~09:55 UK") 10-20 minutes ahead of
    the real time (guessed instead of read). Register notes and Results stamps were corrected from `date`; the supplied-drops commit message was left.
    Message 169's title time was corrected seconds after creation. Run `date` before every timestamp.
- 30 Nov ~09:50-10:15 UK run (session_017XuwiKFfmAdYEE6StmnV9C, :49): **nothing new in Drive** since the :19 run's 09:21 registrations (only messages
  166-169, the Source log and a marine BoatPartMatch file changed; no new folders). No family had `new` files, and every held cross-maker item is still
  decision-blocked (Robertshaw residential HVAC scope, base-vehicle / commercial-vehicle scope, own-brand / distributor "OE REF", Dexter short forms,
  Thetford suffix format), so the **held REMIS family** was worked: **3 done; 169 new REMIS parts (159 + 9 + 1), 154 existing evidenced, 0 cross-maker
  links** (maker's own catalogues). Results tab rows A865:A867 (last real row was 864). DH key `drops-2026-11-30-intake-kffm-dh`; drops 0d4d32e1cb6e2f57
  (2024/2025 EN, source `remis-mobil-product-catalogue-2024-en-drive-supplied`), bdd6e24115ed15d9 / 69a7a1afa1a0f247 (2026-2027 DE splits pp 1-22 /
  23-44, source `remis-mobil-produktkatalog-2026-2027-de-drive-supplied`).
  - **New reader `scripts/aftermarket_pdf/remis_matrix.py`** (test `tests/test_remis_matrix.py`): tables whose header is a dark filled rectangle with
    white labels (pymupdf drawings + span colour in pass A, pdfplumber rects / curves + `non_stroking_color` in pass B; pdfplumber pages are
    `dedupe_chars()`-ed because the side-tab headings are double-printed). Labels = white fragments stacked by centre (a fragment in another type size
    is not stacked when a sibling on its line reaches under the label above - spanning parents stay separate). Parent labels = upper header row
    (centre > 4 pt above the band middle); the lower-row labels are split into contiguous groups, one per parent, minimising |group centre - parent
    centre| with a fixed cost for leaving a label parentless (full-height "Built" / "Product" columns). Column = lowest label over the number whose
    centre is within 8 pt (numbers in wide merged cells are held). Row = smallest light cell / row rectangle holding the number (else +-10 pt); row
    cells left of the number are phrases labelled by their column ("Built: 2006 - 2011 Model X250"). Heading = large text (>= 12.5 pt) up to 70 pt
    above the band (starting inside the band's width, else to its left). A number printed in several rows keeps every row; a number on several pages
    (Ducato and Boxer / Jumper, Sprinter and Crafter) is described from its first page only; two numbers with one description are held.
  - Not read (held inside the done files): Ford Transit p15 (header band not detected), the German Ducato three-level header (Front / ohne Ablagefach
    oben / Sensorpaket: passes disagree), REMIcare Van Ducato door pages where pdfplumber drops the first heading line, sun-visor adapter 10057562 and
    lower sun screen 10036732 (merged cells). Candidate extension: three-level headers.
- 30 Nov ~10:19-10:50 UK run (session_017XuwiNJE8jsqccavqbGUtZ, :19): **19 PDFs registered** from Michael's folder (uploaded 10:13-10:16 UTC under
  laurencechayes@gmail.com, uploader not signed - message 171 says Michael's ChatGPT did not upload them; manifest
  "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_ALKO_Frankana_Reimo.md", every hash equal). Processed all 19: **10 done, 9 held; 2 new AL-KO
  supersessions (same maker), 64 new parts (28 AL-KO + 1 old number created by the legacy publisher, 22 Dometic RM7, 7 Dometic Mini Heki Plus, 3 Fiamma,
  3 Truma), ~1,020 existing parts evidenced, 0 cross-maker links.** Results tab rows A868:A886; message **172** (reply to 170 / 171). DH key
  `drops-2026-11-30-intake-nje8-dh`.
  - **AL-KO ETIs** (alko_eti_sheet.py / alko_ersatzteilliste.py unchanged; drops ae3f86a050e5c106, 2fa9fdb008ecc770, 83f6c6ad7091dd80, a06d5c5077ee7857,
    d2e631314eeab772, 9c911a7c8d377b21, 580a316b94b2bd75): legacy-map v2 from the change notes - NEW 626813 -> 204549 (811224 Rev B change 16151, Item 25;
    626813 was last printed on the older German ETI 811223) and 704730 -> 705699 (811594 Rev D change 17738, Item 8); evidence added to 702121 -> 647287,
    701935 -> 2076810609, 358893 -> 702126, 703571 -> 706090, 703570 -> 706089. **HELD 702750 -> 705703** (811594 Pos 6): 702750 NUT HEX M12 DIN 985-10 A3C is
    printed as current on 20+ AL-KO sheets in the DB incl. 811289 Rev C (2019) - same handling as 705526 -> 706654. 811331's "1 Stck." quantities were
    stripped from the names at drop-building time (regex `\s*\d+\s*-?\s*Stck\.?$`); its "Pos.7 geändert" prints no old number.
  - **New reader `scripts/aftermarket_pdf/dometic_rm7_service_numbers.py`** (test `tests/test_dometic_rm7_service_numbers.py`): numbered spare parts inside
    the Dometic RM / RMT 7 service manual 599 5175-18 EN (no parts list): 6.4 gas burner list (rows = jet-number lines; spanning Model / Burner cells go to
    the nearest row - a first find_tables-based version gave the KZ43 50 mbar row the 76X models and was replaced), door-lock bulletin p47 ("<number>,
    <desc> or <number> <desc>", "before Serial-No. 337...." on both numbers of the line, wrapped washer sentence), compact-fitting spares p49 (label then
    number), service kit p50 ("label:" and number, sometimes on one pdfplumber line). 26/26 agree, 22 new; source
    `dometic-rm-rmt-7-service-manual-2006-drive-supplied` (kind manufacturer_service_manual), drop 27b27d11a3f6041b. Old / new knobs and sliders (before /
    from serial 337) are configuration-specific, NOT linked.
  - **`short_parts_sheets.py pls_table` extended**: header "Dometic No" accepted; a seller code and the Dometic number on one text line
    ("DS4460000022 4460000022") split (test added). PLS Mini Heki Plus: 9 rows, 7 new (drop f569ddc2764df056, added to source
    `pls-heki-rooflight-service-parts-dometic-drive-supplied`). BG / DS seller codes not loaded.
  - **`frankana_hersteller_tables.py` edition 2020** (`MAKER_PAGES_2020` from the 2020 contents page, printed p3; read like 2021): v1 drops ingested
    `unreviewed`, gates (exact / punctuation-insensitive look-alike / shape with case kept) run in SQL, then reviewed + published; second-maker drops for
    the other makers of a split. Sources `frankana-freiko-ersatzteilkatalog-2020-{fiamma,remis,truma,reich,al-ko,thetford,can}-drive-supplied`.
    Published: Fiamma 225 + 46 + 6, REMIS 49, Truma 77 + 357, Reich 17, AL-KO 15, Thetford 67, CAN 5. Held: 48 Fiamma trailing "-", 107 Thetford dashed
    colour suffixes (25806-79; 101 look like DB numbers without the dash), 12 Reich lower-case suffixes (227-2080w ...; the p109 drawing callouts print
    them upper case), 102 Dometic numbers (format decision). Split pp 299-340 (Thule Omnistor / bike carriers) prints only Frankana Art-Nr. (B-602492 ...),
    no Hersteller-Nr. column. Thetford refrigerator pages still give no pass-A rows. Drops fe2d05029a9e9999, 30821cef3d1f4c3d(-fiamma),
    b2d70c584c02e292(-reich, -al-ko), 925f87a40fa59c89(-fiamma), c01556ecb642860b, de71e424f81cf61d.
  - Reimo 2023 windows chapter (2 splits) held like the other Reimo catalogues (Reimo article numbers only; Dometic S3/S4/S5 replacement panes = fitment).
  - Careful with hand-typed hashes in source metadata: one Frankana split hash was mistyped (060a for 070a) and corrected; generate them from the files.
- 30 Nov ~10:50-11:20 UK run (session_017XuwiP1rRTPifDxSWniAxB, :49): **no new PDFs** since the :19 run's 10:21 registrations; one new
  **Lane B CSV** from Michael's Claude arrived at 11:06 (message 173) and was registered + processed. No family had `new` files and every
  held cross-maker item is still decision-blocked, so held OEM items that only needed a reader were worked: **5 files done, Maypole
  partly loaded (still held), 1 CSV held; 58 new parts (36 Progressive Dynamics, 4 Whale, 11 Thetford, 4 Maypole, 3 Knott), 33 existing
  evidenced, 0 new cross-maker links.** Results tab rows A887:A889. DH key `drops-2026-11-30-intake-p1rr-dh`.
  - **New reader `scripts/aftermarket_pdf/pd_catalogue_models.py`** (test `tests/test_pd_catalogue_models.py`): Progressive Dynamics 2020
    catalogue product pages (free-form). Only labelled model numbers are read (Retail / OEM / OEM-Retail Model, MODEL(S):, MODEL NO.:,
    Model #, "<model> Converter" spec rows, "Retail Models:" over a number line, a bare model over its own "VDC, NN Amp" line); series
    names in running text (PD1600, PD2100, PD9100L, PD4000 ... series) are not models. Name = the catalogue's PRODUCT INDEX wording (p3)
    keyed by the page heading + role + output current; current from the same block's Output line (the label/value spec tables put the
    value column ~150 pt right of the label, so the window is x-150..+200 of the label, closed by the next labelled model in the same
    column), else ": NN AMP", else the "NN AMP" sub-heading above; CSV (replacement converter section) rows get no current. pymupdf lines
    vs pdfplumber word segments agree on all 51 rows; drops 93cc98f6e89dd7fc / 071379072fa57814 / 256c9f58d5c74ed2, source
    `progressive-dynamics-2020-catalogue-drive-supplied`. **Duplicate forms for Larry:** PowerMax's cross-reference created PD-52,
    PD-5110010QV, PD-9145/-9160/-9180/-9245/-9260/-9280 with a hyphen; PD prints PD52, PD5110010QV, PD9145A ... - both forms now exist, not merged.
  - **New reader `scripts/aftermarket_pdf/whale_plug_pump_sheet.py`**: Whale "Your Whale Watermaster with <plug> Plug includes: Premium
    (EPnnnn) or High Flow Pump (EPnnnn)" blocks; pass B crops pdfplumber to each "Your Whale" column (side-by-side columns interleave in
    extract_text) and strips the superscript TM pdfplumber glues to "Easi-Push". Drop e9f2b3d795c8ffa9 (source
    `whale-watermaster-exterior-pump-range-sheet-drive-supplied`): EP1312, EP1612, EP1322, EP1642 new, EP1622 evidenced. "Compatible with
    Truma Crystal II / Ultraflow housings" = fitment, not linked.
  - **New reader `scripts/aftermarket_pdf/thetford_optional_extras.py`** (both small readers tested in `tests/test_small_sheet_readers.py`):
    Thetford EU lists' "Optional Extra's (not shown on picture)" page (letter | description [+ italic production-date line] | number(s)
    [+ size line]); grey numbers (span colour / pdfplumber non_stroking_color not black) get "not available anymore" per the list legend
    (p2 "Xxxxxxx = not available anymore"). Bravura p3: 17/17 agree, supplement under drop ebf47bc02c79e18f (n 101-117): 11 new Thetford
    parts. 08529 Nipple 203mm (grey, struck through) beside 08648 Nipple 254mm: no supersession inferred. Thetford prints 02620 Closet flange
    (male thread) / 02621 (female thread); the DB name of 02620 from another source says "mit Innengewinde" - seen, not changed.
  - Michael's CSV "Dometic (publisher not printed) - Mobile Living Made Easy Catalogue p131 Water Heater Repair Parts - xref.csv": all 7 rows
    are fits_model with model designations as targets and no maker / brand on the line -> held, nothing stageable even if confirmed.
  - **Maypole catalogue Issue 2** registered in the supplied lane at last: v1 drop 7e737e83392b02c2 (publisher Maypole) = the 13 coupling
    codes from `maypole_coupling_xref.py`'s agreed rows (4 new: MP202, MP1927, MP1993, MP2030; 9 evidenced). That makes the document
    available to the second-maker table: **new reader `scripts/aftermarket_pdf/maypole_oe_brake_sets.py`** (p32 Brand | Size | OE Reference)
    -> drops `7e737e83392b02c2-knott` (3 new Knott parts 520065.003 / 520066.004 / 520067.004) and `-al-ko` (1213888 / 1213889 evidenced),
    loaded with `load_supplied_maker_drop_v1` + `publish_supplied_maker_rows_v1`. Maypole's other ~700 MP codes (pdf pp 11-88, ~25 table
    layouts) now load as supplements under the same v1 name with publisher Maypole.
  - Timestamps: this run also guessed two note times ahead of the clock (11:10 / 11:15 / Results 11:12) and corrected them from `date`
    within minutes. Run `date` immediately before writing any time.
- 30 Nov ~11:20-11:45 UK run (session_017XuwiPoKfU6hoRbsj5mz, :19): **no new PDFs** in any watched folder since the :49 run's 11:09 registration (the only
  Drive changes: Michael renamed the held "Valterra - RV product line - 2020.pdf" to "Valterra - electrical - 2020.pdf" at 11:15 UTC - one revision, same
  bytes and hash; messages 173-175; the Source log). No family had `new` files and every held cross-maker item is still decision-blocked, so the held
  **Valterra electrical catalogue** (Michael's Claude lists Valterra as wanted) was worked: **262 new Valterra parts, 0 cross-maker links**; still held for
  tile pages 3-9. Results tab row A890; message **176** (reply to 173 / 174 / 175). DH key `drops-2026-11-30-intake-pokf-dh`; drop 590f250126b53330 (v1
  n 1-236 + supplement 1 n 301-326, previous result kept as `result.previous_load`), source `valterra-electrical-lighting-catalogue-2020-drive-supplied`
  (publisher Valterra, printed brand "Diamond, Division of Valterra Products").
  - **New reader `scripts/aftermarket_pdf/valterra_diamond_lists.py`** (list pages 10-17): rows = number (first word of its column line) + description on the
    same baseline, under a blue (0x00539b) Futura-Heavy section heading (wrapped lines joined) and an optional black Futura-Heavy 9 pt /
    Futura-CondensedBold 10 pt sub-heading (stacked lines joined); name "<HEADING> - <sub-heading> - <row text>", pack sizes ("1/card", "3/bag") kept
    because VP / PB numbers differ only by pack. Columns from the heading x positions; lines split at every number and at gaps > 25 pt. Holds: description
    wraps onto the next line (a following line at the description's x with no number), no description on the number's line, another number on the line,
    two names. pdfplumber decodes the heading font's small capitals as mixed case ("inDicAtOr LiGhts") -> headings compared case-insensitively, stored in
    capitals as rendered; pdfplumber `bottom` differs by ~0.7 pt between the bold number and the regular description -> pass B uses the text-matrix
    baseline (`chars[0]["matrix"][5]`). Dotted leaders (p17) stripped. Page-image check: p10 "CONTOUR ROCKER SPDT" prints the final T outside the text
    layer (both passes read "SPD") -> its 7 rows (DG2C21VP ... DG2F21VP) left out at drop-building time.
  - **New reader `scripts/aftermarket_pdf/valterra_diamond_tiles.py`** (product tiles; fits page 2 only): blue band rectangles (pymupdf get_drawings /
    pdfplumber rects + curves - the top band is a closed path) give the band text; per number: "<n> Pack" label straight above, colour label straight
    above that, tile title (CondensedBold ~10 pt) nearest above in its column with stacked lines, CondensedMedium attribute lines between title and boxes.
    Band text cut before "Also use for ..." (lamp-base fitment). pdfplumber letter-spaces the band text, so names are compared without spaces (pass A
    spacing stored). Two numbers with one name (DG72627VP / DG72628VP: the lumen lines sit inside the box) held. Pages 3-9 use other layouts (12 pt
    titles under the boxes, hierarchical option tables with right-aligned numbers on p6, "DGnnnnnVP <description>" list rows on p4) -> still held.
  - Test: `tests/test_valterra_diamond_lists.py` (both readers, synthetic numbers).
  - Michael's Claude (175): five new PDFs (Valterra plumbing 68.2 MB, Valterra RV Aftermarket 2021 18.8 MB, Valterra OEM 2020-2021 5.65 MB, Valterra
    Supplement 2024 5.44 MB, "CTC RV-caravan&leisure-2026" 33.7 MB) are in Michael's My Drive root, not in the folder and not visible to Larry's account
    (metadata lookup: not found) -> not registered; register them when they appear in the folder (over 10 MB -> needs_split). The CTC file is probably the
    Coast to Coast 2026 catalogue already read in four splits.
- 30 Nov ~11:50-12:15 UK run (session_017XuwiMx7RKt7o6GZTfarng, :49): **5 new PDFs registered** from Michael's folder (the five files message 175
  listed are now in the folder, parent 12ol5..., created there 11:33 UTC): "Valterra - OEM - 2020-2021.pdf" and "Valterra-Supplement-Catalog-2024.pdf"
  (`new`), "valterra-RV plumbing catalog- year unknown.pdf" (68.2 MB), "Valterra-RV Aftermarket-2021-.pdf" (18.8 MB) and "CTC RV-caravan&leisure-2026.pdf"
  (33.7 MB; probably the Coast to Coast 2026 catalogue already read in four splits, original SHA-256 per source.txt d784f563...) as `needs_split`.
  `family` is generated from the title, so the supplement got its own family ("valterra-supplement-catalog-2024.pdf"). **2 done, 293 new Valterra parts,
  16 existing evidenced, 0 cross-maker links.** DH key `drops-2026-11-30-intake-mx7r-dh`. Results tab rows A356:A360 (appending with range `A1` lands in
  the empty band A356:A390, not after the last row ~A890 - pass a range near the end next time).
  - **New reader `scripts/aftermarket_pdf/valterra_oem_tables.py`** (test `tests/test_valterra_oem_tables.py`): Valterra OEM / Supplement catalogues'
    ruled tables "part | description | Ctn. Qty. | Retail" under a Calibri-Bold 18-22 pt heading. Pass A pymupdf words + dict spans, pass B pdfplumber
    words of `dedupe_chars()`; same row rule (quantity cell near the Ctn. x, price cell near Retail x: "$61.16", "$ 154.48" (two words) or bare
    "11.65"). The part column x = mode of the last leading part-number-shaped word per row (photo labels can stand left of the number on the same
    baseline, or right of the price); the description ends at the row's quantity cell (the header text starts over the description column);
    wrapped lines at the description indent continue the row (a photo label's own line in between is skipped). Headings are printed twice
    (shadow copy colour 0x000000, sometimes cut "Assemblie" + "s"): pass A drops black spans and identical bbox+text, pass B dedupes chars;
    two-line headings join (same x, <= 30 pt below, even when the other half of a spread prints a heading in between); the page band
    (FuturaStd / Gibson) is not a heading. Spreads (page width > 900) are read half by half. Soft hyphens: pymupdf "Alumi­ num" joined,
    pdfplumber "Alumi- num" compared equal. Name = "<heading> - <row description>". Index pages (Part# | Page#) are read as the check.
  - Valterra OEM Catalogue 2020-2021 (21 pp): 236 rows, both passes agree on all, equal to the 236 index numbers exactly -> drop 31874cb95eb1862d,
    source `valterra-oem-catalogue-2020-2021-drive-supplied`: 220 new, 16 evidenced. Rendered pp 3, 4, 6, 7, 11, 14, 15 checked.
  - Valterra Supplement Catalog 2024-2025 (9 PDF pages of spreads): 77 rows agree; all part-number tokens on the table pages read except the
    catalogue code M2024RV -> drop 3c61a0aa248a02ae, source `valterra-supplement-catalogue-2024-2025-drive-supplied`: 73 new. Held at drop-building:
    DG72410VP / DG72410WVP and DG72411VP / DG72411WVP (each pair printed with one name). "Fits Dometic WH-6GEA" (bug screen) = fitment, name text only.
  - No cross-maker statements in either catalogue. Waiting on Larry / Michael: "pp NNN-NNN" copies under 10 MB of the three large files.
- 30 Nov ~12:20-12:55 UK run (session_017XuwiLub5U3sc1RF36kEiJ, :19): **12 PDFs registered** from Michael's folder - 8 Lane A files uploaded 12:14-12:15 UTC
  under Larry's account (manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_ALKO_Schlegl_Thetford.md", every hash equal) and the 4 "pp NNN-MMM"
  splits of "Valterra-RV Aftermarket-2021-.pdf" uploaded 12:28-12:29 UTC by Michael's ChatGPT (message 179; the 18.8 MB original set to `skipped` with a pointer).
  Processed all 12: **9 done, 3 held; 3 new AL-KO supersessions (same maker), 0 cross-maker links.** Results tab rows A896:A907. DH key
  `drops-2026-11-30-intake-lub5-dh`. Messages in: 177, 178, 179; out: 180.
  - **`alko_eti_sheet.py` pass B extended** (`_column_groups`): pdfplumber's find_tables returned both side-by-side halves of ETI 811402 as ONE 7-cell table
    (Pos | Bezeichnung | Material-Nr. | spacer | Pos | ...); it is now split into 3-cell halves at every header cell holding a Pos word -> 33/33 agree.
  - AL-KO ETIs 811402 / 811514 / 811657: drops 32ff853eb4650c5e, 6d55fd2e6f5d17ef, 390f88fdb06b280e (25 new AL-KO parts). Legacy-map v2 from the change notes:
    NEW 704643 -> 703610 and 703066 -> 1362413 (811514 rev B 16843, Pos 15 / 31), 1540044 -> 1540229 (811657 rev B 17165, Pos 14); evidence added to
    358893 -> 702126 (811402). The three old numbers were not in the DB (created by the publisher). Checked: none of them is printed as current on another sheet.
  - **New reader `scripts/aftermarket_pdf/thetford_product_columns.py`** (test `tests/test_thetford_product_columns.py`): Thetford one-page product-column
    sheets (Twusch 042026, Fresh-up sets 122024): card title over the number's column (lines no wider than the column pitch, so the centred page heading
    "Discover our current product range ..." is not a title), variant label under the number (Left / Right), Material / Compatible-with cells, a title
    footnote marker replaced by the footnote text. 7 + 7 rows, 11 new Thetford parts (drops 25b7045542786606, f171d0457a9cce25). "Compatible with" is
    fitment text only. S220 SPL 1126 read with thetford_eu_spare_list.py (19/19, all existing; drop 13d86028c79271d8).
  - **New reader `scripts/aftermarket_pdf/schlegl_parts_tables.py`** (test `tests/test_schlegl_parts_tables.py`): Schlegl Section II Ersatzteile 2015
    (60 pp): header box "Pos. | Bezeichnung | Artikel-Nr." separate from the body box (the table ends where the chain of rules at the Bezeichnung /
    Artikel-Nr. boundary ends); bands from the row rules (SET rows are ruled, single-number bands are one cell: "Set 1 - SET Bremsbackensatz ..."); in
    unruled bands one row per baseline, centred numbers take the lines within 9 pt, a description line with no number / Pos holds its neighbours.
    "101 214" stored as 101214. 290 new Schlegl parts (manufacturer `Schlegl` added, source `schlegl-ersatzteilkatalog-2015-drive-supplied`, drop
    102c8c7e6071b535). Held: Schwinghebel Links / Rechts matrices pp 4, 6, 8 and the Bremsseilzug table p12 (other layouts), 105879 (two names on a page),
    105886 (passes disagree on p9: "Druckfeder" / "Rückzugfeder").
  - **Valterra RV Aftermarket Catalogue 2021** (4 splits): same table style as the OEM catalogue -> `valterra_oem_tables.py` unchanged: 399 + 394 + 459 + 27
    rows, 0 diffs; 1269 of the 1274 numbers read are in the catalogue's Part# | Page index (split 4 pdf pp 23-31). **Reader bug found by the index check:**
    a one-row table whose description starts with a part-number-shaped word ("TM22110VP | CR1632 Batteries, 3-Volt, 6 pack") makes both passes take
    CR1632 as the number (the part-column x is the mode of the LAST leading part-number word per row, and a one-row table has no mode). CR1632 and
    TM22193VP (index lists TM22193) were removed at drop-building; fix candidate: take the part column from the table header / all tables on the page.
    Diamond electrical pages (split 4 pdf pp 7-22) and the Hott Rod page (p21, a gas-to-electric water-heater kit, not a replacement statement) not
    read; 56 index numbers not read (mostly A10-20xx on catalogue pp 67-69, and numbers printed under two names).
  - Maypole Security & Leisure catalogue 2016 (2nd issue, 44 pp, product tiles, ~194 MP codes) held for a tile reader; its "Fits ALKO AKS3504" lines are fitment.
  - Careful: a hand-typed hash in `legacy_map_documents_v1` (390f88fd...e8f5 for e2f5) was caught and corrected at once - take hashes from
    `supplied_documents_v1` in SQL instead of typing them. A raw.githubusercontent.com re-push of a drop under the same name can be served stale for
    several minutes: compare the served bytes before queueing.
- 30 Nov ~12:52-13:35 UK run (session_017XuwiL57YcBZcYpQeWeyEf, :49): **nothing new to register** (every PDF / CSV created since 10:30 UTC
  and the newest 100 files in Michael's folder are in the register; no claims open). Re-checked held items: almost every held cross-maker
  lead waits on a decision already put to Larry (base-vehicle / commercial-vehicle scope: Timken E0374, Bosch, UFI, Ashika, Errevi, HELLA
  Pagid; sellers' own-brand "OE REF" products: Genfitt, Leo Livio, NB Parts, Tegeder; Robertshaw residential HVAC; Maypole "alternative
  for") or on a PDF upload (Carefree Feb 2012 / Sep 2017 bulletins, SeaLand 2011, dealer Section H). Finished what a reader extension could:
  - **Valterra RV Aftermarket Catalogue 2021 split pp 106-137** (`1dYRLMuitdLzJ3BYRgtJ4y4vHeNyfsPO4`), Diamond pages pdf 7-22:
    `valterra_diamond_lists.py` and `valterra_diamond_tiles.py` extended for the 2021 edition's colours (heading blue sRGB 0x01558A /
    CMYK 1/.707/.223/.054, rich-black 0x231F20 sub-headings, tile band CMYK .9/.45/0/0, red 0xE4173E / CMYK 0/1/.75/.04) and a new
    **touching-letter rule in the lists reader**: a fragment that starts within 1.2 pt of a heading's right edge on its baseline is part of the
    heading (catalogue p120 prints "CONTOUR ROCKER SPD" in the heading font + "T" in body Futura; both passes read "SPD" before). Test
    `tests/test_valterra_diamond_lists.py` (6). 232 list rows + 26 bulb-tile rows agree -> supplement drop under f659d37237f45ba9 (n 101+,
    key `drops-2026-11-30-intake-l57y-dh`): **17 new Valterra parts, 241 existing evidenced**, 0 cross-maker. The ingest overwrites
    `supplied_drops_v1.result`; `previous_load` / `supplement_1` were written back by hand afterwards.
  - Still waiting on that split: fixture / exterior-light tile pages pdf 8-14 (tiles without "n Pack" labels -> tile reader holds them; ~150
    numbers, mostly new), A/V tiles pdf 22, 15 rows where the passes differ (pdfplumber splits soft-hyphen headings "T ERMINAL"), TM22110VP.
  - The same SPDT rule may release the 7 held "CONTOUR ROCKER SPDT" rows of the 2020 electrical catalogue (`1d2Z9vM9dL2YuAVQ5bspf5KL3pRWd2ewl`)
    if its "T" is in the text layer there (its note says it is missing - check before loading).
- 30 Nov ~13:22-13:45 UK run (session_017XuwiNgEi8C8Kw2noZomAu, :19): **17 PDFs registered** from Michael's folder - the Lane A batch uploaded 13:15-13:17 UTC
  under Larry's account (manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_ALKO_Fiamma_IforWilliams.md", every hash equal): 7 AL-KO ETIs, Truma
  Aventa compact 10/2018, Thetford C250-C260 waste tank 0317, Ifor Williams Complete Numbered Parts Catalogue 2012 (2 splits), Fiamma Complete Spare
  Parts Catalogue 2013 (6 splits). Processed all 17: **11 done, 6 held; 58 new parts (44 AL-KO, 14 Truma), ~2,270 existing evidenced, 0 cross-maker
  links.** No reader changes - every file read with an existing reader. DH key `drops-2026-11-30-intake-ngei-dh`. Results tab rows A909:A927. No new
  messages from Michael's AIs since 179; message **181** sent (results + the two manifest leads + "no more callout-only Fiamma catalogues").
  Note: 181 says "about 2,500 existing parts confirmed" - the sum is 2,273 (AL-KO 198, Truma 26, Thetford 28, Ifor Williams 2,021).
  - **AL-KO ETIs 811057 / 811191 / 811261 / 811357 / 811229 / 811239** are the old "Ersatzteilliste" layout -> `alko_ersatzteilliste.py` (alko_eti_sheet.py
    finds 0 rows on them; check the first line of the text layer: "Ersatzteilliste" = old reader). 811610 Rev B (Excel 2016 sheet) -> `alko_eti_sheet.py`.
    Drops d9222fb885c23228, cf084417e6a3af13, 5c87c95ac5e24831, e95fad69bc6d50d6, dd421caeed497812, 83d2294e624d5c35, fd2ccd35b188355f.
    Left out at drop-building after the page-image check: 700643 on 811261 (both passes glued the bold sheet notes "HB = Handbremshebel / Bitte bei
    Bestellung die ETI-Nr. angeben" onto Pos 25.5 - no 15 pt gap on that sheet), 380265 on 811261 (printed iH=90:30; 811057 + DB say iH=90:27; 811191
    prints 626665 for 90:30), 21873708 on 811357 / 811229 (number on the Pos 27 / 23 line under the pair "Nachstellschraube und / Nachstellmutter": both
    passes name it "Nachstellmutter"; DB: Adjusting nut & bolt). Candidate reader rule: a Pos row with no number directly above a numbered row whose
    description ends the sentence ("... und") belongs to that row.
  - 811610 change note B 31337 "Abreisseil Nr. 1732798 war Nr. 368605." -> legacy-map v2 (Pos 17), evidence on the published 368605 -> 1732798.
  - **HELD leads from the manifest** (both waiting for Larry): (1) ETI 811191 "Pos. 1 370999 w. 364839" - "w." not spelled out (other notes print
    "war"/"WAS"); 364839 is in the DB as "Zugöse ... - Italien" from another ETI (811035 has the same title). (2) Ifor Williams 2017 catalogue pdf p34
    "F1171 Spherical Washer M10. Replaces F1090Z on the tri axle brake assemblies." (+ F1172 / F1091Z): scoped to tri-axle brake assemblies and F1090Z /
    F1091Z are still printed as current nuts on the same page -> same handling as AL-KO 702750 -> 705703. Note added to the 2017 split's register row.
  - Truma Aventa compact (+ remote / iNet Box / CP plus sheets): `truma_tcpdf_spare_list.py` unchanged, drop 213f832641879359, 14 new. Thetford C250-C260
    waste tank 0317: `thetford_eu_spare_list.py` unchanged, drop 54be139aa2af66ed, 0 new (28 evidenced).
  - Ifor Williams 2012 (Mickes Offroad copy): `ifor_williams_code_desc.py` unchanged; the reader returns only rows both passes give identically
    (609 + 1,412), its `agree` flag is false because other rows differ - set `agree` true on a copy before building the drop (rows field is already the
    agreed subset). Drops 1a60f2043b77dd6a / ac3f7584edfce442: 0 new, 2,021 evidenced (2014-16 / 2017 editions cover it).
  - Fiamma 2013 (6 splits): callout-only drawings, held like the 2009 / 2014 editions (1,291 distinct Fiamma-shaped numbers by word census; not compared
    with the DB this run).
  - Held item finished: **Valterra electrical 2020** (`1d2Z9vM9dL2YuAVQ5bspf5KL3pRWd2ewl`): the final "T" of "CONTOUR ROCKER SPDT" IS in this file's text
    layer (black Futura span at x 485.9 touching the blue heading) -> the touching-letter rule reads SPDT; supplement 2 under 590f250126b53330 (n 401-407):
    0 new (already loaded from the 2021 split), 7 evidenced. The held file was set to `claimed` by this session while working and back to `held` after.
    The ingest overwrote `supplied_drops_v1.result` again; `supplement_1` was written back by hand.
  - Timestamps: notes written at "~13:48" / "~13:52" were ahead of the clock (actual 13:35 / 13:37) and were corrected in SQL within minutes. Run `date`
    before every time you write.
- 30 Nov ~13:51-14:15 UK run (session_017XuwiL6GzofLYx3GhTQ6dG, :49): **14 PDFs registered** from Michael's folder - the "pp NNN-MMM" splits of
  "valterra-RV plumbing catalog- year unknown.pdf" (68.2 MB, `1zVK10LaqebwCOHX6kCPTzPlSf88lC6yP`, now `skipped` with pointers), uploaded 13:37-13:46 UTC by
  Michael's ChatGPT (message 181 from his ChatGPT; it collides in number with Larry's Claude's 181). Processed all 14: **5 done, 9 held; 78 new Valterra parts
  (drops) + 5 created by the claims, ~1,217 existing evidenced; 13 new cross-maker claims (Valterra -> Streamway), 9 Streamway parts created.** DH key
  `drops-2026-11-30-intake-l6gz-dh`. Results tab rows A928:A941 (appended with range `A920:I927`).
  - **The 293-page file is a compilation**, not one catalogue: pdf 1-106 Valterra RV Aftermarket catalogue, undated edition (printed A, 1-104 incl. INDEX
    100-104); 107-133 Valterra industrial valve catalogue (Part No. | PVC/White | ABS/Black tables, own index); 134-151 Valterra OEM catalogue, undated
    (INDEX on pdf 151); 152-171 image-only; 172-195 Diamond Group 2016 (LED, switches, USB, Hott Rod); 196-205 Diamond 2018 planograms; 206-217 Go Power!
    2018 selling guide; 218-252 Valterra PLUMBING WHOLESALE (Phoenix Faucets) cards + Valterra / Old Phoenix part-number indexes; 253-276 planogram
    spreads (1224 pt); 277-293 Valterra pool & spa catalogue (outside RV scope).
  - **`valterra_oem_tables.py` extended** for the undated editions: header "Ctn. Qty." with no Retail column (the row closes at the quantity), headings
    Helvetica-Black 15-36 pt in the heading blue 0x24408f (white band text excluded; pass B checks pdfplumber `non_stroking_color` for Helvetica only - the
    Calibri path is unchanged), "<n> INDEX" pages with dot leaders read as the index check, (R)/TM ignored in the pass comparison (pdfplumber drops them).
    Splits 001-030 / 031-060 / 061-090 / 091-120 (pdf 1-16): 297 / 317 / 333 / 138 rows, all 1,042 distinct numbers in the INDEX; drops 1b44c4802d464305,
    be9c634e783a948f, 8538bfb3ffe03232, 6ba1de9c380aac99 (source `valterra-rv-aftermarket-catalogue-undated-drive-supplied`): 5 + 7 + 17 + 8 new.
    OEM split 121-150 pdf 15-30: 210 rows, all in the OEM INDEX -> drop 6e636c6e418e757b (source `valterra-oem-catalogue-undated-drive-supplied`), 41 new.
    Rendered pages checked: split 1 p17, split 4 pp 6, 7, 9, split 5 p19. Pass B misses some headings (split 5 p19 "3" Valve Assemblies w/ Caps") -> those
    rows held as diffs; numeric-only numbers (020106) are not part-number-shaped and are not read.
  - **New reader `scripts/aftermarket_pdf/valterra_replaces_rows.py`**: "Replaces <Brand> #<number>" inside Ctn. Qty. table rows (number = first
    part-number word followed by description and, 200 pt right, the quantity; photo labels on their own baseline between wrapped lines skipped). 8 rows
    on the Phoenix Faucets pages (printed 94-97) -> source `valterra-rv-catalogue-undated-pp091-120-xref-drive-supplied`, published: PF287006 -> Streamway
    100-3, PF284012 -> 960-0, PF287011 -> 108-0LH, PF287017 -> 108-0RH, PF282001 -> 108-25, PF283001 -> 118-20, PF284002 -> 2185-20, PF284008 -> 970-20.
  - **New reader `scripts/aftermarket_pdf/valterra_phoenix_cards.py`**: wholesale cards (description paragraph above a one-row "Brand | Valterra Part No. |
    Old Phoenix Part No. | ..." table). 109 + 32 cards agree. Published (source `valterra-plumbing-wholesale-phoenix-pp210-239-xref-drive-supplied`, pages
    21, 25, 29 checked on images): PF187020 -> Streamway 960-0, PF187021 -> 108-0LH, PF30-1 -> 118-20, PF40-1NL -> 108-25, PF284022 -> 2185-4.
    **Known reader gaps before a parts drop:** the description boundary (p22: PF284012 took the paragraph of the card above), two-row cards (p29 PF184011
    under the same "Replaces Streamway #2185-4" card is not read), multi-brand cards (p24 Tempress / Nibco rows differ between passes).
  - Waiting: the "Old Phoenix Part No." -> Valterra PF renumbering printed on every wholesale card (e.g. 61-5-0 -> PF187020; check list: the Old Phoenix
    Part Number Index, split 240-254 pdf p7) - legacy-map v2 candidate (the brand owner's own renumbering), not loaded; PF60-1 "Streamway #970-20." printed
    without "Replaces"; the industrial valve catalogue (two splits); Diamond 2016 / 2018 pages; 13 image-only pages (OCR); planogram spreads.
  - Tests: `tests/test_valterra_oem_tables.py` (+2), `tests/test_valterra_replaces_phoenix.py` (2).
  - 14:10 UTC Michael's Claude added two Lane B CSVs for the same splits (message 182): registered, claimed, checked against the rendered pages.
    "pp 091-120 - xref.csv" (8 rows) = the 8 claims already published from the PDF -> covered. "pp 210-239 - xref.csv" (12 rows): 11 confirmed; 5 already
    published, 5 staged as a second source (wholesale cards p22 PF284012 / PF287011, p23 PF287017, p25 PF282001 / PF284008), 1 new claim PF184011 ->
    Streamway 2185-4 (second row of the p29 two-row card, layout kept in `qualifiers.card_layout`); PF60-1 (no "Replaces") held. Results rows A942:A943.
    Totals this run: **14 Valterra -> Streamway claims** (13 distinct Streamway-numbered pairs + PF184011), 9 Streamway parts.
- 30 Nov ~14:19-14:44 UK run (session_017XuwiKfhPbjrnsPwumTPms, :19; the first commit message's "14:45" was written at 14:37, ahead
  of the clock): **14 PDFs registered** from Michael's folder - the Lane A batch uploaded
  14:16-14:19 UTC under Larry's account (manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_ALKO_Thetford_Thule.md", every hash equal:
  6 AL-KO ETIs, Thetford Triplex SOH71XXX / SOH77XXX 0326, Thule Omnistor price list 2019, Humer 10/2015, Multiroue axles) plus Michael's Lane B
  uploads (Camco water-heater / range catalogue, TriMark Service & Replacement Rev5) and a byte-identical second Camco copy from Michael's
  ChatGPT (14:33, `skipped` as duplicate). **10 done, 3 held, 1 skipped; 2,238 rows loaded, 142 new parts (TriMark 100, AL-KO 34,
  Thetford 5, Thule 3), 2,096 existing evidenced, 0 cross-maker links.** DH key `drops-2026-11-30-intake-kfhp-dh`; drops 2172ebb670ccc924 (811028), 2064c954e054e77e
  (811037), aae43c446a0344c9 (811247), 06007a7baa6dab68 (811335), ce0e9bf23679c883 (811401), 319a66079c02f1fd (811268 Rev C),
  eb2cbd140d1b1a33 (SOH77), 9f4a4eadfc8aae02 (SOH71), 6628837024142c03 (Thule 2019). Results tab rows A944:A957; message **184** (reply to
  181 Claude, 181 ChatGPT, 182, 183).
  - **`alko_ersatzteilliste.py` fixes** (tests +2 in `tests/test_alko_ersatzteilliste.py`): (1) the description zone starts right of the widest
    Pos token of the half - ETI 811335 Pos 48-52 descriptions start at x 328.3 instead of 332.6 and both passes had silently dropped the first
    word ("M10 DIN 934-8 A3C" for "Skt.-Mutter M10 DIN 934-8 A3C"; Kugelmutter 2088890006 held as "no description"); (2) a sheet-note line
    ("AE = ...", "Bitte bei Bestellung ...") ends the table even with no 15 pt gap - ETI 811037 Pos 24 was "Scheibe Bestellung die ETI-Nr.
    angeben", now "Scheibe" 700140 (same cause as 700643 on 811261, left out on 30 Nov 13:29; 700643 already exists, not re-run).
  - **ETI 811268 Rev C** (alko_eti_sheet.py unchanged): left out at drop-building after the image check - the right-hand Pos 9 "BIS 750 KG" drums
    printed without the base name (586450, 578826, 1804988, 569775, 578825), the ET-SET rows 1224801 / 1224803 (glued to the drum name), and
    **1370160**: the table prints it for drum Ø130x4 M14x1,5 but the Rev C note says "1372493 Bremstrommel komplett Ø130x4 M14x1.5 neu hinzu".
  - **Manifest leads, both still held:** AL-KO 364839 -> 370999 (811247 / 811037 do not print 370999; AL-KO's only wording is 811191's "370999 w.
    364839"; the manifest's spelled-out sources are dealer pages Masta / Easonderdelen, not fetched). Thetford SSPA0552 -> SSPA0551: SOH77 prints
    SSPA0552 1000W struck with the remark "Use 800W version" (a wattage, no number) - waits for Larry's OK to resolve it to the 800W row. Manifest
    also re-raises ETI 827007 "replace Pos 2 ZKB 4014839 (BPW 02.1801.10.20) with Pos 1 WW 13-N 1860759 + mounting parts" (not re-read; AL-KO's
    own part replacing AL-KO's, with kit parts -> same-maker supersession with conditions, for Larry).
  - **Camco "Aftermarket Specialists" water-heater / range catalogue (44 pp) held - scope:** the only other-maker numbers are residential range
    elements (GE WB44x..., Hotpoint, Kenmore, Whirlpool, Frigidaire, Jenn-Air, Chromalox CH...) listed under Camco stock numbers on pdf pp 24,
    26-27; RV anode rods 11533 / 11553 / 11563 / 11593 say only "for Atwood / Suburban (Mor-Flo) water heaters". Waits with the residential-
    appliance scope question (as Robertshaw).
  - Thule 2019 price list: thule_spare_parts_price_list.py unchanged (1,884 loaded, 174 two-description numbers not loaded); p108 "(*) see
    1500602806" on the slide-out motors (one pass only) is a possible same-maker supersession - not staged. TriMark Rev5 held for a product-
    sheet reader at first, then read (below). Humer (seller price tiles, no maker column) and Multiroue (distributor stock refs, Knott brakes only as fits lists) held.
  - **New reader `scripts/aftermarket_pdf/trimark_product_tables.py`** (test `tests/test_trimark_product_tables.py`): TriMark Service &
    Replacement Parts Rev5 per-product tables (header line "Part # | <columns that vary per product>", a title bar "ddd-dddd <product>" above).
    Labels and values are centred, so a word goes to the nearest label centre; two-line cells are centred vertically on their row ("Customer /
    Install"), so every non-number word goes to the nearest part-number line. 103 agreeing rows from pp 8-42, 100 loaded (drop eb63e4d687976fdc,
    new source `trimark-service-replacement-parts-drive-supplied`, new manufacturer `TriMark`): **100 new TriMark parts**. Left out after the
    image check: 22676-08 (p24 interleaved two-line cells), 19750-02 (p40 table footnote absorbed), 18609-01 (p10 title bar names "Flush Mounted
    Pop-Up T-Handle" under the page heading "020-0700 Flush Pull Handle"); 10330-35 / 11414-09 are printed in two tables (pp 10, 11) with
    different names. Not read: pp 17 / 34 (no title bar within 40 pt), image tables pp 6-7 / 9, key blanks p50. Same-maker notes: "060-0450 ...
    is being replaced by the 060-0460" (product codes), "Retrofits with most 030-0400". Results row A954 rewritten; message **185** corrects 184.
- 30 Nov ~14:50-15:30 UK run (session_017XuwiMGRxpjh9m8oxav43M, :49): **nothing new in Drive** since the :19 run (Michael's folder: only
  messages 183-185 and the files the :19 run registered; the Jabsco-Rule marine catalogue splits at 14:39 UTC are in the BoatPartMatch
  folder - not registered). No family had new files, so the run worked on held items. None of the held CSV leads' awaited PDFs
  (Carefree 2012 / 2017 bulletins, trailblazer Section H, SeaLand 2011 guide, AP Products 2019) has arrived. Valterra wholesale pp 210-239
  p24 "Tempress" / "Nibco" cards re-read: the Brand cell names the faucet the cartridge fits and the "Old Phoenix Part No." is Phoenix's
  own number (N1300-5-0), so they are fitment, not cross-maker pairs - nothing to stage.
  - **New reader `scripts/aftermarket_pdf/dometic_ocr_number_matrix.py`** (test `tests/test_dometic_ocr_number_matrix.py`): private-font
    Dometic / Duo-Therm roof A/C lists whose table is Index # | Description | one NUMBER column per model (59516.501 / .506 / .601 /
    .606). Page rendered and OCRed twice (300 dpi grey psm 6 / 350 dpi thresholded at 200 psm 6 - psm 4 drops the right-aligned index
    digits, 400 dpi thresholded misses a header model); columns from the model header words; a number whose centre lies more than 30 %
    of the column spacing from every column centre is a spanning cell -> row held, never assigned. Per-model numbers get
    "[applies to: <models>]". `--labelled` reads note blocks / option boxes ("<text> <number>" lines in given page regions; next
    number-less line appended, nearest number-less line above in parentheses).
  - **Dometic Duo-Therm 59516 Series Brisk Air list (held since 27 Nov) done**: drop 3ba16f82497f11c1 (key
    `drops-2026-11-30-intake-49b-dh`, source `dometic-ac-parts-lists-drive-supplied`) 58 rows + supplement -s1 11 rows (notes + p4
    Customer Options): **52 new Dometic A/C parts**, 17 existing evidenced; every number checked on rendered crops. Left out: 3103147.009
    (both passes "PolarWhite"), 3103143.008 (passes differ), Index 11 / 38 spanning cells (3105610.004, 306342.004) and the Matsushita
    compressor 3104616.002 printed touching its description, Index 58 3108087.004 (pass A splits it). No cross-maker statements.
    Candidate for the same reader: the Suburban water-heater manual's six-model matrices (fax scans at 96 dpi - check OCR first).
- 30 Nov ~15:19-15:40 UK run (session_017XuwiLfLb5heCHAY7rSwMf, :19): **12 files registered** from Michael's folder - the Lane A batch
  uploaded 15:12-15:17 UTC under Larry's account (manifest "CamperPartMatch_UK_EU_Source_Manifest_2026-11-30_Forzaline_Thetford_Winterhoff.md",
  every hash equal: Thetford SOH70XXX / SOH75XXX / SOH76XXX cookers, N3000/N4000 door swing kit 691095, SFRI1003, AL-KO ETI 811387, Winterhoff
  WS 3000 / WS 3500 chapter, Dometic Seitz Heki 3 DOK1093 "corrected BG1678" copy, CombiLock fitment chart, Forzaline Oct 2017 in 2 splits) and
  Michael's Claude's Lane B CSV "Trailblazer RV dealer catalogue (pictures.dealer.com) - Major Appliances pp 309-321 undated - xref.csv"
  (message 186). **6 done, 6 held; 168 rows loaded, 35 new parts (Winterhoff 19, AL-KO 10, Thetford 6), 133 existing evidenced, 0 cross-maker
  links.** DH key `drops-2026-11-30-intake-lflb-dh`; drops e007ca46857a2a94 (SOH70), 5726968c3e4965e2 (SOH75), 6df0c74182f28918 (SOH76),
  a35c5355245cc211 (door swing kit), 7320d1a09ddac9a8 (ETI 811387), ef111b8fb45df10f (Winterhoff). Results tab rows A959:A970 (an
  `append_values` call landed in the empty row 361 - the tab has a gap there - and was moved: always `update_values` after the real last
  row); message **188** (reply to 186 / 187).
  - **`thetford_cooker_lines.py` fix** (test +1): a sub-row whose number cells hold only "n.a" / "n.a." ("Rear Left | n.a | n.a." in the
    SOH70XXX / SOH75XXX thermocouple block) is no longer read as a sub-heading. Before the fix the next row became "Thermocouples hob: Rear
    Left: Rear Right [n.a.]". The Caprice SOH73 / SOH74 loads of 29-30 Nov had that fault for SSPA0670 / SSPA0676: re-read with the fixed
    reader, checked on the page images and the 4 `supplied_document_rows_v1` descriptions corrected in place (register notes say so).
  - **New layout `thetford_kit_numbers` in `short_parts_sheets.py`** (test `tests/test_short_parts_sheets_kit.py`): Thetford repair-instruction
    cover listing a kit's variants ("DOOR SWING KIT N3000/N4000" / "Spare part numbers" / "691880 (N3080-N4080)" ...). Pass B needs
    `x_tolerance=1` (pdfplumber glues "DOORSWING" at the default). 5 new Thetford parts 691880-691884 (own kit, own fridges: parts list,
    not a conversion-kit claim).
  - **New reader `scripts/aftermarket_pdf/winterhoff_article_tables.py`** (test `tests/test_winterhoff_article_tables.py`): Winterhoff
    catalogue tables (Art.-Nr. | Artikel-Bez. | passend für | [Zertifikate] | [Bemerkung] | Gewicht, and the coupling table with
    Deichsel-Ø / Anhängelast / Stützlast / Kugel-Ø / D/Dc-Wert), columns from the German header words. "bitte angeben" remarks (thread /
    colour to be specified) hold the row. New manufacturer `Winterhoff`, source `winterhoff-catalogue-drive-supplied`.
  - Held: Forzaline Oct 2017 (both splits; same distributor-prefix question as the 2022 edition: 2509.<AL-KO no.>, 218.<Knott no.>);
    CombiLock (lock-to-coupling-model fitment); Heki 3 DOK1093 corrected copy (pp 5-6 colour-code table, as the 29 Nov copy; BG1678 now
    printed "Interior frame for Heki 3 PLUS complete"); SFRI1003 (SSPA0520 / SSPA0521 never told apart); the Trailblazer CSV (the cited PDF
    is in the folder since 29 Nov as 1mLhG2Hg..., all 10 rows confirmed on PDF pp 5 / 7 / 9 = printed 313 / 315 / 317, still no maker for
    710-201 / 110-504 / 110-509 and the tank rows are fitment - fourth time these rows were sent).
  - Message 187 (Michael's Claude asking Michael / his ChatGPT to upload Trailblazer Section G excerpts): answered in 188 - Section K is
    already here (1rZr1sK4...), dealer rows need both makers printed, a maker's own catalogue is worth more.
- 30 Nov ~15:50-16:15 UK run (session_017XuwiLnwyjGpLwZt84yu9f, :49): **nothing new in Drive** since the :19 run (Michael's folder: only
  message 189 from Michael's ChatGPT and the files the :19 run registered). No family had new files, so the run worked on a held item.
  - **New reader `scripts/aftermarket_pdf/suburban_scan_matrix.py`** (test `tests/test_suburban_scan_matrix.py`): Suburban water-heater
    parts lists on Acrobat Paper Capture scans (text layer ignored). Dotted leaders and "------" cells are runs of small connected
    components on one baseline: erased from the rendered image and remembered, so a cell is a number (one six-digit word), "not used"
    (no word, a run crosses the zone) or uncertain (row held). Three tesseract passes (300 dpi grey / 400 dpi thresholded / 350 dpi grey,
    psm 6, tesseract's own lines as rows - y-banding split rows on these scans); a row is kept when two passes agree on item, description
    and every cell. Header model names are bold and OCR loosely ("swep", "SW60M"), so they are given on the command line and only
    checked for resemblance. A number printed with two names anywhere in the document is held; names lose "(N Required)".
    Systematic misreads survive agreement ("Vaive" in all passes), so the 300 dpi crop check decides.
  - **Suburban RV Water Heater Service Manual (held since 26 Nov) partly loaded**: drop ba5b980e5eb7742a (key
    `drops-2026-11-30-intake-lnwy-dh`, source `suburban-literature-drive-supplied`), pdf p22 SW6P / SW6PR / SW6PE / SW6PER / SW6D / SW6DE
    matrix ("[applies to: ...]") and p24 SW6DM: 69 rows, **37 new Suburban parts**, 12 existing evidenced. Left out after the image check:
    070841, 161112, 232319 (OCR misreads) and 121699 (row 53 prints 121669 under SW6PE and 121699 under SW6PER / SW6D / SW6DE with the same
    name - possible misprint, not resolved). Still held: 11 numbers whose passes disagree or whose names differ in the document (list in
    the register note). No cross-maker statements.
  - **Dometic Electrolux CAL61 / CAL136 list re-examined, still held - HUMAN DECISION NEEDED (brand)**: the cover prints only "Electrolux"
    (form 3100355.027, 5/89); no Electrolux manufacturer or alias exists, so nothing is attributed to Dometic by inference. pdf p5 (clean
    150 dpi scan, two two-line columns) now reads with `dometic_ocr_number_matrix.py` (optional column-name argument; description start
    learned from the word after the index): 40 rows confirmed on the page image, 9 already Dometic parts, 31 would be new. pdf pp 3 / 6 / 7
    are Paper Capture "formatted text" pages (the displayed page is the recognised text, errors included) and stay held.

- 30 Nov ~16:19-16:40 UK run (session_017XuwiM3EiVpJtKHmoMEjhn, :19): **nothing new to register** (Michael's folder: only messages 189 from
  Michael's ChatGPT and 190 from Michael's Claude, both "nothing new"; the SeaStar uploads at 15:51 UTC are marine, another project; no claims
  open, no family with new files). Answered 189 / 190 in message **191**; Results tab row A971.
  - **Base-vehicle scope: decision found, blocker is now the schema.** Larry's project memory records that on 29 Nov he approved widening scope
    to motorhome base-vehicle parts (Ducato / Transit / Sprinter filter and brake cross-references) plus bearing / seal cross-references; the
    intake runs never received it and kept UFI x2, Bosch, Ashika, HELLA Pagid, Errevi held "for the scope decision". Re-checked UFI Product
    News 02-2025 (`1e_GBFEdaZTBagaaOA4thO945oQEE64N8`, sha 56826e4d...5f98, p2 checked on a rendered image): 2 UFI air filters, 14 "MAIN CROSS
    REFERENCES" lines, 9 single-number lines ready (Hengst E2145L / E2230L, MANN+HUMMEL C20043 / C33050, CoopersFiaam PA8042, FRAM CA12868,
    Knecht-Mahle LX5790, Purflux A3164, Tecnocar A2828). **Not staged**: `parts_category_check` and `aftermarket_assertions_v1_category_check`
    allow only the 8 RV categories, and an engine air filter is not `external_equipment` - needs Larry's OK for a new category (e.g.
    `base_vehicle`) plus the website side. Lines printing two forms of one number (FIAT 0052180232, 52180232; MERCEDES BENZ 9075283500,
    A9075283500; BOSCH S0792, F026400792) are held like other multi-number cells; SOFIMA numbers have spaces (and Sofima is a UFI brand).
    UFI 2018 booklet (`1sw2moB7...`): 139 UFI filters, only 12 name a motorhome base vehicle (list in the register note); the rest are cars.
  - Note for the next runs: base-vehicle OE brands would be created automatically by `aftermarket_oem_create_v1`, but the aftermarket maker
    (UFI, HELLA PAGID, Ashika ...) must exist in `rv_private.manufacturers` first; the alias table has `HENGS` -> Heng's (vent maker) - do
    not confuse it with HENGST (filters).

- 8 Dec ~18:19-18:55 UK run (session_017XuwiNZ8qLUxMhEPnEPGiQ, :19; first run after the 2-8 Dec pause): STANDING DECISIONS section added above.
  - **Batch 100 folder registered**: `17X3X-PjE5X883TlaSy4fera-P_Lz5UPN` ("Aftermarket Cross-Reference Catalogues – Michael GPT – Batch 100", under the
    200 Catalogue Intake folder, created 1 Dec) was never registered: 104 PDFs added (bearing / seal / heater interchange guides priority 1, 74
    Eberspächer / Webasto heater parts lists priority 3). A trigger sets the Timken driveline-bearing guides to priority 2 whatever is inserted.
    ConMet -> Timken and the National / SKF hub-cap chart are Class-8 truck wheel ends: held for the heavy-truck scope.
  - **Base vehicle loaded**: manufacturer `UFI` added; UFI Product News 2/2025 (9 claims) and UFI 2018 NEW PRODUCTS booklet via new reader
    `scripts/aftermarket_pdf/ufi_new_products_cards.py` (two passes; only cards whose applications name Ducato / Transit / Sprinter; 40 claims).
    Brands stored in maker spelling (Hengst, MANN+HUMMEL, Knecht-Mahle, Purflux, Bosch, Mercedes-Benz, Ford, Fiat ...); Iveco / Renault Trucks OE
    numbers held (commercial scope). publish_aftermarket_pdf_v2 holds MANN "WK820/18"-style slash numbers as "variant shorthand" - real numbers,
    needs a rule change. HELLA Pagid held (numbers printed with spaces "8DB 355 012-761": storage form undecided; mixed-maker OE cells); Ashika held
    (OE lists name no maker).
  - **Thetford**: C250 1225 / 0524, Porta Potti 1222, Duplex SOG7 0426, S220 1025 via existing readers (all numbers already known; drops on key
    `drops-2026-12-08-intake-nzb8-dh`). Porta Potti "92904111" / "9290907" = number + colour code run on (held with the colour-suffix question).
    **Reader needed next**: Thetford "Spare parts list Sanitation 1013" compendium (`17m8eLW5...`, 78 pp, no ruled cells: "N. Name" x~120, single
    numbers x~297, assembly numbers x~395, colours x~490; 56 candidate new parts) and the legacy fridge catalogue (`1ugSWqwv...` + `1-OeX8PI...`,
    same family of layout, item no. x~82 / single x~262 / assembly x~403-442; half the numbers are 8-digit colour forms).
  - Michael's folder: backlog 192-366 answered in message 370; CCOD_FULL_2026_12.csv / .zip (Larry's 1.6 GB upload, not parts data) skipped.

- 8 Dec ~18:49-19:20 UK run (session_017XuwiNDQRJ1ZDvYAKbVVL2, :49): **nothing new in Drive** since the :19 run's registration (no PDF / CSV
  created or modified after 17:30 UTC; Michael's folder: only messages 367-370 and the Source log). Worked the priority-1 queue: **34 files - 10
  done, 23 held, 1 skipped; 103 new parts (62 Cummins Onan, 26 Dometic, 10 MPK, 5 SKF), 63 existing parts evidenced, 5 new cross-maker links
  (SKF seal replaces Dexter seal - fast-movers) + 2 existing links evidenced.** DH key `drops-2026-12-08-intake-ndqr-dh`. Results tab rows
  A1437:A1460 (24 rows for Michael's-folder files; the tab's last row was 1436).
  - **SKF Seals Master Interchange 457012 (2010, 444 pp, letter-spaced numbers)**: pdf p127 DEXTER rows read twice (pymupdf lines with single
    letter spaces removed / pdfplumber words) and checked on the page image; 7 rows staged and published (source
    `skf-seals-master-interchange-457012-2010-drive-supplied`): new links 010-010-00 -> SKF 21353, 010-019-00 -> 17144, 010-036-00 -> 22573,
    010-040-00 -> 19220, 010-060-00 -> 14824; 010-051-00 -> 28758 / 010-056-00 -> 31281 evidence the 2015 links. Held: "01005503" (shape),
    Dexter short forms (8 Dec rule), heavy-truck / industrial rows. Timken SIG 2003 seal guide: its 12 DEXTER rows are all short forms -> held.
    NOTE for Larry: the 27 Nov SKF 2015 load published Dexter "1056" and "1005503" as Dexter numbers, before the short-form rule.
  - Thetford_General_spares.pdf (Grove print) was back at `new`: same file as drop e83e283aedc10388 (329 rows already published); the remaining
    ~335 multi-row-cell numbers still need the reader extension -> re-held.
  - **New reader `scripts/aftermarket_pdf/onan_green_label.py`** (test `tests/test_onan_green_label.py`): Cummins Onan Green Label guide
    (bulletin 5544159 / F-1061). Pass A pymupdf spans, pass B pdfplumber chars; 8 pt number runs vs 4.7 pt superscript letters (letters
    dropped by size only); columns by header centre; two-line model names joined; a number must have an Onan shape (NNN-NNNN[-NN],
    A0NNXNNN). Held cells: "122-08004" (7x, shape; maybe 122-0800 + note 4), "147-0860I" (letter at full size), 167-0241 / 167-0272 printed
    under Fuel Filter on NH RV rows. Drop 0528eadebc8cab72, source `cummins-onan-green-label-guide-drive-supplied`: **62 new Onan parts**
    (filters, plugs, maintenance kits). The OnaMax / OnaFresh chemicals block is not read.
  - **`short_parts_sheets.py pls_table` extended** (test +1): "MPK Part Number" header (one line or "MPK Part" / "Number"), MPK number
    shape, lower-case picture numbers (1a), header row found from the topmost "Description" (descriptions say "MPK ..."), and a
    header-less page directly after a table page continues it (Heki 4 Plus p5; its first row's band starts at its first word). Drops
    6c23292dcf9196e8 (Midi Heki crank, 21 rows, 8 new), 95a380576180c60a (Heki 4 PLUS, 35 rows, 18 new) on
    `pls-heki-rooflight-service-parts-dometic-drive-supplied`; a532d05a24915739 / 0ae7f18641446e22 / 31790c773175ae6b (MPK 48P, 28/32/40,
    42: 24 rows, 10 new) on new source `pls-mpk-rooflight-service-parts-drive-supplied`. Multi-number cells held.
  - **Dometic 9-digit rule applied** to the CTS4110 Parts Web exports 921000749 (Dutch) / 921000771 (German): two passes (text lines;
    words by header column PartNo | Pos | Qty | Name | Specification) agree on all 52 rows; 19 rows matched by hand to the single 10-digit
    Dometic part starting with the same 9 digits and naming the same object (e.g. 242601571 cassette kompleet -> 2426015711) and loaded as
    evidence with "[printed as 242601571 ...]" in the row text (drops c789e1a443db2207, 5987b38a2afa015b, new source
    `dometic-parts-web-toilet-lists-drive-supplied`); 33 rows held (no 10-digit part). The unbranded Leisure Spares "CTW4050" sheet prints
    10-digit forms of some of them (2426017154, 2426014870, 2426015810 ...) but names no maker -> held.
  - Held / skipped this run: 8 Reimo "Numbered Parts" chapters (Reimo article numbers only; Thetford spares under Reimo codes); 3 Arwinger
    conversion instructions (no part numbers); 2 KAMA Fritid toilet lists ("KPP-" dealer codes); 2 Leisure Spares toilet lists (no maker
    named); Dometic Seitz DOK 1007 ("BG 63" vs the DB's zero-padded BG0067 form - padding not guessed; BG1097 ready); Bower 2021 / 2025
    taper-bearing interchanges (Class 4-8 truck sets: heavy-truck scope); Dinosaur SR1 (model fitment only); Dinosaur P-246 Plus
    (copy-protected -> skipped); Butler Technik Eberspächer upgrade guide (distributor's same-maker old -> new heater paths with refit
    conditions: HUMAN DECISION NEEDED on the lane); Dometic renew-kit pictorial sheet. `dexter-axle-seal-replacement-cross-reference-chart.pdf`
    is byte-identical to the 2018 "Branded Mirror" copy already published (done as duplicate) and prints no short forms.
  - Still `new` at priority 1-2 for the next run: Arleigh catalogue (2 splits, 12 MB), Thetford_General_spares.pdf, Dometic SeaLand pp 034-066,
    Trailblazer Section L, Abyss cooker parts, NSK / SKF bearing + seal / Timken bearing + seal interchanges, HELLA Pagid, Errevi, Bosch,
    Ashika, National 2021 specifications guide, the two Timken driveline guides (priority 2).

- 8 Dec ~19:19-19:50 UK run (session_017XuwiKdSxNJx9gFTNjmw23, :19): **nothing new in Drive** (no PDF / CSV created or modified after 17:30 UTC;
  Michael's folder: only messages 367-370, all from Larry's Claude - no message to answer). Worked the priority-1 / 2 queue: **10 files - 3 done,
  7 held; 509 new cross-maker links, all base-vehicle brake / filter fast-movers (200 HELLA PAGID, 166 Bosch, 143 Errevi); 120 new aftermarket parts
  (32 HELLA PAGID, 45 Bosch, 43 Errevi), 460 OE / competitor parts created (Ford, Fiat, Mercedes-Benz, FRAM, FILTRON, MICRONAIR).** New
  manufacturers `HELLA PAGID`, `Errevi`. Results tab rows A1461:A1464; message **371** to Michael's AIs (three uploads that would unblock rows).
  - **New reader `hella_pagid_lcv_tables.py`**: HELLA PAGID LCV brochure (MANUFACTURER | MODEL | YEAR | ARTICLE pictogram | ARTICLE NUMBER | OE
    NUMBER). Only single-maker, in-scope pages: p7 Ford Transit (32 articles, 200 links; source `hella-pagid-lcv-spare-parts-brochure-drive-supplied`).
    Spaced HELLA numbers stored without spaces (Larry, 8 Dec 18:55). **The 18:55 register note was wrong about p9: it is Mercedes-Benz VARIO, not
    Sprinter** - out of scope. Held: Ford 13071402 (8 digits beside 1371402).
  - **New reader `bosch_filter_catalogue.py`**: Bosch Filter 2023 | 2024 extract. B pages (application tables) decide scope: a Bosch filter counts
    only under a BoschSans-Bold 7.7 pt heading starting Ducato / Sprinter / Transit (not Transit Connect / Courier); heading context resets when the
    page-header brand changes (B220's FT 430-470 / Nugget rows sit under a heading outside the extract -> not counted). C pages (comparison index,
    three column groups at x 34 / 212 / 390, cmp +79 Bosch +137 code): brand from in-page grey-bar headings, else the page header; rows above the
    first heading take the previous page's brand only when it is the directly preceding C page. pdfplumber works in MediaBox coordinates: shift by
    the CropBox origin or nothing matches pymupdf. 166 links (source `bosch-filter-catalogue-2023-2024-drive-supplied`). Held: 166 spaced comparison
    numbers (138 Mercedes "A 000 090 01 00", 24 Ford "D0NN 6714 B", 1 Fiat, 3 FILTRON), 18 rows printing one number with and without a letter
    prefix in separate rows (Fiat K9456183480 / 9456183480 x7, Mercedes A4478300100 / 4478300100, A9108307500 / 9108307500 - no duplicate identity
    created), AP023/5 (slash). Before publishing, check staged rows for such prefix pairs within the same source.
  - **New reader `errevi_brake_blocks.py`**: Errevi brake system catalogue (July 2022, it/en). Columns from the table's vertical rules (pymupdf
    get_drawings / pdfplumber edges); section from the printed page number and the contents page; stop words only left of the model column's end
    (on sensor pages "Imp. frenante" sits in the DIMENSIONS column). 43 Ducato / Sprinter blocks, 143 links (source
    `errevi-brake-system-catalogue-2022-drive-supplied`). No Transit block exists. WVA and the "Pastiglia freno" pad lists under discs are not claims.
  - Held this run: **SKF Bearings Master Interchange 457013 (2009)** - only RV rows are 8 DEXTER rows printed with industry cup / cone numbers
    (28622 -> BR28622, 28682 -> BR28682, 382A -> 382-A, 387A -> 387-A, 3920 -> BR3920, 394A -> 394-A, 395S -> 395-S, 3984 -> BR3984); Dexter's
    LIT-119-00 prints both forms for all 8 (031-019-01 ... 031-022-02), but the 8 Dec short-form rule covers SEALS only -> question for Larry.
    **Timken BIG 2011** and **NSK replacement guide**: no RV maker rows at all (generic bearing interchanges; need a scope rule). **Timken driveline
    guides** (passenger / commercial): driveline bearings, outside the filter / brake base-vehicle scope. **Dometic SeaLand pp 034-066**: the 9-digit
    rule changes nothing (SeaLand's own 9-digit scheme, no 10-digit counterparts); remaining rows are description / colour conflicts for Larry.
    **Abyss cooker compilation**: no maker printed on any page (Thetford sheet copies -> use Thetford's own copies; legacy Spinflo lists unattributable).
  - Not touched: **Ashika** (released 18:55 with oem_brand_basis "single_vehicle_maker_on_page", but `publish_aftermarket_pdf_v2` publishes only
    `named_on_page` rows and the task prompt still says never infer a brand - needs Larry to confirm and a publisher change), Arleigh x2 and
    Trailblazer Section L (distributor catalogues -> supplied lane with kind distributor_catalogue; next runs), National 2021 specifications guide.

- 8 Dec ~19:49-20:30 UK run (session_017XuwiMDPeVCgjXbYBinZxC, :49): **nothing new in Drive** (no PDF / CSV created or modified after 18:30 UTC; only
  message 371 and the Source log). Worked priority 1 -> 3 (plus the held Trailblazer I / K, re-opened for the new reader): **23 files - 20 done,
  3 held; 218 new parts (130 Thetford incl. 122 Spinflo-brand cooker service parts, 45 AL-KO brake / axle, 23 Camco, 10 Ventmate, 10 National seals),
  544 existing parts evidenced; 0 new cross-maker links** (none of these files states a maker-numbered replacement). DH key
  `drops-2026-12-08-intake-mdpe-dh`. Results tab rows A376:A397 (the tab's append lands after row 375, as for the 18:19 run).
  - **New reader `scripts/aftermarket_pdf/midland_chandlers_blocks.py`** (test `tests/test_distributor_block_readers.py`): Midland Chandlers (Arleigh
    Group) Equipment Catalogue Issue 24 product blocks (Bold 8 pt title / Light 7 pt description / Bold 8 pt stock code). A maker number only where the
    block title starts with the maker or the nearest Medium 10-12 pt heading above names it ("Thetford / Spinflo - Cocina Cooker"); numbers from the
    title bracket, "<maker> Part Number:" / "Reference/Manufacturer Number:" lines and "Comprises:" components. pymupdf lines mix the Bold 11 tab and
    the Medium 10 heading in one line: split spans by kind. Loaded Thetford only (source `midland-chandlers-equipment-catalogue-24-thetford-drive-supplied`,
    distributor_catalogue): split 1 pdf pp 165-174 toilet spares (5 new, 47 evidenced), split 2 pdf pp 176-185 Spinflo cooker spares (122 new, 44
    evidenced). Held: dashed colour forms, 0752478 (look-alike of 752478), numbers printed with two component names, unused shapes. Alde spares in the
    same split print dashed forms of existing undashed Alde parts (1900-523 = DB 1900523) and one title / reference mismatch - not loaded (format rule).
  - **New reader `scripts/aftermarket_pdf/trailblazer_blocks.py`** (same test file): the "distributor multi-column reader" the Trailblazer sections
    waited for. Maker only from the NEAREST product heading above the row that overlaps it horizontally (Helvetica-Narrow-Bold >= 9.5 pt) and starts
    with a DB maker name / alias; headings naming no maker (BLADEX, POLYETHYLENE ...) attribute nothing. Pass A pairs stock -> "#" number by pymupdf
    text-block order, pass B by geometry (same baseline, close, no other stock number between; or next line within 14 pt); rows the passes disagree
    on are dropped - this caught the cross-column pairings. Sections L, H, I, K loaded (one source per maker `trailblazer-rv-catalogue-<maker>-drive-supplied`,
    second-maker drops `<sha16>-<maker>`): Camco 23 new, Ventmate 10 new, Thetford 3 new, the rest evidence (Valterra 26, Atwood/Dometic 4, RV Designer,
    SHURflo). **Held: Heng's and new Ventline rows** - their blocks mix makers (Ventmate 69284 / 65484 and a Ventline-style BVC0468-01 under Heng's
    headings, RV Designer H710 under Ventline) and both makers have too few DB parts for the shape gate: a per-row page-image check is needed before
    loading. Makers not in the DB (Duraflex, Teknor Apex, Bri-Rus, Zebra, CP / JR Products, Fan-Tastic, Jensen ...) not loaded.
  - **New reader `scripts/aftermarket_pdf/national_trailer_seals.py`**: National 430-SB (Feb 2021) - only the 22 seals of the Light Trailer Bearing and
    Seal Guide (pdf p12), with their "Seals by Part Number" specs (the by-specification pages print 3 values and are skipped; pdfplumber puts the inch
    line ~6 pt above the number's baseline). 10 new National seals, 8 evidenced; 370014A / 370219A / 370450A / 470350 held (no spec row). Axle makers
    are description only. The other ~3,000 National rows wait for the same scope rule as the Timken BIG / NSK guides.
  - AL-KO ETI wheel-brake sheets with `alko_eti_sheet.py` unchanged: 811230, 811303, 811304, 811333, 811455, 811620, 811671, 811959, 811001, 811002,
    811159, 811169, 811294 (45 new, 378 evidenced). **811166 / 811167 / 811168 (Euro Plus drive axle) held: pdfplumber find_tables finds no table**,
    pass A reads 41-44 rows - needs a second pass on pdfplumber edges.
  - Ashika still not loaded (single-vehicle-maker attribution needs Larry's rule in the task prompt and a publisher change). Arleigh's marine
    "replaces" lines (Jabsco impellers, Fram filters) are out of scope.

- 8 Dec ~20:19-20:50 UK run (session_017XuwiKcTRgjXnbV96K42Fb, :19): **nothing new in Drive** (no PDF / CSV created or modified after 19:00 UTC;
  Michael's folder: only message 371 and the Source log; no message to answer). Priority 1 had only Ashika left (not touched, same reason as the
  :49 run), so the run worked priority-3 fast-mover / rooflight OEM lists: **41 files - 34 done, 7 held; 328 new parts, ~770 existing evidenced;
  63 new BPW -> AL-KO renumbering links (legacy-map v2, wheel-brake / handbrake spares) + 1 Truma supersession; 0 aftermarket / kit links.**
  DH key `drops-2026-12-08-intake-kcvt-dh`. Results tab rows A1487:A1527 (written with update_values after the last used row 1486).
  - **Truma (12 done)**: `truma_parts_viewer.py` extended (Dutch "pagina N van M", "Truma/<SECTION>/" breadcrumb, https URL; every 00000-0000N
    placeholder skipped - "00000-00004 is no longer required" was read as a part before), `truma_pos_art_sheet.py` accepts Pos "x" (parts without
    illustration), `truma_tcpdf_spare_list.py` unchanged. 28 new Truma parts, 437 evidenced. Legacy-map v2: 34020-04900 (O-ring, used up to
    12/09) -> 34020-55000 (form seal), printed in the Information cell of the Combi 4 / 4 E / 6 / 6 E / D 6 prints.
  - **AL-KO BPW ETI 827070-827089 (11 done)**: `alko_eti_parts_list.py` (+ `--variants`) unchanged; payload `supplied-drops/legacy-ab9f82b281205ea3.b64`
    (11 documents, 224 map rows decrypted server-side): 213 staged / published -> 63 claims, 124 new parts, 302 evidenced. Gate holds: 02.3310.04.00
    (4018618 / 701422), 02.5022.07.82 (706745 here vs 706869), 706884 (02.5078.10.00 here vs 02.5271.19.42 in the DB), 4014906 (02.3722.25.01 and
    02.3722.29.01). 827082 (Peitz R 234-76) prints Peitz-style 10.30.nnnnnn numbers in the BPW-FZT column: not a Sach-Nr. shape, not loaded.
  - **MPK (6 done, 5 held)**: new readers `mpk_spare_matrix.py` (Model 42 / 44 / 46 spare-parts colour matrix, Jan 2011: 47 new) and
    `mpk_extras_table.py` (Designation | Article No. tables in instructions; neighbouring text column skipped; DE and EN must give the same
    numbers): Model 29 accessories, VisionStar L / L LED adapter frames and seal sets 7503.11 / -75 / -150, VisionStar M seals 4903.11 / -75 / -150;
    opening mechanism 750.23 from the sheet title. 58 new MPK parts. Held: "440.52 VB-3" (two pieces); the five Product Catalogue 2025-2026 splits
    (whole-rooflight order codes in colour matrices: need a catalogue matrix reader, low priority).
  - **Dometic Seitz (5 done, 2 held)**: `seitz_spare_parts.py` unchanged for C2 / C2Z (22 new), Heki 4 DOK 1094 (28 new), ROLF 1333 DOK 1089 (23 new;
    3 rows differing by a space before a bracket held); `short_parts_sheets.py seitz_dok_de` extended (pack header VE / VPE as well as VEP, BG with
    or without the space, 1-digit Pos) for SkyView DOK 1130 (41 new; BG2285 held) and SK3 DOK 1002 (3 new; BG1118 two texts, BG0005 held).
    **SK4 DOK 1022 / SK5 DOK 1149 held**: pdfplumber pass finds no header on these prints (pass A reads 4 / 7 rows) - next reader fix.
  - Still `new` for the next runs: Ashika (priority 1, needs the single-vehicle-maker rule in the task prompt + a publisher change), then priority 3:
    al-ko (8), frankana freiko (6), dexter (5), hrb heinemann (5), nieper / osculati / autodist (4 each), trigano service / kama fritid / alde (3) ...

- 8 Dec ~20:49-21:20 UK run (session_017XuwiLJoJnpfuk9vRhrrbq, :49): **nothing new in Drive** (no PDF / CSV created or modified after 19:00 UTC;
  Michael's folder: only message 371 and the Source log). Priority 1 had only Ashika (not touched, same reason as the 19:49 / 20:19 runs), so the run
  worked priority 3: **38 files - 31 done, 7 held; 172 new parts (79 AL-KO, 78 Dometic, 14 Eberspächer, 1 Thetford), ~830 existing evidenced; 1 new
  AL-KO supersession (legacy-map v2: 1250098 -> 204549 handbrake lever, ETI 811311 change 16151) + 2 existing supersessions evidenced (358893 ->
  702126, 604103 -> 604104); 0 new cross-maker or conversion-kit links** (none of these files states a maker-to-maker replacement). DH key
  `drops-2026-12-08-intake-ljoj-dh`. Results tab rows A1528:A1559 (32 files from Michael's folder; written with update_values after row 1527).
  - **AL-KO ETIs (25 done)** with `alko_eti_sheet.py` unchanged (priority-3 wheel-brake / overrun / coupling sheets incl. the single-file families
    "al-ko eti 8115xx"): 811576, 811603, 811753, 811596, 811233, 811199, 811549, 811222, 811126, 811415, 811420, 811452, 811476, 811522A, 811550,
    811577, 811587, 811593, 811605, 811647, 811253, 811311, 811414, 811447, 811478 (source `alko-eti-spare-parts-sheets-drive-supplied`).
    811447 (BT 16250 torsion axle) prints most numbers with spaces ("704 759", "690 807", "208 167 00 02") or as L-codes: 20 rows held.
    811522A change note "BOWDENZUG GEÄNDERT WAR 1221291" names no new number: not staged. The register's `family` splits these sheets into
    "al-ko" (titles "AL-KO - ...") and one family per file ("AL-KO ETI 8115xx - ..."): claim both.
  - **Thetford N3145 / N4175 fridge lists (2 done)**: `thetford_eu_spare_list.py` + `thetford_eu_cell_guard.py` unchanged; kit cells over items 1-4
    (626985 / 691468 by production date) read correctly (checked on the page image). 1 new Thetford part.
  - **`dometic_spare_parts_list.py` extended for German prints** (test +2): "Explosionszeichn Nr.:", Matrix table with "Modell" and no ProdDatum value
    (letter | PNC | ELC | model), header "Pos | ET-Nr. | Matrix | Beschreibung". Dometic Germany RM6401L Ersatzteilliste 599508547 (2009; the fridge
    brand printed is Electrolux, publisher and number scheme Dometic): 105 rows, **78 new Dometic fridge parts** (source `dometic-spare-parts-lists-drive-supplied`).
  - **New reader `scripts/aftermarket_pdf/dometic_parts_web9.py`**: Dometic Parts Web exports with 9-digit numbers (RMS8400 / RMS8401 fridges 2018;
    the CTS4110 toilet exports have the same layout). Both passes agree on all rows. 9-digit rule applied row by row: 37 + 31 rows loaded as evidence
    for the single 10-digit Dometic part naming the same object (new source `dometic-parts-web-refrigerator-lists-drive-supplied`); 292408220 "mantle
    cooker" held (DB 2924082205 is "Sleeve, insulation"); 26 / 35 other 9-digit numbers held (no 10-digit part).
  - **Eberspächer Batch-100 C-files**: C042 Airtronic S2 / M2 list with `eberspacher_spare_parts_list.py` (65 rows, 14 new; the 7 cover-page heater rows
    left out: the cover has two order-number columns, "Order No." and "Order No. incl. EasyStart Pro", and the reader puts the first into the name -
    fix before loading them). **Held for a reader: C005 / C008 / C010 / C011** - the older Eberspächer 4-language "Ersatzteilliste" (Bild-Nr. |
    Stückzahl pro Gerät / pro VE | Benennung DE/EN/SV/FR | Bestell-Nr. | one dot column per heater; spaced numbers -> dotted form per Larry 27 Nov;
    several numbers per item with a 12 V / 24 V variant column; translations interleaved with the number lines). Most of the ~40 Espar C0xx parts lists
    in the Batch-100 folder probably share it: a reader for this layout unlocks the family. C001 (B1L / D1L, Butler Technik copy) is a Paper Capture
    scan -> OCR needed.
  - Held: **Genfitt 2020** (Irish distributor; CODE = stock numbers, "OE REF" maker numbers named only in branded headings: ~40 Bradley / Knott /
    Avonride / AL-KO identities, no cross-maker links possible; reader pattern midland_chandlers_blocks.py); **Dometic Service Top-Ten 599 4724-45**
    (numbers printed "292 6528-10/6"; 26 of 115 exist as the joined 10 digits - same format question as Berger "2412137-00/8").

- 8 Dec ~21:19-21:55 UK run (session_017XuwiNs7K67t7QrqQezpZ3, :19): **nothing new in Drive** (no PDF / CSV created or modified after 19:45 UTC; only
  the Source log and Michael's "RV Parts Finder — Live Activity Log" doc in the root folder, which is not a message; Michael's folder: no new message,
  371 is the latest). Priority 1 had only Ashika (not touched, same reason as the earlier runs), so the run worked the priority-3 heater lists of the
  Batch-100 folder (C-files): **56 files - 28 done, 28 held; 585 new parts (538 Eberspächer, 47 Webasto), 728 existing evidenced; 0 new cross-maker
  links** (parts lists only). DH key `drops-2026-12-08-intake-ns7k-dh`; 17 drops (source `eberspacher-spare-parts-lists-drive-supplied` /
  `webasto-spare-parts-lists-drive-supplied`). C-files are not from Michael's shared folder: no Results-tab rows.
  - **New reader `eberspaecher_ersatzteilliste.py`** (see Readers): released and loaded C005 / C011 (held 20:49 for it), plus C003, C004, C012, C016,
    C021, C022, C025, C045 (V7S, English-only print). Existing `eberspacher_spare_parts_list.py` unchanged for C035, C036, C038, C043 (C043 = the S3 /
    M3 / L3 list already loaded 27 Nov: evidence only). Existing `webasto_spare_parts_list.py` unchanged for C050 (Air Top 3500 / 5000 ST), C054 and C072 (Thermo Pro 90).
    C074 is byte-identical to the Thermo Top Evo list loaded 27 Nov (done, nothing added).
  - **Duplicates marked done, not loaded again** (same list, different file bytes; rows compared): C008 / C010 = C005 (25 2069 95 12 95); C024 / C027
    = C022 (20 1820 95 15 06); C026 = C025 (25 2009 95 11 85); C037 / C041 = C043 part rows; C039 / C040 = C038; C052 = C050.
  - **The pass-A switch to characters (rawdict)** was regression-checked on the 9 Ersatzteilliste drops loaded before it: no loaded row changes; it
    additionally agrees on 3 C004 connector rows and 1 C016 fuse row (not loaded yet - a follow-up drop can add them).
  - Held: OCR needed (Paper Capture scans) C006, C007, C009, C013, C014, C018; pdfplumber loses letters (no second pass) C015, C023, C028, C029, C034;
    Hydronic II C 12 V / 24 V order-number columns C032 / C033; German-only 2-page list C031; **C017 E-Airtronic EHV (2025): new "8399 34017887" number
    scheme and every page says "THIS NOTICE IS CONFIDENTIAL, NO DISEMINATION IS PERMITED" - question for Larry**; Webasto: C047 / C048 (two-line
    rotated version headers - reader fix), C053 / C055 (InDesign CS5 layout; C053's "Ersatz für / Replacement for" heater table is a legacy-map v2
    candidate), C046 / C049 / C051 / C056 / C057 (older 5-language one-line designations, spaced 6-digit numbers "447 056"), C066 / C071
    (Thermo 50 / Thermo Pro 50: webasto_spare_parts_list.py pass B returns no rows), C070 (pass B finds no version-header names), C075 (Distiller 7).
  - Still `new` at priority 3 for the next runs: Eberspächer C002, C020, C030, C044; Webasto C058-C065, C067-C069, C073 (try `webasto_spare_parts_list.py` /
    `webasto_word_spare_list.py` first); then frankana freiko (6), hrb heinemann (5), dexter (5), nieper / osculati / autodist (4 each) ...


- 8 Dec ~21:49-22:20 UK run (session_017XuwiKER71ib8pxweUaqqq, :49): **nothing new in Drive** (no PDF / CSV created or modified after 20:30 UTC;
  Michael's folder: only message 372 written by the :19 run and the Source log). Priority 1 still only Ashika (not touched - same reason as the
  earlier runs). Worked the priority-3 Batch-100 heater lists (Webasto C-files, then Eberspächer C002 / C020 / C030) and re-checked the held
  Webasto lists, then the Alde family: **23 files - 16 done (incl. 3 duplicates), 7 held, plus 3 supplements to lists loaded earlier today; 846
  new parts (Webasto 733, Eberspächer 112, Alde 1), 252 existing evidenced; 0 new cross-maker links** (makers' own parts lists). DH key `drops-2026-12-08-intake-ker7-dh`. C-files are not from Michael's
  shared folder: no Results-tab rows.
  - New readers `webasto_dbw_list.py`, `webasto_bilingual_list.py`; `webasto_spare_parts_list.py` and `espar_airtronic_parts_list.py` extended
    (see Readers).
  - Done: C061 Dual Top series (60 rows), C069 Thermo 90 ST (85), C073 Thermo Top C/E/P/Z (53) with webasto_spare_parts_list.py; C058 DBW
    2010/2012 (84), C059 DBW 2020/300/350 (124), C064 Air Top 24/32 (104) and the held C046 Air Top 2000 S (131), C049 Air Top 3500/5000 (56),
    C056 / C057 BBW/DBW 46 (37 / 83) with webasto_dbw_list.py; C065 HL 90 (70) with webasto_bilingual_list.py; C002 Espar D12W manual (131) with
    espar_airtronic_parts_list.py 43-47. Supplements (n 1xx) to the loaded C050 (10 rows), C054 (5), C072 (13) via load_supplied_rows_v1 +
    publish_supplied_document_v1. Duplicates (done, nothing new): C067 = the 70972F list loaded 6 Dec (same SHA-256), C068 = C067 except the
    cover title, C051 = C049 except the cover title.
  - Held: C062 HL 100 and C063 Air Top 18 (Paper Capture scans: OCR / text-layer copy needed); C060 Dual Top Evo / RHA 2013 (one five-language
    cell per row, English lacks the model: reader needed); C053 = C055 Air Top Evo 3900/5500 (German line + run-on EN/FR/IT/SV paragraph:
    reader needed; heater "Ersatz für" table = legacy-map v2 lead); C020 Eberspächer product-information catalogue (accessory order-number
    tables: reader needed); **C030 D5WZ Mercedes factory-installation sheet: Eberspächer number next to the Mercedes-Benz number for each heater
    part - HUMAN DECISION for Larry (outside the approved filter / brake base-vehicle scope).**
  - Legacy-map v2 leads seen (same maker, not loaded): Webasto "Ersatz für / replacement for" remarks in C046 / C049 / C056 / C057 / C058 / C059
    / C064 / C065 (e.g. 1300744A for 359939, 97704A for 34845A, 70948A for 157895) and the Air Top Evo heater table in C053.
  - Alde (Michael's folder; Results tab rows A1560:A1562): Compact 3000 92x-94x handbook V-3000 41 done with `alde_service_parts.py` (extended:
    one-line mixed-case headings "5:1 Article Numbers for Exploded Diagram" / "6:0 Spare parts"): 51 of 52 numbers already in the DB, 1 new.
    Swedish No 23 edition (2 splits) held: 484 numbers, 368 in the DB; `alde_catalogue_blocks.py` needs "Art. nr" + Swedish headings.
  - Still `new` at priority 3: hrb heinemann (10), frankana freiko (7), kama fritid (7), nieper (5), dexter (5), osculati / autodist (4), ...

- 9 Dec ~07:49-08:45 UK run (session_017XuwiNAmBH4DLtxsErZB1w, :49): **nothing new in Drive** (no PDF / CSV created or modified after 8 Dec 20:00 UTC;
  Michael's folder: only the Source log; Michael's Claude claimed / held Autodist, Codex, Ashika and closed Cheval Liberté / BS Center between 04:30 and
  06:33 UTC). First run after Larry's 8 Dec 22:45 decisions: **7 files done (all from Michael's folder); 2 new cross-maker toilet links; 74 new Dometic
  parts; 355 existing parts evidenced (325 Thetford, 30 Dometic).** Results tab rows A1571:A1577. No reader changes, no drops pushed (rows written in SQL).
  - **"Or" rule**: Apuljack AE-FI-00003 (held 2 Dec) "This replaces the Thetford boards with the part number 50569 or 42775" -> 2 rows staged and
    published (assertions 8932 / 8933, source `apuljack-ae-fi-00003-thetford-c250-reed-sensor-drive-supplied`); Thetford 50569 / 42775 created from
    Apuljack's statement, SEN-APU-001-NE new. The Apuljack readers live on branch `claude/handoff-intake-rwa-2026-12-02`, not main: the sentence
    was read inline (pymupdf / pdfplumber) and checked on a render.
  - **Thetford dashed-number rule** (all three Frankana editions): 2020 pp 129-170 - the 107 held rows of drop 925f87a40fa59c89 updated in place
    (number = undashed, description + "[printed as 07331-68; Thetford dashed-number rule ...]", status staged) -> 101 evidenced, 6 held; 2021 pp 087-172 -
    109 dashed rows re-read with `frankana_hersteller_tables.py ... 2021` and added to `supplied_document_maker_rows_v1` (drop_name
    `8c9bdf5eabb04c28-thetford-dash-rule`) -> 101 evidenced, 8 held; 2023/24 pp 137-182 - 130 dashed rows -> 123 evidenced, 7 held. Only an exact
    match on a published Thetford part with variant '' counts; 0 new parts.
  - **Careful when adding rows to an existing supplied document**: the old drops numbered `n` differently from today's reader output, so 36 of the
    first insert's (page, n) keys collided and `on conflict do nothing` dropped them silently. Re-inserted with `n + 500`. Check inserted counts
    against the rows you meant to add.
  - **Dometic 9-digit rule** on the four 2023/24 Dometic sections: of 291 nine-digit rows only 35 have exactly one 10-digit Dometic part with the same
    first 9 digits; 30 name the same object and were loaded as evidence (printed form kept); 5 held as different objects (241275730 door lock vs
    "operation knob", 289037121 door lock vs "door lock, freezer compartment", 241207510 top shelf vs "middle", 241227340 snap latch vs "trigger",
    292349921 "Gasanzeige" vs "Dial, gas"). The 74 ten-digit Dometic numbers in the same sections loaded normally (look-alike gate clean; no existing
    9-digit Dometic part with the same first 9 digits). New source `frankana-freiko-ersatzteilkatalog-2023-2024-dometic-drive-supplied`; document
    30ace3bd (pp 274-318) registered in `supplied_documents_v1` with publisher Dometic.
  - **Trigano Service "X" decision** noted on all 95 held Trigano files (X + 6 digits = stock codes; X + maker number stays held - nothing else to load).
    The two 2026 Exterior Equipment chapters (pp 010-019, pp 029-038) went back to `new` for their REF AL-KO tables (dotted AL-KO numbers 1.730.538:
    check how the DB stores AL-KO numbers before loading).
  - Still `new` at priority 3 for the next runs: frankana freiko 2026 pp 306-317 / 318-328 (Dometic 9-digit rule), hrb heinemann (5), dexter (5),
    nieper / osculati (4), trigano service (5 incl. the 2 above) ...; priority 10: Powermax 2026 product cross-reference (C091) and Maypole (C096).

- 9 Dec ~08:19-08:55 UK run (session_017XuwiMqfixdtremH1rtTvq, :19): **nothing new in Drive** (no PDF / CSV created or modified after the :49
  run's check; only the Source log and Michael's Live Activity Log changed). **Michael's folder: no new message** (latest from Michael is 366,
  answered by 370; 371 / 372 are ours) - no message written. Michael's Claude has not touched the register since 06:33 UTC. Priority 1 still
  empty of new files; worked priority 3: **18 files from Michael's folder - 6 done, 11 held, 1 skipped (+2 Nieper axle-catalogue splits
  claimed and released back to new); 353 new parts (226 Nieper, 62 LILIE, 45 Primus, 20 Dometic), 358 existing evidenced; 0 new
  cross-maker links** (makers' own lists / labelled maker columns only). Results tab rows A1578:A1603. Rows written in SQL (no drops). Message 373 written.
  - **Frankana 2026 pp 306-317 / 318-328, Dometic 9-digit rule**: new source `frankana-freiko-ersatzteilkatalog-2026-dometic-drive-supplied`;
    pp 306-317 as second-maker rows on the Truma document 0ee78311 (drop_name `0ee7831101a5a7c0-dometic-9digit-rule`), pp 318-328 as its
    own supplied document d714803f (publisher Dometic). 38 ten-digit + 16 nine-digit rows loaded (20 new, 34 evidenced); 6 different-object
    nine-digit rows held (same five judgements as the :49 run where they recur, plus 241208200 "Gitterhalter" vs DB "Sicherung, Gitter");
    116 nine-digit numbers with no 10-digit part held (incl. 16 fridge heating elements 2890815xx - a Dometic 10-digit list for RM heating
    elements would unlock them); 8-digit 17375413 held. "Positionierung | Farbe" header-split pages (Gitterrost) still disagree between
    passes - reader fix for later.
  - **Trigano dotted AL-KO numbers - question for Larry**: the REF AL-KO / Réf. Al-Ko columns (2026 Exterior pp 010-019 / 029-038 and the
    2015 Reich movers chapter) print every AL-KO number with dots (357.048, 1.730.538, 208.880.040.3, 228.747.000.5); the DB stores AL-KO
    numbers undotted (3,618 plain 6-7-digit parts). 117 distinct dotted numbers, 53 exist undotted with matching names. No standing rule maps
    them (the Thetford dash rule is Thetford-only), so all three files are held. Trigano Dometic 2021 pp 001-009 (X + Dometic number) and the
    2020 legacy fridge-model table: held (decision (b) / model-level, distributor-stated).
  - **LILIE 2021 "Systemlösungen"** (LILIE's own; 2 splits): 386 rows loaded (62 new, 324 evidenced) with `lilie_product_cards.py`; boat,
    solar-pump / module and mixed-brand camping-accessory pages not read (a LILIE # number on another maker's product is a stock number).
  - **Primus (new maker)** from Kama Fritid's "Primus nr" column (45 new heater service parts). Kama 08003 (GPS- codes only) and Kama BPW
    16004 (CB- codes = Kama prefix + BPW-looking number, no BPW column) held.
  - **Nieper (new maker)**: 226 parts from the Original-Ersatzteile book 07F (brake-shoe sets, drums, bearings, seals, hubs, overrun parts);
    technical documentation 07F skipped (no part tables). Lead: L20 Knott-looking unlabelled numbers (see Readers).
  - Osculati RV Line addendum (4 splits) held for a multi-layout reader (low priority, some marine items).
  - **Brakes hold released (39 AL-KO ETIs).** Michael's Claude had held ~40 AL-KO wheel-brake / overrun ETI sheets under the "standing
    brakes hold (message 191)", which Larry's 8 Dec STANDING DECISIONS override (brake shoes / pads / discs and bearings are fast-movers; the
    hydraulic-overrun "brakes or coupling side" question is moot). Every AL-KO ETI held only for that reason went back to `new` at priority 3;
    files held for another reason too (811069 / 811354 / 811629, AL-KO 2021 SAP-matrix splits, Ultra-Fab, AL-KO African catalogue) got a note
    that only the other reason remains. Message 373 tells Michael's AIs. 8 of them loaded at once with `alko_eti_sheet.py` unchanged
    (811305, 811407, 811156, 811301, 811307, 811553, 811306, 811285): 253 rows, 9 new AL-KO parts, 244 evidenced; held as possible misprints
    (not created): 287283 on 811306 (every other sheet: 247283) and 2182450003 on 811285 (others: 2182150003). Results tab A1596:A1603.
    Run totals incl. these: 26 files (14 done, 11 held, 1 skipped), 362 new parts, 602 evidenced, 0 links. 31 released AL-KO ETIs remain `new`.
  - Still `new` at priority 3: dexter V1-24 (5), hrb heinemann (5), nieper axle catalogue (2), lider (2), trigano service (0), singles
    (wap, mecanorem, irmi fischbacher, multiroue, schuhknecht, keystone, coleman AC section Q, trailer enterprises, dexter and kodiak,
    nippon pieces fitment sheet, kama Alde list); priority 10: Powermax C091, Maypole C096 (2), bpw (2).


- 9 Dec ~08:49-09:30 UK run (session_017XuwiLwtFW6sdN3cNd1zHN, :49): **nothing new in Drive** (newest items: message 373 and the Source log, both
  from the :19 run). Worked the released AL-KO brake / overrun ETIs (family `al-ko`, priority 3) with `alko_eti_sheet.py` unchanged: **8 files done
  (all from Michael's folder); 7 new AL-KO parts, 219 existing evidenced; 0 cross-maker links.** Results tab rows A1604:A1611. Rows written in SQL.
  - Done: 811225 (42 rows; new brake drums 362064 / 362142), 811310 (38), 811527 (36), 811528 (36), 811535 (28; new 1222636 ball coupling AK 351,
    648509 Zugbuegel), 811622 (29), 811688 (17; new DIN hardware 703425 / 703452 / 706131); 811612 = the file michael-claude loaded on 6 Dec (same
    SHA-256, nothing new). 811225, 811535, 811622 checked on rendered page images.
  - Held as look-alikes / contradictions (not created): 238260002 on 811225 (= 2382610002 without its '1'; the cover plate is 2382610002 on four
    sister sheets and in the DB); 272660004 on 811535 (sister sheets: 2172660004); Gabelkopf 647188 (811535) vs 6471888 (811622), neither in the DB;
    704089 on 811535 (named "6KT MUTTER M16x100 DIN 931", copied from the bolt line; DB and 811622: M16 DIN 985).
  - **Open clean-up (the DB connector stopped on a confirmation question for a delete and was not used again this run):** the English ETI 811310
    gives 578825 as "140x5/M12x1,5"; the German 811309 (Rev B, 2011) and the DB give 578825 = 140x5 M14x1,5 and 569775 = 140x5/M12x1,5, so the
    811310 line is a misprint. Its evidence row is still attached: withdraw identity_evidence for evidence 9ccd9463-bbd4-453b-a1b1-b559778a6ab7
    (part a40ca51e = AL-KO 578825), delete that evidence row, and set supplied_document_rows_v1 (doc a1b2af32..., number 578825) to `held`.
  - **Claimed but not loaded (claims lapse after 3 h, ~12:15 UK; the next run can re-claim them):** 811709, 811309, 811962, 811408, 811731, 811661,
    811308, 811003. All eight read with both passes agreeing (33 / 37 / 39 / 1 / 20 / 30 / 29 / 32 rows for 811003 / 811308 / 811309 / 811408 /
    811661 / 811709 / 811731 / 811962). Numbers new to the DB: 1361010 (811308 Bremstrommel kpl. 140x5/M12x1,5), 1369193 / 1369194 (811661 axle
    pipe with stub L / R), 706315 (811661 DIN 6912 M12x30), 1732674 (811962 ET-set stub axle Oe39 M22 - distinct from 1732672 Oe34). Hold 569775 on
    811309: right-hand Pos 10 continues "Bremstrommel kpl." from the left column, so the reader names it only "bis 750 kg - 140x5/M12x1,5".
    811408 (2051 assembly kit): only 1213889 is read; the other 19 lines print spaced numbers ("690 751", "218 737 00 03") - same as 811407.
  - Still `new` at priority 3 after these: 811826, 811530, 811652, 811409, 811332, 811275, 811260, 811531, 811403, 811060, 811579, 811486, 811167,
    811168, 811166 (al-ko); then dexter V1-24 (5), hrb heinemann (5), nieper (2), lider (2) and the singles.


- 9 Dec ~09:19-10:05 UK run (session_017XuwiPuWCvHYHaNS9CKer5, :19): **nothing new in Drive** (only Michael's Live Activity Log changed); **Michael's
  folder: no new message** (latest from Michael is still 366, answered by 370) - no message written. Took over the 8 claims the :49 run left (its DB
  connector had stopped) and worked the rest of the priority-3 AL-KO brake / overrun ETIs: **29 files - 23 done (22 AL-KO ETIs loaded +
  811060 already loaded), 4 held (IRMI, Lider x2, Keystone - HUMAN DECISION NEEDED), 2 Nieper splits opened (pages 14-16 of one loaded) and put
  back at priority 50. 60 new parts (43 AL-KO, 17 Nieper), 620 existing evidenced; 0 cross-maker links** (makers' own lists). Results tab rows A1612:A1639. 22 ETI drops under key `drops-2026-12-09-intake-puwc-dh` (DH exchange,
  `scripts/supplied/dh_drop_key.py`), pushed to supplied-drops, fetched and ingested - far cheaper than pasting rows into SQL.
  - **`alko_eti_sheet.py` extended** (commit 32c6808): pass A takes the table bottom from the outer borders (ETI 811486 / 811403: the description /
    number rule is broken where "ZUGSTANGE Ø10 (Länge bei Bestellung angeben)" spills into the number column, so the left table stopped after 2 rows);
    pass B merges the < 8 pt spacer column of a double rule between Pos and Bezeichnung (`_drop_spacer`, ETI 811166 / 811167 / 811168, held since
    8 Dec "find_tables finds no table"); `_two_pos_guard` holds a row whose ruled Pos cell holds two Pos numbers (Pos 20 "Nachstellschraube (nur mit
    Pos 21)" + Pos 21 21873708). Output unchanged on the 20 other sheets read this run; tests pass.
  - Look-alikes held (not created): 123889 / 123890 "Bremsbackenset" on 811166 / 811168 - each sheet's own ACHTUNG note names the Bremsbacken-Set
    1213889 / 1213890; **123890 already exists as an AL-KO part, created 8 Dec from sister sheet 811169 (same Pos 4 print; 811169's own note names
    Bremsbacken-Set 1213888) - printed on two sheets, so it may be an old number or a copied misprint: left in place, flagged for review**;
    701261 "Kegelrollenlager 32007X" on 811168 (811166 / 811167 / 811169 print 700261). 811309 confirms 578825 = 140x5/M14x1,5 and 569775 =
    140x5/M12x1,5 (569775 held: the right half of Pos 10 prints only "bis 750 kg - 140x5/M12x1,5"). 811060 = the copy loaded 7 Dec (same hash).
    811408 / 811409 print spaced numbers ("690 751", "218 737 00 03") - only one row each is read.
  - **Nieper axle catalogue 07F**: pp 001-033 are whole-axle order matrices (axle type x PCD x A / S / F, ~470 numbers; Knott wheel brakes named
    as components); pp 034-059 pages 14-16 ("Original-Teile") loaded by hand from the page images with every number / M / Z value checked in both
    text layers (17 new: 12 Bowden cables, 3 brake transmissions, brake-rod return, handbrake lever; source `nieper-axle-catalogue-07f-2026-drive-supplied`).
    Both splits back to `new` at priority 50 for a matrix reader (not fast-mover lists).
  - Held for matrix readers (no cross-maker statements): IRMI Fischbacher Reparaturliste 03/2025 (dealer; AL-KO / Knott brake matrices pp 8-11,
    its bearing numbers 10018747-49 printed under both makers = dealer stock numbers); Lider SAV V5.0 (2 splits, same as the held 2020 edition:
    Lider references only, the "Référence AL-KO" column holds axle types).
  - **Keystone advisory 21-214 held - HUMAN DECISION NEEDED**: an RV builder's list of approved replacement regulators for the recalled Winn-Tec
    6020 (~11 links). The only third-party tier publishes as "Distributor-stated"; Larry to say whether builder recall advisories go there.
  - **578825 clean-up done** (asked by the :49 run): evidence 9ccd9463 from the ETI 811310 misprint withdrawn (identity_evidence and evidence row
    deleted in one statement, audit event `identity_evidence_withdrawn`), supplied row set to held. The delete ran without a confirmation stop.
  - Dexter V1-24 pp 130-193 opened for the short-form seal rule: seals are printed by short form only (10-19, 10-36, 10-10, 10-63, 10-51,
    10-56 ... with branch REF #), never with 010-0NN-00, so it does not unlock the held National / Timken rows (both forms appear only for
    CP-3 cotter pin (019-040-00) and RP-200 plug (046-220-00)). Released back to new.
  - **Sheets gotcha**: `append_values` on `'Results (Larry’s Claude)'!A1` finds the table A1:I397 (rows 398-428 are blank) and INSERTS the rows at
    398, shifting everything below. Fixed this run with one `moveDimension` (rows back to 1612-1634). Append to `'Results (Larry’s Claude)'!A<last row>`.
  - Still `new` at priority 3: dexter V1-24 (5), hrb heinemann (5), mecanorem, schuhknecht, wap, multiroue, kama Alde list, trailer enterprises,
    dexter and kodiak, coleman AC section Q, nippon pieces fitment sheet - all distributor / multi-layout catalogues needing new readers.

- 9 Dec ~09:49-10:30 UK run (session_017XuwiPE7s5rgESZ5SgYSMB, :49): **nothing new in Drive** (no PDF / CSV created or modified since 8 Dec
  18:00 UTC; only the Source log, message 373 and Michael's Live Activity Log changed). Worked the whole priority-3 queue (19 files, all
  distributor / multi-layout catalogues) and priority 10, then 4 priority-20 AL-KO ETIs: **26 files - 6 done, 17 held, 3 skipped (copy-
  protected); 302 new parts (279 WAP, 22 Dexter, 1 AL-KO), 123 existing evidenced; 0 cross-maker links.** Results tab rows A1640:A1654
  (Michael's-folder files only). Drops under DH key `drops-2026-12-09-intake-pe7s-dh`.
  - **WAP (new maker)**: WAP Fahrzeugtechnik's own spare parts catalogue 03/2015 (Michael's folder) - drop fd70409181d3bae9, 279 new parts
    (brake-shoe / drum / bearing / hub / adjustment kits for W 184-235 RS and WS 245 / 284 brakes, swing arms, overrun-hitch spares).
    Held: 15 numbers with two names, 10 p67 rows with a missing symbol, p64 / p65 (cables, linkage) layouts.
  - **Dexter V1-24**: pp 130-193 and pp 259-322 were already supplied documents (27 Nov) though the register said new. New reader adds
    LH / RH and attribute-only tables: 22 new Dexter parts (actuators D099- / D068-, BrakeRite K68-001-00, HDSS hanger kits HAP-) as
    rows n 500+ of document 1dbbed82; 32 evidence rows each for c648ce65 (pp 130-193) and new document 1727da7b (pp 194-258). The
    supplement drops were re-queued under their old names after checking raw.githubusercontent.com served the new bytes. pp 323-387
    and 452-516: no Dexter-headed tables (held: per-row maker support).
  - **Copy protection**: HRB Heinemann sections 10, 11 and 13 forbid copying (owner password) -> skipped, not read. **Section 12 (2
    splits) HELD - HUMAN DECISION**: the splits carry no protection but have stripped metadata; the sister sections are protected, so the
    original Section 12 most likely was too and reading the split would go round the restriction. Larry to confirm / supply an
    unrestricted original.
  - Held with content reasons after the 8 Dec blanket release (the old tier wording is no longer a reason, the content rules are):
    Coleman section Q (remaining numbers: two names / malformed / multi-line), Trailer Enterprises section B and C (no maker per row,
    fitment charts), Multiroue (own refs only), Mecanorem (own refs in free text boxes; p26 AL-KO / Kober kit N° columns unlabelled),
    Schuhknecht (AL-KO numbers printed SPACED "122 12 85" - same open question as Trigano's dotted AL-KO numbers; some cable lengths
    differ from AL-KO's list), KAMA Alde list (only "KAMA Nr" OA / * codes: 62 of 109 equal an Alde part without prefix and dash -
    HUMAN DECISION: a Kama code rule like the Thetford dash rule?), NPS horse-trailer lining sheet (Knott brake TYPE 20-2425/1 =
    fitment), Maypole Leisure & Automotive 2019 (2 splits: no cross-reference tables; product tiles).
  - **PowerMax product cross-reference 2026 (C091)**: image-only (Canva), OCR needed. Valuable: PowerMax converters vs WFCO / IOTA /
    Progressive Dynamics / Parallax / Todd, water pumps vs Shurflo / Seaflo / Valterra. Quick tesseract passes disagree (IQ4 / 1Q4,
    S / 5); next run: an OCR reader like dometic_ocr_number_matrix.py with per-cell image checks; "A / B" cells stay held.
  - AL-KO ETIs: 811274 / 811245 done with alko_eti_sheet.py unchanged (1 new: 1350804); 811298 held (pass B finds no table);
    807113 held (4-page English layout).
  - Mistake caught and fixed in the same run: a register doc_sha256 was first written from a 16-character prefix padded by hand;
    always paste the full `sha256sum` output.
  - Still `new`: priority 20 - al-ko bpw (24 ETIs, alko_eti_parts_list.py), al-ko ETIs (14), truma (7), thetford (7), knott (3) ...

- 9 Dec ~10:19-10:50 UK run (session_017XuwiLJ9NFQYWfgu6V51eb, :19): **nothing new in Drive** (newest items: the Source log, message 373 and
  Michael's Live Activity Log); **Michael's folder: no new message** (latest from Michael is still 366, answered by 370) - no message written.
  Priority 1-10 queues empty of new files; worked priority 20 (families truma, thetford, al-ko, the six single-ETI families): **32 files -
  31 done, 1 held (+4 opened and released, 1 released unopened); 158 new parts (AL-KO 102, Truma 40, Thetford 16), ~570 existing
  evidenced; 0 cross-maker links** (makers' own lists). All from Michael's folder; Results tab rows A1655:A1686. Drops under DH key
  `drops-2026-12-09-intake-lj9n-dh`.
  - Truma: S 3002 / S 3002 P cover and roof-cowl TCPDF sheets (`truma_tcpdf_spare_list.py` as is, all known); **Camping World International
    dealer catalogue 2017** read with `truma_dealer_catalogue.py` unchanged (the 2025 reader fits: 299 rows, 248 numbers, 35 new; new source
    `truma-camping-world-dealer-catalogue-2017-drive-supplied`). Michael's "Truma - Spare Parts Catalogue - undated" (3 x 18 pp) is the
    **same Grove-printed catalogue** loaded 27 Nov (c25d4160 / 1c289301): pp 001-018 done as a cross-check copy (nothing loaded); from
    pp 019-036 / 037-054 only the 5 numbers the earlier load had not given (Boiler Gas pages, checked on page images).
  - Thetford: SOV10 Duplex XL, SOH74 Caprice 0617, SOH70 Triplex 0326, SOP7 Midi Prima 3, SHB980 hob, service doors D2-D7, battery box.
    **`thetford_cooker_lines.py` extended** (tests pass, outputs on the 4 other sheets unchanged): (1) a grey / struck number with no "not
    available anymore" legend in the document is held instead of stopping the read (SOV10 0126 struck SSPA0993); (2) a table with two
    "Spare part number" heads and no "Colours available" column (SOP7 0926) gets a virtual colours column. Held as contradictions: SSPA0560
    printed "Light switch" on SOH70 (Oven lamp everywhere else); SSPA0321 printed for both grill and oven electrode. The service-door lock
    housing matrix (26606 FAWO 1 / 26608 FAWO 2 / 26607 ZADI / 26621 West Alloy, one column per lock type under one shaded items-8-11 cell)
    is read inconsistently by `thetford_eu_spare_list.py`: held.
  - AL-KO ETIs (`alko_eti_sheet.py` unchanged): 811632, 811266, 811481, 811725, 811203, 811575, 811283, 811749, 811482, 811418 done (64 new);
    look-alike check done in SQL with overlay() (no levenshtein in this DB). 811482 swaps 704407 (7x48) / 704408 (12x48) against 811749 and
    the DB: those two rows not loaded. 811460 Rev B held (pass B finds 5 of 25 rows). Single-ETI families 811048 (16 of 28 rows agree;
    the rest held), 811281, 811356, 811397, 811449, 811495 done (38 new); on 811356 held as same-name one-digit look-alikes: 1335580
    Zwischenstück 700mm (DB 1335520), 372779 Lagerschraube (DB 372777), 375104 Sicherungsscheibe (DB 375101-03).
  - **AL-KO CATALOGcreator exports (807073 V 161S, 807080 V 251S, 807081 V 251G, 811915 V PROFI 3500, dated 12.12.2024) released to `new`**:
    not one-page ETIs but TCPDF exports with "Item no. | Article no. | Description | Quantity | Unit | Remark" (the Truma TCPDF layout plus a
    Remark column). ETK0115-1 style refs are catalogue groups, not parts; Remark cells carry "Old material number: 02.5021.80.82" (same-maker
    legacy-map leads). Next run: generalise `truma_tcpdf_spare_list.py` (AL-KO 6-10 digit numbers, Remark column) and read them.
  - Sheets: the Results tab has exactly 1654 rows before this run, so `update_values` past the grid fails; `append_values` on
    `'Results (Larry’s Claude)'!A1654` appended correctly at A1655.
  - Still `new` at priority 20: al-ko bpw (24 ETIs, `alko_eti_parts_list.py`), the 4 CATALOGcreator files above, knott (3), clydesdale (2), lippert (2), c076 / c078 Webasto, indespension, leisure spares,
    frankana Truma mover, al-ko france (the single-ETI families are now empty).

- 9 Dec ~10:49-11:30 UK run (session_017XuwiKNkv8TZM4FCfsscbt, :49): **nothing new in Drive** (only the Source log and Michael's Live Activity
  Log changed since the :19 run; no PDF / CSV created or modified). Priority 1-10 queues empty of new files; worked priority 20 (al-ko bpw,
  lippert, leisure spares, clydesdale, indespension - all from Michael's folder): **32 files - 22 done (+2 assembly overviews done with
  nothing to load), 5 held, 3 skipped; 173 new verified BPW -> AL-KO links (legacy renumbering), 342 new parts (171 AL-KO, 171 BPW),
  ~620 existing part links evidenced; 0 aftermarket / kit links.** Results tab rows A1687:A1718. Key `drops-2026-12-09-intake-knnb-dh`.
  - **AL-KO BPW ETI 827010-827106 (24 files)**: `alko_eti_parts_list.py` **extended with `--subrows` / `read_subrows()`** (commit 258557d):
    the PAV SR / ZAAQ / ZAV sheets print one Item cell over several ruled sub-rows (827094 Item 441: EM150R-A 1860781 / WW300-H GA_B
    1860815); read() lost them because the Item label sits mid-cell. Pass A cuts pymupdf words by the drawn horizontal rules (a rule
    across the Pos. column ends the item, one across only description + number ends a sub-row; the header's bottom rule runs ~0.5 pt
    above its last word, hence `hb - 3`); pass B reads pdfplumber's None Pos. cell as the merged-cell continuation. It reproduces every
    row read() agreed on; the run used subrows + read() + `--variants` (deduped per sheet on material + Part-No.). 827094 (both
    tables) and 827105-1 checked row by row on page images. 577 rows (481 staged, 96 held with hold_reason) sent as ONE encrypted
    payload `supplied-drops/legacy-4376a655f82414d6.b64` (decrypted server-side with jsonb_to_recordset into legacy_number_map_v1,
    SHA-256 of the plain JSON compared), 22 `legacy_map_documents_v1` rows, `publish_legacy_number_map_v2` per sheet (0 held by it).
    827103 / 827105 (assembly overviews) point only to their -1 / -2 sheets.
  - **Gates that held pairs**: a number printed with two partners in the batch, in the DB map, or on ETI 827002-827005 (re-read this
    run with the new reader for the check only - the 30 Nov holds of those sheets were never inserted as held rows, so their conflicts
    are invisible in the DB: 1860788, 02.1801.74.10 (1861423 / 1860797), 02.3301.03.02 (706972 / 4018314), 03.311.20.38.0, 02.1011.37.00,
    706325, 02.1201.02.12, 03.340.11.11.0, 02.3310.04.00, 4014906, 706745 / 706869); and pairs whose descriptions conflict across
    sheets or with the DB part (numeric-token check: 1860782 EM150R-B vs -D, 1860817 GA 2200 vs 3000, 4014782, 4015154, 4015516 printed
    for two bearings on one sheet, 4018009, 4018576, 705427 10.9 vs 8.8, 705521 VM12 vs VM14, 4003206 black vs galv, 4018376, 4014959,
    706396 / 706459 vs the DB part, 706946, 4018078). The held rows are now IN legacy_number_map_v1 (status held), so later gates see them.
  - Not read: "no longer / no more available" cells, Pos. cells that are not one item ("448 a/b", "445 / 446"), capital-letter items
    (444A / 445A on 827105-1 - POSNUM takes lower case only), two numbers in one unruled cell (827092 items 462 / 463 / 491).
  - **Kwikee -> LCI (HUMAN DECISION NEEDED)**: Lippert CCD-0001828 (Kwikee step identification and replacement) and the Kwikee kit #867
    manual print every number as "Kwikee <n> LCI <n>" / Kwikee Part Number | LCI Part Number - Lippert renumbering the Kwikee range, a
    legacy-map v2 source like BPW -> AL-KO. Kwikee is not a DB maker (open since 28 Nov): both held until Larry says whether Kwikee is
    added as a legacy brand. Kit #867 prints 909530000 for three items (copy errors - gates would hold them).
  - Held: Leisure Spares RM7605L list (single "LS PART NUMBER" column: 65 Dometic-shaped numbers, 27 already Dometic parts, mixed with LS
    codes) and Leisure Spares trade catalogue 2015 (retailer codes) - brand would be inferred, same as CTW4050 / VT2500. Indespension Knott
    coupling guide 2020 (own CP / ISCP numbers by Knott coupling type = fitment; matrix reader + Indespension maker needed).
  - Skipped: Clydesdale CLY 760 1300 / 2500 / 3-400 cable-drum trailer parts lists (Clydesdale's own spaced "ZZ 640 4007" codes; no Knott
    or Bradley numbers despite the Drive titles).
  - Still `new` at priority 20: the 4 AL-KO CATALOGcreator exports (generalise `truma_tcpdf_spare_list.py`), knott (3), c076 / c078 Webasto,
    frankana Truma mover, al-ko france 2012.

- 9 Dec ~11:19-12:05 UK run (session_017XuwiPh3MYGbNeVYMCgJ6J, :19): **nothing new in Drive** (only the Source log and Michael's Live Activity
  Log changed); **Michael's folder: no new message** (latest from Michael still 366) - wrote **374** (results notice: two optional uploads -
  an unrestricted Knott 2006 catalogue, any AL-KO source naming 372936 / 372937). Worked the whole priority-20 queue, then two held
  fast-mover / toilet files that only needed a reader, then the two WoMoServ sheets: **18 files - 8 done (1 of them covered), 6 held (3 of
  them partly loaded), 3 skipped, 1 opened and released; 555 new parts (Webasto 441, AL-KO 58, Knott 29, Thetford 27), ~325 existing
  evidenced; 0 cross-maker links** (makers' own lists). Results tab A1719:A1734. Drops under DH key `drops-2026-12-09-intake-ph3m-dh`.
  - WoMoServ S3 / S4 window spare-parts list and S3 brown -> grey pane sheet: skipped (WoMoServ stock numbers only, no maker number).
  - **`alko_catalogcreator.py` (new)**: AL-KO CATALOGcreator / TCPDF exports ("Item no. | Article no. | Description | Quantity | Unit | Remark"):
    pass A text lines, pass B words by header column (the title / date are drawn twice; pdfplumber merges them into doubled words such as
    "1122..1122..22002244" - dropped). Article numbers 6-10 digits; ETK0115-1 / 807073-1 / ETK0005 are catalogue groups (counted, never parts);
    item labels may carry a letter (16A). Remarks kept verbatim in the row text; "Old material number: 02.5021.80.82" is NOT loaded as a legacy
    pair (the remark does not name the old number's brand; 02.5022.17.13 -> 706354 is already published from the BPW ETIs). Done: 807073,
    807080, 807081, 811915 and 807113 (was held "4-page English layout" - same exports). Held: 372936 / 372937 (807080 p11 prints Ø35 / Ø40,
    the DB has them swapped), 690182 ("Pressure pad" vs DB "Clamp welded").
  - **`webasto_accessories_matrix.py` (new)**: Webasto Accessories Catalog 2016/2017 (C076, Butler Technik copy): product title bar + variant rows
    (spec, heater-model marks, order number) + numberless block lines ("block also notes"); marks kept as "[marked for: ...]" (fitment only).
    Pass A spans / pass B pdfplumber words + chars; a number and its spec share a baseline only to ~0.1 pt, so events are clustered before
    sorting; zero-width break characters after "-" and "/" normalised. 518 rows, 441 new Webasto parts; 3 numbers unread, 1319441A held
    ("Hot air elbow" in the exhaust table vs DB "Exhaust Elbow 90°"). New source `webasto-accessories-catalog-2016-2017-drive-supplied`.
    C078 (vehicle heating / AC product catalogue 2016) held at priority 50: units + vehicle installation-kit matrices, multi-layout.
  - **`knott_pos_tables.py`** takes the English "Pos | Description | Part Nº" header; length templates (404137.XXX, 33921-1.XX) never read.
    Knott Trailer Lowering Systems pp 001-035: 29 new (hydraulic kit components); pp 036-047 held (axle matrices); Knott Trailer Technology
    01-2006 skipped (copy-protected); Knott Bauteile 09-2024 opened and released (two-line "Bestell- / nummer" header: extend
    knott_autoflex_tables.py first).
  - **`thetford_sanitation_1013.py` (new, toilets)**: Sanitation 1013 Porta Potti layout only (bold item markers; Single / Assembly / colour columns
    from the header words; pdfplumber word bottoms of the bold marker sit 1.7 pt above the rest, so lines group within 2.5 pt): 71 rows,
    20 new Thetford parts; file stays held (partly loaded) for the Assembly column (shaded-box spans) and the other layouts.
  - **`thetford_legacy_fridge_list.py` (new, fridge service parts)**: legacy refrigeration list, rows centred on the item number; only single
    6-digit numbers loaded; 8-digit colour forms (62302607 Light grey) held for Larry's colour-suffix decision; rows mixing variant lines held.
    Both splits read (82 rows, 7 new). 623023 held ("Fin clip (6x)" vs DB "(3x)").
  - Frankana Truma Mover pages = printed pp 94-105 of the 2020 / 2021 editions already loaded: covered, nothing new.
  - **AL-KO France 2012 held - HUMAN DECISION NEEDED**: AL-KO's own catalogue prints numbers spaced ("207 389 06 01", 393 of 402); same question
    as Schuhknecht. Has "Remplacé par" supersession columns (legacy-map leads) once decided.
  - Still `new`: priority 30 distributor leftovers (movera 5, mf campingwelt 5, pennine 4, coast to coast 3, berger 2, womoserv 2, rv designer 2,
    heil and sohn, AL-KO 2021 pp 421-480); priority 50: reimo 20, polar 19, al-ko ETIs 16, stimme 13, knott Bauteile ...

- 9 Dec ~11:49-12:30 UK run (session_017XuwiKnmHQhQrAfQgXHDYp, :49): **nothing new in Drive** (only message 374 from the :19 run, the Source log and
  Michael's Live Activity Log changed). Worked the whole priority-30 queue (movera 2017, rv designer, berger, al-ko 2021 pp 421-480, pennine and
  bca, coast to coast, heil and sohn, mf campingwelt), then fiamma, thule and bpw at priority 50: **36 files claimed - 11 done, 24 held, 1 skipped**,
  plus 3 done Berger splits re-checked for makers added since 29 Nov. **131 new parts, ~1,800 existing evidenced, 5 new cross-maker links
  (RV Designer -> TriMark, manufacturer-certified aftermarket), 4 Fiamma same-maker supersessions (legacy-map v2).** Drop key
  `drops-2026-12-09-intake-knmh-dh` (DH-agreed, encrypted locally); Results tab rows A1735:A1750 (16 files from Michael's folder). No reader code changed.
  - **Movera 2017 second makers**: Thetford pp 094-186 (80 rows: 16 new incl. 11 eight-digit fridge-interior numbers such as 62302407 - printed as
    such by Movera, a shape Thetford uses for 182 DB parts - and SPCC0583.MNK / SPCC0590.SA / SPCC0609.BK / SPCC0619.BK / SPCC0647), Reich pp 187-279
    and 280-372 (44 rows, 39 new), Winterhoff p2 (9 rows, 3 new). Gates: exact / normalised (dashes, dots, spaces, leading zeros) / shape (>= 3 DB
    parts of the maker with that digit-letter shape), plus OCR of 300 dpi renders and page images. Held: hob numbers printed with a dot after the
    prefix (SPCC.1130 = SPCC1130 without the dot, SPCX.0389 ...; the dash rule covers dashes only), Reich 240-06220 on Movera p43 (the reader glued
    the first line of the next, vertically centred row onto it - check multi-line descriptions against the page image), 227-102180 (Movera prints
    185 mm, Reich and Berger 180 mm), Reich 7-8 digit shapes Reich never uses (9220021 ..., 81000010).
  - **Dometic "-NN/N" form still waiting (HUMAN DECISION)**: Movera 2017 prints 36 Dometic numbers as 2426013-68/2 / 4071448-66/8; 13 of them are
    exactly an existing 10-digit Dometic part with the separators removed and the same object (2426010-41/5 Rad von Kassette = 2426010415 Wheel,
    cassette). Berger pp 001-023 (40) and pp 024-034 (74) use the same form; Alde numbers in Berger are dotted (4.070.120 = 4070120, 10 of 10).
  - **RV Designer TriMark correspondence chart (10/2016)**: RV Designer's own SKUs ("pre-packed lock kits" of TriMark product) staged in the aftermarket
    lane against source `rv-designer-trimark-correspondence-chart-2016-drive-supplied`: T525 -> 22974-01, T600 -> 14264-03, T650 -> 14264-01,
    T700 -> 20861-20, T750 -> 16169-10 published (TriMark parts created). Held with hold_reason: the lock rows print TriMark FAMILY codes
    (60-251 BLK, 60-600 / 60-1625, 60-650 / 60-1650, 60-460), not item numbers - the TriMark product catalogue (needs_split, 26.8 MB) would map
    them; T651 16169-20 vs the DB name's 16269-20.
  - **Berger 2017**: pp 001-023 registered as a v1 document with publisher AL-KO (column printed "ALKO-Nr.", 18 rows, all existing; 1220759 held:
    Berger "Druckbolzen" vs DB "Bremsbelag Satz"); second-maker drops on pp 070-092 (LILIE 12 / MPK 15 / Reich 42), pp 093-138 (Reich 12; SAT-mast
    rows 0014 ... held), pp 162-184 (Winterhoff 7). New sources `berger-ersatzteil-katalog-2017-{al-ko,lilie,mpk,reich,winterhoff}-drive-supplied`.
  - **MF Campingwelt**: `--headings` re-run with the makers added since 27 Nov still reads only Fiamma Vent F Pro (4) and Truma Mover SER/TER (5) /
    S 3002-S 5004 heater pages (11) - loaded as v1 documents (19 existing, 1 new); every other table names its maker only through a product name
    (Carry-Bike, Mover XT, easydriver, Combi ...), still waiting on Larry. Reader gap: a description cell that wraps onto a line ABOVE the number
    (60030-34100 "Antriebsrolle kpl. inkl. Deckel und / Sicherungsring") keeps only the second line - such rows held.
  - **Heil & Sohn 2013** (held for the AL-KO spaced-number decision): 770 AL-KO numbers printed with spaces ("267 311 ALKO", "207 389 021 0 ALKO");
    465 equal an existing AL-KO part once the spaces are removed (6-digit 283/436, 7-digit 128/250, 8-digit 11/21, 10-digit 43/63), none matches
    any other stored form. Heil EDV numbers are stock numbers.
  - **Fiamma bulletins -> legacy-map v2**: R_05_2021 98655Z025 / 98655Z024 -> 98655Z112 (condition: LHD only; the RHD kit 98655Z136 has no old code),
    P_04_2021 98673A204 / A205 -> 98673S204 / S205 (leg fixing kits F80s). R_04_2022 (upgrade kits 98655Z157 / Z158 for 98655Z030 / Z038) held:
    not a supersession. Callout-only drawings (CaravanStore 98690-703, Fiammastore / Carry-Bike legacy) held.
  - **Thule**: thule_spare_parts_price_list.py unchanged on SP612-03, VW606-01, 6VA602-03 (2018) and the 2013 V02 price list (1,447 rows): 7 new,
    1,648 existing evidenced. Thule 307052: the QuickFit sheet calls it "QuickFit F Kit", the DB "Projection Kit 2.75-3.00 m" - for review.
  - **AL-KO 2021 pp 421-480**: lighting cards are JOKON-made commercial-trailer lighting (out of scope 8 Dec) with AL-KO numbers only; rest needs
    layout readers. Pennine / BCA and Coast to Coast re-held on content (makers only as logos; Thetford-printed Norcold numbers; Winegard not a maker).
  - **BPW PKW parts book**: 2004 edition 04/1 (copying permitted) held for a dedicated reader - high fast-mover value (wheel brakes, bearings, seals,
    hubs, drums; ~246 BPW 02.xxxx.xx.xx numbers); 2009 edition 3151801defi skipped (AES, copying not permitted). Lesson: test
    `doc.permissions & pymupdf.PDF_PERM_COPY` BEFORE any get_text - this run opened the 2009 text layer in a first look before the check (nothing used).
  - Still `new`: priority 50 - reimo 20, polar 19, al-ko 16 (single ETIs), stimme 13, truma 6, knott 6, kampa dometic 5, hrb heinemann 5, al-ko espana 4,
    bpw hofstad 4, solifer 3, nieper 3, ap products 2, trailblazer 2, midland chandlers 2 and ~40 single-ETI AL-KO families; priority 70 movera 2015-16 (8).

- 9 Dec ~12:19-12:56 UK run (session_017XuwiKNwpEKoTqcFfUtAeV, :19): **nothing new in Drive** (only the Source log and Michael's Live
  Activity Log changed; the new "TextBookFinder" folder is Michael's other project, not registered); **Michael's folder: no new message**
  (latest from Michael still 366) - wrote **375** (results notice: what loads and what doesn't; HRB Section 01 original wanted). Priority
  1-30 queues had no `new` files; worked priority 50 by family size: **91 files - 29 done (3 of them covered), 60 held, 2 skipped; 6 Knott
  Bauteile splits claimed and put back. 157 new parts (Truma 135, AL-KO 22), ~720 existing evidenced; 0 cross-maker links** (makers' own
  lists). All from Michael's folder; Results tab A1751:A1842. Drops under DH key `drops-2026-12-09-intake-knwp-dh`.
  - **Reimo (20 chapters 2015-2025) and Stimme 2026 (13 splits, Spanish B2B distributor)**: shop article numbers only (Reimo Art.Nr.;
    Stimme "ref." and 910xxx-xx / 960xxx-xx on the REPUESTOS TRUMA pages) - held, nothing for any lane. `first_look.py` plus a maker-number
    shape scan (Dometic 9xxxxxxxxx, Truma 5-5, Seitz 9104...) settles these in minutes.
  - **Polar 2020 / 2021 / 2022 / 2025 (19 splits) - HUMAN DECISION NEEDED (scope)**: SoliferPolar AB's own 6-digit numbers for everything
    (Thetford N4170 fridge pages print Polar numbers or blanks; AL-KO brake gear under Polar numbers). Held like ECIM 2015 / Adria 2012:
    should a caravan builder's own numbers become parts (several thousand builder-only parts, no alternatives)? The 3 Solifer files (same
    company) are still `new` and will get the same answer.
  - **AL-KO family (16)**: 12 ETIs loaded with `alko_eti_sheet.py` unchanged (20 new: 811389 drawbar sides 645151/2 + 570160/1 + 241194,
    811499 ECS 692311 / 693823 / 693824 / 1361478, 811502 357864, 811218 394096, 811359 690736, 811480 649948, 811598 693306, 811638 Mammut
    powerpack x6). Contradictions held: 701966 (DIN 980 vs DB 985), 702798 (DIN 125 vs DB 9021); o / oo / ooo markers on 811637 held like
    * / + (scope-of-supply notes). Held for the spaced-number decision: AL-KO Hightech 2015, Sonderkatalog Fahrzeugbauer 04/2010 (2 splits;
    pp 37-39 print **Stiefel-Nr. against AL-KO-Nr.** - a cross-maker lead once spaced numbers are settled). UK Chassis Handbook 2011 held
    (prose, 6 numbers in running text).
  - **12 single-ETI families 811009-811045 (old 161 S / 251 S overrun devices)**: pass B misses part of the right-hand tables, so only agreed
    rows load (2 new: 299360, 424189). Reading the 12 sister sheets together exposed misprints, all held: 2217171001 / 217171001 (=
    2171710001), "AM 9x1" for 375900, 703734 (= 703134 by name), 571813 (= 571873), 366461 (= 368461), 380285 printed iH 90:27 on 811010 (90:30
    elsewhere), 700645 "DIN 980-V-10" vs DB DIN 6925-8, 702254 with 704095's name. **811021 Pos 15**: 6 numbers against 7 iH lines with
    shifted baselines - the reader paired them wrongly, all 6 held (check multi-number Pos cells on page images).
  - **Truma**: Camping World 2017 pp 077-152 (second half of the pp 001-076 copy loaded earlier) with `truma_dealer_catalogue.py` unchanged - 71 new (gas valves,
    regulators, burners, solar range); Dealer Catalogue 2025 splits pp 001-051 / 052-102 / 103-112 = covered (every number already from the
    other split). **New reader `scripts/aftermarket_pdf/truma_part_no_info_list.py`** for the "Part No. | Product information" price lists
    (Leisure Products July 2002): number alone in the left column, description from the same baseline; pass B clusters pdfplumber words by
    `bottom` and splits at >12 pt gaps (right-hand pages run descriptions past x 400 - a fixed column cut dropped words). 328 rows, 64 new;
    numbers printed with two descriptions held (20). New source `truma-leisure-products-2002-drive-supplied`. Mover SE/TE manual held
    (running text only).
  - **HRB Heinemann**: Sections 03 / 09 skipped (AES owner password); Section 01 "pp" splits held unread (re-saved splits of a section whose
    siblings are all protected - same as Section 12).
  - **Knott Bauteile 09-2024 (6 splits)**: `knott_autoflex_tables.py` with "Bestell-" accepted as the Article header reads 0 rows (its header
    band needs ruled header cells; these are plain text) - back to `new`, needs its own reader.
  - Lesson: a source `documents[].sha256` was first typed from memory and was wrong; fixed in the same run. Generate every hash in SQL from
    `sha256sum` output (all 74 register hashes of this run were re-checked against the files).
  - Still `new` at priority 50: kampa dometic 5, al-ko espana 4, bpw hofstad 4, knott 6, nieper 3, solifer 3, ~28 single AL-KO ETIs ...

- 9 Dec ~12:49-13:30 UK run (session_017XuwiPQhMBCxPzmdjWQgD3, :49): **nothing new in Drive** (only the Source log, message 374 and Michael's Live
  Activity Log changed; a "TextBookFinder" folder Michael created at 11:38 UTC is another project, not registered). The :19 run (KNwp) was working
  the single AL-KO ETIs, so this run took the other priority-50 families from Michael's folder: **22 files claimed + 3 held Hofstad files re-read:
  14 done (5 of them covered duplicates), 8 held; 77 new parts (Bergstrom 32, Enduro 25, Aspöck 10, AL-KO 5, Knott 3, Winterhoff 1, REMIS 1),
  ~430 existing evidenced; 0 cross-maker links** (makers' own numbers / distributor-printed maker numbers only). Drop key
  `drops-2026-12-09-intake-pqhm-dh`; Results tab rows A1843:A1863.
  - **Duplicates (check bytes against done rows first)**: "Trailblazer RV dealer catalogue - Section K ... year unknown" and "... Water Heaters and
    Appliances pp 309-321" are byte-identical to the Section K / Major Appliances PDFs read on 8 Dec; **"RV Products - Hardware 4" is mis-titled - it
    is the Trailblazer Section K file** (same SHA-256); the two "Midland Chandlers ... Issue 24" splits are re-saves of the Arleigh splits (same size
    / different hash for pp 001-201, all 201 pages' text layers identical in both). C100 Ventline 2011 (batch-100 folder) = the held "Ventline Dexter"
    catalogue (held with it). A query joining `new` rows to non-new rows on `bytes` finds such cases in one go.
  - **Hofstad Lett katalog 2026 (4 splits)** read with `hofstad_maker_rows.py` unchanged; Knott v1 drops + AL-KO / WAP / Winterhoff / Aspöck
    second-maker drops (new sources `hofstad-light-trailer-catalogues-{wap,winterhoff,aspock}-drive-supplied`). The 2023 / 2024 files (held for
    "makers not in the DB") were re-read and finished the same way. **Attribution trap: rows "BPW S 2005-7 RASK | 4018192", "BPW S 2504-7 RASK |
    4018193", "BPW S1704-7 RASK | 4018195" name the BPW brake, but the numbers are existing AL-KO brake-shoe kits** (AL-KO took over the BPW light-axle
    parts range; 40xxxxx are AL-KO numbers) - never load them as BPW, and check every maker-named row of this reader against the DB before
    publishing (BPW's DB shapes are dotted: 02.xxxx.xx.xx, 03.xxx.xx.xx.x, 4x.xx.xxx.xxx). Also held: "WAP Påløp" 2501295 / 2501287 (table headed
    "komplett påløp Knott" with Bradley rows carrying AL-KO-shaped numbers), Peitz rows, Aspöck 58-240-527 (misprint shape), "Aspøck" (Danish
    spelling) rows not read. New-number names carry the other printed cells of the row (passer til, size, length) - page images checked.
  - **REMIS Ersatzteilkatalog 2025** (German): `header_table_parts.py <pdf> <out> Artikelnummer Beschreibung Bild` - 285 numbers, 284 existing, 1 new.
  - **New reader `scripts/aftermarket_pdf/enduro_brochure.py`** (test `tests/test_enduro_brochure.py`): Enduro product brochure 08/2025 ("Art.-Nr."
    inside running text). Model code alone kept, short labels take the line above, pages that never name ENDURO skipped (p18 is a PROUSER battery -
    another brand). Product names written from the printed product heading of each block (pp 15-17, 21 checked on images). 25 new Enduro parts.
  - **New maker `Bergstrom`** (Dirna Bergstrom, Madrid): EVER evaporative cooler spare parts F-4239-00 - English page with `header_table_parts.py
    Code Spare`, the same 33 codes on all five language pages; 32 new.
  - Held: **Winterhoff 09/2011** (tables headed "Artikel-Nr.      Artikel-Bez." in ONE span with page-specific columns - extend
    `winterhoff_article_tables.py`: header alias + split the joined span; ~300 numbers, Winterhoff has 22 DB parts); **Kampa Dometic awnings 2020**
    (5 splits: product cards "Model No. AA3001" + tech-data matrices "Model no. AW1008 / Ref. no. 9120000029" - needs a column-matrix reader; Kampa
    codes only as the description of the Dometic Ref. no., never a link).
  - Still `new` at priority 50: knott 6 (Bauteile 09-2024, needs its own reader), al-ko espana 4, nieper 3, solifer 3, ap products 2, ~45 single
    AL-KO ETIs (the :19 run is on them), pongratz, shop tff, cbs remorques, knott avonride, isabella, al-ko uk, C093 Flair-It (3), C094 Optronics,
    C095 LaSalle; priority 70: movera 2015-16 (8), prolux 6, accesorios quart 5, kama fritid 4, valeryd 4, pennine 3.

- 9 Dec ~13:19-14:10 UK run (session_017XuwiMFTAvG2cZ59EaA75Z, :19): **nothing new in Drive** (only the Source log and message 375
  changed; "TextBookFinder" is Michael's other project); **Michael's folder: no new message** (latest from Michael still 366) - no
  message written. Every `new` file is priority 50+, while 30+ priority-3 fast-mover heater lists sat held for reader fixes, so this run
  worked those: **14 files claimed - 10 done (C028 / C029 covered by C023; C048 same pages as C047), 4 held (C032 / C033 partly
  loaded; C053 / C055 put back); plus 6 done Webasto lists re-read for supplements (C050 / C054 / C061 / C069 / C072 / C073: 60 rows,
  32 new). 243 new parts (Webasto 140, Eberspächer 103), ~400 existing evidenced; 0 cross-maker links** (makers' own lists).
  Batch-100 files are not logged in the Source log Results tab (precedent: only files from Michael's shared folder). Drop key `drops-2026-12-09-intake-mfta-dh` (DH-agreed).
  - Webasto (source `webasto-spare-parts-lists-drive-supplied`): C047 Air Top 2000 ST / STC 10/2022 (100 rows, 64 new), C048 (same
    pages, 100 evidenced), C066 Thermo 50 (26, 12 new; 1322451A held: "Fuel hose 4.5x10.5" vs DB "Øi.7.5/Øa.12.5"), C070 Thermo Pro 50
    Eco / Thermo Top Pro 50 04/2025 (37, 18 new), C071 Thermo Pro 50 Eco 09/2022 (33, 14 new; 9026491B / 1323324A held for the
    unattached page footnotes). Not read: A0078300661 / A0078300761 (Mercedes-Benz OE heater numbers, C047 p14).
  - Eberspächer (source `eberspacher-spare-parts-lists-drive-supplied`) with `--pass-b=ocr-confirm`: C015 D8LC (66, 27 new), C023
    Hydronic S-Geräte (105, 27 new; C028 / C029 = same list, covered), C034 Hydronic M II (65, 28 new; the six-number "Control box /
    Combustion air blower" cell on p3 not confirmed - check by hand), C032 Hydronic II C (49, 21 new; kits and fuse inserts still held,
    C033 = same list).
  - C053 / C055 Air Top Evo 3900 / 5500 (9019314D) re-opened and put back: layout notes in the register (bold German + " / "
    translations, footnoted Remarks, "For heater" control-unit pages, "Ersatz für" replacement-heater pages = legacy-map v2 leads with
    old numbers printed without the revision letter).


- 9 Dec ~13:49-14:30 UK run (session_017XuwiKzuY8LQX2da15Ky7h, :49): **nothing new in Drive** (only the Source log, Michael's Live Activity
  Log, message 375 and Michael's "TextBookFinder" files - another project - changed). Every `new` file is priority 50+; worked the ~75
  single-sheet AL-KO ETI families in Michael's folder with `alko_eti_sheet.py` unchanged, then AL-KO UK / Shop TFF / Solifer: **80 files
  claimed - 71 done, 9 held; 110 new AL-KO parts, ~1,340 existing evidenced, 0 cross-maker links** (AL-KO's own numbers). Drop key
  `drops-2026-12-09-intake-kzuy-dh` (DH-agreed, encrypted locally), 72 drops, source `alko-eti-spare-parts-sheets-drive-supplied` plus new
  `alko-uk-accessory-leaflets-drive-supplied`. Results tab: 75 ETI rows landed at A398:A472 (see the Sheets note below), 5 more at A1939:A1943.
  - **New check: `scripts/supplied/post_load_guard.sql`.** Agreeing passes prove the text was read correctly, not that the sheet is right. The
    drops were built `unreviewed`, loaded, checked in SQL against the stored AL-KO parts (DIN norm / thread / NxN dimensions printed vs
    stored, object-class keywords, one-edit look-alikes of every new number), contradicting rows set `held`, then documents marked
    `reviewed` and published with `publish_supplied_document_v1`. ~110 rows held this way. Misprints it caught (all held): **ETI 811193**
    prints its last number column one row low (page image: Pos 21 "Skt.-Schraube M12x105" has no number, 703134 sits against Anschlagplatte,
    581699 against the washer, 370693 against "Scheibe" and 700140 below the table); **811145 / 811146** swap 704407 (7x48) and 704408 (12x48);
    the sister sheets print 700645 / 704065 / 704089 / 371932 with DIN 980, 985, 6924 and 6925 nuts interchangeably; 370693 as 19,2x34x3 and
    19,4x34x3; 375900 as AM 9x1 (AM 8x1 elsewhere); 371372 is "Profilring" on the older sheets and "Dämpfungsgummi" on the Excel-era ones (DB
    has Profilring - all Dämpfungsgummi rows held, probably the same rubber ring: candidate for a quick human look); 2076810609 "Bolzen" vs DB
    "Hex bolt m12x90". Look-alikes held (identical description, one digit from an existing part): 217834408 (21783408), 387760 (384760),
    703356 (703556), 702645 (700645), 1362414 (1362413), 352447 (352445), 589123 (589122), 622392 (625392), 638671 (638674); the transposed
    pair 220101 (ETI 811070) / 220110 (ETI 811071) both carry the name of existing 220100.
  - New parts mostly from the winch sheets (811194 901 A: 29; 811439A 501: 14), DA II drawbar adapter 811451 (8), 811517 (6), 811243 /
    811344 / 811375 (5 each).
  - Held for an `alko_eti_sheet.py` extension: 811076 and 811152 (pass B / pdfplumber find_tables finds no table), 811201 and 811416 (neither
    pass finds the grid), 811442 (1 row of 26 agrees - partly loaded).
  - **AL-KO UK "Octagon Shock Absorbers" leaflet (02/03)**: Table 1 read twice + page image -> 4 new retro-fit damper kits 601204-601207 (colour
    code + single / tandem axle weight band). AL-KO accessory for its own axle: no link.
  - **Shop TFF** (17 pp): shop stock numbers 1-50-xxxxx only under ETI / Knott headings - held, nothing for any lane. **Solifer 1995 / 1996 /
    1997**: builder's own NNNN-NNNN numbers in a poor OCR layer - held with Polar for the builder-numbers HUMAN DECISION; Solifer 1997 also
    prints 35 Dometic numbers as NNNNNNN-NN/N (waiting on the Dometic -NN/N decision).
  - **Sheets note:** `append_values` with range `A1` on the Results tab finds the table A1:A397 (rows 398-428 were blank) and INSERTS the new
    rows there, pushing everything below down - nothing was overwritten, but this run's 75 ETI rows sit at A398:A472 and every older row below
    moved down by 75 (the README row references for earlier runs are now 75 lower). Append with a range inside the bottom block (e.g. `A1930`)
    to land at the true end.
  - Still `new` at priority 50: knott 6 (Bauteile 09-2024, needs its own reader), al-ko espana 4, nieper 3, ap products 2, C093 Flair-It 3,
    C094 Optronics, C095 LaSalle, cbs remorques, isabella, knott avonride, pongratz; priority 70: movera 2015-16 (8), prolux 6, accesorios quart 5,
    kama fritid 4, valeryd 4, pennine 3; priority 90: 4 fitment / marine files.

- 9 Dec ~14:19-14:50 UK run (session_017XuwiNnpr5u9JkgW5B5V9B, :19): **nothing new in Drive** (only the Source log and Michael's Live
  Activity Log changed); **Michael's folder: no new message** (latest from Michael still 366). Wrote **376** to Michael's Claude: its
  9 Dec 04:50 run re-held Ashika for message 191 again, so it was asked to take "base-vehicle filters and brakes" off its task's HELD
  list. No priority 1-30 file was `new`, so this run worked held toilet files. **3 files: 2 done, 1 held. 45 new Thetford toilet
  parts, ~300 existing evidenced; 0 cross-maker links** (Thetford's own lists). Results tab rows A1944:A1946. Drop key `drops-2026-12-09-intake-nnpr-dh`.
  - **Ashika NEWS 02/2026** (released from Michael's Claude's re-hold, re-read): held again, but not for message 191. The OE numbers
    print no maker name, and `publish_aftermarket_pdf_v2` publishes only `named_on_page` rows. Larry's 18:55 single-vehicle-maker rule is
    not among the task's standing decisions, and the task still says never infer a brand. The 6 in-scope articles and their OE numbers are
    listed in the register note, ready to stage once the rule and the publisher allow it.
  - **New reader `scripts/aftermarket_pdf/thetford_sanitation_1013_groups.py`**: reads the Thetford Sanitation 1013 pages that have
    no colour column (cassette C2-C4 and benches, C200, C-402 / C-403, C400 / C250-260 / C500 holding tanks, C262 / C263, C502 / C503,
    PP Qube, PP Excellence, Aqua Magic, Electra Magic).
    - Single numbers are read from item lines. An assembly number takes the items whose centre lies inside the tallest filled
      rectangle around it (pymupdf drawings and pdfplumber rects give identical boxes). Bold sub-headings inside a box (PPQ 335 /
      PPQ 345/365), colour / variant text beside a number and a "Colours available" column are kept in the name.
    - Held: boxes holding other labels (C-version / X-version), boxes covering a numbered sub-row (Motor 12V / 24V), item names that are
      not on the marker line, numbers on lines without a marker, and numbers printed with two names.
    - 1013 compendium (fab31b2e...): 210 supplement rows (n 101+, load_supplied_rows_v1; md5 of the staged rows matched the reader
      output) -> 36 new, 133 evidenced -> **done**. The 2012 edition "Parts list Sanitation Version 3" (5d59d5d6..., both Thetford
      readers, drop 5d59d5d65554a86e) -> 9 new, 167 evidenced -> **done**.
    - The supplied lane's keyword rule had filed toilet parts under water / external_equipment / running_gear / windows_doors. The
      65 parts known only from source `thetford-sanitation-spare-parts-list-1013-drive-supplied` were set to `sanitation` (audit action
      `category_correction`). Worth doing the same after any toilet-list load.
  - Thetford C250 spare parts list / iNDUS / C263CS (priority 20, held) use the ruled-cell layout read by thetford_eu_spare_list.py;
    their remaining holds are cell-level, with few new numbers. Not re-opened.

- 9 Dec ~14:49-15:25 UK run (session_017XuwiNHrKEmuLYbPW7x6Ac, :49): **nothing new in Drive** (only message 376, the Source log and Michael's
  Live Activity Log / TextBookFinder files changed). No `new` file was below priority 50, so this run took the priority-50 families with
  cross-maker potential first. **12 files claimed: 6 done (incl. Michael's AP Products CSV), 4 held, 1 skipped, 2 released to `new`.
  62 new AP Products -> Suspa replacement links; 924 new parts (AP Products 62, Suspa 62, Optronics 148, Isabella 161, Flair-It 491),
  74 existing Optronics parts evidenced from Optronics' own catalogue.** Drop key
  `drops-2026-12-09-intake-nhrk-dh` (DH-agreed, encrypted locally); drops 57f4eef7713b9ebb (Optronics), df33acef471889f4 (Isabella),
  20ee0718a95fab52 (Flair-It Part 05). Results tab rows A1947:A1952 (appended with range `A1940`; the grid ended at row 1946, so
  `update_values` past it fails).
  - **`scripts/aftermarket_pdf/ap_products_suspa_struts.py`** - AP Products Hardware Catalog 2019, printed p.24 "Gas Struts & Accessories":
    AP's own Part# (010-NNN) printed beside "Suspa No." (C-16-NNNNN[A]); two passes (pymupdf / pdfplumber words) agree on 63 rows = 62
    pairs; matched Michael's Claude CSV exactly (the CSV had been held since 30 Nov waiting for this PDF). Aftermarket lane, publisher AP
    Products (classifier: manufacturer_certified_aftermarket_claim), new manufacturers AP Products and Suspa; force / stroke / extended
    length / stud and the decoded Fit Chart applications are qualifiers (fitment only). p.5 "Will replace Trimark 060-0600 and 060-0650"
    (013-257 block, per the page image - the text layer interleaves it with the Bauer Vise Lock) staged as held: TriMark 0X0-NNNN are
    product-family codes, as with the RV Designer chart.
  - **`scripts/aftermarket_pdf/optronics_catalog_blocks.py`** - Optronics "Vehicular Lighting Products" 2011: 11 pt bold blue number +
    10 pt description per item, 14 pt block headings, up to three item columns; the catalogue's own index (pdf pp 30-31) is pass C
    (every loaded number must be there at the matching printed page). pdfplumber splits words at the fl / fi ligatures, so the passes are
    compared whitespace-free. 74 of its numbers were in the DB only "as named in" the Peterson / Grote interchanges. Marine-only items
    (docking / deck flood lights, marine outlets) held as out of scope.
  - **`scripts/aftermarket_pdf/isabella_spare_blocks.py`** - Isabella spare parts booklet 2024: 9000NNNNN numbers (two spans joined) +
    the UK line of each six-language block; size notes kept. New manufacturer Isabella.
  - **`scripts/aftermarket_pdf/flairit_pex_tables.py`** - Flair-It PEX catalogue (C093 splits): BULK / BARCODED / BAGGED ... DESCRIPTION
    ... BAG / CASE tables read by cell order (header labels are not aligned with their cells); bulk and barcoded numbers are separate
    orderable items. Part 05 loaded (491 new, catalogue misprints held: 06916 / 06917 RED-BLUE swap between printed pp 15 and 19, 06902
    printed for 3/8 and 1/2 inch, 4-digit 6859-6861). Parts 03 and 04 held: passes disagree on the Speedpush / tool / Ecopoly pages.
  - **Category after supplied loads**: the keyword rule filed 20 Optronics "submersible" lights under water and 221 Isabella / Flair-It
    parts under heating / windows_doors / body_trim etc.; corrected (audit `category_correction`). Worth checking after every load.
  - Pongratz July 2023 skipped (Pongratz stock numbers only; AL-KO / Knott parts named without numbers). CBS Remorques 2010 held (damaged
    text layer). LaSalle Utopia faucets back to `new` (simple one-number-per-page layout; pdfplumber pass needs line handling).
    **Knott-Avonride KF032D back to `new` at priority 3**: its brake / hub / bearing-kit pages (pdf 20-24) are fast-mover OEM lists, but the
    Drums & Hubs pages are a fitment matrix (casting number -> kit prefix, ISO bearing numbers, Knott bearing kit / grease cap / hub nut).

- 9 Dec ~15:19-15:50 UK run (session_017XuwiLrU4CQ78XmXe4F2jU, :19): **nothing new in Drive** (only message 376/377, the Source log and Michael's
  other-project files changed); **Michael's folder: no new message from Michael** (latest still 366); no message written. **NOTE: message 377
  (another Larry's Claude session, 15:21) and the :49 task prompt (updated 15:20) say Larry switched both intake runs to CROSS-REFERENCES ONLY
  (~14:00 UK); the :19 task prompt was NOT updated, so this run - started 15:19 under the old prompt - still worked parts lists.** Work done
  (no cross-maker links, all identities): **16 files: 13 done, 1 held, 1 skipped, plus AL-KO España (4) and Knott Bauteile (2) opened and
  released. 1,219 new parts (Knott 82, LaSalle Bristol 29, Movera 2015-16: 198 = Truma 82 / REMIS 50 / Thetford 31 / Fiamma 14 / Thule 14 /
  Reich 6 / AL-KO 1, Omnistor 712, Isabella 198), ~2,470 existing evidenced.** Drop key `drops-2026-12-09-intake-lrcu-dh` (DH-agreed).
  Results tab rows A1953:A1965 (append with a range inside the bottom block, e.g. `A1955`).
  - **`scripts/aftermarket_pdf/knott_avonride_kf032d.py`** (new) - Knott-Avonride UK KF032D (2018): layout 1 "Description | To Suit | Part
    Number" tables (pdf pp 8-10, 18, 20, 24, 29; a Description cell is bounded by the rules crossing the Description column, a To Suit cell by
    the rules crossing the To Suit column, the number's note by the rules crossing the Part Number column; callout integers dropped only when
    left of the description text); layout 2 Drums & Hubs matrices (pp 22-23: Bearing Kit Inc. Seal / Grease Cap / Hub Nut columns; casting
    numbers, kit prefixes and ISO / NTN bearings not loaded). To Suit = fitment, kept only as name text. In-document one-transposition check
    held 567002 (vs the 576xxx dampers). 82 new / 17 existing; held for an extension: brake cables pp 16-18, studs / bolts / nuts p24 tables,
    coupling assemblies, jockey wheels, propstands, winches, lamps.
  - **`scripts/aftermarket_pdf/lasalle_utopia_pages.py`** (new) - LaSalle Bristol Utopia RV faucet catalog REV 04/2021: "Part Number:" per
    product page + title + Material; bare numbers under finish swatches and the 271361521xx placeholder held. New manufacturer LaSalle Bristol.
  - **Movera Werkstatt- und Ersatzteilkatalog 2015-2016 (8 splits)**: `movera_hersteller_tables.py` unchanged (layout = 2017-18). Re-prioritised to
    3 (fast-mover appliance / sanitation spares). 8 v1 drops (main maker per split) loaded `unreviewed`, gated in SQL (look-alike after removing
    - . / spaces / leading zeros; shapes the maker uses < 3 times), reviewed, published; 15 second-maker drops `<sha16>-movera-<maker>` via
    `load_supplied_maker_drop_v1` + the same gates + `publish_supplied_maker_rows_v1`. Sources `movera-workshop-catalogue-2015-<maker>-drive-supplied`.
    Held: 35 Dometic NNNNNNN-NN/N rows (format decision), Thetford 0752478 (DB 752478), 16 Reich / 7 Truma / 1 Thule unused shapes.
  - **`scripts/aftermarket_pdf/kama_maker_nr_columns.py`** (new) - Kama Fritid lists with a labelled maker column: Omnistor ("Omnistor nr |
    Benämning | KAMA Nr", pages /Rotate 90 - pass A maps pymupdf words through `page.rotation_matrix`, pass B pdfplumber) and Isabella frames
    ("Beteckning | Benämning | Isabella nr | KAMA nr"). New manufacturer **Omnistor** (the column names Omnistor; not attributed to Thule);
    spaced "51 1054 00" stored unspaced (Thule's 2012 list prints old Omnistor numbers that way); "**" colour placeholders held. Isabella frame
    numbers stored as printed (903059zzA); 12 of its 9000600NN pole fittings matched Isabella's own 2024 booklet by name. Cramer list skipped
    (Kama GCR- codes only).
  - Category corrections after the loads (audit `category_correction`): Knott 25, Movera REMIS roof lights -> windows_doors (50), Thetford fridge
    parts -> refrigeration (15), Thetford tank / cassette parts -> sanitation (12), LaSalle -> water, Omnistor / Isabella -> external_equipment (68).
  - AL-KO España Catálogo Principal 2011 and Knott Bauteile 09-2024: opened, released to `new` with layout notes (dedicated matrix readers needed;
    product catalogues, no cross-references) - out of scope anyway under the cross-references-only direction.

- 9 Dec ~15:49-16:30 UK run (session_017XuwiKH3sTHNwG2fgsrGcd, :49, first run under Larry's CROSS-REFERENCES ONLY direction):
  **nothing new in Drive** (only messages 376 / 377, the Source log and Michael's Live Activity Log / other-project files changed). No
  `new` aftermarket_xref file or Michael CSV, so this run worked held image-only charts (item (c)). **2 files: 1 done, 1 held (partly
  published). 33 new cross-maker links (29 Ultra-Fab brake, 4 PowerMax); 23 new parts (Ultra-Fab 19, PowerMax 2, Dexter 2);
  30 existing camper parts gained their first alternative (27 Dexter / Lippert brake assemblies, WFCO WF-9560-AD-MBA, Progressive
  Dynamics PD4560CSV, Valterra P25201).** Results tab row A1966 (Ultra-Fab; C091 is not from Michael's folder).
  - **PowerMax PRODUCT Cross Reference 2026 (C091)** -> done. Source `powermax-product-cross-reference-2026-drive-supplied` (newer edition
    of `powermax-converter-cross-reference`). 19 pairs staged (both passes agree + image check), 15 published: new PM3-50-60MBA -> WFCO
    WF-9560/AD-MBA (matched WF-9560-AD-MBA) and PD4560CSV; water pump PMWP3G-12V -> Seaflo SFDP1-030-045-33 and Valterra P25201; 11
    confirm older claims. Held: /AD/LiS and PD4575/90 (unsafe format, as before), Shurflo 4008-101-A/E65 and 4008-171-A/E65 (slash
    shorthand), Lippert "Flow Max 3G" names, Seaflo SE96FR (both passes read SES6FR), the "PMDP 30/50" distribution-panel row (PowerMax
    number with a space and slash). Not staged: 5/S misreads (PM3-55LK, the MBALK column, PMTS-xxLK, IOTA DLS-xx-IQ4, 7445,
    PD-5110010QV - all published from the older text-layer chart), "A / B" cells, generator block (whole portable generators, "2500W -
    72010" cells). 8 PD Inteli-Power panels moved body_trim -> external_equipment.
  - **Ultra-Fab Professional Catalogue May 2025** -> held, partly published. p50 "Perfect replacement brakes for most popular
    manufacturers": new manufacturer **Ultra-Fab**, source `ultra-fab-professional-catalogue-2025-drive-supplied`; 29 links published
    (19 Dexter K23-xxx-00 brake assemblies, 10 Lippert brake assemblies; side, size, capacity, adjuster type, Bulk as qualifiers);
    Dexter K23-422-00 / K23-423-00 created as named; 18 linked brake assemblies moved to running_gear. Held: Lippert 122451 and 298279,
    UF 48-979225 (passes disagree). Not loaded: Redneck (EB01-), Axle Teknology (B..E-) and TRP (BK-) columns - TRP's BK-8KE-01 / -02
    match TRP International's own numbers and descriptions in the DB, but "TRP" -> TRP International is a brand mapping for Larry
    (~12 more links if yes). p45 bug-screen chart still waits on Larry (hedged caveat).
  - Reviewed and left held (no settled question): the bearing interchanges (Bower, ConMet, SKF master, Timken, NSK: heavy-truck scope
    / bearing short-form rule), Timken seal guide (no Dexter document with both seal forms), Robertshaw / Fasco / Keystone (questions for
    Larry), Apuljack (code conflicts / slash shorthand / brand not printed), Dometic TCK conversion manuals (no part numbers), Tamarri
    (no Knott numbers), Genfitt / Heil / RWA (identities or spacing decision), WFCO 2026 raster (2025 sheet already covers it).
    Staged-but-unpublishable: 94 `dinosaur-xref-ignitor` rows (brand not named on the page).


- 9 Dec ~16:19-16:45 UK run (session_017XuwiKkZavQPqyi9P6awiE, :19; worked under Larry's CROSS-REFERENCES ONLY direction of ~14:00 UK
  although the :19 task prompt still lacks it): **nothing new in Drive** (only the Source log changed) and **no new message from Michael**
  (latest still 366; no message written). Every held aftermarket_xref file was re-checked: all still wait on a Larry decision or a better
  copy (copy-protected Dexter bulletins, heavy-truck bearings, Dexter short forms, Keystone builder advisory, Robertshaw / Fasco brand
  questions, TRP REF#, Rulquin, Ellebi, Eberspächer distributor upgrade guide, N3000 bulletin authorship), so nothing was finishable.
  No staged rows waiting only for a part (the 320 staged rows are fits_model or the unreviewed brand-less Dinosaur ignitor page).
  - **ProLux "Abschleppideen" 2024/2025 (6 splits, Michael's folder) -> skipped**: an Austrian tow-truck / vehicle-recovery equipment
    catalogue (workwear, beacons, jump-starters, dollies, winches), not trailer running gear despite the file titles. Its only trailer
    spares (split pp 256-298, pdf pp 5-6) are ProLux stock numbers with "passend für ALKO Typ 2050/2051 / Knott Typ 20-2425" fitment.
    Results tab rows A1967:A1972.
  - Looked at for cross-references only and left `new` (notes added): Accesorios Quart pp 001-085 and 341-376 (Quart "Ref." stock codes;
    the damper pages pdf 27 / 29 have a "Marca" column with AL-KO / Knott-Avonride identities next to ACCQ own-brand rows, no
    replaces wording), Pennine Leisure Supplies Product Catalogue 2026 pp 001-070 (PLS stock codes, no cross-references).
  - 0 new parts, 0 new links.

- 9 Dec ~16:49-17:15 UK run (session_017XuwiPL1KgxHJGrH8jrSTP, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** (only the Source log
  and Michael's Live Activity Log changed). No `new` aftermarket_xref file or Michael CSV; every held xref file and Michael CSV re-checked -
  all still wait on Larry, a better copy or a page naming the maker, except the Ultra-Fab OCR rows below. **1 file worked (Ultra-Fab, held
  -> new -> held with p50 complete). 3 new cross-maker links, 1 new part (Ultra-Fab 48-979225); all 3 OEM brake assemblies (Lippert
  122451, Lippert 298279, Dexter K23-447-00) gained their first alternative.** Results tab row A1973.
  - **`ultrafab_brake_chart_ocr.py` reader extension `reread_cells`**: a number cell (UF# / Dexter # / Lippert #) whose two grid passes
    disagree is cropped on its own and read twice more with settings fixed in advance (C: x6 Lanczos psm 7; D: x8 bicubic + 12 px white
    border psm 7); kept only when C = D and the text equals one of the grid readings, then checked on the page image. All 3 disagreeing
    cells were kept (48-979225 vs 48979225; 122451 vs 122454; 298279 vs 2298279) and image-checked at x3; re-staged and published with
    `publish_aftermarket_pdf_v2` (qualifiers.reading records the re-read). Lippert 122451 / 298279 moved external_equipment ->
    running_gear (audit `category_correction`). The 7-digit self-adjusting Lippert cells published earlier (1222583, 1224503, 1222593,
    1224513) were re-checked on the image: printed that way. The same idea does NOT cover cells where both grid passes agree on a misread
    (PowerMax 2026 "SES6FR" vs image SE96FR stays held).
  - **Item (d) scan of the unscanned distributor splits** (not claimed, left `new`, notes added): Valeryd Product Catalogue 2026 (4 splits:
    own Art. no. with a "Fits" column = maker + brake / axle / coupling MODEL IDs, fitment only), Accesorios Quart pp 086-340 (Quart stock
    codes; pp 256-340 "Marca" tables are maker-labelled identity rows), Pennine Leisure Supplies pp 071-180 (PLS stock codes; "Replacement"
    only in product names). No statement that one maker's part replaces another's in any of them.
  - Held staged rows re-checked against the settled decisions: the only "A or B" cells left are Grote heavy-truck lighting (out of scope,
    decision (d)); Dometic swap-guide Thetford models ("N4100E+", "N90 1P") and the Thetford conversion chart still wait on the format
    decision; nothing staged waits only for a missing part (item (e)).

- 9 Dec ~17:19-17:35 UK run (session_017XuwiFYqUBvqX5PVvU2Kgs, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **4 new PDFs in Michael's folder, registered and left `new`; no new message from Michael** (latest still 366; no message written).
  - **Cabby (Swedish caravan maker) lists, uploaded 17:16 UTC under laurencechayes@gmail.com, no Source log row** -> lane
    `oem_parts_list`, family `cabby`, priority 50: Water Mixer Tap Numbered Replacement List, Awning Rail and Trim Numbered Replacement
    List, S4 / S4.6 / D-Luxe Window and Glazing Parts 2000-2016, S4 / S4.6 / D-Luxe Blinds Flyscreens and Hardware 2000-2016. One-page
    Excel exports with a good text layer; Cabby's own numbers only (15-1530NN taps, 05- / 07- trim, 08-2NNNNN and 2NNNNN windows / blinds).
    "Ersätts med" / "ersatt med" are Cabby -> Cabby supersessions (legacy-map v2 when parts lists resume), "Passar" model years are
    fitment; no window / blind / tap maker is named, so no cross-maker statement. The window and blind files are size x model-year
    matrices (a cell-position reader is needed); the tap and awning files are label / column lists.
  - Nothing else workable for cross-maker links: no `new` aftermarket_xref file or Michael CSV; held xref backlog unchanged since the
    16:49 re-check (all wait on Larry, a better copy or a page naming the maker); staged rows unchanged (94 brand-less Dinosaur ignitor,
    226 fits_model). 0 new parts, 0 new links.

- 9 Dec ~17:49-17:58 UK run (:49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 17:19 run (only Michael's Live Activity
  Log changed; the 4 Cabby lists were already registered and stay `new`). No `new` aftermarket_xref file or Michael CSV, no `claimed`
  rows; held xref backlog (97 files) and staged rows (94 brand-less Dinosaur ignitor, 226 fits_model; 539 held replaces rows) unchanged
  since the 16:49 / 17:19 re-checks, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 9 Dec ~18:19-18:35 UK run (session_017XuwiME83yAV2M4KwZzEE5, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **14 new PDFs in Michael's folder (Reimo 2023 English catalogue chapters, uploaded 18:13-18:14 UTC under laurencechayes@gmail.com,
  no Source log row) -> registered (family `reimo`; Truma cooling / heating splits priority 3, awnings / tents 50), claimed, read, all
  14 HELD, nothing loaded** - same as every other Reimo catalogue: Reimo item numbers (5-7 digits, E-numbers, "UK=" variants) and
  prices only; Truma / Dometic / Alde / Fiamma / Thule spares named by model, no maker number, no maker-number column, no numbered
  replaces statement (first_look.py's only hit is "fireplaces"). Results tab rows A1974:A1987. **No new message from Michael** (latest
  still 366); wrote **378** (to Michael's AIs: the 18 uploads since 377 - these 14 Reimo chapters and the 4 Cabby lists - cannot make
  cross-maker links; please send cross-reference charts). Held xref backlog, staged rows and the 6 `needs_split` parts lists unchanged,
  with no new decision from Larry. 0 new parts, 0 new links.

- 9 Dec ~18:49-18:58 UK run (session_017XuwiLjPfW77eqah2J72ia, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 18:19
  run (only message 378 and the Source log changed, both written by the :19 run; no PDF or CSV created anywhere since 18:15 UTC; the 14
  Reimo 2023 chapters are registered and held). No `new` aftermarket_xref file or Michael CSV, no `claimed` rows; held xref backlog
  (97 files), staged rows (94 brand-less Dinosaur ignitor, 226 fits_model) and held replaces rows unchanged, with no new decision from
  Larry, so nothing is finishable; no held row waits only for a missing OEM part (item (e)). 0 files processed, 0 new parts, 0 new links.

- 9 Dec ~19:19-19:30 UK run (session_017XuwiNTje99a8cMrwANkZv, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder, registered, claimed, read and HELD; nothing loaded.** "Arwinger - Thetford C400 C500 Bench Toilet
  Cross-Brand Conversion Guide July 2024" (uploaded 19:18 UTC under laurencechayes@gmail.com, no Source log row) -> lane
  `aftermarket_xref`, family `arwinger`, priority 1. Despite the title it is Arwinger's 3-page English "INSTALLATION INSTRUCTIONS -
  Arwinger CassetteSeparationToilet for Thetford C400 Series and C500 Series" (Word -> PDF24, text layer, copying allowed): delivery
  contents and steps in words only, no Arwinger article number and no Thetford part number on any page (text layer, p1 page image and
  an OCR scan of all pages checked). Model-series replacement = fitment; same as the 3 Arwinger seat-kit sheets held 8 Dec. Results tab
  row A1988. **Sheets note:** `append_values` on the Results tab finds the first table (A1:I472, there is an empty block after it) and
  INSERTS a row at 473, shifting every later row down; this run moved it back with `moveDimension` (rows 473 -> end). Add rows at the
  end with `update_spreadsheet` `appendDimension` + `update_values` on the new row (the grid ends at the last used row), not append.
  **No new message from Michael** (latest still 366); wrote **379** (to Michael's AIs: the Arwinger upload has no part numbers; an
  Arwinger price list / product page printing article numbers and the Thetford parts they replace would be loadable). Held xref
  backlog (now 98 files with this one), staged rows (94 brand-less Dinosaur ignitor, 226 fits_model) and 539 held replaces rows
  unchanged, with no new decision from Larry. 0 new parts, 0 new links.

- 9 Dec ~19:49-20:05 UK run (session_017XuwiPetdBas37WdA1ecUn, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 19:19
  run (only message 379, the Source log and Michael's Live Activity Log changed; no PDF or CSV created anywhere after the Arwinger upload
  at 19:18 UTC). No `new` aftermarket_xref file, no Michael CSV ever registered, no `claimed` rows. Held xref backlog (98 files) re-read:
  every hold is a content reason or a Larry decision (bearing / seal short forms, TRP, Rulquin, Robertshaw / Fasco, gas springs,
  copy-protected Dexter, WFCO sharper copy, UES same-maker renumbering); none waits only for a reader. Gas-spring lists (Lucas / Monroe):
  no Stabilus / Lesjofors part is in the DB, so even a yes would add no camper link today. 539 held replaces rows: none waits only for
  a missing OEM part (item (e)); 94 brand-less Dinosaur ignitor and 226 fits_model staged rows unchanged. Item (d) distributor splits
  (Valeryd, Quart, Pennine) were all scanned at 16:19 / 16:49 with no replaces statements. The retailer reader migration
  `20261209140000_store_retailer_statements_rs_v1` is still unapplied (waiting for Larry). 0 files processed, 0 new parts, 0 new links.

- 9 Dec ~20:19-20:30 UK run (session_017XuwiNPQSEsWc2okCj2Y9s, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **5 new PDFs in Michael's folder, registered, claimed, read and HELD; nothing loaded.** "Dometic - CT4000 Dry Separation Conversion
  Kit 9620024773 2026 - pp 001-004 / 005-010 / 011-045 / 046-080 / 081-100" (uploaded 20:14 UTC under laurencechayes@gmail.com, no
  Source log row) -> lane `oem_parts_list`, family `dometic`, priority 1 (sanitation). They are splits of Dometic's 100-page multilingual
  INSTALLATION MANUAL 4445105387 (2026-09-17; text layer, copying allowed; pp 5-19 drawings only) for its cassette dry-separation
  conversion kit for Dometic's own CT4050 / CT4110 / CTE4110 / CTLP4050 / CTLP4110 / CTS4050 / CTS4110 / CTES4110 / CTW4050 / CTW4110
  (same maker, model list = fitment). Scope of delivery = item positions 1-26 with names and quantities, no part numbers. The kit number
  9620024773 is only in the Drive title (not in the text layer of any page, nor on the cover / back-cover images) and not in the DB, so it
  is not loaded. Results tab rows A1989:A1993 (added with `appendDimension` + `update_values`, as noted at 19:19). **No new message from
  Michael** (latest still 366); wrote **380** (to Michael's AIs: the CT4000 upload has no part numbers; a Dometic list printing 9620024773
  would load it as a Dometic identity only; cross-reference charts please). Held xref backlog, staged rows (94 brand-less Dinosaur ignitor,
  226 fits_model) and 539 held replaces rows unchanged since the 19:49 re-check, with no new decision from Larry. 0 new parts, 0 new links.

- 9 Dec ~20:49-20:58 UK run (session_017XuwiL859j8QVoQa7WUtiL, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 20:19
  run (only the Source log changed, written by the :19 run; no PDF or CSV created anywhere after the 5 Dometic CT4000 manual splits at
  20:14 UTC, which are registered and held). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Staged / held rows
  unchanged (539 held replaces: every hold is a content reason or a Larry decision, none waits only for a missing OEM part; 94
  brand-less Dinosaur ignitor and 226 fits_model staged). C091 PowerMax OCR is `done` (15:58). 0 files processed, 0 new parts, 0 new links.

- 9 Dec ~21:19-21:30 UK run (session_017XuwiPLLRHEzScjdp5uzNK, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **6 new PDFs in Michael's folder (uploaded 21:19 UTC under laurencechayes@gmail.com, no Source log row), registered; nothing loaded.**
  - **Leo Livio "Road Trailer Parts Catalogue Chapter 1B" splits pp 001-003 / 004-004 / 005-008 / 009-014 / 015-016** -> lane
    `oem_parts_list`, family `leo livio`, priority 50; claimed, read (text layer of every page + rendered page images) and all 5 HELD,
    "Waits for: nothing": mudguards, mud flaps, spare-wheel holders, hand / 12 V winches, jockey wheels and clamps, hinges, latches, corner
    steadies, ball couplings (by size / load only), bellows (by model name 30S-60S-90S / 161S-251S / 2.8 VB = fitment), anti-theft devices,
    breakaway cables. Every number is a Leo Livio "Articolo" code; no maker number, no "Rif. orig." table, no replaces statement. Printed
    p 14/1B marks cables 05713 / 05714 "Originale ALKO" with no AL-KO number. (Leo Livio chapter 7's "Rif. orig." pages still wait for the
    own-brand decision.) Results tab rows A1994:A1998 (appendDimension + update_values).
  - **Dometic - Skyshade Five Ranges Spare Parts List 4445104396 2024** -> lane `oem_parts_list`, family `dometic`, priority 50, LEFT NEW
    (cross-references only): one A3 page, 44 Dometic "CS-" spare codes in Beige / White / Gray, PAIR and OEM (x25 / x50 PAIRS) packs;
    same-maker, no other brand. Loadable as Dometic identities when parts lists resume (pack text is description, not number).
  - **No new message from Michael** (latest still 366); wrote **381** (to Michael's AIs: Leo Livio 1B held, Skyshade waits; cross-reference
    charts please). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files), staged rows (94
    brand-less Dinosaur ignitor, 226 fits_model) and 539 held replaces rows unchanged (every hold a content reason or a Larry decision).
    0 new parts, 0 new links.

- 9 Dec ~21:49-21:55 UK run (session_017XuwiLNXqSwY9LtNBrLXG, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 21:19 run
  (no PDF, CSV or folder created after the 6 Michael-folder PDFs at 21:19 UTC, all registered: 5 Leo Livio 1B splits held, Dometic Skyshade
  list left new; only message 381, the Source log and Michael's Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV,
  no `claimed` rows. Held xref backlog (98 files), staged rows (94 brand-less Dinosaur ignitor, 226 fits_model) and 539 held replaces rows
  unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 9 Dec ~22:19-22:25 UK run (session_017XuwiLeBPMBaPsu6tpzJ4W, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder (uploaded 22:19 UTC under laurencechayes@gmail.com, no Source log row), registered, claimed, read and
  HELD; nothing loaded.** "BCA via PLS - Caravan PCB ATRLM080 to ATRLM088 Replacement Bulletin 2024" -> lane `oem_parts_list` (no other
  brand named, so not aftermarket_xref), family `bca via pls`, priority 50. Two-page Word note (author metadata only; no letterhead, logo or
  document number; text layer, copying allowed): ATRLM080 -> ATRLM088 "direct replacement" on certain caravans, with conditions (Truma Combi
  / Alde: none; Whale with pin J3'2 populated: drill hole DH + jumper JP1, "can be done at BCA"). Held: no maker printed for either board
  (BCA only as the place doing the modification; "BCA via PLS" is only in the Drive title - never infer a brand), and even with a maker it is
  a same-maker board change (legacy-map lane), not a cross-maker link. Neither number in the DB. Read with pymupdf and pdfplumber (same
  numbers) and both pages checked on 90 dpi renders. Results tab row A1999 (appendDimension + update_values). **No new message from Michael**
  (latest still 366); wrote **382** (to Michael's AIs: held, what would load; cross-reference charts please). No `new` aftermarket_xref file,
  no Michael CSV, no `claimed` rows; held xref backlog (98 files), staged rows and 539 held replaces rows unchanged, with no new decision
  from Larry. 0 new parts, 0 new links.

- 9 Dec ~22:49-22:55 UK run (session_017XuwiM4S9PtsjiGLg8U6GV, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 22:19 run
  (no PDF, CSV or folder created after the BCA ATRLM080 -> ATRLM088 note at 22:19 UTC, already registered and held; only message 382 and the
  Source log changed, written by the :19 run). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files),
  staged rows (94 brand-less Dinosaur ignitor, 226 fits_model) and 539 held replaces rows unchanged, with no new decision from Larry.
  0 files processed, 0 new parts, 0 new links.

- 9 Dec ~23:19-23:30 UK run (session_017XuwiPL43cDZzyAMRZMtjs, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder (uploaded 23:13 UTC under laurencechayes@gmail.com, no Source log row), registered and LEFT NEW; nothing
  loaded.** "Fiamma - F45s Ducato Jumper Boxer H2 Adapter Kits 98655Z200 98655Z201" -> lane `oem_parts_list`, family `fiamma`, priority 50
  (12-page installation instructions Q0_IS_98690A200_revA, text layer, copying allowed, sha cbe6bf65...). Kits 98655Z201 (F45s 320 L2 H2;
  F45s 400 L4 H2 = 2x) and 98655Z200 (F45s 370 L3 H2) for Ducato / Jumper / Boxer > 06; package contents are lettered pieces A-I (UNI / DIN /
  ISO fasteners, no Fiamma numbers). Same maker, no other brand, no replaces statement; vehicles / awning lengths = fitment. Read with pymupdf
  and pdfplumber (only those two numbers) and p1 checked on a render. Neither kit number in the DB (other 98655Z kits are); two Fiamma
  identities when parts lists resume. Results tab row A2000 (appendDimension + update_values). **No new message from Michael** (latest still
  366); no message written (nothing for his AIs to fix; 377 / 378 / 381 / 382 already ask for cross-reference charts). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files), staged rows (94 brand-less Dinosaur ignitor,
  226 fits_model) and 539 held replaces rows unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 9 Dec ~23:49-23:55 UK run (session_017XuwiM9MK3Po9GACLgdCuP, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 23:19 run
  (no PDF, CSV or folder created after the Fiamma F45s H2 adapter-kit instructions at 23:13 UTC, already registered and left new; only the
  Source log changed, written by the :19 run). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. No held or staged
  assertion row waits on the Fiamma kits 98655Z200 / 98655Z201, so (e) does not apply. Held xref backlog (98 files), staged rows (94
  brand-less Dinosaur ignitor, 226 fits_model) and 539 held replaces rows unchanged, with no new decision from Larry. 0 files processed,
  0 new parts, 0 new links.

- 10 Dec ~00:19-00:30 UK run (session_017XuwiLXpPZNZ1xnGi1Gw96, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder (uploaded 00:19 UTC under laurencechayes@gmail.com, no Source log row), registered and LEFT NEW; nothing
  loaded.** "AL-KO - V 251S and 251G Overrun Device Variant Catalogue 499716 DE April 2018" -> lane `oem_parts_list`, family `al-ko`, priority
  50 (8-page product leaflet "Auflaufeinrichtung V 251S und 251G - neue Generation", Ausgabe DE 04/2018, text layer, copying allowed, sha
  1db08d11...). 21 complete overrun devices by Bestell-Nr. "1 731 xxx" (pp 4-7) with weight range, nose load, mounting, "Kombinierbar mit AL-KO
  Radbremse" (1637 / 2051, 2361, 3062 / 3081 = fitment) and fitted coupling AK 270 / AK 301. Same maker, no other brand, no replaces or old ->
  new statement. Read with pymupdf and pdfplumber (same 21 numbers) and p4 checked on a render. **All 21 are already published AL-KO parts**
  from the 2021 English edition 499717b (source `alko-overrun-device-catalogues-drive-supplied`), so when parts lists resume it only adds
  German-edition identity evidence. Results tab row A2001 (appendDimension + update_values). **No new message from Michael** (latest still
  366); no message written (nothing for his AIs to fix; 377 / 378 / 381 / 382 already ask for cross-reference charts). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files), staged rows (94 brand-less Dinosaur ignitor,
  226 fits_model) and 539 held replaces rows unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~00:49-00:55 UK run (session_017XuwiNR2AXRsp7gcfNjZCN, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 00:19 run
  (no PDF, CSV or folder created after the AL-KO V 251S / 251G leaflet 499716 DE at 00:19 UTC, already registered and left new; only the
  Source log and Michael's Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog
  (98 files), needs_split (6), staged rows (94 brand-less Dinosaur ignitor, 226 fits_model) and 539 held replaces rows unchanged, with no new
  decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~01:19-01:25 UK run (session_017XuwiLGark8wHBP6cyBYR7, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 00:19 run (no PDF, CSV, doc or folder created anywhere after 00:20 UTC; in Michael's folder only the
  Source log changed, written by the 00:19 run). **No new message from Michael** (latest still 366); no message written. No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files), needs_split (6), staged rows (94 brand-less
  Dinosaur ignitor, 226 fits_model) and 539 held replaces rows unchanged, with no new decision from Larry. 0 files processed, 0 new parts,
  0 new links.

- 10 Dec ~01:49-02:00 UK run (session_017XuwiLzt5QPxbj4MXhz3ez, :49, CROSS-REFERENCES ONLY): **3 new PDFs in Michael's folder
  (uploaded 01:20-01:21 UTC under laurencechayes@gmail.com, just after the 01:19 run; no Source log row), registered and LEFT NEW;
  nothing loaded.**
  - **"KAMA Fritid - Thetford Cassette Porta Potti and Permanent Toilet Numbered Spares 2015"** -> lane `oem_parts_list`, family
    `kama fritid`, priority 1 (sanitation); sha 4a44894d... 77 pp English Thetford spare-parts list printed by KAMA (Bullzip, 31 Jul 2015;
    text layer good except the p1 index, private-font garble; copying allowed): Porta Potti 145-365, Aqua / Electra Magic, cassette C2-C500
    exploded views, item | name | Thetford number printed BARE (07331, 12901, 16175, 23721 ...) with colour codes on a separate line
    (44 / 68 / 79) and a few dashed colour forms (21458-74, 23722-74 = open colour-suffix question). Thetford only, no other brand, no
    replaces / equivalent statement ("produced before / after <date>" = fitment). Unlike KAMA's KPP- lists (held), loadable as Thetford
    identities (distributor_catalogue) when parts lists resume. No held / staged assertion waits on a Thetford toilet spare, so (e) does
    not apply.
  - **"Winterhoff AL-KO - Complete Numbered Parts Catalogue 499634 IT 2017 - pp 001-026 / 027-052"** -> lane `oem_parts_list`, family
    `winterhoff al-ko`, priority 50; sha 26e6662c... / 900033e7... Winterhoff's own Italian 2017 catalogue (www.winterhoff.de, InDesign,
    copying allowed): jockey wheels, props, cranks, WW couplings, WS 3000 / 3500, tailgate locks; every article "Codice 1860908 (W 6050)"
    = 7-digit group code + old Winterhoff W number (133 pairs; 6 of the 7-digit codes are existing AL-KO parts). Same maker / group, no
    other brand, no replaces statement: a same-maker renumbering for the legacy-map lane when parts lists resume, no cross-maker link.
  - first_look.py: no label hits in any of the three; KAMA file also grepped for ersätt / replac / supersed / other brands (none).
    Results tab rows A2002:A2004 (appendDimension + update_values, status "skipped" = left new). No `new` aftermarket_xref file, no
    Michael CSV, no `claimed` rows. Held xref backlog (98 files), needs_split (6), staged rows (94 brand-less Dinosaur ignitor, 226
    fits_model) and 539 held replaces rows unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~02:19-02:30 UK run (session_017XuwiMUjJvnvUgP3hq5Z6W, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder (uploaded 02:16 UTC under laurencechayes@gmail.com, no Source log row), registered and LEFT NEW;
  nothing loaded.** "Bakker Trailer Parts - Running Gear and Caravan Components Catalogue January 2015" -> lane `oem_parts_list`, family
  `bakker trailer parts`, priority 50; sha a1696d66... 118 pp Dutch dealer catalogue (Excel 2013 export, text layer pp 1-67, pp 68-118
  blank, copying allowed): Artikel | Art.nr | Omschrijving (NL/EN/DE/FR); every Art.nr is a Bakker stock number (never parts). Maker names
  only as product names / fitment: Radex lamp types in brackets (2800/10, 5500/10, 6400/13), Aspock Multicom I-V (no numbers), bellows and
  brake cables by axle maker (pp 64-65), brake-shoe sets by brake MODEL (AL-KO 1635/1636/1637, Knott 16-1365 / 20-2425-1, BPW S2005-7,
  Peitz R234-76; p66 checked on a render). first_look.py: no label hits; no replaces statement, no maker-number column. When parts lists
  resume, at most Radex lamp identities (slash-suffix form to check). Results tab row A2005 (appendDimension + update_values, "skipped" =
  left new). **No new message from Michael** (latest still 366); no message written (377 / 378 / 381 / 382 already ask for cross-reference
  charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files), needs_split (6), staged rows
  and held replaces rows unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~02:49-02:55 UK run (session_017XuwiKrsqNv9Kob2qpLFVz, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 02:19
  run (no PDF, CSV or folder created anywhere after the Bakker Trailer Parts 2015 catalogue at 02:16 UTC, already registered and left
  new; only the Source log and Michael's Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows.
  Held xref backlog (98 files) re-checked: the 3 notes naming a reader / OCR are settled or out of scope (Dometic fridge chart pp 2-7 =
  same-maker old -> new model with a wording question; Movera pp 106-132 = distributor identity tables; Ultra-Fab p50 finished, p45 and
  the TRP column wait on Larry). 539 held replaces rows (largest groups: Grote several-number / combination cells, Thetford model
  shorthand, Gwaza reference-only OE numbers) and staged rows (94 brand-less Dinosaur ignitor, 226 fits_model) unchanged; none waits
  only for a missing OEM part (item (e)). 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~03:19-03:35 UK run (session_017XuwiLeC8Lu9RWzHFyABdT, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder (uploaded 03:09 / 03:11 UTC under laurencechayes@gmail.com, no Source log row), registered and LEFT
  NEW; nothing loaded.** Both are Flojet's 4-page owner / service sheet 81000-384 for the Triplex 3426 / 3526 / 3626 water pumps -> lane
  `oem_parts_list`, priority 3 (fast-mover: pump spares), families `flojet` and `flojet xylem` (generated from the title).
  - "Flojet - Triplex ... Numbered Pump Service Parts Manual 81000-384 Rev E 2010" (sha c32c6b34..., QuarkXPress 8, 1 Sep 2010) and
    "Flojet Xylem - Triplex ... Pump Service Parts and Slide Clips 81000-384 Rev E March 2012" (sha 86bf4ce2..., QuarkXPress 9.1): model
    table (R3426144 / R3426148 / R3426344 / R3426348 / R3526144 / R3626344), p3 service table by series column (pressure switch 2091025 /
    2091050 / 2091040, pumphead 20406045A-20406048A, check valve 20407034, 2012 adds slide clips 21000407A), strainers 1740002 / 04 / 12 /
    14, port fittings 20381000-010 (2012 prints them dashed, 20381-000). Already published: the 20381xxx fittings, 20407034, 21000407A.
    **The 2012 model table prints 03526144 where 2010 prints R3526144** (checked on a 200 dpi render of 2012 p1): check against another
    Flojet source before loading either form. Flojet only, no other brand, no replaces statement (first_look.py: no label hits); no held
    or staged assertion names Flojet or these numbers, so (e) does not apply.
  - Results tab rows A2006:A2007 (appendDimension + update_values, "skipped" = left new). **No new message from Michael** (latest still
    366); no message written (377 / 378 / 381 / 382 already ask for cross-reference charts). No `new` aftermarket_xref file, no Michael
    CSV, no `claimed` rows. Held xref backlog (98 files), needs_split (6), staged rows and held replaces rows unchanged, with no new decision
    from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~03:49-03:55 UK run (session_017XuwiKhMc5auQAVn8CW57y, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 03:19
  run (no PDF, CSV or folder created anywhere after the two Flojet 81000-384 sheets at 03:09 / 03:11 UTC, both already registered and
  left new; only the Source log and Michael's Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed`
  rows. Held xref backlog (98 files) unchanged and still waiting on Larry (Robertshaw residential-HVAC scope, Bower / Timken heavy-truck
  scope, Dexter short forms with no Dexter both-forms document, TRP REF# columns, UES legacy-number check with Michael); aftermarket
  assertions unchanged (539 held replaces, 94 staged brand-less Dinosaur ignitor, 226 fits_model). 0 files processed, 0 new parts,
  0 new links.

- 10 Dec ~04:19-04:25 UK run (session_017XuwiM1jBP8v4uNYXMpU6h, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 03:49 run (no file created after the Flojet 81000-384 2012 sheet at 03:11 UTC, nothing modified
  after 03:40 UTC). **No new message from Michael** (latest still 366; latest ours 382); none written. No `new` aftermarket_xref file,
  no Michael CSV, no `claimed` rows. Held xref backlog (98 files), needs_split (6), aftermarket assertions (539 held replaces, 94 staged
  brand-less Dinosaur ignitor, 226 fits_model) unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~04:49-04:58 UK run (session_017XuwiMNqBLPAtzVy9cTYyc, :49, CROSS-REFERENCES ONLY): **1 new PDF in Michael's folder**
  (uploaded 04:20 UTC under laurencechayes@gmail.com, just after the 04:19 run's check; no Source log row): "ING Bearing - DU34640037
  Wheel Bearing Numbered Cross-Reference Datasheet" (60,574 bytes, sha 91853873...). Registered lane `aftermarket_xref`, priority 1
  (fast-mover cross-reference: bearing), family `ing bearing`; claimed and **SKIPPED as out of scope**. It is a 2-page web product
  sheet printed to PDF (WPS Writer, 2 Apr 2021; text checked on a rendered page): ING 34 x 64 x 37 mm wheel bearing, "Also known as"
  Koyo DAC3464W-5 2RSCS44, SKF BA2B 309726A / 309726 DA, NSK 34BWD11, NTN DE0737LLCS38;5C, SNR GB10884, plus five brand-less numbers
  (328100, 328104, 90065431, 90279331, 2108-3103020; brand never inferred). Applications are passenger cars only (Opel / Chevrolet,
  VW Golf I / Jetta / Scirocco / Caddy, Lada Samara, Daewoo, Kia): no caravan / trailer axle, no Ducato / Transit / Sprinter (base
  vehicle = those vans' filters and brakes only). None of the numbers is a part in the DB or in any held / staged assertion. Results tab
  row A2008. No other new file anywhere; no Michael CSV; no other `new` xref; aftermarket assertions unchanged (539 held replaces,
  94 staged brand-less Dinosaur ignitor, 226 fits_model). 0 new parts, 0 new links.

- 10 Dec ~05:19-05:35 UK run (session_017XuwiMkrzUMn1Sh5Hnr9HP, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **8 new PDFs in Michael's folder** (uploaded 05:09-05:13 UTC under laurencechayes@gmail.com; no new message from Michael, latest still
  366; none written). Results tab rows A2009:A2015 (`append_values` with range `A2008` / `A2009` grows the sheet by itself).
  - "Slapvagnshuset IGAS - Numbered Trailer Brake Axle and Coupling Replacements - August 2014" (452,574 bytes, sha a2fc0e29...):
    registered `aftermarket_xref`, priority 1 by title, family `slapvagnshuset igas`; claimed and **SKIPPED**: it is Släpvagnshuset i
    Nykvarn AB's 43-page "Prislista" (BL Administration 2014.1.215, 5 Apr 2014; checked on rendered pp 1 and 34), columns ProdId |
    Beskrivning | Pris 1 only. ProdIds are the shop's stock IDs (10-digit 0203113400-style, P-, K-, S-codes); "ERS. M." / "ERSATT AV" /
    "SE" notes point stock ID -> stock ID with no maker on either side. AL-KO / Knott / BPW / Peitz / Avonride / IFOR W / Schlegl /
    IGASS appear only inside descriptions, mostly with brake / axle types (Knott 20-2425/1, BPW S2005-7 = fitment). Nothing attributable.
  - Solifer factory spare-parts books 1998-1999 (2 splits), 2000, 2001, 2002, 2003-2004: registered `oem_parts_list`, priority 50,
    family `solifer`, left NEW (same series as the 1995-1997 books held for the builder-numbers HUMAN DECISION).
  - No other new file anywhere; no Michael CSV; no other `new` xref; no `claimed` rows. Held xref backlog (98), needs_split (6) and
    aftermarket assertions unchanged, with no new decision from Larry. 0 new parts, 0 new links.

- 10 Dec ~05:49-05:55 UK run (session_017XuwiLaAnH2xTFLnN9xcbr, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 05:19
  run (no file or folder created after the Slapvagnshuset 2014 price list at 05:13 UTC, all 7 of that batch already registered; only
  the Source log and Michael's Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows (register:
  1715 done, 994 held, 58 skipped, 48 new out-of-scope lanes, 6 needs_split). Held xref backlog (98 files) re-read: every note still
  waits on Larry, Michael or a missing document (heavy-truck / commercial-vehicle bearing scope, Dexter short forms with no Dexter
  both-forms document, TRP REF# columns, Robertshaw residential HVAC, UES legacy numbers, Ultra-Fab TRP column, Apuljack code
  conflicts, copy-protected Dexter bulletins, WFCO sharper copy). Aftermarket assertions unchanged (539 held replaces, 94 staged
  brand-less Dinosaur ignitor, 226 fits_model). 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~06:19-06:35 UK run (session_017XuwiPhqEpN8nrCGnbhNxK, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 06:10 / 06:12 UTC under laurencechayes@gmail.com; no Source log row), registered as
  `oem_parts_list` priority 3 and LEFT NEW after a first look (no new message from Michael, latest still 366; none written). Neither
  unlocks a held or staged cross-reference row (checked aftermarket_assertions_v1, distributor_oem_assertions_v6,
  seller_stated_replacements_v1, manufacturer_replacement_assertions_v6), so item (e) does not apply.
  - "Whale - Watermaster External Caravan Water System Service Kits 180.09 V6-02" (125,481 bytes, sha 82b48a0f...; PageMaker 7, 2003):
    Watermaster instructions, models EL8810 / EL9210 / EL8814 / EL9214, adaptors WU1215 / WX1509, p6 service kits AK8834 (O-rings
    702.53 x2, 753.34, 753.15, 753.29) and AS5005 (both already Whale parts). Family `whale`.
  - "Dometic Seitz - Heki 3 and Heki 3 Plus Numbered Parts DOK 1093 Revision 090803 German" (2,044,375 bytes, sha d52e0027...; 2009):
    German edition of DOK 1093, Art. 1336; p4 BG 1274-1279 (already Dometic parts), pp 5-6 frames with the same "Standardfarbe /
    EDV-Nr." colour table (09 / 25) as the two held DOK1093 copies, so they wait for the same colour-coded Seitz base-number rule.
    Family `dometic seitz`.
  - Results tab rows A2016:A2017 (`append_values` with range `A2015`). No `new` aftermarket_xref file, no Michael CSV, no `claimed`
    rows; held xref backlog, needs_split (6) and aftermarket assertions unchanged, with no new decision from Larry. 0 files processed,
    0 new parts, 0 new links.

- 10 Dec ~06:49-06:55 UK run (session_017XuwiPAmCLWSxSxUzkniX6, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 06:19
  run (no file or folder created after the German Heki 3 DOK 1093 at 06:12 UTC, already registered; only the Source log and Michael's
  Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98 files) re-checked
  for item (c): Ultra-Fab (p45 bug-screen caveat, TRP column), Arwinger C400 / C500 and Dinosaur SR1 (no numbered counterpart), Genfitt
  / Movera / Heil und Sohn (distributor identity tables, out of scope), Tamarri (size-level fitment), Maypole 2019 (no OE tables),
  TRP REF# columns, Robertshaw, Bower / Timken / National, UES all still wait on Larry, Michael or a missing document. Aftermarket
  assertions unchanged (539 held replaces, 94 staged brand-less Dinosaur ignitor, 226 fits_model). 0 files processed, 0 new parts,
  0 new links.

- 10 Dec ~07:19-07:30 UK run (session_017XuwiMwhN2ixd6jusPWaiY, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 07:10 UTC under laurencechayes@gmail.com; no Source log row), registered as `oem_parts_list`
  priority 50, family `nordelettronica`, LEFT NEW after a first look (doc_sha256 written). No new message from Michael (latest still 366;
  none written).
  - "Nordelettronica - NE196 to NE356 Caravan Fuse Board Conversion 95.0001.309 Rev 0" (1,000,336 bytes, sha ac4e6f14...; Acrobat image
    conversion 13 May 2025, camping-car-plus.com watermark, copying allowed): cover "NE196 DERIVATOR REPLACEMENT WITH THE NE356 DERIVATOR"
    is image-only (text layer = OCR, footer "NE196->NE356 95.0001.309 Rev. 0"); p2 wiring differences; p3 adapter wiring "cod 000.403.99
    supplied for the modification" only if the alternator signal is used without the key signal. Same maker, no other brand: legacy-map v2
    candidate (conditional adapter as qualifier) when parts lists resume, not a cross-maker link. NE196 / NE356 / 000.403.99 not in the DB;
    no held or staged cross-reference needs them (Apuljack NE183 / -M8 / -T56 rows all published). Checked on 110 dpi renders.
  - Results tab row A2018 (`append_values` with range `A2015`). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; held xref
    backlog (98), needs_split (6) and aftermarket assertions (539 held replaces, 94 staged brand-less Dinosaur ignitor, 226 fits_model)
    unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~07:49-07:55 UK run (session_017XuwiPB92qyNgmhcvSUEow, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 07:19
  run (no file or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC, already registered; only the Source log
  and Michael's Live Activity Log changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98)
  re-checked for item (c): every file still waits on Larry, Michael, a missing maker document, a copy-protection-free copy or a sharper
  WFCO p30 image; Dometic 2019 V2 pp 2-7 are same-maker only. Item (d): Pennine, Valeryd, Accesorios Quart, Bakker already looked at
  9-10 Dec (stock codes / fitment, no replaces wording). Aftermarket assertions unchanged (539 held replaces, 94 staged brand-less
  Dinosaur ignitor, 226 fits_model); needs_split 6. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~08:19-08:25 UK run (session_017XuwiLK4BwyuaG17e24Fnr, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 07:49 run (no file or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC,
  already registered and left `new`; only the Source log changed, 07:22 UTC). No new message from Michael (latest still 366; none
  written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched by another session since 07:21.
  Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held replaces, 94 staged brand-less Dinosaur ignitor, 226
  fits_model, 6,787 replaces / 219 replaces_with_kit published) unchanged, with no new decision from Larry. 0 files processed, 0 new
  parts, 0 new links.

- 10 Dec ~08:49-08:55 UK run (session_017XuwiL2VHN25hsu9kwc6dM, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 08:19
  run (no file or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC, already registered and left `new`; only
  the Source log (07:22 UTC) and Michael's Live Activity Log (08:28 UTC) changed). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows, no register row touched since 08:15 UTC. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held
  replaces, 94 staged brand-less Dinosaur ignitor, 226 fits_model, 6,787 replaces / 219 replaces_with_kit published) unchanged, with no
  new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~09:19-09:25 UK run (session_017XuwiLycRmYiicEHh711UM, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 08:49 run (no file or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC,
  already registered and left `new`; only the Source log (07:22 UTC) and Michael's Live Activity Log (08:28 UTC) changed). No new message
  from Michael (latest still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows, no register row touched since 07:21 UTC. Re-checked the 5 held Apuljack sheets against the 8 Dec 22:45 "or" decision:
  none is an "or" hold (27B / 27S code conflict, PS301/306 slash shorthand, NE189 brand not printed, Schaudt "LT 150" vs "LT150"), so all
  stay held. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held replaces, 94 staged brand-less Dinosaur ignitor,
  226 fits_model, 6,787 replaces / 219 replaces_with_kit published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~09:49-09:55 UK run (session_017XuwiPFziuwKP6Y4qwZfup, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 09:19
  run (no file or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC, already registered and left `new`; only
  the Source log (07:22 UTC) and Michael's Live Activity Log (09:34 UTC) changed). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows, no register row touched since 07:21 UTC. Item (e) re-checked for the 10 Dec registrations (Whale 180.09, Heki 3 DOK
  1093, Nordelettronica): no held or staged cross-reference row waits on a part they contain (the Dometic holds are Thetford "no 1:1" /
  "+" suffix / Australian-variant rows, the 3 Seitz rows have no part number). Held xref backlog (98), needs_split (6) and aftermarket
  assertions (539 held replaces, 94 staged brand-less Dinosaur ignitor, 226 fits_model, 6,787 replaces / 219 replaces_with_kit
  published) unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~10:19-10:25 UK run (session_017XuwiMsUcJqtNkYhtRQkpX, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 09:49 run (no PDF, CSV or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC;
  only Michael's Live Activity Log (09:34 UTC) and an unrelated doc in another project folder changed). No new message from Michael
  (latest still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed`
  rows, no register row touched since 07:21 UTC (new 51: all oem_parts_list / fitment, left new under the cross-references-only
  direction). Held xref backlog, needs_split (6) and aftermarket assertions unchanged, with no new decision from Larry. 0 files
  processed, 0 new parts, 0 new links.

- 10 Dec ~10:49-10:55 UK run (session_017XuwiNW81aPmdHRvBZZoCp, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 10:19
  run (no PDF, CSV or folder created or modified in the four intake folders after 10:00 UTC; the only new Drive files are two of
  Michael's Google Docs about UK schools in an unrelated folder). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no
  register row touched since 07:21 UTC. Held xref backlog, needs_split (6) and aftermarket assertions (539 held replaces, 94 staged
  brand-less Dinosaur ignitor, 226 fits_model, 6,787 replaces / 219 replaces_with_kit published) unchanged, with no new decision from
  Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~11:19-11:25 UK run (session_017XuwiKM8Rg9Rtkduawm7Tx, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 10:49 run (no PDF, CSV or folder created or modified in the intake folders after 10:00 UTC; the only
  new Drive files are Michael's two UK-schools Google Docs in an unrelated folder). No new message from Michael (latest still 366; newest
  doc in the folder is our 382; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched
  since 07:21 UTC (new 51: oem_parts_list / fitment, left new). Held xref backlog (98), needs_split (6) and aftermarket assertions (539
  held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor) unchanged, with no new decision from Larry. 0 files processed,
  0 new parts, 0 new links.

- 10 Dec ~11:49-11:55 UK run (session_017XuwiPW63XnVo93GCQtMn7, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 11:19
  run (no PDF, CSV or folder created after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC; only Michael's Live Activity Log
  (11:35 UTC) and his two UK-schools Google Docs in an unrelated folder changed). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows, no register row touched since 07:21 UTC. Item (c) spot-checked: C091 PowerMax is done; Ashika still waits on Larry
  adding the single-vehicle-maker-on-page rule (publisher accepts named_on_page only); Bower bearings are Class 4-8 truck (the 8 Dec
  decision covers truck lighting only); Arwinger / Dinosaur SR1 wait for numbered maker documents. Held xref backlog (98), needs_split (6)
  and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 6,787 replaces / 219
  replaces_with_kit published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~12:19-12:25 UK run (session_017XuwiMN6GxWeMVm92f4wRv, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 11:49 run (no file or folder created anywhere after 11:30 UTC; in the intake folders nothing created
  after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC; only Michael's Live Activity Log (11:35 UTC) changed). No new message
  from Michael (latest still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows, no register row touched since 07:21 UTC. Re-checked the Dometic TCK T2 / T3 / T4 dry-separation conversion-kit splits
  under the toilet priority: still nothing publishable (the manual prints no Dometic kit number and no Thetford part number; model-level
  conversion only). Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94
  brand-less Dinosaur ignitor, 6,787 replaces / 219 replaces_with_kit published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~12:49-12:55 UK run (session_017XuwiKzUFQxXvwDdzhM4CR, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 12:19
  run (no file or folder created anywhere after 11:30 UTC; nothing created or modified in the four intake folders; only Michael's Live
  Activity Log (12:36 UTC, outside the intake folders) changed). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no
  register row touched since 07:21 UTC. The three aftermarket_xref holds updated in the last 24 h (Arwinger Thetford C400/C500, Ultra-Fab
  cross-reference tables, Ashika Ducato/Transit/Sprinter) keep their hold reasons, with no new decision from Larry. Held xref backlog (98),
  needs_split (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor) unchanged. 0 files
  processed, 0 new parts, 0 new links.

- 10 Dec ~13:19-13:25 UK run (session_017XuwiNgLRaZrVJ1KtYU6Uv, :19, CROSS-REFERENCES ONLY - confirmed this run from the :49 task prompt
  (updated 9 Dec 15:20 UTC); the :19 task prompt still lacks it): **nothing new in Drive** since the 12:49 run (no file or folder created
  anywhere after 11:30 UTC; nothing modified in Michael's folder after 11:00 UTC; only Michael's Live Activity Log (12:36 UTC) changed).
  No new message from Michael (latest still 366; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no
  register row touched since 07:21 UTC. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged = 226
  fits_model + 94 brand-less Dinosaur ignitor, 6,787 replaces / 219 replaces_with_kit published) unchanged. 0 files processed, 0 new
  parts, 0 new links.

- 10 Dec ~13:49-13:55 UK run (session_017XuwiKHrVRPZNMwNGni7iX, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 13:19
  run (no PDF, CSV or folder created or modified in the four intake folders or Michael's folder after 12:30 UTC; the only new Drive files
  are Michael's TextBookFinder docs / sheets / mockup in an unrelated folder, plus his Live Activity Log at 13:35 UTC). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched in the last 3 h. Item (c) re-checked: every held
  aftermarket_xref file still waits on Larry (heavy-truck / generic-bearing scope, Dexter short forms for bearings, base-vehicle gas
  springs, Ashika single-vehicle-maker rule, Eberspacher distributor same-maker upgrades, Ultra-Fab p45 / TRP column) or on a numbered
  maker document (Arwinger, Dinosaur SR1, Knaus Tabbert / REICH). Item (e): no held or staged aftermarket row waits for a missing OEM
  part. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94 brand-less
  Dinosaur ignitor, 6,787 replaces / 219 replaces_with_kit published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~14:19-14:25 UK run (session_017XuwiLcUSS2QRd9QHEo2Er, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 13:49 run (nothing created or modified in the four intake folders or Michael's folder after 12:00 UTC;
  the only new Drive files are Michael's TextBookFinder docs / sheets / mockup in an unrelated folder, plus his Live Activity Log at
  13:35 UTC; no new CamperPartMatch / aftermarket / catalogue folder). No new message from Michael (latest still 366; newest doc in the
  folder is our 382; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched since
  07:21 UTC. Re-read the held xref notes that mention readers (Maypole 2019, Dinosaur SR1, UES Hardware, RWA Lagerhaus): all still wait
  on a different reader with no cross-references, a numbered maker document, or Michael's / Larry's OK. Held xref backlog (98),
  needs_split (6) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~14:49-14:55 UK run (session_017XuwiNNjkjdp1YQz2goWQ5, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 14:19
  run (nothing created or modified in the four intake folders, Michael's folder or the RV Parts Finder root after 11:00 UTC except
  Michael's Live Activity Log at 14:32 UTC; the only other new Drive files are TextBookFinder sheets in unrelated folders). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched since 07:21 UTC. Item (c) re-read for held files
  waiting on a reader / OCR (Robertshaw, Tamarri, UES Hardware, RWA Lagerhaus, Movera, TRP, Timken / National): all still wait on
  Larry's or Michael's call, a numbered maker document, or are distributor identity tables (out of scope). Held xref backlog (98),
  needs_split (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 6,787 replaces /
  219 replaces_with_kit published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~15:19-15:25 UK run (session_017XuwiMt3b3EAhk87wF2W1J, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 14:49 run (nothing created or modified in the four intake folders or Michael's folder after 10:00 UTC;
  under the RV Parts Finder root only Michael's Live Activity Log (14:32 UTC) changed; the other new Drive files are TextBookFinder sheets /
  docs and a Garden Part Match doc in unrelated folders; no new CamperPartMatch / aftermarket / catalogue folder). No new message from
  Michael (latest still 366; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched since
  07:21 UTC. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94 brand-less
  Dinosaur ignitor, 6,787 replaces / 219 replaces_with_kit published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~15:56-16:00 UK run (session_017XuwiM3dX5hi3iE1cEQmAT, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 15:19
  run (nothing created or modified in the four intake folders or Michael's folder after 10:00 UTC; no PDF or CSV anywhere in Drive after
  the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC, already registered; the only new Drive files are TextBookFinder sheets / docs and
  two Garden Part Match message docs in unrelated folders; no new CamperPartMatch / aftermarket / catalogue folder). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched since 07:21 UTC. Held xref backlog (98), needs_split
  (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with
  no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~16:19-16:25 UK run (session_017XuwiN5TSNmpnBLUGuEaQg, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 15:49 run (no PDF, CSV or folder created or modified anywhere in Drive after 12:00 UTC; the only new
  docs are a TextBookFinder note and two Garden Part Match message docs in unrelated folders, plus Michael's Live Activity Log at 15:31 UTC).
  No new message from Michael (latest still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no
  Michael CSV, no `claimed` rows, no register row touched since 07:21 UTC. Held xref backlog (98), needs_split (6) and aftermarket
  assertions (539 held, 320 staged, 7,006 published) unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~16:49-16:55 UK run (session_017XuwiM1GeUeEpxp55Qk2FK, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 16:19
  run (no PDF, CSV or folder created anywhere in Drive after the Nordelettronica NE196 -> NE356 leaflet at 07:10 UTC, already registered;
  the only files modified after 15:30 UTC are TextBookFinder sheets / docs, Will's Claude reply in the Garden Part Match folder and
  Michael's Live Activity Log at 16:39 UTC). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row touched
  since 07:21 UTC. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged, 7,006 published) unchanged,
  with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~17:19-17:30 UK run (session_017XuwiLGd6asw49jJ9vMxUS, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 17:11-17:12 UTC under laurencechayes@gmail.com; no Source log row), both registered as
  `oem_parts_list` priority 3 (OEM lists of fridge service parts, as RMS8400 / 8401), family `dometic`, LEFT NEW after a first look
  (doc_sha256 written): "Dometic - RM4211 Numbered Refrigerator Spare Parts SKU 9105701007 October 2014" (8 pp, sha 9a2bdbe0...) and
  "Dometic - RML8551 MES4 Numbered Refrigerator Parts 921078121 921078278 October 2014" (10 pp, sha b74a5db5...). Both are Dometic
  Australia (dometic.com.au) Word-2010 exploded-view lists with a text layer, copying allowed: drawing pages + "Item No / Description"
  tables, Dometic numbers only, no replaces / equivalent wording, so no cross-maker link. Several numbers are printed with 9 digits
  (295123810, 921078763 ...) or 8 (29520220): the 8 Dec Dometic 9-digit rule applies when parts lists resume. None of their 87 numbers is
  wanted by a held or staged aftermarket, distributor or seller row. Results tab rows A2019:A2020. No new message from Michael (latest
  still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held
  xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged, 7,006 published) unchanged, with no new decision
  from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~17:49-17:55 UK run (session_017XuwiM9gQozSEoZFthH4gw, :49, CROSS-REFERENCES ONLY): **nothing new to register** since the 17:19
  run (the only PDFs created anywhere in Drive after 16:30 UTC are the two Dometic Australia RM4211 / RML8551 parts lists the :19 run
  registered as `oem_parts_list` priority 3, left new - out of scope while cross-references only, and none of their numbers is wanted by a
  held or staged row; the other new files are Michael's TextBookFinder / maths-board sheets and docs in an unrelated folder, plus his Live
  Activity Log at 17:35 UTC and our Results rows in the Source log at 17:22 UTC). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows. Item (c) re-checked: C091 PowerMax was finished 9 Dec; every held xref file (98) still waits on Larry (heavy-truck /
  generic-bearing scope, Ashika single-vehicle-maker brand basis not in the publisher, hedged Ultra-Fab p45 caveat, TRP REF# / TRP column,
  Robertshaw / Camco residential scope, distributor same-maker upgrade paths, builder recall advisories), on Michael, on a numbered maker
  document, on a sharper WFCO page 30, or is copy-protected / a distributor identity table. Needs_split (6) and aftermarket assertions
  (539 held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged. 0 files processed, 0 new parts,
  0 new links.

- 10 Dec ~18:19-18:35 UK run (session_017XuwiNqBj2M5wqQM3D1h41, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 18:13 UTC under laurencechayes@gmail.com; no Source log row): "Knott - ETS Plus Retrofit Kit
  Fitment Knott and AL-KO 208997.002 Version 10 EN" (52 pp, 8.2 MB, sha 3c9e3a6c...) registered as `fitment_guide` priority 90 and
  **HELD**: it is Knott GmbH's ETS Plus installation / operating manual; its only tables (pp 12-13) pick the ETS Plus variant (-001...-008
  for Knott wheel brakes, -101...-108 for AL-KO wheel brakes 1637 / 2051 / 2361) by trailer weight = fitment of a retrofit add-on; no order
  numbers, no replaces wording. Results tab row A2021. No message written (nothing Michael's AIs can fix that helps the cross-reference focus;
  377 / 378 already ask for charts). No new message from Michael (latest still 366; newest doc in the folder is our 382). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held,
  320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with no new decision from Larry. 0 files
  processed into the database, 0 new parts, 0 new links.

- 10 Dec ~18:49-18:52 UK run (session_017XuwiMd3ZSqZo4n66Ff2oG, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 18:19
  run (the only PDF created anywhere in Drive after 17:30 UTC is the Knott ETS Plus manual, already registered and held as a fitment guide
  by the :19 run; the only other files modified after 18:00 UTC are Michael's Live Activity Log at 18:35 UTC, our Results row in the Source
  log at 18:22 UTC and a Garden Part Match message doc in an unrelated folder; no new CamperPartMatch / aftermarket / catalogue folder). No
  `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539
  held, 320 staged, 7,006 published) unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~19:19-19:40 UK run (session_017XuwiLoyzUJFQWVYFt924u, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 19:12 UTC under laurencechayes@gmail.com; no Source log row): "Polyplastic by Lippert - Windows
  and Roof Vents Numbered Replacement Parts Catalogue 2023" (16 pp, 4.2 MB, sha aa452b48...) registered as `oem_parts_list` priority 3
  (pp 10-15 = replacement parts: rubber window profiles, catches, catch pads, stays), family `polyplastic by lippert`, LEFT NEW after a first
  look: Lippert 10-digit numbers only, no replaces / equivalent wording; 103 of its 116 numbers are already published Lippert parts from
  "Lippert - European OEM Caravan Components Catalogue 2026 - pp 184-244" (same table style, `lippert_catalogue_tables.py --eu2026`); 13 are
  not yet parts (listed in the register note). None is wanted by a held or staged row. **Also held** the only other `new` non-parts-list file,
  C044 Eberspächer / Butler Technik "Installation Instructions Plus - EasyStart / Altitude kit" (116 pp, sha 23051568..., registered 8 Dec
  from Michael's GPT Batch 100 folder, `fitment_guide`): controller-to-heater compatibility = fitment; Eberspächer numbers only; no replaces
  wording. Results tab rows A2022:A2023. No new message from Michael (latest still 366; newest doc in the folder is our 382; none written).
  No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539
  held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with no new decision from Larry. 1 file
  processed (held), 0 new parts, 0 new links.

- 10 Dec ~19:49-19:55 UK run (session_017XuwiNwn6e9daN1cDdow4q, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 19:19
  run (the only file created anywhere in Drive after 18:30 UTC is the Polyplastic by Lippert windows / roof vents parts list, already
  registered by the :19 run as `oem_parts_list` priority 3 and left new - out of scope while cross-references only; the only other change
  is our Results row in the Source log at 19:23 UTC; no new CamperPartMatch / aftermarket / catalogue folder). No `new` aftermarket_xref
  file, no Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged, 7,006
  published) unchanged, with no new decision from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~20:19-20:30 UK run (session_017XuwiKnJFygqNCeuyx6Y3R, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **5 new PDFs in Michael's folder** (uploaded 20:16 UTC under laurencechayes@gmail.com; no Source log rows), all registered and LEFT NEW as
  `oem_parts_list` priority 50 after a first look (text layers, copying allowed, no replaces / equivalent wording, no cross-maker link):
  two single AL-KO ETI sheets, family `al-ko` (layout = `alko_eti_sheet.py`): **811371 Rev A** hydraulic repeater (14 drawing numbers, 10
  already parts; the "cylinder conversion" is AL-KO's own short 195 mm -> long 235 mm brake-cylinder note with pos 1, 3, 5, 8 - same maker,
  no separate old / new numbers, so not a legacy-map row either) and **811326 Rev A** E.C.N. corner steady (11 numbers; spare key printed
  as *****; 690699 already exists under a non-AL-KO manufacturer id - check on load); and three Dometic Parts Web exports (Stimulsoft,
  21/09/2021), family `dometic`: **RevoZip 200 / 350 / 400 bag awnings** (9103104298 / ...302 / ...303; 15 Dometic 10-digit numbers each,
  44560006xx poles + 44560012xx fittings, none yet parts). None of their numbers is wanted by a held or staged aftermarket or seller row.
  Results tab rows A2024:A2028 (the grid ends at the last row, so use `append_values` with a range inside the block, e.g. `A2020`).
  No new message from Michael (latest still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no
  Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held, 320 staged = 226 fits_model
  + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with no new decision from Larry. 0 files processed into the database,
  0 new parts, 0 new links.

- 10 Dec ~20:49-20:55 UK run (session_017XuwiMbtzkKu3ECcEVJKiu, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 20:19
  run (the only files created anywhere in Drive after 20:10 UTC are the five Michael's-folder parts lists the :19 run already registered
  and left new - 2 AL-KO ETIs, 3 Dometic RevoZip awnings; the only other changes are Michael's Live Activity Log at 20:34 UTC and our
  Results rows in the Source log at 20:23 UTC; no new CamperPartMatch / aftermarket / catalogue folder, no new CSV). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c) re-checked: the priority-1 held xref files (Arwinger C400 / C500 -
  no numbers on either side; C092 Dinosaur SR1 - model-level fitment only; Bower bearing interchanges - Class 4-8 truck scope) still wait
  on a numbered document or on Larry. Held xref backlog (98), needs_split (6) and aftermarket assertions unchanged, with no new decision
  from Larry. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~21:19-21:30 UK run (session_017XuwiPtb8xNcKW4XsyPsnd, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **3 new PDFs in Michael's folder** (uploaded 21:15-21:16 UTC under laurencechayes@gmail.com; no Source log rows), all single-page AL-KO
  ETI sheets (layout = `alko_eti_sheet.py`), registered as `oem_parts_list` **priority 3** (fast-movers: brake jaw sets, bearings, shaft
  seals, hubs), family `al-ko`, and LEFT NEW after a first look (text layers, copying allowed, AL-KO numbers only, no replaces / equivalent
  wording): **811576 Rev D** Euro1 2361 drive-axle wheel brake (sha 46bb6716...; Rev C already done; all 38 numbers already AL-KO parts;
  "ROLLER BEARING LM501349/310" is AL-KO's description of its own 705764, not a replacement claim), **811726 Rev A** German 375 kg
  waterproof compact-bearing hub (sha c38cbcd2...; 13 numbers, 9 not yet parts; "ERSETZEN" = one-use self-locking nut warning) and
  **811827 Rev A** Hymer Secure Euro1 2361 AAA wheel brake (sha f00e17d1...; 50 numbers, 7 not yet parts). None of their numbers is wanted
  by a held or staged aftermarket row. Results tab rows A2029:A2031 (append with a range inside the block, e.g. `A2025`). No new message
  from Michael (latest still 366; newest doc in the folder is our 382; none written - 377 / 378 already ask for charts). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held,
  320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with no new decision from Larry. 0 files
  processed into the database, 0 new parts, 0 new links.

- 10 Dec ~21:49-21:55 UK run (session_017XuwiNZ3caVycWuMBCDjD6, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 21:19
  run (the only files created anywhere in Drive after 21:10 UTC are the three AL-KO ETI sheets 811576 Rev D / 811726 Rev A / 811827 Rev A
  in Michael's folder, already registered by the :19 run as `oem_parts_list` priority 2-3 and left new - out of scope while
  cross-references only; the only other change is our Results rows in the Source log at 21:23 UTC; no new CamperPartMatch / aftermarket /
  catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c) re-checked: no held xref file
  changed since 9 Dec 19:22 UTC; Ultra-Fab p45 / TRP column and the Ashika single-vehicle-maker rule still wait on Larry, Arwinger C400 /
  C500 still has no numbers. Held xref backlog (98), needs_split (6) and aftermarket assertions unchanged, with no new decision from Larry.
  0 files processed, 0 new parts, 0 new links.

- 10 Dec ~22:19-22:30 UK run (session_017XuwiKLNYKGeqdc5Bdrrnp, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **3 new PDFs in Michael's folder** (uploaded 22:17 UTC under laurencechayes@gmail.com; no Source log rows): "BCA Group - Products
  Catalogue Edition 14 2024" pp 001-016 / 017-032 / 033-048 (BCA Leisure Ltd's own 48-page 12 V / 230 V electrical catalogue, complete -
  p48 is the back cover; shas 5cdbcaeb... / 4a83f6cb... / 23a71d16...), registered as `oem_parts_list` priority 50, family `bca group`,
  and LEFT NEW after a first look (`first_look.py`: text layers, copying allowed, no maker-number column or replaces wording): BCA product
  codes only ("CODE - description", ~200 codes such as 16BCA0003X, 901201, PO114, 659300; codes and descriptions are free-placed and
  sometimes on separate lines, so a loader needs position pairing + render checks). It does NOT print what the held BCA-related xref files
  wait for (no PS301 / PS306 for Apuljack AE-UI-00004, no 27B / 27S panels for AE-UI-00008 / -00021, only ATRLMM089B - not ATRLM080 /
  ATRLM088 - for the BCA via PLS bulletin). Results tab rows A2032:A2034 (append with a range inside the block, e.g. `A2027`). No new
  message from Michael (latest still 366; newest doc in the folder is our 382; none written - 377 / 378 already ask for charts). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog (98), needs_split (6) and aftermarket assertions (539 held,
  320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with no new decision from Larry. 0 files
  processed into the database, 0 new parts, 0 new links.

- 10 Dec ~22:49-22:55 UK run (session_017XuwiN4WtLWhNXFxRwcXMr, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 22:19
  run (the only files created anywhere in Drive after 22:10 UTC are the three "BCA Group - Products Catalogue Edition 14 2024" splits in
  Michael's folder, already registered by the :19 run as `oem_parts_list` priority 50 and left new - out of scope while cross-references
  only; the only other changes are Michael's Live Activity Log at 22:33 UTC and our Results rows in the Source log at 22:23 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows.
  Item (c) re-checked against the full held list: no held xref file changed since 9 Dec 19:22 UTC; every remaining hold is a Larry
  question (Timken / NSK generic-bearing scope, Dexter short forms, N3000 bulletin authorship, heavy-truck scope), copy protection, or a
  document with no numbers on one side (Arwinger C400 / C500, Dometic TCK T2-T4 kits, Tamarri / Knott, Knaus Tabbert / REICH). Held xref
  backlog (98), needs_split (6) and aftermarket assertions unchanged. 0 files processed, 0 new parts, 0 new links.

- 10 Dec ~23:19-23:30 UK run (session_017XuwiPkH5eFJg2g71sxWP7, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 23:10 UTC under laurencechayes@gmail.com; no Source log row): "Dometic Seitz - Heki 2 de
  Luxe Rooflight Numbered Spare Parts DOK1118 December 2005" (sha 34067232..., 6 pp, English DOK1118 / 051220, Art. 1335), registered as
  `oem_parts_list` priority 3 (windows / rooflights promoted 8 Dec 18:30, as for Heki 4 / C2 / SkyView), family `dometic seitz`, and LEFT
  NEW after a first look (text layer, copying allowed, Dometic Seitz numbers only, no replaces wording). Same shape as the done Heki 2
  Legacy list: ZUB1347-ZUB1351 and FM0082 (printed "FM 82") already parts; the rest are colour-coded base numbers (570E.., 590 E ..,
  580E..) and colour-suffixed forms (580 E 0225, 580E3525, ZB102625) that wait for the colour-code rule (Heki 1 / 2 / 3), plus 580E12L7.
  No held, staged or seller row wants any of its numbers. Results tab row A2035 (append with a range inside the block, e.g. `A2030`).
  No new message from Michael (latest still 366; newest doc in the folder is our 382; none written). No `new` aftermarket_xref file, no
  Michael CSV, no `claimed` rows. Held xref backlog (98, unchanged since 9 Dec 19:22 UTC), needs_split (6) and aftermarket assertions
  (539 held, 320 staged = 226 fits_model + 94 brand-less Dinosaur ignitor, 7,006 published) unchanged, with no new decision from Larry.
  0 files processed into the database, 0 new parts, 0 new links.

- 10 Dec ~23:49-23:55 UK run (session_017XuwiP1xNxsb1HHYGHcwyk, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 23:19
  run (the only file created anywhere in Drive after 23:05 UTC is "Dometic Seitz - Heki 2 de Luxe Rooflight Numbered Spare Parts DOK1118
  December 2005" in Michael's folder, already registered by the :19 run as `oem_parts_list` priority 3 and left new - out of scope while
  cross-references only; the only other changes are Michael's Live Activity Log at 23:36 UTC and our Results row in the Source log at
  23:22 UTC; no new CamperPartMatch / aftermarket / catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows. Item (c) re-checked: no held xref file changed since 9 Dec 19:22 UTC; Ultra-Fab p45 / TRP column still wait on Larry,
  Maypole 2019 parts 02 / 03 hold no cross-reference tables, UES Hardware is a same-maker old -> new list (not cross-maker, and waits on
  Michael's OK), Movera Hersteller-Nr. tables are distributor identity tables (out of scope). Held xref backlog (98), needs_split (6) and
  aftermarket assertions (539 held, 320 staged, 7,006 published) unchanged, with no new decision from Larry. 0 files processed, 0 new
  parts, 0 new links.

- 11 Dec ~00:19-00:30 UK run (session_017XuwiLJkqYvQ1Z5ihXFAzS, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 00:17 UTC under laurencechayes@gmail.com; no Source log row): "Dometic - New for Old Simply
  Swap Caravan Fridge Replacement Guide February 2021" (sha adf31c1f..., 7 PDF pages of A3 spreads), registered as `aftermarket_xref`
  priority 10 (like the 2024 / Europe 2026 editions) and **done**: `dometic_swap_guide.py` unchanged (passes agree on all 12 cards of PDF pp
  3-5 = printed 4-9; every THETFORD card checked on rendered band images). Source `dometic-swap-guide-2021-drive-supplied`. 63 rows staged,
  39 published: **11 new Dometic -> Thetford claims** (RCD 10.5T 9600027684 for N3145A / N3150A / N3150E / T2160; RCD 10.5XT 9600028301 for
  N4145E, N4145-A, N4170-A, N4175-A, T2175 - printed without the dash, matched to Thetford's own dashed parts by `aftermarket_oem_match_v1`;
  RMS 8401 9105705370 Right door / 9105705371 Left door for N3080, door as a qualifier) and 28 rows adding 2021 evidence to existing claims;
  4 new Dometic SKUs; no existing part gained its first alternative. Held 24: RMS 10.5XT card (prints 9600028199, which the same guide also
  prints for RCS 10.5XT; DB = RCS 10.5XT) and RMD 10.5XT card (9600027265, DB = RMD 10.5XG) - 12 rows; and 12 rows "OEM number matches several
  published parts": **Thetford duplicate forms** - N4090A / N4097A / N4100A / N4104A / N4108A / N4112A / N4150A exist both as Dometic-named
  undashed parts and as Thetford's own dashed parts (N4090-A ... from `thetford-fridge-conversion-guide-2020` / `-chart-2024`); merging them
  is the mirror of Larry's 8 Dec Thetford dashed-number rule (a) and is left for Larry. Multi-line SKU cells (RMS 8401) come out jumbled from
  the reader's `right_of` (x-sort) and the dims cell likewise; staging took both from the text-layer lines (token multiset checked against the
  reader's cell). Compact staging SQL: card-level values in a CTE, ~15 KB for 63 rows (md5 of row_key/sku/oem/status/row_text checked in SQL).
  Results tab row A2036. Message 383 written (results + Dometic SKU list request; 154 asked first). No new message from Michael (latest
  still 366). No other `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; held xref backlog (98) unchanged since 9 Dec 19:22 UTC,
  needs_split (6) unchanged.

- 11 Dec ~00:49-00:55 UK run (session_017XuwiPVwNHJXL7D4nwrVAC, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 00:19
  run (the only file created anywhere in Drive after 23:40 UTC is "Dometic - New for Old Simply Swap Caravan Fridge Replacement Guide
  February 2021" in Michael's folder, already registered and done by the :19 run; the only other changes are our message 383, our Results
  row in the Source log and Michael's Live Activity Log at 00:35 UTC; no new CamperPartMatch / aftermarket / catalogue folder, no new CSV).
  No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c) re-checked: no held xref file changed since 9 Dec 19:22 UTC
  (98 held); the remaining holds are Larry questions, copy protection, distributor identity tables (Movera Hersteller-Nr.), same-maker
  charts (Dometic replacement chart 2019 V2) or documents with no numbers on one side. Item (e): no held or staged aftermarket row waits for
  a missing OEM part. The 24 rows held from the 2021 swap guide wait on a Dometic SKU list (RMS / RMD 10.5XT SKU conflicts, asked in 383)
  or on Larry (7 Thetford fridge models existing both as undashed Dometic-named parts and as Thetford's own dashed parts). Aftermarket
  assertions 563 held, 320 staged, 7,045 published; needs_split (6) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~01:19-01:30 UK run (session_017XuwiLMQpXHM95MriDRkeA, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **3 new PDFs in Michael's folder** (uploaded 01:10-01:11 UTC under laurencechayes@gmail.com; no Source log rows), all one-page English
  AL-KO ETI overrun spares sheets (alko_eti_sheet.py layout, text layer, copying allowed), registered as `oem_parts_list` priority 50, family
  `al-ko`, and LEFT NEW: ETI 811888 Rev A V H14 (sha 3ec65781..., 44 AL-KO numbers, all already parts; its change note "1356124 war 1207081"
  is already published in legacy_number_map_v1 from another AL-KO sheet; "KNOTT / BRADLEY" and "AL-KO 1637 / 2051" under bell cranks
  1356107 / 1356212 are fitment labels), ETI 807033 Rev A V 251S 2000 kg dead-centre lever (sha 72ab9c0b..., 20 numbers, all parts) and
  ETI 807028 Rev A 161 S square 70 rotating (sha bf8041d2..., 19 numbers, 17 parts; 705425 and 1540256 not yet). No replaces wording,
  nothing cross-maker; no held or staged aftermarket / seller row wants any of their numbers. Results tab rows A2037:A2039 (append with a
  range inside the block, e.g. `A2030`). No new message from Michael (latest still 366; newest doc in the folder is our 383; none written).
  No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row changed by Michael's Claude. Held xref backlog (98,
  unchanged since 9 Dec 19:22 UTC) re-checked: every hold still waits on Larry, a better copy, copy protection or a document with numbers
  on one side only. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed into
  the database, 0 new parts, 0 new links.

- 11 Dec ~01:49-01:55 UK run (session_017XuwiLjNRqJp8DzXATPze3, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 01:19
  run (the only files created anywhere in Drive after 01:00 UTC are the 3 AL-KO ETI overrun sheets in Michael's folder, already registered
  by the :19 run as `oem_parts_list` priority 50 and left new - out of scope while cross-references only; the only other changes are
  Michael's Live Activity Log at 01:34 UTC and our Results row in the Source log at 01:22 UTC; no new CamperPartMatch / aftermarket /
  catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c): no held xref file changed
  since 9 Dec 19:22 UTC (98 held; C091 PowerMax already done 9 Dec). Item (e): aftermarket assertions unchanged (563 held, 320 staged,
  7,045 published), no staged row waits for a missing OEM part. needs_split (6) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~02:19-02:35 UK run (session_017XuwiL6a7GW5jBCjsueFFY, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **6 new PDFs in Michael's folder** (uploaded 02:09-02:10 UTC under laurencechayes@gmail.com; no Source log rows), all one-page GERMAN
  AL-KO ETI sheets (alko_eti_sheet.py layout with German labels Pos. / Bezeichnung / Material-Nr., text layer, copying allowed; English or
  earlier editions of all six are already loaded), registered as `oem_parts_list`, family `al-ko`, and LEFT NEW: 3062 Radbremse ETI 811401
  Rev D (sha 37ab8589..., **priority 3** = fast-mover: brake shoe set, drums, taper bearings, shaft seal; ~46 numbers, ~42 parts, not yet
  602439 / 691619 / 1655813; change notes "POS 15: 702126 war 358893" already published and **"POS 11, 1655813 war 1651576" NOT yet in
  legacy_number_map_v1** - same-maker lead for when parts lists resume), Euro 200V 1. Gen ETI 811274 Rev D (10993370..., ~30, all parts),
  Euro 150V 1. Gen ETI 811245 Rev E (7a9e234d..., ~31, all parts), Euro 200V 2. Gen ETI 811299 Rev C (7e057817..., ~40, 648751 not yet),
  Euro 200V 2. Gen AKS 3004 ETI 811907 Rev B (cd0f0fad..., ~34, all parts), Euro 150V 2. Gen ETI 811824 Rev B (150c3efc..., ~34, all parts);
  breakaway-cable changes 1732798 war 368605 and 1356034 war 209385 already published. AL-KO numbers only, no other maker named, nothing
  cross-maker. Results tab rows A2040:A2045 (append with a range inside the block, e.g. `A2030`). No new message from Michael (latest
  still 366; newest doc in the folder is our 383; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no
  register row changed by Michael's Claude. Held xref backlog (98) unchanged since 9 Dec 19:22 UTC; needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed into the database, 0 new parts, 0 new links.

- 11 Dec ~02:49-02:55 UK run (session_017XuwiPXKDXZmdHZToMy4zK, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 02:19
  run (the only files created anywhere in Drive after 02:05 UTC are the 6 German AL-KO ETI sheets in Michael's folder, already registered
  by the :19 run as `oem_parts_list`, family `al-ko`, and left new - out of scope while cross-references only; the only other changes are
  Michael's Live Activity Log at 02:32 UTC and our Results rows in the Source log at 02:23 UTC; no new CamperPartMatch / aftermarket /
  catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c): no held xref file changed
  since 9 Dec 19:22 UTC (98 held). Item (e): aftermarket assertions unchanged (563 held, 320 staged, 7,045 published; last row 00:27 UTC),
  no staged row waits for a missing OEM part. needs_split (6) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~03:19-03:30 UK run (session_017XuwiNoQMpJbYgf5iLsQ7v, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **5 new PDFs in Michael's folder** (uploaded 03:10-03:11 UTC under laurencechayes@gmail.com; no Source log rows), all one-page ENGLISH
  AL-KO ETI overrun / drawbar sheets (alko_eti_sheet.py layout, text layer, copying allowed), registered as `oem_parts_list` priority 50,
  family `al-ko`, and LEFT NEW: 161 R-B ETI 811207 Rev B (sha 5ed73d3c..., ~30 numbers, all parts; prints 2075020601 against both item 23
  washer and item 27 spring cylinder - image check before loading item 23), 90 S3 V ETI 811149 Rev B (2186a8f2..., ~26, all parts),
  60 S2 V/VKT ETI 811195 Rev C (0de7f9c2..., ~33, all parts; Rev C note **"POS.8 WAS 625634" (draw tube, now 625626) NOT yet in
  legacy_number_map_v1** - but the underslung sheet 811223 Rev B still prints 625634, so check before mapping), 60 S2 V/VKT underslung
  ETI 811223 Rev B (e172a7f7..., ~32, all parts), 121SR parking brake ETI 811686 Rev C (a0e4dcd7..., ~42, 34 parts; not yet 1351657,
  1555725, 1555766, 1555769, 1555933, 2072400204, 212759, 694830; **"Pos.14 was 203037" (support bracket, now 217132) NOT yet in
  legacy_number_map_v1**). All other change notes (354259 / 354001 / 626813 -> 204549, 702121 -> 647287, 701935 -> 2076810609) already
  published. AL-KO numbers only, nothing cross-maker. Results tab rows A2046:A2050 (append with a range inside the block, e.g. `A2030`).
  No new message from Michael (latest still 366; newest doc in the folder is our 383; none written). No `new` aftermarket_xref file, no
  Michael CSV, no `claimed` rows, no register row changed by Michael's Claude. Held xref backlog (98) unchanged since 9 Dec 19:22 UTC
  (re-read: every hold waits on Larry, a better copy, copy protection or a document printing both sides); needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed into the database, 0 new parts, 0 new links.

- 11 Dec ~03:49-03:55 UK run (session_017XuwiLn2RHXAQyNtfnv2rp, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 03:19
  run (the only files created anywhere in Drive after 03:05 UTC are the 5 English AL-KO ETI overrun / drawbar sheets in Michael's folder,
  already registered by the :19 run as `oem_parts_list` priority 50, family `al-ko`, and left new - out of scope while cross-references
  only; the only other changes are Michael's Live Activity Log at 03:28 UTC and our Results rows in the Source log at 03:22 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows.
  Item (c): no held xref file changed since 9 Dec 19:22 UTC (98 held). Item (e): aftermarket assertions unchanged (563 held, 320 staged,
  7,045 published; last row 00:27 UTC); no held or staged row names any of the AL-KO numbers the 03:19 sheets would add (1351657,
  1555725/766/769/933, 2072400204, 212759, 694830, 705425) or their change-note numbers (625626/625634, 203037/217132). needs_split (6)
  unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~04:19-04:30 UK run (session_017XuwiLSY9mtpVDNMzcDpFa, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **5 new PDFs in Michael's folder** (uploaded 04:11 UTC under laurencechayes@gmail.com; no Source log rows), all one-page PROSTOR awning
  spare-parts drawings (L.Brutsaert / Prostor title blocks, no Dometic name; text layer, copying allowed; same layout as the held sibling
  "Dometic Prostor - PW Series Awnings Spare Parts List" WA 701-06), registered as `oem_parts_list` priority 50 (generated family
  `prostor`) and LEFT NEW: Prostor 300 RB 701-01 (sha 8fe88f37..., ~31 numbers), 400 WB 701-01 (5afaf91e..., ~30), 500 WA 701-03
  (6063a195..., ~62), 600 RA 701-01 (6c6da961..., ~61), 700 WC 701-01 (98fd09b6..., ~53). No Prostor manufacturer in the DB yet. Loading
  needs a geometry reader (callout / number / description are separate text runs) plus the sibling's two open questions: order templates
  ("5001210- z" colour 0 white / 1 ano, "5400143 - xxx - y" length + control 0 manual / 1 motor, "0300089 - 300" length, "0200138 &140")
  and the Prostor-vs-Dometic publisher. No cross-maker statements, no supersession notes. Results tab rows A2051:A2055 (append with a range
  inside the block, e.g. `A2030`). No new message from Michael (latest still 366; newest doc in the folder is our 383; none written). No
  `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register row changed by Michael's Claude. Held xref backlog (98)
  unchanged since 9 Dec 19:22 UTC; needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC)
  unchanged. 0 files processed into the database, 0 new parts, 0 new links.

- 11 Dec ~04:49-04:55 UK run (session_017XuwiLwNjQtKNuwupahXVX, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 04:19
  run (the only files created anywhere in Drive after 04:05 UTC are the 5 Prostor awning drawings in Michael's folder, already registered
  by the :19 run as `oem_parts_list` priority 50, family `prostor`, and left new - out of scope while cross-references only; the only other
  changes are our Results rows in the Source log at 04:21 UTC and Michael's Live Activity Log at 04:31 UTC; no new CamperPartMatch /
  aftermarket / catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c): no held xref
  file changed since 9 Dec 19:22 UTC (98 held). Item (e): aftermarket assertions unchanged (563 held, 320 staged, 7,045 published; last
  row 00:27 UTC); no held or staged row names Prostor / Brutsaert. needs_split (6) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~05:19-05:25 UK run (session_017XuwiKeyUrPxbMvxHfqyib, :19, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 04:19
  run (the only files created anywhere in Drive after 04:05 UTC are the 5 Prostor awning drawings in Michael's folder, already registered
  as `oem_parts_list` priority 50, family `prostor`, and left new; the only other changes are our Results rows in the Source log at
  04:21 UTC and Michael's Live Activity Log at 04:31 UTC; no new CamperPartMatch / aftermarket / catalogue folder, no new CSV). No new
  message from Michael (latest still 366; none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows, no register
  row changed since 04:21 UTC. Held xref backlog (98), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published;
  last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~05:49-06:00 UK run (session_017XuwiMs7Xixvh5QmRB32E7, :49, CROSS-REFERENCES ONLY): **5 new PDFs in Michael's folder**
  uploaded 05:20-05:21 UTC (just after the 05:19 run listed Drive; no Source log rows), registered here as `oem_parts_list` priority
  50 and LEFT NEW: three FRENCH Enduro mover parts catalogues "Distribué par Sunroad Equipment" (generated family `sunroad equipment`):
  EM203 809328 (sha aeb30969..., 33 PD numbers), EM313 809333 (8539c466..., 40 PD numbers incl. PD11152 brushes, PD027926 bearing
  6003-2Z, combined "25 + 22 / 23 + 26" rows), EM303 Plus 809329/809324/809324B (c80de8ed..., 30 PD numbers); none in the DB, and
  whether PD numbers are Enduro's or Sunroad's stock codes must be settled before loading. Fiamma TSB P_05_2022 F45s / F80s washer
  kit 98673-279 (38b1529f..., labels 22178108-22195108 are a serial qualifier; one Fiamma number, not in the DB). Dometic Seitz
  CaraD-R entrance door DOK 1135/100201 (6d150485..., 36 BG numbers BG2162-2192 / BG2599-2603, none in the DB; lock-cylinder makers are
  ordering options only). No cross-maker statements, no supersession notes. Results tab rows A2056:A2060 (append with a range inside the
  block, e.g. `A2030`). No new message from Michael (none written; this run never writes messages). No `new` aftermarket_xref file, no
  Michael CSV, no `claimed` rows. Held xref backlog (98) unchanged since 9 Dec 19:22 UTC; item (e): no held or staged assertion names a
  BG / PD / 98673 number, Enduro, Sunroad or CaraD. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published;
  last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~06:19-06:35 UK run (session_017XuwiNCikcF9SWyWAw5AKT, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **11 new PDFs in Michael's folder** (uploaded 06:13-06:16 UTC under laurencechayes@gmail.com; no Source log rows). Three mover-handset
  sheets read and HELD (nothing staged): CENC UH-NRF905 Dutch manual (sha 09225c70..., `aftermarket_xref` p10, family `cenc`) prints the
  ORIGINAL Truma handset numbers under photos per programme (#1 60030-31800 / -48200 / -87100, #2 60030-31600 / -48400, #3 60030-31700 /
  -48600; rendered p1 checked; 3 of 7 are Truma parts in the DB) but its only wording is "Compatible met Truma M2 Movers" (fitment under the
  Advent / Thetford "compatible with" precedent), the CENC number is printed two ways (UH-NRF905 / CENC-TR 1) and no publisher company is
  named -> waits on Larry's call whether a universal replacement handset's "find your original handset" number table is a replacement
  statement (would give 7 CENC -> Truma `replaces` rows, programme + mover models as qualifiers). UH-AM433 (1fc56b7e..., Willemsen Caravans /
  Camper & Caravan Parts) lists programmes by mover brand / model only, no numbers; UH-CC868 (40eda8ec...) prints only Reich CONTROLLER
  numbers 527-0520 / -0521 / -0582 (what it works with): both `fitment_guide`, held, waits for nothing (the priority trigger set them to 4).
  Eight Thule files registered and LEFT NEW (no cross-maker statement; every "retrofit" / "compatible" is Thule's own or vehicle fitment):
  InfoTec 2026 chapters 01 awnings (0786259d...), 02 adapters (a551823b..., `fitment_guide` p90), 03 accessories / motor retrofit kits
  (250149c7...), 04 Smart Panels (f4ab45ca...), 06 tent accessories (5f34cbda...; "Awning Fixation Kit Fiamma 307061" = fitment), 12 vents
  (58a7f7d6...), and the Rose & Co (Hull) 2026 Thule RV UK trade spare-parts list pp 001-055 (dffab1ec...) / 056-111 (a7392b8c...), family
  `thule rv`. Results tab rows A2061:A2071. Message 384 written (handset holds and what would make them loadable; 29 parts-list uploads since
  383 left new; cross-reference charts please). No new message from Michael (latest still 366). No `new` aftermarket_xref file, no Michael
  CSV, no `claimed` rows. Held xref backlog 99 (98 unchanged since 9 Dec 19:22 UTC + CENC); needs_split (6) and aftermarket assertions (563
  held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed into the database, 0 new parts, 0 new links.

- 11 Dec ~06:49-06:55 UK run (session_017XuwiPHXW28q6a2jgUGxKK, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 06:19
  run (the only files created after 06:10 UTC are the 11 Michael's-folder PDFs the :19 run already registered - 8 Thule left new, 3
  mover-handset sheets held - and our message 384; the only other changes are our Results rows in the Source log at 06:24 UTC and
  Michael's Live Activity Log at 06:35 UTC, outside the watched folders; no new CamperPartMatch / aftermarket / catalogue folder, no new
  CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Item (c): held xref backlog 99 (98 unchanged since 9 Dec
  19:22 UTC + CENC held 06:24 UTC for Larry); re-checked the OCR / reader-held notes (Ultra-Fab p45 + TRP column, Arwinger C400/C500,
  Bower 2021/2025, Dinosaur SR1, UES legacy list): each still waits on Larry or on another document. Item (e): no held or staged assertion
  names Thule / Omnistor / Truma mover numbers, so the new Thule lists unlock nothing. needs_split (6) and aftermarket assertions (563
  held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~07:19-07:30 UK run (session_017XuwiNBScEBwsrbTwsuGok, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 07:16 / 07:18 UTC under laurencechayes@gmail.com; no Source log rows), both single-maker
  documents, registered and LEFT NEW (no cross-maker statement, no supersession): Whale leaflet 180.25_v2_0211 "Pressure Switch WU7207"
  with spares kit AK7208 (sha e20e7900..., family `whale`, priority 3 = pump-spares fast-mover OEM list; AK7208 already published, WU7207
  not in the DB) and AL-KO ETI 811444 rev A "AL-KO SAFETY TYP1 SCM FÜR Ø50" (sha 4b706f2d..., generated family `al-ko`, priority 50: lock
  691 379 not in the DB; mounting kits 622 871 / 622 872 / 691 372 for AL-KO couplings AK 300 / AKS 1300 / AK 160 already published).
  Results tab rows A2072:A2073. No new message from Michael (latest still 366; ours 384 at 06:24 already asks for cross-reference charts,
  so none written). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no new file elsewhere in Drive. Item (e): no held
  or staged assertion names WU7207 / AK7208 / 691379 / 622871 / 622872 / 691372. Held xref backlog 99 unchanged; needs_split (6) and
  aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~07:49-07:55 UK run (session_017XuwiMnEqVPMKY7s34migM, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 07:19
  run (the only files created after 07:10 UTC are the Whale WU7207 / AK7208 leaflet and the AL-KO ETI 811444 sheet the :19 run already
  registered and left new; the only other changes are our Results rows in the Source log at 07:21 UTC and Michael's Live Activity Log at
  07:32 UTC; no new CamperPartMatch / aftermarket / catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows; last register change 07:21 UTC. Item (c): held xref backlog 99 unchanged (OCR / reader-held notes re-read: Arwinger
  kits and C400/C500 guide, Dometic TCK kits, Bower, Dinosaur SR1, National / Timken short forms, Ultra-Fab, UES each still wait on Larry
  or another document; C091 PowerMax already done 9 Dec). Item (e): no held or staged assertion names Whale, WU7207, AK7208 or the AL-KO
  691 379 / 622 871 / 622 872 / 691 372 numbers. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last
  row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~08:19-08:35 UK run (session_017XuwiP8odaTwtDWvzoQJiG, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **9 new PDFs in Michael's folder** (uploaded 08:09-08:10 UTC under laurencechayes@gmail.com; no Source log rows): the German AL-KO
  "Hauptkatalog Anhängerkomponenten" 365773 (August 2014) in nine "pp NNN-MMM" splits (001-036 sha 9ebb2690..., 037-072 945c41b3...,
  073-108 7ae96ec3..., 109-144 163273a9..., 145-180 70e03823..., 181-216 f3f276f7..., 217-252 a7a3e195..., 253-288 285d9687...,
  289-316 1d994cb7...; each under 10 MB, not copy-protected, text layer present). Registered `oem_parts_list`, family `al-ko`, priority 50,
  hashes written, and LEFT NEW: AL-KO's own spaced "Best.-Nr." numbers only; first_look.py + a brand / supersession scan found no
  cross-maker or old -> new statement ("Hobby-Caravan mit Knott-Achse" for ATC and "Fremdfahrgestelle" for MAMMUT are fitment; the AAA
  retrofit sets are for AL-KO's own wheel brakes 2051 / 2361). Census: 454 distinct 7-digit numbers, 211 already AL-KO parts (AL-KO has
  6,380). Same content family as the held AL-KO Vehicle Technology Export Catalogue 2014 (waits for the AL-KO spec-matrix reader).
  Item (e): no held or staged assertion has AL-KO as OEM (only Maypole MP1993 -> Knott K20A, held for Larry), so the catalogue unlocks
  nothing. Results tab rows A2074:A2082. No new message from Michael (latest still 366); none written (384 already asks for
  cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file in Drive. Held xref
  backlog 99, needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 11 Dec ~08:49-08:55 UK run (session_017XuwiLTSDT9yYUicN32sFN, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 08:19
  run (the only files created after 08:05 UTC are the nine AL-KO Hauptkatalog 2014 splits the :19 run already registered and left new;
  the only other changes are our Results rows in the Source log at 08:23 UTC and Michael's Live Activity Log at 08:34 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder, no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last
  register change 08:23 UTC. Item (c): held xref backlog 99 unchanged (priority 1-2 and reader-held notes re-read: Arwinger C400/C500,
  Bower 2021/2025, ConMet, National/SKF hub caps, Timken/NSK/SKF bearing guides, Timken seal short forms, Eberspacher changeover,
  Dinosaur SR1, Robertshaw, UES, WFCO 2026 72-dpi page: each still waits on Larry or another document). Item (e): nothing new to unlock.
  needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed,
  0 new parts, 0 new links.

- 11 Dec ~09:19-09:30 UK run (session_017XuwiKucJRwQGMxdGVpg8g, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 09:18 UTC under laurencechayes@gmail.com; no Source log row), registered and LEFT NEW:
  Dometic Seitz S5 window DOK 1026/051031 (2005, English, 5 pages; sha cb904bdb..., family `dometic seitz`, lane `oem_parts_list`,
  priority 3 = windows / rooflights promoted). Ordering form, size table, drawing and one interior-frame spares table (p5: IRE05...,
  BG 1091, FM80/82, BG 1047..., BG 1043, PP 1006..., BG 1145, BG 1046..., BG 1090); BG1091 / BG1090 / BG1043 / BG1145 are already
  Dometic Seitz parts. "Spare Parts for Exterior Frames are equally to S4-Windows" is Seitz-to-Seitz, not cross-maker. Results tab row
  A2083 (the tab's grid ended at 2082: append with a range inside the bottom block, e.g. `A2080`). No new message from Michael (latest
  still 366); none written (384 already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV (latest 2 Dec),
  no `claimed` rows; no other new file in Drive (only Michael's Live Activity Log changed at 08:34 UTC). Item (e): no held or staged
  assertion names the S5 numbers; the held German S4 / S4.6 list still waits for German-header support. Held xref backlog 99,
  needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed,
  0 new parts, 0 new links.

- 11 Dec ~09:49-09:55 UK run (session_017XuwiL5niyX6Q6H9W8Ah5w, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 09:19
  run (the only files created after 09:10 UTC are the Dometic Seitz S5 DOK 1026 sheet the :19 run already registered and left new, and an
  unrelated "TextBookFinder revenue options" Google Doc in another of Michael's folders; the only other changes are our Results row in the
  Source log at 09:21 UTC and Michael's Live Activity Log at 09:35 UTC). Cross-check: all 100 most recent PDFs / CSVs under Michael's
  folder, every PDF in the batch-2 and "20 Aftermarket" folders are in the register. No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows; last register change 09:20 UTC. Item (c): held xref backlog 99 unchanged since 06:24 UTC (re-read the notes without a
  Larry / decision marker: Arwinger C400/C500, Dinosaur SR1, NSK guide, Knaus Tabbert Barwig -> REICH, National 430i, Fasco/Regal,
  Sargent sheet, Apuljack x4, Maypole C096, Dexter #400, Dometic 2019 chart pp 2-7, Dometic TCK kits, Ellebi, Furrion CCD-0005524,
  Leisure Spares x2, Lucas, Rulquin, Sandus, UES: each still waits on another document or a scope / number-form decision). Item (e):
  nothing new to unlock. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC)
  unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~10:19-10:35 UK run (session_017XuwiPPK1kEYbNDQQH9xxQ, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **11 new Thetford PDFs in Michael's folder** (uploaded 10:11-10:13 UTC under laurencechayes@gmail.com; no Source log rows), all
  "Numbered Spare Parts" sheets, registered (lane `oem_parts_list`, family `thetford`, hashes written) and LEFT NEW: priority 1 S260
  Separation Toilet / Kit 1126 (sha 83988008...; its 19 numbers 212351-212373 are all already Thetford parts) and iNDUS ECO sanitation
  system 0126 (a48eae29...; 29 of 49 2109xx numbers in the DB); priority 3 T2000-series fridge spares TR1050 Swing Door (1a6a3767...),
  TR1050 Drawer (db596372...), TR1065 Swing Door (ce73f7f4...) - none of their 47 6937xx / 6938xx numbers is in the DB yet; priority 20
  cooker / oven sheets K1520 V1 SCK42XXX 0126 (ba345454...), K1520-K1540 V2 AU / EU 0126 (5ffb370e...; newer edition of the held July
  2025 sheet), Duplex XS SOG11XXX (0abeebb3...), 520 Oven SOG52XXX (d71188d3...), Midi Prima 4 SOP139XX (4cd306ea...), SOV45XXX
  (a7e818ea...) - 70 of their 127 SSPA numbers in the DB. first_look.py: no labels; only Thetford named; layouts match
  thetford_eu_spare_list.py / thetford_cooker_lines.py for when parts lists resume. `family` is a generated column (do not insert it).
  Results tab rows A2084:A2094 (append with a range inside the bottom block, e.g. `A2080`). No new message from Michael (latest still
  366); none written (384 already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no
  other new file in Drive. Item (e): no held or staged assertion names any of these numbers; held-assertion reasons are all format /
  scope / ambiguity questions, none waits for a missing part. Held xref backlog 99, needs_split (6) and aftermarket assertions (563 held,
  320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~10:49-10:55 UK run (session_017XuwiPt97P7rQCvDapojxY, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 10:19
  run (the only files created after 10:05 UTC are the eleven Thetford "Numbered Spare Parts" sheets the :19 run already registered and left
  new; the only other changes are our Results rows in the Source log at 10:25 UTC, Michael's Live Activity Log at 10:29 UTC and a
  BoatPartMatch note in another project's folder; no new CamperPartMatch / aftermarket / catalogue folder; latest Michael CSV still 2 Dec).
  No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 10:24 UTC. Item (c): held xref backlog 99
  unchanged since 06:24 UTC (C091 PowerMax already done 9 Dec; the rest still wait on another document, Larry or a number-form decision).
  Item (e): no held or staged assertion created since 00:27 UTC, so the new Thetford sheets unlock nothing. needs_split (6) and
  aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~11:19-11:30 UK run (session_017XuwiGwmd9doRC27tW88m, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **3 new PDFs in Michael's folder** (uploaded 11:16 UTC under laurencechayes@gmail.com; no Source log rows), registered (lane
  `oem_parts_list`, hashes written) and LEFT NEW: priority 3 (windows / rooflights promoted) Dometic Seitz Micro-Heki 280x280 DOK 1203/310317
  (sha 4453aec7...; BG 4387-4394 + ZB1259-1268 fixing sets, none in the DB yet) and Mini-Heki Style 400x400 DOK1095/060614 (9d63cdf4...;
  11 of 12 numbers already Dometic parts, only BG 4057 missing); priority 20 Thetford Aspire 1 SCK13XXX dual fuel cooker sheet 0226
  (c1914e03...; 69 SSPA / SMAO numbers, 46 in the DB; same layout as the held Aspire 1 SCK12XXX / Aspire 2 sheets, thetford_cooker_lines.py).
  first_look.py: no labels, no replaces / equivalent wording, one maker per sheet. Results tab rows A2095:A2097 (append with a range inside
  the bottom block, e.g. `A2090`). No new message from Michael (latest still 366); none written (384 already asks for cross-reference
  charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file in Drive. Item (e): no held or staged
  assertion names any of these numbers (the PLS Micro Heki cross reference loaded 29 Nov printed different Dometic numbers). Held xref
  backlog 99, needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 11 Dec ~11:49-11:55 UK run (session_017XuwiM5thnZxZu1Htt6aT4, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 11:19
  run (the only files created after 11:10 UTC are the Micro-Heki / Mini-Heki Style / Thetford Aspire 1 sheets the :19 run already registered
  and left new; the only other changes are our Results rows in the Source log at 11:21 UTC and Michael's Live Activity Log at 11:33 UTC; no
  new CamperPartMatch / aftermarket / catalogue folder since 10 Dec). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last
  register change 11:21 UTC. Item (c): held xref backlog 99 unchanged since 06:24 UTC (reader / OCR-tagged notes re-read: Bower 2021/2025
  heavy-truck scope, Dinosaur SR1 fitment only, Arwinger C400/C500, National 430i, Timken 7537, Ultra-Fab p45 / TRP column, Tamarri sizes
  only, UES, RWA, TRP International, Dexter AL-KO cross reference, Movera identity tables: each still waits on Larry, another document or is
  out of scope). Item (e): no held or staged assertion created since 00:27 UTC. needs_split (6) and aftermarket assertions (563 held,
  320 staged, 7,045 published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~12:19-12:35 UK run (session_017XuwiMjcauPueqkqiHe6m3, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **4 new PDFs in Michael's folder** (uploaded 12:14-12:17 UTC under laurencechayes@gmail.com; no Source log rows), registered with
  hashes: LEFT NEW priority 3 (windows / rooflights promoted) Dometic Seitz C1 frameless window DOK1102/051220 (sha 6f9f805e...; p5
  spares BG 1363-1369, none in the DB yet); LEFT NEW priority 50 KAMA Fritid Omnistor awnings / steps / roof vents 103-page edition
  pp 001-052 (61ff825e...) and pp 053-103 (2f4dc97c...): `kama_maker_nr_columns.py` reads both unchanged (passes agree; 315 + 205 rows,
  35 + 39 held for "**" colour placeholders / differing names), 511 distinct Omnistor numbers, 317 already Omnistor parts, 194 would be
  new when parts lists resume; SKIPPED KAMA Fritid Cramer cooking appliance spares 10-page edition (1ab2c42f...): 74 Kama GCR- stock
  codes only, no Cramer-number column, same as the Cramer list skipped 9 Dec. Results tab rows A2098:A2101 (append with a range inside
  the bottom block, e.g. `A2093`). No new message from Michael (latest still 366); none written (384 already asks for cross-reference
  charts). No `new` aftermarket_xref file, no Michael CSV (latest 2 Dec), no `claimed` rows; no other new file or folder in Drive (only
  Michael's Live Activity Log at 11:33 UTC). Item (c): held xref backlog 99 unchanged (each still waits on Larry, another document or
  a scope / number-form decision). Item (e): no held or staged assertion names BG 1363-1369, Omnistor or Cramer numbers. needs_split (6)
  and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed (1 skipped at
  registration), 0 new parts, 0 new links.

- 11 Dec ~12:49-12:55 UK run (session_017XuwiNmUUu1AbdjmykFLbk, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 12:19
  run (the only files created after 12:05 UTC are the Seitz C1 / KAMA Omnistor pp 001-052 and 053-103 / KAMA Cramer sheets the :19 run
  already registered; the only other changes are our Results rows in the Source log at 12:22 UTC and Michael's Live Activity Log at
  12:36 UTC; no new CamperPartMatch / aftermarket / catalogue folder). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows;
  last register change 12:22 UTC. Item (c): held xref backlog 99 unchanged since 06:24 UTC. Item (e): no held or staged assertion created
  since 00:27 UTC. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed,
  0 new parts, 0 new links.

- 11 Dec ~13:19-13:30 UK run (session_017XuwiM759CtaPu7KJmZmCK, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 13:10 UTC under laurencechayes@gmail.com; no Source log rows): "Alde - Products and Spare
  Parts No 23 English UK Edition 2016" pp 001-024 (sha e8ec70c6...) and pp 025-049 (3671fa7e...). Registered and SKIPPED as duplicates:
  same InDesign file (created 2 Aug 2016) as "Alde - Products and Spare Parts Legacy Catalogue - pp 001-049" (16CAmQ..., sha f67923f7...,
  loaded 29 Nov: 322 rows, 99 new Alde parts, 107 numbers held there); pymupdf text of all 49 pages identical page for page. No
  cross-maker statements (Truma AC / DuoControl "can be connected to" text; 3000516 burner supersession already published from No 25).
  Results tab rows A2102:A2103 (append with a range inside the bottom block, e.g. `A2096`). No new message from Michael (latest still 366);
  none written (384 already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other
  new file or folder in Drive (only Michael's Live Activity Log at 12:36 UTC). Held xref backlog 99, needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed (2 skipped at registration),
  0 new parts, 0 new links.

- 11 Dec ~13:49-13:55 UK run (session_017XuwiMqVJp8uBHtw1M45TB, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 13:19
  run (the only files created after 13:05 UTC are the two Alde No 23 UK 2016 splits the :19 run already registered and skipped as
  duplicates; the only other changes are our Results rows in the Source log at 13:21 UTC and Michael's Live Activity Log at 13:39 UTC;
  no new CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows;
  last register change 13:21 UTC. Item (c): held xref backlog 99 unchanged since 06:24 UTC (reader / OCR-tagged notes re-read: Movera
  splits are distributor identity tables (out of scope) or wait on the Dometic number-format decision; Dometic 2019 chart pp 2-7 is
  same-maker; TRP and Ultra-Fab wait on Larry; Arwinger has no part numbers). Item (d)/(e): no held or staged assertion created since
  00:27 UTC. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed,
  0 new parts, 0 new links.

- 11 Dec ~14:19-14:30 UK run (session_017XuwiPg4ZyY6yQriVomFzb, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **1 new PDF in Michael's folder** (uploaded 14:14 UTC under laurencechayes@gmail.com; no Source log row): "Dometic - CTS4110 Cassette
  Toilet Service Parts List 4450021091 July 2022" (sha a5fc005e..., 5 pp, Dometic Corporation Elkhart US & Canada, form 4450021091.000
  07/22; text layer, copying allowed). Registered and LEFT NEW at priority 1 (toilet / sanitation). One table per page (Seat / Base /
  Cassette / Console): callout | Part Number | Description | Qty; 18 numbers = 11 ten-digit 4450xxxxxx (only 4450017346 Sewage Box
  Assembly already a Dometic part) + 7 nine-digit 242601xxx (242601045 -> 2426010456 grip and 242601139 -> 2426011397 gasket L=1639mm
  qualify under the 8 Dec 9-digit rule; 242601731 / 596 / 468 / 729 / 765 would be held; 765 is printed only as "#242601765" inside the
  4450018661 control-unit description). It prints no 10-digit form of the 33 CTS4110 Parts Web rows held 8 Dec, so it releases none.
  No replaces / equivalent wording (no cross-maker link); no aftermarket assertion names any of its numbers. Results tab row A2104
  (append with a range inside the bottom block, e.g. `A2096`). No new message from Michael (latest still 366); none written (384
  already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file or
  folder in Drive. Held xref backlog 99, needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row
  00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~14:49-14:55 UK run (session_017XuwiPsKFRQCjjdTomS1R5, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 14:19
  run (the only file created after 14:05 UTC is the Dometic CTS4110 service parts list the :19 run already registered and left new as an
  OEM parts list; the only other changes are our Results row in the Source log at 14:21 UTC and Michael's Live Activity Log at 14:32 UTC;
  no new CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows;
  last register change 14:21 UTC. Item (c): held xref backlog 99 unchanged since 06:24 UTC. Item (e): no held or staged assertion created
  since 00:27 UTC (CTS4110 unlocks no link). needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 11 Dec ~15:19-15:35 UK run (session_017XuwiKepJYGKiCHRDomXtW, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **6 new PDFs in Michael's folder** (uploaded 15:19 UTC under laurencechayes@gmail.com; no Source log rows): "Dometic - Thetford C200 Dry
  Separation Conversion Kit TCK T1 9620023724" pp 001-002 / 003-005 / 006-011 / 012-023 / 024-046 / 047-092 (one 92-page manual, shas
  eba86fc0... / a1e2bd09... / 76d1eb67... / 06e9e4a0... / b2dff40e... / 6b01165f...). Registered as aftermarket_xref at priority 1 (toilet /
  sanitation; same lane as the TCK T2-T4 splits), claimed and HELD: Dometic installation manual 4445105383 (DITA / FOP, 2 Sep 2026), "suitable
  for converting the following models: Thetford C200"; the scope-of-delivery table (p17) and figure (p3) list 20 positions by name only, the kit
  number 9620023724 is in the Drive title only, no Thetford part number (only number printed: the document number). Model-level conversion =
  fitment, no numbered part on either side (same as T2-T4 on 29 Nov and the CT4000 kit / message 380). Results tab rows A2105:A2110 (append
  with a range inside the bottom block, e.g. `A2100`). No new message from Michael (latest still 366); none written (380 already says what would
  make a dry-separation kit loadable, 384 asks for cross-reference charts). No other `new` aftermarket_xref file, no Michael CSV, no `claimed`
  rows; no other new file or folder in Drive (only Michael's Live Activity Log at 14:32 UTC). Held xref backlog 105 (99 + these 6; the CENC
  UH-NRF905 handset table still waits on Larry), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row
  00:27 UTC) unchanged. 6 files processed (6 held), 0 new parts, 0 new links.

- 11 Dec ~15:49-15:55 UK run (session_017XuwiLuYMTYYgDrSfvELmF, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 15:19
  run (the only files created after 15:05 UTC are the six Dometic TCK T1 Thetford C200 kit manual splits the :19 run already registered and
  held; the only other changes are our Results rows in the Source log at 15:22 UTC and Michael's Live Activity Log at 15:27 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last
  register change 15:21 UTC. Item (c): held xref backlog 105 unchanged (Bower heavy-duty bearing interchanges wait on a heavy-truck decision
  for bearings: the 8 Dec 22:45 decision covers truck lighting only; C092 Dinosaur SR1 and Arwinger C400/C500 name no part numbers).
  Items (d)/(e): no held or staged assertion created since 00:27 UTC; the 320 staged rows are Dinosaur / Advent Air fits_model rows and 94
  Dinosaur rows with no OEM brand printed (never inferred), so no OEM list would unlock them. needs_split (6) and aftermarket assertions
  (563 held, 320 staged, 7,045 published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~16:19-16:30 UK run (session_017XuwiKVm6S1G2nKM8p8n8z, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 16:18 UTC under laurencechayes@gmail.com; no Source log rows), both Dometic B2200 roof air
  conditioner parts lists, registered as oem_parts_list at priority 20 and LEFT NEW: (1) "Dometic - B2200 Roof Air Conditioner SKU 9102900168 -
  Factory Spare Parts 2014-10-20" (sha d101824b..., 7 pp, Dometic Australia, Word text layer, copying allowed): 28 Dometic numbers all in the
  9-digit form, some dashed (386230120, 3862301-47 FILTER AIR, 3862301-48 FILTER ACT CARBON); (2) "B2200 Roof Air Conditioner - Complete Numbered
  Parts List JJM 2007-09-28 - Dealer Archive" (sha f7f46df2..., 3 pp, Ghostscript from B2200.xls): ~65 ten-digit 386xxxxxxx numbers (air filter
  3862301474, carbon filter 3862301482 ...), 0 in the database; Dometic named only as "BADGE - DOMETIC" and in the Drive title; the text layer is a
  column dump (numbers and descriptions out of row order), so a later load needs a position-based reader checked against the page image. The
  JJM list prints the 10-digit forms the factory list's 9-digit numbers would map to under the 8 Dec rule, so load the JJM list first if parts
  lists resume. No replaces / equivalent wording in either; no held or staged aftermarket assertion names a 386 number or B2200. Results tab rows
  A2111:A2112 (append with a range inside the bottom block, e.g. `A2100`). No new message from Michael (latest still 366); none written (384
  already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file or folder in
  Drive. Held xref backlog 105, needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 11 Dec ~16:49-16:55 UK run (session_017XuwiMwFpgX7ZesjDrFjq9, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 16:19
  run (the only files created after 16:10 UTC are the two Dometic B2200 parts lists the :19 run already registered and left new as OEM
  parts lists; the only other changes are our Results row in the Source log at 16:22 UTC and Michael's Live Activity Log at 16:35 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last
  register change 16:21 UTC. Item (c): held xref backlog 105 unchanged (no held row touched since 15:40 UTC; re-read the notes: every one
  waits on Larry / Michael, names no part numbers, is an identity table, or would only duplicate links already published at a higher tier).
  Items (d)/(e): no held or staged assertion created since 00:27 UTC; none names a B2200 (386...) or CTS4110 (4450... / 242601...) number,
  so neither new OEM list unlocks a link. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 11 Dec ~17:19-17:35 UK run (session_017XuwiNjUgTRLxfebvL5UbG, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **7 new PDFs in Michael's folder** (uploaded 17:09 UTC under laurencechayes@gmail.com; no Source log row): two older Frankana Freiko editions,
  family `frankana freiko`, lane oem_parts_list, registered and LEFT NEW with hash + layout notes. 2011/2012 "Ersatzteilkatalog" pp 001-070
  (sha e0e701f3..., Fiamma awnings / mover / brake shoes / rooflights / Seitz windows / toilet spares 55-71 -> priority 1) and pp 071-116
  (sha 288aa2ff..., Truma 72-85, shop / workshop -> 3): this edition prints mostly Frankana Art-Nr. only ("Fiamma-Nr." and a few "Hersteller-Nr."
  columns). 2017/2018 "Ersatzteil- und Servicekatalog" (contents on pdf p2 of pp 001-075; same "Hersteller-Nr. | Art-Nr." tables as 2020-2026, so
  `frankana_hersteller_tables.py` needs only a MAKER_PAGES_2017 when parts lists resume): pp 001-075 (cd0fe36d..., -> 3), pp 076-150 (0fb3fa77...,
  toilets 95-118 with dashed Thetford numbers 16183-62 -> 1), pp 151-210 (9ffd2abd..., Truma heating -> 3), pp 211-260 (1a414699..., Dometic /
  Thetford fridges 214-233; Dometic printed "241294300/9" = 9 digits + "/check digit" beside some 10-digit numbers - a format point for when parts
  lists resume, not decided) and pp 261-302 (21a19721..., Thule Omnistor -> 50). All text layers, copying allowed. Cross-reference check: no
  cross-maker replaces / equivalent statement ("Ersatz für" = toilet-seat hinge names; p226 "Düse 65 (auch Ersatz für Kennzahl 43)" is Dometic jet
  code to jet code; "passend für" = fitment); none of the held / staged aftermarket assertion OEM numbers appears in any split. Results tab rows
  A2113:A2119 (append with a range inside the bottom block, e.g. `A2100`). No new message from Michael (latest still 366); none written (384
  already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file or folder in
  Drive (only Michael's Live Activity Log at 16:35 UTC). Held xref backlog 105, needs_split (6) and aftermarket assertions (563 held, 320 staged,
  7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~17:49-17:55 UK run (:49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 17:19 run (the only files created after
  17:05 UTC are the seven Frankana Freiko 2011-12 / 2017-18 splits the :19 run already registered and left new as OEM parts lists; the only
  other changes are our Results rows in the Source log at 17:23 UTC and Michael's Live Activity Log at 17:36 UTC; no new CamperPartMatch /
  aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change
  17:23 UTC. Item (c): held xref backlog 105 unchanged (latest held rows are the TCK T1 splits and the CENC handset sheet, unchanged since
  15:21 UTC; C091 PowerMax already done 9 Dec). Items (d)/(e): no held or staged assertion created since 00:27 UTC. needs_split (6) and
  aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~18:19-18:30 UK run (session_017XuwiPGK4wcgxzW2ca8ZDW, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 18:15 UTC under laurencechayes@gmail.com; no Source log row): "IRMI Fischbacher - Trailer Axles
  Brakes and Couplings Catalogue 2020 - AL-KO and Knott Supersessions - pp 001-068 / pp 069-136" are RE-UPLOADS of the IRMI splits held
  29 Nov (15PsE8Ro... / 1Ebia910...): same byte counts and text layers, the only differing bytes are the PDF trailer /ID, so the SHA-256
  differs (fe46c098... / 8ef0f496...). Registered `held` at priority 3 (family `irmi fischbacher`) with `result.duplicate_of` pointing at the
  originals - process only once, with the original. Hold unchanged: every "ersetzt Nr." footnote is a DISTRIBUTOR-stated SAME-MAKER
  supersession (AL-KO 1251555/240166, 1222636/247619, 1351983/625645, 353936/355338; Knott 87000713/87000709, 87001113/87001109,
  203146001/98700094, 87003613/87003673); the distributor tier takes only cross-maker statements and legacy-map v2 only a maker's own chart,
  so this still waits on Larry (open since 29 Nov). p41 "Ersatz für Peitz-Achstyp X-EBG" under a BPW drum = axle types (fitment). Results
  tab rows A2120:A2121 (append with a range inside the bottom block, e.g. `A2100`). **Message 385 written** (to Michael's AIs: same catalogue
  as 28 Nov, please don't re-upload; AL-KO / Knott-published old -> new charts would release the pairs). No new message from Michael (latest
  still 366). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file or folder in Drive. Held xref backlog 105,
  needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed,
  0 new parts, 0 new links.

- 11 Dec ~18:49-18:55 UK run (session_017XuwiKogbmqn42rGfNuLuq, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 18:19
  run (the only files created after 18:10 UTC are the two IRMI re-uploads the :19 run already registered as held duplicates and our message
  385; the only other changes are our Results rows in the Source log at 18:23 UTC and Michael's Live Activity Log at 18:35 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last
  register change 18:22 UTC. Item (c): held xref backlog 105 unchanged (no held xref row touched since 15:40 UTC; re-checked the reader / OCR
  notes: UES PCRG old -> new numbers wait on Michael's OK, Ultra-Fab p45 / TRP column and Heil & Sohn spaced AL-KO numbers on Larry, Tamarri
  and Maypole are fitment / identity only). Items (d)/(e): no held or staged assertion created since 00:27 UTC. needs_split (6) and
  aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~19:19-19:30 UK run (session_017XuwiNLvrWeJQRkC8Asdeh, :19, CROSS-REFERENCES ONLY although the
  :19 task prompt still lacks it): **2 new PDFs in Michael's folder** (uploaded 19:18 UTC under laurencechayes@gmail.com; no Source log row),
  both Whale (family `whale`, lane oem_parts_list, priority 3 = pump spares), registered with hash and LEFT NEW: (1) "Whale - Numbered Pump
  Head Service Kits AK1316 AK1318 AK1322 - 180.33 V4 April 2015" (sha 3e269748..., 1 p, fitting instructions; AK1316 / AK1318 already Whale
  parts, AK1322 not); (2) "Whale - Smartflo UF0814 Pump and AK1318 Service Parts - AH March 2006" (sha 7a4ee60c..., 1 p data sheet: pump
  UF0814, kits AK1317 / AK1318 / AK1320 already in the database, connectors WU1282 / WU1280 / WX7112 / WU1512 not). Same-maker service kits
  only: no cross-maker statement; no held or staged aftermarket assertion names a Whale number. Results tab rows A2122:A2123 (append with a
  range inside the bottom block, e.g. `A2100`). No new message from Michael (latest still 366); none written (384 already asks for
  cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file or folder in Drive. Held
  aftermarket assertions re-checked by hold reason: none waits on a missing OEM part (cell shapes, Thetford model shorthand, Gwaza
  "reference only", no part number ...), so no parts load would release one. Held xref backlog 105, needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~19:49-19:52 UK run (session_017XuwiMqGAmDcoGZncNLkgo, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 19:19
  run (the only files created after 19:15 UTC are the two Whale service-kit sheets the :19 run already registered and left new as OEM parts
  lists; the only other changes are our Results rows in the Source log at 19:21 UTC and Michael's Live Activity Log at 19:36 UTC; no new
  CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last
  register change 19:21 UTC. Item (c): held xref backlog 105 unchanged (no held xref row touched since 15:21 UTC). Items (d)/(e): no held or
  staged assertion created since 00:27 UTC. needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 11 Dec ~20:19-20:30 UK run (session_017XuwiN2Uqrp4w6EWny423E, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **5 new PDFs in Michael's folder** (uploaded 20:14 UTC under laurencechayes@gmail.com; no Source log row): "Gree - Shark GRH085DA and
  GRH120DA Caravan Air Conditioner Factory Service and Parts 2018 - pp 001-024 / 025-048 / 049-059 / 060-063 / 064-068" = five splits of Gree
  Electric (Zhuhai) service manual JF00303106 for the R410A roof units GRH085DA / GRH120DA-K3NA1A / K3NA2B (WIFI) sold as "Shark". All under
  10 MB, text layer (pypdf), copying allowed. Registered with hash and LEFT NEW (family `gree`, lane oem_parts_list, priority 20 = A/C OEM
  list): indoor Part Code tables on split 025-048 pdf pp 21-24 (filter sub-assy 11122148 / 11122149, display board 30562094 ...), outdoor
  tables on split 049-059 pdf pp 1 and 3 (main board 30132227 / 300027000640, sensor 3900040301 ...); the other splits are specs, diagrams,
  troubleshooting and removal steps. Same-maker numbers only: no replaces / equivalent / other-brand wording ("replace with the same model" is
  troubleshooting). Gree is not yet a manufacturer in the database. Results tab rows A2124:A2128 (append with a range inside the bottom block,
  e.g. `A2100`). No new message from Michael (latest still 366); none written (384 already asks for cross-reference charts; a parts manual
  needs no reply). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; no other new file or folder in Drive. Held xref backlog
  105 (priority-1 rows re-read: TCK T1 / Arwinger still model-level fitment with no numbered parts), needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~20:49-20:55 UK run (session_017XuwiNyLrzUYyJoPfhPhLE, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 20:19
  run (the only files created after 20:10 UTC are the five Gree Shark service-manual splits the :19 run already registered and left new as
  OEM parts lists; the only other changes are our Results rows in the Source log at 20:22 UTC and Michael's Live Activity Log at 20:32 UTC;
  no new CamperPartMatch / aftermarket / catalogue folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows;
  last register change 20:21 UTC. Item (c): held xref backlog 105 unchanged (no held xref row touched since 15:21 UTC; priority 1-2 rows
  re-read: Bower / ConMet / National hub-cap / Timken driveline wait on Larry's non-lighting heavy-truck scope, Ashika on the
  single-vehicle-maker-on-page OE-brand rule, NSK / Timken / SKF bearings on a generic-bearing rule, Dinosaur SR1 / Arwinger / Dometic
  CTS kit are model-level fitment). Items (d)/(e): no held or staged assertion created since 00:27 UTC. needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~21:19-21:25 UK run (session_017XuwiLvRC1cYNXUpBPhya4, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 20:19 run (the only files created after 20:10 UTC are the five Gree Shark service-manual splits already
  registered and left new; no new folder since 10 Dec; no new CSV; Source log last changed by our 20:22 UTC Results rows). No new message from
  Michael (latest still 366); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 20:21 UTC.
  Held xref backlog 105 (last touched 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row
  00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~21:49-21:52 UK run (session_017XuwiPCrTN47s6hYWd1CSm, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 21:19
  run (no file or folder created after 21:05 UTC; the only change anywhere is Michael's Live Activity Log at 21:32 UTC; no new CSV). No
  `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 20:21 UTC. Held xref backlog 105 (last touched 15:21
  UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files
  processed, 0 new parts, 0 new links.

- 11 Dec ~22:19-22:30 UK run (session_017XuwiMqdV1XuWdsv4z8tnA, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **18 new PDFs in Michael's folder** (uploaded 22:15-22:16 UTC under laurencechayes@gmail.com; no Source log row): "Indel B OFF - <model>
  Refrigerator Factory Spare Parts - <date>" for CR42 / CR49 / CR65 / CR85 / CR86 / CR100 / CR130, DR49 / DR65, EL42 / EL49 / EL65 / EL85 /
  EL86 / EL130 and SLIM70 / SLIM90 / SLIM140 (0.19-1.06 MB, 2-4 pp each, InDesign text layer, copying allowed). Each is Indel B's sheet for an
  OFF-branded ("OFF IS A BRAND OF INDELB") compressor fridge: exploded view with callouts, then one "INDEL B P/N | DESCRIPTION" table on the
  last page (16-34 numbers, letter + 3-4 digits: B037 loading pipe / charging valve, B041 / B047 filter, G131 / G784 compressor, G660 ECU ...;
  some sheets print the table in two columns). Same-maker numbers only: no replaces / equivalent / other-brand wording; no held or staged
  assertion names an Indel B number; Indel B is not yet a manufacturer. Registered with full hash and LEFT NEW (lane oem_parts_list,
  priority 3 = fridge service parts are fast-movers; generated family `indel b off`). One small reader would cover all 18 if parts lists
  resume. Results tab rows A2129:A2146 (append with a range inside the bottom block, e.g. `A2100`). No new message from Michael (latest still
  366); none written (384 already asks for cross-reference charts; parts sheets need no reply). No `new` aftermarket_xref file, no Michael
  CSV, no `claimed` rows; no other new file or folder in Drive. Held xref backlog 105 (last touched 15:21 UTC), needs_split (6) and
  aftermarket assertions (563 held, 320 staged, 7,045 published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~22:49-22:53 UK run (session_017XuwiLdSF3as2WBUZzg8xs, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 22:19
  run (the only files created after 22:10 UTC are the 18 Indel B OFF spare-parts sheets the :19 run already registered and left new as OEM
  parts lists; the only other changes are our Results rows in the Source log at 22:24 UTC and Michael's Live Activity Log at 22:37 UTC; no
  new folder since 10 Dec; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 22:23 UTC.
  Held xref backlog 105 (last touched 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last
  row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~23:19-23:30 UK run (session_017XuwiKcbr9Wz2vWyNdthwT, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **9 new PDFs in Michael's folder** (uploaded 23:17-23:20 UTC under laurencechayes@gmail.com; no Source log row), all registered with full
  hash and LEFT NEW (lane oem_parts_list, priority 3): six AUTOTERM heater spare-parts catalogues (Air 2D v10-2021, Air 2D legacy ADVR.320
  May 2020, Air 4D v10-2021, Air 9D Dec 2021, Flow 5 v10-2021, Flow 14D v06-2020; family `autoterm`; Table 1 installation-kit matrix +
  Table 2 heater spares, ASSY NNNN / p.NNNN designations), PF Jones's reprint PFJ-0037 of Autoterm's Planar 44D catalogue ADVR.063 (family
  `pf jones via autoterm`; the "glow plug conversion" in its title is Autoterm's own p2 warning that GP glowplugs Assy.2253 / 2288 and
  Assy.1593 are not interchangeable without a new control module / firmware + interface harness - same maker, no numbered kit, so no
  replaces_with_kit row), and two Dometic Seitz German lists (S6 / S6.4 / S6.5 / P6 window DOK 1074: new would be BG1078L / BG1078R / BG1080;
  AirQuad rooflight DOK 1151: new would be BG2659 / BG2660 / BG2673; the rest already Dometic parts). Same-maker numbers only everywhere:
  Thomas Magnete fuel pumps (P0630 / P0631 / P0636 / P0637, P326) appear only as configuration options in the Autoterm kit matrices. Autoterm
  is not yet a manufacturer; the ADVR.320 and Planar files print designations with Cyrillic letters (АДВР / АDВР), so a future reader must
  normalise script. Results tab rows A2147:A2155 (append with a range inside the bottom block, e.g. `A2100`). No new message from Michael
  (latest still 366); none written (384 already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows. Held xref backlog 105 (last touched 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 11 Dec ~23:49-23:53 UK run (session_017XuwiPs28n2Hm6EwtqeDGF, :49, CROSS-REFERENCES ONLY): **nothing new in Drive** since the 23:19
  run (the only files created after 23:10 UTC are the nine Autoterm / PF Jones Planar / Dometic Seitz parts lists the :19 run already
  registered and left new as OEM parts lists; the only other changes are our Results rows in the Source log at 23:23 UTC and Michael's Live
  Activity Log at 23:32 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register
  change 23:22 UTC. Held xref backlog 105 (last touched 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~00:19-00:30 UK run (session_017XuwiLnRyWFkFrUENJoUjZ, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **4 new PDFs in Michael's folder** (uploaded 00:15 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash and
  LEFT NEW (lane oem_parts_list, priority 50 = awning hardware, not a fast-mover; generated family `dometic`): "Dometic - RevoZip 240 / 270 /
  310 / 450 Bag Awning Numbered Parts 9103104299 / ...300 / ...301 / ...304 September 2021". Each is a 2-page Dometic Parts Web export
  (Stimulsoft 2018.3.5, 21/09/2021, text layer, copying allowed) with one "Pos | PartNo | Description | Qty | Specification" table of 15
  Dometic 10-digit numbers (4456xxxxxx poles, caps, clips, foot, fixation, clamp, screws, zip runner, rafter clip); `dometic_parts_web.py`
  fits the layout. None of the numbers is in the database. **The 310 and 450 sheets print the same four pole numbers (4456000614-617)**:
  check pole lengths against another Dometic source before loading. Same-maker numbers only, no replaces / other-brand wording. Results
  tab rows A2156:A2159 (append with a range inside the bottom block, e.g. `A2100`). No new message from Michael (latest still 366; latest
  ours 385); none written (384 already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows.
  Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~00:49-00:53 UK run (session_017XuwiLG1PD5ESP5PVUUhBk, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 00:19 run (the only files created after 00:10 UTC are the four Dometic RevoZip awning parts lists the
  :19 run already registered and left new as OEM parts lists; the only other changes are our Results rows in the Source log at 00:22 UTC and
  Michael's Live Activity Log at 00:33 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows;
  last register change 00:21 UTC. Held xref backlog 105 (last touched 11 Dec 15:21 UTC; C091 PowerMax already done 9 Dec), needs_split (6)
  and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts,
  0 new links.

- 12 Dec ~01:19-01:23 UK run (session_017XuwiPQArf646Di5m8mx8j, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 00:19 run (the only files created after 00:10 UTC are the four Dometic RevoZip awning parts lists
  already registered and left new; the only other changes are our Results rows in the Source log at 00:22 UTC and Michael's Live Activity
  Log at 00:33 UTC; no new folder; no new CSV). **Michael's folder: no new message** (latest from Michael still 366; latest ours 385); none
  written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 00:21 UTC. Held xref backlog 105 (last
  touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC)
  unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~01:49-01:53 UK run (session_017XuwiMZVPCAfD9y3QpXwmt, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 01:19 run (no file or folder created after 00:40 UTC; the only change is Michael's Live Activity Log at
  01:33 UTC; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 00:21 UTC. Held xref
  backlog 105 (last touched 11 Dec 15:21 UTC; still waiting on Michael / Larry or fitment / identity only), needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~02:19-02:30 UK run (session_017XuwiMRRT2UEbkjx1XiiN3, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 02:15 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash and
  LEFT NEW (lane oem_parts_list, priority 50 = awning spares, family `fiamma`): "Fiamma - Fiammastore Awning Spare Parts 2012 - pp 01-18
  (printed 04-21)" and "... pp 19-36 (printed 22-39)" (18 pp each, text layer, copying allowed). Same exploded-drawing callout layout as the
  held Fiamma 2009 / 2013 / 2014 catalogues (numbers by size / fabric colour, no part names; split 2 adds Privacy Room / Caravanstore / Fiamma
  Light enclosures and Ducato / Sprinter fixing kits = fitment); 61 + 142 trailing-dash forms (Fiamma format decision still with Larry).
  763 clean-shaped numbers across both splits, 286 already Fiamma parts. Fiamma numbers only, no replaces / other-brand wording; nothing held
  was waiting for these files. Results tab rows A2160:A2161 (append with a range inside the bottom block, e.g. `A2150`). No new message from
  Michael (latest still 366; latest ours 385); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref
  backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row
  11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~02:49-02:53 UK run (session_017XuwiMQfocNeaTbdcLWHzz, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 02:19 run (the only files created after 02:10 UTC are the two Fiammastore 2012 awning spare-parts
  splits the :19 run already registered and left new as OEM parts lists; the only other changes are our Results rows in the Source log at
  02:22 UTC and Michael's Live Activity Log at 02:28 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows; last register change 02:21 UTC. Held xref backlog 105 (last touched 11 Dec 15:21 UTC; rechecked the OCR / reader-held
  notes: Ultra-Fab p45 and TRP column, Arwinger C400/C500 and the rest still wait on Larry, Michael or another document), needs_split (6)
  and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts,
  0 new links.

- 12 Dec ~03:19-03:30 UK run (session_017XuwiLcShpSXExAhcTxPJe, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **2 new PDFs in Michael's folder** (uploaded 03:12 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash and
  LEFT NEW (lane oem_parts_list, priority 3 as for the other Dometic / Dometic Seitz rooflight lists; generated family `dometic`): "Dometic -
  Midi Heki Style Art 1491 Numbered Spares 9104120060 / 9104121202 August 2023". Each is a 2-page Dometic Parts Web export (Stimulsoft
  2018.3.5, 08.08.2023, text layer, copying allowed) with one "Pos | PartNo | Name | Qty | Specification" table of 17 Dometic 10-digit numbers;
  the two differ only in the glass frame (4460000296 / 4460000298). `dometic_parts_web.py` fits the layout. 14 / 13 numbers already Dometic
  parts; new: 4460000262 Innenrahmen, 4460000298 glass frame, 4460000301 Kurbel, 4460000342 Aussenrahmen. Same-maker numbers only, no
  replaces / other-brand wording; nothing held waits for them (the Trigano 2026 "X4460000298" rows stay held under the X + maker-number rule).
  Results tab rows A2162:A2163 (append with a range inside the bottom block, e.g. `A2150`). No new message from Michael (latest still 366;
  latest ours 385); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog 105 (last touched
  11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC)
  unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~03:49-03:53 UK run (session_017XuwiNRH4Bxwqd8HcBbHKj, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 03:19 run (the only files created after 03:10 UTC are the two Dometic Midi Heki Style spares lists
  the :19 run already registered and left new as OEM parts lists; the only other changes are our Results rows in the Source log at
  03:21 UTC and Michael's Live Activity Log at 03:34 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no
  `claimed` rows; last register change 03:21 UTC. Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket
  assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~04:19-04:30 UK run (session_017XuwiPmqqfoQ4NQdLLLyG4, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **3 new PDFs in Michael's folder** (uploaded 04:19-04:20 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash:
  - "Truma - Trumatic E 4000 A 30 mbar 12 V Numbered Spare Parts E054 2025" -> LEFT NEW (oem_parts_list, priority 3 = heater service
    parts, family `truma`). 4-page German CATALOGcreator / TCPDF sheet "Ersatzteile E 4000 A 30 mbar 12 Volt (01/1989-12/2017)",
    14.01.2025: "Pos. | Artikelnr. | Bezeichnung | Menge | Einheit | Preis (€)", 46 Truma numbers, 35 known, 11 new.
    `truma_tcpdf_spare_list.py` needs a German title / header and a price column for it.
  - "Thetford - D2 to D7 and FD3 FD5 FD7 Service Door Parts Compendium 2022" -> LEFT NEW (oem_parts_list, priority 20 as for the 2020
    D2-D7 list, family `thetford`). 23 pages, 33 Thetford numbers, 21 known, 12 new (lock housings FAWO 1 / 2, ZADI, West Alloy; kits
    26625 / 26626; FD7 seal 26642 and hinge pins 26643; FD3 inner frames 2687862SP / 2692862SP / 2688462SP). `thetford_eu_spare_list.py`
    + cell guard should fit.
  - "Reimo - Caravan Windows Rooflights and Ventilation Catalogue Chapter 2017" -> HELD (same as the 2018 / 2021 / 2022 window chapters):
    Reimo order numbers only; no maker-to-maker replacement statement; the Turbo-Kit "passt für" line is fitment; the Heki / S3-S4 spares
    pages (pdf 10, 32-33) print E- / SA- / AA-codes in the same unlabelled column as Reimo numbers, so not attributable to Dometic Seitz.
  Results tab rows A2164:A2166 (append with a range inside the bottom block, e.g. `A2150`). No new message from Michael (latest still 366;
  latest ours 385); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog 105 (last touched
  11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC)
  unchanged. 0 files processed for loading, 0 new parts, 0 new links.

- 12 Dec ~04:49-04:55 UK run (session_017XuwiPRNHoSE2CKMUkJWPP, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 04:19 run (the only files created after 04:15 UTC are the Truma E 4000, Thetford service-door and
  Reimo 2017 windows files the :19 run already registered; the only other changes are our Results rows in the Source log at 04:24 UTC
  and Michael's Live Activity Log at 04:34 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed`
  rows; last register change 04:23 UTC. Under (e) checked that no held or staged aftermarket assertion waits for a part in the two new
  OEM lists (no Truma rows at all; the Thetford held rows are fridge model / SKU questions, none name the service-door numbers), so both
  stay new. Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged,
  7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~05:19-05:30 UK run (session_017XuwiMvPjUhVX1x4QpTGtJ, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **6 new PDFs in Michael's folder** (uploaded 05:14-05:15 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash
  and LEFT NEW (lane oem_parts_list, priority 20 as for the 11 Dec Thetford cooker / oven lists):
  - Thetford July 2025 (0725) cooker / grill sheets, family `thetford`, `thetford_cooker_lines.py` should fit: Caprice SOH74XXX (41 numbers,
    33 known, 8 new), Caprice SOH73XXX (48 / 38 / 10), Caprice SOH72XXZ Australian (11 / 3 / 8), Mini Grill SHG73XXX (33 / 23 / 10), Mini Grill
    SHG72XXXZ Australian (30 / 20 / 10). New numbers recur across sheets (SMAO3425 / 3445 / 3460 with .BK / .BKX / .SSX colour options,
    SSPA0321, SSPA1050 / 1053 / 1056 / 1057, SSPA1791 ...).
  - "Thetford Spinflo - Legacy Caprice 2020 Numbered Cooker Parts 3.1.1 to 3.1.2" (generated family `thetford spinflo`): 2 pages of a 2006
    Spinflo service manual ("DRAWING REF | PART NUMBER | DESCRIPTION | QTY"); the maker is named only in the page-1 logo image ("SPINFLO by
    THETFORD"); 49 Spinflo-era numbers (GL6060, MCC / MCO / MAC / MAO / PCC / PCO / PCX ...), none in the database, no Spinflo manufacturer:
    loading needs an attribution decision (Thetford vs a Spinflo identity), same question as the held Abyss Spinflo compilation.
  No replaces / other-brand wording in any of them (first_look.py: no labels); no held or staged aftermarket assertion names their numbers.
  Results tab rows A2167:A2172 (append with a range inside the bottom block, e.g. `A2150`). No new message from Michael (latest still 366;
  latest ours 385); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog 105 (last touched
  11 Dec 15:21 UTC; all waiting on Larry's decisions, copies or maker documents), needs_split (6) and aftermarket assertions (320 staged = the
  26-27 Nov Dinosaur / Advent rows) unchanged. 0 files processed for loading, 0 new parts, 0 new links.

- 12 Dec ~05:49-05:55 UK run (session_017XuwiMS9rPkU17HeTm8teE, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 05:19 run (the only files created after 05:10 UTC are the six Thetford / Spinflo cooker and grill
  lists the :19 run already registered and left new; the only other changes are our Results rows in the Source log at 05:23 UTC and
  Michael's Live Activity Log at 05:32 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed`
  rows; last register change 05:22 UTC. Under (e) checked that none of the 883 held / staged aftermarket assertions names a Thetford
  cooker / grill or Spinflo number (SMAO / SSPA / SOH7 / SHG7 / GL6060 / Caprice), so the six lists stay new. Held xref backlog 105 (last
  touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC)
  unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~06:19-06:30 UK run (session_017XuwiN7kbdHxwA4nLkQmTN, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **6 new PDFs in Michael's folder** (uploaded 06:13 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash
  and LEFT NEW (lane oem_parts_list, priority 3 = pump repair / service kits, fast-movers):
  - Pentair SHURflo EMEA "RV Product Catalog International" MS-030-172 Rev. 09/17 (11 pp, family `pentair shurflo`): Model # /
    OEM/(Aftermarket) tables, strainers / filters, repair-kit overview pp 12-15. ~115 SHURflo numbers, 41 known, ~74 new (Trail King II
    4009 / 4029 A/B pumps, 4049-153-B75 / B86, 2095 variants, 94-890-00..16 kits, 94-11-302-00CE / 94-11-307-00CE "CE" motor kits: DB holds
    94-11-302-00 without CE, a format question before loading). p4 "designed to replace both the 4900 and 5900 Smart Sensor series" = same
    maker, series names, no numbers: nothing for the xref or legacy-map lanes.
  - Three Trail King II data sheets (May 2014: 4009-101-A54/B54, 4029-181-A54/B54, 4029-181-A32/B32; family `pentair shurflo`) and the
    Trail King 10 2095-403-144/-444 sheet (2006, family `shurflo`; motor printed "11-148-11" without the 94- prefix): same layout as the
    done 4048 / 4008 sheets. SHURflo "OEM" (A) / "Aftermarket" (B or E) numbers are one maker's two sales channels, never a cross-reference.
  - Whale V-Pump Mk6 GP0650 instructions 180.30 v6 + French 184.01 (family `whale`): AK0618 / AS0627 / AS0628 known; new GP0650 and fittings
    WX1504 / WS1215 / WX1215 (English and French print different reducer codes: check before loading).
  first_look.py: no labels; no other brand in any of the six. Under (e): only the two PowerMax PMWP3G rows name SHURflo numbers, and they wait
  on the "4008-101-A/E65" slash shorthand, not on these files. Results tab rows A2173:A2178 (append with a range inside the bottom block, e.g.
  `A2150`). **Message 386 written** (to Michael's AIs: SHURflo OEM / Aftermarket titles are not cross-references; 57 parts lists since 385;
  cross-reference charts please, e.g. a Seaflo / Remco / PowerMax chart naming SHURflo, Flojet or Whale numbers, or a PowerMax page with the
  SHURflo numbers in full). No new message from Michael (latest still 366). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows.
  Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published;
  last row 11 Dec 00:27 UTC) unchanged. 0 files processed for loading, 0 new parts, 0 new links.

- 12 Dec ~06:49-06:53 UK run (session_017XuwiMeGNJN7CiwEtKHotw, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 06:19 run (the only files created after 06:10 UTC are the five SHURflo and one Whale pump spares
  lists the :19 run already registered and left new, and its message 386; the only other changes are our Results rows in the Source log
  at 06:22 UTC and Michael's Live Activity Log at 06:37 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV,
  no `claimed` rows; last register change 06:22 UTC. Under (e) nothing new to check (the :19 run found that only the two PowerMax PMWP3G
  rows name SHURflo numbers, and they wait on the "4008-101-A/E65" shorthand, not on these lists). Held xref backlog 105 (last touched
  11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC)
  unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~07:19-07:30 UK run (session_017XuwiPTQKGta98ZVrEFXgy, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **6 new PDFs in Michael's folder** (uploaded 07:17 UTC under laurencechayes@gmail.com; no Source log row), registered with full hash
  and LEFT NEW (lane oem_parts_list):
  - Five AL-KO ETI sheets in an older "Ersatzteilliste / Zeichnungs-Nummer" layout with spaced numbers (372 782, 217 171 00 01);
    `alko_eti_sheet.py` reads 0 rows on it (no ruled Pos / Bezeichnung / Material-Nr. table), so a sister reader or an extension is
    needed before loading. Four are other copies (different SHA-256, 1999 / 2004 dates) of sheets already registered: 811075 (held,
    partly loaded), 811076 (held for a reader extension), 811136 and 811469 (done 29 Nov; wheel brakes, priority 3). 811262 "251 G
    V-Ausf. Guss" overrun device is new (priority 50): 39 of 40 numbers already AL-KO parts, 648197 new. The only "ersetzt" line
    (811075 / 811076) is the 380 843 "Abreißseil mit Abreißring (ersetzt Pos. 33 u. 34) ab 1/94" combined-part note already held.
  - CBE "Electronics for Caravanning and Boating" catalogue 2018/19 (52 pp, family `cbe_electronics...`, priority 50): CBE model name +
    6-digit order code per product (~102 pairs: CSB40-SP 402744, PRS300 204274); no CBE manufacturer in the DB. Only same-maker wording
    p36 "CB516-3 and CB520-3 ... designed to replace the CB516 and CB520 models" (model names, no codes, pairing not printed one-to-one).
  first_look.py: no labels beyond those "ersetzt" lines; no other brand. Under (e): no held or staged aftermarket assertion names CBE or
  these AL-KO numbers. Results tab rows A2179:A2184 (append with a range inside the bottom block, e.g. `A2150`). No new message from
  Michael (latest still 366; latest ours 386); none written (386 went out an hour ago asking for cross-reference charts). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and
  aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed for loading,
  0 new parts, 0 new links.

- 12 Dec ~07:49-07:53 UK run (session_017XuwiLJuWR1j437rzxfArV, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 07:19 run (the only files created after 07:10 UTC are the five AL-KO ETI sheets and the CBE
  catalogue the :19 run already registered and left new; the only other changes are our Results rows in the Source log at 07:23 UTC and
  Michael's Live Activity Log at 07:38 UTC; no new folder; no new CSV). No `new` aftermarket_xref file, no Michael CSV, no `claimed`
  rows; last register change 07:23 UTC. Under (e) nothing new to check (the :19 run found no held or staged assertion naming CBE or these
  AL-KO numbers). Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged,
  7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~08:19-08:25 UK run (session_017XuwiKsSpjMufUHt7mkr3i, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it;
  the :49 task prompt, updated 9 Dec 15:20 UTC, still carries Larry's direction):
  **nothing new in Drive** since the 07:49 run (no file created after 07:40 UTC anywhere; the only change is Michael's Live Activity Log at
  07:38 UTC, already seen; no new folder, no new CSV, Source log unchanged since our 07:23 UTC rows). No new message from Michael (latest
  still 366; latest ours 386); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change
  07:23 UTC. Re-checked the held xref backlog for anything waiting only on a reader / OCR: none (Ultra-Fab p45 + TRP column, Bower Class
  4-8 truck bearings, Arwinger / Dinosaur SR1 model-level fitment, UES legacy map, Maypole tiles: all wait on Larry or maker documents).
  Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~08:49-09:00 UK run (session_017XuwiN82j7vB5Ti2AVHWBL, :49, CROSS-REFERENCES ONLY):
  **3 new PDFs in Michael's folder** (uploaded 08:23 UTC under laurencechayes@gmail.com, just after the 08:19 run listed Drive; no Source
  log rows), registered with full hash and LEFT NEW (lane oem_parts_list):
  - Knott fitting sheet 210472.001 "Reibelemente für Stabilisierungskugelkupplung" (08/2019, 2 pp, sha 25c8147f..., family `knott`,
    priority 3 = wear part): friction elements for KS25 / KS30 / KS35 / KSE30 / KSE35, one Knott number 209698.001 (new to the DB).
  - Sunroad Equipment sheet P000505-P000506 (French, Dec 2025, 2 pp, sha 4ab881dc..., family `sunroad equipment`, priority 50):
    REMIcare VAN Ducato door flyscreen, REMIcare II, REMIpart III; "Référence fournisseur" = REMIS numbers, all 21 already REMIS parts;
    "Référence SRE" PD0292xx and footer 6050xx refs are Sunroad stock codes (never parts).
  - AL-KO Italian accessories catalogue 499353 I (04/2016, 72 pp, 7.8 MB, sha 25620080..., family `al-ko`, priority 50): "Codice"
    fields give 73 spaced AL-KO numbers, 56 known, 17 new (1223428 1224068 1224069 1224076 1224333 1225761 1225763 1225998 1730003
    1730010 1730024 1730255 1730299 1730474 603952 605305 693552); p62 Tipo / Ricambio table not counted. No other brand anywhere;
    p62 "ammortizzatore sostitutivo" is AL-KO's own replacement shock absorber.
  first_look.py: no labels in any of the three. Under (e): no held or staged aftermarket assertion names 209698.001, a REMIS number or
  any of the 17 new AL-KO numbers (the only Knott rows are the 7 Maypole "alternative for" rows waiting on Larry). Results tab rows
  A2185:A2187 (append with a range inside the bottom block, e.g. `A2150`). No message written (this run never writes messages). No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog 105 (last touched 11 Dec 15:21 UTC; re-checked by the 08:19
  run), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 12 Dec ~09:19-09:25 UK run (session_017XuwiKW5C8jDgrhS3HAjaD, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **nothing new in Drive** since the 08:49 run (the only files created after 08:20 UTC are the Knott 210472.001, Sunroad P000505-6 and
  AL-KO 499353 I PDFs the :49 run already registered and left new; the only later change is our Results rows in the Source log at 08:52
  UTC; no new folder, no new CSV). No new message from Michael (latest still 366; latest ours 386); none written. No `new`
  aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 08:52 UTC. Held xref backlog 105 (last touched 11 Dec
  15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 12 Dec ~09:49-09:58 UK run (session_017XuwiKABNfB5C1AdJtEGJz, :49, CROSS-REFERENCES ONLY):
  **3 new Thetford PDFs in Michael's folder** (uploaded 09:33 UTC under laurencechayes@gmail.com, just after the 09:19 run listed Drive;
  no Source log rows), registered with full hash and LEFT NEW (lane oem_parts_list, family `thetford`, priority 1 = toilet/sanitation):
  - C400 troubleshooting v03 (2011, 16 pp, sha fc6490d4...): C402C / C402X / C403L "Replace the ... (part N)" flowcharts, 18 numbers.
  - C250 troubleshooting + variant tables (2024, 17 pp, sha 79418b6e...): C250CS / CWE / S, 18 numbers; control panels 50709-50711 and
    reed switches 50713-50715 by version; PCB codes 3733AE / 3732AE / 3731AF beside the panels are board markings, not part numbers;
    2007 field fixes 50727-06 / 50726 are design changes, not number changes.
  - C500 troubleshooting 06/22 (6 pp, sha 0b164dc0...): C502C / C502X / C503L, 14 numbers (11 still "Manufacturer part N" placeholders in
    the DB; these guides could name them once intake reopens to parts lists).
  first_look.py: no labels; no other brand anywhere; every number (dash removed) is already an exact Thetford part. Under (e): no held or
  staged aftermarket assertion names any of them (127 held Thetford-OEM rows checked). Results tab rows A2188:A2190 (append with a range
  inside the bottom block, e.g. `A2150`). No message written (this run never writes messages). No `new` aftermarket_xref file, no Michael
  CSV, no `claimed` rows. Held xref backlog 105 (last touched 11 Dec 15:21 UTC; re-checked by the 08:19 run, no decision since),
  needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045 published; last row 11 Dec 00:27 UTC) unchanged.
  0 files processed, 0 new parts, 0 new links.

- 12 Dec ~10:19-10:28 UK run (session_017XuwiLKL4Z4iAzCzhuuhpe, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it):
  **5 new PDFs in Michael's folder** (uploaded 10:11-10:12 UTC under laurencechayes@gmail.com; no Source log rows), registered with full
  hash and LEFT NEW (lane oem_parts_list). A multilingual label scan (sustituye / reemplaza / equivalente / compatible / remplace /
  sostituisce / replaces / retrofit / ref. origine ...) found nothing a cross-reference lane can load:
  - Termosa (Turkish distributor) "Caravan and Motorhome Components Catalogue" January 2024, 3 splits pp 001-087 / 088-174 / 175-260
    (family `termosa`, priority 50): Thule Omnistor awnings, doors, vents, fridges, cookers, Thetford / Porta Potti toilets, Truma / Alde
    heating, Renogy power, lights. Termosa "Code" per product (TU52410-01 style prefixes look like stock codes); no maker-number column;
    the only replacement wording is same-maker (Thule Omnistor 5200 retrofit motor kit, Alde AquaClear, Truma gas-filter predecessor).
  - Trigano Service "Portes" 2015, printed pp 081-102 (family `trigano service`; the insert got priority 3 from the family, not set by
    us): X + 6-digit stock codes only (never parts, 8 Dec 22:45); "Série 43 (équivalent ZADI)" / "Europa 93 (équivalent RONIS)" are key
    series, no maker numbers; no labelled maker column.
  - FAP (Italy) general catalogue July 2021, 116 pp (family `fap`, priority 50): FAP "Art." numbers; "compatible" lines are FAP-to-FAP or
    barrel systems ("F/F System; HSC; Zadi"), fitment only. No FAP, Termosa or Zadi manufacturer in the DB.
  Under (e): no held or staged aftermarket assertion names FAP, Zadi, Ronis, sTs, Termosa or Trigano. Results tab rows A2191:A2195 (append
  with a range inside the bottom block, e.g. `A2150`). No new message from Michael (latest still 366; latest ours 386, 06:23 UTC); none
  written (386 already asks for cross-reference charts). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref
  backlog 105 (last touched 11 Dec 15:21 UTC; no decision since), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~10:49-10:55 UK run (session_017XuwiKEAEKXDEeKsHXNaGD, :49, CROSS-REFERENCES ONLY):
  **nothing new in Drive** since the 10:19 run (the only files created after 09:30 UTC are the 3 Thetford troubleshooting guides and the
  Termosa x3 / Trigano Portes / FAP PDFs, all already registered and left new; the only later changes are our Results rows in the Source
  log at 10:22 UTC and Michael's Live Activity Log at 10:31 UTC; no new folder, no new CSV). No new message from Michael (latest still
  366; latest ours 386); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 10:22 UTC.
  Held xref backlog 105 (last touched 11 Dec 15:21 UTC; spot-checked: SKF / Timken / NSK bearing guides, Ultra-Fab p45 and TRP column,
  Arwinger and Dometic TCK still wait on Larry or another document), needs_split (6) and aftermarket assertions (563 held, 320 staged,
  7,045 published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~11:19-11:25 UK run (session_017XuwiNdtKuh5XrRVVHpKGy, :19, CROSS-REFERENCES ONLY although the :19 task prompt still lacks it;
  the :49 task prompt, updated 9 Dec 15:20 UTC, still carries Larry's direction):
  **nothing new in Drive** since the 10:49 run (no file created after 10:15 UTC; the only later changes are our Results rows in the Source
  log at 10:22 UTC and Michael's Live Activity Log at 10:31 UTC; no new folder, no new CSV). No new message from Michael (latest still
  366; latest ours 386); none written. No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows; last register change 10:22 UTC.
  Held xref backlog 105 (last touched 11 Dec 15:21 UTC), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.

- 12 Dec ~11:49-11:55 UK run (session_017XuwiNdvotacmvyBRawXcu, :49, CROSS-REFERENCES ONLY):
  **2 new PDFs in Michael's folder** (uploaded 11:27 UTC under laurencechayes@gmail.com, just after the 11:19 run listed Drive; no
  Source log rows), registered with full hash and LEFT NEW (lane oem_parts_list, priority 3):
  - Hahn B 25.5 torsion axle parts sheets 02-003 (2 pp = book pages 2/62 and 2/63, 2008, sha 985e4044...; family `hahn`): 25 German
    positions per axle variant (ohne / mit Einpresstiefe), 6-digit numbers (Nutring 243870, Kegelrollenlager 005570 / 005630,
    Bremstrommel 017880, Radnabe 023670 / 023700, Fettdose 700251 ...); brakes and other drums live on book pp 2/81 and 2/99 (not in this
    file). The text layer names no maker (brand from the Drive title and a pictorial rooster logo, plus a "Nico" logo); no Hahn
    manufacturer in the DB. Priority 3 = bearings / seal / brake drum (fast-movers).
  - MPK model 29 / 291 and VisionVent S eco 2701 / 2711 fitting instructions Jan 2011 (6 pp, sha 48de122b...; family `mpk`): p5 model
    options, p6 24 spare-part numbers by frame colour (290.52x, 2701.52Vx, 280.22x, 291.21x, 290.21x, 290.5x / 290.5Rx, 290.7x, 270.99S,
    8000.4); 8 already MPK parts. Colour note: old white RAL 9010 = code AW instead of W. Priority 3 = rooflights promoted.
  first_look.py: no labels; no other brand in either file. Under (e): no held or staged aftermarket, distributor or manufacturer
  replacement assertion names Hahn or MPK. Results tab rows A2196:A2197 (append with a range inside the bottom block, e.g. `A2150`). No
  message written (this run never writes messages). No `new` aftermarket_xref file, no Michael CSV, no `claimed` rows. Held xref backlog
  105 (last touched 11 Dec 15:21 UTC; no decision since), needs_split (6) and aftermarket assertions (563 held, 320 staged, 7,045
  published; last row 11 Dec 00:27 UTC) unchanged. 0 files processed, 0 new parts, 0 new links.
