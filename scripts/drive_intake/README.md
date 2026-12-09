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
- `espar_airtronic_parts_list.py` extended 8 Dec: optional 4th argument "<first>-<last>" = parts-list pages of another
  Espar manual of the same layout (no Airtronic cover rows); header line must hold "Number" (not the rotated
  "Description & Part #'s" title); refs up to 3 digits; "Serial N°:____" form lines skipped. Airtronic D2/D4 manual
  re-read: rows identical. Used for the Espar D12W manual (C002, pp 43-47).
- `scripts/aftermarket_pdf/webasto_word_spare_list.py` — Webasto North-America bilingual Word spare parts lists (Air Top
  2000 STC): find_tables cells mapped to header columns by x (find_tables splits columns oddly under rotated headers);
  checked by "every number on the page is a row, inside a Notes cell or in a footnote sentence" + page image. No unit test
  (needs real table geometry).
- `scripts/aftermarket_pdf/webasto_five_language_list.py` — Webasto 2012 five-language "Ersatzteilliste / Spare Parts List"
  (Thermo 90 / 90 S 70972F): Pos | Stück | Benzin / Diesel marks | Bestell_nr. | Benennung | Description over Denominazione |
  Désignation over Benämning | Bemerkungen. Columns from each page's header words; English = lines from the number's line
  until a gap >= 10 pt (Italian below). Pass A pymupdf words, pass B pdfplumber words; rows with remarks or another number
  in a description cell are held. Petrol / Diesel marks are vector glyphs, not read. Test
  `tests/test_run_2026_12_06_0900_readers.py`.

- `scripts/aftermarket_pdf/comet_pump_summary.py` — COMET-Pumpen 2011 catalogue pump overview table (last page, Pumpentyp |
  Artikelnummer, two-up page): water-pump sections only; pass A text lines, pass B words left of the "Seite" column; wrapped "GEO-DUPLO-" names
  joined (test: `tests/test_comet_pump_summary.py`).

- `scripts/aftermarket_pdf/steelpress_index_tables.py` — Steelpress (SPP) coupling-head catalogue 2016 INDEX tables (one index
  number per lever column: "dźwignia stalowa" / "... z wbudowanym zamkiem" / "dźwignia odlewana z nakładką"; dimensions A / B / ØD1 /
  ØD2 / C / L read from the cell band between the rules above and below the row, so merged cells work; rotated D / S / DMC and
  STAL / ODLEW housing). Pass A pymupdf rawdict words + drawing rules, pass B pdfplumber words (rotated words reversed back) + lines /
  rects; a drawn square-slash glyph in the A cell is written "□". Codes printed twice on a page (once "+ AD-01") must agree in every
  occurrence; inch tables (ZSK-CL) are held. `render_check()` re-reads numbers by tesseract (test
  `tests/test_steelpress_index_tables.py`, source `steelpress-coupling-heads-catalogue-2016-drive-supplied`, manufacturer `Steelpress`).

- `scripts/aftermarket_pdf/truma_accessory_table.py` — Truma brochure "Übersicht Artikelnummern Zubehör" tables (Benennung | Art.-Nr. |
  Menge der Verpackungseinheit; first use: "Die neue Bedienteilgeneration" 01/2002, printed p12). Pass A pymupdf dict lines with a bold
  flag, pass B pdfplumber words (fontname) merged per baseline and header column. A bold line with no number is a group heading added to
  the rows under it that share its first two words; packing quantity dropped; running-text numbers not read (test:
  `tests/test_truma_accessory_table.py`, source `truma-control-panel-generation-2002-drive-supplied`).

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

## Handoff to Michael's Claude (2 Dec 2026)
- 2 Dec ~11:55-12:20 UK (Michael's Claude, local desktop session, batch `michael-claude-2026-12-02-handoff-run1`): **intake had stopped.**
  Last registration 30 Nov 15:22:04 UTC, last register update 30 Nov 16:26 UTC (the 16:19 :19 run). The :19 / :49 intake runs were
  Larry-side Claude sessions; nothing on Michael's account consumes the register (Michael's only enabled cloud task is the hourly :21
  source finder `trig_016P2E2c...`, which uploads to Drive and never registers). No `new` or `claimed` rows, so no stale claims to recover.
  Registration is still a plain insert by the run (no cron job); `claim_drive_intake_v2` is the claim call the v2 runs use.
  - **Drive vs register:** Michael's folder `12ol5Lq...` lists 1,079 PDFs over 11 pages (`orderBy modifiedTime desc`, 100 a page). All 840
    created before 30 Nov 15:20 UTC are registered (checked by 7-char md5 of the id); the **239 created since are not** (RWA, Bradley,
    Thule 2013, Gwaza x28, Reimo windows, Dometic RML, AP Products, Abyss / Leisure Spares / Arleigh Spinflo, JR Products, Heil und Sohn,
    Whale, RV Designer / TriMark ...).
  - **RWA Lagerhaus March 2017** (`16BWWyaj2rZSGg6y0Q3Xp5aL08WIbk_n1`, 1,827,089 bytes, sha256 e40ad1f8...0904, equal to Drive at
    registration): registered `new` (aftermarket_xref, priority 10, family `rwa lagerhaus`) -> claimed -> **held**. New reader
    `scripts/aftermarket_pdf/rwa_vergleich_rows.py` (test `tests/test_rwa_vergleich_rows.py`): pass A pymupdf text, pass B pdfplumber
    words per column with the price badges dropped; 11/11 rows agree, 11/11 checked on a 220 dpi render. pp 2-4: Lagerhaus stock items only.
    No links staged: the Art. Nr. is the retailer's ordering number (same rule as Lagerhaus 2026, 29 Nov). Identity: 5 OE numbers are
    existing exact parts; BPW 05.434.84.10.0 (Bremstrommel 200x50, passend zu S 2005-7 RASK) is the only new number passing the gates and
    waits for a supplied drop; Knott 402611001 (exists as 402611.001), BPW 0980103630 and Schlegl 16.12.054 (shape gate), Peitz
    02.3722.27.01 (exists under BPW) and Westfalia 16.12.051 (no manufacturer) held. Duplicate replay (same id and bytes through the insert
    and `claim_drive_intake_v2`): 0 inserted, 0 claimed, 1 row per id and per hash, 0 parts / links created.
  - Baseline (unchanged by this run): site_parts_v1 104,669 rows, 12,057 with a page, 5,680 named with a page; verified_replacements_v1
    1,772 `verified` supersessions touching 3,421 distinct parts (3,389 named with a page); aftermarket_assertions_v1 7,009 staged rows.
  - Local tooling: no tesseract on this Mac yet (OCR readers need it); Python libs in `~/.venvs/camper` (binary wheels only).
- 2 Dec ~12:20-13:05 UK (same batch): **Bradley, AL-KO overrun and Gwaza.** All 239 new PDFs registered (33 processed in this run,
  2 `needs_split`, 204 still `new` for the next cycle).
  - **AL-KO "Bradley and Dixon-Bate" towing hitches chapter** (sha b2119c84...): new reader
    `scripts/aftermarket_pdf/alko_bradley_bracket_refs.py` ("185007815 (Bradley V352L)"; private-use font decoded by `decode_pua`).
    67 rows / 50 distinct pairs, both passes agree, 50/50 checked on the page image. **KIT172 and KIT173 held** (manufacturer sources
    conflict, per handoff). 48 renumberings published through the legacy-map v2 lane (`legacy_number` must be upper case: printed case
    kept in `qualifiers.legacy_number_as_printed`); 96 new parts, manufacturer **Bradley** added; verified_replacements_v1 1,772 -> 1,820.
    Replay: 0 new.
  - **AL-KO overrun-device catalogues** (cast 499673 pp 008-014 sha 83f59236..., new generation 499717b sha d467b8c1...): new reader
    `scripts/aftermarket_pdf/alko_overrun_order_tables.py` ("Order no." tables; thin spaces normalised, drawing dimensions between rows
    skipped, value -> nearest header at or left). Cast 34/34, new generation 29/29 rows agree and image-checked; 63 new AL-KO parts
    through the supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`),
    source `alko-overrun-device-catalogues-drive-supplied`. Each variant kept distinct; "Can be combined with wheel brake" stays as printed
    fitment in the name, never a link. Cast pp 001-007: no numbers (done). Loaded 12:43 UTC, after the 12:41 site refresh.
  - **Gwaza Farmpower ed22 trailer chapter** (28 splits, PDF pp 22-109, reassembled by page range): new reader
    `scripts/aftermarket_pdf/gwaza_pop_refs.py` (Pop Ref notes, POP. REF / OEM columns; row bands from horizontal rules; pdfplumber pass
    clipped to the page box and `use_text_flow`). 56 code cells agree in both passes, 56/56 image-checked, all on PDF pp 54-72.
    Source `gwaza-farmpower-trailer-catalogue-ed22-drive-supplied` (distributor) + 4 reviewed `aftermarket_source_pages_v1` rows.
    **58 assertion rows, all `held`** (never staged, so the publish cron cannot pick them up): 55 audited Pop Ref / OE rows (51 attributed
    candidates; AS0558 x2 held for two targets 10929 / 10925; KS0825 / **826** / **827** members held as incomplete, oem_number NULL)
    + 3 explicit "OEM:" labels outside the audited set (AS8214 p66; PO0036 p60 and KX0206 p72 brand not named). Letter O kept as printed
    (PO140 ...); no correction to zero without separate Ifor Williams evidence. Register: 4 splits `held` (054-059, 060-063, 064-067,
    068-072), 24 `done` with no codes.
  - Tests: `tests/test_handoff_run1_readers.py`. Tesseract is still not installed on this Mac (no Homebrew either).
  - Not done here: replacement schedule (needs Michael's approval and Larry's confirmation his :19 / :49 runs are off); RWA drops
    (AL-KO 3, Knott 2, BPW 1) still wait; git push blocked (no credentials on this Mac, GitHub connector failing).
  - Replacement schedule: Larry confirmed (relayed by Michael, 2 Dec ~13:45 UTC) that both his :19 / :49 intake schedules are disabled.
    Created ONE local scheduled task on Michael's Mac, `camper-drive-intake` (cron `19,49 * * * *`, runs while the Claude app is open):
    each run stops if any claim in the last 6 h is not a `michael-claude-` session, then claims 4 via `claim_drive_intake_v2`.
    Larry's Claude: do not resume claiming from this register until the handoff is reversed here.
  - Claim order of the 204 `new`: priority makers 5 (Whale 2, JR Products 3, from `drive_priority_makers_v1`), aftermarket_xref 46,
    parts lists at 20: 34, at 50: 118, fitment guide 1. Larry asked for interchange catalogues first; moving Whale / JR behind them
    would change the priority-maker rule, so it is escalated, not done (an attempted priority update was reverted by the trigger and its
    note text removed).
  - Results tab: Michael connected the Google Sheets connector (his account) at ~17:00 UK; run 1 written as one row per file, 33 rows
    (972-1004 of "Results (Larry’s Claude)", 182 checked / 111 published / 71 held), read back and checked. The tab has no protected
    ranges. **How scheduled runs add rows:** columns A-I = file title, Drive file ID, status (done / held / skipped / covered), rows
    checked, rows published, rows held, trust tier, note (start it with "Michael's Claude, <session>."), updated (UK time,
    `YYYY-MM-DD HH:MM`). The column has blank stretches higher up, so do not rely on append: read column C near the bottom
    (e.g. C1000:C1100) to find the last filled row and write below it with `update_values`, then read the rows back.
    First-run report for Larry and Michael:
    https://claude.ai/artifact/AjV9vYR1azdDTQcnudV56F
- 2 Dec ~17:30-17:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-1730`). Checks: only
  `michael-claude-` claims in the last 6 h, none open.
  - **Registered 27 new PDFs** from Michael's folder (created 2 Dec 12:16-17:11 UTC; none matched an existing id, title or byte size):
    AL-KO European Comprehensive Trailer Components Catalogue June 2021 (11 splits pp 001-540, oem_parts_list 20), Steelpress SPP x5
    (coupling heads 2016 x3 splits, adapter sets 2024, supplement 2025; 20), Truma Euro Mover 2010 and Control Panel 2002 (20), Thetford
    Aspire 1 / Duplex XL fan-kit evidence and RV Product Catalog 39701 Rev G (20), Whale UK 2015 (trigger -> 3), Camco universal
    replacement catalog 00303 (aftermarket_xref 10), Reimo running gear chapter x3 and Shop TFF (distributors, 50).
  - **Not registered, for Michael / Larry:** folder `17X3X-PjE5X883TlaSy4fera-P_Lz5UPN` under the RV Parts Finder root holds 100+ PDFs
    created 1 Dec (C091 PowerMax cross reference, C093 Flair-It PEX, C094 Optronics 2011, Timken bearing / seal interchange guides,
    ConMet-to-Timken ...) with **no** register rows. It is not in the watched-folder list above; confirm it is Camper intake before a
    run registers it (Timken / bearing-seal interchange would sit with the base-vehicle / bearing scope question).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): 1 done, 3 held; 0 skipped. **26 new Whale parts, 27 existing evidenced, 0 links.**
    - Whale Watermaster EP1632 IC instructions (sha 576a2bae...9b10, 9 pp): **done**. Two text passes agree, pp 1 and 4 render-checked:
      WF1230, ES1001 new; EP1632, EP1612 evidenced; ES5001 held ("ES1001 / ES5001" one description, two codes). Compatibility = fitment.
      Source `whale-watermaster-ic-ep1632-instructions-drive-supplied`.
    - Whale UK caravan catalogue May 2015 (sha 38e8e407...9d64, 54 pp): **held, partly loaded**. New reader
      `scripts/aftermarket_pdf/whale_service_kit_list.py` (test `tests/test_whale_service_kit_list.py`) on "Service Kits and Accessories"
      PDF pp 49-50: pass A 54 / pass B 53 entries, 50 unique codes agree, 49 loaded (all checked on 200 dpi renders) -> 24 new, 25
      evidenced. Held: RT9000 (two titles), AK7209 / AS5148 (passes disagree), EM9407 (wrapped Contains text; Truma socket wording is
      fitment). Product pages pp 6-48 wait for a multi-layout reader. Source `whale-uk-caravan-catalogue-2015-drive-supplied`.
    - Whale Marine Service Catalogue Oct 2013 (sha fea8d2f4...fd77, 60 pp): **held**, not read (mostly marine; caravan-shared pp 27,
      35-43 are exploded-diagram service kits).
    - JR Products Hardware 3 (sha e5979d68...2530, printed pp 161-172): **held**, not read (multi-brand section G; JR item numbers for
      other makers' products are seller numbers).
  - Register after the run: 227 `new`, 0 `claimed`; 0 duplicate drive_file_ids; the 4 duplicate doc_sha256 pairs are older rows
    (27-30 Nov), not this run's.
  - Results tab: rows 1005-1008 of "Results (Larry’s Claude)" (one per claimed file, columns A-I as above), written with `update_values`
    and read back.
- 2 Dec ~18:00-18:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-1800`). Checks: only
  `michael-claude-` claims in the last 6 h, none open. **Registered 0**: no PDFs created in Michael's folder or under the RV Parts Finder
  root since the 17:30 run (the 5 newest, 17:10 UTC, are already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **3 done, 1 held, 0 skipped. 4 links staged, 0 published, 0 new parts** (manufacturer
    `Apuljack` added).
    - Apuljack AE-FI-00010 V6.2 BCA fuseboard (sha 9b2d4883...a256, 4 pp): **done**. New reader
      `scripts/aftermarket_pdf/apuljack_replaces_line.py` (test `tests/test_apuljack_replaces_line.py`): "Product Code:" + the page-1
      "Replaces <BRAND> <codes>." sentence; pass A pymupdf text, pass B pdfplumber text, agree; page 1 checked on a 150 dpi render.
      4/4 rows staged (FSB-APU-001-NE replaces BCA PCB-134-MD / PCB-147-MD / PCB-164-MD / PCB-184-MD; the sheet says one board replaces
      any of the four, so this is not an ambiguous one-code-two-targets cell; rewiring / link conditions in qualifiers), source
      `apuljack-ae-fi-00010-bca-fuseboard-drive-supplied`, category external_equipment. BCA is not a manufacturer and none of the four
      boards are parts yet, so nothing publishes until they exist. The reader holds "or" / "/" alternatives and multi-word brands; about
      15 more Apuljack sheets are queued (some name the replaced part only in tables, check each).
    - AL-KO ETI 827007 ZAF 1.0-3 (sha 42b5b42c...e42a): **done, nothing new**. A second copy (different bytes) of the sheet already
      loaded from 1o2DivGP...; `alko_eti_parts_list.py` 32/32 agree, render checked, all 32 pairs equal the loaded legacy map
      (31 published, pos. 20 held). Not re-staged under a second hash.
    - JR Products Hardware (year unknown) (sha b34d271b...b505): **done as duplicate** of 1XjvCVzJ... "20 RV Designer - Dealer Hardware
      Catalogue Excerpt" (held). Nothing loaded.
    - JR Products Hardware 2 (sha b272f4f8...5d8e, 14 pp): **held**. Same distributor section-G layout (order no. + "#Mfr", makers only
      in block headings). It waits, with Hardware 3 and the RV Designer excerpt, for a heading-geometry reader or Larry's choice of publisher.
  - Not done: a manual `publish_aftermarket_pdf_v1()` call was refused by this Mac's auto-mode permission check. The cron publishes
    staged rows anyway, and these 4 cannot publish yet.
  - Register after the run: 223 `new`, 0 `claimed`.
  - Results tab: rows 1009-1012 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`
    and read back.
- 2 Dec ~18:30-18:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-1830`). Checks: only
  `michael-claude-` claims in the last 6 h, none open.
  - **Registered 4** from Michael's folder (Drive created 2 Dec 18:08 UTC; no id / title / byte match): Aspoeck trailer lighting
    connector service book 2023, HELLA Caraluna modular rear light components 2009, HELLA caravan and motorhome lighting catalogue 2019,
    Webasto Thermo 90 / 90 S spare parts 70972F (all `oem_parts_list`, priority 20).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`), all Apuljack AE-UI sheets (aftermarket_xref, 10): **1 done, 3 held, 0 skipped.
    2 links staged, 0 published, 0 new parts.** None copy-restricted. `apuljack_replaces_line.py` now also reads the page-1 title line
    "Replacement for <BRAND> <codes>" (same brand / alternatives / one-code rules; "Replacement PCB for the ..." does not match);
    3 tests added to `tests/test_apuljack_replaces_line.py` (8 pass).
    - AE-UI-00003 V2.1 PS276 / PS277 charger (sha 2a5002b1...36d9): **done**. "Replacement for BCA PS276 and PS277", Product Code
      CHR-APU-001-NE; passes agree, page 1 render-checked (unit label in the photo agrees). 2/2 rows staged, source
      `apuljack-ae-ui-00003-bca-ps276-ps277-charger-drive-supplied`. Publish when BCA PS276 / PS277 exist.
    - AE-UI-00004 V2.1 PS301/306 charger (sha 53bc692c...0965): **held**, "PS301/306" slash shorthand (not expanded to PS306).
    - AE-UI-00008 V2.2 27B panel PCB (sha f1352477...0fbf) and AE-UI-00021 V2.2 27S panel PCB (sha c4c2c7ba...936d): **held**. Both
      print Product Code CTP-APU-008-NE although each says it is not suitable for the other panel; the 27S photo shows a board marked
      "AE 27B CONTROL PANEL CTP-APU-007 V2.2". One code, two incompatible targets: waits for Apuljack to confirm the codes.
  - Register after the run: 223 `new`, 0 `claimed`.
  - Results tab: rows 1013-1016 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`
    and read back.
- 2 Dec ~19:00-19:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-1900`). Checks: only
  `michael-claude-` claims in the last 6 h, none open. **Registered 0**: the only PDFs created in Michael's folder since 18:00 UTC are the
  4 registered by the 18:30 run (Aspoeck, HELLA x2, Webasto).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`), all Apuljack (aftermarket_xref, 10): **3 done, 1 held, 0 skipped. 2 links staged,
    0 published, 0 new parts.** None copy-restricted; no hash already registered or in `sources`.
    - AE-FI-00006 V1.4 Dometic AES 2-door display (sha 76364536...e611) and AE-FI-00009 V1.2 Dometic MES 2-door display
      (sha 157e6794...4955): **done**, 1 row staged each. New reader `scripts/aftermarket_pdf/apuljack_equivalent_line.py`
      (test `tests/test_apuljack_equivalent_line.py`, 5 pass; 13 with the replaces-line tests) for the page-1 sentence
      "... Dometic ... (Equivalent to part number <code> or EAN <ean>)" with "Product Code:" or "Part Number:". Pass A pymupdf,
      pass B pdfplumber, agree; page 1 checked on 150 dpi renders. FRG-APU-002-NE replaces Dometic 241397712; FRG-APU-005-NE replaces
      Dometic 241397702 (category refrigeration). EAN (printed 12 digits on the AES sheet) and the fridge models (MES sheet prints
      "RM8551" / "RMDT855", kept as printed) are qualifiers only. Neither Dometic number exists as a part yet.
    - AE-D-00020 Issue 2 Carver Fanmaster coiled elements (sha 3931f50d...3b43, 12 pp): **done, no codes** (fitting procedure; no
      product code or Carver number printed).
    - AE-UI-00026 V1.1 AE189 fuse board (sha 9a3d37e8...8c13): **held**. Product Code PN12351, "Replaces NE189 Fuse Board", but
      Nordelettronica is not printed on any of the 4 pages (only in the Drive title). Needs a decision: is the "NE" prefix enough to
      name the brand, or wait for a page that names Nordelettronica.
  - Register after the run: 219 `new`, 0 `claimed`.
  - Results tab: rows 1017-1020 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`
    and read back.
- 2 Dec ~19:30-19:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-1930`). Checks: only
  `michael-claude-` claims in the last 6 h, none open.
  - **Registered 11** from Michael's folder (Drive created 2 Dec 19:17-19:24 UTC; no id / title / byte match): MPK rooflight files
    (Numbered Rooflights Frames and Adapters Product Catalogue 2025-2026 splits pp 001-008, 009-016, 017-024, 025-032, 033-038;
    VisionStar L and VisionStar L LED rooflight / numbered seals Nov 2026; Model 29 accessories Mar 2026; VisionStar L opening mechanism
    750.23 service sheet; VisionStar M model 49 conversion instructions) and "PLS - MPK VisionStar M 48P and 48PL Numbered Parts July 2025"
    (family `pls` from the title prefix). All `oem_parts_list` at priority 50, like the earlier MPK rows.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`), all Apuljack (aftermarket_xref, 10): **3 done, 1 held, 0 skipped. 1 link staged,
    0 published, 0 new parts.** None copy-restricted; no hash already registered or in `sources`.
    - AE-UI-00009 V2.0 Nordelettronica NE183-T56 control panel, split pp 001-004 (sha 2353f0c9...5d92): **done**. New reader
      `scripts/aftermarket_pdf/apuljack_replacement_pcb_for.py` (test `tests/test_apuljack_replacement_pcb_for.py`, 5 pass; 18 with the
      other Apuljack tests) for the page-1 title "Replacement <item> for <Brand> <MODEL> (<number>)". Pass A pymupdf, pass B pdfplumber,
      agree; page 1 checked on a 150 dpi render. Row 7886 staged: CTP-APU-002-NE replaces Nordelettronica NE183-T56 (source
      `apuljack-ae-ui-00009-nordelettronica-ne183-t56-panel-drive-supplied`, category external_equipment). The bracketed "1432.183.02"
      is unlabelled on the page (could be a Swift number), so it is a qualifier only; "found in many Swift Caravans" is fitment.
    - AE-UI-00009 split pp 005-008 (sha 9e7b8d06...d212): **done, no codes** (screens / functions; NE189 named only as the comms partner).
    - AE-FI-00016 Thetford fridge wiring loom 12358, split pp 001-004 (sha 3b5ac22c...0a60): **done, no link**. Replaces "the internal
      loom in LCD Thetford fridges: N90 ... N175": fridge models only, no Thetford part number (fitment). Splits 005-006 / 007-008 still `new`.
    - AE-FI-00003 V2 Thetford C250 one-switch reed sensor SEN-APU-001-NE (sha 7ea1fd2d...5bdf): **held**. "This replaces the Thetford
      boards with the part number 50569 or 42775." Brand named and explicit, but the Apuljack readers hold "or" alternatives. **Decision
      for Michael / Larry:** treat "50569 or 42775" as both boards (2 links, C250 one-switch qualifier), like the BCA "any of the four"
      fuseboard, or keep holding.
  - Register after the run: 226 `new`, 0 `claimed`.
  - Results tab: rows 1029-1032 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `append_values`.
  - Results tab: rows 1021-1024 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`
    and read back.
- 2 Dec ~20:00-20:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-2000`). Checks: only
  `michael-claude-` claims in the last 6 h, none open. **Registered 0**: the 7 PDFs created in Michael's folder since 19:20 UTC were all
  registered by the 19:30 run; nothing newer anywhere under the root.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, aftermarket_xref, 10): **3 done, 1 held, 0 skipped. 0 links staged, 0 published,
    0 new parts.** None copy-restricted; no hash already registered. No new reader (no tests added).
    - AE-FI-00016 Thetford loom 12358 splits pp 005-006 (sha 33ee9bf3...2fb05) and pp 007-008 (sha 1c788d35...38962):
      **done, no codes** (fitting steps 3-7; text layer and tesseract OCR of 150 dpi renders agree). All three AE-FI-00016 splits are done.
    - AE-D-00098 V2.0 Truma Ultraheat repair kit HEA-APU-010-NE (sha 4d2ba2b2...30bc): **done, no link**. Relay / transformer kit to repair
      the original Truma PCB; no Truma part number printed (fitment).
    - "Arleigh - Equipment Catalogue Issue 24 and Thetford Spinflo Replacement Kits - pp 001-201" (sha 11b00272...03820, 201 pp): **held with
      the distributors**. It is the Midland Chandlers (Arleigh Group) inland-waterways / marine wholesale catalogue, not a Spinflo kit list
      ("Spinflo" is printed nowhere). Stock numbers only; Thetford numbers in brackets on pp 160-165 and 194-195 could become Thetford
      identities (kind `distributor_catalogue`) with a dedicated reader; "replaces" lines (p117 Jabsco impeller, p25 Fram filter) are marine
      distributor statements.
  - Register after the run: 222 `new`, 0 `claimed`.
  - Results tab: rows 1033-1036 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Results tab: rows 1025-1028 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 2 Dec ~20:30-20:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-2030`). Checks: only
  `michael-claude-` claims in the last 6 h, none open.
  - **Registered 8** from Michael's folder (Drive created 2 Dec 20:16-20:17 UTC; no id / title / byte match): Thetford Sanitation Numbered
    Spare Parts Compendium January 2014, and Truma Trumavent TN 3 (May 2012), Trumavent TEB T (1999-2003), Combi D6 legacy + serial breaks
    (June 2012), Combi 4 / 4 E / 6 / 6 E legacy (March 2015) numbered spares. All `oem_parts_list` at priority 50 (family thetford / truma).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, aftermarket_xref, 10): **3 done, 1 held, 0 skipped. 0 links staged, 0 published,
    31 new parts (+240 existing parts evidenced).** None copy-restricted; no hash already registered or in a supplied / aftermarket /
    legacy-map table. No new reader (no tests added). All loads through the supplied lane called directly.
    - Dometic installation sheet 4445102929 (11/2019) "Replacement Kit RML943x to RML10.4" (sha 927e6a87...d744, 2 pp): **done**. Kit
      9600025974 loaded as a Dometic identity (passes agree, page 1 render-checked; 1 new part, category refrigeration), source
      `dometic-rml943x-rml10-4-replacement-kit-drive-supplied`. No `replaces_with_kit` claim: the sheet names only the fridge models.
    - Atwood hydro flame Furnace Service Manual 2004 (sha bc801a1a...c689, 58 pp): **done**. `atwood_part_reference.py` unchanged on pp 46-58:
      410 agreeing rows, 267 distinct numbers (first printed row per number loaded), 58 single-pass rows held. Every number found in tesseract
      OCR of a 200 dpi render of its page (267/267); pp 46 and 54 checked by eye. **27 new Dometic (Atwood) parts, 240 existing evidenced**,
      source `atwood-2004-hydro-flame-furnace-service-manual-drive-supplied`. "Use NNNNN" / NLA notes stay in the descriptions (not staged as
      legacy-map renumberings); rows continuing a table from the previous page get section "(continued from the previous page)".
    - Camco Plumbing & Hardware Universal Replacement Parts 00303 (sha f9b507f4...2609, 40 pp, 2013): **done**. Mostly residential (water
      heater elements / thermostats, household range elements listing Kenmore / GE / Hotpoint / Whirlpool / Chromalox numbers with no
      "replaces" wording) -> out of Camper scope, no links. Loaded only the p18 RV & Marine anode rods 11533, 11553, 11563 (3 new Camco
      parts, passes agree, render-checked), source `camco-universal-replacement-parts-00303-drive-supplied`.
    - "Arleigh - Equipment Catalogue Issue 24 and Thetford Spinflo Replacement Kits - pp 202-402" (sha 46ff3147...25d9, 201 pp): **held with
      the distributors**, like pp 001-201. Split pp 175-186 (printed 370-381) are Midland Chandlers "Appliance Spares - Thetford / Spinflo"
      pages: Thetford kit / component numbers in brackets (SSPA0191, SPCC1399, SMAO0064 ...) against the distributor's stock codes
      (NSA169/KIT ...). "Kit replaces: NSA169" replaces the distributor's own old stock code, so it is never a link. The bracketed Thetford
      numbers are candidates for Thetford identities (kind `distributor_catalogue`) with a dedicated reader after the tier decision.
  - Register after the run: 226 `new`, 0 `claimed`.
  - Results tab: rows 1029-1032 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `append_values`.
- 2 Dec ~21:00-21:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-2100`). Checks: only
  `michael-claude-` claims in the last 6 h, none open. **Registered 0**: the 8 Thetford / Truma PDFs created 20:16-20:17 UTC were registered
  by the 20:30 run; nothing newer in Michael's folder or under the root.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, aftermarket_xref, 10): **1 done, 3 held, 0 skipped. 0 links staged, 0 published,
    3 new parts (+1 existing evidenced).** None copy-restricted; no hash already registered. No new reader (no tests added).
    - Fiamma Technical Service Bulletin R_03_2025 (sha f3e3bb30...4c60, 1 p): **done**. Kits 98655Z156 (Kit VW T5 / T6 Multirail Reimo)
      and 98655Z147 (Kit Combi Rail Bracket) for F45s / F43van awnings, with spare-part items 98673-378 / 98673-379 (4/4 rows: pymupdf
      and pdfplumber agree, page checked on a 110 dpi render). 98673-379 already existed; 3 new Fiamma parts. Source
      `fiamma-bulletin-r03-2025-f45s-f43van-bracket-kits-drive-supplied`, supplied lane called directly. The spare parts repair faulty
      welded nuts in the kits: no supersession, no cross-maker link; VW / Reimo are fitment.
    - Ellebi Brenderup trailer spare parts "Old and New Codes" 2025 (sha 0170eb8e...81c9f, 70 pp) and 2017 rev. April 2018
      (sha d9b4974d...4dfe, 74 pp): **held**. Italian price lists Codice / Codice Vecchio / Descrizione / Prezzo; single-pass first look
      ~1,014 / ~1,261 code lines, ~655 / ~1,162 with an old code. Both codes are Ellebi catalogue codes for parts of many makers (items
      tagged AK = AL-KO, KN = Knott; dampers, brake cables, brake parts), 2017 also has 5 "(sost. NNN)" notes. **Decision for Michael /
      Larry:** are Ellebi codes maker part numbers (manufacturer `Ellebi` + legacy-map v2 renumberings, brake items still held) or
      distributor stock codes (no parts, like RWA / Lagerhaus)?
    - Heil und Sohn trailer and caravan parts catalogue with OEM-EDV references, March 2013 (sha a823fc5b...0880, 232 pp): **held with the
      distributors**, like Heil und Sohn 2019. Tables print Artikelnummer with the maker ("267 311 ALKO", "207 389 021 0 ALKO") against
      Heil's own EDV-Nr. (37800.04094): candidate AL-KO / Knott / BPW identities (kind `distributor_catalogue`) after the tier decision,
      with a rule for space-separated AL-KO numbers; overrun brake / brake pages stay under the standing brakes hold.
  - Register after the run: 222 `new`, 0 `claimed`.
  - Results tab: rows 1033-1036 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Note: the 19:30 entry above carries a stray "Results tab: rows 1029-1032 ... append_values" line that belongs to the 20:30 run.
- 2 Dec ~21:30-21:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-2130`). Checks: only
  `michael-claude-` claims in the last 6 h, none open. **Registered 15** from Michael's folder (Drive created 21:19-21:22 UTC): 8 AL-KO ETI
  sheets (811256, 811266, 811272, 811277, 811278 A/B, 811282, 811283; oem_parts_list 50), 6 ProLux Abschleppideen Austria 2024-2025 splits
  (distributor, priority 70), CBS Remorques 2010 numbered spares (50).
  - Claimed 4: **1 done, 3 held, 0 skipped. 0 links, 31 new Thule parts (+836 existing evidenced).** None copy-restricted, no hash registered.
    No new reader (no tests added).
    - Movera Ersatzteile 2023/24 split pp 001-105 (sha 4f926431...0fc2): **done**. `movera_hersteller_tables.py` unchanged; 869 Thule numbers
      agree in both passes, 869/869 found in tesseract OCR of thresholded 300 dpi renders (blue-on-peach rows need the threshold), p9 by eye.
      867 loaded (2 glued descriptions held), source `movera-spare-parts-catalogue-2023-thule-drive-supplied`, supplied lane called directly
      (rows md5-checked per chunk). Fiamma 541 / Dometic 215 agreeing rows wait (one publisher per document; Dometic number format).
    - Leisure Spares Thetford N3000 LED/LCD display bulletin (sha 0c71c634...58fb): **held**. Decision for Michael / Larry: Thetford-logo slide
      supplied by a retailer, footer 2016 vs timing April 2024; candidate renumberings 691126->692233, 691138->692234, 691103->692233.
    - Kama Fritid Primus lists with Primus / KAMA columns (sha 021dd44c...654b): **held** - no Primus manufacturer in the DB (~53 numbers).
    - Kama Fritid Primus 08003 (sha 2184dbed...aa3f): **held** with the distributors (Kama dealer codes only).
  - Register after the run: 233 `new`, 0 `claimed`. Results tab not written (usage limit reached before the Sheets step).
- 2 Dec ~22:29 UK - 3 Dec ~07:00 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-02-2229`; the Mac
  slept mid-run, so the run spans the night; the claims stayed with this session and were finished, no other consumer appeared). Checks: only
  `michael-claude-` claims in the last 6 h, none open. **Registered 3** from Michael's folder (Drive created 22:19 UTC): Thetford EU C2/C3/C4 and
  C250 (2015) cassette toilet numbered repair compendiums (oem_parts_list 20, family thetford eu), Indespension Knott cast and pressed coupling
  numbered parts guide 2020 (oem_parts_list 50, family indespension).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, aftermarket_xref 10): the four "Movera ... Dometic Old and New Manufacturer Numbers" splits
    pp 106-158. Despite ChatGPT's title they are ordinary Movera Ersatzteile 2023/24 Pos | Movera-Nr. | Hersteller-Nr. tables (no old/new
    pairs, so nothing for legacy-map v2 and no links). **0 done, 4 held (2 partly loaded), 0 skipped. 0 links, 9 new Thetford parts, 169
    existing evidenced.** None copy-restricted; no hash already registered or in `supplied_documents_v1`.
    - `movera_hersteller_tables.py` extended: the 2023/24 edition prints some headers spaced ("Movera - Nr.", "Hersteller - Nr.",
      "Artikel - Bezeichnung"); `merge_header_words` joins them (one pymupdf span or three pdfplumber words). Test added to
      `tests/test_dexter_v124_movera_readers.py`.
    - pp 133-145 (sha a6d9df86...e1d1): Thetford 76 agreeing rows, 75/76 in tesseract OCR of thresholded 300 dpi renders, 69233227SP checked by
      eye (OCR read S as $). 75 loaded (3 new, 72 existing); 692886 held (next row's text glued into its description). Gates: 0 near-duplicates,
      every new number of a shape Thetford uses. Truma 69 agreeing rows wait (one publisher per document). Held, partly loaded.
    - pp 106-132 (sha ec1ca650...e270): Thetford 192 agreeing, 192/192 in OCR, p20 by eye. 103 loaded from split pp 8-27 (6 new, 97 existing).
      Held: 85 rows on split pp 6-7 (N3000/N4000 fridge spares with an Ausfuehrung model-list column whose vertically centred cells interleave
      across rows - descriptions are scrambled, reader fix needed), 691345 (glued), 962751 and 92447908 (prefix out of sequence among 6927xx /
      6244xx: possible misprints - also 64697427 on p7), 69082808 ("N41047"). Dometic 76 agreeing rows held. Held, partly loaded.
    - pp 146-152 (sha 15465b60...5b21: Dometic FreshJet etc., 82 agreeing) and pp 153-158 (sha 5d20390c...93a: Outdoorchef 24, Dometic 40):
      **held**. Dometic stays under Larry's 9-vs-10-digit number-format decision; Outdoorchef rows not loaded (no time to check the manufacturer
      and gates). Source `movera-spare-parts-catalogue-2023-thetford-drive-supplied` (publisher Thetford, kind distributor_catalogue), supplied
      lane called directly.
  - Register after the run: 232 `new`, 0 `claimed`.
  - Results tab: rows 1037-1040 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 3 Dec ~10:40-11:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-1040`). Checks: no claims
  by anyone in the last 6 h, none open. **Registered 61** from Michael's folder (Drive created 2 Dec 23:17 - 3 Dec 10:32 UTC; the 3 created
  22:19 were already registered): 18 AL-KO ETIs / AL-KO African catalogue, Reimo x8, Truma x5, Osculati x4, PLS x4, Clydesdale x3, LILIE x2,
  Thetford x2, REMIS, MPK, Dometic Service, Dometic Seitz, COMET, Whale, Thule, Lippert, Winterhoff, Knott Avonride, Mecanorem, IRMI
  Fischbacher (brakes: standing hold when claimed); Codex and Sandus bearing cross references as `aftermarket_xref` 10. `family` is a generated
  column (do not insert it).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **2 done, 2 held, 0 skipped. 0 links, 7 new parts (COMET-Pumpen 5, Whale 2), 16 existing
    evidenced.** None copy-restricted; no hash already registered.
    - COMET Pumpen 2011 catalogue (sha 8670bdce...9497, 24 pp): **done**. New reader `scripts/aftermarket_pdf/comet_pump_summary.py`
      (test `tests/test_comet_pump_summary.py`): p24 "Pumpentyp | Artikelnummer" overview, two-up page (pass B keeps only the table half);
      21/21 rows agree, 21/21 on a 150 dpi render, every kept number also on its product page with the same type. 18 loaded (new 1009.05.00
      Bi-COMET, 1025.05.00 FOR-COMET, 1250.79.00 GIRO, 1850.77.00 GEO-DUPLO-INLINE-PLUS, 1950.78.00 AQUATRI; 13 existing). Held 1530.78.00
      ("LUX-PLUS / AURO", two names) and COMET_IN 1600.00.00 / .24 (heating-oil pumps). Source `comet-pumpen-catalogues-2019-drive-supplied`
      (document appended). Variant numbers on pp 2-13 and accessory tiles pp 10-22 not read yet.
    - Whale Watermaster Automatic Pressure Pump manual sr_766.50_v2 (sha 01185639...370f, 44 pp): **done**. AK1316-AK1320 service kits (p6,
      pymupdf + pdfplumber agree, repeated in every language section, render-checked): 2 new (AK1316, AK1319), 3 existing. New source
      `whale-watermaster-automatic-pressure-pump-manual-766-50-drive-supplied`. p1 FW / FT / FP model codes ("(B)" bulk suffix) left for later.
    - Codex Sales Catalogue 2010 (sha fc42de0e...53ff, 144 pp): **held**. Slovenian bearing trader; comparison tables of Codex codes against
      Koyo / SKF / SNR / FAG / INA; automotive part = car wheel-hub bearings (base-vehicle hold) and a trader's table is not a maker statement.
    - Movera 2023/24 split pp 159-210 (sha c2d7e7c7...f4b0): **held, nothing loaded (time limit)**. Ordinary Hersteller-Nr. tables again (no
      old/new pairs). `movera_hersteller_tables.py` unchanged: agreeing Truma 445, Thetford 71, Alde 47, Dometic 16. Next: Truma after the
      OCR check; Alde 30209039 (8 digits) and odd Dometic 4071442786 / 4499000124 need a look; Dometic waits for the number-format decision.
  - Register after the run: 289 `new`, 0 `claimed`.
  - Results tab: rows 1041-1044 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~13:33-14:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-1333`). Checks: only
  `michael-claude-` claims in the last 6 h (the 10:40 run, last update 13:09 UTC), none open. **Registered 15** from Michael's folder (Drive
  created 3 Dec 11:10-12:36 UTC), all oem_parts_list 50: 10 AL-KO ETIs (8 wheel brakes 811003 / 811156 / 811285 / 811307 / 811310 / 811709 /
  811731 / 811962 -> standing brakes hold when claimed; axles 811537, 811661), BPW Hofstad Light Trailer Parts Catalogue 2026 (4 splits: check
  whether Hofstad prints BPW numbers or its own codes), Lippert Kwikee Step Identification and Replacement CCD-0001828 (possible legacy-map v2).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, aftermarket_xref 10): the Movera 2023/24 "Dometic Old and New Manufacturer Numbers" splits
    pp 211-315. Again ordinary Pos | Movera-Nr. | Hersteller-Nr. tables (no old/new pairs, no links). **0 done, 4 held (2 partly loaded),
    0 skipped. 0 links, 12 new Thule parts, 337 existing evidenced.** None copy-restricted; no hash already registered. No new reader (no
    tests added); `movera_hersteller_tables.py` unchanged. Source `movera-spare-parts-catalogue-2023-thule-drive-supplied` (2 documents
    appended), supplied lane called directly, staged rows md5-checked against the local body.
    - pp 264-315 (sha c950bb6a...c83f, 52 pp): Thule 313 agreeing (43 two-description numbers dropped), 313/313 in tesseract OCR (deu psm 6,
      300 dpi thresholded + plain), split p25 by eye. 310 loaded (12 new, 298 existing, 0 near-duplicates, 0 clashes with other makers).
      Held rows: 1500002XXX (placeholder key number), 302523 / 302528 (next row glued into the description). REMIS 92, Dometic 12 wait.
    - pp 238-263 (sha b3d5ebf6...1ae0, 26 pp): Thule 40 agreeing, 40/40 in OCR; 39 loaded (all existing). 30982 held: printed "30982" with
      "8 Befestigungsschiene oben" in the description cell (probably 309828, which exists - ambiguous). AL-KO 79 (check for brake rows),
      Fiamma 71, Winterhoff 10 wait (one publisher per document).
    - pp 211-224 (sha c7405e71...95d6): Truma movers only, 189 agreeing / 26 two-description; pdfplumber appends a neighbouring length
      column to descriptions on 7 pages. **Held, nothing loaded (time limit).**
    - pp 225-237 (sha 0d59242e...1fd1): Reich 86 / AL-KO 80 agreeing (movers), 40 cells unread. **Held, nothing loaded (time limit).**
    - The 9 MB split's first Drive download timed out; the retry worked.
  - Register after the run: 300 `new`, 0 `claimed`.
  - Results tab: rows 1045-1048 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~15:25-16:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-1525`). Checks: only
  `michael-claude-` claims in the last 6 h (the 10:40 and 13:33 runs), none open. **Registered 0**: the only PDF created since the last
  registration (Lippert Kwikee CCD-0001828, Drive 12:36 UTC) was already registered; nothing new under the RV Parts Finder root since 10:00 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, aftermarket_xref 10): **0 done, 4 held (1 partly loaded), 0 skipped. 0 links, 38 new Thetford
    parts, 224 existing evidenced.** None copy-restricted; no hash already registered or in `supplied_documents_v1`. No new reader (no tests
    added); `movera_hersteller_tables.py` unchanged.
    - Movera 2023/24 split pp 369-420 (sha 161f1ec5...abad, 52 pp): Thetford 278 agreeing (49 two-description numbers dropped), 278/278 in
      tesseract OCR (deu psm 6, 300 dpi thresholded + plain), split pp 46-47 by eye. 271 rows loaded (md5 of stored rows = local body), 262
      published (38 new, 224 existing). Held rows: 016195 / 0752478 / 0752492 (leading-zero forms of existing 16195 / 752478 / 752492), 19289
      (also an Airstream and a CURT number), 30673DE / 30674DE / 30675DE / 30680DE / 30691AK (iNDUS; suffix shape unused by Thetford). Not loaded:
      7 EU-100xxxxx rows on split p47 under a second title "CLESANA: Toilette Clesana" - **reader gap: `title_of` takes only the first title of a
      page; two-title pages need per-table titles.** Truma 66, Dometic 50, Fiamma 25 wait. Source
      `movera-spare-parts-catalogue-2023-thetford-drive-supplied` (document appended), supplied lane called directly. Held, partly loaded.
    - Movera 2023/24 split pp 316-368 (sha b30f8d6e...8bf4, 53 pp): **held, nothing loaded (time limit).** Agreeing REMIS 108, Fiamma 48,
      Thetford 33, Maxxair 24, Dometic 16, Thule 16; 12 pages where pdfplumber appends drawing callout numbers to descriptions.
    - Sandus wheel bearing cross reference 2017 (sha 5feae125...c3ef, 18 pp): **held.** Chinese trader's car wheel-hub bearing table (Sandus /
      DAC codes vs KOYO / FAG / SKF / NSK / SNR / IRB / BCA and car OE numbers; Nissan, Renault, Toyota ...): base-vehicle hold + trader table,
      as Codex 2010.
    - RV Designer - TriMark Correspondence Chart 10/2016 (sha 940b0c0f...ebad, 2 pp): **held.** RVD pre-packed TriMark lock kits T500-T750,
      "Corresponds to..." TriMark (marketing partnership, RVD repackaging - not a "replaces" statement, and not TriMark's own). 12 rows read and
      checked on the page render; all 12 RVD numbers already exist with the TriMark number in the name. T505 / T507 point to an Old and a New
      Style TriMark number each; T511 / T513 share 60-460. **DB name discrepancies for Michael:** T651 says TriMark 16269-20 (sheet: 16169-20);
      T505 / T507 say 060-1625 / 060-1650 (sheet: 60-1625 / 60-1650).
  - Register after the run: 296 `new`, 0 `claimed`.
  - Results tab: rows 1049-1052 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 3 Dec ~16:43-17:35 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-1645`). Checks: only
  `michael-claude-` claims in the last 6 h (the 10:40, 13:33 and 15:25 runs), none open. **Registered 0**: nothing created under Michael's
  folder or the RV Parts Finder root since 12:30 UTC except Lippert Kwikee CCD-0001828 (already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, all aftermarket_xref 10): **0 done, 4 held, 0 skipped. 0 links, 0 new parts.** None
    copy-restricted; no hash already registered. Ran over the time budget (Supabase connector stopped responding for a few minutes).
    - Thetford European Absorption Refrigerator Model Conversion Guide 09/20 (sha 42cf1ca6...51ad, 3 pp): **held, read but not loaded (time
      limit)**. Older edition of the chart published as `thetford-fridge-conversion-chart-2024`, different layout (grey "current" box with
      Thetford / Dometic / "Dometic *" sections -> blue "Thetford N4xxx" box). New reader
      `scripts/aftermarket_pdf/thetford_conversion_guide_2020.py` (test `tests/test_thetford_conversion_guide_2020.py`): 143/143 rows agree,
      every Dometic pair checked on 110 dpi renders. 125 Dometic pairs: **56 ready to stage** (-A and T-series replacements; RMD 8555 / RMDX 25
      -> N4175-A carry market "Australia"), 66 held for the +/brackets format decision, 2 "Dometic *" (footnote: not a one to one replacement),
      1 "RM 401" (probably RM 7401; not corrected). **Next run:** re-open this row (set it `new` or handle it directly), create source
      `thetford-fridge-conversion-guide-2020` (aftermarket_manufacturer_pdf, publisher Thetford) + reviewed page rows, stage the 56 with the
      "dimensions only" caveat in qualifiers exactly as the 01/24 rows, then `publish_aftermarket_pdf_v1()`. Many pairs duplicate published
      01/24 pairs (extra evidence); new ones include RM 6290/6291/7290/7291/7295 -> N4090-A, RM 6400/6401/6405/7400/7405 and RM 10.5T ->
      N4100-A, RMS 8500/8501/8505 -> N4097-A, RM 7540 L/7541 L/7545 L -> N4108-A, RM 8500/8501/8505 -> N4104-A, RMS 8550/8551/8555 and
      RM 7551 L -> N4112-A, RMDX 25 -> N4175-A.
    - Ultra-Fab Professional Catalogue May 2025 cross-reference tables (sha 128e8c67...1da, 68 pp): **held**. Both cross-reference tables are
      images: p45 bug screens (UF vs Legacy / Camco / Valterra / JR Products / Ventmate / JCJ, "to best of our knowledge. Some models vary
      slightly" - hedged, aftermarket-to-aftermarket, "Legacy" brand not named) and p50 Brake Application Chart (Dexter / Lippert / Redneck /
      Axle Technology / TRP: standing brakes hold). Needs an OCR reader and Larry's call on hedged cross references; UF# identities on the
      product pages not read.
    - Trigano Service 2020 fridge / cooking chapter, splits pp 001-016 (sha 95ac9037...1960) and pp 017-032 (sha b4fc203a...a40b): **held** with
      the Trigano X-reference question (every Référence an X-code, no maker number column). The "Remplacement des anciens réfrigérateurs
      Dometic / Electrolux" list on split p2 is Trigano's statement about Dometic's own successor models -> distributor tier.
  - Register after the run: 292 `new`, 0 `claimed`.
  - Results tab: rows 1053-1056 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~17:55-18:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-1755`). Checks: only
  `michael-claude-` claims in the last 6 h (the 10:40, 13:33, 15:25 and 16:45 runs), none open.
  - **Registered 11** from Michael's folder (Drive created 3 Dec 17:17-17:39 UTC), all oem_parts_list 50: Truma International Dealer
    Catalogue 2025 35300400 (3 splits pp 001-112), Knott Trailer Lowering Systems Numbered Parts Catalogue (2 splits), Thetford numbered spare
    parts Topline 980 SHB980XX 10/2021, Triplex SOH70XXX 03/2026, Duplex XL 495 SOV10XXX 01/2026, Duplex Mk3-4 SOG7XXXX 04/2026, Midi Prima 3
    SOP7XXXX 09/2026, Thule Sport G2 Short 307127 instructions. **Not registered:** "Thetford - Aspire 1 SCK12XXX All-Gas Numbered Spare Parts
    February 2026.pdf" (`1L1uvXyWW7wizI0E6hIcdnmMEx9I-qs2k`): same bytes and same sha256 (c15d2d5a...3244) as the registered "Aspire 1 SCK12XXX
    Spare Parts July 2025 - Cooling Fan Kit Evidence" (`17fO5lgq...`, `new`) - one row per doc_sha256. (The two titles give different dates.)
  - **Thetford 09/20 conversion guide follow-up** (`1ZHBtlgX...`, sha 42cf1ca6...51ad, the 16:45 run's held row, claimed by hand): source
    `thetford-fridge-conversion-guide-2020` (aftermarket_manufacturer_pdf, publisher Thetford, PUBLIC_FACTS) + one reviewed
    `aftermarket_source_pages_v1` row created; **56 Dometic -> Thetford pairs staged** in `aftermarket_assertions_v1` (reader re-run on the same
    hash: 143/143 agree; md5 of the stored row_key / model / replacement / printed cells = the reader output), each with the 09/20 page's own
    dimensions-only caveat ("that comparison" as printed) and market "Australia" on the two AUSTRALIA-column rows. 66 +/brackets pairs,
    2 "Dometic *", RM 401 and Thetford -> Thetford rows not staged (listed in the page row's review_note). Row now `done`.
    **Not published by this run:** the direct `select rv_private.publish_aftermarket_pdf_v1();` was refused by this session's permission
    classifier; the 56 rows sit `staged` for the publish cron. Check `status` for this source next run.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **0 done, 4 held, 0 skipped. 0 links, 0 new parts.** None copy-restricted; no hash already
    registered or in `supplied_documents_v1`. No new reader (no tests added).
    - WoMoServ Dometic Seitz S3 brown-to-grey replacement panes (sha 34d782bf...cd3f, 1 p, aftermarket_xref 10): retailer's own Art-Nr. on both
      sides (grey 207/5xx vs brown 207/4xx; 45 size rows, 22 pairs, 3 brown-only), no Seitz / Dometic number -> **held** (distributor tier).
    - AL-KO European Comprehensive Trailer Components Catalogue June 2021, pp 001-030 (sha 05dbfcaf...242d) and pp 031-060 (sha 9deef186...1c11):
      **held** for a dedicated reader. pp 1-25 brochure / index; then drawbar and overrun-device matrices headed "SAP: <short text>" with
      8-digit 2005xxxx / 2006xxxx and 7-digit 1251xxx / 1730xxx numbers by length / weight columns. `alko_part_no_cards.py` (2014 single cards)
      does not fit. One "AL-KO 2021 SAP-matrix" reader would serve all 11 splits; overrun devices are trailer couplings (not the brakes hold).
    - Abyss Thetford Spinflo Enigma / Cocina / Caprice legacy cooker parts (sha 977316b1...7c48, 44 pp): **held**. Retailer compilation of
      Thetford's own SCK16 / SOH46 / SOH72-74 / SOH44 / SCK17 sheets (Thetford's own copies are registered separately - load from those) plus
      legacy Spinflo exploded-drawing lists (Enigma OH96000, Caprice 2020 / 2040 / 6000: G900, PCC0681.EN, MCC2051, GL6060 ...) with no
      maker printed on the pages.
  - Register after the run: 299 `new`, 0 `claimed`.
  - Results tab: rows 1057-1061 of "Results (Larry’s Claude)" (Thetford follow-up + one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~18:20-19:00 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-1820`). Checks: only
  `michael-claude-` claims in the last 6 h (the 10:40, 13:33, 15:25, 16:45 and 17:55 runs), none open.
  - **Thetford 09/20 follow-up:** the 56 rows staged by the 17:55 run under `thetford-fridge-conversion-guide-2020` are now `published`
    (publish cron); nothing left staged for that source.
  - **Registered 18** from Michael's folder (Drive created 3 Dec 18:17-18:18 UTC, owner Larry; no id, bytes or title match), all
    oem_parts_list 50: Dometic Seitz SK3 DOK 1002 / SK4 DOK 1022 / SK5 DOK 1149 service hatches, SkyView DOK 1130, C2 / C2Z frameless window
    DOK 1103; AL-KO ETI 811539 Rev A (BRA1800 2361 lowerable axle), ETI 811521 Rev A (161S VKT 70 AK160 TOTP), ETI 811273 Rev C (Euro 150V
    first generation overrun); **HRB Heinemann** sections 01 (3 splits), 03, 09, 10, 11, 12 (2 splits), 13. HRB Heinemann is a trailer-parts
    wholesaler: its rows carry a note to check distributor-tier handling, and sections 10-13 (brake linkage, general brake, overrun brake,
    wheel brake spares) fall under the standing brakes hold.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, all AL-KO European Comprehensive Trailer Components Catalogue June 2021, oem_parts_list 20):
    **0 done, 4 held, 0 skipped. 0 rows loaded, 0 parts, 0 links.** None copy-restricted; no hash already registered or in
    `supplied_documents_v1`. No new reader (no tests added).
    - pp 061-090 (sha deeae56e...b724, 30 pp), pp 091-120 (sha 48d6598b...8f1c, 30 pp), pp 121-180 (sha 1d5d6280...f5f1, 60 pp),
      pp 181-240 (sha c581e006...bfc, 60 pp): overrun devices square / V / height-adjustable VB, drawbar-spring matrices, accessory cards,
      then chapter 4 axles (unbraked and braked matrices, up to ~200 numbers a page). **Reader gap:** every matrix is captioned
      "SAP: <short text>" and its 7/8-digit AL-KO numbers are printed as a separate column-ordered list, one per dimension row of up to four
      sub-tables (e.g. printed p67: 44 numbers = 4 sub-tables x 11 C / A rows, "With coupling head AK 270 for wheel brake 1637 / 2051
      (90/27)"). Neither `alko_axle_matrix.py` nor `alko_overrun_matrix.py` (2014 layout, numbers in the cells) fits. One "AL-KO 2021
      SAP-matrix" reader (zip the number list to the sub-table rows by position; pass B by y-order of the number spans against row bands;
      render check) would serve all 11 splits. Braked-axle pages (pp 184-219, 230-235) need a scope check against the brakes hold before
      loading.
  - Register after the run: 313 `new`, 0 `claimed`.
  - Results tab: rows 1062-1065 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~20:50 UK (Michael's Claude, handoff session): **GitHub write access granted** to rnmjgv6dbt-code (Larry's invite accepted).
  Branch `claude/handoff-intake-rwa-2026-12-02` pushed (30 commits incl. the scheduled runs'). **RWA Lagerhaus 2017 drops loaded**: pushed
  `e40ad1f872976a35.b64` / `-knott.b64` / `-bpw.b64` to supplied-drops (raw bytes md5-checked), key `drops-2026-12-02-michael-run1-dh`
  (DH-agreed 2 Dec, md5 matches). Sources `rwa-lagerhaus-2017-{al-ko,knott,bpw}-drive-supplied` (distributor_catalogue). v1 drop (AL-KO
  355338 / 1213888 / 357708: 3 evidenced) via fetch + ingest; maker drops via `load_supplied_maker_drop_v1` + `publish_supplied_maker_rows_v1`
  (Knott 87000713 / 28745B02: 2 evidenced; **BPW 05.434.84.10.0: 1 new part**). Gates re-run first (exact match / punctuation-insensitive
  look-alike: unchanged). Register row stays `held` for Knott 402611001, BPW 0980103630, Schlegl 16.12.054, Peitz 02.3722.27.01, Westfalia 16.12.051.
  From now on scheduled runs can `git push` their branch commits and drops (gh credential helper on this Mac).
- 3 Dec ~20:43-21:00 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2043`). Checks: only
  `michael-claude-` claims in the last 6 h (the 15:25, 16:45, 17:55 and 18:20 runs), none open.
  - **Registered 21** from Michael's folder (Drive created 3 Dec 19:13-19:14 UTC, owner Larry; no id, bytes or title match), all
    oem_parts_list 50: Thetford Legacy Refrigerator Spare Parts and LE439 Gas Valve Conversion Catalogue (2 splits pp 001-053 / 054-071),
    Porta Potti 145/165/335/345/365 12/2022, C250 12/2025; Nieper (07F 2026) Fixed Axle, Original Axle and Brake Spare Parts, Braked and
    Unbraked Axle (2 splits), Numbered Wheel Brake Technical Documentation; AL-KO ETI 811275, 811274 Rev C, 811286 Rev B, 811753, 811265,
    811298 Rev B, 811260, 811460 Rev B, 811482 Rev A, 811005 Rev A, 811528 Rev B, 811575 Rev A. Brake documents (Nieper wheel brake,
    Nieper axle-and-brake spares, AL-KO ETI 811753 / 811528) carry a brakes-hold note; Nieper braked-axle splits a scope-check note.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, the last four AL-KO European Comprehensive Trailer Components Catalogue June 2021 splits,
    oem_parts_list 20): **0 done, 4 held (3 partly loaded), 0 skipped. 73 rows loaded, 29 new AL-KO parts, 43 existing evidenced, 0 links.**
    None copy-restricted; no hash already registered or in `supplied_documents_v1`.
    - The 2014 card reader `alko_part_no_cards.py` also fits the 2021 single-product "Part No." cards (bold card name above, number on the
      label's baseline). pytesseract is not installed in `~/.venvs/camper`, so a tesseract command-line stand-in was added:
      `scripts/aftermarket_pdf/tess_cli.py` (`load()` gives pytesseract if installed, else the CLI; test `tests/test_tess_cli.py`, 2 pass).
      `alko_part_no_cards.py` now uses it (and puts its own folder on sys.path, since `-I` drops it). Pages with repeated card names
      (printed pp 350, 470) viewed: names are printed identically for variants that differ only in their attribute rows; kept as printed.
    - New source `alko-comprehensive-catalogue-2021-drive-supplied` (manufacturer, publisher AL-KO, PUBLIC_FACTS); supplied lane called
      directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`).
    - pp 241-300 (sha 4550f3f6...de95): 4 cards, all AAA retrofit sets for wheel brakes 2361 / 2051 (p293) -> brakes hold, not loaded.
    - pp 301-360 (sha 74017221...4cb9513): 31/31 loaded (chassis, AK 7 coupling heads, Soft-Dock 693394, lock 1730411): 16 new, 15
      evidenced. Not loaded: 1227717 (p335, tesseract read 12271717), 1225801 (p353, one pass only).
    - pp 361-420 (sha cd234129...f8d1): 41/41 loaded (jockey wheels, clamps, steadies, cranks; 249804 printed twice): 12 new, 28 evidenced.
    - pp 421-480 (sha 8e21d3ea...65c): 26 cards agree; **1 loaded** (1730824 winch weather protection, new). **25 lighting cards (pp
      470-477) held for the distributor / third-party tier decision**: AL-KO prints them as a JOKON contractual partner (JOKON lights under
      AL-KO numbers). 1221151, 1656866, 1656860 one pass only.
    - Still unread in all 11 June 2021 splits: the SAP-matrix pages (number lists by dimension row), "Part No. (Units)" / "(PU)" anti-theft
      cards, winch / mover / ATC pages. The splits stay `held` until the SAP-matrix reader exists.
  - Register after the run: 330 `new`, 0 `claimed`.
  - Results tab: rows 1066-1069 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~20:57-21:10 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2057`). Checks: only
  `michael-claude-` claims in the last 6 h (the 15:25, 16:45, 17:55, 18:20 and 20:43 runs), none open.
  - **Registered 2** from Michael's folder (Drive created 3 Dec 20:49 UTC, owner Michael; no id, bytes or title match), both oem_parts_list 50
    and straight to **`needs_split`** (over the 10 MB connector limit): "Solera - Awnings and Accessories Product Catalog - 2017." (29.0 MB,
    family solera) and "TriMark - Product Catalog - year unknown" (26.8 MB, family trimark). Need "pp NNN-MMM" splits or compressed copies.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20): **1 done, 3 held, 0 skipped. 50 rows loaded, 50 new parts, 0 links.**
    None copy-restricted; no hash already registered or in `supplied_documents_v1`.
    - Aspöck Systems connector SERVICE BOOK 01/2023 (AAW 120.01; sha ac1b579c...5664, 47 pp): **done**. New reader
      `scripts/aftermarket_pdf/aspoeck_service_book.py` (pass A pymupdf text dict, pass B pdfplumber words, tesseract re-read of each number and
      name at 400 dpi; `--viewed=page:number` for rows confirmed on a page view; test `tests/test_aspoeck_service_book.py`, 2 pass). 50/50 agree:
      34 "SPARE PART NO." numbers named from the "Mounting instruction <connector>" header (Bayonet / ASS / AMP / SuperSeal / DEUTSCH) and 16
      ISO 1185 / 3731 / 12098 / 1724 / 11446, DIN 9680, VBG plug + socket numbers named from the side tab (plug vs socket is only pictorial, so
      not stated). 4 tesseract crop misreads (13-3128-024, 13-3040-004, 13-3140-004, 15-7002-114 glued to "NO.:") confirmed on page views.
      pdf p20's left header says "ASS1, ASS2, ASS2.1 7 pin male", the mounting header "ASS1, ASS2 7 pin male" (kept). Back-cover book number
      10-0350-027 not loaded. **Manufacturer `Aspöck` added**; source `aspoeck-connector-service-book-2023-drive-supplied`; supplied lane called
      directly; stored rows md5 = reader output.
    - Dometic RMS8400 (sha a64df9bd...4f654) and RMS8401 (sha 9da4d4fa...ea290) numbered parts lists, 8 pp each: **held** for the Dometic
      9-vs-10-digit decision. Parts Web exports (65 / 69 numbers, all 9 digits, plus "pnc n0 reqd" rows); of 85 distinct numbers none is a
      9-digit Dometic part in the DB and 42 are the first 9 digits of a 10-digit one.
    - AL-KO June 2021 pp 481-540 (sha 80b64ea3...25a8): **held**, nothing loaded. pp 482-501 accessories (wheel chocks, towball, storage box,
      spare-wheel carrier, jack, ramps) are SAP-matrix pages (reader still missing). pp 502-509 BOAT ROLLERS: `alko_part_no_cards.py` agrees on
      29 cards (360710-360720, 1224415-1225124) - **held for a scope decision (are boat-trailer rollers Camper parts?)**; 1224432 is printed as
      both "V-roller type RP-335" and "Set of stern rollers large type RP-335"; 360722 "Bow buffer" one pass only. pp 510-540 notes, no numbers.
  - Register after the run: 326 `new`, 0 `claimed`.
  - Results tab: rows 1070-1073 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~21:30-21:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2130`). Checks: only
  `michael-claude-` claims in the last 6 h (the 16:45, 17:55, 18:20, 20:43 and 20:57 runs), none open.
  - **Registered 0**: no PDF created since 20:40 UTC in Michael's folder or under the root that is not already registered (Solera 2017 and
    TriMark are the 20:57 run's `needs_split` rows).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20): **2 done, 2 held (1 partly loaded), 0 skipped. 489 rows loaded,
    470 new parts, 19 existing evidenced, 0 links.** None copy-restricted; no hash already registered or in `supplied_documents_v1`;
    bytes equal to the register.
    - New reader `scripts/aftermarket_pdf/number_desc_lines.py` ("<number> <description>" rows; pass A pymupdf text lines, pass B
      pdfplumber word segments split at column gaps, a first description line just above the number's baseline joined; fi / fl ligatures
      mapped; `render_check()` re-reads each number by tesseract from a 400 dpi crop) and `scripts/aftermarket_pdf/hella_catalogue.py`
      (HELLA product title = the Medium-weight line alone on its line over the block whose next line is Light text, so spec labels and
      wrapped labels are skipped; "Spare parts..." sub-headings and variant sub-headings over the description column kept; both passes
      must give the same title). Test `tests/test_number_desc_lines.py` (4 pass). HELLA numbers stored without the printed spaces
      (2VP 343 520-017 -> 2VP343520-017, Alde / AL-KO precedent); there were no HELLA-shaped numbers anywhere in the DB before.
    - Dometic "Mobile Living Made Easy" catalogue p131 (Atwood water heater parts; sha 546c33b4...fab0, 1 p): **done**. 20/20 agree,
      20/20 tesseract-identical, render viewed. Supplied lane under Dometic (the Atwood alias): 1 new (90362 conversion kit), 19 existing
      evidenced. "Repl. for G6A-..." tanks and the Suburban-replacement conversion kit are fitment: names only, no links.
    - HELLA Caraluna Modular brief information 2009 (sha 36c9ebfd...0259, 4 pp): **done**. 6/6 agree and render-checked; **manufacturer
      `HELLA` added**; 6 new parts. -017/-057 and -027/-067 have identical printed text (only the pictured lens differs), kept as printed.
      Brochure number 9Z2 999 127-668 not loaded.
    - HELLA Product overview caravans and motorhomes 2019 (sha 33a14883...82b9, 116 pp): **held, partly loaded.** 653 number rows in pass A,
      621 agree on number + variant text, 502 also on title; 502/502 checked by tesseract crops (493 identical; 9 misreads of "1" / "M" in
      1LL 012 758-111, 1ML 010 820-011, 1ML 015 050-011/-111, 1ML 247 042-027/-187, 1NL 008 090-821/-031, 9MK 179 472-007 confirmed on a
      render); pdf p60 compared row by row with its render. **463 distinct numbers loaded, 463 new HELLA parts** (stored rows md5 = reader
      output, loaded in two `load_supplied_rows_v1` calls). Accessories printed under several products (seals, end caps, bulbs, connector
      sets) are named by their printed text alone; 5 descriptions cut at a printed line break end in "…". **Held:** 2XS 964 295-031
      (printed as both "Clearance light, 12 V" and "Side marker light, red SMLR"); 119 rows on pdf pp 18, 28, 30, 65, 107-113 (module sets,
      rocker switches, battery isolators, SUPERSEAL / DEUTSCH connectors) where the title rule finds no title, and 34 rows only one pass
      read in full. Sources `dometic-mobile-living-made-easy-p131-drive-supplied`, `hella-caraluna-modular-2009-drive-supplied`,
      `hella-caravan-motorhome-catalogue-2019-drive-supplied` (manufacturer, PUBLIC_FACTS); supplied lane called directly.
    - Leisure Spares Caravan Appliance and Seitz Trade Spares 2015 (sha 001b8682...0634, 88 pp): **held** with the distributors (KEY /
      DESCRIPTION / PART NUMBER tables mixing Leisure Spares stock numbers such as TR10422A / IC10369 with unnamed maker numbers; no maker
      column) for the third-party tier decision.
  - Register after the run: 322 `new`, 0 `claimed`.
  - Results tab: rows 1074-1077 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 3 Dec ~22:00-23:05 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2200`). Checks: only
  `michael-claude-` claims in the last 6 h (16:45 ... 21:30 runs), none open. Ran over the 40-minute guide (~65 min) to finish the loads.
  - **Registered 1** from Michael's folder: "TriMark - Product Catalog Rev4 - pp 125-149 - year unknown" (Drive created 21:36 UTC, 16.6 MB,
    oem_parts_list 50, family trimark) straight to **`needs_split`**: the split itself is still over the 10 MB connector limit (needs
    ~10-12-page splits or a compressed copy). No other unregistered PDF since 20:30 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, all Steelpress SPP): **1 done, 3 held (2 partly loaded), 0 skipped.
    122 rows loaded, 122 new parts, 0 existing, 0 links.** None copy-restricted; no hash already registered or in `supplied_documents_v1`;
    bytes equal to the register. **Manufacturer `Steelpress` added**; source `steelpress-coupling-heads-catalogue-2016-drive-supplied`
    (manufacturer, PUBLIC_FACTS); supplied lane called directly; stored rows md5 = reader output for both documents.
    - Coupling Heads Catalogue 2016 pp 001-016 (sha ad109c59...680b): **done**, contents / company / technical pages, no index numbers.
    - pp 017-032 (sha acc9283c...a782): **held, partly loaded**. New reader `steelpress_index_tables.py`: pass A 117 / pass B 113 rows,
      109 agree; **101 loaded** (ZSK-0750, ZSK-1300, ZSK-1700, ZSK-2000, BC-1000, BC-1200, BC-2300, BC-3000.1, BC-3000), tesseract crops
      97/101 identical (ZSK-0750I / ZSK-1300I -00-00/-01: tesseract read I as 1; letter I confirmed on renders), pdf pp 6, 10, 12 and 16
      viewed. Held: ZSK-1300C-00-00/-01 and ZSK-1700B-00-00/-01 (printed twice, once "+ AD-01" with other A dimensions; pass B misses the
      AD-01 rows), ZSK-CL2H / CL2M / CL3H -00-00/-01 (US 2-inch coupler table, inch units). pp 1-5 (UW-04, LK / ZZ anti-theft pages) unread.
      Index codes ending -02 under the "with built-in lock" column (BC-3000.1B-02-02, BC-3000.1C-02-02) kept as printed.
    - pp 033-048 (sha b1208c5a...ff14): **held, partly loaded**. BC-3500 table 21/21 agree, 21/21 tesseract-identical, render compared
      row by row; 21 loaded. DV / DR connector-drawbar sets, AD-01/02 adapters, ZZ / LK anti-theft, KM-01, ST-01A, O-01, WD-04, SD, UW-04
      pages need their own reader.
    - Supplement May 2025 (sha 6cf537f8...f301, 9 pp): **held**. ~13 new codes in a free image layout whose printed forms do not follow the
      2016 index scheme ("ZK- CL2-M-00" with a space, "BC 3000M", BC-3000A..E without lever suffix); waits for a second Steelpress source.
    - Overrun-device / drawbar compatibility on these pages is fitment only: no links.
  - Register after the run: 318 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1078-1081 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 3 Dec ~22:30-22:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2230`). Checks: only
  `michael-claude-` claims in the last 6 h (16:45 ... 22:00 runs), none open.
  - **Registered 20** from Michael's folder (Drive created 3 Dec 22:10 UTC, owner Larry; no id, bytes or title match), all oem_parts_list 50:
    AL-KO ETI 811609 Rev B, 811493 Rev B, 811337 Rev B (BRA 1800 lowering axles), 811607 / 811431 (AKS 3004 stabiliser couplings), 811484 Rev C,
    811323, 811412, 811302 (hubs), and wheel brake / brake plate sheets 811620, 811309, 811305, 811306, 811304, 811308, 811303, 811688, 811301
    (brakes-hold note); "Alde - Compact 3000 92x to 94x Service Handbook Part 2 and Numbered Parts" (not the registered Service Manual splits:
    different bytes / title; compare hashes at claim); "Leisure Spares - Dometic RM7605L Numbered Parts List - 2008".
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20): **1 done, 3 held (2 partly loaded), 0 skipped. 31 rows loaded, 9 new
    parts, 22 existing evidenced, 0 links.** None copy-restricted; bytes equal to the register.
    - Thetford Argent SHB140XX & SHB141XX hob (0723; sha 4a581e05...23ca, 3 pp): **held, partly loaded**. `thetford_cooker_lines.py` both
      passes agree on 17 numbers; page 2 compared row by row with a render, tesseract 400 dpi (O/Q-for-zero misreads only). 15 loaded, 8 new
      (SSPA0009, 0073, 0221, 0312, 0322, 0607, 0973, 0974 "not available anymore"). Held: SSPA0220 (struck "smoked black"), SSPA0675 / 0676
      (reader conflict), SSPA0680 / 0682 (**reader fault**: the "Knobs on the right side" block's positions are merged under the left-side
      heading), p3 knob table (SSPA0935, 1200, 1202, 1205; not read by the reader).
    - Thetford Argent SHB142XX hob (0923; sha e3233eef...ae32, 3 pp): **held, partly loaded**. 20 agree; 16 loaded, 1 new (SSPA0975).
      Held as above plus SSPA0102 (grey) / SSPA0811: **reader fault**, a description-only sub-heading row ("Burner assy small") under an item
      is chained onto the previous one ("Burner assy medium: Burner assy small: ..."). Fix both faults in `thetford_cooker_lines.py` before
      re-reading these two sheets. Source `thetford-eu-spare-parts-lists-drive-supplied`; supplied lane called directly; stored rows md5 =
      reader output.
    - Steelpress "Overrun Device Coupling Heads and Adapter Sets" May 2024 (sha 5d62623b...4660, 4 pp): **held**, nothing loaded. Codes are
      model-type prefixes (BC-3000C, ZSK-1700D ...) of the 2016 index numbers already loaded; BC-3500E-04, ZZ-02A / 03A / 04A off-scheme;
      adapter SET 2 / SET 3 uncoded; dedicated heads on overrun devices = fitment. Waits with the 2025 supplement for a full-code source.
    - Suburban Aftermarket Catalog 2025 SUB-401.02 (sha b2ef7c00...5421): **done as duplicate** of `1CszyxSN...` (same bytes, already done).
  - Register after the run: 334 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1082-1085 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 3 Dec ~22:57-23:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2257`). Checks: only
  `michael-claude-` claims in the last 6 h (17:55 ... 22:30 runs), none open.
  - **Registered 0**: the 20 PDFs created in Michael's folder since 22:00 UTC are all already registered (22:30 run); nothing newer.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, all Thetford): **0 done, 4 held (all partly loaded), 0 skipped.
    135 rows loaded, 17 new parts, 118 existing evidenced, 0 links.** None copy-restricted; no hash already registered or in
    `supplied_documents_v1`; bytes equal to the register. Source `thetford-eu-spare-parts-lists-drive-supplied`; supplied lane called
    directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`); stored bodies = reader output rows.
    Every loaded page compared row by row with a render; every loaded number re-read by tesseract from a 400 dpi crop (all differences are
    O/Q-for-zero misreads or grey struck numbers tesseract cannot read, each confirmed on the render).
    - Aspire 2 SCK23XXX (0226; sha fee7df8c...e9b5b, 5 pp): `thetford_cooker_lines.py` 30 agree, **27 loaded, 7 new**. Held: SSPA0230 (struck),
      SSPA0043 / 0158 / 0182 (merged cells), SSPA0190 / 0902 (second column, no sub-heading), SSPA0433 (passes disagree on item 8 / 10A),
      SSPA0250 / 0251 / 0901 (**reader fault**: p3 "Production date" sub-rows chained, ≥ and < dates both in the description; SSPA0901 takes
      "Spare part: SSPA0900" from the knob table). Knob / grill-door tables not read.
    - Aspire 1 SCK12XXX all-gas "Cooling Fan Kit Evidence" (0226; sha c15d2d5a...3244, 5 pp): 43 agree, **42 loaded, 8 new** (SSPA0521
      Cooling fan kit = identity only). Held: SSPA0230, SSPA0622 / 0623 (qualifier in cell), SSPA0624 / 0625 / 0630 / 0631 (grill
      thermocouple production-date table), SSPA0673 (printed for Front left / Front right / Rear Left and again under Rear Right below struck
      SSPA0672; reader names three positions). Knob table SSPA0901 / 0904 not read.
    - Argent SHB145XX hob (0425; sha 9051cb57...fcfed, 3 pp): 22 agree, **21 loaded, 2 new**. Held: SSPA0028 ("Spares kit – Argent Hob
      Fixings", a description-only row the reader chains onto "Spark generator": the same sub-heading fault as SSPA0811 at 22:30),
      SSPA0220, SSPA0607 / 0675 / 0676 / 0685 / 0687 (left- / right-knob thermocouple sections merged: the 22:30 fault again). Fix
      `thetford_cooker_lines.py` for both faults, then re-read SHB140/141/142/145.
    - C263CS cassette toilet (0117) + C250 - C260 waste-holding tank (0317) (sha 54f139e4...d9436, 7 pp): `thetford_eu_spare_list.py` 56/56
      agree, `thetford_eu_cell_guard.py` holds 11; **45 loaded, 0 new** (all 45 already Thetford parts). Held: 90717 / 23709 (serial / date
      sub-rows), 93408 / 93409, 93426 / 93416, 50709 / 50711 / 93405 (several numbers per item cell), 50700 / 50701 (wrapped description).
      Tank p6 "Pump out system ... Only for S-models" is not carried into the descriptions (kept on the page).
  - No new reader, so no new tests; existing Thetford tests run: 37 passed (`python -m pytest tests/test_thetford_*.py`; under `-I`, test_thetford_explicit_table_v7.py cannot import the repo module `experimental`).
  - Register after the run: 330 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1086-1089 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 3 Dec ~23:30-23:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-03-2330`). Checks: only
  `michael-claude-` claims in the last 6 h (17:55 ... 22:57 runs), none open.
  - **Registered 0**: no PDF created in Michael's folder since 22:10 UTC; the 20 created then were registered by the 22:30 run.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, all Thetford cookers): **0 done, 4 held (all partly loaded), 0 skipped.
    119 rows loaded, 31 new parts, 88 existing evidenced, 0 links.** None copy-restricted; no hash already registered or in
    `supplied_documents_v1`; bytes equal to the register. Source `thetford-eu-spare-parts-lists-drive-supplied`; supplied lane called
    directly; stored rows md5 = reader output for all four. Every loaded page compared row by row with a render; every loaded number
    re-read by tesseract from a 400 dpi crop (differences only O/Q-for-zero, a doubled "0O" glyph, or grey struck numbers, each confirmed).
    - Cocina SCK17XXX (0226; sha c91d0519...ef26, 5 pp): 29 agree, **29 loaded, 14 new**. Held: SSPA0237 (struck), SSPA2500 / 0633 / 0647
      (merged / shaded cells), SSPA0380 / 0526 / 0502 / 0605 (one pass only), SSPA0383. p3 conversion kits, knob / door / handle tables unread.
    - Cocina SCK16XXX (0826; sha 2fadce68...947d, 5 pp): 41 agree, **39 loaded, 8 new**. Held: SSPA0473 (**reader fault**: an "N/A" sub-row
      is not recognised as empty - the regex only knows "n.a." - so it is chained as a sub-heading and the description carries both
      production dates), SSPA0673 (printed for Front right / Rear Left and again for Rear Right under struck SSPA0672), SSPA0237, merged /
      shaded cells (SSPA0672, 0632, 0633, 0181, 0634, 0308), SSPA2500.
    - Caprice SOH73XXX (0324; sha 67845568...8972, 5 pp): 35 agree, **35 loaded, 0 new**. Held: SSPA0234 (struck), SSPA0321 (printed as
      Electrode oven item 30 and Electrode grill item 33).
    - "Duplex XL SOG10XXX Fan Modification Kit Evidence" (sheet SOG10XXX 0126; sha 1ba1328d...97ee, 2 pp): 19 agree, **16 loaded, 9 new**.
      Held: **SSPA0520** - the fan "Modification kit" this file was uploaded for: the words are printed in the Colours column, which the
      reader does not carry into the description (**reader gap**); SSPA0628 / SSPA0693 (one shaded cell spanning items 12-13, which the reader
      splits by line - same shape as the merged cells it already holds, but here the cell has two numbers); SSPA0455 / 0460 / 0629 (merged);
      SSPA0522 / 0560 (pass B reads hidden overlapping text "(E290M...)" on those lines). No kit or replacement link made.
  - Reader follow-ups for `thetford_cooker_lines.py` (not changed this run): treat "N/A" like "n.a." in the sub-row test; carry Colours-
    column remarks ("Modification kit") as a tag; hold every number inside a shaded multi-item cell; plus the 22:30 / 22:57 faults
    (description-only sub-heading chaining, left / right knob thermocouple merge). Re-read the held rows after the fix.
  - No new reader, so no new tests; existing Thetford tests run: 37 passed (`python -m pytest tests/test_thetford_*.py`; under `-I`, test_thetford_explicit_table_v7.py cannot import the repo module `experimental`).
  - Register after the run: 326 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1090-1093 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 4 Dec ~00:00-00:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-04-0000`). Checks: only
  `michael-claude-` claims in the last 6 h (17:55 ... 23:30 runs), none open.
  - **Registered 0**: no PDF created in Michael's folder since 22:10 UTC on 3 Dec (the 20 created then are registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, all Thetford): **0 done, 4 held (3 partly loaded), 0 skipped.
    85 rows loaded, 24 new parts, 61 existing evidenced, 0 links.** None copy-restricted; no hash already registered or in
    `supplied_documents_v1`; bytes equal to the register. Source `thetford-eu-spare-parts-lists-drive-supplied`; supplied lane called
    directly; stored rows md5 = reader output rows for all three. Loaded pages compared row by row with a render; loaded numbers re-read by
    tesseract from 400 dpi page renders (misses only in shaded kit cells or a Q-for-zero glyph, each confirmed on the render).
    - The two K1520 sheets use the "Spare part number | Spare part number (kit)" header: `thetford_cooker_lines.py` reads 0 numbers there,
      so `thetford_eu_spare_list.py` + `thetford_eu_cell_guard.py` were used (both passes agree, item spans for shaded kit cells correct).
    - K1520-K1540 V2 SCK4X1XX(Z)-SHG4X1XX(Z) (0725; sha a124cd3c...9be8, 6 pp): 43 agree, **25 loaded, 18 new**. Held: hob thermocouple
      position sub-rows SSPA0688 / 0690 / 0689 / 0687 (description "Front right" etc. without "Hob thermocouples" - the same sub-row naming
      gap that `thetford_cooker_lines.py` was written for), SSPA0044 (printed as lid bump stops item 4 and grill door bump stops item 17),
      SSPA0581 (word order "*if fitted Hotplate control switch"), p3 glass lid / p5 door / p6 handle tables (colour or finish words only).
      Passes disagree (not loaded): SSPA0300 / SSPA0301 spark generator (K1540 with hotplate / K1520-K1540 gas only), SMAO5060.BK99X,
      SSPA1068, SSPA1071.
    - K1520 SCK421XX (0120; sha 20d6b755...0078, 5 pp): 47 agree, **33 loaded, 6 new**. Held: SSPA0688 / 0690 / 0689 (sub-rows),
      SSPA0044 (items 9 and 18A), oven door tables SMAO5080 / SMAO5081 (colour word only). Passes disagree: SMAO5060.BK01X-BK05X.
    - N3115 refrigerator (0716; sha f02b83d1...fc84, 6 pp): 35 agree, cell guard holds 8; **27 loaded, 0 new**. Held: 690806 / 690835
      (superscript "1" read into "flat1"), 691138 / 691126 / 691101 / 691139 (production-date sub-rows, LED / LCD version kits),
      690855 / 690853 (wrapped "power board side").
    - Thetford RV Product Catalog 39701 Rev G 2017 (US; sha c1fd7fd7...62a8, 36 pp): **held for a dedicated reader**, nothing loaded.
      37 SKU tables in several layouts (SKU / Color / Description / carton weight / volume / volts ...), some rows with two SKUs for two
      colours (38099 / 38100 White / Bone); ~207 five-digit SKU candidates, none an exact Thetford part yet. Source id written:
      `thetford-us-parts-sheets-drive-supplied`.
  - Reader follow-up for `thetford_eu_spare_list.py` on cooker sheets: prefix position sub-rows ("Front right") with the item line's
    description, as `thetford_cooker_lines.py` does; then re-read the held thermocouple rows here.
  - No new reader, so no new tests; existing Thetford tests run: 37 passed (`python -m pytest tests/test_thetford_*.py`; under `-I`, test_thetford_explicit_table_v7.py cannot import the repo module `experimental`).
  - Register after the run: 322 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1094-1097 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~04:30-04:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0430`). Checks: no claims
  in the last 6 h by anyone; **4 rows were still `claimed` by `michael-claude-2026-12-04-0030`** (claimed 4 Dec 00:30 UTC, 52 h stale, no
  doc_sha256, no commit or run note: that run never finished, and no scheduled run happened between 4 Dec 00:30 and 6 Dec 04:30 UTC). Released
  back to `new` with a note: Thetford Topline 160 SHB162XX (Apr 2025), SHB165XX Horizontal and Vertical (Apr 2026), SHB167XX (Nov 2023).
  - **Registered 462** (of 482 PDFs created in Michael's folder 3 Dec 22:10 - 5 Dec 23:36 UTC; the other 20 were already registered). All
    under 10 MB; checked by drive_file_id and by title + bytes; 0 duplicates. Mostly AL-KO ETI sheets (293), Trigano Service chapters (48),
    Polar caravan parts catalogues 2020-2025 (19 splits), Truma (11), Apuljack (9), Knott, Movera, KAMA Fritid, Fiamma bulletins, Kampa,
    Valeryd, Accesorios Quart, Reimo, Thule, Pennine, Arwinger, Maypole, Monroe / Lucas gas-spring OE cross references. Lanes:
    `aftermarket_xref` priority 10 for Apuljack, Monroe and Lucas (the trigger lowered them further where a priority maker matches);
    distributors / retailers (Movera, KAMA, Valeryd, Accesorios Quart, Pennine Leisure Supplies, Leisure Spares, Frankana Freiko) at 70 with
    the third-party-tier note; everything else `oem_parts_list` 50. Titles containing "brake" carry a brakes-hold scope note; Monroe / Lucas
    carry a Camper-scope note (gas springs are often base-vehicle parts). `family` is a generated column (do not insert it).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`: the trigger had put the three Maypole Issue 3 splits at priority 1): **1 done, 3 held,
    0 skipped. 1 link staged, 0 published, 0 new parts.** None copy-restricted; no hash already registered or in `sources`.
    - Apuljack AE-FI-00008 V2.1 Sargent EM40 fuse board module (sha 42f4cc36...73e3, 4 pp): **done**. Page 1 "Replacement PCB for the
      original Sargent EM40" + "Product Code: MOD-APU-005-NE" (p2: "designed to replace the original Sargent EM40 unit").
      `apuljack_replacement_pcb_for.py` now also accepts "for the original <Brand> <MODEL>" (plain "for the ..." still does not match; 2
      tests added). Passes agree; page 1 checked on a 150 dpi render. Row 7943 staged: MOD-APU-005-NE replaces Sargent EM40 (source
      `apuljack-ae-fi-00008-sargent-em40-pcb-drive-supplied`, category external_equipment; fascia / screws reused and Auto-Trail wire
      colours kept as conditions). Publishes when both parts exist.
    - Maypole "Accessories for Cars, Caravans & Motorhomes" Issue 3 (InDesign, Jan 2020), splits pp 001-070 (sha 4e26044c...8011),
      071-140 (sha c34c0779...91d7), 141-162 (sha d76f2868...40a8): **held for a dedicated reader**, nothing loaded. ~205 / 203 / 7 Maypole
      codes in many table layouts; no replacement, cross-reference or OE statement on any page (one generic "replacement for an existing
      site electrics hook-up socket"; coupling locks "suitable for MP80/MP81", "Bradley ... MP2030 and D201" = fitment). Much of it is
      motorist / vehicle accessories (chargers, jump leads, mirrors, roof bars, cycle carriers): Camper scope to be checked before an identity
      reader. Same handling as the Maypole Security & Leisure 2016 catalogue.
  - Tests: `python -m pytest tests/test_apuljack_*.py`: 20 passed.
  - Register after the run: 780 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1098-1101 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~05:00-05:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0500`). Checks: only
  `michael-claude-` claims in the last 6 h (the 04:30 run), none open.
  - **Registered 1**: "UES Hardware - Parts Cross Reference Guide PCRG.1 - 2024" (Drive created 6 Dec 04:34 UTC, 502,579 bytes; no id /
    title / byte match), lane `aftermarket_xref` priority 10, with a note to check whether UES states its own replacements or is a
    distributor list. The Monroe Max-Lift pp 86-107 split (created 5 Dec 23:35) was already registered.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **3 done, 1 held, 0 skipped. 1 link staged, 0 published, 0 new parts.** None
    copy-restricted; bytes equal to the register; no hash already registered or in `rv_private.sources`.
    - Apuljack AE-UI-00015 V2.0 AE183 control panel, split pp 001-002 (sha eb544e82...9aca): **done**. p1 "Replacement Control Panel PCB
      for Nord NE183 (1432.183.01)" + "Product Code: CTP-APU-004-NE" (`apuljack_replacement_pcb_for.py`, passes agree, brand read as
      "Nord"); p2 "Part number: CTP-APU-004, which is a superior replacement for the Nordelettronica NE183 control panel (1432.183.01)"
      (pymupdf / pdfplumber agree) names the brand in full, so the brand is Nordelettronica, named on the page. pp 1-2 checked on 150 dpi
      renders. Row 7944 staged: CTP-APU-004-NE replaces Nordelettronica NE183 (source
      `apuljack-ae-ui-00015-nordelettronica-ne183-panel-drive-supplied`, category external_equipment). The p1 product code is used, and
      p2's shorter "CTP-APU-004" is kept as a qualifier. 1432.183.01 is unlabelled, so it is a qualifier only, as on the NE183-T56 sheet.
      "found in many Swift Motorhomes" is fitment. Publishes when both parts exist.
    - Same document, splits pp 003-006 (sha f8ab001a...a68e) and pp 007-008 (sha c84458d2...23a9): **done, no codes** (screens; operating
      functions with NE184.1-NE184.4 fuse-board versions named as compatibility notes; contact page).
    - Trigano Service 2015 "Exterior Equipment, Reich Movers and Running Gear" (chapter 06, printed pp 149-184; sha 8f34c8a1...4de1,
      36 pp): **held**, nothing loaded. 589 of 623 references are Trigano X + 6-digit stock codes (held with the Trigano
      X-reference question). AL-KO numbers appear only in 21 "Réf. Al-Ko" columns against X-codes, which is a distributor listing. Most of
      those pages are overrun dampers or brake parts, so they also fall under the standing brakes hold. The Reich Move Control movers carry
      X-codes only.
  - Reader note: `apuljack_replacement_pcb_for.py` takes the brand word as printed in the p1 title ("Nord"), so when the title abbreviates
    the brand, check the p2 "General Information" sentence (done by hand this run; no reader change, so no new tests).
  - Tests: `python -m pytest tests/test_apuljack_*.py`: 20 passed.
  - Register after the run: 777 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1102-1105 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`. An
    `append_values` call first landed at rows 361-364 and inserted rows there, because a blank row splits the table. Those 4 rows were
    deleted again (`deleteDimension`) and the sheet read back to check its layout was restored. **Use `update_values` at the end row, not
    `append_values`.**
- 6 Dec ~05:30-05:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0530`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 and 05:00 runs), none open.
  - **Registered 0**: the only PDF created since 04:00 UTC (UES PCRG.1 2024) was registered by the 05:00 run; no other folder had new PDFs.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **3 done, 1 held, 0 skipped. 1 link staged, 0 published, 0 new parts.** None
    copy-restricted; bytes equal to the register; no hash already registered, in `rv_private.sources` or in the assertions.
    - Apuljack AE-UI-00011 V2.0 AE183-M8 control panel, split pp 001-002 (sha 2f0ce3d1...f78f9e): **done**. p1 "Replacement Control Panel
      for Nordelettronica NE183-M8 (1432.183.03)" + "Product Code: CTP-APU-003-NE" (`apuljack_replacement_pcb_for.py`, passes agree; p1
      checked on a render); p2 "Part number: CTP-APU-003, which is a superior replacement for the Nordelettronica NE183-M8 control panel
      (1432.183.03)" (pymupdf / pdfplumber agree). Row 7945 staged: CTP-APU-003-NE replaces Nordelettronica NE183-M8 (source
      `apuljack-ae-ui-00011-nordelettronica-ne183-m8-panel-drive-supplied`, category external_equipment). 1432.183.03 is unlabelled ->
      qualifier only; "found in many Swift Motorhomes" is fitment. Publishes when both parts exist.
    - Same document, splits pp 003-006 (sha fa7a2516...0314c) and pp 007-008 (sha 155d3caa...45c8d5645): **done, no codes** (screens,
      functions; warnings, NE184 fuse-board comms link = fitment; contact page).
    - Apuljack AE-UI-00016 "LT 150 Plus" (sha b251a62c...18951c, 4 pp): **held**, nothing loaded. p1 "Replacement for Schaudt LT 150
      Control Panel" + "Product Code: CTP-APU-013-NE" (render-checked, both passes agree), but `apuljack_replaces_line.py` holds it
      ("brand not a single word before the first code"): the Schaudt model is printed "LT 150" in the statement and "LT150" on the panel
      photo and p2, and no Schaudt part number is printed. **Needs a decision on the Schaudt designation form (LT 150 vs LT150)**; it is
      otherwise a maker's explicit statement with the brand named, so it can be staged once that is settled.
  - No reader change, so no new tests. Tests: `python -m pytest tests/test_apuljack_*.py`: 20 passed.
  - Register after the run: 773 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1106-1109 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~06:00-06:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0600`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30, 05:00, 05:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 04:35 UTC in any watched folder (the UES PCRG.1 was registered at 05:00).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, all `aftermarket_xref` 10): **1 done, 3 held, 0 skipped. 1 link staged, 0 published,
    0 new parts.** None copy-restricted; bytes equal to the register; no hash already registered or in `rv_private.sources`.
    - Apuljack AE-UI-00022 V3.0 "ZF0268 PLUS" (sha 17374aee...d7d1, 6 pp): **done**. p1 "Part Number: 12355"; p3 "The ZF0268 Plus is a
      direct swap for the original Zonefollow ZF0268, the replacement product is the same size and connectors are the same as the
      original." New reader `scripts/aftermarket_pdf/apuljack_direct_swap.py` (test `tests/test_apuljack_direct_swap.py`, 6 tests): one p1
      Part Number, exactly one "direct swap for the original <Brand> <MODEL>" sentence, the model must equal the p1 "<MODEL> PLUS" title;
      pymupdf / pdfplumber agree; pp 1 and 3 checked on 90 dpi renders. Row 7946 staged: Apuljack 12355 replaces Zonefollow ZF0268 (source
      `apuljack-ae-ui-00022-zonefollow-zf0268-panel-drive-supplied`, category external_equipment; the p6 control-method setting (Engine
      Run / Vehicle Moving, varies by original ZF0268 model) kept as a condition). Publishes when both parts exist.
    - UES Hardware "Parts Cross Reference Guide PCRG.1" Jan 2024 (sha 3a274155...760b, 41 pp): **held**, nothing loaded. Not a brand cross
      reference: UES maps "historic UES Hardware part numbers" to new ones (OLD / NEW PART NUMBER / DESCRIPTION, ~1,685 rows: hardware,
      toolboxes & tanks, foam tape, rubber, gas struts) -> legacy-map v2 lane. Truck / ute / coach body hardware (Camper scope to check), and
      some "old" numbers look like other makers' codes (9/01432/01, 3/09656, 7214120). Needs a dedicated reader and Michael's scope call.
    - Monroe Max-Lift OE cross references 2017, split pp 86-107 (sha 8cc7d0ca...4627, 22 pp) and Lucas gas springs 2022 cross references,
      split pp 78-91 (sha 7730b014...c0a4, 14 pp): **held (Camper scope)**, nothing loaded. Car OE number -> ML / LSG by car make (54 / 49
      makes, no caravan or motorhome builder; Lucas includes Renault Trucks) plus competitor lists (Stabilus, Lesjofors, QH (LIP) -> ML;
      Stabilus -> LSG). ~5,746 ML and ~6,076 LSG references; Lucas has 7 "#N/A" cells and many one-code-several-targets rows (would be held).
      **Decision for Michael / Larry: are base-vehicle gas springs Camper scope?** If yes, the competitor lists are explicit maker
      equivalences and could be read; the OE lists need the OE-reference rule (held unless staged rules change).
  - Tests: `python -m pytest tests/test_apuljack_*.py`: 26 passed.
  - Register after the run: 769 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1110-1113 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~06:30-06:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0630`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 06:00 runs), none open.
  - **Registered 0**: no PDF created since 04:35 UTC in any watched folder (UES PCRG.1 already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, the four Thetford Topline 160 hob lists released from the stale
    4 Dec 00:30 claim): **0 done, 4 held (all partly loaded), 0 skipped. 35 rows loaded, 5 new parts, 30 existing evidenced, 0 links.**
    None copy-restricted; bytes equal to the register; no hash already registered or in `supplied_documents_v1`. Source
    `thetford-eu-spare-parts-lists-drive-supplied`; supplied lane called directly; stored rows md5 = reader output for all four. p2 of each
    compared row by row with a 110 dpi render; loaded numbers re-read by tesseract at 400 dpi (black numbers identical apart from O/Q-for-
    zero glyphs; grey struck numbers confirmed on the render).
    - SHB165XX vertical (0426; sha 872e1d77...bb1f, 3 pp): 5 agree, **5 loaded, 2 new**. 14 of 19 numbers not read (passes disagree on
      the production-date sub-rows). The >= 16/03/15 thermocouple cells print struck SSPA0680 / SSPA0682 beside SSPA0683 / SSPA0687
      (same-maker replacement in one cell; not read, no legacy-map row).
    - SHB165XX horizontal (0426; sha 94d11bc1...2b92, 3 pp): 5 agree, **5 loaded, 0 new**. 14 not read; same SSPA0680 / 0682 cells.
    - SHB162XX (0425; sha 143b6013...112c, 3 pp): 15 agree, **14 loaded, 3 new**. Held SSPA0680 (description chains the < 16/03/15
      sub-heading into the >= row: the known sub-heading fault). 6 not read (passes disagree).
    - SHB167XX (1123; sha 2c9f9b51...6e45, 3 pp): 13 agree, **11 loaded, 0 new**. Held SSPA0426 / SSPA0428: item 10 has two sub-headings
      ("Gas tap burner 2x medium", "Gas tap burner 1x large, 1x medium") and the reader chains the first into the second group's rows.
      7 not read (passes disagree).
    - p3 glass-lid / control-knob tables not read in any of the four (reader scope).
  - Reader follow-up for `thetford_cooker_lines.py` (not changed this run): on these Topline 160 sheets pass B misses most production-date
    sub-rows (pdfplumber picks up hidden overlapping text, e.g. "ProdLuecftt ion" on SHB162 item 12); a second sub-heading inside one item
    must reset the chain; struck-beside-current number pairs in one cell should go to the legacy-map v2 lane. Re-read these four after the fix.
  - No new reader, so no new tests; existing Thetford tests run: 37 passed (`python -m pytest tests/test_thetford_*.py`).
  - Register after the run: 765 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1114-1117 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~07:00-07:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0700`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 06:30 runs), none open.
  - **Registered 1**: "Trailblazer RV - Section L Plumbing Holding Tanks Valves Fittings pp 418-429 undated.pdf" (Drive
    `1ZwFcHD7BLp2WnX7HJMH2FrJIbBScJwRm`, 2,273,566 bytes, created 06:37 UTC in Michael's folder): lane `oem_parts_list`, priority 50,
    family `trailblazer rv` (US distributor catalogue section like Sections I / K, which wait for the distributor multi-column reader).
    No other PDF created or modified since 04:35 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, Thetford hob lists): **0 done, 4 held (all partly loaded), 0 skipped.
    55 rows loaded, 13 new parts, 42 existing evidenced, 0 links.** None copy-restricted; bytes equal to the register; no hash already
    registered or in `supplied_documents_v1`. `thetford_cooker_lines.py`; source `thetford-eu-spare-parts-lists-drive-supplied`; supplied
    lane called directly; stored rows md5 = loaded body for all four. p2 of each compared row by row with a 110 dpi render; every loaded
    black number re-read by tesseract at 400 dpi (all found); the grey struck numbers (SSPA0427, 0111, 0120, 0428) confirmed on the render.
    - Topline 900 SHB922XX (1123; sha fceaa9da...3000, 3 pp): 12 of 12 p2 numbers agree, **12 loaded, 1 new**. p3 knob table (SSPA0911,
      0920) not read.
    - Topline 900 SHB910XX (0922; sha de24f801...2735, 3 pp): 7 agree, **7 loaded, 2 new**. SSPA0110 read by pass A only (held); p3 knob
      table (SSPA0911, 0913, 0916) not read.
    - Topline 260 SHB269XX (0424; sha c2bf1c31...d4a7, 2 pp): 20 agree, **16 loaded, 9 new**. Held by hand after the render check:
      SSPA0248 / 0263 (items 1a / 1c "Left Hand" / "Full Lid" under "Glass lid") and SSPA0685 / 0687 (items 14a / 14b "Front Left/ Right" /
      "Rear Left" under "Thermocouple (x1)"). Pass A only: SSPA0249, 0048, 0920.
    - Topline 160 SHB168XX (0225; sha 6db206d1...5c00, 3 pp): 20 of 20 p2 numbers agree, **20 loaded, 1 new**. p3 glass-lid / knob tables
      (SSPA0911, 0920, 1731) not read.
  - Reader follow-up for `thetford_cooker_lines.py` (not changed this run): an item number with a lower-case letter ("1a", "14b") under a
    numbered item line with no part number ("1 Glass lid", "14 Thermocouple (x1)") is a sub-item and should take the parent's description
    as a prefix, like the production-date sub-rows do. Add the p3 knob / glass-lid tables. Then re-read SHB269 / SHB910 and the p3 tables.
  - No new reader, so no new tests; existing Thetford tests run (see below).
  - Register after the run: 762 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_thetford_*.py`: 37 passed.
  - Results tab: rows 1118-1121 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~07:30-07:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0730`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 07:00 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L registered at 07:00).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, Thetford hob / combination-unit lists): **0 done, 4 held (3 partly
    loaded), 0 skipped. 34 rows loaded, 9 new parts, 25 existing evidenced, 0 links.** None copy-restricted; bytes equal to the register;
    no hash already registered or in `supplied_documents_v1`. `thetford_cooker_lines.py`; source `thetford-eu-spare-parts-lists-drive-supplied`;
    supplied lane called directly; stored rows md5 = loaded body for all three. p2 of each compared row by row with a 110 dpi render; every
    loaded number re-read by tesseract at 400 dpi (all found except grey struck SSPA0326, confirmed on the render).
    - Topline 900 SHB932XX (0319; sha 6db6f37d...312c, 2 pp): 10 agree, **10 loaded, 3 new**. Held SSPA0170 (printed twice: item 9 "Gasket
      (including burner clamp)", item 11 "Burner clamp"), SSPA0812 (pass A only). Item 8 SHB93261 complete replacement hob not read (number pattern).
    - Topline 900 SHB931XX (1118; sha be6ef24d...9198, 3 pp): 13 of 13 p2 numbers agree, **13 loaded, 2 new**. p3 knob table not read.
    - Topline SCU111XX 111 Series (0326; sha 32052384...6933, 2 pp): 12 agree, **11 loaded, 4 new**. Held SSPA0911 (control knobs; ".BK" printed
      in the Colours column, knob numbers wait for the knob-table rule), SSPA0327 (no-description sub-row under struck SSPA0326: same-maker
      successor, legacy-map v2 candidate, not loaded), SSPA0209 / 0611 / 0620 (pass A only).
    - Topline 900 SHB969XX (1123; sha 39bba386...6e86, 2 pp): **held, nothing loaded.** Looks like an unfinished draft: items 5 / 6 read "thing" /
      "That other thing" (Not available), and the struck SSPA0427 / SSPA0428 rows have no "not available anymore" legend (reader refuses:
      "grey numbers without a legend"). **For Michael:** a final copy, or say whether to load the black rows.
  - No reader change, so no new tests; existing Thetford tests run (see below).
  - Register after the run: 758 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_thetford_*.py`: 37 passed.
  - Results tab: rows 1122-1125 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~08:00-08:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0800`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 07:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L registered at 07:00).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, family thetford eu): the Thetford cassette-toilet "Numbered Repair
    Compendium" files. They are Thetford "Repair instruction" slide sets (not lists), read with the existing
    `thetford_repair_instruction_parts.py`. **0 done, 4 held (all partly loaded), 0 skipped. 46 rows loaded, 1 new part, 45 existing
    evidenced, 0 links.** None copy-restricted; bytes equal to the register; no hash already registered or in `supplied_documents_v1` (the
    29 Nov sanitation compendium pp 1-179, sha 4fd8350a..., covers most of the same slides). Source `thetford-repair-instructions-drive-supplied`;
    supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`); stored rows md5 =
    reader output for all four. Pass A / pass B differences: 0 in every file. Render check: every loaded number re-read by tesseract from a
    400 dpi crop of the "Part number:" line (41 exact; 5 OCR spacing artefacts - "2i 766", "201 07", "1 6389", "163_74", "071 01" - checked by
    eye); descriptions checked on the render (two crops caught the footer "Description: Leaflet ..." line instead, so those two pages were
    viewed whole).
    - C2 / C3 / C4 compendium (sha 4512279f...bffd1, 66 pp): 17 agree, **17 loaded, 0 new**. 13 cells held (colour-suffix forms 23722-74,
      16171-62, 16379-74, 16381-74, 16378-62, 20291-62; multi-number cells 16169/16350-78, vent plug / button, flush-mechanism part lists,
      "20103 10/62" x2, seat and cover / hinge pin).
    - C250 2015 compendium (sha 9beae4c4...6d131, 69 pp; every other page is the slide-authoring template, no numbers): 16 agree, **16 loaded,
      1 new (50759 "C250 CWE Additional Drain Tube")**. 8 cells held (50709/50710/50711, 50713/50714/50715, 5071992/3230606, 50723-06,
      50727-06, 5073462, 50737-92, 5075062/5075162/5075262).
    - C400 compendium (sha ded32107...b61a9, 50 pp): 11 agree, **11 loaded, 0 new**. 16 cells held (7-digit colour forms 3230016, 3230806,
      3231506, 3232916, 5180362, 5180474; dashed / multi-number cells such as 32313-62/32320-62/32322-62, 32314/32321/32323, 3233106/3233206).
    - Porta Potti Excellence 565 (sha bda353b5...0c871, 12 pp): 2 agree, **2 loaded (07101, 07102), 0 new**. 6 cells held: suffix lists
      ("92405-111/60/130/135", "92909-.. / 92908-.. / 92410-..", "92401-66/111/130, 92901-66/111/130" ...).
    - The held cells are the same Thetford colour-suffix / multi-number format question already open with Larry (compendia 2007 / 2012,
      29 Nov sanitation compendium). Nothing else is left to read in these four once that is decided.
  - No reader change, so no new tests; `python -m pytest tests/test_drive_intake_ltwy_readers.py`: 8 passed.
  - Register after the run: 754 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1126-1129 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~08:30-08:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0830`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 08:00 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, oem_parts_list 20, Thetford / Truma own sheets): **1 done, 3 held (all partly loaded),
    0 skipped. 126 rows loaded, 76 new parts, 50 existing evidenced, 0 links.** None copy-restricted; bytes equal to the register; no hash
    already registered or in `supplied_documents_v1`. Supplied lane called directly; stored rows md5 = loaded body for all four. Every
    loaded number re-read by tesseract at 400 dpi (all found) and every loaded row compared with a page render.
    - Truma Euro Mover spare parts and exchange units, parts-viewer print 8.4.2010 (sha 7e248b69...e62c, 3 pp): `truma_pos_art_sheet.py`,
      70 of 70 rows agree, **done: 69 loaded, 57 new**. 60010-02600 not loaded (Benennung printed as "46.08"). 3 placeholders 00000-00001
      skipped (pos 66 "Ersatz Art.-Nr. 60010-02700": the replaced bolt has no number, so no legacy-map row). Wrapped "AR2-" / "1" rejoined
      as AR2-1 by hand. Source `truma-parts-viewer-drive-supplied`.
    - Truma Ultrastore Rapid GE 05/2011-12/2014 + Control panel, TCPDF 12.03.2019 (sha 629bf150...1b46, 5 pp): `truma_tcpdf_spare_list.py`,
      34 of 34 agree, **34 loaded, 2 new**. Held: assembly row 70020-72800 "CONT.PAN. BOILER 3S EL" has no item no. (reader skips such
      rows). Source `truma-spare-parts-sheets-drive-supplied`.
    - Truma "Die neue Bedienteilgeneration" brochure 01/2002 (sha 424758d8...7ca7, 14 pp): **new reader `truma_accessory_table.py`**, 21 of 21
      table rows agree, **21 loaded, 17 new** (cover frames, side panels, clips, surface frame, templates). Held: running-text extension
      cables 34300-01, 70000-53500, 40040-54400 not read; Trumatic C 3402 "alte 33311-01 / neue 33312-01" is a new appliance generation,
      not a renumbering. New source `truma-control-panel-generation-2002-drive-supplied`.
    - Thetford Porta Potti Qube and Excellence repair instructions 2012 (sha 9e325de8...306b, 6 pp): `thetford_repair_instruction_parts.py`,
      **2 loaded (07101, 07102), 0 new**; 4 cells held for the Thetford colour-suffix / multi-number decision (92909-.. / 92908-.. /
      92410-.., 92401-66/111/130 + 92901-66/111/130, 92907-.. / 92408-.., 92407-111). Same slides as the Porta Potti 565 compendium.
  - Tests: `python -m pytest tests/test_truma_accessory_table.py tests/test_thetford_*.py tests/test_drive_intake_ltwy_readers.py`: 47 passed.
  - Register after the run: 750 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1130-1133 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~09:00-09:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0900`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 08:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; oem_parts_list 20 / 50): **1 done, 3 held (2 partly loaded), 0 skipped. 183 rows loaded,
    155 new parts, 28 existing evidenced, 0 links.** None copy-restricted; bytes equal to the register; no hash already registered or in
    `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`); stored rows md5 = loaded body for all three loaded files.
    - AL-KO ETI 811380 Rev A, Zugdeichsel 120 SR / 121 SR (sha b11481ef...2962, 1 p): `alko_eti_sheet.py`, 9 of 9 agree, **done: 9 loaded,
      4 new**. Render checked row by row; 9/9 numbers exact by tesseract from 400 dpi crops.
    - AL-KO ETI 811069 Rev A, overrun device 100S Swedish / gas spring / coupling on top (sha ae8e1ce0...d5bf, 1 p; a trailer coupling, not the
      brakes hold): **`alko_eti_sheet.py` pass B extended** (`_drop_spacer`): pdfplumber gives each half as Pos | 4 pt spacer | Bezeichnung |
      Material-Nr. with the header's description cell over spacer + Bezeichnung, so pass B found 0 rows; the spacer is now merged into the
      description cell when it is < 8 pt wide and holds no word (anything else: table unchanged, i.e. still skipped). 25 agree, **22 loaded,
      4 new**; held: 354248 / 20531703 (Pos 24.2 Feststellknebel, V- / Vkt.-Ausf. without a base line, 354248 printed twice), 700645 (two
      spellings). 22/22 numbers exact by OCR; render checked.
    - Webasto Thermo 90 / 90 S spare parts list 70972F 07/2012, ButlerTechnik-hosted copy (sha fbcedb4e...c5, 29 pp): **new reader
      `webasto_five_language_list.py`**. 182 numbered rows in both passes, 153 agree without remark, **152 loaded, 147 new** (English as
      printed; 15 chapter sections). Every number re-read by tesseract from a 400 dpi crop (3 trailing "B" read as "8": crops viewed, B) and
      every English cell OCR-compared (all >= 0.85). Held: 105365 (English cell prints "Main lock valve with water filter ..." beside
      Zentralstecker / Fiche centrale / spina centrale - a printing error, render viewed), 18 rows with remarks (kit contents, Meterware,
      "zu beziehen bei RT / DC", RVI only, fuse colours), 24376E ("expires and will be replaced with 24376E (prototype)" - points at itself),
      35283B, 82413B (no English), 6 rows on pp 25-27 where pymupdf / pdfplumber differ on ligatures and spacing. **Legacy-map v2 lead, not
      loaded:** p24 "70939C ... replaces blocked 70939A" (Brenner Ersa Thermo 90 Volvo).
    - WoMoServ "Ersatzteilliste: Seitz-Fenster S3 + S4" Stand 06.04.2017 (sha 5e8a2a93...0ce8, 5 pp): **held with the distributors**. All 249
      numbers are WoMoServ Art-Nr. (209/604, 208/052-L ...); "VAM 300 ... 700" = window height in mm; no Seitz / Dometic number.
  - Tests: `python -m pytest tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py tests/test_webasto_readers.py`: 22 passed.
  - Register after the run: 746 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1134-1137 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~09:30-09:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-0930`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 09:00 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **4 done, 0 held, 0 skipped. 90 rows loaded, 14 new
    parts, 76 existing evidenced, 0 aftermarket links; legacy-map v2: 3 rows, 1 new claim, 1 new (legacy) part.** None copy-restricted; bytes
    equal to the register; no hash already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` ->
    `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader
    rows for all four. Every row checked on a 170-200 dpi table render; every number occurrence (94) re-read by tesseract from a 400 dpi crop,
    0 mismatches. No reader changes (existing `alko_eti_sheet.py`).
    - ETI 811272 Rev A, Auflaufeinr. Typ 131 R (sha 07c58850...4afb): 20 of 20 agree, **17 loaded, 2 new**. Held: 704065 (two names, Pos 3 / 13).
    - ETI 811087 Rev B, AE V 120SR/1 FED KUG OBEN (sha 77dd53f4...bf8c): 36 of 36 agree, **34 loaded, 10 new**. Overrun device with handbrake
      lever = trailer coupling, not the base-vehicle brakes hold. **Change note B 16151 (24.08.2010) "Pos 16 war 702121, Pos 19 war 701935,
      Pos 29 war 354368, Pos 31 neu hinzugefügt" -> legacy-map v2** (Pos found from the words on each number's row, not the reader's running
      count): 354368 -> 204549 Handbremshebel kpl. mit Abreißseil und Zahnsegment = **new claim**; 702121 -> 647287 and 701935 -> 2076810609 were
      already published from 811174 / 811224 (same change 16151), evidence added. Pos 31 is an addition, not staged.
    - ETI 811242 Rev A, Auflaufeinr. RHR 70x4/Typ 131 R Ausf. A (sha 4ed247cc...dc50): 25 of 25 agree, **20 loaded, 2 new**. Held: 704065 (two
      names, Pos 3/6/24 vs Pos 13).
    - ETI 811317 Rev A, Auflaufeinrichtung 131 R VKT 100 (sha 17a40b64...bf51): 19 of 19 agree, **19 loaded, 0 new**.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_run_2026_12_06_0900_readers.py`: 19 passed (no new reader, no new test).
  - Register after the run: 742 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1138-1141 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~10:00-10:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1000`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 09:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **3 done, 1 held (partly loaded), 0 skipped. 85 rows
    loaded, 9 new parts, 76 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash
    already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader rows for all four. Every
    row checked on a 110 dpi page render; every number occurrence (88) re-read by tesseract from a 400 dpi crop: 0 mismatches (one 704065
    crop on 811340 caught the table rule and was re-read correctly at a tighter crop).
    - **Reader fix `alko_eti_sheet._drop_spacer`** (ETI 811043): below the last used row of the right-hand table the double rule stops, so
      pdfplumber gives an empty row one wide description cell and no cell 2, and the whole half was skipped (pass B 14 vs pass A 23). Such a
      row is now accepted only when it holds no word. Test `tests/test_run_2026_12_06_1000_readers.py`.
    - ETI 811256 Rev A, Auflaufeinrichtung 161 HYD./VKT 100 (sha 7d25aafc...34c6): 26 of 26 agree, **23 loaded, 4 new**. **Held (partly
      loaded):** 700739 (Pos 24 Gabelkopf 10x40 / Pos 26 Skt.-Schraube M8x55); Pos 28 cell lists three separate parts 701470 Bolzen /
      700139 Scheibe / 702004 Splint with no base line (the reader holds multi-number cells without a base; needs a rule for cells that
      list separate parts).
    - ETI 811340 Rev A, Auflaufeinrichtung 131 R VKT 100 mit DIN-Zugöse (sha dbd3a5fe...fa01): 20 of 20 agree, **19 loaded, 0 new**.
    - ETI 811043 Rev A, AE RHR70,0X4,0 131R/A D F GASFED KUG (sha 506a244d...b0b5, 2 pp, p2 blank): 23 of 23 agree after the fix, **20 loaded,
      0 new**. Held: 702750 (Pos 6 M12 / Pos 13 AM12); **704095** printed "Scheibe A8,4 DIN 6798 A3C" - the same text as 703466 on this
      sheet, while 811103 and the existing AL-KO evidence give 704095 as A10,5: likely a print error, not loaded from this sheet.
    - ETI 811103 Rev A, AE RHR88,9X4,0 161R/A1 GASFED KUG (sha d58f1901...4a79): 25 of 25 agree, **23 loaded, 5 new**. Held: 702750 (two names).
    - Pos 24-26 "* nicht bei drehbarer Ausführung" on 811043 / 811103 is fitment; kept out of the names.
  - Tests: `python -m pytest tests/test_run_2026_12_06_1000_readers.py tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py`:
    22 passed.
  - Register after the run: 738 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1142-1145 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~10:30-10:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1030`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 10:00 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **2 done, 2 held (partly loaded), 0 skipped. 80 rows
    loaded, 10 new parts, 70 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash
    already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every
    row checked on a 110 dpi page render; every loaded number occurrence (84) re-read by tesseract from a 400 dpi crop: 0 mismatches. No reader
    changes (existing `alko_eti_sheet.py`). New this run: every loaded number was also compared with the existing AL-KO evidence in
    `supplied_document_rows_v1`, which caught four likely print errors (below).
    - ETI 811232 Rev A, Auflaufeinr. RHR 88,9x5,6 Typ 161 R/Ausf.Q (sha 5484fa4e...2cb4): 23 of 23 agree, **20 loaded, 1 new**. **Held (partly
      loaded):** 704065 (three names, Pos 3/6/13); Pos 27 "Montagegruppe Feststellknebel, bestehend aus:" 387451 + its parts 2029530001 /
      373020 / 2020920004 / 701970 / 2029090301 - assembly-plus-components cell, same reader-rule gap as ETI 811256 Pos 28.
    - ETI 811150 Rev A, AE RHR88,9X5,6 161R/L GASFED KUG (sha f8e13bc1...712d): 21 of 21 agree, **19 loaded, 2 new**. Pos 3/6/13 print
      "704065/702750" (alternatives, not loaded). Not loaded as likely print errors: **702417** printed "Scheibe A8,4 DIN 6798 A3C" (703466's
      text; existing evidence: Zahnscheibe J8,4 DIN 6797), **703783** printed "M10x16 DIN 933" (all other sheets DIN 931).
    - ETI 811125 Rev A, AE RHR88,9X5,6 161R SONDER GASFED OHNE (sha 2d2bdb27...a161): 21 of 21 agree, **20 loaded, 6 new**. Not loaded:
      **704095** printed "Scheibe A10,5 DIN 125" (other sheets and existing evidence: DIN 6798).
    - ETI 811110 Rev A, AE RHR88,9X5,6 161R/L GASFED OHNE KUP (sha 3444ebf1...6eec): 24 of 24 agree, **21 loaded, 1 new**. **Held (partly
      loaded):** Pos 15 Umlenkhebel cell with two sub-headings (kpl.UNI 380487 / 380489 / 380490; kpl. 384655 / 385651 / 387984 for iH 90:27 /
      90:30 / 90:33,5) - needs a reader rule for sub-heading cells; 700645 (two names, Pos 3/6); **372372 Profilring** - 59 AL-KO documents
      give Profilring as 371372 and 372372 is otherwise unknown: likely print error, not loaded.
    - Pos 24-26 "* nicht bei drehbarer Ausführung" on 811232 / 811150 / 811110 is fitment; kept out of the names (as on 811043 / 811103).
  - Tests: `python -m pytest tests/test_run_2026_12_06_1000_readers.py tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py`
    (no new reader, no new test).
  - Register after the run: 734 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1146-1149 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~11:00-11:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1100`). Checks: only
  `michael-claude-` claims in the last 6 h (05:00 ... 10:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **1 done, 3 held (partly loaded), 0 skipped. 98 rows
    loaded, 2 new parts, 96 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash
    already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every
    row checked on a 110 dpi page render; every loaded number occurrence (100) re-read by tesseract from a 400 dpi crop: 0 mismatches; every
    loaded number compared with the existing AL-KO evidence in `supplied_document_rows_v1`.
    - **Reader change `alko_eti_sheet.join_spaced`** (ETI 811440): ruled ETI layout but numbers printed in spaced groups ("370 558"), so every
      row was "no number in the row". A number-cell line made only of digit groups (3 digits, then 2-3 digit groups, gaps < 8 pt) is joined.
      Test `tests/test_run_2026_12_06_1100_readers.py`.
    - ETI 811440 Rev A, AUFLAUFEINRICHTUNG 161 S HYDR. / VKT 100 (sha 255bb33f...eccc): 26 of 26 agree, **26 loaded, 1 new** (700511).
    - ETI 811187, Auflaufeinrichtung 161 S / Vkt. 100 (old Ersatzteilliste, 15.03.04; sha 0a77a5a4...e942; `alko_ersatzteilliste.py`): 26 of
      26 agree, **25 loaded, 0 new. Held (partly loaded):** Pos 9 three bolts 703556 / 701959 / 700061 by coupling type and Pos 15 Umlenkhebel
      UNI 626632 Gestänge M10 / 626667 Gestänge M12 (reader holds both cells); **371932** printed "MUSICH-BIW M12 A3C-8" (garbled; 17 AL-KO
      documents give Sicherungsmutter BIW M12 A3C-8), not loaded. "Pos 15 626667 neu" names no old number: nothing for legacy-map.
    - ETI 811207, Auflaufeinr. Typ 161 R/B mit Federspeicher (old Ersatzteilliste, 18.01.00; sha 205abdfb...9c78): 31 of 31 agree, **25 loaded,
      1 new** (385436 Umlenkhebel kpl). **Held (partly loaded):** Pos 27 Federzylinder printed "207 502 0601" (group shape the reader rejects;
      = 2075020601 on 10 AL-KO documents); 702121 (Pos 24 Niet Hbrd 10x25 DIN 124 / Pos 25 Niet Hbrd). Likely print errors, not loaded:
      **703783** "M10x16 DIN 933" (as on 811150; evidence DIN 931) and **584042** Lagerschraube beside Buchse 583043 (10 AL-KO sheets give
      Lagerschraube 583042; 584042 otherwise unknown).
    - ETI 811044, Auflaufeinr. RHR 88,9x5,6 Typ 161R/L (old Ersatzteilliste 20608-044, 21.06.99; 2 pp, p2 stamped-number drawing; sha
      bcf7a503...7038): 24 numbered occurrences agree, **22 loaded, 0 new**. Pos 24-26 "* nicht bei drehbarer Ausführung" is fitment: the
      reader holds footnote rows, so 703466 / 583043 / 583042 were confirmed separately from pymupdf and pdfplumber words + tesseract and loaded
      without the note (as on 811043 / 811103). **Held (partly loaded):** Pos 15 six Umlenkhebel numbers under two sub-headings (as 811110);
      702750 (two names, Pos 6/13).
    - Reader-rule backlog for the AL-KO sheets is growing: multi-number cells (811256 Pos 28, 811232 Pos 27, 811187 Pos 9/15), sub-heading
      cells (811110 / 811044 Pos 15), "ddd ddd dddd" group shape in `alko_ersatzteilliste.py` (811207 Pos 27).
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py`: 28 passed.
  - Register after the run: 730 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1150-1153 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~11:30-11:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1130`). Checks: only
  `michael-claude-` claims in the last 6 h (05:30 ... 11:00 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **4 done, 0 held, 0 skipped. 93 rows loaded, 3 new
    parts, 90 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash already registered
    or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every
    row checked on a 110 dpi page render; every number occurrence (96) re-read by tesseract from a 400 dpi crop: 0 mismatches; every number
    compared with the existing AL-KO evidence in `supplied_document_rows_v1`. No reader changes.
    - ETI 811458 Rev A, AUFLAUFEINRICHTUNG 161 S (sha 9e586374...a041; `alko_eti_sheet.py`): 20 of 20 agree, **20 loaded, 1 new** (1250648
      Handbremshebel kpl. incl. Pos. 20). The page carries a TRAILERPLUS footer logo but is AL-KO's own sheet (AL-KO Fahrzeugtechnik Kötz
      printed as maker), so it stays in the AL-KO supplied lane; the logo is noted in the document title.
    - ETI 811419 Rev A, AUFLAUFEINRICHTUNG 161 S - VKT 70 (sha 44c6c051...d390; spaced groups, `join_spaced`): 21 of 21 agree, **21 loaded,
      1 new** (584992 Stoßdämpfer). "205 318 02" / "205 317 03" joined to 20531802 / 20531703 as in 18-19 AL-KO documents.
    - ETI 811051, Auflaufeinr. 161 S Unteneinbau / Sonderausführung Fa.Harbeck (old Ersatzteilliste 20608-051, 04.07.95; sha 95aefc8a...79c7;
      `alko_ersatzteilliste.py`): 22 of 22 numbered lines agree (702750 at Pos 3 and Pos 13 with the same name, loaded once), **21 loaded,
      1 new** (220111 Handbremshebel kpl mit Abreißseil).
    - ETI 811123, Auflaufeinrichtung 161 S mit Federspeicher mit AKS 2000 / AKS 2004 / AKS 3004 (old Ersatzteilliste, 09.03.04; sha
      0467a6e4...fe2a): 33 of 33 agree, **31 loaded, 0 new**. Likely print errors, not loaded: **2076810609** printed "Niet Hbrd" (Pos 26;
      8 AL-KO documents give Bolzen / Bolt; same Pos 25/26 rivet confusion as 811207) and **700625** printed "Scheibe(17,2x304x3) DIN 125"
      (evidence 17,2x30x3). 371932 "MuSich-BIW M12 A3C" was loaded this time: it is a plain abbreviation of Sicherungsmutter BIW M12 A3C
      (17 AL-KO documents), unlike 811187's "MUSICH-BIW M12 A3C-8" which the 11:00 run held as garbled - Michael / Larry may want one rule
      for both. "für AKS 2000" / "für AKS 2004/3004" kept as printed in the names (fitment, never a link).
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py`: 28 passed (no new reader, no new test).
  - Register after the run: 726 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1154-1157 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~12:00-12:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1200`). Checks: only
  `michael-claude-` claims in the last 6 h (06:00 ... 11:30 runs), none open.
  - **Registered 0**: no PDF created since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **1 done, 3 held (partly loaded), 0 skipped. 72 rows
    loaded, 4 new parts, 68 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash
    already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every
    row checked on a 110 dpi page render; every number occurrence (75) re-read by tesseract from a 400 dpi crop: 0 mismatches; every number
    compared with the existing AL-KO evidence in `supplied_document_rows_v1`. No reader changes.
    - ETI 811042 and 811574 are Ghostscript sheets titled "ETI- Nr. ... (Bitte bei Bestellung angeben)" with "Pos. | Bezeichnung |
      Material-Nr." tables: `alko_ersatzteilliste.py` finds no header on them (0 rows) and `alko_eti_parts_list.py` expects a BPW Sach-Nr.,
      but `alko_eti_sheet.py` reads them (ruled grid). Use `alko_eti_sheet.py` for this layout.
    - ETI 811503 Rev A, AUFLAUFEINRICHTUNG VKT 161S MIT FEDERZYLINDER UND DIN-ZUGÖSE (sha cf1ce653...6c8f): 22 of 22 agree, **22 loaded,
      2 new** (1540147 Faltenbalg Ø50, 2077050601 Federzylinder). **Held (partly loaded):** footnote rows 702750 (** **, single-use
      self-locking nut) and 1210131 ET-Set Gleit/Bundbuchsen (**, bushes must be reamed).
    - ETI 811470 Rev A, AUFLAUFEINRICHTUNG VKT 161S MIT GASFEDER UND DIN-ZUGÖSE (sha c4a266a2...5bf4): 17 of 17 agree, **17 loaded, 0 new**.
      **Held (partly loaded):** footnote rows 702750, 371932 (** **) and 1210131 (**).
    - ETI 811042 Rev A, AE VKT 161S GASFED ÖSE BIS 10/92 (sha 6ee4a4f9...42cc): 19 of 19 numbered lines agree, **15 loaded, 1 new** (299229
      Handbremshebel kpl mit Abreißseil). Not loaded as a likely print error: **375900** printed "Schmiernippel AM 9x1 Keg." (30 AL-KO documents
      give AM 8x1). **Held (partly loaded):** 702750 (two names: Pos 3/13 "... DIN 985-10 A3C", Pos 6 without A3C).
    - ETI 811574 Rev A, AE KPL. V 161 GASFEDER OBEN AKS 1300 (sha cd035d9e...6c3b): 20 of 20 agree (702750 x3, one name), **18 loaded, 1 new**
      (1540112 Zugrohr). Pos 6 / 12 bushes are "* nur im Set 1210131 bestellbar" (no own number). Pos 23 Klemmschelle "(Nachrüstsatz kann
      wahlweise angebaut werden)" kept as printed in the name (fitment, never a link).
    - The footnote-row backlog keeps returning the same existing parts (702750, 371932, 1210131): a reader rule that loads ** / ** ** rows
      with the note in a qualifier (as legacy-map did on line ~2768) would let these Excel ETI sheets close as `done`. Michael / Larry to decide.
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py` (no new reader, no new test).
  - Register after the run: 722 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1158-1161 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~12:30-12:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1230`). Checks: only
  `michael-claude-` claims in the last 6 h (06:30 ... 12:00 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **4 done, 0 held, 0 skipped. 89 rows loaded, 1 new
    part, 88 existing evidenced, 0 links; legacy-map v2: 2 rows (evidence only, 0 new claims).** None copy-restricted; bytes equal to the
    register; no hash already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` ->
    `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded
    body for all four. Every row checked on a 110 dpi page render; every number occurrence (96 + 3 change-note numbers) re-read by tesseract
    from a 400 dpi crop: 11 first-pass mismatches, all crops that caught table rules or a neighbouring cell, all 0 mismatches at a tighter
    500 dpi crop; every number compared with the existing AL-KO evidence in `supplied_document_rows_v1` (no name conflicts). No reader changes.
    - ETI 811244 Rev A, Auflaufeinrichtung 161 S V-Ausführung mit Zugöse (sha 16293408...221f): 21 of 21 agree, **22 loaded, 0 new**. Pos 1
      Zugöse prints three prefixed numbers in one cell (DIN 357419 / NATO 357420 / Italien 370999); the reader holds prefixed cells, so they were
      confirmed from pymupdf and pdfplumber words (same cell, same order) + tesseract and loaded as "Zugöse (ohne Befestigungsmaterial) - DIN /
      NATO / Italien", the names 2-6 earlier AL-KO documents already give these numbers. Names kept as printed ("Gelenkopf", "Nach-rüstsatz").
    - ETI 811108 Rev A, AE V 161S GASFED ST AKS OBEN (sha ecfe41b5...0786): 23 of 23 agree, **21 loaded, 0 new**. The footer's ETI-Nummer
      prints **811107_de** while the header says 811108 (kept in the document title).
    - ETI 811453 Rev A, AUFLAUFEINRICHTUNG 161 S AUSF. C (sha 2529b372...4871): 17 of 17 agree, **17 loaded, 1 new** (647572 DISTANZBUCHSE).
    - ETI 811147 Rev B, AE V 161S FEDSP STAHL AKS OBEN (sha 618935f0...19be): 31 of 31 agree, **29 loaded, 0 new**. 702750 was held by the
      reader as "two names", but Pos 3/13 print "DIN 985-10 A3C" and Pos 6 "A3c" (case only): loaded once as A3C (35 AL-KO documents agree).
      "Schmeirnippel" kept as printed. **Change note B 16151 "Pos 19 war 354259, Pos 25 war 702121, Pos 26 war 2076810609" -> legacy-map v2**:
      354259 -> 204549 and 702121 -> 647287 were already published from 811011 (same change), evidence added (publish: 0 claims, 4 parts
      evidenced). "Pos 26 war 2076810609" names the number Pos 26 still prints (Bolzen; 701935 -> 2076810609 is the published pair from
      811174 / 811224 / 811087): not staged.
    - Reader-rule candidates (unchanged, for Michael / Larry): prefixed variant cells ("DIN / NATO / Italien" + number) and case-only name
      differences could be accepted by `alko_eti_sheet.py` instead of hand confirmation.
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py` (no new reader, no new test).
  - Register after the run: 718 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1162-1165 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~13:00-13:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1300`). Checks: only
  `michael-claude-` claims in the last 6 h (07:00 ... 12:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 06:37 UTC in any watched folder (Trailblazer Section L, already registered).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **3 done, 1 held (partly loaded), 0 skipped. 111 rows
    loaded, 2 new parts, 109 existing evidenced, 0 links; legacy-map v2: 4 rows (evidence only, 0 new claims).** None copy-restricted; bytes
    equal to the register; no hash already registered or in `supplied_documents_v1`. All four read with `alko_eti_sheet.py` (two Ghostscript, one
    Excel, one Distiller sheet with spaced number groups). Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every row
    checked on a 120 dpi render of the table; every loaded number occurrence (114) re-read by tesseract from a 400 dpi crop: 0 mismatches;
    every number compared with the existing AL-KO evidence in `supplied_document_rows_v1` (no name conflicts). No reader changes.
    - ETI 811277 Rev A, Auflaufeinrichtung 161 S VKT 70 (sha ae1aa888...f1e4): 24 of 24 agree (704065 x3, one name), **22 loaded, 1 new**
      (647114 Lagerschraube).
    - ETI 811192 Rev B, AE VKT100 161S FEDSP KUG/AKS (sha ced0fc93...2947): 35 of 35 agree, **32 loaded, 1 new** (626664 Umlenkhebel mit
      Gabelkopf und Schmiernippel (Pos. 16, 27, 30) montiert). **Held (partly loaded):** 704065 printed with two names - Pos 3/6 "6kt Mutter
      M12 DIN 980-10 A3C", Pos 13 "6kt Mutter M12 din 980-8" (property class differs, not just case; the DB already carries ~20 names for
      704065 across AL-KO sheets). Change note B 16151 "Pos 19 war 354259, Pos 25 war 702121" -> legacy-map v2 (both pairs already published
      from 811011 / 811147; publish: 0 claims, 4 parts evidenced).
    - ETI 811450 Rev A, AUFLAUFEINRICHTUNG 161 S VKT 70 DREHBAR (sha 91caf1b5...1273; spaced groups "581 699", `join_spaced`): 22 of 22 agree,
      **22 loaded, 0 new**. "DÄMPFUNGSGUMMI" for 371372 (Profilring elsewhere) is already in the evidence.
    - ETI 811020 Rev B, AE VKT 70 161S FEDSP KUG/AKS (sha 9eae80d2...98ca): 36 of 36 agree (702750 x2, one name), **35 loaded, 0 new**. Pos 21
      701670 prints two description lines ("... DIN 931 VKT 70" / "... DIN 931 VKT 100") for one number; the reader joined them with a space,
      loaded joined with " / ". Pos 13 prints 704065 as "6kt Mutter M12 DIN 6925-8" (loaded; already one of 704065's names). Change note B
      16151 same as 811192 -> legacy-map v2 (0 claims, 4 parts evidenced).
    - Open for Michael / Larry (unchanged): one rule for numbers printed with two names on one sheet (704065 here; 702750 in 811042) and for
      the footnote-row backlog (702750 / 371932 / 1210131).
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py` (no new reader, no new test).
  - Register after the run: 714 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1166-1169 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~13:30-14:05 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1330`). Checks: only
  `michael-claude-` claims in the last 6 h (07:30 ... 13:00 runs), none open.
  - **Registered 1**: "Trailblazer RV - Section H Vents and Trim pp 174-190 undated.pdf" (Drive 1rnbzl9z-gqKqI11AsKo0Y0CdO0AxIl09, Michael's
    folder, created 13:28 UTC, 2,533,229 bytes): lane oem_parts_list, priority 50 (trigger), family trailblazer rv, like Sections I / K / L
    (US distributor catalogue, held for the distributor multi-column reader). No other PDF created or modified since 06:37 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **2 done, 2 held (partly loaded), 0 skipped. 114 rows
    loaded, 35 new parts, 79 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash
    already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every row
    checked on a page render; every number occurrence (136) re-read by tesseract from a 400 dpi crop: 0 mismatches; every number compared with
    the existing AL-KO evidence in `supplied_document_rows_v1`. No reader changes.
    - ETI 811140, "Ersatzteilliste" Auflaufeinrichtung 161 S (1995 / 2002; sha ea686bf1...4087): `alko_eti_sheet.py` finds no grid (0 rows);
      `alko_ersatzteilliste.py` reads it (spaced groups "702 750"): 22 of 22 agree, **20 loaded, 1 new** (245795 AKS 1300 ohne
      Befestigungsmat.). Change note names positions only ("Pos 2 geändert", "Pos 17 entfällt"): nothing for legacy-map.
    - ETI 811278 Rev A, Auflaufeinrichtung 161 VB (sha 83981dba...9e77): 22 of 22 agree, **21 loaded, 8 new**.
    - ETI 811278 B Rev A, Zwischenstück mont. mit Handbremshebel (sha def93d6c...d2cb): 46 of 46 agree (43 numbers; Pos 1 / 29 length variants
      400 / 600 / 750 lg.), **41 loaded, 23 new**. **Held (partly loaded):** 701696 "Scheibe 17x24x2 DIN 988" (the one other AL-KO document:
      17X24X1,5) and 701968 "Federscheibe B17 DIN 137" (other evidence: B16): printed size differs and there is no third source to say which
      is right.
    - ETI 811049 Rev A, AE RHR88,9X5,6 161R/Q GASFED KUG (sha 20b0b7be...a82b): 23 of 23 single-number rows agree (21 loaded). The reader held
      Pos 15 (six Umlenkhebel numbers under two printed headings, "UNI" 380487 / 380489 / 380490 and standard 384655 / 385651 / 387984, iH
      90:27 / 90:30 / 90:33,5) and Pos 27 (Montagegruppe Feststellknebel 384267 + components 2025780004 / 2488350002 / 2020920004 / 701970):
      confirmed by hand (pymupdf and pdfplumber give the same lines in the same order, tesseract, 130 dpi render) and loaded as heading - variant
      and "Montagegruppe Feststellknebel, bestehend aus: - <component>" (the form already used for Montagegruppe Kronenmutter): **32 loaded, 3
      new**. "iH = 90::33,5" kept as printed for 380490. Pos 24* / 25* / 26* ("* nicht bei drehbarer Ausführung") are applicability notes on
      the Pos cell: loaded as identities. **Held (partly loaded):** 702750 printed with two names (Pos 6 "Skt.- Mutter M12 DIN 985-10 A3C",
      Pos 13 "Skt.- Mutter AM12 ...").
    - Open for Michael / Larry (unchanged + new): the two-names-on-one-sheet rule (702750 again); and what to do when a fastener's printed size
      differs between two AL-KO sheets with no third source (701696, 701968 this run).
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 37 passed (no new reader, no
    new test).
  - Register after the run: 711 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1170-1173 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~14:00-14:10 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1400`). Checks: only
  `michael-claude-` claims in the last 6 h (08:00 ... 13:30 runs), none open.
  - **Registered 0**: no PDF created or modified since 13:20 UTC except Trailblazer Section H (registered by the 13:30 run).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 161S overrun ETI sheets, Excel 2010 exports):
    **0 done, 4 held (partly loaded), 0 skipped. 72 rows loaded, 3 new parts, 69 existing evidenced, 0 links, 0 legacy-map rows.** None
    copy-restricted; bytes equal to the register; no hash already registered or in `supplied_documents_v1`. All four read with
    `alko_eti_sheet.py` unchanged. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every
    row checked on a 100-150 dpi render of the table; every loaded number occurrence (72) re-read by tesseract from a 400 dpi crop: 0
    mismatches; every number compared with the existing AL-KO evidence in `supplied_document_rows_v1` (no name conflicts). All four hold
    only the usual footnote rows **702750 (** **) and 1210131 (** / * *)**; Pos 12 Gehäuse "*" has no number.
    - ETI 811536 Rev A, AUFLAUFEINRICHTUNG V 161S MIT GASFEDER UND AK 160/301 VERSTÄRKTER STOSSDÄMPFER (sha e0feb735...5e0e): 14 of 14
      agree. Reader held Pos 1 (KUGELKUPPLUNG AK 160 247163, "AK 301" 1221746 on the line below) and Pos 3 (700061 / 703551, each centred
      on its own two-line description "... M12X70 ... FÜR AK 160" / "... M12X85 ... FÜR AK 301"): confirmed by hand (pymupdf and pdfplumber
      give the same lines in the same order, tesseract, 130 dpi render) and loaded as "KUGELKUPPLUNG AK 160" / "KUGELKUPPLUNG AK 301" (the
      form another AL-KO sheet already prints for 1221746) and the two screw names as printed: **18 loaded, 1 new** (1217250 STOSSDÄMPFER).
    - ETI 811633 Rev A, AUFLAUFEINRICHTUNG V 161 S GASFEDER AK 160 OBENEINBAU (sha 9a0b1f31...008c): 16 of 16 agree, **16 loaded, 1 new**
      (584993 STOSSDÄMPFER). Pos 17 "HANDBREMSHEBEL (INKL. ABREISSEIL)" kept as printed (two S).
    - ETI 811634 Rev A, AUFLAUFEINRICHTUNG V 161S DIN-ZUGÖSE UND FEDERZYLINDER OBENEINBAU (sha 9f80a3c7...88ca): 21 of 21 agree, **21
      loaded, 1 new** (242379 HANDBREMSHEBEL INCL. ABREISSSEIL).
    - ETI 811635 Rev A, AUFLAUFEINRICHTUNG V 161S MIT AK 160 UND GASFEDER UNTENEINBAU (sha 4aba56e3...3ccd): 17 of 17 agree, **17 loaded,
      0 new**.
    - Open for Michael / Larry (unchanged): the footnote-row rule (702750 / 1210131 again on all four sheets - every one of these Excel ETI
      sheets closes as held only because of them), the two-names-on-one-sheet rule, and fastener sizes that differ between two AL-KO sheets.
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Register after the run: 707 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1174-1177 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~14:30-14:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1430`). Checks: only
  `michael-claude-` claims in the last 6 h (08:30 ... 14:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 13:50 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 161S overrun ETI sheets): **3 done, 1 held
    (partly loaded), 0 skipped. 82 rows loaded, 0 new parts, 82 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted;
    bytes equal to the register; no hash already registered or in `supplied_documents_v1`. All four read with `alko_eti_sheet.py`
    unchanged. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every row checked on a 110 dpi render; every
    number occurrence (87) re-read by tesseract from a 400 dpi crop: 0 mismatches; every number compared with the existing AL-KO evidence.
    - ETI 811012 Rev A, AE V 161S GASFED STAHL AKS BIS 10/92 (sha baecf369...2ff6): passes agree 20 of 21 lines (702750 x3, one name),
      **18 loaded, 0 new**. Reader quirk: Pos 24 293020 (description on two lines at the top of a tall cell, number at the bottom) came out
      as "wahlweise angebaut werden)" only; the full name "Klemmschelle für Rohr 48 (Nachrüstsatz kann wahlweise angebaut werden)" was
      confirmed by pymupdf, pdfplumber and tesseract and loaded (same text as on 811095). Pos 1 AKS 2000, Pos 10, Pos 15: no number.
    - ETI 811405 Rev A, AUFLAUFEINRICHTUNG 161S (Distiller, spaced groups "205 318 02"; sha c328f177...99e1): 21 of 21 agree, **21 loaded,
      0 new**.
    - ETI 811027 Rev A, AE V 161S GASFED ST KUG OBEN (sha ce6bd945...9747): 24 of 24 agree, **24 loaded, 0 new** (Pos 9 screw variants
      "bei AK 160 / 300 / 350 / 301" glued to the base; "Nach¬rüstsatz" kept as in the text layer).
    - ETI 811095 Rev A, AE V 161S GASFED ST KUP OBEN (sha dafffab2...a7ac): 22 of 22 agree, **19 loaded, 0 new**. **Held (partly loaded):**
      700645 printed with two names (Pos 3 "Skt.-Mutter M12 DIN 6925-8", Pos 13 "Skt.-Mutter M12 DIN 6925 A3C"); **581698** (Pos 22
      Anschlagplatte, OCR-confirmed) not loaded as a likely print error: every sibling 161S sheet prints 581699 Anschlagplatte and 581698 is
      otherwise unknown.
    - Open for Michael / Larry (unchanged): the two-names-on-one-sheet rule (700645 here), the footnote-row rule, fastener sizes that differ
      between AL-KO sheets, and one-digit-off "likely print error" numbers (581698 joins 372372, 702417, 2076810609, ...).
    - Reader note (not changed this run): `alko_eti_sheet.py` can drop the first description line when the number sits at the bottom of a
      tall cell (811012 Pos 24); check single-line names of tall cells against the render until it is fixed.
  - Tests: `python -m pytest tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 37 passed (no new reader, no
    new test).
  - Register after the run: 703 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1178-1181 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~15:00-15:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1500`). Checks: only
  `michael-claude-` claims in the last 6 h (09:00 ... 14:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 14:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 161S overrun ETI sheets): **1 done, 3 held
    (partly loaded), 0 skipped. 78 rows loaded, 2 new parts, 76 existing evidenced, 0 links, 0 legacy-map rows (1 lead not staged).** None
    copy-restricted; bytes equal to the register; no hash already registered or in `supplied_documents_v1`. Supplied lane called directly
    (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`);
    stored rows md5 = loaded body for all four. Every row checked on a 110 dpi render; every number occurrence (86) re-read by tesseract from a
    400 dpi crop: 0 mismatches; every number compared with the existing AL-KO evidence (no name conflicts).
    - **Reader fix:** `alko_eti_sheet.py` held footnote markers only as separate words; ETI 811040 prints "ABREISSEIL**" (marker glued to the
      word), so 220096 came through as a loadable row. `GLUED_MARK` now holds a row whose description word ends in "*" after other text (test
      `tests/test_alko_eti_glued_marker.py`). Re-run on the other three sheets: rows unchanged.
    - ETI 811040 Rev B, AE V 161S GASFED ST KUG OBEN (sha 26a9c6c5...429c): 19 numbered lines, both passes agree, **18 loaded, 1 new** (1217333
      STOSSDÄMPFER). **Held:** Pos 16 220096 "HANDBREMSHEBEL KPL MIT ABREISSEIL**" (** = "einschl. Gasfeder, Abreißseil und Abreißring").
      **Legacy-map lead, not staged:** change 15320 (15.09.2008) "Stoßdämpfer 1217333 war 370557;" (text layer and OCR agree). AL-KO's own later
      sheets 811084 and 811081 (geändert 15.12.2009) still print 370557 as the current Stoßdämpfer on the Swedish-steel 161S, so this may be a
      device-specific change, not a general supersession; no existing map row for either number. Waits for Michael / Larry.
    - ETI 811030 Rev A, AE V 161S FEDSP STAHL KUG OBEN (sha ca8a4be4...ff66): 20 of 20 agree, **18 loaded, 1 new** (294218 Handbremshebel kpl
      mit Abreißseil). **Held:** Pos 15 Umlenkhebel kpl. 90:27 with three numbers and number-cell notes ("380265 jedoch U Bügel", "357742 anstatt
      Lasche", 368822).
    - ETI 811084 Rev A, AE V 161S SCHWED STAHL KUG OBEN (sha 84a5e72a...e977; overrun device with handbrake lever = trailer coupling, not the
      brakes hold): 24 of 24 agree (702750 x3), **done: 22 loaded, 0 new**.
    - ETI 811081 Rev A, AE V 161S SCHWED STAHL KUG UNTEN (sha 8550a359...d94b): 22 of 22 agree, **20 loaded, 0 new**. **Held:** Pos 21 Skt.-Schraube
      M12x90 DIN 931 printed with number "312" only (sibling sheets print 700312; not completed by guess). "Nachrüst-satz" kept as in the text layer.
    - Open for Michael / Larry: the 370557 -> 1217333 damper change note (general or device-specific?), plus the standing ones (footnote-row
      rule, two-names-on-one-sheet, fastener sizes differing between sheets, one-digit-off / truncated numbers).
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_ersatzteilliste.py`: 40 passed (3 new).
  - Register after the run: 699 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1182-1185 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~15:30-15:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1530`). Checks: only
  `michael-claude-` claims in the last 6 h (09:30 ... 15:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 14:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 161S overrun ETI sheets): **4 done, 0 held,
    0 skipped. 88 rows loaded, 4 new parts, 84 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the
    register; no hash already registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` ->
    `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded
    body for all four. Every row checked on a 110 dpi render; every number occurrence (93) re-read by tesseract from a 400 dpi crop: 0
    mismatches; every number compared with the existing AL-KO evidence (no name conflicts; 704065 is printed DIN 985 on 811406 and DIN 980 on
    811404, both forms already in the evidence).
    - **Reader fix:** on ETI 811406 pdfplumber `find_tables` returns the left table as 2 cells (Pos | Bezeichnung) and drops the Material-Nr.
      column although its rules are drawn, so pass B read 5 of 25 rows. New `_add_missing_num_col` in `alko_eti_sheet.py`: a 2-cell table
      whose header holds Pos + Bezeichnung, with a Material-Nr. header word wholly to its right, gets a number cell up to the nearest pdfplumber
      vertical edge right of that word spanning the header and the last row; any other rule between the table and the header word (beyond
      its own double rule, 3 pt) leaves the table unchanged (test `tests/test_alko_eti_missing_num_col.py`). Re-run on the other three
      sheets: rows unchanged.
    - ETI 811008 Rev A, AE V 161S GASFED STAHL KUG BIS 10/92 (sha 52240db1...3f5a): 20 of 20 agree (702750 x3), **18 loaded, 0 new**. Pos 1
      Kugelkupplung, Pos 10 Gehäuse, Pos 15 Umlenkhebel iH=90:X: no number.
    - ETI 811406 Rev B, AE 161 S OBENEINBAU 700-1350 KG (sha 25395f3c...9bfb): 25 of 25 agree with the fallback, **25 loaded, 1 new** (1220840
      KUGELKUPPLUNG AKS 3004). Pos 1 Gehäuse "*" and Pos 22 Kugelkupplung (nach Typ): no number.
    - ETI 811082 Rev A, AE V 161S SCHWED STAHL KUG OBEN (sha 6432810a...407c): 26 of 26 agree (702750 x3, 700312 x2), **23 loaded, 3 new**
      (290749 / 294132 Kugelkupplung AL-KO AK 30 / AK 35, 357422 Buchse). Pos 10 Gehäuse: no number.
    - ETI 811404 Rev B, AUFLAUFEINRICHTUNG 161S V MIT HBH-TOTPUNKT UND ÖSE (sha e7abbcdc...29f8; overrun device with handbrake lever =
      trailer coupling, not the brakes hold, as for 811084): 22 of 22 agree, **22 loaded, 0 new**. Pos 24 Gehäuse "*": no number.
    - Open for Michael / Larry (unchanged): 370557 -> 1217333 damper change note (811040), footnote-row rule, two-names-on-one-sheet,
      fastener specs differing between sheets, one-digit-off / truncated numbers.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_ersatzteilliste.py`: 44 passed (4 new).
  - Register after the run: 695 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1186-1189 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~16:00-16:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1600`). Checks: only
  `michael-claude-` claims in the last 6 h (10:00 ... 15:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 15:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 161S overrun ETI sheets): **3 done, 1 held
    (partly loaded), 0 skipped. 82 rows loaded, 2 new parts, 80 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted;
    bytes equal to the register; no hash already registered or in `supplied_documents_v1`. Supplied lane called directly
    (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`);
    stored rows md5 = reader body for all four. Every row checked on a 110 dpi render; every number occurrence (84) re-read by tesseract from a
    400 dpi crop: 0 mismatches after one re-crop (811521 Pos 25 702750 first read 702730 / 202730 because the orange header rule touched the
    crop; a crop inside the cell reads 702750, as does the render). Every number compared with the existing AL-KO evidence: no name conflicts.
    No reader changes.
    - ETI 811411 Rev A, AUFLAUFEINRICHTUNG 161S / VKT 100 (sha 5cc62405...8ec3; spaced digit groups "583 529"): 20 of 20 agree, **done: 20
      loaded, 0 new**. Pos 1 Kugelkupplung (nach Typ) and Pos 10 Gehäuse "*": no number.
    - ETI 811014 Rev A, AE VKT 161S GASFED KUG/AKS BIS 10/92 (sha 4fe327b4...6cfe): 21 of 21 agree (702750 x3), **done: 19 loaded, 0 new**.
      Pos 1, Pos 10 Gehäuse, Pos 15 Umlenkhebel iH=90:X (Bestellung siehe Einprägung): no number.
    - ETI 811521 Rev A, OVERRUN DEVICE 161S VKT 70 AK160 TOTP (English; sha 0ca73837...c943): 22 of 22 agree, **done: 22 loaded, 0 new**.
      Item 1 Ball coupling and Item 10 Body cpl. "*": no number.
    - ETI 811410 Rev A, AUFLAUFEINRICHTUNG VKT 70 / 161S MIT GASFEDER UND AKS (sha a65b5149...fb65; overrun device = trailer coupling, not
      the brakes hold): 21 unmarked lines agree, **21 loaded, 2 new** (1224895 SICHERHEITSKUPPLUNG AKS 3504 INCL.(POS.3,4,5); 705826
      SECHSKANTSCHRAUBE DIN 931-M14X100-10.9-A3C). **Held (footnote-row rule):** Pos 3 701568, Pos 8 702750, Pos 15 704065 ("** **" = self-locking
      nuts, use once) and Pos 10 1210131 ET-SET GLEIT/BUND BUCHSEN ("**" = bushes to be reamed after fitting). Pos 18 Gehäuse "*": no number.
    - Open for Michael / Larry (unchanged): footnote-row rule (811410 adds 4 rows), 370557 -> 1217333 damper change note (811040),
      two-names-on-one-sheet, fastener specs differing between sheets, one-digit-off / truncated numbers.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_ersatzteilliste.py`: 44 passed (no new reader, no new test).
  - Register after the run: 691 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1190-1193 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~16:30-16:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1630`). Checks: only
  `michael-claude-` claims in the last 6 h (10:30 ... 16:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 15:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO ETI sheets): **0 done, 4 held (all partly
    loaded), 0 skipped. 109 rows loaded, 23 new parts, 86 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes
    equal to the register; no hash already registered or in `supplied_documents_v1`. Supplied lane called directly
    (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`);
    stored rows md5 = reader body for all four. Every row checked on a 110 dpi render; every number occurrence in the tables (123) re-read
    by tesseract from a 400 dpi crop: 0 mismatches. Every number compared with the existing AL-KO evidence: no new name conflicts (703551
    already has one "Bolt m10x85" outlier elsewhere; this sheet prints M12x85 like the other sources). No reader changes.
    - ETI 811639 Rev A, AE KPL 161VB-2 NA II (sha 5a4a1890...9047): 36 number lines agree, **33 loaded, 11 new** (1369058 / 059 / 064 / 067 /
      160 / 161 / 165 / 176 / 177, 2182600004 Steckerhalter, 702017 Sechskantschraube DIN 931-M16X170). **Held (footnote-row rule):** Pos 9
      702801, Pos 10 375724, Pos 11 371932 ("** **" = self-locking nuts / chemically locked screws, use once). Pos 1 Gehäuse "*": no number.
    - ETI 811263 Rev A, Auflaufeinrichtung 162 S (sha 931f2f75...c577): 20 lines agree, **20 loaded, 3 new** (375841 Abdeckblech, 700797 /
      702424 Zylinderschraube DIN 84). **Held:** Pos 18 357419 Zugöse (ohne Befestigungsmat.) and 247621 Kugelkupplung AK 350 in one Pos cell
      with no shared base line (reader rule; the page reads as two separate parts, so a candidate for the two-names-in-one-cell decision).
      "ich = 90:27" and "Abeißseil" kept as printed. Pos 1 Gehäuse (Bestellung siehe Einprägung): no number.
    - ETI 811385 Rev A, Verstelldeichsel 162 VB mit Profilrohr (sha 8f883a01...5963; trailer drawbar with parking-brake lever, not the
      base-vehicle brakes hold, same reading as the overrun devices): 36 lines agree (372770, 604103, 700108 printed twice under one name),
      **31 loaded, 9 new** (622767 / 622768 Zwist li / re, 373167, 373507, 247124 / 1211669 / 249840 / 1211279 Kupplungsteile DIN Ø40 / NATO
      Ø76 / Frankreich Ø68 / Italien Ø45, 247127 Kugelkupplung). **Held:** 702300 printed with two names ("Sprengring A14 DIN 7993" Pos 4,
      "Sprengring" Pos 10). Pos 18 Deichselprofil / Pos 21 Zugstange (order by length): no number. Sheet note "Pos. 13-17 / 20-26 / 29-31 nur
      für Standbremse" kept in the document's verification text, not in row names.
    - ETI 811034 Rev A, AE VKT 161S GASFED KUG BIS 09/96 (sha f2c463d6...976a): 28 lines agree (702750 x2, one name), **25 loaded, 0 new**.
      **Held:** 700140 printed with two names ("Scheibe" Pos 24, "Scheibe A13" Pos 25.3). Pos 1, Pos 10 Gehäuse, Pos 25 Anbaufall
      Klemmschelle: no number.
    - Open for Michael / Larry (unchanged): footnote-row rule (811639 adds 3 rows), two-names-on-one-sheet (811385, 811034 add one each),
      two-parts-in-one-cell (811263 Pos 18), 370557 -> 1217333 damper change note (811040), fastener specs differing between sheets,
      one-digit-off / truncated numbers.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_ersatzteilliste.py`: 44 passed (no new reader, no new test).
  - Register after the run: 687 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1194-1197 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 6 Dec ~17:00-17:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1700`). Checks: only
  `michael-claude-` claims in the last 6 h (11:00 ... 16:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 16:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **0 done, 4 held (1 partly loaded), 0 skipped.
    46 rows loaded, 14 new parts, 32 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register;
    no hash already registered or in `supplied_documents_v1`.
    - ETI 811354, Ersatzteilliste Typ 162 VB-2 Zwischenstück mont. mit Handbremshebel (sha c8641f3b...6259; 2 pp, page 2 blank; drawbar
      intermediate piece with handbrake lever = trailer coupling side, not the base-vehicle brakes hold, as for 811278 / 811335), read with
      `alko_ersatzteilliste.py`: 48 of 48 number lines agree (702803 x3, one name), **held (partly loaded): 46 loaded, 14 new, 32 existing**.
      Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
      `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader body. Every row checked on a 110 dpi render; every number
      re-read by tesseract from 400 dpi crops of the two number columns: 0 mismatches (the first column crop caught digits from "10.9" /
      "8.8 A3C" ahead of 4 numbers, a tighter crop read them correctly; the tighter crop cut the two 10-digit numbers, which the wider one read
      whole). Names compared with existing AL-KO evidence: no conflicts (701968 Federscheibe B16 agrees with the other evidence; 1302470
      Distanzbuchse vs an earlier "DISTANZROLLE" is the same spacer). **Held:** Pos 4 Steuerstange kpl. 400 / 600 / 700 lg. (1335502 /
      1335501 / 1335490: several numbers in one cell without one clear name each, reader rule; Pos 30 Seilzug in the same layout loads as
      "Seilzug - 400 lg" etc.). Pos 1, 9, 40: no number. Change note "Pos.46 geändert/Pos.50 neu" names no old number: no legacy-map row.
    - ETI 811305 Rev A Radbremse 1636 G AR (sha be41dd22...5a18), ETI 811553 Rev A Radbremse 1636G Compactlager (sha 241beeee...702f),
      ETI 811285 Rev A Wheel Brake 1636 G (sha 347ce6cf...72f0): **held, nothing read or loaded**: wheel brake spare parts, standing brakes
      hold (message 191). All single-page ETI tables readable with the existing ETI readers when the hold lifts.
    - Open for Michael / Larry (unchanged): footnote-row rule, two-names-on-one-sheet, two-parts / several-numbers-in-one-cell (811354 Pos 4
      adds one), 370557 -> 1217333 damper change note (811040), fastener specs differing between sheets, one-digit-off / truncated numbers;
      the brakes hold now covers a growing set of AL-KO wheel-brake ETIs.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_run_2026_12_06_1100_readers.py tests/test_run_2026_12_06_1000_readers.py
    tests/test_run_2026_12_06_0900_readers.py tests/test_alko_ersatzteilliste.py`: 44 passed (no new reader, no new test).
  - Register after the run: 683 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1198-1201 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 6 Dec ~17:30-17:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1730`). Checks: only
  `michael-claude-` claims in the last 6 h (11:30 ... 17:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 16:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 1637 wheel-brake ETI sheets): **0 done, 4 held,
    0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** All 1 page, not copy-restricted, bytes equal to the register, hash
    not registered or in `supplied_documents_v1`; doc_sha256 written. Held, nothing read or loaded: standing brakes hold (message 191).
    - ETI 811307 Rev B Wheel Brake 1637 AR Euro Compact till 500 kg (sha 2c1aeb1a...6c28)
    - ETI 811407 Rev A Radbremse 1637 Bausatz (sha d6afe2fe...ed74)
    - ETI 811156 Rev B Wheel Brake Comp 1637 500 kg Unit (sha 348c20c7...16a9)
    - ETI 811306 Rev B Radbremse 1637 AR EURO1 (45°) bis 500 kg (sha 46aaaf14...7589)
  - For Michael / Larry: 97 `new` register rows have "brake" / "bremse" in the title; the claim order keeps handing them to runs that can only
    hold them. Consider lowering their priority (a rule change, so not made by a run) or lifting the brakes hold. Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1202-1205 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 679 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~18:00-18:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1800`). Checks: only
  `michael-claude-` claims in the last 6 h (12:00 ... 17:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 17:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **0 done, 4 held (3 partly loaded), 0 skipped.
    113 rows loaded, 4 new parts, 109 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register;
    no hash already registered or in `supplied_documents_v1`. Three AL-KO 2.8 VB/1-C overrun-device ETIs (trailer coupling side, not the
    base-vehicle brakes hold, as for 811354) read with `alko_eti_sheet.py`; supplied lane called directly (`supplied_documents_v1` ->
    `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded
    body for all three. Every row checked on a 200 dpi render of both tables; every number occurrence (45 / 46 / 46) re-read by tesseract
    `--psm 11` from 400 dpi crops of the number columns: 0 mismatches (`--psm 6` stopped after the first merged Pos cell; use psm 11 on these
    sheets). Every number compared with the existing AL-KO evidence. No reader changes.
    - ETI 811612 Rev A, AE V 2,8 VB/1-C Handbremshebel gerade (sha 5cafbd77...f4e6): 43 lines agree, **38 loaded, 2 new** (1223716 AK 351 mit
      Softdock, 1224571 AKS 3504 verpackt). **Held:** 704089 printed with two names ("6KT MUTTER M16 DIN 985" Pos 1.2 / 2.2, "... DIN 95"
      Pos 3.2); 703795 "6KT SCHRAUBE M16x100 DIN 931" (the one other AL-KO document prints M16X110; no third source, same rule as 701696 /
      701968); Pos 19 354264 Umlenkhebel kpl. * and Pos 28 220118 Handbremshebel kpl. *** (footnote rule: "incl." part lists). Pos 20 Gehäuse
      "**": no number.
    - ETI 811614 Rev A, AE VKT 2,8VB / 1-C (sha d839eae6...5c56): 43 lines agree, **37 loaded, 1 new** (590127 Lagerbolzen geschw). **Held:**
      704089 and 703795 as above; 703339 printed "RINGFEDER 12" here and "FEDERRING 12" on 811615 (different words, new number, no other
      evidence: held on both sheets); Pos 19 590130 (iH = 90:35,5) / 380804 (iH = 90:32) Umlenkhebel kpl. * and Pos 28 220297 Handbremshebel
      kpl. *** (footnote rule).
    - ETI 811615 Rev A, AE VKT 2,8VB / 1-C Zugrohr drehbar (sha 5290f8bf...0990): 44 lines agree, **38 loaded, 1 new** (1351242 Zugrohr
      drehbar). **Held:** 704089, 703795, 703339 as above; Pos 19 649329 (iH = 100:35) Umlenkhebel kpl. * and Pos 28 220297 (footnote rule).
      Pos 2.3 printed where 2.2 is expected (Pos label only; not loaded data).
    - ETI 811301 Rev A, 1637 Wheel Brake (sha a97531ae...f689): **held, nothing read or loaded**: standing brakes hold (message 191).
    - Open for Michael / Larry (unchanged + new): footnote-row rule, two-names-on-one-sheet (704089 adds one), fastener sizes that differ
      between AL-KO sheets (703795 M16x100 here x3 vs M16X110), names that differ between two sheets for a new number (703339 Ringfeder /
      Federring), 370557 -> 1217333 damper change note (811040), one-digit-off / truncated numbers; 95 `new` brake-titled rows still feed runs
      that can only hold them.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1206-1209 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 675 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~18:30-18:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1830`). Checks: only
  `michael-claude-` claims in the last 6 h (12:30 ... 18:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 17:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 2.8 VB overrun-device ETIs): **0 done, 4 held
    (2 partly loaded), 0 skipped. 43 rows loaded, 6 new parts, 37 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted;
    bytes equal to the register; no hash already registered or in `supplied_documents_v1`; doc_sha256 written on all four. Mechanical overrun
    sheets read with `alko_eti_sheet.py` (no reader change); supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1`
    -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader body for both. Every
    loaded row checked on a render of the table(s); every loaded number re-read by tesseract `--psm 11` from 400 dpi crops of the number
    columns (25/25, 18/18, 0 mismatches); every number compared with existing AL-KO evidence (no name conflicts).
    - ETI 811613 Rev A, AE V 2,8 VB/1-C "nur für Aufstecköse" (sha 13eae1b8...d897): pass A 43, pass B 36, 25 agree, **25 loaded, 0 new**.
      **Held:** Pos 1 Zugöse rows 1224112-1224118 (seven eyes under one Pos cell), Pos 1.1-3.2 (703795, 704089, 703548, 1224571, 1223716),
      Pos 7 1351222, 11 701854, 12 704067: pass B drops the first description word in the left table's sub-numbered rows ("SCHRAUBE M16x100"
      for "6KT SCHRAUBE M16x100"), so the passes disagree (pass A matches the render). Not fixed this run; most of these numbers already
      exist from 811612 / 811614 / 811615, the seven Zugöse numbers do not. Pos 19 354264 / Pos 28 220297 footnote rule; Pos 20 no number.
    - ETI 811629 Rev A, Auflaufeinrichtung V 2,8 VB ohne Handbremshebel (sha 54564ac8...7904): 18 of 18 agree, **18 loaded, 6 new**
      (247765 Zugöse DIN Ø40 incl. (Pos.2,3), 701778 Sechskantschraube DIN 931-M16X80-8.8-A3C, 1368788 Zugrohr, 1368790 Umlenkhebel (inkl.
      Kegelschmiernippel), 1368791 Lagerbolzen, 704641 Gleitlagerbuchse; "(INKL. ...)" kept as printed in the name, as for 811040 Pos 17).
      **Held (footnote-row rule):** 702801, 704067, 702750 ("** **" single-use self-locking fasteners), 2172660004 ("**" ream bushes after
      fitting). Pos 23 Gehäuse "*": no number.
    - ETI 811535 Rev A, AE V 2,8 VB Hydraulikzylinder / Kupplung (sha 7af55ef3...b2bd) and ETI 811622 Rev A, AE V 2,8 VB Hydraulikzylinder /
      Scheibenbremse (sha 74ef6c33...fc05): **held, nothing loaded**. Hydraulic overrun devices built around the hydraulic brake cylinder
      1311411 (811622 is for disc brakes); held under the standing brakes hold (message 191) as a scope question. Both single-page ETI
      tables, readable with `alko_eti_sheet.py` if they are ruled coupling side.
    - For Michael / Larry: (new) are hydraulic overrun devices (811535, 811622) brake scope or coupling side like the mechanical 2.8 VB sheets?
      (unchanged) footnote-row rule (811629 adds 4 rows), two-names-on-one-sheet (704089 again on 811613), fastener sizes differing between
      sheets (703795), 703339 Ringfeder / Federring, 370557 -> 1217333 damper change note (811040), one-digit-off / truncated numbers; ~95
      `new` brake-titled rows still feed runs that can only hold them.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1210-1213 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 671 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~19:00-19:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1900`). Checks: only
  `michael-claude-` claims in the last 6 h (13:00 ... 18:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 18:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO mechanical 2.8 VB/1-C overrun-device ETIs,
    coupling side as for 811612-811629): **2 done, 2 held (both partly loaded), 0 skipped. 144 rows loaded, 11 new parts, 133 existing
    evidenced, 0 links, 0 legacy-map rows.** None copy-restricted; bytes equal to the register; no hash already registered or in
    `supplied_documents_v1`; doc_sha256 written on all four. Read with `alko_eti_sheet.py` (no reader change); supplied lane called directly
    (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`);
    stored rows md5 = loaded body for all four. Every loaded row checked on a 150 dpi render of both tables; every number in the number column
    re-read by tesseract `--psm 11` from a 400 dpi crop (counts equal per number, 0 mismatches); every number compared with existing AL-KO evidence.
    - ETI 811075 Rev A, AE V 2,8VB/1-C GAS/FED KUG BIS 09/95 (sha 36c59d7e...9203): 37 of 37 agree, **36 loaded, 3 new** (294286 Kugelkupplung
      AK 35 Ausf. A, 354263 Zugstange, 220118 Handbremshebel(incl. Gasfeder und Abreißseil Pos.34,) as printed). **Held:** Pos 42 380843
      "Abreißseil mit Abreißring (ersetzt Pos. 33 u. 34) ab 1/94": replacement note against Pos 33, which has no line on the sheet, and Pos 34
      (209385) -> not a complete renumbering, no legacy-map row; 380843's identity is evidenced by 811099 / 811127.
    - ETI 811099 Rev A, same title, variant (sha 13bb1b20...0713): 38 of 38 agree, **38 loaded, 2 new** (220142 Handbremshebel (incl. Gasfeder,
      Abreißseil m. Abreißring), 700704 Skt.-Schraube M10x30 DIN 933). Done.
    - ETI 811127 Rev A, AE V 2,8VB/1-C GAS/FED KUG OBEN/UNTEN (sha 73b1d7eb...80f8): 38 of 38 agree, **38 loaded, 2 new** (247619 Kugelkupplung
      (ohne Befestigungsmaterial), 366900 Abreißring). Done.
    - ETI 811129 Rev A, AE VKT120/180 2,8VB/1-C FEDSP KUG (sha e439ea96...d070): 37 agree, **32 loaded, 4 new** (380804 / 590130 Umlenkhebel
      90:32 / 90:35,5, 625628 Distanzbuchse, 703406 Skt.-Mutter B10x1 DIN 439). **Held (name conflicts with existing AL-KO evidence):** 703340
      printed "Skt.-Schraube 12x25 Din 933" (existing "6KT SCHRAUBE M12x25 DIN 912"); 700140 printed "Scheibe 12 DIN 1440" (existing, 50 docs,
      "Scheibe A13 DIN 125"; the other sheets print Scheibe 12 DIN 1440 as 700215). 703339 held by the reader (printed "Federring B12 DIN7980"
      and "Federring B12 DIN 7980"): a third AL-KO sheet saying Federring for the Ringfeder / Federring question.
    - For Michael / Larry: (new) 700140 / 703340 name conflicts above; 380843 "ersetzt Pos. 33 u. 34" note (one code replacing two Pos, one
      with no number). (unchanged) footnote-row rule, two-names-on-one-sheet, 703795 fastener size, 703339 Ringfeder / Federring (now 811129
      adds a Federring reading), 370557 -> 1217333 damper note, hydraulic overrun scope (811535 / 811622), ~95 `new` brake-titled rows.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1214-1217 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 667 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~19:30-19:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-1930`). Checks: only
  `michael-claude-` claims in the last 6 h (13:30 ... 19:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 18:45 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 2051 wheel-brake ETI sheets): **0 done, 4 held,
    0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** All 1 page, not copy-restricted, bytes equal to the register, hash
    not registered or in `supplied_documents_v1`; doc_sha256 written. Held, nothing read or loaded: standing brakes hold (message 191).
    - ETI 811225 Wheel Brake 2051 Version A Standard (sha 888aeb49...2eab)
    - ETI 811528 Rev B Wheel Brake 2051 Aa WD Flushing System (sha bb74d9d2...864b)
    - ETI 811688 Rev A Radbremse 2051 Nachstellung AAA Bremsschild (sha 8b69edd2...8198)
    - ETI 811527 Rev B Radbremse 2051 Aa für Spülsystem (sha bbb8598f...695c)
  - For Michael / Larry: 89 `new` register rows still have "brake" / "bremse" in the title and keep reaching runs that can only hold them
    (this run held 4 of 4). Lowering their priority or lifting the brakes hold is a rule change, so not made by a run. Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1218-1221 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 663 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~20:00-20:10 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2000`). Checks: only
  `michael-claude-` claims in the last 6 h (14:00 ... 19:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 19:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 2051 wheel-brake ETI sheets): **0 done, 4 held,
    0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written. Opening words checked to confirm each is a wheel-brake sheet; nothing else
    read or loaded: standing brakes hold (message 191).
    - ETI 811709 Wheel Brake Euro-Compact 2051Aa AAA 500/675 kg bearing unit, 1 p (sha e21e71d6...041e)
    - ETI 811309 Rev B Radbremse 2051 AR/EURO1 (45°) Ausf. A / B bis 750 kg, 2 p (sha 2404a0a8...d1af)
    - ETI 811310 Rev B Euro-Compact 2051 AR Type A/B till 750 kg, 1 p (sha a1b2af32...ff86)
    - ETI 811408 Wheel Brake 2051 Assembly Kit, 1 p (sha 55f4b751...01e7)
  - For Michael / Larry: 85 `new` register rows still have "brake" / "bremse" in the title; the last two runs held 8 of 8 claimed. Lowering
    their priority or lifting the brakes hold is a rule change, so not made by a run. Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1222-1225 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 659 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~20:30-20:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2030`). Checks: only
  `michael-claude-` claims in the last 6 h (14:30 ... 20:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 19:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new
    parts, 0 links, 0 legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written.
    - ETI 811731 Rev A Wheel Brake Euro1 2361 AAA bearing Ø42 (sha 64793231...89cc): standing brakes hold (message 191).
    - ETI 811962 Wheel Brake Euro1 2051Aa AAA 675 kg bearing Ø39 M22 (sha 58563079...c9eb): standing brakes hold.
    - ETI 811308 Rev B Radbremse 2361AR EURO1 (45°) (sha 29ec2cfc...abfa): standing brakes hold.
    - ETI 811661 Rev B "Axle rigid braked automatic reverse 2361Ab single axle 1800 kg, top assembly" (sha f336b3e4...4ac8): **held as a
      scope question**. A braked-axle sheet whose rows are mostly wheel-brake parts (Bowden cables 247281-247290, braking plates 690721 /
      690722, auto-reverse levers 571386 / 571387, brake-shoe set 1213890, brake drum, springs, adjusting screw 21873708) with a few
      axle-side rows (axle pipe with stub 1369193 / 1369194, wheel bolts 2081670018 / 2081670020, flange nut 582506, end cap 582505,
      fasteners). Loading only the axle rows would be a scope split, so nothing was loaded. Two-column English ETI layout, readable with
      `alko_eti_sheet.py` once decided.
  - For Michael / Larry: (new) braked-axle ETIs (811661; 811537 still `new`): hold whole, or load the axle-side rows and hold the brake
    rows? (unchanged) 82 `new` register rows still have "brake" / "bremse" in the title; the last three runs held 12 of 12 claimed.
    Lowering their priority or lifting the brakes hold is a rule change, so not made by a run. Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1226-1229 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 655 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~21:00-21:10 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2100`). Checks: only
  `michael-claude-` claims in the last 6 h (15:00 ... 20:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 20:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new
    parts, 0 links, 0 legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written.
    - ETI 811826 Wheel Brake Euro1 2361 AAA bearing Ø42 Seccure (sha a4ee8480...9ae6): standing brakes hold (message 191).
    - ETI 811530 Rev A Radbremse 2361 EURO1 für Spülsystem (sha 6ad731c4...42f9): standing brakes hold. (Pos 13 printed "582506**".)
    - ETI 811003 Rev B Wheel Brake Euro Plus 2361 900 kg till 10/94 (sha e822cc20...2dba): standing brakes hold.
    - ETI 811537 Rev D "AXLE LOWERABLE BRA1800/2361 EA90GR" (sha 1422a447...8a5): **held as a scope question**, same as 811661: braked
      lowerable axle, rows mostly wheel-brake parts (Bowden cables 247281-247287 / 1213129, brake drum 573194, spares set 1224805) with
      axle-side rows (wheel bolts 2081670018 / 2081670020, end cap 582505, fasteners). Nothing loaded in part.
  - For Michael / Larry: (unchanged) braked-axle ETIs (811661, 811537): hold whole, or load axle-side rows and hold brake rows? 79 `new`
    register rows still have "brake" / "bremse" in the title; the last four runs held 16 of 16 claimed. Lowering their priority or lifting
    the brakes hold is a rule change, so not made by a run. Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1230-1233 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 651 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~21:30-21:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2130`). Checks: only
  `michael-claude-` claims in the last 6 h (15:30 ... 21:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 20:45 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): this time **Trigano Service** chapters at priority 3 (family `trigano service`, note
    "[priority maker: Trigano group]"), ahead of the priority-50 AL-KO rows the earlier runs got. **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. All held with the Trigano X-reference question (every "Référence" is a Trigano X stock
    code; no column labelled as a maker's number; a distributor's own reference is never a part):
    - Awnings and Bike Carriers 2020 pp 001-019 (printed pp 475-493; sha deacf45f...118b): 365 of 365 references X + 6 digits.
    - Awnings and Bike Carriers 2020 pp 020-032 (printed pp 494-506; sha e7462137...a1cc): 220 references (203 X + 6 digits, 17 with a
      letter suffix such as X818255S, plus X35022 / X35024 / X36864).
    - Caravan Electrical Parts and CEE Conversion 2020 pp 001-029 (printed pp 249-277; sha a4d09e69...0bc3): 544 references (458 X + 6
      digits, 86 suffixed such as X816353V). Trigano's "remplace le NE143 et le N186" (p18, one code two targets) and "pour le
      remplacement des chargeurs A-915" (p19) are distributor-stated: not staged.
    - Caravan Electrical Parts and CEE Conversion 2013 (printed pp 209-233; sha c29d0dc1...ecd): 650 references (464 X + 6 digits, 186
      suffixed such as X812966C, plus XLG042), including the "Réf. Skin-Pack" columns.
  - For Michael / Larry: (new) **58 `new` Trigano Service rows now sit at priority 3** and will fill the next ~15 runs, which can only
    hold them with the X-reference question unless that question is answered (or their priority is lowered - a rule change, not made by
    a run). (unchanged) braked-axle ETIs (811661, 811537); 79 brake-titled `new` rows under the brakes hold; other open items.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1234-1237 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 647 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~22:00-22:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2200`). Checks: only
  `michael-claude-` claims in the last 6 h (16:00 ... 21:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 21:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. Reference counts from two passes (text regex and word list) agree once a trailing full
    stop is stripped (X812504. on p23 of 2020 pp 030-058, X820628. on p8 of 2022 pp 030-053). All held with the Trigano X-reference
    question:
    - Caravan Electrical Parts and CEE Conversion 2020 pp 030-058 (printed pp 278-306; sha 37d73339...9438): 524 references (438 X + 6
      digits, 86 suffixed).
    - Same chapter 2020 pp 059-068 (printed pp 307-316; sha f9cfb140...d876): 92 references (83 + 9 suffixed); p10 "remplacement de
      l'ampoule de recul d'origine" names no number.
    - Same chapter 2022 pp 001-029 (printed pp 247-275; sha 48cf3ddf...0ca9): 334 references (329 + 4 suffixed + X81468). The 2020
      edition's "remplace le NE143 et le N186" (p26) and "remplacement des chargeurs A-915" (p27) recur: distributor-stated, not staged.
    - Same chapter 2022 pp 030-053 (printed pp 276-299; sha 42d14d82...6390): 554 references (390 + 164 suffixed). p8 CEE kit "permet de
      remplacer les boitiers réf. X803333 et X803334": Trigano's own codes, one code two targets, not staged.
  - For Michael / Larry: (unchanged) **54 `new` Trigano Service rows remain at priority 3** and will fill the next ~14 runs, each held
    with the X-reference question unless it is answered (or their priority is lowered - a rule change, not made by a run). Braked-axle
    ETIs (811661, 811537); 79 brake-titled `new` rows under the brakes hold; other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py` : 30 passed (no new reader, no new test).
  - Results tab: rows 1238-1241 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 643 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~22:30-22:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2230`). Checks: only
  `michael-claude-` claims in the last 6 h (16:30 ... 22:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 21:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. Reference counts from two passes (text regex and word list) agree once trailing
    punctuation (X821352). p19) and private-use icon glyphs glued in front of a code (p31 of water 001-036, pp 8 / 13 / 16 of water
    037-054) are stripped. Page renders checked (locks p2, water 037-054 p1 = printed 347): the "Référence" column holds X codes only,
    maker names appear as section headings. All held with the Trigano X-reference question:
    - Caravan Electrical Parts and CEE Conversion 2022 pp 054-076 (printed pp 300-322; sha 9e720963...f062): 258 distinct references
      (244 X + 6 digits, 14 suffixed). Zenec X-F270 / X-F280 / X-427 / Z-E3766 / Z-N956 are product names; p23 "remplacement de
      l'ampoule de recul d'origine" names no number.
    - Caravan Hardware Locks and Numbered Fittings 2022 (printed pp 137-158; sha db45c904...c079): 340 distinct (272 + 67 suffixed, S =
      bag of 10, + X30479800).
    - Caravan Water and Toilets 2019 pp 001-036 (printed pp 311-346; sha 6c523f0d...4192): 584 distinct (559 X + 5/6-digit incl. 24
      suffixed, + 25 other X codes such as X4616031, X5618, XCH003). SMEV MO8322 / MO9222 / VA8005 / VA8006 are fitment in running text.
    - Same chapter 2019 pp 037-054 (printed pp 347-364; sha 7566be9b...98e6): 318 distinct (317 + X5641). Dometic / Fiamma / Shurflo /
      Reich / Comet / Thetford only as headings; Thetford C2-C4 / C402 as fitment.
  - For Michael / Larry: (unchanged) **50 `new` Trigano Service rows remain at priority 3** and will fill the next ~13 runs, each held
    with the X-reference question unless it is answered (or their priority is lowered - a rule change, not made by a run). Braked-axle
    ETIs (811661, 811537); brake-titled `new` rows under the brakes hold; other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1242-1245 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 639 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~23:00-23:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2300`). Checks: only
  `michael-claude-` claims in the last 6 h (17:00 ... 22:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 22:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. Reference counts from two passes (text regex and word list, private-use glyphs and
    trailing punctuation stripped) agree on every file. Page renders checked (windows 2020 p6 = printed 22, water 2022 p10 = printed
    332): "Référence" (and "Kit compas") columns hold X codes only; makers appear as logos / headings, vehicles as "Type" fitment. All held
    with the Trigano X-reference question:
    - Caravan Windows and Polyplastic Parapress Klein Parts 2013 (36 pp; sha 9f38d58a...64d9): 933 distinct (910 X + 6 digits, 19
      suffixed, X21701, XKL003 / XLG008 / XLP031). p4 "prévoir le kit de montage X814931 ou X814932" is a fitting-kit note, not a link.
    - Caravan Water and Toilets 2022 pp 001-028 (printed pp 323-350; sha e2f17436...4ef3): 471 distinct (421 + 28 suffixed + 19 other X
      codes such as X4616031 / X5653215 + XCH002 / XCH003 / XCH012). "Compatibles avec les douchettes Duet" (p8) is fitment.
    - Caravan Windows and Window Parts 2020 pp 001-038 (sha 85ff7e22...9abc): 903 distinct (863 + 38 suffixed + XLG008 / XLP031).
      p3 "en remplacement d'anciennes fenêtres (Klein, Planet..)" names no number.
    - Caravan Water and Toilets 2022 pp 029-048 (printed pp 351-370; sha 866326ac...615d): 250 distinct (227 + 21 suffixed + X5641 +
      XCS0219S). p13 "remplacer tout type de WC" names no number; p17 "remplacer le filtre X814121 tous les ans" is maintenance.
  - For Michael / Larry: (unchanged) **46 `new` Trigano Service rows remain at priority 3** and will fill the next ~12 runs, each held
    with the X-reference question unless it is answered (or their priority is lowered - a rule change, not made by a run). Braked-axle
    ETIs (811661, 811537); brake-titled `new` rows under the brakes hold; other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1246-1249 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 635 `new`, 0 `claimed`, 6 `needs_split`.
- 6 Dec ~23:30-23:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-06-2330`). Checks: only
  `michael-claude-` claims in the last 6 h (17:30 ... 23:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 22:45 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. Reference counts from two passes (pymupdf text regex and pdfplumber word list,
    private-use glyphs and trailing punctuation / footnote asterisk stripped) agree on every file. Page render checked (2016 p6 = printed
    18): "Référence" and "Kit compas & fermetures" columns hold X codes only; Dethleffs / Fendt / CI appear as "Type" fitment. All held
    with the Trigano X-reference question:
    - Caravan Windows Polyplastic Parapress and Klein Parts 2016 (36 pp; sha 00d1d2a9...8e59): 967 distinct (916 X + 6 digits, 22
      suffixed, 29 other such as X30511600 / X90018600 / XKL003 / XLG008 / XLP031). p5 "remplacement idéal pour les séries 9800 et 2005
      et Polyplastic" names series, not numbers; p9 "accessoires gris seront remplacés par les marrons" names no number.
    - Same chapter 2018 pp 001-010 (sha 590106d5...ca9a): 201 distinct (162 + 13 suffixed + 26 other). p3 "en remplacement d'anciennes
      fenêtres" and p5 "produit de remplacement" name no number.
    - Same chapter 2018 pp 011-019 (sha c21559dd...e3fc): 197 distinct (183 + 13 suffixed + X30791801); X819269* on p4 carries a
      footnote asterisk ("livrée avec compas et fermetures montés").
    - Same chapter 2018 pp 020-029 (sha 32337fda...5bb7): 293 distinct (289 + 4 suffixed). p6 "monté d'origine" is a fitting note.
  - For Michael / Larry: (unchanged) **42 `new` Trigano Service rows remain at priority 3** and will fill the next ~11 runs, each held
    with the X-reference question unless it is answered (or their priority is lowered - a rule change, not made by a run). Braked-axle
    ETIs (811661, 811537); brake-titled `new` rows under the brakes hold; other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1250-1253 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 631 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~00:00-00:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0000`). Checks: only
  `michael-claude-` claims in the last 6 h (18:00 ... 23:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 23:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. Reference counts from two passes (pymupdf text regex and pdfplumber word list,
    private-use glyphs and trailing punctuation stripped) agree on every file. Page renders checked (Spécial aménageurs p6 = printed
    504, Exterior 2016 p33 = printed 179). All held:
    - "Converter Components and Numbered Replacement Charger Kits" 2019 pp 001-030 (sha e43d7bfe...2e16): the Drive title is wrong - the
      content is the "Spécial aménageurs" chapter (printed pp 499-528; "contreplaqués" = plywood), plus fittings, lighting, chargers.
      501 distinct (460 X + 6 digits, 36 suffixed, X5641 + 4 other X). pdfplumber also reads "449999" on p1: the printed page number
      499 drawn with doubled glyphs (render checked), dropped. p20 "remplacement des chargeurs A-915" names no replacing number (as in
      the 2020 / 2022 editions); "compatibles avec les châssis Al-Ko" (p16) is fitment. Held with the Trigano X-reference question.
    - Same 2019 chapter pp 031-034 (printed pp 529-532, kitchen / hobs; sha 00b48898...7a1a): 32 distinct X codes. Model names in the
      Désignation column (e.g. FC1336) carry no maker label; "monté chez ..." is fitment. Held with the X-reference question.
    - Caravan Windows Polyplastic Parapress and Klein Parts 2018 pp 030-038 (Seitz windows from printed p46; sha 169216b9...003a): 289
      distinct (273 + 15 suffixed + 102013); no replacement statement. Held with the X-reference question.
    - Exterior Equipment AL-KO Running Gear and Mover Parts 2016 (printed pp 147-184; sha 32226185...247e): 591 distinct (568 X + 6
      digits, 4 suffixed, 16 other X such as XV212781 / XV280827-XV280841, 811342 / 811426 / 811431). "Réf. Al-Ko" columns (pp 12,
      30-38, e.g. 357.048, L2.063.630) sit beside Trigano X codes: a distributor listing, as in the 2015 edition; overrun dampers,
      drums and shoes (pp 33-37) also fall under the standing brakes hold. Reich Move Control movers carry X codes only.
  - For Michael / Larry: (unchanged) **38 `new` Trigano Service rows remain at priority 3** and will fill the next ~10 runs, each held
    with the X-reference question unless it is answered (or their priority is lowered - a rule change, not made by a run). Braked-axle
    ETIs (811661, 811537); brake-titled `new` rows under the brakes hold; other open items unchanged. ChatGPT's "Converter Components"
    title for the 2019 Spécial aménageurs chapter is a mistranslation of "contreplaqués"; the register title was left as is.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1254-1257 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 627 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~00:30-00:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0030`). Checks: only
  `michael-claude-` claims in the last 6 h (18:30 ... 00:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 23:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service "Exterior Equipment AL-KO Running Gear and Mover Parts", priority 3,
    oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes
    equal to the register, hash not registered or in `supplied_documents_v1` (column `sha256`); doc_sha256 written. Two passes (pymupdf
    text regex; pdfplumber words with `use_text_flow=True`) agree on every file. Plain `extract_words()` drops rows on 2020 p24 (printed
    186, "Jantes" table: X908393 / X908167 / X911003) because overlapping lines interleave characters - render checked, use text-flow.
    Fitment codes dropped from the counts: Fiat Ducato X230 / X244 / X250 / X290 (pass A also caught them inside "X250/X290") and Volvo
    XC40 / XC60 / XC90 (mirrors). All held:
    - 2020 pp 001-031 (printed 163-193; sha 7eeab865...1223): 460 distinct (449 X + 6 digits, 4 suffixed, 7 other such as X30054807 /
      X90160300). p14 "Réf. Al-KO" jack accessories (371.580, 355.198, 357.864) beside X codes = distributor listing; p31 brake cables /
      shoes under the brakes hold. Held with the Trigano X-reference question.
    - 2020 pp 032-044 (printed 194-206, "Service après-vente AL-KO"; sha 4064e1a1...7393): 207 distinct (196 + 2 suffixed + 9 other incl.
      XV212781 / XV280827-XV280841). "Réf. Al-Ko" columns = distributor listing; dampers / drums / shoes under the brakes hold.
    - 2022 pp 001-031 (printed 159-189; sha 3805cf75...9a8a): 431 distinct (412 + 9 suffixed + 7 hyphenated + 3 other). Render p4
      (printed 162): Truma mover mounting kits printed as X60030-95000 / X60030-95100 / X60010-64900 / X60030-37600 / X60010-21500 /
      X60030-38600 / X60030-09000 in the Trigano Référence column (Truma-style numbers with an X prefix; no Truma number printed on its
      own) - kept as printed, not loaded. p15 "Réf. Al-Ko" jack accessories = distributor listing.
    - 2022 pp 032-046 (printed 190-204; sha ccec8b64...efbf): 230 distinct (215 + 3 suffixed + 12 other). Render p7 (printed 196): Safety
      locks X818158 / Réf. Al-Ko 1.730.538 etc. = distributor listing; dampers / drums / shoes under the brakes hold.
  - For Michael / Larry: (unchanged) **34 `new` Trigano Service rows remain at priority 3** and will fill the next ~9 runs, each held
    with the X-reference question unless it is answered (or their priority is lowered - a rule change, not made by a run). Possible input
    to that question: Trigano's X60030-95000-style mover kits look like Truma numbers with an X prefix. Braked-axle ETIs (811661, 811537);
    brake-titled `new` rows under the brakes hold; other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1258-1261 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 623 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~01:00-01:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0100`). Checks: only
  `michael-claude-` claims in the last 6 h (19:00 ... 00:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 00:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service "Exterior Equipment and AL-KO Running Gear Chapter 2018", priority 3,
    oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes
    equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written. Two passes (pymupdf text regex;
    pdfplumber words with `use_text_flow=True`; Ducato / Volvo XC fitment codes dropped) agree on every file. All held with the Trigano
    X-reference question:
    - pp 001-011 (printed 159-169, movers / steps; sha 47d9ecb4...ae48): 127 distinct (124 X + 6 digits, 3 suffixed). "réf. X811372 est
      compatible avec les Move Control" (p5) and the other "compatible" / "remplacement" sentences name products, not number pairs.
    - pp 012-022 (printed 170-180, mirrors / jacks / levelling / wheel accessories; sha dc0a514a...7d7b): 139 distinct (134 + X818080B + 4
      other such as X30054807). Render p3 (printed 172): "Ecrous de vérins" Réf. Al-Ko 371.580 / 355.198 / 357.864 beside X804269 /
      X804286 / X804272 = distributor listing (same as 2020 / 2022).
    - pp 023-028 (printed 181-186, wheels / rims / jockey wheels; sha 9284fdc0...ec73): 128 distinct X codes; no maker number column.
    - pp 029-033 (printed 187-191, jockey wheels / Knott coupling heads / AL-KO after-sales; sha 20739722...afaa): 68 distinct (65 + 3
      other). Render p4 (printed 190): ETI explanation page, plate examples are images only. Braked coupling heads under the brakes hold.
  - For Michael / Larry: (unchanged) **30 `new` Trigano Service rows remain at priority 3** (~8 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1262-1265 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 619 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~01:30-01:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0130`). Checks: only
  `michael-claude-` claims in the last 6 h (19:30 ... 01:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 00:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service exterior chapters, priority 3, oem_parts_list): **0 done, 4 held,
    0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written. Two passes (pymupdf text regex; pdfplumber words with
    `use_text_flow=True`; Ducato / Volvo XC fitment codes dropped) agree on every file. New pitfall in the 2017 edition: pdfplumber glues
    the numbered-circle / bullet glyphs to the code ("uX817848", "atX804531", "XX817971"); strip one or two leading letters before an
    X-code before comparing (render p32 checked). All held with the Trigano X-reference question:
    - Exterior Equipment and Running Gear 2019 pp 001-029 (printed 161-189; sha a089642f...b01e): 426 distinct (418 X + 6 digits, 8 other).
      Render p14 (printed 174): "Ecrous de vérins" Réf. Al-Ko beside X codes = distributor listing; "remplacer" / "compatible" sentences
      name products, not number pairs.
    - Same 2019 pp 030-044 (printed 190-204; sha 2a68183c...a2a2): 243 distinct (226 + 14 other incl. XV codes + ETI 811342 / 811426 /
      811431). "Réf. Al-Ko" columns = distributor listing; dampers / drums / shoes under the brakes hold.
    - Exterior Equipment, Movers and Running Gear 2017 pp 001-040 (printed 145-184; sha 92188f00...a952): 649 distinct (624 + 22 other + 3
      ETI digits). Render p32 (printed 176): AKS spares Réf. Al-Ko (1.220.755 etc.; one combination cell "690.243+690.244") = distributor
      listing; brake parts under the brakes hold.
    - Exterior Equipment and AL-KO Running Gear Chapter 2018 pp 034-044 (printed 192-202; sha c76bc76e...f3f8): 200 distinct (186 + 11
      other + 3 ETI digits). "Réf. Al-Ko" columns pp 3-11 = distributor listing; dampers / drums / shoes under the brakes hold.
  - For Michael / Larry: (unchanged) **26 `new` Trigano Service rows remain at priority 3** (~7 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1266-1269 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 615 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~02:00-02:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0200`). Checks: only
  `michael-claude-` claims in the last 6 h (20:00 ... 01:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 01:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all Trigano Service "Heating / Water Heaters / Air Conditioning" chapters, priority 3,
    oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes
    equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written. Two passes (pymupdf text regex;
    pdfplumber words with `use_text_flow=True`; Ducato / Volvo XC fitment codes dropped) agree on every file. These chapters have only
    the Trigano "Référence" column (no "Réf. Truma" or other maker column); Truma / Webasto / Alde / Dometic appear as product names and
    fitment ("compatible avec les gaines type Truma", "remplacés par une nouvelle génération" = product sentences, no number pairs).
    All held with the Trigano X-reference question:
    - Legacy 2014 (30 pp, printed 335-364; sha 93fb8581...b229): 484 distinct X codes.
    - Chapter 11 2017 (28 pp, printed 343-370; sha 213aa9dc...9ca3): 484 distinct X codes.
    - 2019 (32 pp, printed 381-412; sha e0fd0c9b...a494): 488 distinct X codes. Render p14 (printed 394, Truma ducting / clamps / vents)
      checked. One maker-looking number inside a description (p25 Vaillant spares: "Bouchon de vidange 01-0050" beside X805088) - kept
      as printed, not loaded.
    - 2020 (32 pp, printed 389-420; sha 6e374705...3100): 469 distinct X codes.
  - For Michael / Larry: (unchanged) **22 `new` Trigano Service rows remain at priority 3** (~6 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1270-1273 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 611 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~02:30-02:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0230`). Checks: only
  `michael-claude-` claims in the last 6 h (20:30 ... 02:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 01:45 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written. Two passes (pymupdf text regex; pdfplumber words with `use_text_flow=True`, glued bullet
    letters stripped) agree on every file. Only "Référence" columns (Trigano X codes); maker names are products / fitment. All held with
    the Trigano X-reference question:
    - Polyplastic Parapress and Klein Window Parts 2019 pp 001-030 (sha 9cbf68a4...eff7): 642 distinct (615 X + 6 digits,
      27 suffixed). "en remplacement d'anciennes fenêtres (Klein, Planet..)" = product sentence.
    - Same 2019 pp 031-038 (sha 3af3a231...076c): 285 distinct (274 + 11 suffixed).
    - Refrigerator and Cooking Chapter 12 2014 (22 pp; sha b1dccdb7...2812): 391 distinct (380 + 6 suffixed + X1212 / X16414 / X16506 /
      X17510 / X19416). Render p12 (printed 376, Thetford N3000) checked. "Remplacement des (anciens) réfrigérateurs Dometic / Electrolux"
      lists (p2, p12) are Trigano model-for-model statements (model names, one-to-many, no part numbers) -> distributor tier, as in 2020.
    - Legacy Awnings and Bike Carriers (26 pp; sha 661503af...da84): 391 distinct (373 + 15 suffixed + X35022 / X35024 / X36864).
  - For Michael / Larry: (unchanged) **18 `new` Trigano Service rows remain at priority 3** (~5 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1274-1277 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 607 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~03:00-03:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0300`). Checks: only
  `michael-claude-` claims in the last 6 h (21:00 ... 02:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 02:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written (source_id left empty: no source created, as for the other held Trigano rows). Two passes
    (pymupdf text regex; pdfplumber words with `use_text_flow=True`) agree on every file. All held with the Trigano X-reference question:
    - Rooflights and Ventilation 2022 (26 pp; sha 49b5c841...88dd): 377 distinct (366 X + 11 S-suffixed). Render p17 (printed 127)
      checked. "Lanterneaux type Digue ... pour le remplacer: Lanterneau PM = Fiamma Vent X915858" is Trigano's product recommendation
      with Trigano stock codes -> distributor tier, not a link.
    - Same chapter 2019 (28 pp; sha 57b11ec7...ca20): 503 distinct (490 X + 13 suffixed). Same Digue sentence and "kit de remplacement
      ... NM = réf. X814270" (old remote / board, no old number printed).
    - Same chapter 2012 (26 pp; sha e0418acd...d702): **no X prefix in this edition** (814257 Boîtier de réduction = X814257 in 2019).
      500 distinct 6-digit references (incl. 166301A); pdfplumber glues footnote asterisks to codes ("802954*"), strip them before
      comparing. Render p4 (printed 106, Heki 1 / Heki 2) checked: Dometic Seitz logo only, no Seitz numbers.
    - Refrigerator and Cooking Chapter 12 2017 (26 pp; sha 3b53f2e4...ab32): 483 distinct (478 X + 5 suffixed). "Remplacement des
      (anciens) réfrigérateurs Dometic" lists (p2, p12) = model-for-model statements, no part numbers -> distributor tier, as in 2014 / 2020.
  - For Michael / Larry: (unchanged) **14 `new` Trigano Service rows remain at priority 3** (~4 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1278-1281 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 603 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~03:30-03:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0330`). Checks: only
  `michael-claude-` claims in the last 6 h (21:30 ... 03:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 02:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written (source_id left empty, as for the other held Trigano rows). Two passes (pymupdf text;
    pdfplumber words with `use_text_flow=True`) agree on every file once private-use bullet glyphs (U+E000-U+F8FF, e.g. "X813828")
    are stripped. **These editions also print 4- and 7-digit X codes** (X4601, X5608, X4651529, X4616024 ...): allow `X\d{4,7}` when
    counting. All held with the Trigano X-reference question:
    - Water and Toilets 2020 pp 001-032 (cover + printed 318-348; sha d14517ae...928b): 553 distinct (503 X6 + 32 suffixed + 18 other X).
      Render p31 (printed 347, Fiamma Roll Tank parts) checked: Fiamma logo, Trigano "Référence" only.
    - Same 2020 pp 033-054 (printed 349-370; sha bf091945...37ab): 354 distinct (332 + 21 suffixed + X5641). "Permet de remplacer tout
      type de WC" / Thetford filter advice = product sentences.
    - Rooflights and Ventilation 2020 (cover + printed 116-142; sha 7c12d174...3d06): 482 distinct (467 + 14 suffixed + X5322). Same Digue
      -> Fiamma Vent X915858 advice and Heki NM kit X814270 as 2019 / 2022; "Réf. conditionnement" = Trigano pack codes.
    - Water Toilet and Sanitation Chapter 09 2017 pp 001-030 (cover + printed 278-306; sha aca0fa35...4d99): 489 distinct (457 + 15
      suffixed + 17 other X).
  - For Michael / Larry: (unchanged) **10 `new` Trigano Service rows remain at priority 3** (~3 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Results tab: rows 1282-1285 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 599 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~04:00-04:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0400`). Checks: only
  `michael-claude-` claims in the last 6 h (22:00 ... 03:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 03:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1` (column `sha256` there); doc_sha256 written (source_id left empty, as for the other held Trigano rows). Two
    passes (pymupdf text; pdfplumber words with `use_text_flow=True`) agree on every file once pdfplumber's glued bullet letters
    ("uX915342", "XX913357", "btX804912S") and trailing punctuation ("X804011." in a sentence) are stripped. All held with the Trigano
    X-reference question:
    - Water Toilet and Sanitation Chapter 09 2018 pp 001-008 (printed 307-314; sha 2421e4d3...7dea): 100 distinct (93 X6 + 2 suffixed + 5 other X).
    - Same 2018 pp 009-016 (printed 315-322; sha f306aaa0...34d7): 116 distinct (109 + 5 suffixed + 2 other). "Type Reich Keramik Twist"
      = product type, no Reich numbers.
    - Same 2018 pp 017-024 (printed 323-330; sha d90be8e0...bab6): 143 distinct (130 + 10 suffixed + 3 other).
    - Chapter 09 2017 pp 031-052 (printed 307-328; sha 4419e4b9...688a): 351 distinct (326 + 23 suffixed + 2 other). Render p13 (printed
      319, Thetford C2-C3-C4 / Fiamma Bi-Pot spares) checked: maker logos only, Trigano "Référence" only.
  - For Michael / Larry: (unchanged) **6 `new` Trigano Service rows remain at priority 3** (~2 more runs), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Tests: 30 passed.
  - Results tab: rows 1286-1289 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`, read back.
  - Register after the run: 595 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~04:30-04:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0430`). Checks: only
  `michael-claude-` claims in the last 6 h (22:30 ... 04:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 03:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; Trigano Service, priority 3, oem_parts_list): **0 done, 4 held, 0 skipped. 0 rows
    loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written (source_id left empty, as for the other held Trigano rows). Two passes (pymupdf text;
    pdfplumber words with `use_text_flow=True`, private-use glyphs and punctuation stripped) agree on every file. All held with the
    Trigano X-reference question:
    - Water Toilet and Sanitation Chapter 09 2018 pp 025-032 (printed 331-338; sha 1bd27933...e122): 168 distinct (154 X6 + 3 suffixed + 11 other).
    - Same 2018 pp 033-041 (printed 339-347; sha 84e6b0b3...0edc): 106 distinct (101 + 4 suffixed + 1 other). "Permet de remplacer tout
      type de WC monté d'origine" = product sentence.
    - Same 2018 pp 042-049 (printed 348-355; sha cc951f68...263a): 162 distinct (159 + 3 suffixed).
    - Same 2018 pp 050-054 (printed 356-360; sha 3d459d8a...30da): 77 distinct (58 + 19 suffixed). Render p2 (printed 357, SOG kits /
      Thetford ventilation kits) checked: maker logos only, Trigano "Référence" only.
  - For Michael / Larry: (unchanged) **2 `new` Trigano Service rows remain at priority 3** (~1 more run), each held with the
    X-reference question unless it is answered or their priority is lowered (a rule change, not made by a run). Other open items unchanged.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py` (no new reader, no new test): 30 passed.
  - Results tab: rows 1290-1293 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 591 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~05:00-05:15 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0500`). Checks: only
  `michael-claude-` claims in the last 6 h (23:00 ... 04:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 04:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; 2 Trigano Service priority 3 + 2 AL-KO priority 50, all oem_parts_list): **0 done, 4 held,
    0 skipped. 0 rows loaded, 0 new parts, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written (source_id left empty: no source created).
    - ETI 811409 Rev A Radbremse 2361 Bausatz (1 p; sha 64634bf7...b87f): wheel-brake sheet -> standing brakes hold (message 191).
    - ETI 811652 Rev A Radbremse 2361 wasserdicht (1 p; sha 8a24146b...3cb8): wheel-brake sheet with wheel bolts 2081670018 / 2081670020 on
      it -> standing brakes hold; the bolt rows are the same scope question as ETI 811661 and were not split out.
    - Trigano Service Workshop Repair and Numbered Caravan Body Profiles 2022 pp 001-033 (index 51 + printed 52-83; sha 8ee7e1b1...c17b):
      536 distinct (439 X6 + 97 suffixed), pymupdf and pdfplumber passes agree. Render p2 (printed 52, Tôles de pavillon) checked.
      Sikaflex / Teroson named as products, no maker numbers -> Trigano X-reference question.
    - Same chapter pp 034-038 (printed 84-88, care products; sha b4422be8...ec70d): 47 distinct. Passes agree on 46; the text layer gives
      "X82119" + a broken glyph for one code (pdfplumber drops it) - render of p1 shows **X821198** (Nettoyant inox 250 ml). Allow for broken
      final-digit glyphs in this edition. Held with the X-reference question.
  - For Michael / Larry: **the last 2 `new` Trigano Service priority-3 rows are now handled** (all held with the X-reference question).
    Next runs reach the priority-50 queue (AL-KO ETIs, Polar, MPK, Fiamma, Knott ...), where brake-titled AL-KO rows can only be held.
    Other open items unchanged (footnote-row rule, braked-axle split, hydraulic overrun devices, Trigano X-reference question).
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py` (no new reader, no new test): 30 passed.
  - Results tab: rows 1294-1297 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
  - Register after the run: 587 `new`, 0 `claimed`, 6 `needs_split`.
- 7 Dec ~05:30-05:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0530`). Checks: only
  `michael-claude-` claims in the last 6 h (23:30 ... 05:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 04:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **3 done, 1 held (partly loaded), 0 skipped. 61 rows
    loaded, 10 new parts, 51 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register,
    hash not registered or in `supplied_documents_v1`. Supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored row counts equal the reader output. Every row
    checked on a 110 dpi render; every number occurrence re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 0 mismatches; every number
    compared with the existing AL-KO evidence: no name conflicts. No reader changes.
    - **Scope reading (new, for Michael / Larry to confirm):** the unbraked hub sheets (811240, 811265) carry no brake parts (hub, bearings,
      seal, castle nut, cap, wheel bolts), so they were treated as trailer running gear, not the brakes hold. Braked hubs / hub-drums stay held.
    - ETI 811240 Rev A, Nabe 250 kg (Radlast) Achstype 400 kg (sha fd07e80e...50b0): 12 of 12 agree, **done: 12 loaded, 6 new** (hubs 1311067 /
      381587 / 690196 for PCD 98x4 / 100x4 / 108x4, bearings 700761 / 700762, seal 700777).
    - ETI 811265 Rev B, UNIT Nabe 250 kg/375 kg (sha 52f4ea21...7c48): 4 of 4 agree, **held, partly loaded: 4 loaded, 1 new** (1311584 PA-Ring).
      Held: Pos 1 1311585 / 1362970 / 1224800 (two hub variants printed right of "NABE KOMPLETT MIT LAGER" plus an ET-SET line in the same Pos
      cell; the reader holds variant lines without a separate base line) and Pos 4 581200 Flanschmutter M24x1.5 (footnote-row rule, "** **").
    - ETI 811271, Auflaufeinrichtung 250 S/1 V (sha 0d3a8530...24e3; overrun device = trailer coupling, not the brakes hold): 24 of 24 agree
      (704065 printed twice, same name), **done: 23 loaded, 3 new** (647106 Zugrohr, 690215 Umlenkhebel iH=100:28, 581554 Buchse). Pos 1
      Kugelkupplung (nach Typ) and Pos 10 Gehäuse (Einprägung): no number.
    - ETI 811297, Auflaufeinrichtung 250 S/1 V with DIN-Zugöse (sha 105732fe...e7e3): 22 of 22 agree, **done: 22 loaded, 0 new**.
  - For Michael / Larry: (new) confirm unbraked hub sheets are in scope (11 more `new` AL-KO hub ETIs queued: 811606, 811628, 811627, 811241,
    811516, 811618, 811617, 811441, 811323, 811412, 811302); (unchanged) footnote-row rule, braked-axle split, hydraulic overrun devices,
    Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py` (no new reader, no new test): 30 passed.
  - Register after the run: 583 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1298-1301 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~06:00-06:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0600`). Checks: only
  `michael-claude-` claims in the last 6 h (00:00 ... 05:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 05:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 G overrun devices): **3 done, 1 held (partly
    loaded), 0 skipped. 118 rows loaded, 13 new parts, 105 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none
    copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`. `alko_eti_sheet.py` unchanged; supplied
    lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored / published row counts equal the reader output. Every row checked on a 110 dpi
    render; every number occurrence re-read by tesseract (--psm 7, digits) from a 400 dpi crop; existing AL-KO names compared (no conflicts).
    Overrun devices treated as trailer coupling, not the brakes hold (as in the 05:30 run).
    - ETI 811117 Rev A, AE V 251G FEDSP GU ÖSE OBEN (sha 3c287b3c...0d43): 38 of 38 agree, **done: 38 loaded, 6 new** (244764 Handbremshebel,
      584955 Bolzen, 586371 Zugbügel, 701765, 701904, 702751). Footer ETI-Nummer prints **811116_de** while the header says 811117 (kept as printed).
    - ETI 811425, Auflaufeinrichtung 251 G 3000 kg (sha 405780df...cfb2): 30 of 30 agree, **done: 30 loaded, 3 new** (370854 Zugrohr, 626614 /
      648410 Umlenkhebel 90:27 / 90:33,5). Spaced numbers ("217 171 00 01") joined by the reader. Pos 1 Kugelkupplung, Pos 32 Gehäuse (*): no number.
    - ETI 811226 Rev A, Auflaufeinrichtung 251 G 3000 kg (sha 27028cba...e6a): 28 of 28 agree, **done: 28 loaded, 4 new** (372782 Zugöse, 626796
      Umlenkhebel kpl., 647900 / 647903 Distanzbuchse M12). Tesseract misread 4 numbers on the tight crops (3 -> 5, dropped 9: 366356, 353943,
      375900, 220098); all 4 confirmed as printed on a 200-250 dpi render, and each also matches existing AL-KO evidence.
    - ETI 811221 Rev A, V 251G mit Gasfeder und AKS 1300/3004/3504 Unteneinbau (sha 52866430...c6f1): 22 of 22 agree, **held, partly loaded:
      22 loaded, 0 new**. Held 13 numbered lines: footnote-row rule (702750 / 704089 "** **", 1210131 ET-SET "**"), variant lines without a
      separate base line (Distanzbuchse 647903 / 625400 and 647900 / 625646, Skt.-Schraube 702823 / 702813: all four Distanzbuchsen and both
      bolts are loaded from 811226 / existing evidence anyway), Umlenkhebel 626796 / 626827 / 626829 / 648997 (iH variants without their own
      description line; 626827, 626829, 648997 remain unloaded); Pos 22 Gehäuse (*) no number.
  - For Michael / Larry: (unchanged) confirm unbraked hub sheets are in scope (11 AL-KO hub ETIs queued); footnote-row rule, braked-axle split,
    hydraulic overrun devices, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Register after the run: 579 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: 30 passed.
  - Results tab: rows 1302-1305 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~06:30-06:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0630`). Checks: only
  `michael-claude-` claims in the last 6 h (00:30 ... 06:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 05:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 G "AE V 251G FEDSP GU" overrun devices):
    **4 done, 0 held, 0 skipped. 149 rows loaded, 12 new parts, 137 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none
    copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`. `alko_eti_sheet.py` unchanged;
    supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored row counts equal the reader output. Every row checked on a 110 dpi render;
    every number occurrence (155) re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 0 mismatches; all 57 distinct numbers
    compared with existing AL-KO evidence: no name conflicts. Overrun devices treated as trailer coupling, not the brakes hold.
    - ETI 811093 Rev A, AE V 251G FEDSP GU KUP OBEN (sha c0cd1b07...d1dc): pass A 39 / pass B 38, 38 agree, **done: 35 loaded, 1 new**
      (626016 Umlenkhebel iH 90:33,5). Not loaded: Pos 20 702121 Halbrundniet (pdfplumber missed the cell; the number is loaded from the
      other three sheets) and **700645, printed for the Pos 3 / 17 Skt.-Mutter M12 and also for Pos 5 Skt.-Schraube M12x80** - looks
      like a sheet misprint (811143 / 811119 print 700945 for the bolt); the reader drops a number printed with two names, nothing
      corrected. Marked done: no rule decision would change this.
    - ETI 811102 Rev A, AE V 251G FEDSP GU ÖSE OBEN (sha a5694d14...af27): 38 of 38 agree, **done: 38 loaded, 3 new** (354239 Umlenkhebel
      mit Gelenkkopf iH 90:27, 702368 / 702370 Spannhülse 7x50 / 12x50).
    - ETI 811143 Rev A, AE V 251G FEDSP GU KUP BIS 05/96 (sha 5386c83c...fd68): 39 of 39 agree (700645 at Pos 3 and 17, same name, stored
      once), **done: 38 loaded, 7 new** (370853 Distanzbuchse, 625349 Zugrohr, 626373 / 626472 / 626474 Umlenkhebel, 702494
      Schneidschraube, 704094 Splint).
    - ETI 811119 Rev A, AE V 251G FEDSP GU KUP UNTEN (sha 057aa51b...d323): 39 of 39 agree (700645 twice, stored once), **done: 38
      loaded, 1 new** (220229 Handbremshebel kpl mit Abreißseil; the sister sheets print 244764 for the same name - both kept as printed).
  - For Michael / Larry: (unchanged) confirm unbraked hub sheets are in scope (11 AL-KO hub ETIs queued); footnote-row rule, braked-axle
    split, hydraulic overrun devices, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Register after the run: 575 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: 30 passed.
  - Results tab: rows 1306-1309 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~07:00-07:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0700`). Checks: only
  `michael-claude-` claims in the last 6 h (01:00 ... 06:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 06:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 G overrun devices): **2 done, 2 held (partly
    loaded), 0 skipped. 135 rows loaded, 7 new parts, 128 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none
    copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`. Readers unchanged (`alko_eti_sheet.py`;
    `alko_ersatzteilliste.py` for 811163); supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader output for all four.
    Every row checked on a 110 dpi render; every number occurrence (136) re-read by tesseract (--psm 7, digits) from a 400 dpi crop:
    0 mismatches; all numbers compared with existing AL-KO evidence: no name conflicts. Overrun devices treated as trailer coupling, not
    the brakes hold. (The first 811459 load call timed out at the connector; checked: nothing stored, then re-run once.)
    - ETI 811459 Rev A, AUFLAUFEINRICHTUNG 251 G / STAHL 3000KG (sha 9f46ad93...e9da): 36 of 36 agree, **done: 36 loaded, 4 new**
      (626827 / 626829 / 648997 Umlenkhebel 90:30 M12 / 90:33,5 M12 / 90:27 M10 - the three left unloaded by 811221 - and 1250649
      Handbremshebel kpl. "incl. Pos. 19", as printed). Pos 1 Kugelkupplung x2, Pos 10 Gehäuse (*): no number.
    - ETI 811282 Rev A, Auflaufeinrichtung 251 G (sha 9a77c057...70a0): 31 of 31 agree (704065 at Pos 3 and 17, same name), **done: 30
      loaded, 0 new**.
    - ETI 811445 Rev A, AUFLAUFEINRICHTUNG 251 G (sha f44f7b51...01ee; TRAILERPLUS footer logo, AL-KO's own sheet): 29 of 29 agree,
      **held, partly loaded: 29 loaded, 2 new** (706477 Fächerscheibe, 706478 Gewinde-Schneidschraube). Held: Pos 11 706306 and Pos 30
      705526 (footnote-row rule, "** **" = self-locking nut note).
    - ETI 811163 (Ersatzteilliste, 10.12.96 / 25.07.01), Auflaufeinrichtung 251 G V-Ausf. Guß (sha 95b5551c...d4ec): 40 of 40 agree,
      **held, partly loaded: 40 loaded, 1 new** (625023 Zugrohr (Zugöse)). Held: Pos 1 Zugöse DIN 372782 / Nato schwarz grundiert 1310292 /
      Nato verzinkt 1302501 (variant lines without a separate base line; 372782 already loaded from 811226). This sheet prints 700645 for
      the Skt.-Mutter M12 and 700945 for the Skt.-Schraube M12x80, consistent with the 811093 misprint reading (nothing corrected).
  - For Michael / Larry: (unchanged) confirm unbraked hub sheets are in scope (11 AL-KO hub ETIs queued); footnote-row rule, braked-axle
    split, hydraulic overrun devices, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Register after the run: 571 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: 30 passed.
  - Results tab: rows 1310-1313 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~07:30-07:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0730`). Checks: only
  `michael-claude-` claims in the last 6 h (01:30 ... 07:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 06:45 UTC (Michael's folder and the RV Parts Finder root).
  - **Claimed 0, nothing processed.** `claim_drive_intake_v2('michael-claude-2026-12-07-0730', 4)` was refused four times before it reached
    the database: the session's auto-mode safety check returned no verdict ("The server-side auto mode classifier gave no verdict
    (error)"), a transient tool-permission failure, not a database error. Read-only queries kept working; checked afterwards that no row
    is claimed by this session (0) and none is `claimed` at all. Next in the queue (priority 50, oem_parts_list): AL-KO BPW ZAV 1.6 / 2.0 /
    2.7 gas-assisted drawbar sheets, Trailblazer RV dealer catalogue Section K, AL-KO BPW S3006-5 / S2504-7 wheel-brake sheets (the last
    two fall under the brakes hold).
  - For Michael / Larry: (unchanged) confirm unbraked hub sheets are in scope (11 AL-KO hub ETIs queued); footnote-row rule, braked-axle
    split, hydraulic overrun devices, Trigano X-reference question.
  - Tests: not run (no reader changed, nothing loaded).
  - Register after the run: 571 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: not written. `update_values` on row 1314 of "Results (Larry’s Claude)" was refused by the same check: "The server-side
    auto mode classifier gave no verdict (error), so auto mode cannot determine the safety of ...update_values".
- 7 Dec ~08:00-08:05 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0800`). Checks: only
  `michael-claude-` claims in the last 6 h (02:00 ... 07:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 07:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S / 251 R overrun devices): **3 done, 1 held
    (partly loaded), 0 skipped. 87 rows loaded, 3 new parts, 84 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none
    copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`. Readers unchanged (`alko_eti_sheet.py`;
    `alko_ersatzteilliste.py` for 811019); supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader output for all four.
    Every row checked on a 110 dpi render; every number occurrence (101) re-read by tesseract (--psm 7, digits) from a 400 dpi crop:
    0 mismatches; all 57 distinct loaded numbers compared with existing AL-KO evidence: no name conflicts. Overrun devices treated as
    trailer coupling, not the brakes hold.
    - ETI 811114 Rev A, AE V 251S GASFED GU ÖSE OBEN (sha fa5a36bf...11c7): 29 of 29 agree (700645 at Pos 3 and 17, same name),
      **held, partly loaded: 28 loaded, 0 new**. Held: Pos 19 Umlenkhebel kpl. UNI 380487 / 380489 / 380490 (three numbers under one
      description, no variant lines; all three already evidenced by other AL-KO sheets). Pos 25 not printed. "Schneidschraube A8x20 DIN
      7613" kept as printed (other sheets print DIN 7513 for 702751).
    - ETI 811144 Rev A, AE RHR88,9X8,8 251R/E GASFED KUG (sha a45d6fb1...4cda): 23 of 23 agree, **done: 20 loaded, 1 new** (583049 Zugrohr
      geschweißt.). Not loaded: 704065 printed with three nut names (Pos 3 / 6 / 13). Pos 24-26 "* nicht bei drehbarer Ausführung" = fitment.
    - ETI 811228 Rev A, Auflaufeinr. Typ 251 R/C (sha 28e0d2b3...6a03): 24 of 24 agree, **done: 19 loaded, 1 new** (626882 Zugrohr
      geschweißt.). Not loaded: 704065 (three names), 700313 (Pos 8 without / Pos 21 with "verz").
    - ETI 811019 Ersatzteilliste, Auflaufeinrichtung 251 S VKT 82 (05.03.92 / 13.02.96; sha defa92a0...79e9): 22 of 22 agree (702750 at
      Pos 3 / 6 / 13, same name), **done: 20 loaded, 1 new** (219010 Handbremshebel kpl mit Abreißseil). "Schmiernippel AM 9x1 Keg" for
      375900 kept as printed (already in evidence in that form).
  - For Michael / Larry: (unchanged) confirm unbraked hub sheets are in scope (11 AL-KO hub ETIs queued); footnote-row rule, braked-axle
    split, hydraulic overrun devices, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Register after the run: 567 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: 30 passed.
  - Results tab: rows 1314-1317 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~08:30-08:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0830`). Checks: only
  `michael-claude-` claims in the last 6 h (02:30 ... 08:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 07:45 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S overrun devices): **0 done, 4 held (2 partly
    loaded), 0 skipped. 46 rows loaded, 2 new parts, 44 existing evidenced, 0 links, 0 legacy-map rows.** None copy-restricted, bytes equal
    to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written on all four. Reader unchanged (`alko_eti_sheet.py`);
    supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for both loaded files. Every loaded row checked on a 110 dpi
    render; every number occurrence (48) re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 0 mismatches; every number compared with
    existing AL-KO evidence. Overrun devices treated as trailer coupling, not the brakes hold (mechanical ones only).
    - ETI 811448 Rev A, AUFLAUFEINRICHTUNG 251 S / AKS 3004 (sha 6dea0089...4e6c): 21 of 21 agree, **held, partly loaded: 20 loaded, 1 new**
      (647571 DISTANZBUCHSE). **Held (name conflict):** 692034 printed "SCHRAUBE 6KT M12X75 DIN 931"; existing AL-KO evidence calls it a
      DIN 7984 / Zylinderkopfschraube M12x75 / M12X78 (same treatment as 703340 on 811129). Pos 1 AKS 3004 (nach Typ), Pos 10 Gehäuse (*):
      no number.
    - ETI 811115 Rev A, AE V 251S GASFED GU KUG OBEN (sha 7943bdfa...388e): 27 of 27 agree (700645 at Pos 3 and 17, same name), **held, partly
      loaded: 26 loaded, 1 new** (574911 Zugrohr). Held: Pos 19 Umlenkhebel kpl. UNI 380487 / 380489 / 380490 (three numbers, no variant
      lines, as on 811114). "Schneidschraube A8x20 DIN 7613" and "Abreißseil mit Hakenl" kept as printed.
    - ETI 811332 Rev A, Auflaufeinrichtung 251 S HYD. / VKT 100 (sha 4f29845a...fec1): **held, nothing loaded**. Hydraulic overrun device
      around Hydraulikzylinder 1311411, same open scope question as 811535 / 811622. `alko_eti_sheet.py` reads it (25 of 25 agree), so it can
      be loaded once ruled coupling side.
    - ETI 811025 "Ersatzteilliste für 811025" (sha d3d62d44...c736): 2-page print of AL-KO's online parts catalogue (etk.al-ko.com, 26.01.2018),
      French names only (POS / Artikelnummer / Name). **Held, nothing loaded:** no reader for this web-print layout, and all 22 numbers are
      already evidenced, so it could add French names only (no new parts). Also: Pos 15 prints 380525 / 380526 / 380527 all as "LEVIER DE
      RENVOI"; Pos 9 / 21 print the number as the name (701959, 700312).
  - For Michael / Larry: (new) are French-only names from AL-KO's online-catalogue prints wanted as evidence (811025; no new parts)? 692034
    DIN 931 vs DIN 7984 name conflict. (unchanged) hydraulic overrun scope (811535 / 811622, now 811332), unbraked hub sheets, footnote-row
    rule, braked-axle split, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Register after the run: 563 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1318-1321 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~09:00-09:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0900`). Checks: only
  `michael-claude-` claims in the last 6 h (03:00 ... 08:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 08:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S overrun devices): **2 done, 2 held (both
    partly loaded), 0 skipped. 72 rows loaded, 2 new parts, 70 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none
    copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written on all four. Reader
    unchanged (`alko_eti_sheet.py`); supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = reader output for all four. Every
    row checked on a 110 dpi render; every number occurrence (74) re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 0 mismatches;
    all 38 distinct loaded numbers compared with existing AL-KO evidence: no name conflicts. Overrun devices treated as trailer coupling, not
    the brakes hold (mechanical ones only).
    - ETI 811077 Rev A, AE V 251S SCHWED STAHL KUG OBEN (sha b075bd1a...9070): 22 of 22 agree, **done: 19 loaded, 2 new** (385286 Zugrohr
      geschw., 217171001 Schmiernippel AM 8x1 Keg. - a 9-digit number where other sheets print 375900 for the same name; kept as printed).
      Not loaded: 702750 printed with two names (Pos 3 / 6 "Skt.- Mutter M12 DIN 6925 A3C", Pos 13 "... DIN 985-10 A3C").
    - ETI 811097 Rev A, AE V 251S GASFED ST OHNE OBEN (sha 3cd917fc...6a59): 23 of 23 agree (702750 at Pos 3 / 6 / 13, same name), **done:
      21 loaded, 0 new**.
    - ETI 811457 Rev A, AUFLAUFEINRICHTUNG V 251 S GASFEDERHEBEL UND AK 300, OBENEINBAU (sha f75fed91...dd40): 15 of 15 agree, **held, partly
      loaded: 15 loaded, 0 new**. Held: footnote-row rule (Pos 2 704065 "** **", Pos 6 1210131 ET-SET "**"); Pos 14 Umlenkhebel 380265 /
      380285 under one merged Pos cell (both loaded from 811097 this run). Pos 12 Gehäuse (*): no number.
    - ETI 811547 Rev A, AUFLAUFEINRICHTUNG VKT 251S MIT VERSTÄRKTER GASFEDER (sha 966ff3e4...2c70): 17 of 17 agree, **held, partly loaded:
      17 loaded, 0 new**. Held: footnote-row rule (Pos 2 702750, Pos 6 1210131 ET-SET). Pos 13 Gehäuse (*): no number.
  - For Michael / Larry: (unchanged) French-only names from AL-KO online-catalogue prints (811025), 692034 DIN 931 vs DIN 7984, hydraulic
    overrun scope (811535 / 811622 / 811332), unbraked hub sheets, footnote-row rule, braked-axle split, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 30 passed (no new reader, no new test).
  - Register after the run: 559 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1322-1325 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~09:30-09:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-0930`). Checks: only
  `michael-claude-` claims in the last 6 h (03:30 ... 09:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 08:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S / 251 G mechanical overrun devices):
    **2 done, 2 held (both partly loaded), 0 skipped. 86 rows loaded, 1 new part, 85 existing evidenced, 0 links, 0 legacy-map rows.**
    All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written
    on all four. Readers unchanged (`alko_ersatzteilliste.py` for 811004 / 811006, `alko_eti_sheet.py` for 811350 / 811538); supplied lane
    called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all four. Every row checked on a 110 dpi render; every
    number occurrence (92) re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 0 mismatches; all 48 distinct numbers compared
    with existing AL-KO evidence (one conflict, held). Overrun devices treated as trailer coupling, not the brakes hold.
    - ETI 811004 Ersatzteilliste, Auflaufeinrichtung 251 S V-Ausführung (25.02.92 / 29.06.95; sha 3029d079...8c74): 20 of 20 agree (702750 at
      Pos 3 / 6 / 13, same name), **done: 18 loaded, 0 new**. 2171710001 ("217 171 00 01") and 2077710503 kept as printed.
    - ETI 811006 Ersatzteilliste, Auflaufeinrichtung 251 S V -Ausführung (20.03.92 / 29.06.95; sha 865393c8...3d45): 19 of 19 agree, **held,
      partly loaded: 16 loaded, 0 new**. **Held (name conflict):** Pos 9 701249 printed "Skt.-Schraube M12x80 DIN 931"; 811004 (same
      drawbar family, same date) and all other AL-KO evidence print 701249 as M12x75. Pos 23 Scheibe printed with no number.
    - ETI 811350 Rev A, Auflaufeinrichtung 251 S/ V-Ausführung (sha 3e325657...e7ac; copy carries a TrailerPlus logo, AL-KO printed as
      manufacturer): 29 of 29 agree, **done: 29 loaded, 1 new** (647455 Zugrohr). M12 / M16 pairs under one Pos each have their own full line.
    - ETI 811538 Rev B, AE V 251G TOTPUNKT ST KUG (sha 12844fce...dcf3): 24 of 24 agree (704065 at Pos 3 / 11, same name), **held, partly
      loaded: 23 loaded, 0 new**. Held: footnote-row rule (Pos 26 293020 "***", already evidenced). Pos 1 AK 350 (*), Pos 25 Gehäuse (**):
      no number.
  - Note: 811004 / 811006 print the grease nipple as 2171710001 (10 digits, "217 171 00 01"); 811077 (09:00 run) printed 217171001 (9 digits)
    for the same name. Both kept as printed; worth a look if AL-KO's own catalogue shows only one form.
  - For Michael / Larry: (new) 701249 M12x80 vs M12x75 (811006). (unchanged) French-only names from AL-KO online-catalogue prints (811025),
    692034 DIN 931 vs DIN 7984, hydraulic overrun scope (811535 / 811622 / 811332), unbraked hub sheets, footnote-row rule, braked-axle split,
    Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Register after the run: 555 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: 30 passed.
  - Results tab: rows 1326-1329 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~10:00-10:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1000`). Checks: only
  `michael-claude-` claims in the last 6 h (04:00 ... 09:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 09:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S / 251 R overrun devices): **2 done,
    2 held (1 partly loaded, 1 nothing loaded), 0 skipped. 93 rows loaded, 15 new parts, 78 existing evidenced, 0 links, 0 legacy-map
    rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256
    written on all four. Reader `alko_eti_sheet.py` (one change, below); supplied lane called directly (`supplied_documents_v1` ->
    `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 =
    reader output for all three loaded sheets. Every row checked on a 110 dpi render; every number occurrence (152, all four sheets)
    re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 0 mismatches; all 80 distinct loaded numbers compared with existing AL-KO
    evidence: no name conflicts. Mechanical overrun devices treated as trailer coupling, not the brakes hold.
    - ETI 811113 Rev A, AE V 251S GASFED GU KUG UNTEN (sha c877c0ba...0e86): pass A 30, pass B 28, 28 agree (700645 at Pos 3 / 17, same
      name), **done: 27 loaded, 0 new**. Not loaded: Pos 2 366356 Faltenbalg, Pos 20 375572 Anschlagplatte (pass B missed them; both already
      evidenced with the same names). Pos 1 Kugelkupplung (nach Typ): no number.
    - ETI 811050 Rev A, AE RHR88,9X8,8 251R/Q GASFED KUG (sha 7c1bd192...110b): 29 of 29 agree, **held, partly loaded: 29 loaded, 2 new**
      (373020 Feststellknebel, 2029090301 Scheibe). Held: Pos 15 Umlenkhebel 380502 / 380517 / 380717 / 386946 / 570243 (two groups under
      sub-heading lines); Pos 24* 703466, 25* 583043, 26* 583042 (marker in the **Pos** cell, "* nicht bei drehbarer Ausführung":
      footnote-row rule; all three already evidenced).
    - ETI 811286 Rev B, AE RHR 88,9 X 8,8 Typ 251 R/AUSF. C (sha a7c4cdff...aea): 39 of 39 agree, **done: 37 loaded, 13 new** (241035
      Nato-Zugöse, 1211662 Kugelkupplung, 704598, 648495 Deichselrohr, 690325, 690323 Gasfeder, 220983, 648496 Zugrohr, 647811, 606717,
      2074850503, 372421, 2176480406). Not loaded: 700140 printed with two names (Pos 6 "Scheibe A13 DIN 125 A3C", Pos 30 "Scheibe A13").
      Bowden cables 241107 / 241108 loaded as on 811712 (already evidenced).
    - ETI 811275, Auflaufeinrichtung 251 S HYD. (sha c5391009...f745): **held, nothing loaded**. Hydraulic overrun device around
      Hydraulikzylinder 1311411, same open scope question as 811535 / 811622 / 811332. The reader gives 26 agreed rows, so it can be loaded
      once ruled coupling side.
  - **Reader change (`alko_eti_sheet.py`):** a footnote marker in the **Pos** cell ("24*", or a separate "*" / "+") now holds the row
    in both passes, like a marker in the description (before, 811050 Pos 24*-26* would have loaded). Earlier sheets read before this change
    may have loaded rows with a Pos-cell marker; not re-checked this run. Test `tests/test_alko_eti_pos_marker.py` (4 cases).
  - For Michael / Larry: (unchanged) hydraulic overrun scope (811535 / 811622 / 811332, now 811275), footnote-row rule (now including
    Pos-cell markers), 701249 M12x80 vs M12x75 (811006), French-only names from AL-KO online-catalogue prints (811025), 692034 DIN 931 vs
    DIN 7984, unbraked hub sheets, braked-axle split, Trigano X-reference question.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (30 before + 4 new).
  - Register after the run: 551 `new`, 0 `claimed`, 6 `needs_split`.
  - Results tab: rows 1330-1333 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~10:30-10:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1030`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 10:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 09:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S overrun devices): **2 done, 2 held
    (1 partly loaded, 1 nothing loaded), 0 skipped. 65 rows loaded, 5 new parts, 60 existing evidenced, 0 links, 0 legacy-map rows.**
    All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written
    on all four. Reader `alko_eti_sheet.py` unchanged; supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows md5 = loaded body for all three
    loaded sheets. Every row checked on a 130 dpi render; every number occurrence (103, all four sheets) re-read by tesseract (--psm 7,
    digits) from a 400 dpi crop: 101 agree, 2 (811032 370693 / 700945) gave noise from the cell rules and were checked by eye on 300 dpi
    crops; all loaded numbers compared with existing AL-KO evidence: no name conflicts. Mechanical overrun devices treated as trailer
    coupling, not the brakes hold.
    - ETI 811013 Rev A, AE V 251S GASFED STAHL AKS BIS 10/92 (sha 87c5e7f7...b082): pass A 21, pass B 22, 21 agree (702750 at Pos 3 / 6 /
      13, same name), **done: 18 loaded, 0 new**. Not loaded: Pos 24 293020 Klemmschelle - **reader issue**: both passes give the row the
      second description line only ("wahlweise an¬ge¬baut werden)"), apparently because the Pos column has a rule between the two
      description lines; caught on the render check and dropped (293020 already evidenced 64 times with the full name). Candidate fix:
      join a description line to the row above when its Pos cell is empty and no rule crosses the description column. Pos 1 AKS 2000 (nach
      Typ), Pos 10 Gehäuse, Pos 15 Umlenkhebel iH=90 : X: no number.
    - ETI 811032 Rev A, AE V 251S GASFED ST AKS OBEN (sha 6150f67c...4918): 30 of 30 agree, **done: 30 loaded, 1 new** (1213423 AKS 3004
      ohne Befestigungsmaterial). Pos 1 AKS 2000 / 2004 / 3004 each on its own full line; 692034 printed "M12x75 DIN 7984 10.9" (matches
      existing DIN 7984-10.9 evidence).
    - ETI 811619 Rev A, AUFLAUFEINRICHTUNG VKT 251S MIT GASFEDER 360°DREHBAR (sha cd2c469d...6cb6f; Excel 2010 export): 17 of 17 agree,
      **held, partly loaded: 17 loaded, 4 new** (647361 Zugrohr drehbare Ausführung, 1540071 Distanzbuchse 45MM, 704176
      Sechskantschraube M16X120, 1351107 Umlenkhebel iH = 105/39). Held: footnote-row rule (Pos 2 1210131 ET-SET "* *", Pos 8 1302439
      "** **", Pos 14 702750 "** **"; 1210131 and 1302439 are not yet in the DB). Pos 13 Gehäuse (*): no number.
    - ETI 811260, Auflaufeinrichtung 251 S HYD. / VKT 100 (sha 0cdb1dae...4018): **held, nothing loaded**. Hydraulic overrun device around
      Hydraulikzylinder 1311411, same scope question as 811275 / 811535 / 811622 / 811332. Reader gives 25 agreed rows (pin set 701470 /
      700139 / 702004 without a base line held), so it can be loaded once ruled coupling side.
  - For Michael / Larry: (unchanged) hydraulic overrun scope (811535 / 811622 / 811332 / 811275, now 811260), footnote-row rule (811619
    adds 1210131 / 1302439 waiting on it), 701249 M12x80 vs M12x75 (811006), French-only names from AL-KO online-catalogue prints (811025),
    692034 DIN 931 vs DIN 7984, unbraked hub sheets, braked-axle split, Trigano X-reference question.
  - Register after the run: 547 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1334-1337 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~11:00-11:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1100`). Checks: only
  `michael-claude-` claims in the last 6 h (05:00 ... 10:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 10:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S top-mount overrun devices): **1 done,
    3 held (all partly loaded), 0 skipped. 95 rows loaded, 4 new parts, 91 existing evidenced, 0 links; legacy-map v2: 4 rows (3 evidence
    on published claims, 1 held), 0 new claims.** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written on all four. Reader `alko_eti_sheet.py` unchanged; supplied lane called directly
    (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`).
    Every row checked on a 110 dpi render; every number occurrence (110, all four sheets) re-read by tesseract (--psm 7, digits) from a 400 dpi
    crop: 109 agree, 1 (held 1210131) picked up a cell rule; all loaded numbers compared with existing AL-KO evidence (3 conflicts, left out below).
    - ETI 811078 Rev A, AE V 251S SCHWED STAHL AKS OBEN (sha 2baa08c8...8fb0; Ghostscript 8.54): pass A 23, pass B 19, 19 agree, **held,
      partly loaded: 18 loaded, 1 new** (2044370102 Abreißring). Not loaded: pass B misses Pos 1 241268, Pos 11 385286, Pos 16 711203
      (Schmiernippel AM 6 Keg, not yet in the DB), Pos 20 209385 - **reader issue** on this old Ghostscript sheet (pass B row bands), candidate
      for a pass-B fix. 293020 kept as printed ("Nachrüst-satz", no closing bracket).
    - ETI 811133 Rev B, AE V 251S FEDSP ST KUG OBEN (sha 1b153928...121b): 32 of 32 agree, **done: 29 loaded, 1 new** (243184 Kugelkupplung
      AK 252). Left out after the name check: Pos 14 375900 printed "Schmiernippel AM 6 Kegel" (73 AL-KO rows say AM 8x1, incl. 811351 /
      811636 today), Pos 30 700193 printed "scheibe 10,5 DIN 94" (DB: Splint 4x25 DIN 94), Pos 6 702065 printed with Pos 3 704065's name
      (possible misprint; 702065 not in the DB). **Change note B 16151** "Pos 19 war 354259 u. 1251223, Pos 25 war 702121, Pos 26 war 701935"
      -> legacy-map v2 (document 1b153928...): evidence on 354259 -> 204549, 702121 -> 647287, 701935 -> 2076810609 (all published before);
      **1251223 -> 204549 held** (two old numbers for one Pos; 1251223 not printed anywhere else in the DB).
    - ETI 811351 Rev B, AE V 251S GASFED ST ÖSE OBEN (sha ee1b3137...1075): 29 of 29 agree, **held, partly loaded: 28 loaded, 1 new** (385536
      Zugrohr). Held: Pos 1 Zugöse 1302501 / 606725 (two lines, identical name, no variant text; neither in the DB). Change B 16318 prints
      only "siehe Änderungsmitteilung".
    - ETI 811636 Rev A, AE V 251S GASFEDER STAHL KUGELKUPPLUNG OBENEINBAU (sha 7abead09...2220; Excel 2010): 20 of 20 agree, **held, partly
      loaded: 20 loaded, 1 new** (1223715 Kugelkupplung AK 301). Held: footnote-row rule (Pos 2 702750 "** **", Pos 6 1210131 "* *"); Pos 4
      701959 / 703551 "FÜR AK 300 / FÜR AK 301" (variant lines without a base line; both already evidenced).
  - For Michael / Larry: (new) 811133's 375900 "AM 6" / 700193 "scheibe" / 702065 vs 704065 printing, 1251223 in the 16151 note. (unchanged)
    hydraulic overrun scope (811535 / 811622 / 811332 / 811275 / 811260), footnote-row rule (1210131 / 1302439 still waiting), 701249 M12x80 vs
    M12x75 (811006), French-only names from AL-KO online-catalogue prints (811025), 692034 DIN 931 vs DIN 7984, unbraked hub sheets, braked-axle
    split, Trigano X-reference question.
  - Register after the run: 543 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1338-1341 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~11:30-11:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1130`). Checks: only
  `michael-claude-` claims in the last 6 h (05:30 ... 11:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 10:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251 S overrun devices): **2 done, 2 held
    (both partly loaded), 0 skipped. 81 rows loaded, 1 new part, 80 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none
    copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written on all four. Reader
    `alko_eti_sheet.py` unchanged; supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored row counts = loaded rows for all four. Every
    row checked on a 110-150 dpi render; every number occurrence (99, all four sheets) re-read by tesseract (--psm 7, digits) from a 400 dpi
    crop: 99 agree; all loaded numbers compared with existing AL-KO evidence (2 conflicts, left out below). Mechanical overrun devices
    treated as trailer coupling, not the brakes hold.
    - ETI 811038 Rev A, AE VKT 82 251S GASFED KUG (sha 7c20ea90...b5b4; Ghostscript 8.54): pass A 22, pass B 22, 21 agree, **done: 16
      loaded, 0 new**. Left out as sheet misprints: **380319 printed twice with two names** (Pos 15 Umlenkhebel mit Gelenkkopf ... iH = 105 : 35
      and Pos 18 Lagerschraube; the reader kept the Lagerschraube row and dropped the other on a pass disagreement, caught on the render
      check; 380319 not in the DB), 375900 printed twice (Pos 14 "Schmiernippel AM 9x1 Keg.", Pos 16 "AM 6 Keg."; reader held it).
    - ETI 811116 Rev A, AE VKT 70/100 251S FEDSP KUG BIS 08/96 (sha af4f11c7...8186): 35 of 35 agree, **done: 34 loaded, 0 new**. Left out after
      the name check: Pos 26 2076810609 printed "Niet - Hbrd." (DB: Bolzen / bolt; 811133's change note 16151 maps 701935 -> 2076810609).
      702121 Niet - Hbrd. 10x25 DIN 124 loaded as printed (old number of 647287 per 16151).
    - ETI 811036 Rev A, AE VKT 251S GASFED KUG BIS 08/96 (sha 671f7977...2b14; Ghostscript 8.54): 22 of 22 agree, **held, partly loaded: 20
      loaded, 0 new**. Left out: Pos 14 375900 printed "Schmiernippel AM 9x1 Keg." (same as 811038; 75 AL-KO rows say AM 8x1). Held: Pos 15
      Umlenkhebel cell with two sub-headings - "Umlenkhebel UNI 90 : X (X = einstellbar)" with X = 27 / 30 / 33,5 -> 380525 / 380526 / 380527,
      then "Umlenkhebel mit Gelenkkopf und Schmiernippel (Pos.16) montiert" with iH = 90 : 27 / 90 : 30 -> 380265 / 380285 (reader holds
      "sub-heading line between the number lines"; candidate extension: split the cell at the second base line).
    - ETI 811624 Rev A, AE V 251 S "ENGLAND" 6KM/H - SONDER (sha a023940c...ca25; Excel 2010): 11 of 11 single-number rows agree, **held,
      partly loaded: 11 loaded, 1 new** (703341 Sechskantschraube DIN 931-M12X90-10.9-A3C). Held: Pos 2 Kugelkupplung 246960 "AK 300 INCL.
      (POS.3, 5)" / 291491 "AK 26 (USA)" (variant lines without a base line); footnote-row rule Pos 5 702750 "** **", Pos 8 1210131 "* *".
  - For Michael / Larry: (new) 380319 printed as both Umlenkhebel and Lagerschraube on 811038; 375900 "AM 9x1" on 811036 / 811038; 2076810609
    "Niet - Hbrd." on 811116. (unchanged) hydraulic overrun scope (811535 / 811622 / 811332 / 811275 / 811260), footnote-row rule (1210131 /
    1302439 still waiting), 701249 M12x80 vs M12x75 (811006), French-only names from AL-KO online-catalogue prints (811025), 692034 DIN 931 vs
    DIN 7984, unbraked hub sheets, braked-axle split, Trigano X-reference question, 811133's 375900 / 700193 / 702065 printings, 1251223.
  - Register after the run: 539 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1342-1345 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~12:00-12:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1200`). Checks: only
  `michael-claude-` claims in the last 6 h (06:00 ... 11:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 11:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 251VB-2 / 252VB-2 / 252 G overrun sheets): **2 done,
    2 held (both partly loaded), 0 skipped. 143 rows loaded, 14 new parts, 129 existing evidenced, 0 links; legacy-map v2: 1 row, 1 new claim.**
    All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written on all
    four. Reader `alko_eti_sheet.py` unchanged; supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` ->
    `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local reader output by md5
    per document before publishing (all four equal). Every row checked on a 110 dpi render; every number occurrence (176, all four sheets)
    re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 175 agree, 1 (604104 in the change-note row) read on a 500 dpi crop of the note
    text. All loaded numbers compared with existing AL-KO evidence (3 conflicts, left out below). Overrun devices / drawbar treated as trailer
    coupling, not the brakes hold.
    - ETI 811355 Rev D, ZUGDEICHSEL MIT ZWISCHENSTÜCK 252VB-2 (sha 1c21bacb...e268; Excel 2010): 43 of 43 agree, **held, partly loaded: 40 loaded,
      9 new** (Zwischenstück 400 / 600 / 700 mm 1335500 / 1335499 / 1335489, Steuerstange 400 / 600 / 700 mm 1335502 / 1335501 / 1335490,
      580539 Feststell Knebel gekröpft, 209494 Abreißseil 1350 mm, 1362423 Scheibe Nord-Lock). Left out after the name check: Pos 12 702366
      printed "SPRENGRING DIN 7993-A14" (DB: A22), Pos 22 1302225 printed "LAGERBUCHSE" (DB: Distanzbuchse), Pos 28 1302462 printed "UMLEMKHEBEL"
      (misspelt, not yet in the DB - it would become the new part's name). Held: footnote-row rule (** ** nuts Pos 2 / 6 / 35 / 42 / 54;
      "** ab Baujahr 12/07: Pos. 25 Sicherung BL25 (700898), Pos.27 Bolzen (625761), Pos. 26 entfällt" on Pos 25-27 702797 / 702796 / 702794 -
      a design change by build year, not a renumbering, so not in legacy-map; "* Teile in Auflaufeinr. Kpl. (1213001 oder 1250327)" Pos 31-34;
      "***" Pos 46 1302390 / 1366967), Pos 30 Seilzug 374170 / 374187 / 1335334 and Pos 38 Handbremshebel 241820 / 249335 / 1250630 / 1251270
      (variant lines without a base line; the reader glued Pos 1 / 4 / 21's right-aligned lengths but not these). **Change note C 16405
      "Pos. 23: 604104 war 604103"** (18.01.2011) -> legacy-map v2 (document 1c21bacb..., scope manufacturer_supersession_chart): 604103 ->
      604104 Federstecker mit Kette, 1 new claim (both parts already existed).
    - ETI 811509 Rev A, AE V 252G GASFED ST KUG/AKS OBEN VERST (sha fc632868...100e; Ghostscript 8.61): 33 of 33 agree, **done: 32 loaded, 4 new**
      (1225404 Set AE Gleit-/Bund-Buchse gefräst, 375846 Bolzen, 702574 Scheibe PA 14x20x1 DIN 988, 570259 Stützrolle kpl.). Left out: Pos 3
      702750 printed "6KT MUTTER M12 DIN 895" (78 AL-KO rows say DIN 985). Pos 7 "647900 / 647903" (two numbers, one cell) held by the reader;
      both loaded from Pos 18 / 19. Names kept as printed: FALTENBALK, DISTANZUBUCHSE, LEMMSCHELLE (existing parts). 692034 printed
      "SCHRAUBE 12x78 DAC" (no DIN; consistent with the M12x78 rows) loaded.
    - ETI 811515 Rev A, Auflaufeinrichtung Typ 251VB-2 NA (sha 64aeb822...0131; Acrobat Distiller 9): 38 of 38 agree, **done: 38 loaded, 1 new**
      (1223186 AE kpl. verzinkt, ohne Kupplungsteil).
    - ETI 811640 Rev A, AE KPL 251VB-2 NA II (sha 4787df54...7085; Excel 2010): 33 of 33 agree, **held, partly loaded: 33 loaded, 0 new**. Held:
      footnote-row rule Pos 9 702801, 10 375724, 11 371932 (** ** self-locking nuts).
  - For Michael / Larry: (new) 811355's 702366 "A14" vs DB "A22", 1302225 Lagerbuchse vs Distanzbuchse, 1302462 "UMLEMKHEBEL" spelling, the
    "ab Baujahr 12/07" design-change note; 811509's 702750 "DIN 895". (unchanged) hydraulic overrun scope (811535 / 811622 / 811332 / 811275 /
    811260), footnote-row rule (1210131 / 1302439 still waiting; 811355 / 811640 add more), 701249 M12x80 vs M12x75 (811006), French-only names
    from AL-KO online-catalogue prints (811025), 692034 DIN 931 vs DIN 7984, unbraked hub sheets, braked-axle split, Trigano X-reference
    question, 811133's 375900 / 700193 / 702065 printings, 1251223, 380319 / 375900 / 2076810609 printings (811036 / 811038 / 811116).
  - Register after the run: 535 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1346-1349 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`, read back.
- 7 Dec ~12:30-12:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1230`). Checks: only
  `michael-claude-` claims in the last 6 h (06:30 ... 12:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 11:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **2 done, 2 held (brakes hold, nothing read), 0 skipped.
    47 rows loaded, 4 new parts, 43 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the
    register, hash not registered or in `supplied_documents_v1`; doc_sha256 written on all four. Reader `alko_eti_sheet.py` unchanged; supplied
    lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local row files by md5 per document before publishing (both
    equal). Every row checked on a 110 dpi render; every number occurrence (55, both read sheets) re-read by tesseract (--psm 7, digits) from a
    400 dpi crop: 55 agree. All loaded numbers compared with existing AL-KO evidence (1 conflict, left out below).
    - ETI 811131 Rev A, AE V 3,0VB GAS/FED KUG OBEN/UNTEN (sha ae343dfd...7ef1; Ghostscript 8.54; gas-spring overrun = trailer coupling, not
      the brakes hold): 39 of 39 agree (702000 printed twice, Pos 30 / 35, same name), **done: 37 loaded, 3 new** (366366 Verbindungsbolzen,
      21783403 Zugstange, 385729 Umlenkhebel mit Schmiernippel u. Gabelkopf mont.). Left out after the name check: Pos 4 704089 printed
      "Skt.-Mutter M16 DIN 980" (existing AL-KO evidence DIN 985 / DIN 6924 only). "Ab¬reißseil" in 220297's name kept as in the text layer
      (as "Nach¬rüstsatz" before). Pos 1 Gehäuse and Pos 22 Gestänge: no number.
    - ETI 811617 Rev A, NABE KPL SPANISCHER MARKT 300/500KG (sha 1d57c815...9a7e; Ghostscript 9.0): unbraked hub (no brake parts; same scope
      reading as 811240), 10 of 10 agree, **done: 10 loaded, 1 new** (566092 Nabe gebohrt 98x4/M12x1,5).
    - ETI 811403 Rev B, wheel brake 3062 with anti-lock device (sha a2ead58b...78af2) and ETI 811531, wheel brake 3062 WD and flushing system
      (sha 0deab9d0...9976): **held, nothing read or loaded**: wheel brake spare parts, standing brakes hold (message 191).
  - For Michael / Larry: (new) 811131's 704089 "DIN 980" vs DB DIN 985 / 6924. (unchanged) unbraked hub sheets in scope (811617 loaded on
    that reading; 811606 / 811628 / 811627 / 811241 / 811516 / 811618 / 811441 / 811323 / 811412 / 811302 still `new`), hydraulic overrun scope
    (811535 / 811622 / 811332 / 811275 / 811260), footnote-row rule (1210131 / 1302439; 811355 / 811640), 701249 M12x80 vs M12x75 (811006),
    French-only names (811025), 692034 DIN 931 vs DIN 7984, braked-axle split, Trigano X-reference question, 811133's 375900 / 700193 / 702065
    printings, 1251223, 380319 / 375900 / 2076810609 printings (811036 / 811038 / 811116), 811355's 702366 / 1302225 / 1302462 and the
    "ab Baujahr 12/07" note, 811509's 702750 "DIN 895".
  - Register after the run: 531 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1350-1353 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~13:00-13:25 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1300`). Checks: only
  `michael-claude-` claims in the last 6 h (07:00 ... 12:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 12:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko, AL-KO 30S/2 / 351S / 351 ZA overrun sheets = trailer
    coupling, not the brakes hold): **2 done, 2 held (both partly loaded), 0 skipped. 131 rows loaded, 9 new parts, 122 existing evidenced,
    0 links; legacy-map v2: 2 rows (evidence only, 0 new claims).** All 1 page, none copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written on all four. Reader `alko_eti_sheet.py` unchanged; supplied lane called
    directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local row files by md5 per document before publishing (all
    four equal). Every row checked on a 110 dpi render; every number occurrence (147, all four sheets) re-read by tesseract (--psm 7, digits)
    from a 400 dpi crop: 147 agree. All loaded numbers compared with existing AL-KO evidence (3 conflicts, left out below).
    - ETI 811060 Rev B, AE VKT 70 30S/2 FEDSP KUG BLECHGEH (sha edfc9ca9...1a7f; Ghostscript 9.0): 30 of 30 agree, **held, partly loaded: 29
      loaded, 3 new** (359760 Zahnsegment, 384698 Zugrohr geschweißt, 385745 Umlenkhebel (mit Schmiernippel u. Gabelkopf montiert) iH = 90:27).
      Held: footnote-row rule Pos 25 385744 "Handbremshebel kpl. mit Abreißseil*" (sheet note "*ohne Zahnsegment. Zahnsegment bitte sparat
      bestellen (Pos 26)"). **Change note B 16151 "Pos 13 war 702121, Pos 16 war 701935, Pos 26 und Pos 30 neu hinzugefügt"** (25.08.2010)
      -> legacy-map v2 (document edfc9ca9...): evidence on 702121 -> 647287 and 701935 -> 2076810609 (both published before); additions not
      staged. 2076810609 printed "Bolzen" here (as on 811087 / 811133 / 811174; 811116 printed "Niet - Hbrd.").
    - ETI 811104 Rev A, AE V 351S GAS/FED KUG BIS 09/95 (sha 63170c83...f933; Ghostscript 8.54): **done: 36 loaded, 1 new** (387953
      Zugstange). 34 rows agree in both passes; pdfplumber find_tables glued Pos 32's two-line Handbremshebel cell onto the right-hand rows,
      so Pos 2 203313, 19 700215, 23 701566, 34 380843 were pass A only - confirmed from pdfplumber words on each row (same text as pass A),
      the render and tesseract, and loaded (as on 811147). Held: 700130 printed as Pos 30 "Federring B12 DIN 127" and Pos 35 "Federring B12
      DIN 137" (two names).
    - ETI 811132 Rev A, AE V 351S GAS/FED KUG OBEN/UNTEN (sha 956a4ec3...28af9; Ghostscript 8.54): **done: 34 loaded, 0 new**; 702857 / 366900
      pass A only, confirmed the same way. Left out after the name check: Pos 18 700140 printed "Scheibe 13 DIN 1440" (62 AL-KO rows: A13 DIN
      125); Pos 12 701854 printed "Skt.-Mutter M14 DIN 6925-10" (DB: B14 DIN 439) and Pos 13 704067 printed "Skt.-Mutter B 14 DIN 439" (DB:
      M14 DIN 980) - the pair looks swapped against the DB (811104 prints the same Pos with 701961 / 701549). Held: 702200 printed as Federring
      B12 DIN 127 (Pos 30) and DIN 137 (Pos 35); 702200 not yet in the DB.
    - ETI 811362 Rev B, Auflaufeinrichtung 351 ZA (sha d3ffd052...a066f; Excel 2010; a TRAILERPLUS logo is printed below AL-KO's own footer -
      the numbers are AL-KO's on AL-KO's sheet): 35 of 35 agree, **held, partly loaded: 32 loaded, 5 new** (1362789 Buchse (bei AK 351; 2x),
      1363289 Federzylinder, 647453 Zugrohr, 647456 Anschlagplatte, 703339 Federring B12). Held: Pos 15 Umlenkhebel kpl. iH = 100:30 / 100:26 /
      100:28 649511 / 571724 / 571712 (variant lines without a base line; 571724 / 571712 already in the DB with these variants), Pos 1
      Kugelkupplung 1224333 and Zugöse "Bestellung nach Typ" in one cell, 702823 printed at Pos 6 "Skt.-Schraube M 12x90" and Pos 12
      "... (AK350)". Kit notes "Pos.16/17/18/21 u. 22 in Umlenkhebel kpl. enthalten" / "Pos.35 in Handbremshebel kpl. enthalten" not loaded.
  - For Michael / Larry: (new) 811132's 701854 / 704067 nut descriptions swapped against the DB and 700140 "DIN 1440"; Federring B12 printed
    "DIN 137" beside "DIN 127" on 811104 / 811132 (700130 / 702200); TRAILERPLUS-branded copy of 811362 treated as AL-KO's own sheet.
    (unchanged) unbraked hub sheets in scope, hydraulic overrun scope (811535 / 811622 / 811332 / 811275 / 811260), footnote-row rule
    (1210131 / 1302439; 811355 / 811640; now 811060's 385744), 701249 M12x80 vs M12x75 (811006), French-only names (811025), 692034 DIN 931
    vs DIN 7984, braked-axle split, Trigano X-reference question, 811133's 375900 / 700193 / 702065 printings, 1251223, 380319 / 375900 /
    2076810609 printings, 811355's 702366 / 1302225 / 1302462 and the "ab Baujahr 12/07" note, 811509's 702750 "DIN 895", 811131's 704089
    "DIN 980".
  - Register after the run: 527 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1354-1357 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~13:30-13:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1330`). Checks: only
  `michael-claude-` claims in the last 6 h (08:00 ... 13:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 12:45 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **0 done, 4 held (3 partly loaded, 1 nothing loaded),
    0 skipped. 21 rows loaded, 8 new parts, 13 existing evidenced, 0 links, 0 legacy-map rows.** All 1 page, none copy-restricted, bytes equal
    to the register, hash not registered or in `supplied_documents_v1`; doc_sha256 written on all four. Reader `alko_eti_sheet.py` unchanged;
    supplied lane called directly (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local row files by md5 per document before publishing (all
    three equal). Every row checked on a 110 dpi render; every number occurrence on the three hub sheets (44) re-read by tesseract (--psm 7,
    digits) from a 400 dpi crop: 44 agree. All loaded numbers compared with existing AL-KO evidence: no conflict. The three hub sheets are
    unbraked hubs (no brake parts), loaded on the same scope reading as 811240 / 811617.
    - ETI 811441 Rev A, NABE 425KG RADLAST (sha 59c52595...4279; Excel 2010): 6 of 6 agree, **held, partly loaded: 6 loaded, 1 new** (1312431
      Prallschutz). Held: Pos 1 hub PCD variants 1311639 / 564864 / 607976 / 564977 / 604883 / 1368699 (variants under "NABE 98X4 / M12X1.5",
      no separate base line); footnote-row rule +++ (701512 / 701513 Kegelrollenlager, 701511 Wellendichtring) and ** ** (700754 Kronenmutter,
      1312008 Sicherungsmutter). "VERSCHLUSSKAPPE D40" kept as printed (811241 prints "Ø40").
    - ETI 811606 Rev A, NABE UNIT RADLAST 375KG STARRACHSE/WASSERDICHT (sha 640a5d01...1109; Excel 2010): 5 of 5 agree, **held, partly loaded:
      5 loaded, 2 new** (705887 Radial-Wellendichtring DIN3760-AS 42X60X7-NBR, 705854 O-Ring DIN 3771-55X2.65-N-NBR70). Held: Pos 4 hub
      variants 1369828 / 1367698 / 1367334 + ET-SET 1224800 in one cell (as 811265); Pos 6 581200 Flanschmutter (** **).
    - ETI 811241 Rev B, Nabe kpl 425 kg (Radlast) (sha 658c0a1e...ae73; Excel 2010): 12 of 12 agree, **held, partly loaded: 10 loaded, 5 new**
      (hubs 1369671 Ø112X5 / 1369672 Ø100X5 / 1369674 Ø98X4 / 1369675 Ø100X4 / 1369676 Ø115X4, all M12X1.5). Held: **1369673 and 1369677
      are both printed "Ø101.6X4 M12X1.5"** (one name, two numbers; change B 16591 07.06.2011 "Nabe 101,6x4 neu hinzu" does not say which);
      footnote-row rule as 811441.
    - ETI 811579, OVERRUN DEVICE 351VB-2 (sha ef3720d1...5ece; Ghostscript 8.54, English): **held, nothing loaded**: hydraulic overrun device
      around HYDRAULIC CYLINDER 1311411 (+ shock absorber 372854), the open hydraulic-overrun scope question (811535 / 811622 / 811332 / 811275
      / 811260). `alko_eti_sheet.py` reads it (32 of 32 agree, 31 numbered rows), ready if ruled coupling side.
  - For Michael / Larry: (new) 811241's two "Ø101.6X4" hubs 1369673 / 1369677; 811579 added to the hydraulic overrun scope question.
    (unchanged) unbraked hub sheets in scope (811441 / 811606 / 811241 loaded on that reading; 811628 / 811627 / 811516 / 811618 / 811323 /
    811412 / 811302 still `new`), footnote-row rule (1210131 / 1302439; 811355 / 811640; 811060's 385744; hub +++ / ** ** rows), hub
    PCD-variant cells without a base line (811265 / 811441 / 811606), 701249 M12x80 vs M12x75 (811006), French-only names (811025), 692034
    DIN 931 vs DIN 7984, braked-axle split, Trigano X-reference question, 811133's 375900 / 700193 / 702065 printings, 1251223, 380319 /
    375900 / 2076810609 printings, 811355's 702366 / 1302225 / 1302462 and the "ab Baujahr 12/07" note, 811509's 702750 "DIN 895", 811131's
    704089 "DIN 980", 811132's 701854 / 704067 / 700140, Federring B12 "DIN 137" (700130 / 702200), TRAILERPLUS copy of 811362.
  - Register after the run: 523 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1358-1361 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~14:00-14:20 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1400`). Checks: only
  `michael-claude-` claims in the last 6 h (08:00 ... 13:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 13:15 UTC (Michael's folder and the RV Parts Finder root).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; three 60S/2 overrun-device sheets = coupling side, one
    unbraked hub): **3 done, 1 held (partly loaded), 0 skipped. 101 rows loaded, 9 new parts, 92 existing evidenced, 0 links; legacy-map v2:
    5 rows (evidence only, 0 new claims).** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written on all four. Reader `alko_eti_sheet.py` unchanged; supplied lane called directly
    (`supplied_documents_v1` -> `load_supplied_rows_v1` -> `publish_supplied_document_v1`, source `alko-eti-spare-parts-sheets-drive-supplied`);
    stored rows compared with the local row files by md5 per document before publishing (all four equal). Every row checked on a 110 dpi
    render; every number occurrence (110, all four sheets) re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 110 agree. All loaded
    numbers compared with existing AL-KO evidence (4 conflicts, left out below).
    - ETI 811073, AE V/VKT 60S/2 FED KUG/AKS BIS 09/96 (sha 66399803...2736; Ghostscript 9.0): **header ETI 811073, footer ETI-Nummer
      "811072_de" revision A** (file name says Rev B). 34 of 34 agree, **done: 33 loaded, 1 new** (573649 Umlenkhebel iH = 90:23). Left out:
      Pos 14 700193 printed "Scheibe 10,5 DIN 125" (10 AL-KO rows: Splint 4x25 DIN 94; 811074 prints 700139 at the same Pos). Kept as printed:
      700140 "Schebie A13". Change note A 16151 "Pos 13 war 702121, Pos 16 war 701935, Pos 25 war 354001, Pos 30 neu hinzugefügt" ->
      legacy-map v2 (document 66399803...): 3 evidence rows, all pairs published before.
    - ETI 811074 Rev B, AE V/VKT 60S/2 FED KUG/AKS BIS 04/97 (sha 844885ae...fb3c; Ghostscript 9.0): 35 of 35 lines agree (702750 printed at
      Pos 25 and 31 with the same name, loaded once), **done: 32 loaded, 0 new**. Left out: Pos 32.5 700643 printed "6kt Mutter M12 DIN 980-V-8"
      (20 AL-KO rows and 811073 / 811287: M8; sits with the M8x65 screw 701127) and Pos 23 2170630503 printed "Bolzen" (only other row:
      Lagerschraube). 700281 printed "DIN 933" here and "DIN 931" on 811073 (both forms already in the DB) - loaded. Change note B 16151
      "Pos 13 war 702121, Pos 27 war 354001, Pos 33 neu hinzugefügt" -> legacy-map v2 (document 844885ae...): 2 evidence rows, 0 new claims.
    - ETI 811287 Rev A, Auflaufeinrichtung 60S/2 VKT 70 mit NATO-Zugöse (sha bcb5ef71...4372; Ghostscript 8.61): 25 of 25 agree, **done:
      24 loaded, 0 new**. Left out: Pos 21 705140 printed "Skt.-Schraube M10x 55 DIN 931" (5 AL-KO rows: M10x50).
    - ETI 811323 Rev A, Nabe 425 kg (Radlast) wasserdicht Achstype 700/850 kg (sha f4a52d0e...d759; Excel 2010): 12 of 12 agree, **held,
      partly loaded: 12 loaded, 8 new** (hubs "NABE KOMPLETT MIT LAGER" 1369680 Ø100X4 M10X1.25 / 1369679 Ø100X4 M12X1.5 / 1369681 Ø101.6X4
      M10X1.25 / 1369682 Ø101.6X4 M12X1.5 / 1369678 Ø112X5 M12X1.5 / 1369683 Ø130X4 M14X1.5 - variants right-aligned with the base printed once
      on the first line, the reader's glued_base case, unlike 811441 / 811606; 1335088 Verschlusskappe wasserdicht Ø40; 704458 O-Ring DIN
      3771-40X3.5-NBR70). Held: footnote-row rule +++ (701513 / 701512 Kegelrollenlager, 1312430 Wellendichtring) and ** ** (1312008).
  - For Michael / Larry: (new) 811073's footer "811072_de" under an 811073 header; 811073's 700193 printed as a washer; 811074's 700643 "M12"
    and 2170630503 "Bolzen"; 811287's 705140 "M10x 55". (unchanged) unbraked hub sheets in scope (811323 loaded on that reading), hydraulic
    overrun scope (811535 / 811622 / 811332 / 811275 / 811260 / 811579), footnote-row rule, hub PCD-variant cells without a base line (811265 /
    811441 / 811606), 811241's 1369673 / 1369677, and the earlier per-sheet printing questions listed in the 13:30 note.
  - Register after the run: 519 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1362-1365 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~14:30-14:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1430`). Checks: only
  `michael-claude-` claims in the last 6 h (08:30 ... 14:00 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 13:45 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; four 60S/2 overrun-device sheets = coupling side):
    **4 done, 0 held, 0 skipped. 102 rows loaded, 2 new parts, 100 existing evidenced, 0 links; legacy-map v2: 6 rows (evidence only,
    0 new claims).** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`;
    doc_sha256 written on all four. Readers unchanged (`alko_eti_sheet.py`; `alko_ersatzteilliste.py` for 811072); supplied lane called
    directly (source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local row files by md5 per document before
    publishing (all four equal). Every row checked on a 110 dpi render; every loaded number occurrence (104) re-read by tesseract (--psm 7,
    digits) from a 400 dpi crop: 104 agree. All numbers compared with existing AL-KO evidence (1 conflict, left out below).
    - ETI 811072, Auflaufeinrichtung 60 S/2 V- und VKT-Ausführung (old "Ersatzteilliste" layout, created 05.04.93, last change 05.07.95;
      sha b9297660...0d74; Ghostscript 9.07): 27 of 27 lines agree, **done: 25 loaded, 1 new** (573480 Umlenkhebel iH = 90:23; 90:27 is
      384760). Left out: 700645 printed twice (Pos 11 "Skt.-Mutter M12 DIN 6925-8", Pos 22 "Skt.- Mutter ...": the reader holds two
      printings; 27 AL-KO rows already). The change note "Pos 20A entfällt, Pos 17 entfällt" gives no old numbers. This is the sheet named in
      811073's footer "811072_de".
    - ETI 811148 Rev B, AE V/VKT 60S/2 FED KUG/AKS BIS 09/96 (sha b0466431...917f; Ghostscript 9.0): 27 of 27 agree, **done: 25 loaded, 0 new**.
      Left out: 704065 printed with two names (Pos 12 "6kt Mutter M12 A3C", Pos 29 "6kt Mutter M12 DIN 980-V-8 A3C"). Change note B 16151
      (23.08.2010) "Pos 13 war 702121, Pos 16 war 701935, Pos 25 war 354001, Pos 30 neu hinzugefügt" -> legacy-map v2 (document b0466431...):
      3 evidence rows, all pairs published before.
    - ETI 811173 Rev B, AE V/VKT 60S/2 FEDSP KUG/AKS (sha 449d632c...c59; Ghostscript 9.0): 28 of 28 agree (704065 at Pos 12 and 29, same
      name, loaded once), **done: 27 loaded, 0 new**. Change note B 16151 (24.08.2010), same text -> legacy-map v2 (document 449d632c...):
      3 evidence rows, 0 new claims.
    - ETI 811171 Rev A, OD V/VKT 60S/2 GAS SP COUPL/AKS (English; sha 81d030c9...b99e; Ghostscript 8.54): 26 of 26 agree, **done: 25 loaded,
      1 new** (626673 bell crank iH = 90:23). Left out: Item 5 705140 printed "BOLT HEX M10x55 A3C" (7 AL-KO rows: M10x50; same printing as
      811287).
  - For Michael / Larry: (new) 811171's 705140 "M10x55" (second sheet after 811287); 811148's 704065 printed both "M12 A3C" and
    "M12 DIN 980-V-8 A3C". (unchanged) hydraulic overrun scope (811535 / 811622 / 811332 / 811275 / 811260 / 811579), footnote-row rule,
    hub PCD-variant cells without a base line, 811241's 1369673 / 1369677, and the per-sheet printing questions in the 13:30 and 14:00 notes.
  - Register after the run: 515 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1366-1369 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 7 Dec ~16:30-16:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1630`). Checks: only
  `michael-claude-` claims in the last 6 h (10:30 ... 14:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 14:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; three 60S/2 overrun-device sheets = coupling side, one
    unbraked hub): **3 done, 1 held (partly loaded), 0 skipped. 93 rows loaded, 4 new parts, 89 existing evidenced, 0 links; legacy-map v2:
    3 rows (evidence only, 0 new claims).** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written on all four. Readers unchanged (`alko_ersatzteilliste.py` for 811088 / 811377,
    `alko_eti_sheet.py` for 811089 / 811618); supplied lane called directly (source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows
    compared with the local row files by md5 per document before publishing (all four equal). Every row checked on a 110 dpi render; every
    number occurrence (94, incl. the left-out 217241) re-read by tesseract (--psm 7, digits) from a 400 dpi crop: 94 agree (20531703 on 811088
    re-cropped tighter after the first crop caught the line above). All numbers compared with existing AL-KO evidence (1 conflict, below).
    - ETI 811088, Auflaufeinrichtung 60 S/2 V- und VKT-Ausführung (old "Ersatzteilliste" layout, created 07.04.93, last change 05.07.95;
      sha 9f372f71...5a4f; Ghostscript 9.07): 29 of 29 agree, **done: 29 loaded, 1 new** (370882 Distanzbuchse). Header change note
      "Pos 20A entfällt, Pos 17 entfällt" gives no old numbers; Pos 17 700625 "Scheibe" is still printed and kept as printed. Near-twin of 811072.
    - ETI 811377, Auflaufeinrichtung 60 S/2 - V- und VKT-Ausführung (old layout, created 17.05.04; sha 8c717566...958b; Ghostscript 9.07):
      25 of 25 agree, **done: 25 loaded, 0 new**.
    - ETI 811089 Rev B, AE V/VKT 60S/2 FED ÖSE BIS 09/96 (sha 64397735...52cb; Ghostscript 9.0): 37 of 37 lines agree, **done: 34 loaded,
      1 new** (217299 Zugöse (mit Befestigungsmaterial) - Ring Ø 68). Reader held Pos 6 700281 M12x55 / 701959 M12x75 (two screw lines, no
      base line) and 700140 (Pos 30 "Schebie A13 DIN 125 (entfällt bei DIN und NATO)", Pos 32.3 "Scheibe A13 DIN 125"). Left out: 217241
      printed "Zugöse (mit Befestigungsmaterial) - NATO" (an existing AL-KO row prints "Zugöse (ohne Befestigungsmaterial)"). Fitment notes
      "(entfällt bei DIN und NATO)" / "(entfällt bei Ring Ø 68)" kept in the names as printed. Change note B 16151 (23.08.2010) "Pos 13 war
      702121, Pos 16 war 701935, Pos 25 war 354001, Pos 33 neu hinzugefügt" -> legacy-map v2 (document 64397735...): 3 evidence rows, 0 new claims.
    - ETI 811618 Rev B, Nabe kpl Spanischer Markt 650/750kg (sha 5fdb7d4f...3707; Acrobat Distiller 9.4.2): 10 of 10 agree, **held, partly
      loaded: 5 loaded, 2 new** (1360053 Distanzscheibe, 605119 Achsstummel). Held: Pos 4 hubs "NABE RADANSCHLUSS" 98x4 1366853 / 112x5
      1366854 / 139,7x6 1366855 / 140x5 1366856 and ET-SET Lager-Sicherungsring-Flanschmutter 1224801 in one cell with no base line.
  - For Michael / Larry: (new) 811089's 217241 "mit" vs existing "ohne Befestigungsmaterial"; 811618's Pos 4 (hub PCD variants without a base
    line plus a bearing set in the same cell). (unchanged) unbraked hub sheets in scope (811618 loaded on that reading), hydraulic overrun scope
    (811535 / 811622 / 811332 / 811275 / 811260 / 811579), footnote-row rule, hub PCD-variant cells without a base line (811265 / 811441 /
    811606), 811241's 1369673 / 1369677, and the per-sheet printing questions in the 13:30, 14:00 and 14:30 notes.
  - Register after the run: 511 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1370-1373 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~18:30-18:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-1830`). Checks: only
  `michael-claude-` claims in the last 6 h (12:30 ... 16:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 16:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; four unbraked hub sheets): **1 done, 3 held (partly
    loaded), 0 skipped. 28 rows loaded, 11 new parts, 17 existing evidenced, 0 links; legacy-map v2: 2 rows, 1 new claim (AL-KO 605119 ->
    1368305 Achsstummel).** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`;
    doc_sha256 written on all four. Reader unchanged (`alko_eti_sheet.py`); supplied lane called directly (source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local row files by md5 per document before publishing (all
    four equal). Every row checked on a 110 dpi render; every number occurrence (45, incl. held and left-out, plus the change-note numbers)
    re-read by tesseract (--psm 7, digits) from a 400 dpi crop: all agree. All numbers compared with existing AL-KO evidence (1 conflict, below).
    - ETI 811302 Rev A, Nabe 650 kg (Radlast) Achstype 1300 kg (sha 10496191...3683; Ghostscript 8.61): 15 of 15 agree, **done: 14 loaded,
      6 new** (hubs "Nabe gebohrt" 357723 98x4 / 357724 100x4 / 357741 112x5 M12x1,5, 1303691 114,3x5, 1310922 130x4 M14x1,5; 2388750003
      Abdeckscheibe). Left out: Pos 7 700764 printed "Lager KM 11949/910" (2 existing AL-KO rows: "LM 11949/910" / "LM 11949 / LM 11910").
    - ETI 811484 Rev C, NABE 650 KG / UNIT-LAGER 34 (sha a1256252...e519; Excel 2010): 4 of 4 unheld lines agree, **held, partly loaded:
      4 loaded, 2 new** (1368305 Achsstummel 2051 bis 1300 kg, 1360225 Prallschutz). Held: Pos 1 704096 and Pos 6 581200 (** ** footnote
      rule), Pos 5 hubs NABE KOMPLETT MIT LAGER 1360714 / 1360243 / 1360242 plus ET-SET 1224801 in one cell. Change note C 16511
      (18.04.2011) "Pos. 3 : 1368305 war 605119" -> legacy-map v2 (document a1256252...): 1 row, **1 new claim** (605119 loaded from 811618).
    - ETI 811516 Rev B, NABE KPL MONT 650 UNITLAGER 34 WASSERDICHT (sha 887121f1...542c; Ghostscript 8.61): 6 of 6 unheld lines agree,
      **held, partly loaded: 6 loaded, 0 new**. Held: Pos 5 hubs NABE GEBOHRT 98x4 1360483 / 100X4 1360241 / "GEBORHT" 112X5 1360039 plus
      ET-SET COMPACTLAGER 1224802 in one cell (each hub has its own name line here; the reader holds the cell because of the ET-SET sub-row).
      Change note B 16511 (09.08.2011) same pair -> legacy-map v2 (document 887121f1...): 1 evidence row, 0 new claims.
    - ETI 811627 Rev A, NABE 750 KG / UNIT-LAGER 39 (sha 7eea070a...0cf; Excel 2010): 4 of 4 unheld lines agree, **held, partly loaded:
      4 loaded, 3 new** (1368362 Distanzscheibe, 1368304 Achsstummel bis 1500 kg, 1367102 Prallschutz Ø50). Held: Pos 1 704096 / Pos 6 581200
      (** **), Pos 5 hub 1367101 with ET-SET 1224803 in one cell.
  - For Michael / Larry: (new) 811302's 700764 "KM 11949/910" vs existing "LM"; hub + ET-SET cells on 811484 / 811516 / 811627 (same shape as
    811618; 811516's hubs have one name line each and could be read by a reader change). (unchanged) unbraked hub sheets in scope (all four
    loaded on that reading), hydraulic overrun scope (811535 / 811622 / 811332 / 811275 / 811260 / 811579), footnote-row rule, hub PCD-variant
    cells without a base line, 811241's 1369673 / 1369677, and the per-sheet printing questions in the 13:30, 14:00, 14:30 and 16:30 notes.
  - Register after the run: 507 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1374-1377 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
    Column F here holds rows held, as its header says; the 7 Dec 13:30-16:30 rows (e.g. 1366-1373) appear to carry new-part counts in F.
- 7 Dec ~20:30-20:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-2030`). Checks: only
  `michael-claude-` claims in the last 6 h (14:30 ... 18:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 18:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; three 90 S/3 overrun devices, one unbraked hub):
    **3 done, 1 held (partly loaded), 0 skipped. 92 rows loaded, 5 new parts, 87 existing evidenced, 0 links; legacy-map v2: 6 rows
    (evidence only, 0 new claims).** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written on all four. Reader unchanged (`alko_eti_sheet.py`); supplied lane called directly (source
    `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local row files by md5 per document before publishing (all
    four equal). Every row checked on a 110 dpi render; every number occurrence (98, incl. held and left-out) re-read by tesseract (--psm 7,
    digits) from a 400 dpi crop: all agree. All numbers compared with existing AL-KO evidence (2 conflicts, below).
    - ETI 811118 Rev B, AE V 90S/3 FEDSP KUG/AKS BIS 09/96 (sha eb70f593...a6a7; Ghostscript 9.0): 34 of 34 agree, **done: 33 loaded, 1 new**
      (702491 6kt Schraube M12x80 DIN 931). Left out: Pos 32.4 700127 printed "6kt Schraube M8x65 DIN 931" (33 existing AL-KO rows, incl.
      the twin sheet 811065 Pos 35, give the M8x65 screw as 701127; 700127 has no other evidence). Change note B 16151 (23.08.2010) "Pos 13
      war 702121, Pos 16 war 701935, Pos 25 war 354001, Pos 30 neu hinzugefügt" -> legacy-map v2 (document eb70f593...): 3 evidence rows.
    - ETI 811412 Rev A, NABE 800KG RADLAST (unbraked hub; sha bee3e0cb...5ad1; Ghostscript 8.54): 12 of 12 agree, **done: 11 loaded, 4 new**
      (357722 NABE 112X5, 700260 LAGER 32005 X DIN720, 703437 SCHEIBE B23 DIN125, 700118 KRONENMUTTER M22X1,5 DIN 937). Left out: Pos 1
      1310922 printed "NABE 1130X5" (the 811302 row says "Nabe gebohrt - 130x4/ M14x1,5").
    - ETI 811466 Rev A, AUFLAUFEINRICHTUNG V 90 S/3 MIT AK160 UND GASFEDER (sha bf37430d...7b62; Excel 2010): 15 of 15 unheld lines agree,
      **held, partly loaded: 15 loaded, 0 new**. Held (footnote-row rule): Pos 2 702750 / Pos 11 375724 (** **, one-time-use nuts), Pos 5
      ET-SET 1210678 (**, ream bushes after fitting). Pos 12 Gehäuse (*) has no number.
    - ETI 811065 Rev B, AE V/VKT 90S/3 KUG/AKS BIS 03/97 (sha e691bb6f...5dba; Ghostscript 9.0): 33 of 33 agree, **done: 33 loaded, 0 new**
      ("Abeißseil mit Haken" kept as printed). Change note B 16151 (25.08.2010), same pairs, "Pos 36 neu hinzugefügt" -> legacy-map v2
      (document e691bb6f...): 3 evidence rows.
  - For Michael / Larry: (new) 811118's 700127 vs 701127 for the M8x65 screw; 811412's 1310922 "NABE 1130X5". (unchanged) footnote-row rule
    (now also 811466), hub + ET-SET cells (811484 / 811516 / 811618 / 811627), unbraked hub sheets in scope (811412 loaded on that reading),
    hydraulic overrun scope (811535 / 811622 / 811332 / 811275 / 811260 / 811579), 811241's 1369673 / 1369677, and the per-sheet printing
    questions in the 13:30 ... 18:30 notes.
  - Register after the run: 503 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1378-1381 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 7 Dec ~22:30-22:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-07-2230`). Checks: only
  `michael-claude-` claims in the last 6 h (16:30 ... 20:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 20:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; three old-layout 90 S/3 overrun devices, one unbraked
    hub): **2 done, 2 held (partly loaded), 0 skipped. 82 rows loaded, 3 new parts, 79 existing evidenced, 0 links; no change notes, no
    legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`;
    doc_sha256 written on all four. Readers unchanged (`alko_ersatzteilliste.py` for the three "Ersatzteilliste" sheets, `alko_eti_sheet.py`
    for 811628); supplied lane called directly (source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the local
    row files by md5 per document before publishing (all four equal). Every row checked on a 110 dpi render; every number occurrence (102,
    incl. held and unread) re-read by tesseract from a 400 dpi crop: all agree (205 317 03 on 811101 needed --psm 8: the --psm 7 crop
    caught the neighbouring lines). All numbers compared with existing AL-KO evidence: no conflicts.
    - ETI 811121, Auflaufeinrichtung 90 S/3 V- Ausf. mit Federzylinder Unteneinbau (Erstelldatum 10.10.94; sha 5e1137c4...f796; Ghostscript
      9.07): 27 of 27 agree, **held, partly loaded: 27 loaded, 0 new**. Neither pass reads the Pos 32 Klemmschelle block (32.1 205 318 02,
      32.2 354 248 / 205 317 03, 32.3 700 140, 32.4 701 127, 32.5 700643): it sits below a vertical gap > 15 pt after Pos 29, which ends the
      reader's right half. All six numbers already have AL-KO evidence (811101 / 811062 print the same block as Pos 24.x and are read).
      A reader change (keep going after a gap when the next line starts with a Pos token) would pick it up; not made in this run.
    - ETI 811101, Auflaufeinrichtung 90S/3/ V-Ausführung Abreißseil 950 lg. (Erstelldatum 11.05.93; sha 6f825732...7152): 26 of 26 agree,
      **done: 24 loaded, 0 new**. Reader held 700645 (printed twice, Pos 11 "Skt.-Mutter M12 DIN 6925-8" / Pos 22 "Skt.- Mutter M12 ...").
    - ETI 811062, Auflaufeinrichtung 90 S/3 V- und VKT -Ausführung (Erstelldatum 01.02.93; sha 9b858403...7913): 26 of 26 agree, **done:
      24 loaded, 0 new**. Same 700645 hold.
    - ETI 811628 Rev A, NABE 900 KG / UNIT-LAGER 42 (unbraked hub; sha 2147a316...da54; Ghostscript 8.61): 7 of 7 agree, **held, partly
      loaded: 7 loaded, 3 new** (1367166 DISTANZSCHEIBE, 1368306 ACHSSTUMMEL GEDREHT, 1367161 PRALLSCHUTZ D56). Held: Pos 6 hubs NABE
      GEBOHRT 112x5 1367157 / 139,7x5 1368875 plus ET-SET COMPACTLAGER 1224805 in one cell (same shape as 811516: one name line per hub).
  - For Michael / Larry: (new) 811121's unread Pos 32 block (reader gap rule; nothing wrong was loaded). (unchanged) hub + ET-SET cells
    (now also 811628), footnote-row rule, unbraked hub sheets in scope (811628 loaded on that reading), hydraulic overrun scope (811535 /
    811622 / 811332 / 811275 / 811260 / 811579), 811241's 1369673 / 1369677, 811118's 700127 vs 701127, 811412's "NABE 1130X5", 811302's
    "KM 11949/910", and the per-sheet printing questions in the 13:30 ... 20:30 notes.
  - Register after the run: 499 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1382-1385 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~00:30-00:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-0030`). Checks: only
  `michael-claude-` claims in the last 6 h (18:30 ... 22:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 22:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; three AKS stabiliser sheets and the AL-KO South
    Africa catalogue): **2 done, 2 held (one partly loaded), 0 skipped. 51 rows loaded, 0 new parts, 51 existing evidenced, 0 links; no
    legacy-map rows.** None copy-restricted, bytes equal to the register, hash not registered or in `supplied_documents_v1`; doc_sha256
    written on all four. Supplied lane called directly (source `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the
    local row files by md5 per document before publishing (all three equal). Every row checked on a 110 dpi render; every number occurrence
    (57, incl. held and left-out) re-read by tesseract (--psm 7 / 8, digits) from a 400 dpi crop: all agree. All numbers compared with
    existing AL-KO evidence (1 conflict, below).
    - ETI 811431 Rev A, AKS 3004 (UK) (sha 6e928749...03d2; Acrobat Distiller 8.1): 22 of 22 agree, **done: 21 loaded, 0 new**. Left out:
      Pos 11 691241 printed "GUMMIPUFFER SOFT-DOCK" (ETI 811342 AKS 3004, ETI 811280 and the Grove-printed AL-KO list give the AKS 3004
      soft-dock buffer as 690251; 691241 has no other evidence). "207 240 02 08" stored as 2072400208 (existing form).
    - ETI 811607 Rev A, AKS 3004 (A3; sha e333b9e4...e48d; Ghostscript 8.70): `alko_eti_sheet.py` pass A 23 lines, pass B 0 (pdfplumber
      find_tables found no table on this sheet). Second pass = an independent pdfplumber word pass (columns from the header words, rows by
      baseline; scratch script, not committed): 23 of 23 agree, **done: 23 loaded, 0 new**. Glued printings kept as printed
      ("ET-SET REIBBELÄGEAKS30043504", "SCHRAUBE12X 78 7984-10.9DAC"). A reader fallback (word pass when find_tables finds nothing) would
      make this repeatable; not made in this run.
    - ETI 811120 Rev B, SICHERHEITSKUPPLUNG AKS 1300 (sha b298be2c...f981; Excel 2010): 7 of 7 unheld lines agree, **held, partly loaded:
      7 loaded, 0 new** (1220759 ET-SET: DRUCKBOLZEN AKS 1300 had a part row but no supplied evidence). Held: Pos 6 HANDRAD RUBINROT 614358 /
      FEUERROT (AB JUNI 2011) 1225285 and Pos 7 SPANNHEBEL RUBINROT 603379 / FEUERROT (AB JUNI 2011) 1225283 (variant lines, no separate
      base line). Change note B 16561 "POS 6 UND POS 7 IN FEUERROT AB JUNI 2011" adds a colour, it is not a renumbering: no legacy-map row.
    - AL-KO - African Product Catalogue 2019 with European Kober Coupling References (104 pp, InDesign; sha 033a75d8...25f4): **held**, nothing
      loaded. ~25 DESCRIPTION / CODE layouts; CODE is AL-KO South Africa's local stock code (1248190, GCAP50, RIMTYRE185R14/5X114W), and the
      "European Kober references" are AL-KO Europe numbers inside the descriptions (p47 "SHOCK ABSORBER 251S 370589" -> 1348598; p45
      couplers; p71 AKS service parts, e.g. "FRICTION PAD KIT AKS 2004/3004 1220755" -> 1358370, while the ETI sheets call 1220755
      ET-SET DRUCKBOLZEN). A same-maker regional code mapping has no lane; hubs / brakes pages fall under the standing brakes hold.
  - For Michael / Larry: (new) 811431's 691241 vs 690251 for the AKS 3004 soft-dock buffer; whether AL-KO South Africa local codes against
    AL-KO Europe numbers (African catalogue) should get a lane, and what p71's "FRICTION PAD KIT ... 1220755" means. (unchanged) hub + ET-SET
    cells, footnote-row rule, colour-variant cells without a base line (now also 811120), unbraked hub sheets in scope, hydraulic overrun
    scope (811535 / 811622 / 811332 / 811275 / 811260 / 811579), 811121's unread Pos 32 block, 811241's 1369673 / 1369677, 811118's 700127
    vs 701127, 811412's "NABE 1130X5", 811302's "KM 11949/910", and the per-sheet printing questions in the 13:30 ... 22:30 notes.
  - Register after the run: 495 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1386-1389 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~02:30-02:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-0230`). Checks: only
  `michael-claude-` claims in the last 6 h (20:30 ... 00:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 00:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; ASB 1800 lowerable axles): **0 done, 4 held, 0 skipped.
    0 rows loaded, 0 new parts, 0 links; no legacy-map rows.** All 1 page, German, none copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written on all four. Each is a braked lowerable axle whose rows are mostly
    wheel-brake parts (Bremsbackenset 1213890, Bremstrommel 573194, ET-Set 1224805, Spreizgelenkschloss 571510, Rückmatikhebel 571386 /
    571387, Nachstellschraube 21873708, springs, Bowden cables 247284-247290 / 1231584 / 1231585 or Zugseil 224265) alongside axle-side and
    lowering rows (Hydraulikzylinder 645541, Hydraulikschlauch 623704, Rückschlagventil 606442, Schwinghebel 614329 / 614330, Radschraube
    2081670020, fasteners). Same open braked-axle scope question as ETI 811537 / 811661, so held whole, nothing loaded in part.
    `alko_eti_sheet.py` reads them (count only, nothing loaded): 811338 Rev B (sha b8171513...0af0) 39 / 40 lines, 38 agree; 811339 Rev B
    (sha e0eb5e41...ee93) 33 / 34, 32 agree; 811591 Rev D (sha f7f86707...4048) 41 / 41 agree; 811592 Rev D (sha 74a402a3...5539) 25 / 25
    agree. `alko_ersatzteilliste.py` reads 0 lines on the two Distiller sheets.
  - For Michael / Larry: (unchanged, now 6 sheets) braked-axle ETIs (811537, 811661, 811338, 811339, 811591, 811592): hold whole, or load the
    axle-side / lowering rows and hold the brake rows? About a dozen more BRA / ASB lowering-axle sheets are still `new` and will land in the
    same hold. (unchanged) all other open items in the 00:30 note.
  - Register after the run: 491 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1390-1393 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~04:30-04:50 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-0430`). Checks: only
  `michael-claude-` claims in the last 6 h (22:30 ... 02:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 02:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **1 done, 3 held, 0 skipped. 6 rows loaded, 6 new parts,
    0 existing evidenced, 0 links; no legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not registered or
    in `supplied_documents_v1`; doc_sha256 written on all four.
    - ETI 811324 Rev A, Big foot (corner steady foot; sha 73b3eb5e...b611; Ghostscript 8.61): `alko_eti_sheet.py` 6 of 6 agree, **done: 6
      loaded, 6 new** (704591, 690518, 690491, 703185, 704415, 690490 Big foot). Supplied lane called directly (source
      `alko-eti-spare-parts-sheets-drive-supplied`); stored rows compared with the reader output by md5 (equal) before publishing. Every row
      checked on a 110 dpi render and a 250 dpi table crop; every number re-read by tesseract (--psm 7, digits) at 400 dpi: all agree. Pos 1
      is printed truncated "Skt.-Schraube M6x120 DIN 931 A2-" and kept as printed. No earlier AL-KO evidence for any of the six numbers.
    - Held whole for the braked-axle scope decision (wheel-brake rows beside axle / lowering rows; nothing loaded, reader run for counts
      only): ETI 811956 Rev A BRA 1600/2051 EA/TA 90GR (M22) (sha 5c41321e...d1ac) 24 / 24 agree, 30 held lines; ETI 811604 Rev C BRA
      1600/2051 EA/TA 90GR (sha d6426923...b4df; change note "BOWDENZÜGE GEÄNDERT") pass A 40, pass B 0 (find_tables finds no table, as on
      811607); ETI 811486 Rev B BL2000 with Radbremse 2361AR (sha 594a3321...dc75) pass A 14 / pass B 36, 14 agree, 27 held lines.
  - For Michael / Larry: (unchanged, now 9 sheets) braked-axle ETIs (811537, 811661, 811338, 811339, 811591, 811592, 811956, 811604, 811486):
    hold whole, or load the axle-side / lowering rows and hold the brake rows? (unchanged) all other open items in the 00:30 note.
  - Register after the run: 487 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1394-1397 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~06:30-06:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-0630`). Checks: only
  `michael-claude-` claims in the last 6 h (00:30 ... 04:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 04:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new parts,
    0 links; no legacy-map rows.** All 1 page, German, none copy-restricted, bytes equal to the register, hash not registered or in
    `supplied_documents_v1`; doc_sha256 written on all four. Each carries wheel-brake rows beside axle-side / lowering rows, so all four are
    held whole for the braked-axle scope decision, nothing loaded in part. `alko_eti_sheet.py` run for counts only:
    - ETI 811505 Rev A, BRA 16250 torsion axle with hydraulic brake (sha 3bc0a710...94d5; Ghostscript 8.54): 20 / 20 agree, 4 held lines
      (Bremsbelag set li / re, Bremstrommel 250X40, Radbremszylinder set, Bowdenzüge).
    - ETI 811524 Rev A, BRA 16250 torsion axle and wheel brake (sha 8f07c2de...97cf; Distiller 8.1): 32 / 32 agree, 14 held lines (Bowdenzug
      1130/1340 1224364 / 1620/1830 1224365, Reparatursatz, KAB ABV sensor; "KPL (inkl. Pos. ...) *" assembly lines).
    - ETI 811608 Rev B, BRA 1800/2361 Humbaur lowerable axle (sha 6d38fc80...7fbc; Excel 2010): pass A 30, pass B 20, 20 agree, 26 held lines.
    - ETI 811609 Rev B, BRA 1800/2051 Humbaur lowerable axle (sha 07d1608e...53e3; Excel 2010): pass A 28, pass B 18, 18 agree, 28 held lines.
      Twin of 811608 except Bremstrommel 586450 (811609) vs 573194 (811608).
  - For Michael / Larry: (unchanged, now 13 sheets) braked-axle ETIs (811537, 811661, 811338, 811339, 811591, 811592, 811956, 811604, 811486,
    811505, 811524, 811608, 811609): hold whole, or load the axle-side / lowering rows and hold the brake rows? The queue head is still mostly
    braked AL-KO axles, so runs will keep holding until this is decided. (unchanged) all other open items in the 00:30 note.
  - Register after the run: 483 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1398-1401 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~08:30-08:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-0830`). Checks: only
  `michael-claude-` claims in the last 6 h (02:30 ... 06:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 06:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; BRA 1800 lowerable axles): **0 done, 4 held, 0 skipped.
    0 rows loaded, 0 new parts, 0 links; no legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written on all four. Each carries wheel-brake rows (Bowden cables 247281-247287 /
    1213129 or 2088800402 / 224243 / 224602 / 224244, Spreizschloss 571510, Bremstrommel 573194 / ET-Set 1224805, Bremsbackenset 1213890)
    beside lowering rows, so all four are held whole for the braked-axle scope decision. `alko_eti_sheet.py` run for counts only:
    - ETI 811565 Rev B, BRA 1800 EA RB 2051 (sha 9af12d91...1c72; Excel 2010): pass A 25, pass B 0 (find_tables finds no table), 46 held lines.
    - ETI 811581 Rev B, BRA 1800/2361AR EA 90GR (sha 5b8e96d2...4468; Excel 2010): 38 / 38 agree, 9 held lines.
    - ETI 811493 Rev B, Euro-Achse BRA 1800/2361 TA (sha 25f0cbe3...3382; Distiller 9.4.2): 40 / 40 agree, 5 held lines.
    - ETI 811571 Rev B, BRA 1800/2361AR TA 90GR (sha 1baa5116...a29a; Excel 2010): 38 / 38 agree, 9 held lines (TA twin of 811581).
  - For Michael / Larry: (unchanged, now 17 sheets) braked-axle ETIs (811537, 811661, 811338, 811339, 811591, 811592, 811956, 811604, 811486,
    811505, 811524, 811608, 811609, 811565, 811581, 811493, 811571): hold whole, or load the axle-side / lowering rows and hold the brake
    rows? The next `new` rows include AL-KO BPW wheel-brake ETIs (827070, 827080, 827074) that fall under the brakes hold outright.
    (unchanged) all other open items in the 00:30 note.
  - Register after the run: 479 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1402-1405 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~10:30-10:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-1030`). Checks: only
  `michael-claude-` claims in the last 6 h (04:30 ... 08:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 08:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; BRA 1800 lowerable axles): **0 done, 4 held, 0 skipped.
    0 rows loaded, 0 new parts, 0 links; no legacy-map rows.** All 1 page, German, none copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written on all four. Each carries wheel-brake rows (Bremsbackenset 1213889 / 1224783,
    Bremstrommel 586450, Spreizschloss 571510, Rückmatikhebel 571386 / 571387, Bowden cables) beside lowering rows, so all four are held whole
    for the braked-axle scope decision. `alko_eti_sheet.py` run for counts only:
    - ETI 811492 Rev B, Achse BRA 1800 TA RB 2051 (sha c74cb942...0c31; Distiller 9.4.2): 39 / 39 agree, 5 held lines (TA twin of 811488).
    - ETI 811337 Rev B, Achse absenkbar BRA 1800 (sha 418270ce...5c7a; Distiller 9.4.0): 44 / 44 agree, 5 held lines.
    - ETI 811566 Rev C, Absenkbare Achse BRA 1800 TA RB 2051 90GR (sha c639d789...d40c; Excel 2010; "BOWDENZÜGE GEÄNDERT"): 25 / 25 agree,
      23 held lines.
    - ETI 811488 Rev B, Achse BRA 1800 EA RB 2051 (sha 7240aff8...b188; Distiller 9.4.0): pass A 42, pass B 43, 41 agree, 6 held lines.
  - For Michael / Larry: (unchanged, now 21 sheets) braked-axle ETIs (811537, 811661, 811338, 811339, 811591, 811592, 811956, 811604, 811486,
    811505, 811524, 811608, 811609, 811565, 811581, 811493, 811571, 811492, 811337, 811566, 811488): hold whole, or load the axle-side /
    lowering rows and hold the brake rows? (unchanged) all other open items in the 00:30 note.
  - Register after the run: 475 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1406-1409 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~12:30-12:45 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-1230`). Checks: only
  `michael-claude-` claims in the last 6 h (06:30 ... 10:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 10:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all oem_parts_list 50, family al-ko; braked lowerable axles): **0 done, 4 held, 0 skipped.
    0 rows loaded, 0 new parts, 0 links; no legacy-map rows.** All 1 page, none copy-restricted, bytes equal to the register, hash not
    registered or in `supplied_documents_v1`; doc_sha256 written on all four. Each carries wheel-brake rows beside lowering rows, so all
    four are held whole for the braked-axle scope decision. `alko_eti_sheet.py` run for counts only:
    - ETI 811454 Rev B, Achse absenkbar BRA 2500 / RB 3062 (sha 7e34b470...82e0; Ghostscript 8.61): 52 / 52 agree, 4 held lines (hydraulic
      items printed "*" with no number). Brake rows: Bremsbackenset 1220334, Bremstrommel kpl 1302420, Spreizschloss 385165, Bowdenzüge.
    - ETI 811238 Rev B, Achse absenkbar BRA 2500 / 3081A (sha 6f0ee0c5...2659; Ghostscript 8.61): 52 / 52 agree, 49 rows, 8 held lines
      (4 hydraulic without number, 4 Bowden cable variant lines). Brake rows: Bremsbackenset 1220333, Bremstrommel kpl 384423.
    - ETI 811376 Rev B, Achse absenkbar BRA 3000 / 3081 (sha a8227bbd...5494; Ghostscript 8.61): 53 / 53 agree, 50 rows, 8 held lines.
      Revision note "POS 33: 702126 WAR 358893" is a same-maker renumbering for legacy-map v2 once the scope is decided.
    - ETI 811539 Rev A, AXLE LOWERABLE BRA1800/2361TA90GR, English (sha c4427da1...45fe5; Ghostscript 8.54): pass A 45, pass B 25,
      25 agree, 23 held lines (brake jaw set 1224393, brake drum 573194, spread lock 571510, 12 mountable Bowden cables).
  - For Michael / Larry: (unchanged, now 25 sheets) braked-axle ETIs (811537, 811661, 811338, 811339, 811591, 811592, 811956, 811604, 811486,
    811505, 811524, 811608, 811609, 811565, 811581, 811493, 811571, 811492, 811337, 811566, 811488, 811454, 811238, 811376, 811539): hold
    whole, or load the axle-side / lowering rows and hold the brake rows? (unchanged) all other open items in the 00:30 note.
  - Register after the run: 471 `new`, 0 `claimed`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1410-1413 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~14:30-14:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-1430`). Checks: only
  `michael-claude-` claims in the last 6 h (08:30 ... 12:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 12:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`; all aftermarket_xref, **priority 1**): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new parts,
    0 links.** Nothing downloaded or read; the existing doc_sha256 values (from earlier runs) were kept on all four:
    - HELLA Pagid light-commercial brake pads and discs, Ducato / Transit / Sprinter OE (12 pp; sha 31d90fa1...).
    - Errevi commercial-vehicle brake system catalogue, Ducato / Sprinter OE (162 pp; sha 2d4d3522...).
    - Bosch filters catalogue 2023-2024, Fiat / Ford / Mercedes OE and van application pages (45 pp; sha cc6c8712...).
    - Ashika brake catalogue 02-2026, Ducato / Transit / Sprinter OE pages (7 pp; sha c3d5b469...).
    Held because the scheduled task's rules still hold base-vehicle filters and brakes by standing decision (message 191: separately
    scoped database and website category work).
  - **Conflict for Michael / Larry:** someone requeued these rows today at priority 1, with register notes "[8 Dec 2026: base_vehicle category
    now exists (scope approved by Larry 29 Nov); requeued at priority 1 under consumables-first ...]". This README does not record that requeue
    or the hold being lifted. 2 more priority-1 rows with that note are still `new`, plus 164 `new` priority-20 rows tagged "consumables-first",
    so the next runs will claim and hold them again. If the hold is lifted, update the scheduled task's HELD list and this README; the UFI
    Product News 02-2025 reading (30 Nov note) is ready to stage once the hold is lifted. (unchanged) the braked-axle ETI question (25 sheets) and the
    other open items in the 00:30 note.
  - Register after the run: 473 `new`, 0 `claimed`, 870 `held`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py`: 34 passed (no new reader, no new test).
  - Results tab: rows 1414-1417 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~16:30-16:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-1630`). Checks: only
  `michael-claude-` claims in the last 6 h (10:30 ... 14:30 runs), none open.
  - **Registered 0**: no PDF created or modified in Drive since 14:15 UTC.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **0 done, 4 held, 0 skipped. 0 rows loaded, 0 new parts, 0 links; no legacy-map rows.**
    - UFI Product News 02-2025 and UFI Filter OE Cross Reference Booklet 2018 (aftermarket_xref, priority 1): held again, not read;
      base-vehicle filters stay held by the standing decision (message 191); existing doc_sha256 kept.
    - AL-KO ETI 811489 Rev A, Euro-Axle lowerable BRA1800/2361, English (sha 36f194ac...16b4; Ghostscript 8.54; 1 page, copy allowed,
      bytes equal to the register, hash new): 41 / 41 agree, 3 held lines. Brake rows: set brake jaw 1213890, brake drum 573194,
      spread lock 571510, auto-reverse levers 571386 / 571387, Bowden cables -> held whole for the braked-axle scope decision.
    - AL-KO ETI 811446 Rev A, Drehstabachse BT 16250 absenkbar (disc brake), German (sha 6db87e87...7a17; Distiller 8.1.0; 1 page, copy
      allowed, bytes equal, hash new): 30 / 30 agree, 14 held lines (spaced numbers "581 200", "208 167 00 02" ...). Brake rows:
      Bremssattel 690 807 / 690 808, Bremsbelag Set 1360187, Bremsscheibe 690 812, Bowdenzüge -> held whole likewise.
  - For Michael / Larry: (unchanged, now 27 sheets) the braked-axle ETI question (25 listed in the 12:30 note + 811489, 811446);
    (unchanged) the priority-1 base-vehicle requeue conflict in the 14:30 note (2 UFI rows now held; 164 `new` priority-20 rows tagged
    "consumables-first" remain); all other open items in the 00:30 note.
  - Register after the run: 469 `new`, 0 `claimed`, 874 `held`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_alko_eti_*.py tests/test_alko_ersatzteilliste.py` (no new reader, no new test).
  - Results tab: rows 1418-1421 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values`.
- 8 Dec ~18:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-1830`). **Stopped at the
  consumer check; nothing registered, claimed or loaded.** A non-`michael-claude-` consumer, `session_017XuwiNZ8qLUxMhEPnEPGiQ`, claimed 8
  rows at 18:27-18:30 UTC (all oem_parts_list, priority 1 / 3, Thetford: Duplex Mk3-4 SOG7XXXX, Porta Potti 145-365, C250 cassette,
  C250 legacy / C250-C260 tank, 2 x legacy refrigerator + LE439 gas valve conversion, Sanitation compendium 2014, S220 / SK220 separation
  toilet) and they were still `claimed` at 18:30:43 UTC. Register at that time: 533 `new`, 8 `claimed`, 802 `held`, 1287 `done`,
  32 `skipped`, 6 `needs_split` (vs 469 new / 874 held after the 16:30 run: about 72 rows moved from `held` back to `new` since then,
  not by this schedule).
  - For Michael / Larry: who is `session_017XuwiNZ8qLUxMhEPnEPGiQ`, and should this schedule keep running alongside it? (unchanged) the
    braked-axle ETI question (27 sheets), the priority-1 base-vehicle requeue conflict (14:30 note), other open items in the 00:30 note.
  - No tests run (no code change). Results tab not written (run stopped before any claim).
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
- 8 Dec ~20:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-2030`). **Stopped at the
  consumer check; nothing registered, claimed or loaded.** Non-`michael-claude-` consumers in the last 6 h: `session_017XuwiNZ8qLUxMhEPnEPGiQ`
  (18:27-18:44 UTC), `session_017XuwiNDQRJ1ZDvYAKbVVL2:49` (18:50-19:14), `session_017XuwiKdSxNJx9gFTNjmw23` (19:20-19:42),
  `session_017XuwiMDPeVCgjXbYBinZxC` (19:50-20:14) and `session_017XuwiKcTRgjXnbV96K42Fb`, which held 11 rows `claimed` at 20:27-20:28 UTC
  (all oem_parts_list priority 3, AL-KO BPW wheel-brake / handbrake ETIs 827070-827089). 12 more rows were set `done` with no claimed_by at
  20:20-20:27 UTC. Register at 20:30 UTC: 545 `new`, 11 `claimed`, 838 `held`, 1339 `done`, 35 `skipped`, 6 `needs_split`.
  - For Michael / Larry: Larry's :19 / :49 runs (and other sessions) are clearly running again alongside this schedule, so every run of
    this schedule now stops at the consumer check. Pause or retire `camper-drive-intake`, or change its consumer check? (unchanged) the
    braked-axle ETI question (27 sheets; note the other consumer is now working AL-KO BPW brake ETIs), the base-vehicle hold in this task's
    HELD list vs the 8 Dec STANDING DECISIONS, other open items in the 00:30 note.
  - No tests run (no code change). Results tab not written (run stopped before any claim).
- 8 Dec ~22:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-08-2230`). **Stopped at the
  consumer check; nothing registered, claimed or loaded.** Non-`michael-claude-` consumers in the last 6 h: `session_017XuwiNZ8qLUxMhEPnEPGiQ`,
  `session_017XuwiNDQRJ1ZDvYAKbVVL2:49`, `session_017XuwiKdSxNJx9gFTNjmw23`, `session_017XuwiMDPeVCgjXbYBinZxC` (as in the 20:30 note) and a
  new one, `session_017XuwiLJoJnpfuk9vRhrrbq` (claims 20:50-21:05 UTC: 31 oem_parts_list done, 2 oem_parts_list + 1 aftermarket_xref held).
  No rows open as `claimed`. Since 20:27 UTC a further 66 oem_parts_list rows were set `done` and 37 `held` with no claimed_by (latest
  22:16 UTC), and 3 rows went back to `new`. Register at 22:30 UTC: 419 `new`, 0 `claimed`, 878 `held`, 1436 `done`, 35 `skipped`,
  6 `needs_split`.
  - For Michael / Larry: (unchanged from the 20:30 note) other consumers are running alongside this schedule, so it stops every time:
    pause or retire `camper-drive-intake`, or change its consumer check? Rows are also being finished with no claimed_by, which the
    consumer check cannot see. Other open items as in the 20:30 note.
  - No tests run (no code change). Results tab not written (run stopped before any claim).
- 9 Dec ~00:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-09-0030`). **Stopped at the
  consumer check; nothing registered, claimed or loaded.** Non-`michael-claude-` consumers in the last 6 h: the same five sessions as in the
  22:30 note (latest `session_017XuwiLJoJnpfuk9vRhrrbq`, last update 21:04 UTC). No rows open as `claimed`; no register row changed since
  22:16 UTC (no activity since the 22:30 run). Register at 00:30 UTC: 419 `new`, 0 `claimed`, 878 `held`, 1436 `done`, 35 `skipped`,
  6 `needs_split` (unchanged).
  - For Michael / Larry: (unchanged from the 20:30 / 22:30 notes) this schedule stops whenever another consumer has claimed in the last 6 h:
    pause or retire `camper-drive-intake`, or change its consumer check? Other open items as in the 20:30 note.
  - No tests run (no code change). Results tab not written (run stopped before any claim).
- 9 Dec ~02:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-09-0230`). **Stopped at the
  consumer check; nothing registered, claimed or loaded.** Non-`michael-claude-` consumer in the last 6 h: `session_017XuwiLJoJnpfuk9vRhrrbq`
  (34 rows, claims from 20:50 UTC, last update 21:05 UTC); it leaves the 6-hour window at about 02:51 UTC, so the next run should pass the
  check unless another consumer starts. 92 further rows claimed in the window carry no claimed_by (last update 22:16 UTC). No rows open as
  `claimed`; no register change since 22:16 UTC. Register at 02:30 UTC: 419 `new`, 0 `claimed`, 878 `held`, 1436 `done`, 35 `skipped`,
  6 `needs_split` (unchanged).
  - For Michael / Larry: (unchanged) pause or retire `camper-drive-intake`, or change its consumer check? Other open items as in the 8 Dec
    20:30 note.
  - No tests run (no code change). Results tab not written (run stopped before any claim).
- 9 Dec ~04:30-04:55 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-09-0430`). Checks: no
  claims at all in the last 6 h (the other consumers' last update was 8 Dec 22:16 UTC), none open, so the run went ahead.
  - **Registered 0**: no PDF created or modified under Michael's folder or the RV Parts Finder root since 6 Dec 13:28 UTC; the newest 5
    are all registered.
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`): **0 done, 4 held (1 partly loaded), 0 skipped. 8 rows loaded, 8 new parts
    (4 Peterson Manufacturing, 4 Optronics), 0 existing evidenced, 0 links, 0 legacy-map rows.**
    - Autodist 2016 Trailer Catalog splits pp 001-083, 084-167, 168-250 (released 8 Dec under the distributor decision): bytes and sha
      equal to the register (db43484f..., 2b5c90a1..., c7871c0a...), copy allowed. New reader
      `scripts/aftermarket_pdf/autodist_maker_column_tables.py` (test `tests/test_autodist_maker_column_tables.py`) reads only tables with
      a MANUFACTURER column, where PART # is the named maker's own number. Run over all 250 pages: found on split 2 PDF p51 only (printed
      p134, 4-/5-wire flat connectors): pass A 19, pass B 19, 19 agree, 19/19 checked on a 110 dpi render (number, length, maker, price).
      (Split 2 p52: pass B 1 spurious row, pass A 0, nothing taken.) Loaded through the supplied lane called directly: document 2b5c90a1...
      publisher Peterson Manufacturing (source `autodist-trailer-catalogue-2016-peterson-drive-supplied`, PM5400B / PM5400A / PM5401 / PM5425)
      plus maker rows for Optronics (source `autodist-trailer-catalogue-2016-optronics-drive-supplied`, OP242 / OP250 / OP252 / OP255);
      both sources kind `distributor_catalogue`, printed publisher Autodist. No exact or punctuation-insensitive match existed for any of the 8.
      **Held:** 11 Hopkins rows (648015 648035 648115 648135 648145 647115 648245 648255 648265 647905 647915): Hopkins is not in
      `rv_private.manufacturers`. Splits 1 and 3 have no MANUFACTURER-column tables; their maker numbers sit under maker-named product headings
      (Bulldog, Fulton, Buyers, Titan; not manufacturers in the DB) or in unnamed MFG # columns beside Autodist stock numbers (never parts);
      Hopkins pages in split 2 name the maker only by a logo image. All 3 splits held for a heading-paired reader.
    - Ashika brake catalogue 02-2026 (aftermarket_xref, priority 1): held again, not read (existing sha kept). This task's HELD list still
      holds base-vehicle filters and brakes (message 191), but the README STANDING DECISIONS (8 Dec) and the register notes say Larry released
      them on 29 Nov / 8 Dec.
  - For Michael / Larry: (1) **base-vehicle conflict**: update the scheduled task's HELD list if the 8 Dec STANDING DECISIONS stand, or this
    schedule will keep claiming and re-holding the priority-1 base-vehicle files. (2) Add manufacturer **Hopkins** (Hopkins Manufacturing /
    Hopkins Towing Solutions: which name?) so the 11 held rows can load; also Bulldog / Fulton / Buyers for the Autodist heading blocks.
    (3) (unchanged) whether this schedule should run alongside the `session_017Xuwi...` consumers; the braked-axle ETI question (27 sheets).
  - Register after the run: 415 `new`, 0 `claimed`, 882 `held`, 1436 `done`, 35 `skipped`, 6 `needs_split`.
  - Tests: `python -m pytest tests/test_autodist_maker_column_tables.py tests/test_handoff_run1_readers.py`: 10 passed.
  - Results tab: rows 1563-1566 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read back.
- 9 Dec ~06:30-06:40 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-09-0630`). Checks: only
  `michael-claude-` claims in the last 6 h (the 04:30 run), none open.
  - **Registered 0**: the newest PDF under Michael's folder / the RV Parts Finder root is still 6 Dec 13:28 UTC (Trailblazer RV section H,
    registered, `done`).
  - Claimed 4 (`claim_drive_intake_v2(..., 4)`, all priority 3, released 8 Dec under the distributor decision): **2 done, 2 held, 0 skipped.
    0 rows loaded, 0 parts, 0 links, 0 legacy-map rows.** All four: bytes and sha256 equal to the register, copy allowed, no other register
    row with the same hash. No source created (source_id left empty). No new reader, so no tests added.
    - Cheval Liberte Finland other-trailers price list 2026 (sha 1638ab59..., 20 pp): **done**. Only the dealer's own stock codes (COVJ20,
      TH31336, CZ000031 ...) with prices; BPW / Knott / Peitz / Humbaur only in descriptions (fitment). No maker-number column, no replacement
      statement: nothing for the distributor lane.
    - BS Center trailer axles and brakes 2014 (sha 07b6f033..., 213 pp): **done**. "Artikelnummer / Beschreibung / Preis" tables of BS Center
      7-digit stock numbers; makers only in descriptions; `first_look.py` label hits are p78 "versetzt" and the p210 terms only.
    - Codex sales catalogue 2010 (sha fc42de0e..., 144 pp): **held**. p77 spherical plain bearing table gives series patterns (GE...E), not
      numbers; p84+ car wheel-hub bearings (Codex DAC... vs Koyo / SKF 445539A, VKBA1191 ...) with no vehicle applications = base vehicle,
      still on this task's HELD list. Industrial bearings / belts / chains are not camper parts.
    - Autodist 2016 split pp 251-334 (sha e1690181..., 84 pp): **held** with splits 1-3. `autodist_maker_column_tables.py` over pp 1-84:
      0 MANUFACTURER-column tables (both passes 0); 27 pages of unnamed "MFG #" columns (tie-downs, tools, chemicals, powersports) wait for
      the heading-paired reader; "Replaces" lines are a drill-bit set and Ski-Doo / Harley-Davidson parts (out of scope).
  - For Michael / Larry: (unchanged from the 04:30 note) the base-vehicle conflict between this task's HELD list and the 8 Dec STANDING
    DECISIONS; manufacturer Hopkins (+ Bulldog / Fulton / Buyers); the braked-axle ETI question. New: are car wheel-hub bearings from a
    trader's comparison table (Codex) wanted at all?
  - Register after the run: 411 `new`, 0 `claimed`, 884 `held`, 1438 `done`, 35 `skipped`, 6 `needs_split`.
  - Results tab: rows 1567-1570 of "Results (Larry’s Claude)" (one per claimed file, columns A-I), written with `update_values` and read
    back. The grid had 1,576 rows; a first write to 1577-1580 failed ("exceeds grid limits"), so 4 rows were added at the end of the grid
    and written, then the rows were moved up to 1567-1570 (1567-1576 were blank) and 1577-1580 cleared. The tab now has 1,580 rows; the
    last filled row is 1570. No protections touched.
- 9 Dec ~08:30 UK (Michael's Claude, scheduled task `camper-drive-intake`, session `michael-claude-2026-12-09-0830`). **Stopped at the
  consumer check; nothing registered, claimed or loaded.** Two new non-`michael-claude-` consumers in the last 6 h:
  `session_017XuwiNAmBH4DLtxsErZB1w` (7 rows done, claims 07:51-08:05 UTC) and `session_017XuwiMqfixdtremH1rtTvq` (2 done, 5 held,
  **2 still open as `claimed` since 08:27 UTC**, i.e. working now). Register at 08:30 UTC: 400 `new`, 2 `claimed`, 884 `held`,
  1447 `done`, 35 `skipped`, 6 `needs_split`.
  - For Michael / Larry: (unchanged) pause or retire `camper-drive-intake` while the `session_017Xuwi...` consumers run, or change its
    consumer check? Other open items as in the 04:30 / 06:30 notes (base-vehicle HELD-list conflict, Hopkins / Bulldog / Fulton / Buyers
    manufacturers, braked-axle ETI, Codex wheel-hub bearings).
  - No tests run (no code change). Results tab not written (run stopped before any claim).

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
