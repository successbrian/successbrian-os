#!/usr/bin/env python3
"""Quick probe: verify eBay Browse API endpoint health and spot-check flagged item IDs.

Exit codes:
  0 = endpoint healthy + all flagged itemIds are genuine 404s (truly ended)
  1 = token/endpoint problem, or some flagged items are still live

This script implements the three-step verification from pitfall #8 of the
dealsdesk-listing-monitor skill:
  1. Check token health via item_summary/search endpoint
  2. Spot-check each flagged item ID via GET /item/{itemId}
  3. Distinguish genuine 404 (ended) from 401/403 (auth) / 429 (rate limit) / 200 (live)
"""

import sys
import os
import urllib.request
import urllib.error
import json


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 verify_ebay_endpoint_health.py <itemId1> <itemId2> ...")
        print("  Each itemId should be a plain eBay item ID (no v1| prefix needed).")
        sys.exit(1)

    item_ids = sys.argv[1:]

    # Get token from environment
    token = os.environ.get("EBAY_API_TOKEN")
    if not token:
        print("ERROR: Set EBAY_API_TOKEN environment variable before running")
        sys.exit(1)

    # ── Step 1: Check token health via item_summary/search ──────────────────
    print("Step 1: Checking eBay API token health...")
    try:
        search_url = "https://api.ebay.com/buy/browse/v1/item_summary/search?q=test&limit=1"
        req = urllib.request.Request(search_url)
        req.add_header("Authorization", f"Bearer {token}")
        resp = urllib.request.urlopen(req, timeout=15)
        data = json.load(resp)
        total = data.get("total", 0)
        print(f"  Token valid — item_summary search returned {total} result(s)")
    except urllib.error.HTTPError as e:
        print(f"  Token invalid: HTTP {e.code} (401=bad auth, 403=forbidden)")
        sys.exit(1)
    except Exception as e:
        print(f"  Could not contact eBay endpoint: {e}")
        sys.exit(1)

    # ── Step 2: Spot-check flagged item IDs ─────────────────────────────────
    print(f"\nStep 2: Spot-checking {len(item_ids)} flagged item ID(s)...")
    ended = 0
    live = 0
    auth_err = 0

    for item_id in item_ids:
        try:
            item_url = f"https://api.ebay.com/buy/browse/v1/item/{item_id}"
            req = urllib.request.Request(item_url)
            req.add_header("Authorization", f"Bearer {token}")
            resp = urllib.request.urlopen(req, timeout=15)
            # If we get here, the item is live
            live += 1
            print(f"  {item_id}: LIVE (not ended) ⚠️")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                ended += 1
                print(f"  {item_id}: ended (404 — genuinely removed/ended) ✅")
            elif e.code in (401, 403):
                auth_err += 1
                print(f"  {item_id}: auth error HTTP {e.code} — token problem")
                # Cannot continue reliably if auth is broken
                sys.exit(1)
            elif e.code == 429:
                print(f"  {item_id}: rate limited (429) — try again later")
                # Count as indeterminate but don't fail
            else:
                print(f"  {item_id}: HTTP {e.code} — unexpected")
        except Exception as e:
            print(f"  {item_id}: error — {e}")

    # ── Step 3: Report & exit ───────────────────────────────────────────────
    print(f"\nResults: {ended} ended, {live} live out of {len(item_ids)} checked")

    if live > 0:
        print(f"WARNING: {live} flagged item(s) are still LIVE — not genuinely ended")
        print("The monitor's ended↔active classification may be wrong for these.")
        sys.exit(1)

    if ended == len(item_ids) and ended > 0:
        print("All flagged items are genuine 404s (truly ended) — monitor is accurate ✅")
        sys.exit(0)

    # Mixed or zero results
    print("Mixed/indeterminate results — review manually")
    sys.exit(1)


if __name__ == "__main__":
    main()