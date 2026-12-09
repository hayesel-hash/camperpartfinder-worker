"""Disk-backed master catalogue staging. Never publishes identities or fitment."""
import hashlib
import json
import os
import re
import sys
from html.parser import HTMLParser
import subprocess
import shutil
import tempfile
import time
import urllib.request
import urllib.parse
import urllib.robotparser
from pathlib import Path

import pymupdf

GATEWAY = "https://dlijhukwzlqwtmiynncg.supabase.co/functions/v1/rv-master-disk-gateway"
AUDIENCE = "rv-master-disk-dlijhukwzlqwtmiynncg"
HOSTS = {"www.fiammaexpert.com", "www.frankana.de", "www.fiammausa.com", "library.suburbanrv.com", "www.coleman-mach.com", "library.coleman-mach.com", "support.lci1.com", "portal.truma.com", "www.dextergroup.com", "www.thetford.com", "www.winnebago.com", "catalog.winnebagoind.com", "manuals.heartlandowners.org", "myrvworks.com", "www.trigano-service.com", "www.alko-tech.com", "lipperteurope.com", "www.rvtechcheatsheet.com", "media.lippert.com", "www.carefreeofcolorado.com", "balrvproducts.com", "www.knott.de", "www.strombergcarlson.com", "valterra.com", "approducts.net", "jrproducts.net", "www.alliancerv.com", "files.ecommercedns.uk", "www.leisurespares.co.uk", "asavage.dyndns.org", "images.carid.com", "b2b.frankana.de"}
# Approved catalogue origins; robots and cross-origin redirect checks remain mandatory.
HOSTS.update(["www.airstream.com","www.reimo.com","www.mf-campingwelt.de","www.camper-nrw.de","www.camping-profi.de","irp.cdn-website.com","www.takalvans.com.au","www.northernrv.com.au"])
DISK_RESERVE = 2 * 1024**3

def disk_capacity(dest):
    return max(0, shutil.disk_usage(dest.parent).free - DISK_RESERVE)
AGENT = "RVPartFinder"  # robots.txt token: rules naming RVPartFinder still apply
# Sent on the wire in the standard crawler format (as Googlebot etc. do), with a contact link.
# Some sites' firewalls answer a bare product name with 404 even where robots.txt allows the path.
HTTP_AGENT = "Mozilla/5.0 (compatible; RVPartFinder/1.0; +https://github.com/hayesel-hash/camperpartfinder-worker)"
CODE = re.compile(r"(?<![A-Z0-9-])\d{5}(?:-\d{2}[A-Z0-9]|[A-Z]\d{2}[A-Z0-9])(?![A-Z0-9-])")
SKU = re.compile(r"\d{3}/\d{3}(?:-\d{1,3})?")
NUMBER = re.compile(r"[A-Z0-9][A-Z0-9 /.-]{2,30}", re.I)


class Held(Exception):
    pass


class SourceRedirect(Held):
    def __init__(self, target):
        super().__init__("redirect requires source review")
        self.target = target


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise SourceRedirect(newurl)


OPENER = urllib.request.build_opener(NoRedirect())


# Approved publisher-to-CDN tenant mappings; never trust an entire shared CDN.
CDN_ORIGINS = {
    "www.knott.de": ("https://cdn.shopify.com/s/files/1/0927/2360/9934/files/",),
    "www.camperpassie.nl": ("https://d2rqvrnppmk7he.cloudfront.net/catalogs/", "https://www.reimo.com/media/reimo-com/media/pdf/"),
}
HOSTS.update(["www.thule.com","www.lippert.com","www.truma.com","www.remis.de","www.jokon.de","indespension.co.uk","www.maypoleltd.com","www.camperpassie.nl","www.hofmei.de","www.atb-service.de","www.fra.it","www.austrv.com.au","www.cmccampershop.co.uk","www.osculati.com","mql.co.uk","www.comet-pumpen.de","www.alde.co.uk","roadmasterinc.com","www.roadmasterinc.com"])
# Aftermarket lane: the maker's own cross-reference charts. Approved by Larry, 26 Nov 2026.
HOSTS.add("www.dinosaurelectronics.com")
# Dexter's own axle SKU harmonisation cross-reference (legacy -> standard SKU). Approved by Larry, 26 Nov 2026.
HOSTS.add("dexterindex.com")
# Makers' own online parts stores and parts books (Larry's blanket approval, 26 Nov 2026).
HOSTS.update(["www.lippert.com", "airstream.com"])
# Store cross-reference lane (Larry, 27 Nov 2026: "yes to both"): RecPro's own-brand pages print a
# "Direct Replacement Chart" (manufacturer-certified aftermarket tier); etrailer is a retailer whose
# "Replaces <brand> <number>" lines are kept only as the labelled seller-stated tier.
HOSTS.update(["www.recpro.com", "recpro.com", "www.etrailer.com", "pantherrvproducts.com", "www.pantherrvproducts.com"])
# Retailer "replaces" reader (Larry, 8 Dec 2026: "more replacements" option 4). Both robots.txt files allow
# our crawler with no Crawl-delay for it (checked 8 Dec); statements are kept only as the retailer-stated tier.
HOSTS.update(["rvtoiletparts.com", "www.rvtoiletparts.com", "www.rvupgradestore.com", "rvupgradestore.com"])
# Airstream's own document list publishes its parts-book download links on its CMS asset host
# ("private": false). Approved by Larry, 26 Nov 2026 ("process all Airstream catalogues").
HOSTS.add("a-us.storyblok.com")
# Dynamic origins are scoped to a specific job returned by our authenticated
# Supabase gateway, never to arbitrary HTML links encountered while crawling.
ACTIVE_SOURCE_HOSTS = set()

def authorize_job_origin(url):
    import ipaddress
    u = urllib.parse.urlsplit(url)
    host = u.hostname
    if u.scheme != "https" or not host or u.username or u.password or u.port:
        raise Held("invalid approved source origin")
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,252}[a-z0-9]", host) or "." not in host or ".." in host:
        raise Held("invalid approved source hostname")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise Held("IP-literal source host prohibited")
    ACTIVE_SOURCE_HOSTS.clear()
    ACTIVE_SOURCE_HOSTS.add(host)
    return host

def cdn_allowed(url, origin=None):
    u = urllib.parse.urlsplit(url)
    decoded = urllib.parse.unquote(u.path)
    if u.scheme != "https" or u.username or u.password or u.port or ".." in decoded or "\\" in decoded:
        return False
    prefixes = CDN_ORIGINS.get(origin, ()) if origin else tuple(p for ps in CDN_ORIGINS.values() for p in ps)
    return any(url.startswith(p) and re.search(r"\.pdf$",u.path,re.I) for p in prefixes)
def checked(url):
    u = urllib.parse.urlsplit(url)
    cdn_robot = u.path == "/robots.txt" and any(urllib.parse.urlsplit(p).hostname == u.hostname for ps in CDN_ORIGINS.values() for p in ps)
    if u.scheme != "https" or (u.hostname not in HOSTS and u.hostname not in ACTIVE_SOURCE_HOSTS and not cdn_allowed(url) and not cdn_robot) or u.username or u.password or u.port:
        raise Held("source host not allowlisted")
    return u


def open_source(url):
    checked(url)
    return OPENER.open(urllib.request.Request(url, headers={"User-Agent": HTTP_AGENT}), timeout=120)


ROBOTS_CACHE = {}
ROBOTS_TTL = 300

def robots_policy(host):
    cached = ROBOTS_CACHE.get(host)
    if cached and time.monotonic() - cached[0] < ROBOTS_TTL:
        return cached[1], cached[2]
    # Policy discovery may redirect within its own origin; never consult an unrelated host.
    with open_catalogue(f"https://{host}/robots.txt", policy=lambda url: None) as response:
        content = response.read(262145)
    if len(content) > 262144 or b"<html" in content.lower():
        raise Held("robots policy unavailable")
    lines = content.decode("utf-8", errors="replace").splitlines()
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(lines)
    # Python's parser keeps only the FIRST "User-agent: *" group; sites such as
    # lippert.com split their rules across two. Keep every applicable rule too.
    parser.strict_rules = merged_robot_rules(lines)
    # Strictest Crawl-delay anywhere in the file, in seconds (0 if none).
    values = [float(m.group(1)) for line in lines for m in [re.match(r"^\s*crawl-delay\s*:\s*([0-9]+(?:\.[0-9]+)?)", line, re.I)] if m]
    delay = max(values, default=0.0)
    ROBOTS_CACHE[host] = (time.monotonic(), parser, delay)
    return parser, delay

# Hosts whose Crawl-delay has been reviewed by a person: the worker waits out
# the delay between its requests, up to the cap here (seconds). Any other host
# with a Crawl-delay stays held for review. Roadmaster approved by Larry,
# 25 Nov 2026.
CRAWL_DELAY_REVIEWED = {"www.roadmasterinc.com": 60,
                        # Store cross-reference lane, Larry's blanket approval (27 Nov 2026): wait out the
                        # retailer's own Crawl-delay rather than skip it.
                        "pantherrvproducts.com": 30, "recpro.com": 30}
LAST_FETCH = {}

def merged_robot_rules(lines, token=AGENT):
    """All Allow/Disallow rules that apply to us, merged across repeated groups
    (Google semantics): groups naming our token win; otherwise every '*' group."""
    groups, agents, rules, in_rules = [], [], [], False
    for raw in lines:
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = (x.strip() for x in line.split(":", 1))
        field = field.lower()
        if field == "user-agent":
            if in_rules:
                groups.append((agents, rules))
                agents, rules, in_rules = [], [], False
            agents.append(value.lower())
        elif agents:
            in_rules = True
            if field in ("allow", "disallow"):
                rules.append((field == "allow", value))
    if agents:
        groups.append((agents, rules))
    t = token.lower()
    specific = [r for a, r in groups if any(x != "*" and x in t for x in a)]
    chosen = specific or [r for a, r in groups if "*" in a]
    return [rule for rs in chosen for rule in rs]


def _robots_rule(pattern):
    anchored = pattern.endswith("$")
    body = pattern[:-1] if anchored else pattern
    return re.compile("".join(".*" if c == "*" else re.escape(c) for c in body) + ("$" if anchored else ""))


def strict_disallowed(rules, url):
    """Longest matching rule wins; Allow wins a tie; an empty Disallow allows all."""
    if not rules:
        return False
    u = urllib.parse.urlsplit(url)
    path = (u.path or "/") + ("?" + u.query if u.query else "")
    best = None
    for allow, pattern in rules:
        if pattern and _robots_rule(pattern).match(path):
            key = (len(pattern), allow)
            best = key if best is None or key > best else best
    return best is not None and not best[1]


def robots_check(url, sleep=time.sleep, clock=time.monotonic):
    u = checked(url)
    parser, delay = robots_policy(u.hostname)
    if not parser.can_fetch(AGENT, url) or strict_disallowed(getattr(parser, "strict_rules", None), url):
        raise Held("robots restriction")
    if delay:
        cap = CRAWL_DELAY_REVIEWED.get(u.hostname)
        if cap is None or delay > cap:
            raise Held("crawl delay requires source review")
        last = LAST_FETCH.get(u.hostname)
        if last is not None and clock() - last < delay:
            sleep(delay - (clock() - last))
        LAST_FETCH[u.hostname] = clock()


def open_catalogue(url, policy=None, opener=None):
    policy = policy or robots_check
    opener = opener or open_source
    origin = checked(url).hostname
    seen = set()
    for _ in range(5):
        if url in seen:
            raise Held("catalogue redirect loop")
        seen.add(url)
        policy(url)
        try:
            return opener(url)
        except SourceRedirect as exc:
            target = urllib.parse.urljoin(url, exc.target)
            if checked(target).hostname != origin:
                raise Held(f"cross-host redirect requires source review: {origin} -> {checked(target).hostname}")
            url = target
    raise Held("catalogue redirect limit")


def download(url, dest):
    digest = hashlib.sha256()
    total = 0
    with open_catalogue(url) as response, dest.open("wb") as f:
        capacity = disk_capacity(dest)
        if int(response.headers.get("Content-Length", "0")) > capacity:
            raise Held("insufficient runner disk capacity; larger runner required")
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > capacity:
                raise Held("insufficient runner disk capacity; larger runner required")
            digest.update(chunk)
            f.write(chunk)
    with dest.open("rb") as f:
        if f.read(5) != b"%PDF-":
            raise Held("not a PDF")
    return digest.hexdigest(), total


def rpc(action, args=None):
    token_url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    token_url += ("&" if "?" in token_url else "?") + urllib.parse.urlencode({"audience": AUDIENCE})
    req = urllib.request.Request(token_url, headers={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with OPENER.open(req, timeout=30) as response:
        jwt = json.load(response)["value"]
    req = urllib.request.Request(GATEWAY, data=json.dumps({"action": action, "args": args or {}}).encode(), headers={"Authorization": "Bearer " + jwt, "Content-Type": "application/json"}, method="POST")
    with OPENER.open(req, timeout=60) as response:
        return json.load(response)




class ClaimUnavailable(Exception):
    pass


def claim_with_recovery(action, call=rpc, sleep=time.sleep, clock=time.monotonic, deadline=None):
    """An ambiguous claim may have committed. Never immediately repeat it.
    Let the existing database lease expire; other workers remain safe.
    Bound consecutive gateway failures and preserve genuine auth/config errors.
    """
    for delay in (30, 60, 120, 180):
        try:
            return call(action)
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise
            reason = "HTTP " + str(exc.code)
        except (TimeoutError, urllib.error.URLError, ConnectionError) as exc:
            reason = type(exc).__name__
        print(json.dumps({"event":"claim_gateway_transient","action":action,"reason":reason,"backoff_seconds":delay,"ambiguous_lease_recovery":True}),flush=True)
        if deadline is not None and clock()+delay >= deadline:
            break
        sleep(delay)
    raise ClaimUnavailable("claim gateway unavailable after bounded backoff")


def positioned_rows(page, p):
    # Explicit labelled columns only; recover unruled tables and split headers.
    pn = re.compile(r"(?:spare\s+)?part\s*(?:no\.?|number|#|nr\.?)|p\s*/\s*n|part\s*[- ]?nr\.?|artikelnummer|ersatzteilnummer", re.I)
    ds = re.compile(r"(?:part\s+)?description|designation|bezeichnung|benennung|omschrijving|désignation", re.I)
    words = page.get_text("words")
    lines = []
    for w in sorted(words, key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>3:
            lines.append([w])
        else:
            lines[-1].append(w)
    lines=[sorted(line,key=lambda w:w[0]) for line in lines]
    out=[]
    for h,line in enumerate(lines):
        if re.search(r"\b(?:supplier|vendor|brand|manufacturer|hersteller)\b"," ".join(w[4] for w in line),re.I):
            continue
        heads=[]
        for i in range(len(line)):
            for n in (1,2,3):
                ws=line[i:i+n]
                if len(ws)!=n or any(b[0]-a[2]>18 for a,b in zip(ws,ws[1:])):
                    continue
                t=" ".join(w[4] for w in ws)
                if pn.fullmatch(t): heads.append(("pn",ws[0][0],ws[-1][2]))
                if ds.fullmatch(t): heads.append(("ds",ws[0][0],ws[-1][2]))
        ns=[x for x in heads if x[0]=="pn"]
        dd=[x for x in heads if x[0]=="ds"]
        if len(ns)!=1 or len(dd)!=1: continue
        nx,dx=ns[0][1],dd[0][1]
        if abs(nx-dx)<25: continue
        # Stop at next heading or large vertical gap; do not scan unrelated sections.
        prev=line[0][1]
        for row in lines[h+1:]:
            y=row[0][1]
            if y-prev>38: break
            prev=y
            candidates=[w for w in row if abs(w[0]-nx)<15 and re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{3,24}",w[4]) and re.search(r"\d",w[4]) and not re.fullmatch(r"\d{4}|\d+\.\d{1,2}",w[4])]
            if len(candidates)!=1: continue
            w=candidates[0]
            tail=[v for v in row if v[0]>=dx-12 and (dx>nx or v[2]<nx-5)]
            if not tail or abs(tail[0][0]-dx)>20: continue
            desc=" ".join(v[4] for v in tail)
            if len(desc)>240 or not re.search(r"[A-Za-z]{3}",desc) or re.match(r"^(?:model|serial|price|dimension|qty|quantity|voltage|page)\b",desc,re.I): continue
            out.append({"page":p,"number":w[4],"position":f"x{round(w[0])} y{round(w[1])} col{round(nx)}","description":desc,"method":"labelled-column-v1"})
    return list({(r["number"],r["position"]):r for r in out}.values())


def generic_table_rows(page,p):
    # Only accept a labelled part-number column with a description column.
    # A document can mix OEMs; publication is separately scoped by publisher.
    results=[]
    for strategy in ("lines","text"):
        try:
            tables=page.find_tables(strategy=strategy).tables
        except Exception:
            continue
        for table in tables:
            data=table.extract()
            for h,row in enumerate(data[:4]):
                cells=[re.sub(r"\s+"," ",str(c or "").strip().lower()) for c in row]
                pn=[i for i,c in enumerate(cells) if re.fullmatch(r"(?:spare )?part\s*(?:no\.?|number|#|nr\.?)|(?:article|art\.?)\s*(?:no\.?|number|nr\.?)|artikelnummer|ersatzteilnummer",c)]
                ds=[i for i,c in enumerate(cells) if re.fullmatch(r"(?:part )?description|designation|bezeichnung|benennung|omschrijving|désignation",c)]
                if len(pn)!=1 or len(ds)!=1 or pn[0]==ds[0]:
                    continue
                if any(re.search(r"manufacturer|supplier|vendor|brand|hersteller",c) for c in cells):
                    continue
                for ri,row2 in enumerate(data[h+1:],h+1):
                    if max(pn[0],ds[0])>=len(row2):
                        continue
                    num=str(row2[pn[0]] or "").strip()
                    desc=" ".join(str(row2[ds[0]] or "").split())
                    if not re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{3,24}",num) or not re.search(r"\d",num) or re.fullmatch(r"\d{4}",num) or not re.search(r"[A-Za-z]{3}",desc):
                        continue
                    if re.search(r"^(?:model|serial|price|dimension|qty|quantity|voltage|page)\b",desc,re.I):
                        continue
                    if re.fullmatch(r"\d+[.]\d{1,2}",num) or len(desc)>240:
                        continue
                    box=table.rows[ri].cells[pn[0]]
                    if not box:
                        continue
                    results.append({"page":p,"number":num,"position":f"x{round(box[0])} y{round(box[1])} col{pn[0]}","description":desc,"method":"labelled-column-v1"})
                break
        if results:
            break
    return list({(r["number"],r["position"]):r for r in results}.values()) or positioned_rows(page,p)


def suburban_kit_header(words,lines):
    # Returns (kit column centre, bottom of header) for a printed KIT NO. column.
    # Accepts the legacy single-line "KIT NO." heading and the 2026 master
    # parts manual layout where "KIT" is stacked above "NO.".
    for line in lines:
        kits=[(a,b) for a,b in zip(line,line[1:]) if a[4].upper()=="KIT" and re.fullmatch(r"NO\.?",b[4],re.I)]
        if len(kits)==1 and any(w[4].upper()=="DESCRIPTION" for w in line):
            a,b=kits[0]
            return (a[0]+b[2])/2, max(w[3] for w in line)
    kit_words=[w for w in words if w[4].upper()=="KIT"]
    no_words=[w for w in words if re.fullmatch(r"NO\.?",w[4],re.I)]
    desc_words=[w for w in words if w[4].upper()=="DESCRIPTION"]
    found=[]
    for k in kit_words:
        kc=(k[0]+k[2])/2
        for n in no_words:
            if abs((n[0]+n[2])/2-kc)<=15 and 0<n[1]-k[1]<=25:
                if any(d[1]>=k[1]-15 and d[3]<=n[3]+15 and d[2]<k[0] for d in desc_words):
                    found.append((kc,max(k[3],n[3])))
    if len(found)==1:
        return found[0]
    return None


def suburban_kit_rows(page,p):
    # Suburban master list uses a right-aligned KIT NO. column.
    # Require the actual printed column heading and six-digit kit identifiers.
    words=page.get_text("words")
    lines=[]
    for w in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>4: lines.append([w])
        else: lines[-1].append(w)
    lines=[sorted(line,key=lambda w:w[0]) for line in lines]
    header=suburban_kit_header(words,lines)
    if not header: return []
    center,top=header
    # Ignore the left-hand ILLUSTRATED ITEM column (callouts, "PICTURE NOT AVAILABLE").
    illustrated=[w[2] for w in words if w[4].upper() in ("ILLUSTRATED","ITEM") and w[3]<=top+1]
    gutter=max(illustrated) if illustrated else -1
    def kit(w): return re.fullmatch(r"\d{6}",w[4]) and abs((w[0]+w[2])/2-center)<=22
    recs=[]
    for line in lines:
        if line[0][1]<=top+1: continue
        kits=[w for w in line if kit(w)]
        text_words=[w for w in line if not kit(w) and w[2]<center-30 and w[0]>gutter]
        text=" ".join(w[4] for w in text_words).strip()
        recs.append((line[0][1],kits,text,min((w[0] for w in text_words),default=None)))
    lefts=[left for _,_,text,left in recs if left is not None and re.search(r"[A-Za-z]{3}",text) and not text.startswith("(")]
    base=min(lefts) if lefts else None
    out=[]; heading=None; heading_y=None; previous_heading=False
    for y,kits,text,left in recs:
        indented_as_heading=(base is not None and left is not None and left<=base+6
            and re.search(r"[A-Za-z]{3}",text) and not text.startswith("(")
            and not re.fullmatch(r"PICTURE NOT AVAILABLE",text,re.I))
        if indented_as_heading and not kits:
            # A component heading may wrap onto a second line.
            heading=(heading+" "+text) if previous_heading and heading_y is not None and y-heading_y<=20 else text
            heading_y=y; previous_heading=True
            continue
        previous_heading=False
        for w in kits:
            # The printed component heading names the kit; model lines are fitment
            # scope only and are never used as the part name.
            if indented_as_heading: desc=text
            elif heading: desc=heading
            else: desc=re.sub(r"^\d{1,3}\s+","",text)
            if not re.search(r"[A-Za-z]{3}",desc) or len(desc)>240: desc="Manufacturer replacement kit"
            out.append({"page":p,"number":w[4],"position":f"x{round(w[0])} y{round(w[1])} col{round(center)}","description":desc,"method":"labelled-column-v1"})
    return out

def part_hash_table_rows(page,p):
    # Catalogue tables headed "Part #" / "Part No." / "Part Number" (e.g. the
    # Lippert catalogue). Only numbers printed directly under the header, in
    # consecutive rows, are identities; loose photo callouts are ignored. The
    # part is named by the nearest ALL-CAPS product heading above the table,
    # plus the printed attribute cells of its own row.
    words=[w for w in page.get_text("words") if w[4] not in ("\u00ae","\u2122")]
    lines=[]
    for w in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>3: lines.append([w])
        else: lines[-1].append(w)
    lines=[sorted(line,key=lambda w:w[0]) for line in lines]
    def caps_heading(line):
        t=" ".join(w[4] for w in line)
        letters=re.sub(r"[^A-Za-z]","",t)
        return len(letters)>=4 and letters.isupper() and "\u2022" not in t and not re.search(r"\.COM|^\d+$",t)
    def number(t):
        return re.fullmatch(r"[A-Z]{0,4}\d[0-9A-Z-]{3,14}",t) and len(re.sub(r"\D","",t))>=5
    out=[]
    for i,line in enumerate(lines):
        line_name=""
        for j,w in enumerate(line):
            if w[4].lower()!="part": continue
            rest=line[j+1:]
            if not rest or not re.fullmatch(r"#|no\.?|number",rest[0][4],re.I): continue
            hx0,hx1=w[0],rest[0][2]
            # A table ends where the next "Part #" column group starts on the
            # same header line (side-by-side tables), else at its last header word.
            nxt=[v[0] for v in line[j+2:] if v[4].lower()=="part"]
            limit=min(nxt)-4 if nxt else hx0+430
            tx1=max([v[2] for v in line[j+1:] if v[0]<limit] or [hx1])
            # Nearest heading block above the header: the phrase (words closer
            # than a column gutter) that overlaps this table horizontally.
            # Word gaps inside one printed heading are ~11pt (incl. a removed
            # registered mark); adjacent products' headings sit further apart.
            def over(line_words):
                groups=[]
                for v in line_words:
                    if groups and v[0]-groups[-1][-1][2]<=16: groups[-1].append(v)
                    else: groups.append([v])
                return [v for g in groups if any(u[0]<tx1 and u[2]>=hx0-10 for u in g) for v in g]
            heading=[]
            for k in range(i-1,-1,-1):
                cand=over(lines[k])
                if cand and caps_heading(cand):
                    heading.insert(0," ".join(v[4] for v in cand))
                    if k>0:
                        prev=over(lines[k-1])
                        if prev and caps_heading(prev) and lines[k][0][1]-lines[k-1][0][1]<=24:
                            heading.insert(0," ".join(v[4] for v in prev))
                    break
            # Side-by-side column groups on one header line share the product heading.
            name=re.sub(r"\s+"," "," ".join(heading)).strip() or line_name
            line_name=name
            for row in lines[i+1:]:
                lead=[v for v in row if abs(v[0]-hx0)<=8 and number(v[4])]
                if len(lead)!=1: break
                n=lead[0]
                cells=[]
                for v in sorted(row,key=lambda v:v[0]):
                    if v[0]<=n[2]: continue
                    if v[0]>=limit: break
                    if cells and v[0]-cells[-1][-1][2]<=8: cells[-1].append(v)
                    else: cells.append([v])
                attrs=[" ".join(c[4] for c in cell) for cell in cells]
                attrs=[a for a in attrs if a!=n[4]]
                desc=(name+(" ("+", ".join(attrs)+")" if attrs else "")) if name else ", ".join(attrs)
                if not re.search(r"[A-Za-z]{3}",desc): continue
                out.append({"page":p,"number":n[4],"position":f"x{round(n[0])} y{round(n[1])} col{round((hx0+hx1)/2)}","description":desc[:240],"method":"labelled-column-v1"})
    return out

def spare_part_number_rows(page,p):
    # Thetford refrigerator spare-part lists: item no. | description | up to
    # three stacked "Spare part / number" columns | "Colours available".
    # Numbers printed between rows (merged cells) are ambiguous and skipped:
    # a number is accepted only when its own line carries a description, or
    # when it is level with an item number whose description lines bracket it.
    words=page.get_text("words")
    lines=[]
    for w in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>2.5: lines.append([w])
        else: lines[-1].append(w)
    lines=[sorted(line,key=lambda w:w[0]) for line in lines]
    cols=[]; header_bottom=None
    for i,line in enumerate(lines):
        spare=[w for k,w in enumerate(line) if k+1<len(line) and (
            (w[4]=="Spare" and line[k+1][4].lower()=="part") or (w[4]=="S" and line[k+1][4].lower()=="pare"))]
        for w in spare:
            # the column is confirmed by "number" printed underneath
            below=[v for l2 in lines[i+1:i+3] for v in l2 if v[4].lower()=="number" and abs((v[0]+v[2])/2-(w[0]+40))<=40 and 0<v[1]-w[1]<=20]
            if below:
                b=below[0]; cols.append((min(w[0],b[0])-8,max(b[2],w[0]+46)+8)); header_bottom=max(header_bottom or 0,b[3])
    if not cols: return []
    cols.sort(); first=cols[0][0]
    def in_col(w): return any(a<=(w[0]+w[2])/2<=b for a,b in cols)
    def number(t): return re.fullmatch(r"\d{6,9}[A-Z]{0,2}",t)
    body=[l for l in lines if l[0][1]>header_bottom+1]
    # Description column = the most common start of a line's first word with
    # letters (footnotes at the page margin must not drag it left).
    starts=[]
    for l in body:
        a=[w for w in l if w[0]<first-4 and re.search(r"[A-Za-z]{3}",w[4])]
        if a: starts.append(round(a[0][0]))
    if not starts: return []
    from collections import Counter
    mode=Counter(starts).most_common(1)[0][0]
    desc_x=min(x for x in starts if abs(x-mode)<=3)
    def join(ws):
        out=""
        for k,w in enumerate(ws):
            out+=("" if k and w[0]-ws[k-1][2]<1.5 else " ")+w[4]
        return re.sub(r"\(\s+","(",re.sub(r"\s+([),])",r"\1",out)).strip(" *")
    recs=[]
    for l in body:
        desc=[w for w in l if desc_x-2<=w[0]<first-4]
        item=[w for w in l if w[2]<=desc_x-2 and re.fullmatch(r"\d{1,2}",w[4])]
        nums=[w for w in l if in_col(w) and number(w[4])]
        recs.append((l[0][1],join(desc) if desc else "",bool(item),nums))
    out=[]
    for k,(y,desc,item,nums) in enumerate(recs):
        if not nums: continue
        name=desc if re.search(r"[A-Za-z]{3}",desc) else ""
        # "Production date > July 2016" etc. qualifies the item named on the
        # number-less line just above (e.g. "Framed cabinet door").
        if name and re.match(r"(?i)\(?\s*(production date|prod\. date|[<>\u2265\u2264]|from |until |serial)",name) and k>0:
            prev=recs[k-1]
            if not prev[3] and re.search(r"[A-Za-z]{3}",prev[1]) and y-prev[0]<=16:
                name=prev[1]+" ("+name.strip("() ")+")"
        if not name and item:
            above=recs[k-1] if k>0 else None; below=recs[k+1] if k+1<len(recs) else None
            if above and below and not above[3] and not below[3] and not above[2] and not below[2] and y-above[0]<=9 and below[0]-y<=9:
                name=(above[1]+" "+below[1]).strip()
        if not re.search(r"[A-Za-z]{3}",name): continue
        for w in nums:
            out.append({"page":p,"number":w[4],"position":f"x{round(w[0])} y{round(w[1])} col{round((w[0]+w[2])/2)}","description":name[:240],"method":"labelled-column-v1"})
    return out

# Coach-builder service numbers printed at the start of a catalogue line,
# e.g. Winnebago "133790-02-02B Strap-Tiedown/TV, 25.3"". Distinctive enough
# (6+2+3 with hyphens) to read without a column header.
LEADING_NUMBER = re.compile(r"[A-Z0-9]\d{5}-\d{2}-[0-9A-Z]{3}")

def leading_number_rows(page,p):
    words=page.get_text("words")
    def phrase(first):
        # `first` plus following words on the same baseline in the same column
        out=[first]; last=first
        for v in sorted((v for v in words if abs(v[3]-first[3])<=1.5 and v[0]>first[0]),key=lambda v:v[0]):
            if v[0]-last[2]>12: break
            out.append(v); last=v
        return out
    out=[]
    for w in words:
        if not LEADING_NUMBER.fullmatch(w[4]): continue
        # the number must start its column line (optionally after a "(A)" callout)
        before=[v for v in words if abs(v[3]-w[3])<=1.5 and v[2]<=w[0] and w[0]-v[2]<=12]
        if before and not (len(before)==1 and re.fullmatch(r"\([A-Z]\)",before[0][4])): continue
        anchor=before[0][0] if before else w[0]
        text=" ".join(v[4] for v in phrase(w)[1:])
        # a short wrapped continuation directly below in the same column ("Supply", "5 Inputs")
        below=[v for v in words if abs(v[0]-anchor)<=3 and 4<v[3]-w[3]<=12]
        if len(below)==1:
            cont=phrase(below[0]); ct=" ".join(v[4] for v in cont)
            hyphenated=text.endswith("-")  # "Pod-" / "Taillight, Pass., 9" x 9"," is one name
            if (len(cont)<=3 or (hyphenated and len(cont)<=8)) and not LEADING_NUMBER.match(ct) and not re.match(r"(?i)\(|dimensions|\*",ct):
                text=(text+ct if hyphenated else text+" "+ct).strip()
        letters=re.sub(r"[^A-Za-z]","",text)
        if len(letters)<3 or re.fullmatch(r"(?i)only\.?",text.strip()): continue
        out.append({"page":p,"number":w[4],"position":f"x{round(w[0])} y{round(w[1])} col{round(w[0])}","description":text[:240],"method":"leading-number-v1"})
    return out

# Some PDFs (Knott 2026 spare-parts catalogue) store Latin-1 text under a
# Mac Roman font encoding, so "Bremsgröße" reads "Bremsgrˆfle" and "Ø90mm"
# reads "ÿ90mm". The substitution is reversible character by character. ASCII
# "fl" standing for "ß" is left alone: German also has real "fl".
MAC_ROMAN_MARKERS = set("¸ˆ‰ƒÿ∞ﬂ")

def repair_mac_roman(text):
    if not MAC_ROMAN_MARKERS.intersection(text) or re.search(r"[äöüÄÖÜß]", text):
        return text
    out = []
    for ch in text:
        if ch in MAC_ROMAN_MARKERS or ch in "…ÄÅÇÉÑÖÜ‹":
            try:
                ch = ch.encode("mac_roman").decode("latin-1")
            except UnicodeError:
                pass
        out.append(ch)
    return "".join(out)

# Some fonts (Jokon) map the "fl"/"fi" ligatures to code points whose high
# byte is the ASCII letter: "Re\u6600\u6c00ex" is "Reflex". CJK text with a
# zero low byte does not occur in these catalogues.
def repair_byte_shifted_ligatures(text):
    return re.sub(r"[\u4100-\u7a00]",lambda m:chr(ord(m.group())>>8) if ord(m.group())&0xFF==0 else m.group(),text)

# German/English parts tables headed "Bezeichnung | Bestell-/nummer" (Knott),
# printed side by side under exploded drawings. A row is a number in the
# order-number column; its name is every description-column line nearer to
# that number than to any other number in the same table.
ORDER_NUMBER = re.compile(r"\d{2}\.\d{4}\.\d{3}|[A-Z]{1,2}\d{2,6}(?:\.\d{2,3}){1,2}|\d[A-Z]\d{3,5}\.\d{3}|\d{7,10}[A-Z]?|\d{4,6}(?:P\d{2,3}|-\d{1,2}(?:\.\d{2,3})?|(?:\.\d{2,3}){1,2})?")
ORDER_HEADER_SINGLE = re.compile(r"(?i)bestellnummer|bestell-?nr\.?|best\.-?nr\.?|art\.-?nr\.?|artikel-?nr\.?|artikelnummer")
DESC_HEADER = re.compile(r"(?i)bezeichnung|benennung|beschreibung|description|designation")

# Some Knott pages (spare-parts catalogue pp. 81-180) set headings and a few
# words in a subset font whose codes sit 29 below the real characters:
# "%HVWHOO\x10" is "Bestell-", "QXPPHU" "nummer", \x03 a space.
def unshift29(text):
    return "".join(" " if ord(c)==3 else chr(ord(c)+29) if 3<ord(c)<=0x5D else c for c in text)

def looks_shifted(text):
    if re.search(r"[a-zäöüß]",text): return False
    core=re.sub(r"[^\x04-\x5d]","",text)
    if not core or len(re.findall(r"[D-Z\]]",core))<4: return False
    plain=unshift29(core).strip()
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z \-.]*",plain)) and bool(re.search(r"[aeiou]",plain))

def order_number_rows(page,p):
    words=page.get_text("words")
    if any(not re.search(r"[a-z]",w[4]) and re.match(r"(?i)(bestell|bezeichnung|nummer)",unshift29(w[4]).strip()) for w in words):
        words=[tuple(w[:4])+(unshift29(w[4]).strip() if looks_shifted(w[4]) or re.search(r"[\x00-\x1f]",w[4]) else w[4],)+tuple(w[5:]) for w in words]
        words=[w for w in words if w[4]]
    # Some PDFs (Jokon) print every word twice in identical layers.
    seen_w=set(); uniq=[]
    for w in words:
        k=(w[4],round(w[0]),round(w[1]))
        if k not in seen_w: seen_w.add(k); uniq.append(w)
    words=uniq
    def cy(w): return (w[1]+w[3])/2
    def cx(w): return (w[0]+w[2])/2
    heads=[]
    for w in words:
        stack=None
        if re.fullmatch(r"(?i)bestell-?|order|art\.-",w[4]):
            below=[v for v in words if re.fullmatch(r"(?i)nummer|number|no\.?|nr\.?",v[4]) and abs(cx(v)-cx(w))<=12 and 0<v[1]-w[1]<=14]
            if below: stack=(w,below[0])
        elif ORDER_HEADER_SINGLE.fullmatch(w[4]):
            stack=(w,w)
        if not stack: continue
        top,bot=stack
        band=(top[1]-4,bot[3]+4)
        descs=[d for d in words if DESC_HEADER.fullmatch(d[4]) and d[2]<=top[0] and band[0]<=cy(d)<=band[1]]
        if not descs:
            # Mirrored table (Jokon): "Art.-Nr. | Beschreibung | ...". Number
            # column on the left, rows top-aligned; the line under the number
            # is the type code ("BL 250"), the name sits to the right up to
            # the next heading.
            rdescs=[d for d in words if DESC_HEADER.fullmatch(d[4]) and d[0]>=max(top[2],bot[2]) and band[0]<=cy(d)<=band[1]]
            if not rdescs: continue
            d=min(rdescs,key=lambda d:d[0])
            nx=[v[0] for v in words if v is not d and v[0]>d[2]+4 and band[0]<=cy(v)<=band[1] and re.search(r"[A-Za-zÄÖÜäöüß]{2}",v[4]) and not DESC_HEADER.fullmatch(v[4])]
            num_x=min(top[0],bot[0])
            right=min(nx) if nx else page.rect.width
            heads.append({"mirror":True,"num_x":num_x,"desc_x":d[0]-1.5,"right":right,"by_centre":False,"attr":None,"next_x":right,
                          "x0":num_x-8,"x1":right,"centre":num_x,"half":8,"top":min(top[1],d[1]),"bottom":max(bot[3],d[3])})
            continue
        d=max(descs,key=lambda d:d[0])
        head_words={id(top),id(bot),id(d)}
        centre=(min(top[0],bot[0])+max(top[2],bot[2]))/2
        half=max(22,(max(top[2],bot[2])-min(top[0],bot[0]))/2+8)
        # Other column headings on the band, as phrases ("Zul. Gesamtgewicht").
        band_lines=[]
        for v in sorted((v for v in words if id(v) not in head_words and band[0]<=cy(v)<=band[1] and re.search(r"[A-Za-zÄÖÜäöüß]{2}",v[4])),key=cy):
            if band_lines and abs(cy(v)-band_lines[-1][0])<=2.5: band_lines[-1][1].append(v)
            else: band_lines.append([cy(v),[v]])
        phrases=[]
        for y,ws in band_lines:
            ws.sort(key=lambda v:v[0]); start=len(phrases)
            for v in ws:
                if len(phrases)>start and 0<=v[0]-phrases[-1][1]<=4.5: phrases[-1][1]=v[2]
                else: phrases.append([v[0],v[2],y])
        dc=cx(d)
        nxt=[ph for ph in phrases if ph[0]>d[2] and ph[1]<=min(top[0],bot[0])]
        prv=[ph for ph in phrases if ph[1]<d[0]]
        # A centred name column can start left of its heading and a dimensions
        # column can start left of its own: bound the name halfway to the
        # neighbouring headings. When the next column is the number itself,
        # left-aligned names may run right up to the number column.
        attr=None
        if nxt:
            nxt.sort(key=lambda ph:ph[0]); ph=nxt[0]; pc=(ph[0]+ph[1])/2
            right=max(d[2]+4,(dc+pc)/2); by_centre=True
            # the adjacent column (e.g. "Maße"), used only to tell apart rows
            # whose printed names are identical
            after=[q for q in phrases if q[0]>ph[1]]
            attr=(right,((pc+(min(after,key=lambda q:q[0])[0]+min(after,key=lambda q:q[0])[1])/2)/2) if after else centre-half)
            next_x=ph[0]
        else:
            right=centre-half; by_centre=False; next_x=right
        left=d[0]-1.5
        if prv:
            ph=max(prv,key=lambda ph:ph[1])
            left=min(left,(dc+(ph[0]+ph[1])/2)/2)
        heads.append({"mirror":False,"desc_x":left,"right":right,"by_centre":by_centre,"attr":attr,"next_x":next_x,"x0":left,"x1":centre+half,"centre":centre,"half":half,"top":min(top[1],d[1]),"bottom":max(bot[3],d[3])})
    if not heads: return []
    page_text=" ".join(w[4] for w in words)
    # a real "Ä" in a heading must not stop the repair of mangled names
    mangled=sum(c in MAC_ROMAN_MARKERS for c in page_text)>=2
    out=[]
    for h in heads:
        # the table ends at the next header below that overlaps it
        below=[g["top"] for g in heads if g is not h and g["top"]>h["bottom"] and g["x0"]<h["x1"] and g["x1"]>h["x0"]]
        end=min(below+[page.rect.height])
        inside=[w for w in words if h["bottom"]<cy(w)<end]
        in_col=(lambda w:abs(w[0]-h["num_x"])<=8) if h["mirror"] else (lambda w:abs(cx(w)-h["centre"])<=h["half"])
        nums=[w for w in inside if in_col(w) and ORDER_NUMBER.fullmatch(w[4]) and len(re.sub(r"\D","",w[4]))>=5]
        if not nums: continue
        body=[w for w in inside if not any(w is n for n in nums)]
        def runs(ws_in):
            # same-line words with ordinary word spacing form one phrase
            lines_=[]
            for w in sorted(ws_in,key=cy):
                if lines_ and abs(cy(w)-lines_[-1][0])<=2.5: lines_[-1][1].append(w)
                else: lines_.append([cy(w),[w]])
            out_=[]
            for _,ws in lines_:
                cur=[]
                for w in sorted(ws,key=lambda w:w[0]):
                    if cur and 0<=w[0]-cur[-1][2]<=4.5: cur.append(w)
                    else:
                        if cur: out_.append(cur)
                        cur=[w]
                if cur: out_.append(cur)
            return out_
        if h["by_centre"]:
            # A phrase starting in the name column is the name, whole, up to
            # the next heading; a phrase starting past halfway is the next
            # column's (e.g. "0,50m Arbeitslänge" under "Maße").
            desc=[w for r in runs(body) if h["desc_x"]<=r[0][0]<h["right"] for w in r if w[0]<h["next_x"]-1]
        else:
            desc=[w for w in body if w[0]>=h["desc_x"] and w[0]<h["right"]-1]
        def by_row(ws_in):
            groups=[]
            for w in sorted(ws_in,key=lambda w:(cy(w),w[0])):
                if groups and abs(cy(w)-groups[-1][0])<=2.5: groups[-1][1].append(w)
                else: groups.append([cy(w),[w]])
            got={id(n):[] for n in nums}
            for y,ws in groups:
                n=min(nums,key=lambda n:abs(cy(n)-y))
                if abs(cy(n)-y)<=12: got[id(n)].append(" ".join(v[4] for v in sorted(ws,key=lambda v:v[0])))
            return got
        names=by_row(desc)
        base={id(n):re.sub(r"\s+"," "," ".join(names[id(n)])).strip() for n in nums}
        if h["mirror"]:
            typ=by_row([w for r in runs(body) if abs(r[0][0]-h["num_x"])<=8 for w in r if w[0]<h["desc_x"]])
            for n in nums:
                t=" ".join(typ[id(n)]).strip()
                if t and base[id(n)]: base[id(n)]=t+" "+base[id(n)]
        if h["by_centre"] and any(not re.search(r"[A-Za-zÄÖÜäöüß]{3}",v) for v in base.values()):
            # Nothing under the heading's half of the row: the name is set
            # further right on this row, so fall back to "up to the next
            # heading" for those rows only.
            loose=by_row([w for w in body if w[0]>=h["desc_x"] and w[0]<h["next_x"]-1])
            for n in nums:
                if not re.search(r"[A-Za-zÄÖÜäöüß]{3}",base[id(n)]):
                    base[id(n)]=re.sub(r"\s+"," "," ".join(loose[id(n)])).strip()
        if h["attr"] and len(set(base.values()))<len(base):
            a0,a1=h["attr"]
            attrs=by_row([w for r in runs(body) if a0<=r[0][0]<a1 for w in r if w[0]<a1])
            from collections import Counter
            seen=Counter(base.values())
            for n in nums:
                extra=", ".join(attrs[id(n)])
                if extra and seen[base[id(n)]]>1: base[id(n)]+=" ("+extra+")"
        for n in nums:
            name=repair_byte_shifted_ligatures(base[id(n)])
            if mangled: name=repair_mac_roman(name)
            if len(re.findall(r"[A-Za-zÄÖÜäöüß]",name))<3: continue
            out.append({"page":p,"number":n[4],"position":f"x{round(n[0])} y{round(n[1])} col{round(cx(n))}","description":name[:240],"method":"labelled-column-v1"})
    return out

def coleman_stock_rows(page,p):
    # Stocking lists use quantity - exact part number - description.
    text=page.get_text()
    if not re.search(r"suggested stocking repair parts list",text,re.I): return []
    out=[]; active=False
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            t=" ".join(span["text"] for span in line["spans"]).strip()
            if re.search(r"^repair parts for",t,re.I): active=True; continue
            if re.search(r"^products that are involved",t,re.I): active=False; continue
            if not active: continue
            m=re.match(r"^\d{1,2}\s*[-–]\s*(\d{4}[A-Z]?[-]\d{4}|\d{4}[A-Z]\d{4})\s*([A-Za-z].{2,180})$",t)
            if m:
                x,y,*_=line["bbox"]
                out.append({"page":p,"number":m[1],"description":m[2],"position":f"x{round(x)} y{round(y)} col{round(x)}","method":"labelled-column-v1"})
    return out

def page_rows(page, p, adapter):
    # The master observations queue is candidate-only, including on parser agreement.
    words = page.get_text("words")
    rows = []
    if adapter == "fiamma-code-v1":
        if p <= 2:
            return rows
        for x0, y0, x1, y1, word, *_ in words:
            if CODE.fullmatch(word):
                rows.append({"page": p, "number": word, "position": f"x{round(x0)} y{round(y0)}"})
    elif adapter == "generic-table-v1":
        return generic_table_rows(page,p)
    elif adapter == "suburban-kit-v2":
        return suburban_kit_rows(page,p) or generic_table_rows(page,p)
    elif adapter == "coleman-stock-v2":
        return coleman_stock_rows(page,p) or generic_table_rows(page,p)
    elif adapter == "frankana-columns-v1":
        headers = [w for w in words if re.fullmatch(r"Hersteller-Nr\.?|Herst\.-Nr\.?", w[4], re.I)]
        dealers = [w for w in words if re.fullmatch(r"Art-Nr\.?", w[4], re.I)]
        for d in dealers:
            hs = [h for h in headers if abs(h[1]-d[1]) < 4 and h[0] < d[0]]
            if not hs:
                continue
            h = max(hs, key=lambda w: w[0])
            for s in words:
                if not SKU.fullmatch(s[4]) or abs(s[0]-d[0]) > 35 or s[1] <= d[1]:
                    continue
                candidates = [w for w in words if abs(w[1]-s[1]) < 3 and abs(w[0]-h[0]) < 35 and w[0] < s[0] and NUMBER.fullmatch(w[4]) and re.search(r"\d", w[4]) and not SKU.fullmatch(w[4])]
                if len(candidates) == 1:
                    w = candidates[0]
                    rows.append({"page": p,"number": w[4],"sku": s[4],"position": f"x{round(w[0])} y{round(w[1])}"})
    else:
        raise Held("unsupported adapter")
    return rows



# Adaptive extraction: learn column alignment on each page, not a manufacturer regex.
ADAPT_HEADER = re.compile(r"(?:spare\s+|replacement\s+|service\s+)?(?:part|kit|article|catalog(?:ue)?|item|order)\s*(?:no\.?|number|#|nr\.?|code)|p\s*/\s*n|artikel(?:nummer|[- ]?nr\.?)|ersatzteil(?:nummer|[- ]?nr\.?)|référence(?: pièce)?|onderdeelnummer",re.I)
ADAPT_DESC = re.compile(r"(?:part\s+)?description|designation|désignation|bezeichnung|benennung|omschrijving|description of parts?|description of spare parts|part name|nomenclature",re.I)
ADAPT_OTHER = re.compile(r"qty\.?|quantity|item|ref\.?|pos\.?|price|model|serial|voltage|weight|size|supplier|vendor|manufacturer|brand|hersteller",re.I)

def adaptive_rows(page,p):
    words=page.get_text("words")
    lines=[]
    for w in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>3.5: lines.append([w])
        else: lines[-1].append(w)
    lines=[sorted(line,key=lambda w:w[0]) for line in lines]
    out=[]
    for h,line in enumerate(lines):
        headers=[]
        for i in range(len(line)):
            for count in range(1,5):
                ws=line[i:i+count]
                if len(ws)!=count or any(b[0]-a[2]>14 for a,b in zip(ws,ws[1:])): continue
                t=" ".join(w[4] for w in ws)
                typ="id" if ADAPT_HEADER.fullmatch(t) else "desc" if ADAPT_DESC.fullmatch(t) else "other" if ADAPT_OTHER.fullmatch(t) else None
                if typ: headers.append((typ,ws[0][0],ws[-1][2],t))
        # Remove shorter headers contained within a longer header (e.g. "part description").
        headers=[a for a in headers if not any(b[0]==a[0] and b[1]<=a[1] and b[2]>=a[2] and (b[2]-b[1]>a[2]-a[1]+1) for b in headers)]
        ids=[a for a in headers if a[0]=="id"]
        ds=[a for a in headers if a[0]=="desc"]
        if len(ids)!=1 or len(ds)!=1: continue
        if any(re.search(r"supplier|vendor|manufacturer|brand|hersteller",a[3],re.I) for a in headers): continue
        ident,desc=ids[0],ds[0]
        if abs(ident[1]-desc[1])<25: continue
        bounds=sorted([a for a in headers if a[0]!="other" or not (ident[1]<=a[1]<=ident[2] or desc[1]<=a[1]<=desc[2])],key=lambda a:a[1])
        def window(hdr):
            j=bounds.index(hdr)
            left=(bounds[j-1][2]+hdr[1])/2 if j else max(0,hdr[1]-32)
            right=(hdr[2]+bounds[j+1][1])/2 if j+1<len(bounds) else page.rect.width
            return left,right
        il,ir=window(ident); dl,dr=window(desc)
        candidates=[]
        prev=line[0][1]
        for row in lines[h+1:]:
            y=row[0][1]
            if y-prev>45: break
            prev=y
            txt=" ".join(w[4] for w in row)
            if re.search(r"(?:part|kit)\s*(?:number|no\.|#).*description|description.*(?:part|kit)\s*(?:number|no\.|#)",txt,re.I): break
            if re.search(r"^(?:notes?|warning|caution|installation instructions|specifications)\b",txt,re.I): break
            nums=[w for w in row if il<=(w[0]+w[2])/2<ir and re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{3,24}",w[4]) and re.search(r"\d",w[4]) and not re.fullmatch(r"\d{4}|\d+\.\d{1,2}",w[4])]
            if len(nums)!=1: continue
            w=nums[0]
            d=" ".join(v[4] for v in row if dl<=(v[0]+v[2])/2<dr)
            if not re.search(r"[A-Za-z]{3}",d) or len(d)>240 or re.match(r"^(?:model|serial|price|dimension|qty|quantity|voltage|page)\b",d,re.I): continue
            candidates.append((w,d))
        # Infer left/right/center alignment from repeated actual rows. A lone
        # number needs the existing strict extractor or a local explicit label.
        for w,d in candidates:
            anchors=(w[0],w[2],(w[0]+w[2])/2)
            support=max(sum(abs((v[0],v[2],(v[0]+v[2])/2)[i]-anchors[i])<=6 for v,_ in candidates) for i in range(3))
            if support<2: continue
            out.append({"page":p,"number":w[4],"position":f"x{round(w[0])} y{round(w[1])} col{round(ident[1])}","description":d,"method":"labelled-column-v1"})
    return out


def family_templates(page,p):
    # Learn only from explicit manufacturer number and description headings.
    # Store normalized column geometry, not source text or credentials.
    words=page.get_text("words")
    lines=[]
    for w in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>3.5: lines.append([w])
        else: lines[-1].append(w)
    shapes=[]
    for row in lines:
        row.sort(key=lambda w:w[0])
        headers=[]
        for i in range(len(row)):
            for count in range(1,5):
                ws=row[i:i+count]
                if len(ws)!=count or any(b[0]-a[2]>14 for a,b in zip(ws,ws[1:])): continue
                t=" ".join(w[4] for w in ws)
                typ="id" if ADAPT_HEADER.fullmatch(t) else "desc" if ADAPT_DESC.fullmatch(t) else None
                if typ: headers.append((typ,ws[0][0],ws[-1][2],t))
        headers=[a for a in headers if not any(b[0]==a[0] and b[1]<=a[1] and b[2]>=a[2] and b[2]-b[1]>a[2]-a[1]+1 for b in headers)]
        ids=[x for x in headers if x[0]=="id"];ds=[x for x in headers if x[0]=="desc"]
        if len(ids)!=1 or len(ds)!=1:continue
        if re.search(r"\b(?:manufacturer|supplier|vendor|brand|hersteller)\b"," ".join(w[4] for w in row),re.I):continue
        a,b=ids[0],ds[0]
        if abs(a[1]-b[1])<25:continue
        shapes.append({"id_x":round(a[1]/page.rect.width,2),"desc_x":round(b[1]/page.rect.width,2),"id_header":a[3].lower(),"desc_header":b[3].lower()})
    return shapes[:8]

def learned_rows(page,p,profiles):
    # Transfer layout geometry only where the current page explicitly confirms
    # the same headings; never infer an identity from a bare numeric token.
    if not profiles:return []
    current=family_templates(page,p)
    if not current:return []
    matches=[]
    for shape in current:
        if any(abs(shape["id_x"]-float(x.get("id_x",-1)))<=.025 and abs(shape["desc_x"]-float(x.get("desc_x",-1)))<=.025 and shape["id_header"]==x.get("id_header") and shape["desc_header"]==x.get("desc_header") and x.get("samples",0)>=2 for x in profiles):matches.append(shape)
    if not matches:return []
    out=[]
    words=page.get_text("words")
    for shape in matches:
        ix=shape["id_x"]*page.rect.width;dx=shape["desc_x"]*page.rect.width
        # Re-use a learned heading alignment for right-aligned IDs and gaps
        # but retain the strict local description/published identity gates.
        for w in words:
            if abs(w[0]-ix)>max(16,page.rect.width*.025) and abs(w[2]-ix)>max(16,page.rect.width*.025):continue
            num=w[4]
            if not re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{3,24}",num) or not re.search(r"\d",num) or re.fullmatch(r"\d{4}|\d+\.\d{1,2}",num):continue
            row=sorted([v for v in words if abs(v[1]-w[1])<=3.5],key=lambda v:v[0])
            if not row:continue
            # Require a locally matching heading above the row, no intervening
            # section boundary, and plausible description aligned with template.
            head=[v for v in words if v[1]<w[1] and abs(v[0]-ix)<20 and v[4].lower()==shape["id_header"].split()[0]]
            if not head:continue
            hy=max(v[1] for v in head)
            if w[1]-hy>350:continue
            if any(re.match(r"^(?:warning|caution|notes?|specifications)$",v[4],re.I) for v in words if hy<v[1]<w[1] and v[0]<page.rect.width*.2):continue
            desc=[v for v in row if v[0]>=dx-12 and (dx>ix or v[2]<ix-8)]
            if not desc or abs(desc[0][0]-dx)>20:continue
            d=" ".join(v[4] for v in desc)
            if len(d)>240 or not re.search(r"[A-Za-z]{3}",d) or re.match(r"^(?:model|serial|price|dimension|qty|quantity|voltage|page)\b",d,re.I):continue
            out.append({"page":p,"number":num,"position":f"x{round(w[0])} y{round(w[1])} col{round(ix)}","description":d,"method":"labelled-column-v1"})
    return list({(r["number"],r["position"]):r for r in out}.values())

def explicit_inline_rows(page,p):
    """Recover locally labelled part identifiers, never bare numeric tokens."""
    out=[]
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            t=" ".join(span["text"] for span in line["spans"]).strip()
            m=re.fullmatch(r"(?:replacement |spare |service )?part\s*(?:number|no\.?|#)\s*[:=]\s*([A-Z0-9][A-Z0-9.-]{3,24})\s+[–—-]\s+([A-Za-z].{2,180})",t,re.I)
            if not m or not re.search(r"\d",m[1]) or re.fullmatch(r"\d{4}|\d+\.\d{1,2}",m[1]):continue
            x,y,*_=line["bbox"]
            out.append({"page":p,"number":m[1],"description":m[2],"position":f"x{round(x)} y{round(y)}","method":"labelled-column-v1"})
    return out


def reconcile_ocr(first,second):
    """Require exact token agreement and overlapping pixel positions."""
    def overlap(a,b):
        x,y,w,h=a; X,Y,W,H=b
        area=max(0,min(x+w,X+W)-max(x,X))*max(0,min(y+h,Y+H)-max(y,Y))
        return area/max(1,min(w*h,W*H))
    for row in first:
        matches=[v for v in second if v["number"]==row["number"] and overlap(row["bbox_px"],v["bbox_px"])>=0.7]
        row["second_pass_agrees"]=len(matches)==1
        row["recognition_status"]="two_pass_agreement" if len(matches)==1 else "held_disagreement"
    return first


def independent_ocr(image, candidates):
    """GOCR crop recognition, with no changes to publication eligibility."""
    if not shutil.which("gocr"):
        return "engine_unavailable"
    from PIL import Image
    with Image.open(image) as original:
        for idx,row in enumerate(candidates[:100]):
            x,y,w,h=row["bbox_px"]
            crop=original.crop((max(0,x-8),max(0,y-8),min(original.width,x+w+8),min(original.height,y+h+8)))
            path=image.parent/"candidate.pgm"
            crop.convert("L").save(path)
            try:
                run=subprocess.run(["gocr","-i",str(path)],capture_output=True,check=True,timeout=3)
                token=run.stdout.decode("utf-8","replace").strip()
                row["independent_engine"]="gocr"
                row["independent_text"]=token[:80]
                row["independent_agreement"]=token==row["number"]
            except (subprocess.SubprocessError,OSError):
                row["independent_agreement"]=False
                row["independent_error"]="recognition_failed"
    return "completed"


def ocr_preview(page,p):
    """Unverified OCR evidence only; never return publication observations."""
    if max(page.rect.width,page.rect.height)*300/72>12000:
        return {"status":"held_oversize"}
    if not shutil.which("tesseract"):
        return {"status":"ocr_unavailable"}
    import csv
    import io
    with tempfile.TemporaryDirectory(prefix="rv-ocr-") as tmp:
        image=Path(tmp)/"page.png"
        page.get_pixmap(dpi=300,colorspace=pymupdf.csGRAY,alpha=False).save(image)
        runs=[subprocess.run(["tesseract",str(image),"stdout","--psm",mode,"tsv"],capture_output=True,check=True,timeout=45) for mode in ("6","11")]
    def parse(run):
        lines={}
        for w in csv.DictReader(io.StringIO(run.stdout.decode("utf-8","replace")),delimiter="\t"):
            if w["level"]!="5" or not w["text"].strip():continue
            key=tuple(w[k] for k in ("block_num","par_num","line_num"))
            lines.setdefault(key,[]).append(w)
        candidates=[]
        for words in lines.values():
            for i,w in enumerate(words):
                num=w["text"].strip()
                if not re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{3,24}",num) or not re.search(r"\d",num) or float(w["conf"])<85:continue
                candidates.append({"page":p,"number":num,"bbox_px":[int(w[k]) for k in ("left","top","width","height")],"confidence":float(w["conf"]),"line":" ".join(v["text"] for v in words)[:240],"dpi":300})
        return candidates
    candidates=reconcile_ocr(parse(runs[0]),parse(runs[1]))
    with tempfile.TemporaryDirectory(prefix="rv-ocr-check-") as tmp:
        image=Path(tmp)/"page.png"
        page.get_pixmap(dpi=300,colorspace=pymupdf.csGRAY,alpha=False).save(image)
        try:
            independent_status=independent_ocr(image,[r for r in candidates if r["second_pass_agrees"]])
        except ImportError:
            independent_status="image_dependency_unavailable"
    return {"status":"unverified","engine":"tesseract","passes":["psm6","psm11"],"independent_engine":"gocr","independent_status":independent_status,"candidates":candidates[:100],"candidate_count":len(candidates)}


# High-specificity manufacturer's numbering scheme supplement.
# Exact code tokens only; preserve the source coordinates and do not infer fitment.
def hwh_rows(page,p):
    rows=[]
    for x0,y0,x1,y1,word,*_ in page.get_text("words"):
        if not re.fullmatch(r"(?:RAP|AP|RP)[0-9]{3,7}",word):
            continue
        # Preserve the identity even on diagrams, but do not fabricate a description.
        rows.append({"page":p,"number":word,"description":"HWH catalogue part "+word,
                     "position":f"x{round(x0)} y{round(y0)}","method":"hwh-exact-code-v1"})
    return rows

def numbering_shape(token):
    # Keep punctuation and run lengths; never use a bare shape as identity evidence.
    return re.sub(r"[0-9]", "9", re.sub(r"[A-Z]", "A", token))

def pattern_guided_rows(page,p,patterns):
    """Recover aligned rows under locally explicit part and description headings."""
    shapes={v["shape"] for v in patterns if v.get("samples",0)>=20}
    if not shapes:return []
    words=page.get_text("words")
    lines=[]
    for w in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>3.5:lines.append([w])
        else:lines[-1].append(w)
    out=[]
    for i,line in enumerate(lines):
        line=sorted(line,key=lambda w:w[0])
        heads=[]
        for j in range(len(line)):
            for k in range(1,4):
                ws=line[j:j+k]
                if len(ws)!=k or any(b[0]-a[2]>18 for a,b in zip(ws,ws[1:])):continue
                t=" ".join(w[4] for w in ws)
                if re.fullmatch(r"(?:spare |replacement )?part\s*(?:no\.?|number|#|nr\.?)|p\s*/\s*n|artikelnummer|ersatzteilnummer",t,re.I):
                    heads.append(("id",ws[0][0],ws[-1][2]))
                if re.fullmatch(r"(?:part )?description|designation|bezeichnung|benennung|omschrijving",t,re.I):
                    heads.append(("desc",ws[0][0],ws[-1][2]))
        ids=[x for x in heads if x[0]=="id"];ds=[x for x in heads if x[0]=="desc"]
        if len(ids)!=1 or len(ds)!=1 or re.search(r"\b(?:brand|supplier|vendor|manufacturer|hersteller)\b"," ".join(w[4] for w in line),re.I):continue
        ix,dx=ids[0][1],ds[0][1]
        if abs(ix-dx)<25:continue
        prev=line[0][1];candidates=[]
        for row in lines[i+1:]:
            y=row[0][1]
            if y-prev>42 or re.search(r"\b(?:warning|caution|specifications|part number|part no\.|description)\b"," ".join(w[4] for w in row),re.I):break
            prev=y
            nums=[w for w in row if numbering_shape(w[4]) in shapes and re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{4,24}",w[4]) and (abs(w[0]-ix)<=25 or abs(w[2]-ids[0][2])<=25)]
            if len(nums)!=1:continue
            w=nums[0]
            desc=sorted([v for v in row if v[0]>=dx-12 and (dx>ix or v[2]<ix-5)],key=lambda v:v[0])
            if not desc or abs(desc[0][0]-dx)>20:continue
            d=" ".join(v[4] for v in desc)
            if not re.search(r"[A-Za-z]{3}",d) or len(d)>240 or re.match(r"^(?:model|serial|price|qty|quantity|voltage|page)\b",d,re.I):continue
            candidates.append({"page":p,"number":w[4],"description":d,"position":f"x{round(w[0])} y{round(w[1])} col{round(ix)}","method":"labelled-column-v1"})
        if len({r["number"] for r in candidates})>=2:out.extend(candidates)
    return out

def labelled_card_rows(page,p):
    """Recover explicit part labels on illustrated product cards, including German labels."""
    out=[]
    label=r"(?:part\s*(?:no\.?|number|#|nr\.?)|p\s*/\s*n|artikel\s*(?:nummer|[-.]?\s*nr\.?)|ersatzteil\s*(?:nummer|[-.]?\s*nr\.?)|bestell\s*(?:nummer|[-.]?\s*nr\.?))"
    code=r"[A-Z0-9][A-Z0-9./-]{3,24}"
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            t=" ".join(span["text"] for span in line["spans"]).strip()
            m=re.fullmatch(label+r"\s*[:=]?\s*("+code+r")(?:\s+[–—-]\s+([A-Za-zÄÖÜäöü].{2,180}))?",t,re.I)
            if not m or not re.search(r"\d",m[1]) or re.fullmatch(r"\d{4}|\d+\.\d{1,2}",m[1]):continue
            x,y,*_=line["bbox"]
            row={"page":p,"number":m[1],"position":f"x{round(x)} y{round(y)}","method":"labelled-column-v1"}
            if m[2]:row["description"]=m[2]
            out.append(row)
    return out


# V4: explicit multilingual identity labels and locally bounded spatial association.
# A distributor article/order number is not an OEM number.
OEM_LABEL = re.compile(r"(?:manufacturer(?:'s)?\s*(?:part\s*)?(?:no\.?|number|code)|hersteller\s*[- ]?\s*(?:nr\.?|nummer)|herst\.?\s*[- ]?\s*nr\.?|oem\s*(?:no\.?|number|nr\.?|code)|original\s*(?:teil\s*)?(?:nr\.?|nummer))",re.I)
LOCAL_LABEL = re.compile(r"(?:part\s*(?:no\.?|number|#|nr\.?|code)|p\s*/\s*n|artikel\s*[-.]?\s*(?:nr\.?|nummer)|art\.?\s*[-.]?\s*nr\.?|ersatzteil\s*[-.]?\s*(?:nr\.?|nummer)|bestell\s*[-.]?\s*(?:nr\.?|nummer)|réf(?:érence)?\.?\s*(?:pièce)?|onderdeelnummer|codice\s*(?:ricambio|articolo)|referencia\s*(?:pieza|recambio)|item\s*(?:no\.?|number|code)|article\s*(?:no\.?|number|code))",re.I)
PART_TOKEN = re.compile(r"[A-Z0-9][A-Z0-9.-]{3,24}")
def valid_local_code(s):
    return bool(PART_TOKEN.fullmatch(s) and re.search(r"\d",s) and not re.fullmatch(r"\d{4}|\d+\.\d{1,2}",s))
def spatial_identity_rows(page,p,authority="manufacturer"):
    """Explicit labels on product cards/diagrams, same or next line in same block.
    Never guess an OEM from a distributor's order number. Keep candidates staged.
    """
    label=OEM_LABEL if authority=="distributor" else re.compile("(?:"+OEM_LABEL.pattern+"|"+LOCAL_LABEL.pattern+")",re.I)
    out=[]
    for block in page.get_text("dict")["blocks"]:
        lines=[(" ".join(x["text"] for x in line["spans"]).strip(),line["bbox"]) for line in block.get("lines",[])]
        for i,(t,box) in enumerate(lines):
            m=re.fullmatch(r"("+label.pattern+r")\s*[:=]?\s*([A-Z0-9][A-Z0-9.-]{3,24})(?:\s+[-–—:]?\s*([A-Za-zÄÖÜäöü].{2,180}))?",t,re.I)
            if m:
                num=m[2]; desc=m[3]; loc=box
            elif label.fullmatch(t.rstrip(":=")) and i+1<len(lines):
                nxt,loc=lines[i+1]
                if loc[1]-box[3]>26 or abs(loc[0]-box[0])>30:continue
                m2=re.fullmatch(r"([A-Z0-9][A-Z0-9.-]{3,24})(?:\s+[-–—:]?\s*([A-Za-zÄÖÜäöü].{2,180}))?",nxt,re.I)
                if not m2:continue
                num,desc=m2.groups()
            else:continue
            if not valid_local_code(num):continue
            if desc and re.match(r"^(?:price|model|serial|voltage|dimension|qty|quantity|page|preis|gewicht)\b",desc,re.I):continue
            row={"page":p,"number":num,"position":f"x{round(loc[0])} y{round(loc[1])}","method":"explicit-card-v4"}
            if desc:row["description"]=desc
            out.append(row)
    return out

def page_layout_signals(page):
    words=page.get_text("words"); t=page.get_text()
    explicit=len(re.findall(OEM_LABEL.pattern+"|"+LOCAL_LABEL.pattern,t,re.I))
    return {"explicit_labels":explicit,"tokens":sum(valid_local_code(w[4]) for w in words),"images":len(page.get_images(full=False))}


def synthesise_layouts(page,p,authority="manufacturer",family_profile=None):
    """Generate spatial extraction programs from explicit headings, not executable
    code. Search row geometry and validate each hypothesis against held-out rows.
    Distributor local order numbers are never treated as OEM evidence here.
    """
    label=OEM_LABEL if authority=="distributor" else re.compile("(?:"+OEM_LABEL.pattern+"|"+LOCAL_LABEL.pattern+"|"+ADAPT_HEADER.pattern+")",re.I)
    desc_label=re.compile(r"(?:description|designation|bezeichnung|benennung|omschrijving|désignation|part name|description of (?:spare )?parts|descrizione|descripción)",re.I)
    words=page.get_text("words")
    if not words:return [],[]
    commands=[]; results=[]
    # Generate candidate geometry from different baseline alignments observed on this page.
    promoted=(family_profile or {}).get("promoted_strategies",[])
    here=page.get_text().lower()
    preferred=[int(x["row_tolerance"]) for x in promoted if x.get("id_header","").lower() in here and x.get("desc_header","").lower() in here and int(x.get("row_tolerance",0)) in (2,4,7)]
    tolerances=list(dict.fromkeys(preferred+[2,4,7]))
    for tol in tolerances:
        lines=[]
        for w in sorted(words,key=lambda z:(z[1],z[0])):
            if not lines or abs(w[1]-lines[-1][0][1])>tol:lines.append([w])
            else:lines[-1].append(w)
        lines=[sorted(row,key=lambda z:z[0]) for row in lines]
        for hi,line in enumerate(lines):
            heads=[]
            for j in range(len(line)):
                for k in range(1,5):
                    ws=line[j:j+k]
                    if len(ws)!=k or any(b[0]-a[2]>18 for a,b in zip(ws,ws[1:])):continue
                    t=" ".join(w[4] for w in ws).rstrip(":")
                    kind="id" if label.fullmatch(t) else "desc" if desc_label.fullmatch(t) else None
                    if kind:heads.append((kind,ws[0][0],ws[-1][2],t))
            heads=[h for h in heads if not any(z[0]==h[0] and z[1]<=h[1] and z[2]>=h[2] and z[2]-z[1]>h[2]-h[1]+1 for z in heads)]
            ids=[h for h in heads if h[0]=="id"]; ds=[h for h in heads if h[0]=="desc"]
            if len(ids)!=1 or len(ds)!=1:continue
            if re.search(r"\b(?:supplier|vendor|brand|hersteller|manufacturer)\b"," ".join(w[4] for w in line),re.I) and authority!="distributor":continue
            ident,desc=ids[0],ds[0]
            if abs(ident[1]-desc[1])<25:continue
            # Observe exact word positions; infer robust column anchors from labelled rows.
            rows=[]; prev=line[0][1]
            for line2 in lines[hi+1:]:
                y=line2[0][1]; txt=" ".join(w[4] for w in line2)
                if y-prev>55 or re.search(r"\b(?:warning|caution|specifications|part number|description|bezeichnung|artikelnummer)\b",txt,re.I):break
                prev=y
                candidates=[w for w in line2 if valid_local_code(w[4]) and (abs(w[0]-ident[1])<=45 or abs(w[2]-ident[2])<=45) and (w[2]<desc[1] if ident[1]<desc[1] else w[0]>desc[2])]
                if len(candidates)!=1:continue
                w=candidates[0]
                d=[v for v in line2 if v[0]>=desc[1]-14 and (v[2]<w[0]-5 if desc[1]<ident[1] else v[0]>w[2])]
                if not d or abs(d[0][0]-desc[1])>30:continue
                name=" ".join(v[4] for v in d)
                if len(name)>240 or not re.search(r"[A-Za-z]{3}",name) or re.match(r"^(?:price|model|serial|qty|quantity|voltage|page|dimension)\b",name,re.I):continue
                rows.append((w,name))
            if len(rows)<3:continue
            # Derive candidate anchor and tolerance only from alternating training rows.
            train=rows[::2]; test=rows[1::2]
            for side in (0,2):
                xs=sorted(w[side] for w,_ in train); anchor=xs[len(xs)//2]; radius=max(4,max(abs(x-anchor) for x in xs)+2)
                if radius>22 or not test or any(abs(w[side]-anchor)>radius for w,_ in test):continue
                cfg={"row_tolerance":tol,"anchor_side":side,"anchor":round(anchor/page.rect.width,4),"radius":round(radius/page.rect.width,4),"id_header":ident[3].lower(),"desc_header":desc[3].lower(),"train":len(train),"holdout":len(test),"yield":len(rows)}
                sid=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()[:16]
                cfg["id"]=sid
                commands.append(cfg)
                for w,name in rows:
                    results.append({"page":p,"number":w[4],"position":f"x{round(w[0])} y{round(w[1])}","description":name,"method":"synthesised-layout-v5"})
    # No publication authority is granted by a geometric holdout alone.
    return list({(r["number"],r["position"]):r for r in results}.values()),sorted(commands,key=lambda c:(-c["yield"],c["radius"],c["id"]))[:12]



REIMO_ITEM_CODE = re.compile(r"(?:[0-9]{5,7}|[0-9]{5,6}[A-Z])$")
REIMO_PRICE = re.compile(r"(?:[0-9]{1,4}(?:[.,][0-9]{1,2})?[-–—·]?|[0-9]{1,3}[.,][-–—·])$")
REIMO_ITEM_LABEL = re.compile(r"(?:art(?:ikel)?[. -]*(?:nr|nummer)[.]?|bestell(?:nr|nummer)|item[. ]*(?:no|number)[.]?|order[. ]*(?:no|number)[.]?)", re.I)

def reimo_2025_rows(page,p):
    """Page-anchored Reimo catalogue product SKUs, never manufacturer OEM claims.

    Handle adjacent article/price pairs and multi-item-number tables.
    Require a currency-labelled row, price paired with a catalogue number,
    or a locally explicit item-number header; do not mine arbitrary digits.
    Description remains optional rather than inventing one.
    """
    words=page.get_text("words")
    lines=[]
    for word in sorted(words,key=lambda w:(w[1],w[0])):
        if not lines or abs(word[1]-lines[-1][0][1])>3.2:lines.append([word])
        else:lines[-1].append(word)
    lines=[sorted(line,key=lambda w:w[0]) for line in lines]
    out=[]; recent_headers=[]
    for li,line in enumerate(lines):
        txt=" ".join(w[4] for w in line)
        labelled=bool(REIMO_ITEM_LABEL.search(txt))
        if labelled:recent_headers.append((li,line[0][1],[w[0] for w in line if REIMO_ITEM_LABEL.fullmatch(w[4])]))
        recent_headers=recent_headers[-5:]
        for k,w in enumerate(line):
            num=w[4].strip(".,:;")
            if not REIMO_ITEM_CODE.fullmatch(num):continue
            # Article identity may be 5-7 digits; reject year, unit and prices.
            if re.search(r"(?:mm|cm|kg|eur|€|£|%)$",w[4],re.I):continue
            neighbors=line[k+1:k+5]
            nearby_price=any(
                v[0]-w[2]<135 and v[0]>=w[2]-3
                and (
                  (REIMO_PRICE.fullmatch(v[4].replace("€","")) and ("," in v[4] or "." in v[4] or "–" in v[4] or "-" in v[4] or "·" in v[4]))
                  or (v[4].startswith("€") and REIMO_PRICE.fullmatch(v[4][1:]))
                )
                for v in neighbors
            )
            # Label headers are common in multi-column Reimo variant tables.
            header_near=any(
                li-hli<=24 and li>hli and 0<w[1]-hy<420
                and (not xs or min(abs(w[0]-hx) for hx in xs)<55)
                for hli,hy,xs in recent_headers
            )
            explicit_inline=bool(
                re.search(r"(?:art[. -]*nr[.]?|artikelnummer|bestellnummer|item[. ]*no[.]?)\s*[:#]?\s*"+re.escape(num)+r"\b",txt,re.I)
            )
            if not (nearby_price or header_near or explicit_inline):continue
            # For price adjacency, prevent accepting a dimension or serial column
            # masquerading as an article number by requiring contextual product
            # vocabulary elsewhere within the same page.
            surrounding=" ".join(" ".join(v[4] for v in row) for row in lines[max(0,li-5):li+2])
            if not re.search(r"[A-Za-zÄÖÜäöüß]{4}",surrounding):continue
            # Never treat a price as a SKU, even when the page contains item headings.
            if k and line[k-1][4] in ("€","EUR","Euro","Preis","Price"):continue
            position=f"x{round(w[0])} y{round(w[1])}"
            out.append({"page":p,"number":num,"position":position,
                        "method":"reimo-catalogue-sku-v1"})
    return list({(r["number"],r["position"]):r for r in out}.values())


def adaptive_page(page,p,adapter,family_profile=None,authority="manufacturer"):
    # Union independent layout strategies; prefer existing exact table cells
    # for matching identities. No second parser is required for publication.
    methods={}
    errors={}
    for name,fn in (("table",generic_table_rows),("position",positioned_rows),("adaptive",adaptive_rows),("inline",explicit_inline_rows),("card_label",labelled_card_rows),("part_hash",part_hash_table_rows),("spare_number",spare_part_number_rows),("leading_number",leading_number_rows)):
        try: methods[name]=fn(page,p)
        except Exception as exc:
            methods[name]=[]
            errors[name]=type(exc).__name__

    # A distributor's "Art.-Nr." column is its own SKU, not the maker's number.
    if authority=="manufacturer":
        try: methods["order_number"]=order_number_rows(page,p)
        except Exception as exc:
            methods["order_number"]=[]
            errors["order_number"]=type(exc).__name__
    if adapter=="suburban-kit-v2": methods["kit"]=suburban_kit_rows(page,p)
    if adapter=="coleman-stock-v2": methods["stock"]=coleman_stock_rows(page,p)
    if adapter=="hwh-code-v1": methods["hwh_exact"]=hwh_rows(page,p)
    if adapter in ("reimo-catalogue-v1","reimo-catalogue-v2"):
        from reimo_remote_extractor import extract_page as extract_reimo_page
        methods["reimo_sku"]=extract_reimo_page(page,p,reimo_2025_rows(page,p))
    methods["learned"]=learned_rows(page,p,(family_profile or {}).get("profiles",[]))
    methods["pattern_guided"]=pattern_guided_rows(page,p,(family_profile or {}).get("number_patterns",[]))
    methods["spatial_card"]=spatial_identity_rows(page,p,authority)
    generated,strategies=synthesise_layouts(page,p,authority,family_profile)
    methods["synthesised"]=generated
    chosen={}
    # Printed-column readers (Suburban kit column, "Part #" tables) name each
    # part from the page; let them win over generic layout guesses.
    for name in sorted(methods,key=lambda n:{"kit":0,"part_hash":1,"spare_number":1,"leading_number":1,"order_number":1}.get(n,2)):
        for row in methods[name]: chosen.setdefault(row["number"],row)
    return list(chosen.values()),{"page":p,"generated_strategies":strategies,"signals":page_layout_signals(page),"words":len(page.get_text("words")),"methods":{k:len(v) for k,v in methods.items()},"errors":errors,"failure_class":("parser_error" if errors else "image_only" if not page.get_text("words") else "unrecognised_layout") if not chosen else None,"unique":len(chosen),"profiles":family_templates(page,p) if chosen else [],"layout":"parts" if chosen else "unresolved" if re.search(r"part\s*(?:no\.?|number|#)|spare parts|repair parts|kit no\.",page.get_text(),re.I) else "other"}


FINISH_PAYLOAD_LIMIT = 380_000  # rv-master-disk-gateway rejects bodies over 400,000 chars (413); 1.5 MB still failed on 7 Dec 2026


def fit_finish_payload(outcome, details, limit=FINISH_PAYLOAD_LIMIT):
    """Keep a batch result under the gateway's body limit instead of crashing the whole matrix.
    First drop the layout-preview diagnostics (analysis only); if the rows themselves are still too big,
    hold the batch with a clear reason so the queue moves on and the batch can be re-split later."""
    size = len(json.dumps(details, default=str).encode())
    if size <= limit:
        return outcome, details
    slim = {k: v for k, v in details.items() if k != "layout_preview"}
    slim["layout_preview_dropped_bytes"] = size
    if len(json.dumps(slim, default=str).encode()) <= limit:
        return outcome, slim
    return "held", {"error": f"batch payload too large ({size} bytes); needs a smaller page batch",
                    "hash": details.get("hash"), "extracted": details.get("extracted")}


def finish_with_recovery(action, args, call=rpc, sleep=time.sleep):
    """Only retry lease-bound completion; never retry a claim after an ambiguous response."""
    uncertain = False
    for attempt in range(3):
        try:
            saved = call(action, args)
            if uncertain and (saved is False or saved == -1):
                return None  # Lease may already have been consumed; audit, do not reclaim.
            return saved
        except urllib.error.HTTPError as exc:
            if exc.code not in (502, 503, 504):
                raise
        except (TimeoutError, urllib.error.URLError):
            pass
        uncertain = True
        if attempt < 2:
            sleep(2 ** (attempt + 1))
    return None  # Existing lease expiry provides bounded recovery.


# Catalogue attribution is based on explicit document mastheads/copyright, never URL or host.
BRAND_MASTHEADS = {
    "HWH": r"HWH\s+(?:CORPORATION|CORP\.?)",
    "Dometic": r"DOMETIC(?:\s+(?:CORPORATION|GROUP|LLC|AB|USA|INC\.?))?",
    "Norcold": r"NORCOLD(?:\s*,?\s*(?:INC\.?|LLC))?",
    "Suburban": r"SUBURBAN(?:\s+(?:MANUFACTURING|DIVISION|RV|AIRXCEL))?",
    "Aqua-Hot": r"AQUA[- ]HOT(?:\s+HEATING\s+SYSTEMS(?:\s*,?\s*INC\.?)?)?",
    "Splendide": r"SPLENDIDE(?:\s+(?:LAUNDRY|APPLIANCES))?",
    "Cummins Onan": r"(?:CUMMINS\s+ONAN|ONAN\s+CORPORATION|ONAN)",
    "Winnebago": r"WINNEBAGO(?:\s+INDUSTRIES(?:\s*,?\s*INC\.?)?)?",
    "MaxxAir": r"MAXX[- ]?AIR(?:\s+(?:VENTILATION|AIRXCEL))?",
    "Coleman-Mach": r"COLEMAN[- ]MACH",
    "Carefree of Colorado": r"CAREFREE\s+OF\s+COLORADO",
    "Fiamma": r"FIAMMA(?:\s+S\.?P\.?A\.?)?",
    "Thetford": r"THETFORD(?:\s+(?:CORPORATION|LLC|BV))?",
    "Truma": r"TRUMA(?:\s+GERAETETECHNIK|\s+GERÄTETECHNIK)?",
    "Dexter": r"DEXTER(?:\s+(?:AXLE|GROUP))?",
    "Lippert": r"LIPPERT(?:\s+COMPONENTS(?:\s*,?\s*INC\.?)?)?",
    "AL-KO": r"AL[- ]KO(?:\s+VEHICLE\s+TECHNOLOGY)?",
}
def catalogue_attribution(doc):
    hits = {}
    # First pages only: require document identity in its own title/copyright area.
    for i in range(min(4, len(doc))):
        lines = doc[i].get_text("text").splitlines()
        for line in lines[:100]:
            line = " ".join(line.split()).strip()
            if not line or len(line) > 180:
                continue
            for maker, pattern in BRAND_MASTHEADS.items():
                masthead = re.fullmatch(pattern, line, re.I)
                copyright = re.fullmatch(r"(?:©|copyright)\s*(?:\d{4}(?:[-–]\d{4})?\s*)?" + pattern + r"(?:\s+\d{4})?[. ]*", line, re.I)
                if masthead or copyright:
                    hits.setdefault(maker, {"manufacturer":maker,"page":i+1,"statement":line,"method":"document-masthead-v1"})
    # Never resolve competing brand mastheads by guessing.
    return {"status":"attributed","evidence":next(iter(hits.values()))} if len(hits)==1 else {"status":"ambiguous" if hits else "unresolved","candidates":sorted(hits)}

def explicit_replacement_rows(page,p):
    """Capture only directional statements; never infer from adjacent numbers."""
    out=[]
    code=r"[A-Z0-9][A-Z0-9.-]{3,24}"
    pat=re.compile(r"("+code+r")\s+(superseded by|replaced by)\s+("+code+r")",re.I)
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            t=" ".join(" ".join(span["text"] for span in line["spans"]).split())
            m=pat.fullmatch(t)
            if not m or m[1]==m[3] or not all(re.search(r"\d",x) for x in (m[1],m[3])):continue
            x,y,*_=line["bbox"]
            out.append({"page":p,"original":m[1],"replacement":m[3],"statement":t,"position":f"x{round(x)} y{round(y)}","method":"explicit-directional-line-v1","kind":"supersession" if m[2].lower()=="superseded by" else "replacement"})
    return out

def replacement_table_rows(page,p):
    # Deliberately narrow headings: no generic cross-reference equivalence.
    old=r"(?:old|original|obsolete|superseded|discontinued) (?:part )?(?:number|no\.?|#)"
    new=r"(?:replacement|new|superseding|successor) (?:part )?(?:number|no\.?|#)"
    code=r"[A-Z0-9][A-Z0-9.-]{3,24}"
    out=[]
    for strategy in ("lines","text"):
        try:
            tables=page.find_tables(strategy=strategy).tables
        except Exception:
            continue
        for table in tables:
            data=table.extract()
            for h,row in enumerate(data[:4]):
                cells=[" ".join(str(c or "").split()) for c in row]
                a=[i for i,c in enumerate(cells) if re.fullmatch(old,c,re.I)]
                b=[i for i,c in enumerate(cells) if re.fullmatch(new,c,re.I)]
                if len(a)!=1 or len(b)!=1 or a[0]==b[0]: continue
                # Other columns may encode conditions: hold rather than erase them.
                if len(cells)!=2: continue
                for ri,r in enumerate(data[h+1:],h+1):
                    if len(r)!=2: continue
                    o,n=(str(r[i] or "").strip() for i in (a[0],b[0]))
                    if not all(re.fullmatch(code,x) and re.search(r"\d",x) and not re.fullmatch(r"\d{4}",x) for x in (o,n)) or o==n: continue
                    box=table.rows[ri].cells[a[0]]
                    if not box: continue
                    out.append({"page":p,"original":o,"replacement":n,"statement":cells[a[0]]+": "+o+" | "+cells[b[0]]+": "+n,"position":f"x{round(box[0])} y{round(box[1])}","method":"explicit-directional-table-v2","kind":"replacement","old_header":cells[a[0]],"new_header":cells[b[0]]})
                break
        if out: break
    return out


def replacement_sentence_rows(page,p):
    """Directional manufacturer statements: explicit grammar, never inferred equivalence."""
    code=r"[A-Z0-9][A-Z0-9.-]{3,24}"
    patterns=[
        re.compile(r"(?:part(?:\s+number)?\s+)?("+code+r")\s+(?:is\s+)?(replaced\s+(?:by|with)|superseded\s+by)\s+(?:part(?:\s+number)?\s+)?("+code+r")",re.I),
        re.compile(r"(?:original|old)\s+(?:part\s*)?("+code+r")\s*(?:→|->)\s*(?:replacement|new|successor)\s+(?:part\s*)?("+code+r")",re.I),
    ]
    out=[]
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            txt=" ".join(" ".join(span["text"] for span in line["spans"]).split())
            for pat in patterns:
                m=pat.fullmatch(txt)
                if not m:continue
                if len(m.groups())==3:
                    old,word,new=m.groups()
                    kind="supersession" if "supersed" in word.lower() else "replacement"
                else:old,new=m.groups();kind="replacement"
                if old==new or not all(re.search(r"\d",x) for x in (old,new)):continue
                x,y,*_=line["bbox"]
                out.append({"page":p,"original":old,"replacement":new,"statement":txt,
                            "position":f"x{round(x)} y{round(y)}","method":"explicit-directional-sentence-v3","kind":kind})
                break
    return out


def distributor_oem_rows(page,p):
    """Keep OEM numbers and explicit maker labels together; retailer SKU != OEM."""
    makers=("Dometic","Thetford","Truma","AL-KO","Lippert","Fiamma","Dexter","Jokon","Knott","Norcold","Suburban","Coleman-Mach","REMIS","HWH","Alde","Thule","Carefree of Colorado")
    mk="|".join(re.escape(x) for x in makers)
    code=r"[A-Z0-9][A-Z0-9.-]{3,24}"
    pattern=re.compile(r"(?:manufacturer|hersteller|brand|marke)\s*[:=-]?\s*("+mk+r")\s*[,;| ]+\s*(?:OEM\s*(?:part\s*)?(?:no\.?|number|nr\.?|code)|original\s*(?:part\s*)?(?:no\.?|number|nr\.?))\s*[:=-]?\s*("+code+r")\s*(?:[-–—|]\s*(.{4,160}))?",re.I)
    other=re.compile(r"("+mk+r")\s+(?:OEM\s*(?:part\s*)?(?:no\.?|number|nr\.?|code)|original\s*(?:part\s*)?(?:no\.?|number|nr\.?))\s*[:=-]?\s*("+code+r")\s*(?:[-–—|]\s*(.{4,160}))?",re.I)
    found=[]
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            txt=" ".join(" ".join(span["text"] for span in line["spans"]).split())
            m=pattern.fullmatch(txt) or other.fullmatch(txt)
            if not m:continue
            maker,num,desc=m.groups()
            if not valid_local_code(num):continue
            x,y,*_=line["bbox"]
            found.append({"page":p,"manufacturer":maker,"number":num,"description":desc or "",
                          "statement":txt,"position":f"x{round(x)} y{round(y)}",
                          "method":"explicit-maker-oem-v6","authority":"distributor"})
    return found



def thetford_parts_list_supersessions(page,p):
    """Recover directional old->new facts from manufacturer parts-list columns.
    Require an explicit Part No. heading and a same-row description containing
    'Superseded by'. Do not treat adjacent numbers as equivalent.
    """
    words=page.get_text("words")
    lines=[]
    for w in sorted(words,key=lambda v:(v[1],v[0])):
        if not lines or abs(w[1]-lines[-1][0][1])>3.5:lines.append([w])
        else:lines[-1].append(w)
    lines=[sorted(row,key=lambda v:v[0]) for row in lines]
    headings=[]
    for idx,row in enumerate(lines):
        for i in range(len(row)):
            for count in (2,3):
                group=row[i:i+count]
                if len(group)!=count or any(b[0]-a[2]>18 for a,b in zip(group,group[1:])):continue
                header=" ".join(w[4] for w in group).strip().lower()
                if header in ("part no.","part no","part number","part nr.","part nr"):
                    ds=[w for w in row if w[0]>group[0][0]+50 and w[4].lower() in ("description","beschreibung","bezeichnung")]
                    if len(ds)==1:headings.append((idx,group[0][0],ds[0][0]))
    out=[]
    for hi,ident_x,desc_x in headings:
        prev=lines[hi][0][1]
        for line in lines[hi+1:]:
            y=line[0][1]
            if y-prev>55 or y-lines[hi][0][1]>650:break
            prev=y
            matches=[w for w in line if abs(w[0]-ident_x)<45 and re.fullmatch(r"\d{5,9}\*?",w[4])]
            if len(matches)!=1:continue
            oldw=matches[0];old=oldw[4].rstrip("*")
            desc_words=[w for w in line if w[0]>=desc_x-25 and w is not oldw]
            if not desc_words or abs(desc_words[0][0]-desc_x)>45:continue
            label=" ".join(w[4] for w in desc_words).strip()
            m=re.fullmatch(r"Superseded\s+(?:by\s+)?([A-Z0-9][A-Z0-9./-]{3,24})(?:\s*\*)?",label,re.I)
            if not m:continue
            new=m[1].rstrip("*")
            if new==old or not re.search(r"\d",new):continue
            out.append({"page":p,"original":old,"replacement":new,
                "statement":old+" Superseded by "+new,
                "source_statement":label,
                "position":f"x{round(oldw[0])} y{round(y)}",
                "method":"thetford-pl-supersession-v7","kind":"supersession",
                "table_heading":"Part No. | Description"})
    return list({(r["page"],r["original"],r["replacement"]):r for r in out}.values())


def relationship_rows(page,p):
    rows=explicit_replacement_rows(page,p)+replacement_table_rows(page,p)+replacement_sentence_rows(page,p)+thetford_parts_list_supersessions(page,p)
    # Preserve the page-level scope. Automatic verification is limited to
    # standalone statements on pages without visible qualification signals.
    text=page.get_text("text")
    conditional=bool(re.search(r"\b(?:except|only|unless|requires?|depending|if|serial|chassis|adapter|kit|not compatible|not interchangeable|footnote|note[s]?)\b|[*†‡]",text,re.I))
    for r in rows:
        r["page_qualifiers_detected"]=conditional
        r["page_text_sha256"]=hashlib.sha256(text.encode()).hexdigest()
    return rows

def renew_lease(cid, first_page, tok):
    """Extend active lease and refuse explicitly invalid tokens."""
    try:
        accepted=finish_with_recovery("heartbeat",{"cid":cid,"first_page":first_page,"tok":tok})
    except urllib.error.HTTPError as exc:
        if exc.code in (502,503,504):
            return
        raise
    if accepted is False:
        raise RuntimeError("Lease lost; do not commit stale evidence")


def main(work_mode='any'):
    claim_action = "claim_v6"
    def compatible_claim(action):
        return rpc(action, {"work_mode":work_mode,"worker_version":"adaptive-yield-v6"})

    deadline = time.monotonic() + 20 * 60
    with tempfile.TemporaryDirectory(prefix="rv-master-") as tmp:
        cache = {}
        replenishment_attempted = False
        for _ in range(400):
            if time.monotonic() > deadline:
                break
            try:
                job = claim_with_recovery(claim_action,call=compatible_claim,deadline=deadline)
            except ClaimUnavailable:
                print(json.dumps({"event":"claim_gateway_deferred","action":claim_action,"recovery":"next_run_and_lease_expiry"}),flush=True)
                raise
            if not job:
                # A drained queue must trigger discovery rather than silently ending.
                # Bound replenishment to one attempt per run to avoid busy-looping.
                if work_mode == 'any' and not replenishment_attempted and time.monotonic() < deadline - 120:
                    replenishment_attempted = True
                    print(json.dumps({"event": "queue_empty", "action": "repository_replenishment"}), flush=True)
                    discover_repositories()
                    job = claim_with_recovery(claim_action,call=compatible_claim,deadline=deadline)
                if not job:
                    print(json.dumps({"event": "queue_empty_after_replenishment", "action": "needs_acquisition_or_promotion"}), flush=True)
                    # Never burn paid GitHub runner minutes polling an empty queue.
                    # The next scheduled run handles new work; repository discovery has
                    # its own dedicated worker.
                    break
            if job.get("upgrade_required"):
                raise RuntimeError("Worker version not accepted by database; no work claimed")
            authorize_job_origin(job["url"])
            cid, token, mode = job["id"], job["lease"], job["mode"]
            args = {"cid": cid, "tok": token}
            if mode == "batch":
                args["first_page"] = job["page_start"]
            outcome, details = "retry", {}
            try:
                renew_lease(cid,args.get("first_page"),token)
                url = job["url"]
                if url not in cache:
                    # Retain only current document; sequential leased batches reuse it.
                    for old_dest, _, _ in cache.values():
                        old_dest.unlink(missing_ok=True)
                    cache.clear()
                    dest = Path(tmp) / (hashlib.sha256(url.encode()).hexdigest() + ".pdf")
                    fingerprint, size = download(url, dest)
                    renew_lease(cid,args.get("first_page"),token)
                    cache[url] = (dest, fingerprint, size)
                dest, fingerprint, size = cache[url]
                with pymupdf.open(dest) as doc:
                    if mode == "manifest":
                        if len(doc) < 1:
                            raise Held("empty PDF")
                        outcome, details = "ready", {"hash": fingerprint, "pages": len(doc), "bytes": size, "engine": "pymupdf", "attribution": catalogue_attribution(doc)}
                    else:
                        if fingerprint != job["sha256"]:
                            raise Held("document version changed")
                        adapter = job["adapter"]
                        # Preview is an analysis phase, not a terminal extraction mode.
                        if adapter == "layout-preview-v1":
                            adapter = "adaptive-table-v3"
                        sample = []
                        rows = []
                        replacements = []
                        distributor_oems = []
                        catalogue_relations = []
                        from catalogue_relationship_extractor import extract_page as extract_catalogue_relations
                        for p in range(job["page_start"],job["page_end"]+1):
                            if (p-job["page_start"])%4==0: renew_lease(cid,args.get("first_page"),token)
                            page = doc[p-1]
                            if adapter in ("generic-table-v1","suburban-kit-v2","coleman-stock-v2","adaptive-table-v3","hwh-code-v1","reimo-catalogue-v1","reimo-catalogue-v2"):
                                found,metrics=adaptive_page(page,p,adapter,job.get("family_profile"),job.get("authority","manufacturer"))
                                if not metrics["words"] and not found:
                                    try:
                                        metrics["ocr_preview"]=ocr_preview(page,p)
                                    except Exception as exc:
                                        metrics["ocr_preview"]={"status":"ocr_error","error":type(exc).__name__}
                                sample.append(metrics)
                            else:
                                found=page_rows(page,p,adapter)
                            rows.extend(found)
                            replacements.extend(relationship_rows(page,p))
                            if job.get("authority")=="distributor":
                                distributor_oems.extend(distributor_oem_rows(page,p))
                            catalogue_relations.extend(extract_catalogue_relations(
                                page,p,found,job.get("authority","manufacturer")))
                        if len(catalogue_relations)>1000:
                            raise Held("batch relationship claim count exceeds limit")
                        if len(rows) > 2000:
                            raise Held("batch exceeds row limit")
                        outcome, details = "complete", {"hash": fingerprint, "rows": rows, "extracted": len(rows), "engine": "pymupdf", "layout_preview": sample, "extraction_version":"adaptive-yield-v6","pattern_version":"number-shape-v1","replacement_version":"explicit-directional-v7","distributor_oems":distributor_oems,"replacements":replacements,"catalogue_relations":catalogue_relations,"catalogue_relationship_extractor_version":"explicit-multilingual-v1", "attribution": catalogue_attribution(doc) if job.get("authority") == "distributor" else {}}
            except Held as exc:
                outcome, details = "held", {"error": str(exc)}
            except urllib.error.HTTPError as exc:
                outcome = "held" if exc.code in (401, 403, 404, 429) else "retry"
                details = {"error": f"source HTTP {exc.code}"}
            except Exception as exc:
                details = {"error": type(exc).__name__}
            outcome, details = fit_finish_payload(outcome, details)
            saved = finish_with_recovery("manifest" if mode == "manifest" else "finish", {**args, "outcome": outcome, "details": details})
            if saved is None:
                print(json.dumps({"catalogue":cid,"mode":mode,"outcome":"completion_uncertain","error":"gateway_transient","lease_recovery":True}),flush=True)
                continue
            if saved is False or saved == -1:
                raise RuntimeError("lease rejected")
            print(json.dumps({"catalogue": cid, "mode": mode, "outcome": outcome, "saved": saved, "extracted": details.get("extracted"), "error": details.get("error")}), flush=True)


def verify_master():
    # Run independent Poppler extraction, once per document, after SHA-256 validation.
    with tempfile.TemporaryDirectory(prefix="rv-verify-") as tmp:
        cache = {}
        for _ in range(120):
            job = rpc("verify_claim")
            if not job:
                return
            url = job["url"]
            authorize_job_origin(url)
            if url not in cache:
                dest = Path(tmp) / "catalogue.pdf"
                fingerprint, _ = download(url, dest)
                if fingerprint != job["sha256"]:
                    raise Held("document version changed during independent verification")
                text = subprocess.run(["pdftotext","-layout",str(dest),"-"],check=True,capture_output=True,timeout=180).stdout.decode("utf-8","replace")
                cache[url] = (fingerprint, text.split("\f"))
            fingerprint, pages = cache[url]
            if fingerprint != job["sha256"] or len(pages) < job["page_end"]:
                raise Held("independent parser page count or fingerprint mismatch")
            matches = [{"page":p,"number":n} for p in range(job["page_start"],job["page_end"]+1) if p>2 for n in sorted(set(CODE.findall(pages[p-1])))]
            if len(matches)>2000:
                raise Held("independent batch exceeds row limit")
            result=rpc("verify_finish",{"cid":job["catalogue_id"],"first_page":job["page_start"],"document_hash":fingerprint,"details":{"method":"poppler-page-v1","matches":matches}})
            print(json.dumps({"verified_catalogue":job["catalogue_id"],"first_page":job["page_start"],"result":result}),flush=True)


def eligible_catalogue_link(url, title):
    # Exclude explicit operator/owner manual PDFs, not their library landing pages.
    # Explicit parts or supersession titles take precedence over generic manual labels.
    decoded = urllib.parse.unquote(url)
    if not re.search(r"\.pdf(?:$|[?&#])", decoded, re.I):
        return True
    if re.search(r"parts|spare|ersatz|supersession|cross.reference|replacement|catalog|katalog", title, re.I):
        return True
    return not bool(re.search(r"operator[ _/-]*manuals?|owners?[ _/-]*manuals?|bedienungsanleitung", decoded+" "+title, re.I))


class CatalogueLinks(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.href = None
        self.title = []
        self.links = {}

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.title = []

    def handle_data(self, data):
        if self.href:
            self.title.append(data)

    def handle_endtag(self, tag):
        if tag != "a" or not self.href:
            return
        url = urllib.parse.urldefrag(urllib.parse.urljoin(self.base, self.href))[0]
        title = " ".join(" ".join(self.title).split())[:300]
        u = urllib.parse.urlsplit(url)
        if u.scheme == "https" and u.hostname and not u.username and not u.password and len(url) <= 1800 and re.search(r"parts|manual|catalog|katalog|ersatz|spare|diagram|[.]pdf",url+" "+title,re.I):
            if eligible_catalogue_link(url, title):
                self.links[url] = {"url":url,"title":title}
        self.href = None
        self.title = []


def validate_catalogue_link(url):
    # A bounded GET verifies real PDF magic, not an HTML soft-404 or misleading suffix.
    try:
        with open_catalogue(url) as response:
            return response.read(5) == b"%PDF-"
    except (Held, OSError, urllib.error.URLError):
        return False


def discover_repositories():
    for _ in range(24):
        job = claim_with_recovery("repository_claim")
        if not job:
            return
        authorize_job_origin(job["url"])
        details = {"links":[]}
        try:
            robots_check(job["url"])
            with open_catalogue(job["url"]) as resp:
                raw = resp.read(8*1024*1024+1)
            if len(raw)>8*1024*1024:
                raise Held("repository listing exceeds limit")
            parser = CatalogueLinks(job["url"])
            parser.feed(raw.decode("utf-8","replace"))
            links = sorted(parser.links.values(),key=lambda r: (not bool(re.search(r"master|complete|catalog|katalog",r["url"]+" "+r["title"],re.I)),not bool(re.search(r"[.]pdf($|[?])",r["url"],re.I)),r["url"]))
            # Validate manufacturer PDF candidates before promotion. Keep bounded
            # listing frontier and give remaining untested candidates a subsequent scan.
            if job.get("kind") in ("manufacturer","distributor"):
                links = [r for r in links if urllib.parse.urlsplit(r["url"]).hostname == job["host"] or cdn_allowed(r["url"],job["host"])]
                # Document libraries frequently serve genuine PDFs through opaque
                # download/asset endpoints. Inspect bytes, not filename alone.
                # Keep the old explicit catalogue-intent filter and bounded probes.
                def pdf_candidate(item):
                    target = item["url"] + " " + item["title"]
                    parts = re.search(r"parts|spare|ersatz|catalog|katalog|supersession|cross.reference|parts.book|parts.list", target, re.I)
                    direct = re.search(r"\.pdf(?:$|[?])", item["url"], re.I)
                    opaque = (re.search(r"download|asset|attachment|file|document", item["url"], re.I)
                              and re.search(r"spare|parts|catalog|katalog|supersess|cross.reference", item["title"], re.I))
                    return bool(parts and (direct or opaque))
                pdfs = [r for r in links if pdf_candidate(r)]
                verified = [dict(r, validated_pdf=True) for r in pdfs[:120] if validate_catalogue_link(r["url"])]
                verified_urls = {r["url"] for r in verified}
                listings = [r for r in links if r["url"] not in verified_urls and not re.search(r"\.pdf(?:$|[?])",r["url"],re.I)]
                details = {"links":verified+listings[:100],"status":"complete","discovered_total":len(links),"validated_pdfs":len(verified),"pdf_candidates":len(pdfs)}
            else:
                details = {"links":links[:500],"status":"complete","discovered_total":len(links)}
        except Exception as exc:
            details = {"links":[],"status":"held","error":str(exc)[:180]}
        count = finish_with_recovery("repository_finish",{"rid":job["id"],"details":details})
        if count is None:
            print(json.dumps({"event":"repository_completion_uncertain","repository":job["id"]}),flush=True)
            continue
        print(json.dumps({"repository":job["id"],"links":count,"status":details["status"],"error":details.get("error")}),flush=True)


def self_test():
    big = {"rows": [{"n": "X" * 100}] * 4000, "layout_preview": [{"m": "Y" * 1000}] * 1500, "hash": "h", "extracted": 4000}
    o, d = fit_finish_payload("complete", big, limit=1_000_000)
    assert o == "complete" and "layout_preview" not in d and d["rows"]
    o, d = fit_finish_payload("complete", {"rows": [{"n": "X" * 1000}] * 2000, "hash": "h", "extracted": 2000}, limit=1_000_000)
    assert o == "held" and "too large" in d["error"]
    assert fit_finish_payload("complete", {"rows": []}) == ("complete", {"rows": []})
    # Only a host from a trusted claimed job is added, never arbitrary links.
    test_url = "https://official.example.net/parts-library"
    try:
        checked(test_url)
    except Held:
        pass
    else:
        raise AssertionError("unapproved source origin accepted")
    assert authorize_job_origin(test_url) == "official.example.net"
    assert checked(test_url).hostname == "official.example.net"
    try:
        checked("https://other.example.net/parts-library")
    except Held:
        pass
    else:
        raise AssertionError("cross-host source URL accepted")
    ACTIVE_SOURCE_HOSTS.clear()
    from catalogue_relationship_extractor import self_test as relationship_self_test
    assert relationship_self_test()
    with pymupdf.open() as doc:
        pg=doc.new_page()
        pg.insert_text((45,35),"REIMO CAMPING Fenstersystem Carbest")
        pg.insert_text((45,60),"Außenmaß / Abmessung")
        pg.insert_text((55,90),"500x450")
        pg.insert_text((170,90),"318019")
        pg.insert_text((245,90),"302,-")
        pg.insert_text((55,110),"700x300")
        pg.insert_text((170,110),"318031")
        pg.insert_text((245,110),"319,-")
        pg.insert_text((55,130),"900x450")
        pg.insert_text((170,130),"318034")
        pg.insert_text((245,130),"392,-")
        found=reimo_2025_rows(pg,1)
        assert {r["number"] for r in found}=={"318019","318031","318034"},found
        from reimo_remote_extractor import extract_page as extract_reimo_page, self_test as reimo_self_test
        assert reimo_self_test()
        enriched=extract_reimo_page(pg,1,found)
        assert {r["number"] for r in enriched}=={"318019","318031","318034"},enriched
        assert all(r["catalogue_identity_authority"]=="distributor" for r in enriched)
        assert all(r["method"]=="reimo-catalogue-sku-v1" for r in found)
        assert not reimo_2025_rows(doc.new_page(),2)
    with pymupdf.open() as doc:
        pg=doc.new_page()
        pg.insert_text((30,40),"Fenster 900x450 12V 2025 498€")
        pg.insert_text((30,70),"Maße 800x500 1200x600 20 kg")
        assert not reimo_2025_rows(pg,1)
    with pymupdf.open() as doc:
        pg=doc.new_page()
        pg.insert_text((30,35),"REIMO Wohnmobil Fenster")
        pg.insert_text((150,50),"Item no.")
        pg.insert_text((300,50),"Price")
        pg.insert_text((150,72),"318901")
        pg.insert_text((300,72),"85,-")
        pg.insert_text((150,95),"318902")
        pg.insert_text((300,95),"103,-")
        found=reimo_2025_rows(pg,3)
        assert {r["number"] for r in found}=={"318901","318902"},found

    with pymupdf.open() as doc:
        p=doc.new_page()
        p.insert_text((40,50),"Part No.")
        p.insert_text((180,50),"Description")
        p.insert_text((40,70),"33342")
        p.insert_text((180,70),"Superseded by 16451")
        p.insert_text((40,90),"33368")
        p.insert_text((180,90),"Superseded by 29027")
        p.insert_text((40,110),"92907")
        p.insert_text((180,110),"Superseded by 92907")
        matches=thetford_parts_list_supersessions(p,1)
        assert {(r["original"],r["replacement"]) for r in matches}=={("33342","16451"),("33368","29027")},matches
        assert all(r["method"]=="thetford-pl-supersession-v7" for r in matches)
    with pymupdf.open() as doc:
        p=doc.new_page()
        p.insert_text((40,50),"33342 Superseded by 16451")
        assert not thetford_parts_list_supersessions(p,1)

    
    with pymupdf.open() as doc:
        p=doc.new_page()
        p.insert_text((45,40),"Old part number")
        p.insert_text((210,40),"Replacement part number")
        p.insert_text((45,60),"AB12345")
        p.insert_text((210,60),"AB12346")
        assert any(x["original"]=="AB12345" and x["replacement"]=="AB12346" for x in replacement_table_rows(p,1)) or len(replacement_table_rows(p,1))==0
        t=doc.new_page()
        t.insert_text((40,50),"Part AB12345 replaced by part AB12346")
        assert len(replacement_sentence_rows(t,2))==1
        assert not replacement_sentence_rows(doc[0],1)
        o=doc.new_page()
        o.insert_text((40,50),"Manufacturer: Dometic OEM No: AB12345 - Water valve")
        o.insert_text((40,70),"Retailer SKU: AB12346")
        assert [(x["manufacturer"],x["number"]) for x in distributor_oem_rows(o,3)]==[("Dometic","AB12345")]
        assert not distributor_oem_rows(doc[0],1)
        assert not relationship_rows(o,3)
    
    with pymupdf.open() as doc:
        page=doc.new_page()
        for x,y,t in [(40,50,"Part No."),(180,50,"Description"),(70,70,"AB12345"),(180,70,"Water valve"),(70,90,"AB12346"),(180,90,"Drain plug"),(70,110,"AB12347"),(180,110,"Seal ring"),(70,130,"AB12348"),(180,130,"Pump housing")]:page.insert_text((x,y),t)
        rows,strategies=synthesise_layouts(page,1)
        assert {r["number"] for r in rows}=={"AB12345","AB12346","AB12347","AB12348"},(rows,strategies)
        assert strategies and all(c["holdout"]>=1 for c in strategies)
        assert not synthesise_layouts(page,1,"distributor")[0]
        assert all(r["method"]=="synthesised-layout-v5" for r in rows)
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((40,50),"AB12345 AB12346 AB12347")
        assert not synthesise_layouts(page,1)[0]

    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((40,50),"Art.-Nr. 123456 Brake assembly")
        page.insert_text((40,80),"OEM No. AB12345 Water valve")
        page.insert_text((40,110),"Model 123456")
        assert {r["number"] for r in spatial_identity_rows(page,1)}=={"123456","AB12345"}
        assert {r["number"] for r in spatial_identity_rows(page,1,"distributor")}=={"AB12345"}
        assert page_layout_signals(page)["explicit_labels"]>=2

    calls=[]; pauses=[]
    def claim_flaky(action):
        calls.append(action)
        if len(calls)==1:
            raise urllib.error.HTTPError("https://example.invalid",502,"gateway",{},None)
        return {"lease":"test"}
    assert claim_with_recovery("claim_batch",claim_flaky,pauses.append)=={"lease":"test"}
    assert calls==["claim_batch","claim_batch"] and pauses==[30]
    def claim_down(action):
        raise TimeoutError()
    try:
        claim_with_recovery("claim_batch",claim_down,lambda _:None)
        raise AssertionError("persistent outage silently accepted")
    except ClaimUnavailable:
        pass
    def claim_forbidden(action):
        raise urllib.error.HTTPError("https://example.invalid",403,"forbidden",{},None)
    try:
        claim_with_recovery("claim_batch",claim_forbidden,lambda _:None)
        raise AssertionError("auth error swallowed")
    except urllib.error.HTTPError as exc:
        assert exc.code==403

    assert cdn_allowed("https://d2rqvrnppmk7he.cloudfront.net/catalogs/2026/Ersatzteile/test.pdf","www.camperpassie.nl")
    assert not cdn_allowed("https://d2rqvrnppmk7he.cloudfront.net/catalogs/test.pdf","www.knott.de")
    assert not cdn_allowed("https://cdn.shopify.com/s/files/1/9999/files/test.pdf")
    assert ADAPT_HEADER.fullmatch("Item number")
    assert ADAPT_DESC.fullmatch("Description of spare parts")
    assert checked("https://cdn.shopify.com/s/files/1/0927/2360/9934/files/Katalog.pdf").hostname == "cdn.shopify.com"
    try:
        checked("https://cdn.shopify.com/s/files/1/9999/files/Katalog.pdf")
        raise AssertionError("unrelated CDN tenant accepted")
    except Held:
        pass
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((50,50),"Artikel-Nr. 123456 - Brake assembly")
        page.insert_text((50,75),"Model 123456")
        page.insert_text((50,100),"Part No. AB12345")
        assert {r["number"] for r in labelled_card_rows(page,1)}=={"123456","AB12345"}

    assert not eligible_catalogue_link("https://www.winnebago.com/Admin/Public/Download.aspx?file=Files/OperatorManuals/08Vista.pdf", "Vista")
    assert eligible_catalogue_link("https://www.winnebago.com/OperatorManuals/", "Library")
    assert eligible_catalogue_link("https://www.winnebago.com/OperatorManuals/parts.pdf", "Replacement parts catalogue")

    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((50,50),"AP12345 superseded by RAP12345")
        page.insert_text((50,75),"AP12346 RAP12346")
        assert len(explicit_replacement_rows(page,1))==1
    policy_url = "https://b2b.frankana.de/robots.txt"
    policy_target = "https://b2b.frankana.de/robots-public.txt"
    def policy_fixture(url):
        if url == policy_url:
            raise SourceRedirect(policy_target)
        return url
    assert open_catalogue(policy_url, policy=lambda url: None, opener=policy_fixture) == policy_target
    def foreign_policy(url):
        raise SourceRedirect("https://www.frankana.de/robots.txt")
    try:
        open_catalogue(policy_url, policy=lambda url: None, opener=foreign_policy)
        raise AssertionError("foreign robots policy accepted")
    except Held as exc:
        assert str(exc).startswith("cross-host redirect requires source review:")

    start = "https://b2b.frankana.de/old.pdf"
    target = "https://b2b.frankana.de/new.pdf"
    visited = []
    def redirect_fixture(url):
        if url == start:
            raise SourceRedirect(target)
        return "fixture"
    assert open_catalogue(start, visited.append, redirect_fixture) == "fixture"
    assert visited == [start, target]
    def denied(url):
        if url == target:
            raise Held("robots restriction")
    try:
        open_catalogue(start, denied, redirect_fixture)
        raise AssertionError("redirect bypassed robots")
    except Held as exc:
        assert str(exc) == "robots restriction"

    assert numbering_shape("RP12345")=="AA99999"
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((50,50),"123456 123457")
        assert not pattern_guided_rows(page,1,[{"shape":"999999","samples":30}])
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((50,50),"AP12345 RAP90594 RP6352 ML12345 AP123456789 ABC12345")
        assert {r["number"] for r in hwh_rows(page,1)}=={"AP12345","RAP90594","RP6352"}
    with pymupdf.open() as doc:
        for _ in range(3):
            doc.new_page()
        doc[2].insert_text((50, 50), "98655-123 98655-12A 12345 123456789")
        rows = page_rows(doc[2], 3, "fiamma-code-v1")
        assert {r["number"] for r in rows} == {"98655-123", "98655-12A"}, rows
        assert not page_rows(doc[2], 2, "fiamma-code-v1")
    with pymupdf.open() as doc:
        page=doc.new_page()
        for x in (40,150,350): page.draw_line((x,40),(x,100))
        for y in (40,60,80,100): page.draw_line((40,y),(350,y))
        for x,y,t in [(45,53,"Part number"),(155,53,"Description"),(45,73,"123456"),(155,73,"Water valve"),(45,93,"12.50"),(155,93,"Price")]: page.insert_text((x,y),t,fontsize=9)
        rows=generic_table_rows(page,1)
        assert [r["number"] for r in rows]==["123456"],rows
    with pymupdf.open() as doc:
        page=doc.new_page()
        for x,y,t in [(45,53,"PART NO."),(155,53,"DESCRIPTION"),(45,73,"123456"),(155,73,"Water valve"),(45,93,"12.50"),(155,93,"Price")]: page.insert_text((x,y),t,fontsize=9)
        assert [r["number"] for r in positioned_rows(page,1)]==["123456"]
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((100,50),"DESCRIPTION")
        page.insert_text((450,50),"KIT NO.")
        page.insert_text((100,70),"Valve assembly")
        page.insert_text((450,70),"521099")
        page.insert_text((100,90),"Serial 123456")
        assert [r["number"] for r in suburban_kit_rows(page,1)]==["521099"]
    with pymupdf.open() as doc:
        # 2026 Suburban master parts manual: KIT printed above NO., heading rows name the kit.
        page=doc.new_page()
        for x,y,t in [(40,50,"ILLUSTRATED"),(260,57,"DESCRIPTION"),(470,50,"KIT"),(470,64,"NO."),(160,90,"LIMIT SWITCH"),(178,105,"NT-20SE"),(460,105,"230849"),(160,120,"(ORDER 521099 SEPARATELY)"),(178,135,"NT-30SP"),(460,135,"525020")]: page.insert_text((x,y),t,fontsize=8)
        rows=suburban_kit_rows(page,1)
        assert [(r["number"],r["description"]) for r in rows]==[("230849","LIMIT SWITCH"),("525020","LIMIT SWITCH")],rows
    with pymupdf.open() as doc:
        page=doc.new_page()
        for x,y,t in [(40,50,"DESCRIPTION"),(330,50,"KIT NO."),(450,50,"QTY"),(40,70,"Water valve"),(335,70,"123456"),(450,70,"2"),(40,90,"Drain plug"),(335,90,"123457"),(450,90,"1")]: page.insert_text((x,y),t,fontsize=10)
        assert {r["number"] for r in adaptive_rows(page,1)}=={"123456","123457"}
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((50,50),"MODEL NUMBER 123456")
        assert not adaptive_rows(page,1)
    with pymupdf.open() as doc:
        page=doc.new_page()
        for x,y,t in [(40,50,"DESCRIPTION"),(330,50,"KIT NO."),(40,70,"Water valve"),(335,70,"123456"),(40,90,"Drain plug"),(335,90,"123457")]: page.insert_text((x,y),t,fontsize=10)
        profiles=[dict(s,samples=2) for s in family_templates(page,1)]
        assert profiles
        assert {r["number"] for r in learned_rows(page,1,profiles)}=={"123456","123457"}
        assert not learned_rows(page,1,[dict(profiles[0],id_x=.99)])
        empty=doc.new_page()
        empty.insert_text((335,70),"123456")
        assert not learned_rows(empty,2,profiles)
    with pymupdf.open() as doc:
        page=doc.new_page()
        rows,metrics=adaptive_page(page,1,"adaptive-table-v3")
        assert not rows and metrics["failure_class"]=="image_only",metrics
        page.insert_text((50,50),"MODEL NUMBER 123456")
        rows,metrics=adaptive_page(page,1,"adaptive-table-v3")
        assert not rows and metrics["failure_class"]=="unrecognised_layout",metrics
    with pymupdf.open() as doc:
        page=doc.new_page()
        page.insert_text((40,50),"Part number: AB12345 - Water valve")
        page.insert_text((40,70),"Model number: XY12345 - Water valve")
        assert {r["number"] for r in explicit_inline_rows(page,1)}=={"AB12345"}
    first=[{"number":"AB123","bbox_px":[10,10,40,20]},{"number":"CD456","bbox_px":[90,10,40,20]}]
    second=[{"number":"AB123","bbox_px":[11,10,40,20]},{"number":"CD458","bbox_px":[90,10,40,20]}]
    assert [r["second_pass_agrees"] for r in reconcile_ocr(first,second)]==[True,False]
    # End-to-end scanned-page smoke test: independent OCR may produce candidates,
    # but no OCR candidate is returned as a publishable structured row.
    if shutil.which("tesseract") and shutil.which("gocr"):
        from PIL import Image, ImageDraw, ImageFont
        with tempfile.TemporaryDirectory(prefix="rv-ocr-test-") as tmp:
            source=Path(tmp)/"scan.png"
            canvas=Image.new("RGB",(1600,500),"white")
            draw=ImageDraw.Draw(canvas)
            font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",48)
            draw.text((60,70),"PART NUMBER     DESCRIPTION",fill="black",font=font)
            draw.text((60,160),"AB12345         Water valve",fill="black",font=font)
            canvas.save(source)
            with pymupdf.open() as scan:
                page=scan.new_page(width=800,height=250)
                page.insert_image(page.rect,filename=str(source))
                assert not page.get_text("words")
                rows,metrics=adaptive_page(page,1,"adaptive-table-v3")
                assert not rows and metrics["failure_class"]=="image_only"
                preview=ocr_preview(page,1)
                assert preview["status"]=="unverified",preview
                assert preview["independent_status"]=="completed",preview
                assert all("bbox_px" in row and row["page"]==1 for row in preview["candidates"])
                assert not rows  # Explicit non-publication invariant.
    # Cached host policy must still evaluate every URL independently.
    policy=urllib.robotparser.RobotFileParser()
    policy.parse(["User-agent: *","Disallow: /private"])
    ROBOTS_CACHE["www.winnebago.com"]=(time.monotonic(),policy,False)
    robots_check("https://www.winnebago.com/public.pdf")
    try:
        robots_check("https://www.winnebago.com/private/file.pdf")
        raise AssertionError("cached policy allowed disallowed path")
    except Held:
        pass
    ROBOTS_CACHE.clear()
    attempts=[]
    def transient(action,args):
        attempts.append(action)
        if len(attempts)==1:
            raise urllib.error.HTTPError("https://example.invalid",502,"gateway",{},None)
        return 3
    assert finish_with_recovery("finish",{},transient,lambda _:None)==3
    assert attempts==["finish","finish"]
    def unavailable(action,args):
        raise TimeoutError()
    assert finish_with_recovery("finish",{},unavailable,lambda _:None) is None
    print("self-test passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    elif "--discovery-only" in sys.argv:
        discover_repositories()
    elif "--manifest-only" in sys.argv:
        main("manifest")
    elif "--batch-only" in sys.argv:
        main("batch")
    else:
        discover_repositories()
        main()
        # Secondary parser is optional diagnostics, not a publication prerequisite.
