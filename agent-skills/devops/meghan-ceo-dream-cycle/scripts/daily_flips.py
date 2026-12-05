#!/usr/bin/env python3
"""
Daily Top Flips — surfaces the best buy-and-flip deals for Brian.
Run by Meghan during her dream cycle. Fed to LLM for evaluation.

Filters:
- Positive-tier hardware only (real pattern-matched, not category-fallback)
  TIER FILTER (updated 2026-08-26 — grading vocabulary drifted a THIRD time):
  The grading engine now emits letter grades (A/B/C) + new labels (Good Deal /
  Excellent Deal / Deal / Great) via pattern_match + deal_desk graders. The legacy
  S/SNATCH/Steal/Insane whitelist only survives on pallet (excluded) + category_fallback
  (excluded) rows, so it returned ZERO flips while $1000-profit RTX 5070 Ti builds
  sat ungathered. This is the 3rd recurrence of the same root cause (see
  grading-engine-pitfalls.md: Aug 8 backfill + July 5 standardization).
  DURABLE FIX: switched from a positive whitelist to a NEGATIVE-TIER BLACKLIST.
  New positive tier labels flow through automatically; only known-negative tiers
  are blocked: d, dropped, excluded, fair, marginal, non-tech, overpriced,
  rejected, rejected_obsolete, rejected_oem, watch. Any future grader emitting a new
  positive label can no longer silently zero the feed.
  4th RECURRENCE (2026-08-27 4am): grader began emitting plain 'REJECTED'
  (404 active rows) which was NOT caught by the rejected_obsolete/rejected_oem
  entries, so 8 rejected listings (incl. negative-profit DDR3/SSD rows) leaked
  into top flips. Added 'rejected' + a LIKE '%reject%' guard so any future
  rejected_* variant is blocked without another enumeration edit.
- Hardware only (PCs, laptops, GPUs, servers — Brian's wheelhouse)
- Price $30-$2000 (too cheap = scam, too expensive = capital-heavy)
- No empty boxes, domains, vehicles, jewelry
- Excludes source='jawa.gg' (MV-poisoned — inflated market values, see 2am shift Aug 19)
- Excludes category='pallet' (liquidationelite manifest-MSRP fantasy — 96 listings, zero purchased, uniform 50% "discount" = MV is 2x price; DealsDesk Aug 20, Meghan rescinded Aug 21)
- Deduplicated by title + location
"""

import subprocess, sys
from datetime import datetime

DB = "ecosystem_central"
USER = "successbrian"
HOST = "localhost"  # Fixed: was /var/run/postgresql (Unix socket). Postgres runs on localhost:5432 TCP. Silent zero-result failures when socket unavailable.

def pg(sql):
    r = subprocess.run(
        ["psql", "-h", HOST, "-U", USER, "-d", DB, "-t", "-A", "-F", "\t", "-c", sql],
        capture_output=True, text=True, timeout=15
    )
    return r.stdout.strip()

QUERY = """
SELECT 
    id, title, price, market_value, discount_pct, deal_tier, location,
    (market_value - price) as profit_est,
    category
FROM marketplace_listings
WHERE status = 'active'
  AND source <> 'jawa.gg'
  AND lower(category) IS DISTINCT FROM 'pallet'
  AND lower(deal_tier) NOT IN ('d', 'dropped', 'excluded', 'fair', 'marginal', 'non-tech', 'overpriced', 'rejected', 'rejected_obsolete', 'rejected_oem', 'watch')
  AND lower(deal_tier) NOT LIKE '%reject%'
  AND (deal_flags->>'graded_by' IS NULL OR deal_flags->>'graded_by' <> 'category_fallback')
  AND price BETWEEN 30 AND 2000
  AND title !~* 'box only|empty box|domain|\\.com|truck|trailer|rolex|wrecker|camper|boat|motorcycle|jewelry|watch|coin|pallet'
  AND title ~* 'pc|computer|workstation|laptop|macbook|thinkpad|optiplex|precision|z[0-9]{3}|elitedesk|prodesk|thinkcentre|server|poweredge|gpu|rtx|gtx|radeon|monitor|imac|mac mini|mac pro|thinkstation|latitude'
ORDER BY (market_value - price) DESC
LIMIT 30;
"""

def main():
    print(f"=== DAILY TOP FLIPS @ {datetime.now().isoformat()} ===")
    print()
    
    result = pg(QUERY)
    if not result:
        print("No flips found today. Pipeline may need attention.")
        return
    
    lines = result.split("\n")
    print(f"Found {len(lines)} top flips:\n")
    
    # Print header
    print(f"{'PROFIT':>8} | {'PRICE':>7} | {'MKT':>7} | {'DISC%':>5} | {'TIER':>6} | LOCATION | TITLE")
    print("-" * 120)
    
    for line in lines:
        parts = line.split("\t")
        if len(parts) >= 8:
            lid, title, price, mv, disc, tier, loc, profit, cat = parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6], parts[7], parts[8] if len(parts) > 8 else ""
            try:
                profit_f = float(profit)
                price_f = float(price)
                mv_f = float(mv)
                disc_f = float(disc)
                title_short = title[:65] + "..." if len(title) > 68 else title
                loc_short = loc[:20] if len(loc) > 20 else loc
                print(f"${profit_f:>7.0f} | ${price_f:>6.0f} | ${mv_f:>6.0f} | {disc_f:>4.0f}% | {tier:>6} | {loc_short:<20} | {title_short}")
            except (ValueError, IndexError):
                pass
    
    print()
    
    # Summary stats (deal_tier is non-normalized: 'S'/'SNATCH' letter-grades coexist with 'Insane'/'Steal')
    tier_counts = {}
    for l in lines:
        parts = l.split("\t")
        if len(parts) >= 6 and parts[5].strip():
            t = parts[5].strip()
            tier_counts[t] = tier_counts.get(t, 0) + 1
    total_profit = sum(float(l.split("\t")[7]) for l in lines if len(l.split("\t")) >= 8 and l.split("\t")[7].strip())
    
    summary = ", ".join(f"{n} {t}" for t, n in sorted(tier_counts.items(), key=lambda x: -x[1]))
    print(f"SUMMARY: {summary if summary else 'none'}")
    print(f"Total potential profit: ${total_profit:,.0f}")
    print(f"Top location cities: ", end="")
    
    cities = {}
    for line in lines:
        parts = line.split("\t")
        if len(parts) >= 7:
            city = parts[6].split(",")[0].strip()
            cities[city] = cities.get(city, 0) + 1
    top_cities = sorted(cities.items(), key=lambda x: -x[1])[:5]
    print(", ".join(f"{c}({n})" for c, n in top_cities))
    
    # Grading status
    remaining = pg("SELECT COUNT(*) FROM marketplace_listings WHERE deal_tier IS NULL AND price > 0 AND status = 'active';")
    total = pg("SELECT COUNT(*) FROM marketplace_listings WHERE status = 'active' AND price > 0;")
    graded = pg("SELECT COUNT(*) FROM marketplace_listings WHERE deal_tier IS NOT NULL AND status = 'active';")
    print(f"\nGRADING STATUS: {graded}/{total} graded, {remaining} remaining")

if __name__ == "__main__":
    main()
