"""Two-pass reader for the numbered spare parts printed inside the Dometic RM / RMT 7 series service manual
(599 5175-18 EN, T.B. MB 01/2006, 56 pages; Gaslow-hosted copy supplied 30 Nov 2026).  The manual has no parts list; the
numbers sit in four places, each read by its own rule (the same rule in both passes, only the line source differs):

  - "6.4 Gas burner list" table (Model | Burner part number | Gas pressure | Jet characteristic value | Nominal heat load |
    Jet part number; Model and Burner cells span rows and are printed top-aligned): rows are the jet-number lines, a Model
    label / burner number goes to the nearest row and carries down; a burner number is named "Gas burner (<models>)", a
    jet number "Gas burner jet <KZ> (<models> <pressure> <load>; ...)" with every row it is printed in;
  - service bulletin "Change of the door locking device" (p 47): lines "<number>, <description> [or <number> <description>]"
    under "The spare part numbers of the ... are:"; a trailing "before Serial-No. 337...." applies to both numbers of the
    line; the washer sentence "(spare part number <number>) on bottom hinge pin";
  - bulletin "Flame does not keep burning!" (p 49) "Spare parts" block: a label line (or two) then the number line;
  - bulletin "Service-Kit" (p 50): "<label>:" then the number line.
Dometic numbers are printed "292 2033-04/4" and stored as the 10 digits ("2922033044"), as for the other Dometic lists.
Publication numbers (599 ...) are not parts.  Pass A: pymupdf text lines.  Pass B: pdfplumber words grouped into lines by
their top coordinate (both passes place the burner-list words by the header words' x positions).  Rows are kept only when both passes agree.
usage: python3 -I dometic_rm7_service_numbers.py <pdf> <out.json>
"""
import hashlib
import json
import re
import sys

NUM = r"(\d{3}) (\d{4})-(\d{2})/(\d)"
NUM_RE = re.compile(NUM)


def digits(m):
    return "".join(m.groups())


def clean(s):
    return " ".join(s.replace("´", "'").split())


def burner_rows(words):
    """words [(x0, y0, x1, y1, text)] of the burner-list page -> {number: [name]}.  Table rows are the jet-number lines
    (one jet per row); a Model label or a burner number belongs to the row whose centre is nearest its first line
    (they are printed top-aligned in cells that span rows) and carries down to the following rows."""
    hdr = [w for w in words if w[4] in ("Model", "Burner-", "Gas", "Jet", "Nominal")]
    try:
        y_h = min(w[1] for w in hdr if w[4] == "Model")
    except ValueError:
        return {}
    hdr = sorted([w for w in hdr if abs(w[1] - y_h) < 12], key=lambda w: w[0])
    names = [w[4] for w in hdr]
    if names != ["Model", "Burner-", "Gas", "Jet", "Nominal", "Jet"]:
        return {}
    xs = [w[0] - 25 for w in hdr] + [10_000]
    col = lambda w: max(i for i, x in enumerate(xs[:-1]) if w[0] >= x) if w[0] >= xs[0] else -1
    body = [w for w in words if w[1] > y_h + 18]
    lines = []
    for w in sorted(body, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if lines and abs(lines[-1][0] - yc) <= 2.5:
            lines[-1][1].append(w)
        else:
            lines.append([yc, [w]])
    cells = []  # (yc, column, text)
    for yc, ws in lines:
        for c in range(6):
            t = clean(" ".join(w[4] for w in sorted(ws, key=lambda w: w[0]) if col(w) == c))
            if t:
                cells.append((yc, c, t))
    jets = [(yc, t) for yc, c, t in cells if c == 5 and NUM_RE.fullmatch(t)]
    if not jets:
        return {}
    end = jets[-1][0] + 20
    rows = [{"y": yc, "jet": t, "model": [], "burner": None} for yc, t in jets]
    for yc, c, t in cells:
        if yc > end:
            continue
        near = min(rows, key=lambda r: abs(r["y"] - yc))
        if abs(near["y"] - yc) > 20:
            continue
        if c == 0:
            near["model"].append(t)
        elif c == 1 and NUM_RE.fullmatch(t):
            near["burner"] = t
        elif c in (2, 3, 4) and abs(near["y"] - yc) <= 3:
            near[c] = t
    apps, model, burner = {}, None, None
    for r in rows:
        model = " / ".join(r["model"]) or model
        burner = r["burner"] or burner
        if burner:
            lst = apps.setdefault(("b", digits(NUM_RE.fullmatch(burner))), [])
            if model not in lst:
                lst.append(model)
        apps.setdefault(("j", digits(NUM_RE.fullmatch(r["jet"])), r.get(3, "")), []).append(
            "%s %s %s" % (model, r.get(2, ""), r.get(4, "")))
    out = {}
    for k, v in apps.items():
        if k[0] == "b":
            out.setdefault(k[1], []).append("Gas burner (%s)" % ", ".join(v))
        else:
            out.setdefault(k[1], []).append("Gas burner jet %s (%s)" % (k[2], "; ".join(v)))
    return out


def door_rows(lines):
    out, section = {}, None
    text = []
    for l in lines:  # join "before Serial-No." + "337...." continuation lines
        if text and re.fullmatch(r"337\.*", l):
            text[-1] += " " + l
        else:
            text.append(l)
    for l in text:
        if l.startswith("The spare part numbers of the"):
            section = l
            continue
        m = re.fullmatch(NUM + r", (.+?)(?: or " + NUM + r" (.+?))?", l)
        if not m or section is None:
            continue
        g = m.groups()
        before = ""
        d1, d2 = g[4], g[9]
        for s in ("before Serial-No. 337....",):
            if d2 and d2.endswith(s):
                d2, before = d2[: -len(s)].strip(), " (" + s + ")"
            elif d1.endswith(s):
                d1, before = d1[: -len(s)].strip(), " (" + s + ")"
        new = " incl. the new door locking device" if "new doors including the new door locking device" in section else ""
        new_knob = " (new version)" if "new operation knobs" in section else ""
        out.setdefault("".join(g[0:4]), []).append(d1 + new + new_knob + before)
        if g[5]:
            out.setdefault("".join(g[5:9]), []).append(d2 + new_knob + before)
    # the washer sentence wraps over two lines
    w = re.search(r"adjusted with a washer \(spare part number " + NUM + r"\) on bottom hinge pin", " ".join(text))
    if w:
        out.setdefault(digits(w), []).append("Washer for the bottom hinge pin (door adjustment)")
    return out


def label_rows(lines, start, stop=None):
    """label line(s) then a number line, from the line equal to `start` to the line starting with `stop`"""
    out, label, on = {}, [], False
    for l in lines:
        if l == start:
            on = True
            continue
        if not on:
            continue
        if stop and l.startswith(stop):
            break
        m = NUM_RE.fullmatch(l)
        m2 = re.fullmatch(r"(.+?:) " + NUM, l)  # "Gas pipe, long: 241 2423-90/3" when label and number share a baseline
        if m2:
            label, m = [m2.group(1)], re.match(NUM, l[m2.end(1) + 1:])
        if m:
            if label:
                name = re.sub(r"\s*\(picture\)$", "", clean(" ".join(label))).rstrip(":")
                out.setdefault(digits(m), []).append(name)
            label = []
        else:
            label.append(l)
    return out


PAGES = {47: ("door",), 49: ("label", "Spare parts", None), 50: ("label", "RM 7XX1, RM 7XX5", None)}
P50_CONTEXT = " (to connect the gas supply with the gas valve when changing an RM 4xxx or RM 6xxx into an RM 7xx1 or RM 7xx5)"


def rows_from_lines(pno, lines):
    rule = PAGES[pno]
    if rule[0] == "door":
        r = door_rows(lines)
    else:
        start = rule[1]
        if pno == 50:
            i = next((n for n, l in enumerate(lines) if l.endswith("you need the following:")), None)
            lines = lines[i + 1:] if i is not None else []
            r = label_rows(["__"] + lines, "__")
            r = {k: [v + P50_CONTEXT for v in vs] for k, vs in r.items()}
        else:
            r = label_rows(lines, start, "Publications-No")
    return r


def lines_a(page):
    return [clean(l) for l in page.get_text().splitlines() if clean(l)]


def lines_b(ppage):
    words = ppage.extract_words(keep_blank_chars=False, use_text_flow=False)
    rows = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        if rows and abs(rows[-1][0] - w["top"]) <= 2.5:
            rows[-1][1].append(w)
        else:
            rows.append([w["top"], [w]])
    out = []
    for _, ws in rows:
        ws.sort(key=lambda w: w["x0"])
        # split a visual line into segments at big gaps (two text columns on one baseline)
        seg = [ws[0]]
        for a, b in zip(ws, ws[1:]):
            if b["x0"] - a["x1"] > 25:
                out.append(clean(" ".join(x["text"] for x in seg)))
                seg = []
            seg.append(b)
        out.append(clean(" ".join(x["text"] for x in seg)))
    return [l for l in out if l]


def read(path):
    import pdfplumber
    import pymupdf
    doc = pymupdf.open(path)
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    a, b = {}, {}
    # burner table: the page with "Gas burner list"
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(doc):
            if "Gas burner list" in page.get_text():
                wa = [w[:5] for w in page.get_text("words")]
                wb = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pdf.pages[i].extract_words()]
                for k, v in burner_rows(wa).items():
                    a[(i + 1, k)] = v
                for k, v in burner_rows(wb).items():
                    b[(i + 1, k)] = v
    with pdfplumber.open(path) as pdf:
        for pno in PAGES:
            for k, v in rows_from_lines(pno, lines_a(doc[pno - 1])).items():
                a[(pno, k)] = v
            for k, v in rows_from_lines(pno, lines_b(pdf.pages[pno - 1])).items():
                b[(pno, k)] = v
    rows, held = [], []
    keys = sorted(set(a) | set(b))
    for k in keys:
        va, vb = a.get(k), b.get(k)
        if va != vb:
            held.append({"page": k[0], "number": k[1], "reason": "passes disagree", "a": va, "b": vb})
        elif len(set(va)) != 1:
            held.append({"page": k[0], "number": k[1], "reason": "number printed with two names", "a": va})
        else:
            rows.append((k[0], k[1], va[0]))
    return sha, len(doc), rows, held, len(a), len(b)


if __name__ == "__main__":
    sha, pages, rows, held, na, nb = read(sys.argv[1])
    SECTIONS = {37: "1", 47: "2", 49: "3", 50: "4"}
    body = "\n".join("%d|%d|%s|%s|%s" % (p, n + 1, num, name.replace("|", "/"), SECTIONS[p]) for n, (p, num, name) in enumerate(rows))
    json.dump({"doc": sha, "pages": pages, "agree": not any(h["reason"] == "passes disagree" for h in held), "rows": body,
               "held": held, "pass_a": na, "pass_b": nb,
               "sections": {"1": "Dometic RM / RMT 7 series service manual 6.4 Gas burner list",
                            "2": "Dometic RM 7 series service bulletin: Change of the door locking device (from Serial-No. 337....)",
                            "3": "Dometic RM 6xx0 / 6xx1 / 7xx0 service bulletin: Flame does not keep burning! (compact fitting V85) - spare parts",
                            "4": "Dometic RM 7xx1 / 7xx5 service bulletin: Service-Kit gas pipe"}},
              open(sys.argv[2], "w"), ensure_ascii=False)
    print(json.dumps({"sha16": sha[:16], "a": na, "b": nb, "rows": len(rows), "held": len(held)}))
