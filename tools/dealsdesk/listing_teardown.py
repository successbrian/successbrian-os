#!/usr/bin/env python3
"""
listing_teardown — DealsDesk piece-by-piece listing teardown.

Brian's order (2026-10-31): "my dealsdesk needs to pull apart
craigslist and other listings and be able to see everything by
piece to evaluate value."

This is the Deal Check method as DealsDesk machinery, and the
listing class of the SuccessBrian OS reverse-engineering skill:
a listing is taken apart on evidence — every piece the listing
names, identified, valued from the desk's own price evidence,
and everything the listing does NOT say is named as an unknown
instead of being silently assumed.

WHAT IT DOES
  ingest   — fetch a listing (Craigslist or generic page) or
             take pasted text; store it as a teardown.
  decompose— deterministic extraction of components (CPU, GPU,
             RAM, storage, board, PSU, case, cooler, monitor,
             peripherals, whole-system units) with the listing's
             own words kept as the evidence for each piece.
  value    — each piece priced ONLY from desk evidence, in
             order: successbrian_os.price_intel (fresh, dated)
             -> dealsdesk.price_reference (market averages with
             sample counts) -> dealsdesk.market_prices (latest
             observed). A piece with no evidence stays UNVALUED;
             the teardown never invents a price.
  verdict  — in words: how much of the ask the valued pieces
             account for, which pieces are unvalued, which
             expected pieces are not stated at all, red-flag
             phrases found in the text, and — when a build plan
             or cap is linked — how the listing sits against
             the plan Brian made and the budget on record.

BOUNDARIES (Brian's standing law, kept)
  - The desk tears apart listings it is handed (by Brian, or by
    a dispatched planning-session hunt). This module does NOT
    crawl, does NOT shop on a timer, and marks NOTHING
    'recommended' — it advises from evidence; Brian decides.
  - Values are market references (labeled source-stated),
    never measurements of the specific item's condition.
  - Prices carry their source and date everywhere they print.

Storage: successbrian_os.listing_teardowns +
         successbrian_os.listing_teardown_items (ecosystem_central).

CLI:
    python3 listing_teardown.py --init
    python3 listing_teardown.py --ingest-url <url> [--build N]
                                [--cap 500]
    python3 listing_teardown.py --ingest-text "<title>" \\
        --body "<listing text>" --ask 450 [--platform craigslist]
    python3 listing_teardown.py --show <teardown_id>
    python3 listing_teardown.py --selftest
"""

import html as html_mod
import re
import sys
import urllib.request

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, "/home/successbrian/successbrian-os/tools/"
                   "ecosystem_intel")
from intel import pg_exec, pg_query, lit  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/126 Safari/537.36"}

# ---------------------------------------------------------------- fetch/parse

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def strip_tags(fragment):
    text = re.sub(r"<script.*?</script>", " ", fragment,
                  flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_mod.unescape(text)
    return re.sub(r"[ \t]+", " ", text).strip()


def parse_craigslist(page):
    title = ""
    m = re.search(r'<span[^>]*id="titletextonly"[^>]*>(.*?)</span>',
                  page, re.S)
    if m:
        title = strip_tags(m.group(1))
    if not title:
        m = re.search(r"<title>(.*?)</title>", page, re.S | re.I)
        title = strip_tags(m.group(1)) if m else ""
    price = None
    m = re.search(r'<span[^>]*class="price"[^>]*>\s*\$?([\d,]+)',
                  page)
    if m:
        price = float(m.group(1).replace(",", ""))
    body = ""
    m = re.search(r'<section[^>]*id="postingbody"[^>]*>(.*?)'
                  r"</section>", page, re.S)
    if m:
        body = strip_tags(m.group(1))
        body = re.sub(r"QR Code Link to This Post.*$", "", body,
                      flags=re.S).strip()
    images = len(re.findall(r'class="slide', page)) or \
        len(re.findall(r'<img[^>]+src="https://images\.craigslist',
                       page))
    location = ""
    m = re.search(r'<div[^>]*class="mapaddress"[^>]*>(.*?)</div>',
                  page, re.S)
    if m:
        location = strip_tags(m.group(1))
    return {"title": title, "price": price, "body": body,
            "images": images, "location": location}


def parse_generic(page):
    m = re.search(r"<title>(.*?)</title>", page, re.S | re.I)
    title = strip_tags(m.group(1)) if m else ""
    text = strip_tags(page)
    price = None
    m = re.search(r"\$\s?([\d,]{2,})", text)
    if m:
        price = float(m.group(1).replace(",", ""))
    return {"title": title, "price": price, "body": text[:8000],
            "images": 0, "location": ""}

# ---------------------------------------------------------------- decompose

PIECE_PATTERNS = [
    ("cpu", re.compile(
        r"(Ryzen\s?\d\s?\d{4}[A-Z]*|Ryzen\s?\d{4}[A-Z]*|"
        r"Core\s?i\d[-\s]?\d{4,5}[A-Z]*|Xeon\s?[A-Z]?-?\d{3,4}\s?"
        r"v?\d?|EPYC\s?\d{4}[A-Z]*|Threadripper\s?\w+|"
        r"Ryzen\s?Threadripper\s?\w+)", re.I)),
    ("gpu", re.compile(
        r"(RTX\s?\d{4}(\s?Ti|\s?SUPER)?|GTX\s?\d{4}(\s?Ti)?|"
        r"RX\s?\d{4}\s?XT|Radeon\s?[A-Za-z0-9 ]{2,18}|"
        r"Tesla\s?[A-Z]\d{2,3}|V100|P40|P100|M40|A100|H100|"
        r"Quadro\s?\w+|Arc\s?A\d{3})", re.I)),
    ("motherboard", re.compile(
        r"(MZ32-AR0|Supermicro\s?[A-Z0-9-]{4,}|H11\w*|H12\w*|"
        r"X570|X670E?|B550|B450|A520|B650|Z690|Z790|B660|Z590|"
        r"C612|C621|C246|X399|X299)", re.I)),
    ("psu", re.compile(
        r"(\d{3,4})\s?W(?:att)?[^.]{0,40}?(?:PSU|power supply)|"
        r"(?:PSU|power supply)[^.]{0,30}?(\d{3,4})\s?W", re.I)),
]

RAM_RE = re.compile(
    r"(\d{1,4})\s?GB[^.]{0,30}?(DDR[345]|ECC|RDIMM|UDIMM|"
    r"registered)|(\d)\s?x\s?(\d{1,3})\s?GB[^.]{0,20}?(DDR[345])",
    re.I)
STORAGE_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s?(TB|GB)[^.]{0,16}?(NVMe|SSD|HDD|"
    r"M\.2|SATA|PCIe)|(\d+(?:\.\d+)?)\s?(TB|GB)\s+(Samsung|"
    r"WD|Western Digital|Seagate|Crucial|Sabrent|Kingston|"
    r"SK hynix)[^.]{0,24}", re.I)
SYSTEM_RE = re.compile(
    r"(Dell\s?(PowerEdge\s?)?R\d{3}[a-z]?|PowerEdge\s?R\d{3}|"
    r"HP\s?DL\d{3}\s?Gen\d{1,2}|DL380\s?Gen\d{1,2}|"
    r"ProLiant\s?\w+\s?Gen\d{1,2}|ThinkServer\s?\w+|"
    r"Mac\s?(mini|Pro|Studio)[^.]{0,20})", re.I)
MONITOR_RE = re.compile(
    r"(\d{2}(?:\.\d)?)\s?(?:inch|[\"″])[^.]{0,30}?(monitor|Hz|"
    r"display|screen)", re.I)

RED_FLAGS = ["for parts", "untested", "as-is", "as is", "no returns",
             "bios password", "password locked", "icloud",
             "does not power", "not working", "for repair",
             "cracked", "missing parts", "no hard drive",
             "no ram", "untested", "sold as seen"]
EXPECTED_PC = ["cpu", "ram", "storage", "motherboard", "psu"]


def _norm(text):
    return re.sub(r"\s+", " ", text).strip(" .,-")


def decompose(title, body):
    """Return (pieces, flags). Each piece: kind, as_listed,
    identified_as, label, notes."""
    text = f"{title}. {body}"
    pieces, seen = [], set()

    def add(kind, evidence, identified, label="source-stated",
            notes=""):
        key = (kind, identified.lower())
        if key in seen:
            return
        seen.add(key)
        pieces.append({"kind": kind, "as_listed": _norm(evidence),
                       "identified_as": _norm(identified),
                       "label": label, "notes": notes})

    for kind, pattern in PIECE_PATTERNS:
        if kind == "psu":
            continue
        for m in pattern.finditer(text):
            add(kind, m.group(0),
                m.group(1) if m.lastindex else m.group(0))
    for m in PIECE_PATTERNS[3][1].finditer(text):
        watts = m.group(1) or m.group(2)
        if watts:
            add("psu", m.group(0), f"{watts}W PSU")
    for m in RAM_RE.finditer(text):
        if m.group(1):
            add("ram", m.group(0),
                f"{m.group(1)}GB {m.group(2).upper()}")
        else:
            total = int(m.group(3)) * int(m.group(4))
            add("ram", m.group(0),
                f"{total}GB {m.group(5).upper()} "
                f"({m.group(3)}x{m.group(4)}GB)")
    for m in STORAGE_RE.finditer(text):
        add("storage", m.group(0), _norm(m.group(0)))
    for m in SYSTEM_RE.finditer(text):
        add("system", m.group(0), m.group(0),
            notes="Complete named system — valued as a whole "
                  "unit as well as by any named add-on pieces.")
    for m in MONITOR_RE.finditer(text):
        add("monitor", m.group(0), _norm(m.group(0)))
    low = text.lower()
    flags = sorted({f for f in RED_FLAGS if f in low})
    # Whole-PC context: a case/tower offer or several core pieces
    # means the unstated expected pieces become named unknowns.
    kinds = {p["kind"] for p in pieces}
    pc_context = len(kinds & {"cpu", "motherboard", "ram"}) >= 2 \
        or "pc" in low or "computer" in low or "tower" in low \
        or "gaming" in low
    if pc_context:
        for kind in EXPECTED_PC:
            if kind not in kinds:
                pieces.append({
                    "kind": kind, "as_listed": "",
                    "identified_as": f"{kind} — NOT STATED",
                    "label": "unknown",
                    "notes": "Expected in a PC/system listing but "
                             "never mentioned. Ask the seller "
                             "before valuing the whole."})
    return pieces, flags

# ---------------------------------------------------------------- valuation

def value_key(piece):
    name = piece["identified_as"]
    if piece["kind"] == "gpu":
        m = re.search(r"(RTX|GTX)\s?(\d{4})", name, re.I)
        if m:
            return f"{m.group(1).upper()} {m.group(2)}"
        return name.split(" — ")[0]
    if piece["kind"] == "ram":
        return name
    if piece["kind"] == "cpu":
        return name
    return name.split(" — ")[0]


def lookup_value(piece, _retry=False):
    """Desk evidence only. Returns (amount, source, date) or
    (None, None, None)."""
    key = value_key(piece)
    if not key or "NOT STATED" in key:
        return None, None, None
    like = lit("%" + key.replace("%", "") + "%")
    rows = pg_query(
        "SELECT amount, source_label, checked_on::text FROM "
        "successbrian_os.price_intel WHERE valid_until >= "
        f"CURRENT_DATE AND item ILIKE {like} ORDER BY "
        "checked_on DESC LIMIT 1")
    if rows:
        return float(rows[0][0]), f"price_intel: {rows[0][1]}", \
            rows[0][2]
    rows = pg_query(
        "SELECT avg_price, source, fetched_at::text, min_price, "
        "max_price, sample_count FROM dealsdesk.price_reference "
        f"WHERE component_name ILIKE {like} ORDER BY "
        "sample_count DESC NULLS LAST LIMIT 1")
    if rows:
        r = rows[0]
        return float(r[0]), (f"price_reference: {r[1]} avg of "
                             f"{r[5]} (range {r[3]}-{r[4]})"), r[2]
    rows = pg_query(
        "SELECT price, source, observed_at::text FROM "
        "dealsdesk.market_prices WHERE component_key ILIKE "
        f"{like} ORDER BY observed_at DESC LIMIT 1")
    if rows:
        return float(rows[0][0]), \
            f"market_prices: {rows[0][1]}", rows[0][2]
    # one broader retry on the distinctive token alone
    if not _retry:
        token = re.search(r"[A-Za-z]{2,}\d{3,4}|\d{3,4}", key)
        if token and len(token.group(0)) >= 4 and \
                token.group(0).lower() != key.lower():
            return lookup_value({**piece, "identified_as":
                                 token.group(0)}, _retry=True)
    return None, None, None

# ---------------------------------------------------------------- store/report

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.listing_teardowns (
  id serial PRIMARY KEY,
  created_at timestamptz NOT NULL DEFAULT now(),
  platform text NOT NULL,
  source_url text,
  title text,
  ask_price numeric,
  location text,
  body_text text,
  image_count int,
  build_id int,
  need_id int,
  cap numeric,
  accounted_value numeric,
  coverage_pct numeric,
  verdict text,
  status text NOT NULL DEFAULT 'torn_down'
);
CREATE TABLE IF NOT EXISTS successbrian_os.listing_teardown_items (
  id serial PRIMARY KEY,
  teardown_id int NOT NULL REFERENCES
    successbrian_os.listing_teardowns(id),
  piece_no int NOT NULL,
  kind text NOT NULL,
  as_listed text,
  identified_as text,
  label text NOT NULL,
  value_amount numeric,
  value_source text,
  value_checked_on date,
  notes text
);
"""


def store_teardown(meta, pieces, flags, build_id=None,
                   cap=None, need_id=None):
    accounted = sum(p["value_amount"] for p in pieces
                    if p.get("value_amount"))
    ask = meta.get("price")
    coverage = round(100.0 * accounted / ask, 1) \
        if ask and accounted else 0.0
    unvalued = [p["identified_as"] for p in pieces
                if not p.get("value_amount")
                and p["label"] != "unknown"]
    unknowns = [p["identified_as"] for p in pieces
                if p["label"] == "unknown"]
    lines = []
    if ask:
        lines.append(
            f"Valued pieces account for ${accounted:,.0f} of "
            f"the ${ask:,.0f} ask ({coverage}%).")
    if unvalued:
        lines.append("No desk price evidence for: " +
                     "; ".join(unvalued) + " — those pieces are "
                     "carried at $0 in the accounted total, not "
                     "assumed worthless.")
    if unknowns:
        lines.append("Not stated in the listing: " +
                     "; ".join(unknowns) + ".")
    if flags:
        lines.append("Red-flag phrases in the listing text: " +
                     ", ".join(flags) + ".")
    if cap:
        lines.append(
            f"Budget on record for this hunt: ${cap:,.0f} — the "
            f"ask is {'within' if ask and ask <= cap else 'OVER'}"
            " that cap." if ask else "")
    lines.append("Teardown advises from evidence; the buy "
                 "decision stays with Brian.")
    verdict = " ".join(x for x in lines if x)
    tid = pg_query(
        "INSERT INTO successbrian_os.listing_teardowns (platform, "
        "source_url, title, ask_price, location, body_text, "
        "image_count, build_id, need_id, cap, accounted_value, "
        "coverage_pct, verdict) VALUES ("
        f"{lit(meta.get('platform', 'other'))}, "
        f"{lit(meta.get('url'))}, {lit(meta.get('title'))}, "
        f"{ask if ask else 'NULL'}, {lit(meta.get('location'))}, "
        f"{lit(meta.get('body'))}, {meta.get('images') or 0}, "
        f"{build_id or 'NULL'}, {need_id or 'NULL'}, "
        f"{cap or 'NULL'}, {accounted or 'NULL'}, {coverage}, "
        f"{lit(verdict)}) RETURNING id")[0][0]
    for i, p in enumerate(pieces, 1):
        pg_exec(
            "INSERT INTO successbrian_os.listing_teardown_items "
            "(teardown_id, piece_no, kind, as_listed, "
            "identified_as, label, value_amount, value_source, "
            "value_checked_on, notes) VALUES ("
            f"{tid}, {i}, {lit(p['kind'])}, "
            f"{lit(p['as_listed'])}, {lit(p['identified_as'])}, "
            f"{lit(p['label'])}, "
            f"{p.get('value_amount') or 'NULL'}, "
            f"{lit(p.get('value_source'))}, "
            f"{lit(p.get('value_checked_on'))}, "
            f"{lit(p['notes'])})")
    return tid, verdict


def run_teardown(meta, build_id=None, cap=None, need_id=None):
    pieces, flags = decompose(meta.get("title", ""),
                              meta.get("body", ""))
    for p in pieces:
        amount, source, when = lookup_value(p)
        if amount:
            p["value_amount"] = amount
            p["value_source"] = source
            p["value_checked_on"] = when
    return store_teardown(meta, pieces, flags, build_id, cap,
                          need_id)


def show(tid):
    rows = pg_query(
        "SELECT platform, source_url, title, ask_price, "
        "location, accounted_value, coverage_pct, verdict FROM "
        f"successbrian_os.listing_teardowns WHERE id={int(tid)}")
    if not rows:
        print("no such teardown")
        return
    plat, url, title, ask, loc, acc, cov, verdict = rows[0]
    ask = float(ask) if ask is not None else None
    acc = float(acc) if acc is not None else 0.0
    cov = float(cov) if cov is not None else 0.0
    print(f"# Teardown {tid} — {title}")
    print(f"platform: {plat} · ask: ${ask} · location: {loc}")
    if url:
        print(f"url: {url}")
    print("\n## Pieces")
    for r in pg_query(
            "SELECT piece_no, kind, as_listed, identified_as, "
            "label, value_amount, value_source FROM "
            "successbrian_os.listing_teardown_items WHERE "
            f"teardown_id={int(tid)} ORDER BY piece_no"):
        r = (list(r) + [None] * 7)[:7]  # trailing NULL fields on
        # the final text row can be eaten upstream — pad first
        amt = float(r[5]) if r[5] not in (None, "") else None
        val = f"${amt:,.0f} ({r[6]})" if amt else "unvalued"
        print(f"{r[0]}. [{r[1]}] {r[3]} — as listed: "
              f"\"{r[2]}\" · {r[4]} · {val}")
    print(f"\nAccounted: ${acc} of ${ask} ({cov}%)")
    print(f"Verdict: {verdict}")


def selftest():
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    meta = {
        "title": "Gaming PC - Ryzen 7 5800X, RTX 4070, 32GB DDR4",
        "body": "Selling my gaming tower. Ryzen 7 5800X, RTX "
                "4070, 32GB DDR4 RAM, 1TB NVMe SSD, B550 "
                "motherboard, Corsair case. Runs great. "
                "Asking $850, cash only.",
        "price": 850.0, "platform": "test", "images": 4,
        "location": "Minneapolis", "url": None}
    pieces, flags = decompose(meta["title"], meta["body"])
    kinds = {p["kind"] for p in pieces}
    ck("CPU extracted", "cpu" in kinds)
    ck("GPU extracted", "gpu" in kinds)
    ck("RAM extracted with size+gen",
       any(p["kind"] == "ram" and "32GB" in p["identified_as"]
           and "DDR4" in p["identified_as"] for p in pieces))
    ck("storage extracted", "storage" in kinds)
    ck("motherboard extracted", "motherboard" in kinds)
    ck("unstated PSU named as unknown",
       any(p["kind"] == "psu" and p["label"] == "unknown"
           for p in pieces))
    ck("evidence kept in the listing's own words",
       all(p["as_listed"] or p["label"] == "unknown"
           for p in pieces))
    bad, badflags = decompose(
        "Broken laptop for parts",
        "Does not power on, cracked screen, untested, as-is.")
    ck("red flags caught", "for parts" in badflags and
       "does not power" in badflags)
    failed = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {n}")
    print(f"selftest: {len(checks) - len(failed)}/{len(checks)}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--ingest-url", default=None)
    ap.add_argument("--ingest-text", default=None)
    ap.add_argument("--body", default="")
    ap.add_argument("--ask", type=float, default=None)
    ap.add_argument("--platform", default="other")
    ap.add_argument("--build", type=int, default=None)
    ap.add_argument("--need", type=int, default=None)
    ap.add_argument("--cap", type=float, default=None)
    ap.add_argument("--show", type=int, default=None)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.init:
        pg_exec(DDL)
        print("teardown tables ready")
    elif a.ingest_url:
        page = fetch(a.ingest_url)
        if "craigslist" in a.ingest_url:
            meta = parse_craigslist(page)
            meta["platform"] = "craigslist"
        else:
            meta = parse_generic(page)
            meta["platform"] = a.platform
        meta["url"] = a.ingest_url
        if a.ask:
            meta["price"] = a.ask
        tid, verdict = run_teardown(meta, a.build, a.cap, a.need)
        print(f"teardown {tid} stored")
        show(tid)
    elif a.ingest_text:
        meta = {"title": a.ingest_text, "body": a.body,
                "price": a.ask, "platform": a.platform,
                "images": 0, "location": "", "url": None}
        tid, verdict = run_teardown(meta, a.build, a.cap, a.need)
        print(f"teardown {tid} stored")
        show(tid)
    elif a.show:
        show(a.show)
    elif a.selftest:
        selftest()
    else:
        ap.print_help()
