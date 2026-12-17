#!/usr/bin/env python3
"""GPU price fetcher, all 19 price_watch_components — Brian 2026-12-17.

Exact-variant title filters per card. Source: eBay Browse fixed-price
listings = ASKING, labeled asking, never mixed with sold (sold needs
Marketplace Insights access not held). Delivered = item+shipping known.
Median recorded via price_watch.py. Cadence per component from DB status;
--all forces every card. Change detection lives in price_watch.

Direct sources (investigated 2026-12-17): new cards (Arc Pro B50/B60/B65/
B70, R9700, 4060 Ti 16) sell direct via Newegg/B&H/CDW/Amazon/Best Buy
Marketplace; Intel sells no Arc Pro reference card direct (AIB partners
ASRock/Sparkle/GUNNIR only). Datacenter cards (V100/A100/P40/M40/P100,
MI25/50/60/100) are decommissioned: refurbishers (IT Creations,
ServerMonkey, TechMikeNY) quote or price far above marketplace; no
measurable direct median exists, marketplace asking is the source.
Direct listings found are recorded in detail.direct_sources per model;
a direct price is only recorded as its own observed row when verified
fresh within cadence (see DIRECT_OBSERVED, dated).
Cron: daily 04:40 America/Chicago; due cards only (V100 daily).
"""
import base64, json, os, re, statistics, subprocess, sys, urllib.request
from urllib.parse import quote

ENV_PATH = os.path.expanduser("~/successbrian-os/.env")
def load_env():
    if os.path.exists(ENV_PATH):
        for line in open(ENV_PATH):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))
load_env()

BAD = [r"for parts", r"not working", r"water ?block only", r"shroud only",
       r"fan only", r"box only", r"empty box", r"backplate only"]
def spec(query, must, must_not=(), direct="marketplace asking only (decommissioned; refurbishers quote)"):
    return {"query": query, "must": must, "must_not": list(must_not) + BAD,
            "direct": direct}

SPECS = {
 "AMD Instinct MI25 16GB": spec("AMD Instinct MI25 16GB", [r"mi25", r"16\s*gb"]),
 "NVIDIA Tesla P100 16GB PCIe": spec("Tesla P100 16GB PCIe", [r"p100", r"16\s*gb", r"pci[\s\-]?e"],
    [r"sxm", r"mezzanine", r"12\s*gb"]),
 "NVIDIA RTX 4060 Ti 16GB": spec("RTX 4060 Ti 16GB", [r"4060\s*ti", r"16\s*gb"],
    [r"8\s*gb", r"laptop"], "direct: Newegg/Amazon/B&H new"),
 "Intel Arc Pro B50 16GB": spec("Intel Arc Pro B50 16GB", [r"arc pro b50", r"16\s*gb"],
    [r"dual", r"32\s*gb"], "direct: Newegg/Best Buy AIB (ASRock/GUNNIR/Sparkle); no Intel reference direct"),
 "Tesla P40 24GB": spec("Tesla P40 24GB PCIe", [r"p40", r"24\s*gb"], [r"sxm"]),
 "Tesla M40 24GB": spec("Tesla M40 24GB", [r"m40", r"24\s*gb"], [r"12\s*gb", r"sxm"]),
 "NVIDIA RTX 3090 24GB": spec("RTX 3090 24GB", [r"3090", r"24\s*gb"],
    [r"3090\s*ti", r"laptop"], "direct: none new (discontinued); marketplace/refurb"),
 "Intel Arc Pro B60 24GB": spec("Intel Arc Pro B60 24GB", [r"arc pro b60", r"24\s*gb"],
    [r"dual", r"48\s*gb"], "direct: Newegg/Amazon/Best Buy AIB; no Intel reference direct"),
 "NVIDIA RTX 4090 24GB": spec("RTX 4090 24GB", [r"4090", r"24\s*gb"],
    [r"4090\s*d\b", r"laptop"], "direct: scarce new; marketplace mainly"),
 "Tesla V100 32GB PCIe": spec("Tesla V100 32GB PCIe", [r"v100", r"32\s*gb", r"pci[\s\-]?e"],
    [r"v100s", r"16\s*gb", r"sxm", r"nvlink"]),
 "AMD Instinct MI50 32GB": spec("AMD Instinct MI50 32GB", [r"mi50", r"32\s*gb"], [r"16\s*gb"]),
 "AMD Instinct MI60 32GB": spec("AMD Instinct MI60 32GB", [r"mi60", r"32\s*gb"]),
 "AMD Instinct MI100 32GB": spec("AMD Instinct MI100 32GB", [r"mi100", r"32\s*gb"]),
 "AMD Radeon PRO W6800 32GB": spec("Radeon PRO W6800 32GB", [r"w6800", r"32\s*gb"],
    [], "direct: CDW/B&H workstation channel, sparse"),
 "Intel Arc Pro B65 32GB": spec("Intel Arc Pro B65 32GB", [r"arc pro b65", r"32\s*gb"],
    [r"dual"], "direct: AIB retail emerging; marketplace mainly"),
 "Intel Arc Pro B70 32GB": spec("Intel Arc Pro B70 32GB", [r"arc pro b70", r"32\s*gb"],
    [r"dual"], "direct: AIB retail (ASRock) Newegg/Amazon"),
 "AMD Radeon AI PRO R9700 32GB": spec("Radeon AI PRO R9700 32GB", [r"r9700", r"32\s*gb"],
    [r"r9700s", r"workstation", r"threadripper", r"ryzen"], "direct: Newegg sold-by-Newegg $1,999.99, B&H, CDW (checked 2026-12-17 search)"),
 "NVIDIA A100 40GB PCIe": spec("NVIDIA A100 40GB PCIe", [r"a100", r"40\s*gb", r"pci[\s\-]?e"],
    [r"sxm", r"80\s*gb", r"96\s*gb"]),
 "NVIDIA RTX A6000 48GB": spec("NVIDIA RTX A6000 48GB", [r"a6000", r"48\s*gb"],
    [r"ada", r"6000 ada"], "direct: CDW/B&H workstation channel, sparse"),
}

# Direct observed prices verified fresh; recorded as separate observed rows.
# (model, price, source, marketplace, date_checked, url_or_note)
DIRECT_OBSERVED = []

def ebay_token():
    cid, secret = os.environ.get("EBAY_CLIENT_ID"), os.environ.get("EBAY_CLIENT_SECRET")
    if not cid or not secret:
        raise RuntimeError("EBAY_CLIENT_ID/EBAY_CLIENT_SECRET not in environment/.env")
    req = urllib.request.Request(
        "https://api.ebay.com/identity/v1/oauth2/token",
        data=b"grant_type=client_credentials&scope=https://api.ebay.com/oauth/api_scope",
        headers={"Authorization": "Basic " + base64.b64encode(f"{cid}:{secret}".encode()).decode(),
                 "Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())["access_token"]

def fetch(spec_, token, limit=100):
    filt = "buyingOptions:{FIXED_PRICE},conditions:{NEW|USED|SELLER_REFURBISHED|CERTIFIED_REFURBISHED}"
    url = ("https://api.ebay.com/buy/browse/v1/item_summary/search?q="
           + quote(spec_["query"]) + f"&limit={limit}&filter={quote(filt, safe='')}")
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    kept, rejected = [], 0
    for item in data.get("itemSummaries", []):
        title = (item.get("title") or "").lower()
        if not all(re.search(p, title) for p in spec_["must"]) or \
           any(re.search(p, title) for p in spec_["must_not"]):
            rejected += 1; continue
        try:
            price = float(item["price"]["value"])
        except (KeyError, TypeError, ValueError):
            rejected += 1; continue
        if price < 20 or price > 30000:
            rejected += 1; continue
        ship = None
        opts = item.get("shippingOptions") or []
        if opts:
            try: ship = float(opts[0]["shippingCost"]["value"])
            except (KeyError, TypeError, ValueError): ship = None
        kept.append({"title": item.get("title", "")[:120], "price": price,
                     "shipping": ship, "delivered": price + (ship or 0),
                     "condition": item.get("condition", ""),
                     "url": item.get("itemWebUrl", "")})
    return kept, rejected, data.get("total")

PW = os.path.expanduser("~/successbrian-os/tools/dealsdesk/price_watch.py")
def record(model, price_type, median, source, marketplace, detail, hot=False):
    cmd = [sys.executable, PW, "record", "--model", model, "--type", "gpu",
           "--price-type", price_type, "--median", str(median),
           "--source", source, "--marketplace", marketplace,
           "--detail", json.dumps(detail)]
    if hot: cmd.append("--hot")
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    print(out.stdout.strip() or out.stderr.strip())
    if out.returncode != 0:
        raise RuntimeError(f"record failed {model} rc={out.returncode}: {out.stderr[:300]}")

def status_rows():
    out = subprocess.run([sys.executable, PW, "status"],
                         capture_output=True, text=True, timeout=60)
    return json.loads(out.stdout)

def due_models():
    rows = status_rows()
    due = [r["model"] for r in rows if r["model"] in SPECS and r["status"] != "fresh"]
    return due or ["Tesla V100 32GB PCIe"]

def selftest():
    rows = status_rows()
    watch = {r["model"] for r in rows}
    assert watch == set(SPECS), (watch ^ set(SPECS))
    assert len(SPECS) == 19
    for m, s in SPECS.items():
        assert s["must"] and s["direct"], m
    print("GPU_PRICE_FETCH_SELFTEST_OK 19 specs match watch table")
    return 0

def main():
    args = sys.argv[1:]
    if args == ["selftest"]:
        return selftest()
    models = list(SPECS) if args == ["--all"] else (args or due_models())
    token = ebay_token()
    results = {}
    for model in models:
        s = SPECS[model]
        try:
            kept, rejected, total = fetch(s, token)
        except Exception as e:
            print(f"BLOCKER {model}: fetch error {e}")
            results[model] = {"blocker": str(e)[:200]}; continue
        if len(kept) < 3:
            print(f"BLOCKER {model}: only {len(kept)} exact-variant listings "
                  f"(rejected {rejected}, ebay total {total}); nothing recorded")
            results[model] = {"blocker": True, "kept": len(kept),
                              "rejected": rejected, "ebay_total": total}
            continue
        delivered = sorted(k["delivered"] for k in kept)
        median = round(statistics.median(delivered), 2)
        conds = {}
        for k in kept: conds[k["condition"]] = conds.get(k["condition"], 0) + 1
        detail = {"price_basis": "asking", "variant_lock": model,
                  "sample_n": len(kept), "rejected_variant": rejected,
                  "ebay_total": total, "min_delivered": delivered[0],
                  "max_delivered": delivered[-1], "conditions": conds,
                  "direct_sources": s["direct"],
                  "limitation": "eBay Browse asking listings; sold data requires Marketplace Insights access not held",
                  "sample": kept[:10]}
        record(model, "asking", median, "ebay_browse_asking_exact_variant",
               "ebay", detail, hot=(model == "Tesla V100 32GB PCIe"))
        results[model] = {"median_asking_delivered": median, "sample_n": len(kept),
                          "rejected_variant": rejected, "ebay_total": total,
                          "direct": s["direct"]}
        print(json.dumps({model: results[model]}))
    for model, price, source, mkt, checked, note in DIRECT_OBSERVED:
        record(model, "observed", price, source, mkt,
               {"price_basis": "observed", "checked": checked, "note": note})
    import subprocess as _sp; _sp.run([sys.executable, PW, "winners"], check=False, capture_output=True)
    print("SUMMARY " + json.dumps(results))
    return 1 if any(v.get("blocker") for v in results.values()) else 0

if __name__ == "__main__":
    sys.exit(main())
