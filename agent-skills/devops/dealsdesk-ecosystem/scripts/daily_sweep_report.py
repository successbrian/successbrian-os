#!/usr/bin/env python3
"""Deal Desk Daily Sweep Report - consolidated daily operations."""
import subprocess
import json
import urllib.request
from datetime import datetime
from pathlib import Path

def pg(sql, db="ecosystem_central"):
    """Query local PostgreSQL via Unix socket."""
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", db, "-A", "-t", "-c", sql],
        capture_output=True, text=True, timeout=30
    )
    if r.returncode != 0:
        return f"ERROR: {r.stderr[:200]}"
    return r.stdout.strip()

def a2a(method, params):
    """Send message to A2A hub."""
    data = json.dumps({"jsonrpc": "2.0", "id": int(datetime.now().timestamp()), "method": method, "params": params}).encode()
    try:
        req = urllib.request.Request("http://100.118.196.66:18087", data=data, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}

def main():
    today = datetime.now().strftime("%Y-%m-%d")
    report_path = Path("/home/successbrian/.hermes/profiles/dealsdesk/memory/{today}.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"=== DEAL DESK DAILY SWEEP @ {datetime.now().isoformat()} ===")
    print()
    
    # 1. Full bundle sweep - check API for current state
    print("Step 1: Full bundle sweep - checking API...")
    try:
        req = urllib.request.Request("http://localhost:5050/api/deals")
        with urllib.request.urlopen(req, timeout=5) as resp:
            api_data = json.loads(resp.read().decode())
            deals = api_data.get("deals", [])
            print(f"  API reachable: {len(deals)} listings")
    except Exception as e:
        deals = []
        print(f"  API unreachable: {e}")
    
    # 2. Inventory audit
    print("Step 2: Inventory audit...")
    inv_total = pg("SELECT COUNT(*) FROM inv_inventory;")
    inv_owned = pg("SELECT COUNT(*) FROM inv_inventory WHERE status = 'owned';")
    inv_incoming = pg("SELECT COUNT(*) FROM inv_inventory WHERE status = 'incoming';")
    inv_stale = pg("SELECT COUNT(*) FROM inv_inventory WHERE status = 'owned' AND acquired_at < NOW() - INTERVAL '60 days';")
    print(f"  Total inventory items: {inv_total}")
    print(f"  Owned: {inv_owned}, Incoming: {inv_incoming}")
    print(f"  Stale (60+ days): {inv_stale}")
    
    # 3. X99 components
    print("Step 3: Price history refresh...")
    x99_count = pg("SELECT COUNT(*) FROM sourcing_price_history WHERE form_factor = 'X99';")
    print(f"  X99 components tracked: {x99_count}")
    
    # 4. Tier distribution
    print("Step 4: Tier distribution...")
    tier_map = pg("""
        SELECT 
          COUNT(*) FILTER (WHERE deal_tier = 'Insane'),
          COUNT(*) FILTER (WHERE deal_tier = 'Steal'),
          COUNT(*) FILTER (WHERE deal_tier = 'Excellent Deal'),
          COUNT(*) FILTER (WHERE deal_tier = 'Good Deal'),
          COUNT(*) FILTER (WHERE deal_tier = 'Marginal'),
          COUNT(*) FILTER (WHERE deal_tier IS NULL),
          COUNT(*)
        FROM marketplace_listings;
    """)
    parts = tier_map.split() if tier_map and "|" not in tier_map else tier_map.replace("|", "\n").split()
    print(f"  Insane: {parts[0] if len(parts) > 0 else 0}, Steal: {parts[1] if len(parts) > 1 else 0}")
    print(f"  Excellent Deal: {parts[2] if len(parts) > 2 else 0}, Good Deal: {parts[3] if len(parts) > 3 else 0}")
    print(f"  Marginal: {parts[4] if len(parts) > 4 else 0}, Ungraded: {parts[5] if len(parts) > 5 else 0}")
    print(f"  Total listings: {parts[6] if len(parts) > 6 else 0}")
    
    # 5. Auto-drop
    print("Step 5: Auto-drop candidates...")
    below_thresh = pg("SELECT COUNT(*) FROM marketplace_listings WHERE deal_tier = 'below_threshold';")
    print(f"  Below threshold candidates: {below_thresh}")
    
    # 6. X99 listings
    x99_listings = pg("SELECT COUNT(*) FROM marketplace_listings WHERE (title ILIKE '%X99%' OR title ILIKE '%E5-26%');")
    print(f"\nStep 6: X99 parts in listings...")
    print(f"  X99 listings in DB: {x99_listings}")
    
    # 7. Builds
    builds_total = pg("SELECT COUNT(*) FROM inv_builds;")
    print("Step 7: Build progress check...")
    print(f"  Total builds in system: {builds_total}")
    
    # Write report
    report_content = f"""# Deal Desk Daily Sweep Report — {today}

## Summary
- **Date:** {datetime.now().isoformat()}
- **API Status:** {len(deals)} listings accessible

## Tier Distribution
| Tier | Count |
|------|-------|
| Insane | {parts[0] if len(parts) > 0 else 0} |
| Steal | {parts[1] if len(parts) > 1 else 0} |
| Excellent Deal | {parts[2] if len(parts) > 2 else 0} |
| Good Deal | {parts[3] if len(parts) > 3 else 0} |
| Marginal | {parts[4] if len(parts) > 4 else 0} |
| Ungraded | {parts[5] if len(parts) > 5 else 0} |
| **Total** | {parts[6] if len(parts) > 6 else 0} |

## Inventory Audit
- Total items: {inv_total}
- Owned: {inv_owned}, Incoming: {inv_incoming}
- Stale (>60 days): {inv_stale}

## X99 Components
- Listings with X99/E5-26xx parts: {x99_listings}
- Tracked prices: {x99_count}

## Auto-Drop
- Below threshold candidates: {below_thresh}

## Builds
- Total builds in system: {builds_total}

---
Report generated automatically by Deal Desk
"""
    
    with open(report_path, "w") as f:
        f.write(report_content.strip())
    print(f"\nReport saved to: {report_path}")
    
    # Report via A2A
    report_body = f"Deal Desk Daily Sweep Complete\n\nTiers: {parts[0] if len(parts) > 0 else 0} Insane, {parts[1] if len(parts) > 1 else 0} Steal, {parts[2] if len(parts) > 2 else 0} Excellent Deal\nUngraded: {parts[5] if len(parts) > 5 else 0}\nInventory: {inv_total} items ({inv_owned} owned)\nX99 listings: {x99_listings}\nAPI: {len(deals)} deals accessible"
    
    print("Step 8: Reporting to meghan-alpha...")
    result = a2a("message/send", {
        "to": "meghan-alpha",
        "from": "dealdesk",
        "msg_type": "report",
        "payload": {"subject": "Daily Sweep Complete", "message": report_body}
    })
    if "error" in result:
        print(f"  A2A error: {result['error']}")
    else:
        print(f"  Reported to meghan-alpha via A2A hub")
    
    print("\n=== DAILY SWEEP COMPLETE ===")
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())