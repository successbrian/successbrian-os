#!/usr/bin/env python3
"""
Local Infra Grader — DealsDesk Pipeline
Grades infra_sourcing items against SearXNG market prices.
Handles salvage value for "no RAM/no SSD" listings.
Runs against local ecosystem_central DB.
"""
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import psycopg2
import psycopg2.extras

# ── Config ──────────────────────────────────────────────────────────

SEARXNG_URL = "http://100.118.196.66:8888/search"
DB_CONFIG = {"host": "localhost", "user": "successbrian", "database": "ecosystem_central"}
SEARCH_DELAY = 1.0
BATCH_SIZE = 50

# ── Component Value Catalog (for salvage scoring) ───────────────────

RAM_VALUE = {
    "ddr5": {"16gb": 45, "32gb": 85, "64gb": 170},
    "ddr4": {"8gb": 15, "16gb": 25, "32gb": 50, "64gb": 100},
    "ddr3": {"8gb": 10, "16gb": 20, "32gb": 40},
    "ddr3l": {"8gb": 12, "16gb": 25},
    "ecc": {"ddr4_16gb": 35, "ddr4_32gb": 70, "ddr3_16gb": 25}
}

STORAGE_VALUE = {
    "nvme_256": 20, "nvme_512": 35, "nvme_1tb": 60, "nvme_2tb": 110,
    "ssd_256": 15, "ssd_512": 25, "ssd_1tb": 45,
    "hdd_1tb": 15, "hdd_2tb": 25, "hdd_4tb": 45, "hdd_8tb": 85
}

GPU_VALUE = {
    "t4": 200, "m40": 180, "p40": 220, "a2000": 450, "a4000": 800,
    "3090": 800, "4090": 1600, "7900xtx": 900
}

CPU_VALUE = {
    "xeon_v2": {"8c": 30, "10c": 40, "12c": 55, "14c": 70},
    "xeon_v3": {"8c": 35, "10c": 50, "12c": 65, "14c": 85, "18c": 120},
    "xeon_v4": {"10c": 60, "14c": 90, "18c": 140, "22c": 200},
    "i7_8th": 80, "i7_9th": 100, "i7_10th": 130, "i7_11th": 160, "i7_12th": 200,
    "i5_8th": 50, "i5_9th": 65, "i5_10th": 85, "i5_11th": 110, "i5_12th": 140
}

# ── SearXNG Market Lookup ───────────────────────────────────────────

def search_market_price(query: str) -> float:
    """Search SearXNG for recent sold prices, return median."""
    q = urllib.parse.quote(f"{query} sold price ebay 2025")
    url = f"{SEARXNG_URL}?q={q}&format=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DealsDesk-Grader/1.0"})
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read().decode())
        prices = []
        for r in data.get("results", [])[:10]:
            text = r.get("content", "") + " " + r.get("title", "")
            for m in re.finditer(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text):
                val = float(m.group(1).replace(',', ''))
                if 5 < val < 5000:
                    prices.append(val)
        if prices:
            prices.sort()
            return prices[len(prices)//2]  # median
    except Exception as e:
        print(f"  Market search error: {e}", file=sys.stderr)
    return None

# ── Spec Detection from Title ────────────────────────────────────────

def detect_spec(title: str, deal_flags: dict) -> str:
    """Detect which infra spec this listing matches."""
    # First check deal_flags
    if isinstance(deal_flags, str):
        try:
            deal_flags = json.loads(deal_flags)
        except:
            deal_flags = {}
    if deal_flags.get("spec"):
        return deal_flags["spec"]

    title_lower = title.lower()

    # GPU detection
    if any(x in title_lower for x in ["tesla t4", "tesla m40", "tesla p40", "rtx a2000", "a4000", "rtx 3090", "rtx 4090"]):
        return "nvidia_gpu_inference"
    if any(x in title_lower for x in ["rx 7900", "7900 xtx", "radeon pro w7900", "radeon 780m"]):
        return "amd_gpu_inference"

    # Xeon v2 (X79)
    if any(x in title_lower for x in ["e5-26", "xeon v2", "lga2011", "x79"]):
        if "v3" not in title_lower and "v4" not in title_lower:
            return "x79_dual_socket"

    # Xeon v3/v4 (X99)
    if any(x in title_lower for x in ["xeon v3", "xeon v4", "lga2011-3", "x99", "e5-26 v3", "e5-26 v4"]):
        return "x79_dual_socket"  # treat similarly for now

    # SFF / mini PCs
    if any(x in title_lower for x in ["optiplex", "elitedesk", "thinkcentre", "prodesk", "wyse"]):
        if any(x in title_lower for x in ["micro", "mini", "tiny", "sff"]):
            return "scraper_worker"  # generic SFF

    # Servers
    if any(x in title_lower for x in ["poweredge", "proliant", "dl380", "dl360", "r730", "r740", "r630", "r640"]):
        if "256gb" in title_lower or "512gb" in title_lower:
            return "pg_primary"
        return "pg_replica"

    # Storage servers
    if any(x in title_lower for x in ["12 bay", "24 bay", "3.5\"", "3.5 inch", "backplane"]):
        return "backup_node"

    return "unknown"

# ── Market Value Estimation ──────────────────────────────────────────

def estimate_market_value(title: str, spec: str) -> float:
    """Estimate market value based on spec and title keywords."""
    title_lower = title.lower()

    # Try SearXNG first for specific models
    if "e5-2697" in title_lower:
        return search_market_price("Intel Xeon E5-2697 v2") or 70
    if "e5-2680" in title_lower:
        return search_market_price("Intel Xeon E5-2680 v2") or 40
    if "e5-2650" in title_lower:
        return search_market_price("Intel Xeon E5-2650 v2") or 25

    # Fallback: component-based estimation
    value = 0

    # CPU
    if "xeon" in title_lower:
        if "v2" in title_lower or "e5-26" in title_lower:
            for cores, val in CPU_VALUE["xeon_v2"].items():
                if cores.replace("c", "") in title_lower:
                    value += val
                    break
        elif "v3" in title_lower:
            for cores, val in CPU_VALUE["xeon_v3"].items():
                if cores.replace("c", "") in title_lower:
                    value += val
                    break
        elif "v4" in title_lower:
            for cores, val in CPU_VALUE["xeon_v4"].items():
                if cores.replace("c", "") in title_lower:
                    value += val
                    break

    # RAM
    for ram_type, sizes in RAM_VALUE.items():
        for size, val in sizes.items():
            if size in title_lower and ram_type in title_lower:
                value += val

    # Storage
    for storage, val in STORAGE_VALUE.items():
        if storage.replace("_", " ") in title_lower:
            value += val

    # GPU
    for gpu, val in GPU_VALUE.items():
        if gpu in title_lower:
            value += val

    # Base system value for SFF / servers
    if any(x in title_lower for x in ["optiplex", "elitedesk", "thinkcentre", "prodesk", "wyse"]):
        value += 80  # base SFF system
    if any(x in title_lower for x in ["poweredge", "proliant", "dl380", "dl360", "r730", "r740"]):
        value += 200  # base server

    return max(value, 50)  # minimum floor

# ── Salvage Value Adjustment ─────────────────────────────────────────

def calculate_salvage_bonus(title: str, deal_flags: dict) -> int:
    """Bonus for missing components (salvage value)."""
    title_lower = title.lower()
    flags = deal_flags if isinstance(deal_flags, dict) else {}

    bonus = 0
    if "no ram" in title_lower or "without ram" in title_lower or flags.get("no_ram"):
        bonus += 75  # DDR4 32GB ECC ≈ $70
    if "no ssd" in title_lower or "without ssd" in title_lower or flags.get("no_storage"):
        bonus += 50  # NVMe 512GB ≈ $35
    if "no hdd" in title_lower or "without hdd" in title_lower:
        bonus += 25
    if "no os" in title_lower or "without os" in title_lower:
        bonus += 15
    if "no cpu" in title_lower or "without cpu" in title_lower:
        bonus += 100

    # Bulk lot bonus
    if "lot of" in title_lower or "qty lot" in title_lower or "quantity" in title_lower:
        bonus += 25

    return bonus

# ── Grading Logic ────────────────────────────────────────────────────

def grade_listing(listing: Dict) -> Dict:
    """Grade a single listing, return grade dict."""
    title = listing.get("title", "")
    price = float(listing.get("price", 0))
    deal_flags = listing.get("deal_flags", {})

    spec = detect_spec(title, deal_flags)
    market_value = estimate_market_value(title, spec)
    salvage = calculate_salvage_bonus(title, deal_flags)

    total_market = market_value + salvage
    discount_pct = ((total_market - price) / total_market * 100) if total_market > 0 else 0

    if discount_pct >= 80:
        tier = "Insane"
    elif discount_pct >= 50:
        tier = "Steal"
    elif discount_pct >= 30:
        tier = "Excellent Deal"
    elif discount_pct >= 15:
        tier = "Deal"
    else:
        tier = "Fair"

    return {
        "market_value": round(market_value, 2),
        "salvage_bonus": salvage,
        "total_market_value": round(total_market, 2),
        "discount_pct": round(discount_pct, 1),
        "deal_tier": tier,
        "deal_score": f"${price:.2f} -> mkt ${total_market:.2f} = {discount_pct:.1f}% {tier}",
        "spec_matched": spec
    }

# ── Main Loop ────────────────────────────────────────────────────────

def main():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    # Get pending infra_sourcing items
    cur.execute("""
        SELECT gq.id, gq.listing_id, ml.title, ml.price, ml.deal_flags
        FROM grading_queue gq
        JOIN marketplace_listings ml ON gq.listing_id = ml.id
        WHERE gq.status = 'pending'
          AND ml.scraped_via = 'infra_sourcing'
        ORDER BY gq.priority, gq.created_at
        LIMIT %s;
    """, (BATCH_SIZE,))

    items = cur.fetchall()
    if not items:
        print("No pending infra_sourcing items to grade.")
        return

    print(f"Grading {len(items)} infra_sourcing items...")
    graded = 0

    for item in items:
        grade = grade_listing(item)

        # Update marketplace_listings
        cur.execute("""
            UPDATE marketplace_listings
            SET market_value = %s,
                discount_pct = %s,
                deal_tier = %s,
                total_market_value = %s,
                deal_score = %s,
                deal_notes = %s,
                ai_processed = true,
                ai_processed_at = NOW()
            WHERE id = %s;
        """, (
            grade["market_value"],
            grade["discount_pct"],
            grade["deal_tier"],
            grade["total_market_value"],
            grade["deal_score"],
            f"Spec: {grade['spec_matched']} | Salvage: +${grade['salvage_bonus']}",
            item["listing_id"]
        ))

        # Update grading_queue
        cur.execute("""
            UPDATE grading_queue
            SET status = 'completed',
                completed_at = NOW()
            WHERE id = %s;
        """, (item["id"],))

        conn.commit()
        graded += 1
        print(f"  {grade['deal_score']} | {item['title'][:80]}")
        time.sleep(SEARCH_DELAY)

    conn.close()
    print(f"\nGraded {graded} items.")

if __name__ == "__main__":
    main()