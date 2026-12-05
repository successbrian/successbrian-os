#!/usr/bin/env python3
"""
DealsDesk Weekly Pricing Freshness Checker
Checks all pricing data for staleness and alerts the team.

Runs weekly (Monday 6am). Alerts if any price reference is older than 30 days
or if marketplace listings have unverified pricing.

Usage:
    python3 price_freshness_checker.py

Exit codes:
    0 = all pricing fresh
    1 = stale pricing or missing data found
"""

import psycopg2
import json
import sys
import os
from datetime import datetime, timedelta

# --- Configuration ---
DB_CONFIG = {
    'host': '100.118.53.47',
    'port': 5432,
    'dbname': 'ecosystem_central',
    'user': 'memory_writer',
    'password': os.environ.get('DEALSDB_PASSWORD'),
}

STALE_THRESHOLD_DAYS = 30
REPORT_PATH = '/home/dealsdesk/reports/price_freshness_weekly.md'


def get_db_conn():
    return psycopg2.connect(**DB_CONFIG)


def check_price_reference_freshness(cur):
    cutoff = datetime.now() - timedelta(days=STALE_THRESHOLD_DAYS)
    cur.execute("""
        SELECT id, category, component_name, specification, condition,
               avg_price, source, fetched_at,
               EXTRACT(DAY FROM NOW() - fetched_at) as days_old
        FROM dealsdesk.price_reference
        WHERE fetched_at < %s
        ORDER BY fetched_at ASC
    """, (cutoff,))
    stale = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM dealsdesk.price_reference")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM dealsdesk.price_reference WHERE fetched_at >= %s", (cutoff,))
    fresh = cur.fetchone()[0]
    return {
        'total': total, 'fresh': fresh, 'stale': len(stale),
        'stale_entries': [
            {'id': r[0], 'category': r[1], 'component': r[2], 'spec': r[3],
             'condition': r[4], 'avg_price': float(r[5]) if r[5] else None,
             'source': r[6], 'fetched_at': r[7].isoformat() if r[7] else None,
             'days_old': int(r[8]) if r[8] else None}
            for r in stale
        ]
    }


def check_build_items_freshness(cur):
    cur.execute("""
        SELECT b.id, b.name, b.status, b.priority,
               bi.id as item_id, bi.component_name, bi.price_ea, bi.item_status
        FROM dealsdesk.builds b
        JOIN dealsdesk.build_items bi ON bi.build_id = b.id
        WHERE b.status IN ('planning', 'active', 'in_progress')
          AND (bi.price_ea IS NULL OR bi.price_ea = 0)
        ORDER BY b.priority, b.id
    """)
    unpriced = cur.fetchall()
    cur.execute("""
        SELECT COUNT(*) FROM dealsdesk.build_items bi
        JOIN dealsdesk.builds b ON b.id = bi.build_id
        WHERE b.status IN ('planning', 'active', 'in_progress')
    """)
    total = cur.fetchone()[0]
    cur.execute("""
        SELECT COUNT(*) FROM dealsdesk.build_items bi
        JOIN dealsdesk.builds b ON b.id = bi.build_id
        WHERE b.status IN ('planning', 'active', 'in_progress')
          AND bi.price_ea IS NOT NULL AND bi.price_ea > 0
    """)
    priced = cur.fetchone()[0]
    return {
        'total_build_items': total, 'priced': priced, 'unpriced': len(unpriced),
        'unpriced_items': [
            {'build_id': r[0], 'build_name': r[1], 'build_status': r[2],
             'build_priority': r[3], 'item_id': r[4], 'component': r[5],
             'price_ea': float(r[6]) if r[6] else None, 'item_status': r[7]}
            for r in unpriced
        ]
    }


def check_listing_freshness(cur):
    cur.execute("SELECT COUNT(*) FROM dealsdesk.marketplace_listings WHERE price_ea IS NULL OR price_ea = 0")
    unpriced = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM dealsdesk.marketplace_listings")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM dealsdesk.marketplace_listings WHERE price_ea IS NOT NULL AND price_ea > 0 AND verified_sold_comp IS NOT TRUE")
    unverified = cur.fetchone()[0]
    return {'total_listings': total, 'unpriced': unpriced, 'unverified_comp': unverified}


def check_ebay_api_health(cur):
    cur.execute("""
        SELECT source, COUNT(*) as cnt, MIN(fetched_at) as oldest, MAX(fetched_at) as newest
        FROM dealsdesk.price_reference WHERE source = 'ebay_api' GROUP BY source
    """)
    result = cur.fetchone()
    if result:
        return {'source': result[0], 'count': result[1],
                'oldest': result[2].isoformat() if result[2] else None,
                'newest': result[3].isoformat() if result[3] else None}
    return {'source': 'ebay_api', 'count': 0, 'oldest': None, 'newest': None}


def generate_report(results):
    lines = ["# DealsDesk Weekly Pricing Freshness Report",
             f"**Generated:** {datetime.now().isoformat()}",
             f"**Stale Threshold:** {STALE_THRESHOLD_DAYS} days", ""]

    pr = results['price_reference']
    lines.append("## Price Reference Freshness")
    lines.append(f"- **Total entries:** {pr['total']}")
    lines.append(f"- **Fresh (≤{STALE_THRESHOLD_DAYS}d):** {pr['fresh']}")
    lines.append(f"- **Stale (>30d):** {pr['stale']}")
    if pr['stale'] > 0:
        lines.append(f"\n### ⚠️ STALE PRICING ({pr['stale']} entries)")
        for e in pr['stale_entries'][:10]:
            lines.append(f"- **{e['component']}** ({e['category']}) — {e['days_old']}d old — ${e['avg_price']} — source: {e['source']}")
        if len(pr['stale_entries']) > 10:
            lines.append(f"- ... and {len(pr['stale_entries']) - 10} more")
    else:
        lines.append("\n✅ All price reference entries are fresh.")
    lines.append("")

    bi = results['build_items']
    lines.append("## Build Items Pricing")
    lines.append(f"- **Total build items (active):** {bi['total_build_items']}")
    lines.append(f"- **Priced:** {bi['priced']}")
    lines.append(f"- **Unpriced:** {bi['unpriced']}")
    if bi['unpriced'] > 0:
        lines.append(f"\n### ⚠️ UNPRICED BUILD ITEMS ({bi['unpriced']} items)")
        for item in bi['unpriced_items'][:10]:
            lines.append(f"- **{item['build_name']}** (priority {item['build_priority']}, {item['build_status']}) — {item['component']}")
        if len(bi['unpriced_items']) > 10:
            lines.append(f"- ... and {len(bi['unpriced_items']) - 10} more")
    else:
        lines.append("\n✅ All active build items are priced.")
    lines.append("")

    lf = results['listings']
    lines.append("## Marketplace Listings")
    lines.append(f"- **Total listings:** {lf['total_listings']}")
    lines.append(f"- **Unpriced:** {lf['unpriced']}")
    lines.append(f"- **Unverified comp:** {lf['unverified_comp']}")
    if lf['unpriced'] > 0 or lf['unverified_comp'] > 0:
        lines.append(f"\n### ⚠️ PRICING GAPS")
        if lf['unpriced'] > 0: lines.append(f"- {lf['unpriced']} listings have no price")
        if lf['unverified_comp'] > 0: lines.append(f"- {lf['unverified_comp']} listings have price but no verified sold comp")
    else:
        lines.append("\n✅ All listings have verified pricing.")
    lines.append("")

    ebay = results['ebay_api']
    lines.append("## eBay API Data Source")
    if ebay['count'] > 0:
        lines.append(f"- **Source:** eBay API (production key)")
        lines.append(f"- **Entries:** {ebay['count']}")
        lines.append(f"- **Oldest entry:** {ebay['oldest']}")
        lines.append(f"- **Newest entry:** {ebay['newest']}")
    else:
        lines.append("- ❌ No eBay API entries found — API key may be down or not configured")
    lines.append("")

    total_issues = pr['stale'] + bi['unpriced'] + lf['unpriced'] + lf['unverified_comp']
    lines.append("## Overall Assessment")
    if total_issues == 0:
        lines.append("✅ **ALL PRICING IS FRESH** — No stale data detected.")
    else:
        lines.append(f"❌ **{total_issues} PRICING ISSUES FOUND** — Requires attention this week.")
    lines.append("")
    return '\n'.join(lines)


def main():
    results = {}
    issues_found = 0
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        print("Checking price_reference freshness...")
        pr = check_price_reference_freshness(cur)
        results['price_reference'] = pr
        if pr['stale'] > 0:
            issues_found += pr['stale']
            print(f"  ⚠️  {pr['stale']} stale price reference entries")
        else:
            print(f"  ✅ All {pr['total']} price reference entries are fresh")

        print("Checking build items pricing...")
        bi = check_build_items_freshness(cur)
        results['build_items'] = bi
        if bi['unpriced'] > 0:
            issues_found += bi['unpriced']
            print(f"  ⚠️  {bi['unpriced']} unpriced build items")
        else:
            print(f"  ✅ All {bi['total_build_items']} build items are priced")

        print("Checking marketplace listing freshness...")
        lf = check_listing_freshness(cur)
        results['listings'] = lf
        if lf['unpriced'] > 0 or lf['unverified_comp'] > 0:
            issues_found += lf['unpriced'] + lf['unverified_comp']
            print(f"  ⚠️  {lf['unpriced']} unpriced, {lf['unverified_comp']} unverified comps")
        else:
            print(f"  ✅ All {lf['total_listings']} listings have verified pricing")

        print("Checking eBay API health...")
        ebay = check_ebay_api_health(cur)
        results['ebay_api'] = ebay
        if ebay['count'] == 0:
            issues_found += 1
            print(f"  ❌ No eBay API data found")
        else:
            print(f"  ✅ eBay API has {ebay['count']} entries")

        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ ERROR: {e}", file=sys.stderr)
        results['error'] = str(e)
        issues_found += 1

    report = generate_report(results)
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, 'w') as f:
        f.write(report)
    print(f"\nReport written to: {REPORT_PATH}")
    print(f"\n{'='*60}")
    if issues_found == 0:
        print("✅ WEEKLY PRICING FRESHNESS: ALL CLEAR")
    else:
        print(f"❌ WEEKLY PRICING FRESHNESS: {issues_found} ISSUES FOUND")
    print(f"{'='*60}")
    sys.exit(1 if issues_found > 0 else 0)


if __name__ == '__main__':
    main()