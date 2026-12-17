#!/usr/bin/env python3
"""Daily V100 price fetcher — Brian 2026-12-17, decision #29 piece.

Tesla V100 32GB PCIe ONLY (variant lock capture #6279): title must carry
V100 + 32GB + PCIe and must not carry 16GB/SXM/NVLink-bridge forms.
Source: eBay Browse API fixed-price listings = ASKING prices, labeled
asking, never mixed with sold. (eBay sold data needs Marketplace Insights
access we do not hold; stated limitation, not faked.) Delivered price =
item + shipping where shipping is known. Median of exact-variant sample
recorded via price_watch.py record path. P40 comparison fetched when its
weekly cadence is due. Change detection lives in price_watch (5% or
comparison-set move re-judges; unchanged = decision stands).
Cron: daily 04:40 America/Chicago (alpha local time is CST).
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

SPECS = {
    "Tesla V100 32GB PCIe": {
        "query": "Tesla V100 32GB PCIe",
        "must": [r"v100", r"32\s*gb", r"pci[\s\-]?e"],
        "must_not": [r"v100s", r"16\s*gb", r"sxm", r"nvlink", r"for parts", r"not working"],
        "hot": True,
    },
    "Tesla P40 24GB": {
        "query": "Tesla P40 24GB PCIe",
        "must": [r"p40", r"24\s*gb"],
        "must_not": [r"sxm", r"for parts", r"not working"],
        "hot": False,
    },
}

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

def fetch(spec, token, limit=100):
    filt = "buyingOptions:{FIXED_PRICE},conditions:{USED|SELLER_REFURBISHED|CERTIFIED_REFURBISHED}"
    url = ("https://api.ebay.com/buy/browse/v1/item_summary/search?q="
           + quote(spec["query"]) + f"&limit={limit}&filter={quote(filt, safe='')}")
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    kept, rejected = [], 0
    for item in data.get("itemSummaries", []):
        title = (item.get("title") or "").lower()
        if not all(re.search(p, title) for p in spec["must"]) or \
           any(re.search(p, title) for p in spec["must_not"]):
            rejected += 1; continue
        try:
            price = float(item["price"]["value"])
        except (KeyError, TypeError, ValueError):
            rejected += 1; continue
        ship = None
        opts = item.get("shippingOptions") or []
        if opts:
            try: ship = float(opts[0]["shippingCost"]["value"])
            except (KeyError, TypeError, ValueError): ship = None
        kept.append({"title": item.get("title", "")[:120], "price": price,
                     "shipping": ship, "delivered": price + (ship or 0),
                     "url": item.get("itemWebUrl", "")})
    return kept, rejected, data.get("total")

def record(model, spec, kept, rejected, total):
    delivered = sorted(k["delivered"] for k in kept)
    median = round(statistics.median(delivered), 2)
    detail = {"price_basis": "asking", "variant_lock": model,
              "sample_n": len(kept), "rejected_variant": rejected,
              "ebay_total": total, "min_delivered": delivered[0],
              "max_delivered": delivered[-1],
              "limitation": "eBay Browse asking listings; sold data requires Marketplace Insights access not held",
              "sample": kept[:10]}
    cmd = [sys.executable, os.path.expanduser("~/successbrian-os/tools/dealsdesk/price_watch.py"),
           "record", "--model", model, "--type", "gpu", "--price-type", "asking",
           "--median", str(median), "--source", "ebay_browse_asking_exact_variant",
           "--marketplace", "ebay", "--detail", json.dumps(detail)]
    if spec["hot"]: cmd.append("--hot")
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    print(out.stdout.strip() or out.stderr.strip())
    if out.returncode != 0:
        raise RuntimeError(f"price_watch record failed rc={out.returncode}: {out.stderr[:300]}")
    return median

def due_models():
    """V100 daily always; P40 only when weekly cadence due (per price_watch status)."""
    out = subprocess.run([sys.executable, os.path.expanduser(
        "~/successbrian-os/tools/dealsdesk/price_watch.py"), "status"],
        capture_output=True, text=True, timeout=60)
    rows = json.loads(out.stdout)
    return [r["model"] for r in rows if r["model"] in SPECS and r["status"] != "fresh"] or \
           ["Tesla V100 32GB PCIe"]

def main():
    models = sys.argv[1:] or due_models()
    token = ebay_token()
    results = {}
    for model in models:
        spec = SPECS[model]
        kept, rejected, total = fetch(spec, token)
        if len(kept) < 3:
            print(f"BLOCKER {model}: only {len(kept)} exact-variant listings "
                  f"(rejected {rejected}, ebay total {total}); nothing recorded")
            results[model] = {"blocker": True, "kept": len(kept)}
            continue
        median = record(model, spec, kept, rejected, total)
        results[model] = {"median_asking_delivered": median, "sample_n": len(kept),
                          "rejected_variant": rejected, "ebay_total": total}
        print(json.dumps({model: results[model]}))
    return 1 if any(v.get("blocker") for v in results.values()) else 0

if __name__ == "__main__":
    sys.exit(main())
