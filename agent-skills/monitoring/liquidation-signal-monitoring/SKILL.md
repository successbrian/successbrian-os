---
name: liquidation-signal-monitoring
description: "Use to monitor distress signals for hardware liquidation."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [liquidation, distress, sec-edgar, hn-algolia, neocloud, gpu, dealsdesk, monitoring]
    related_skills: [dealsdesk-ecosystem, financial-operations, daily-market-seo-research]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Liquidation Signal Monitoring

Monitor financial-distress signals across neoclouds (GPU-cloud providers) to time
the moment over-leveraged AI companies begin liquidating enterprise hardware onto
the secondary market. Built for the Deal Desk: the trigger to ramp eBay/B2B
liquidator monitoring is a tier-2/tier-3 neocloud bankruptcy or failed refinancing.

## The Trigger Sequence (Gemini forensic, Sep 2026)

Ordered leading indicators; lag from FIRST signal to hardware on eBay/liquidators
is 6-9 months (2-3 quarters; Ch11 freezes assets first):

1. GPU rental price cuts (leading)
2. Insider selling
3. Credit downgrade / CDS spread widening
4. Missed interest / technical default
5. Failed debt refinancing ("liquidity wall")
6. Fire-sale asset disposal (hardware actually hits the market)

## Signal Categories (severity base, in order)

`tier2_cloud_bankruptcy` (90) > `depreciation_trap` (85) > `debt_servicing_wall` (80)
> `insider_selling_talent_flight` (70) > `panic_pricing_pivot` (65)
> `duplicative_capacity_glut` (60) > `power_grid_ceiling` (55)
> `component_inventory_pileup` (55). Severity bands: >=80 critical, >=65 high,
>=50 medium, else low.

## Sources

- **HN Algolia** — free, no key. `https://hn.algolia.com/api/v1/search?tags=story`.
  Catches tech/neocloud news but MISSES debt-market stories (FT/Bloomberg).
- **SEC EDGAR** — free, machine-readable. Form 4 (insider) + Form 8-K (material
  events) for public neoclouds (CRWV, NBIS). See `references/sec-edgar-api.md`.

## Priority Watchlist

- **Big-3** (most over-leveraged): CoreWeave (CRWV), Nebius (NBIS), Lambda.
- **Tier-3** (early liquidators — flood the market first): Voltage Park,
  Together AI, RunPod, Crusoe Energy, GMI Cloud.

## Where Things Live

- Script: `/home/dealsdesk/scripts/liquidation_radar.py` (+ `test_liquidation_radar.py`)
- Table: `dealsdesk.liquidation_signals` (ecosystem_central; schema owned by postgres)
- Cron: `30 */6 * * *` as successbrian (`/etc/cron.d/sbos-script-runners`)
- Run: `python3 liquidation_radar.py [--dry-run|--selftest|--alert]`
- Verify: `python3 -m unittest test_liquidation_radar` (canonical)

## Pitfalls

- SEC submissions endpoint needs a 10-digit ZERO-PADDED CIK (unpadded -> 404).
- SEC requires a real `User-Agent` header (403 without); plain JSON, no gzip.
- Entity-only title matches (neocloud name, no distress keyword) are noise — the
  classifier DROPS them. Only flag when a distress keyword co-occurs.
- SEC Form 4 stream is granular (one per insider transaction); enable `--alert`
  only with a volume/aggregation threshold or it spams Telegram.
- Do NOT trust hardcoded n8n REST API keys in older skill references — they 401.
  Retrieve live via `ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT * FROM user_api_keys;"'`.

## Key Facts (Sep 2026)

- CoreWeave: $12.9B pre-IPO debt commitments (NOT $21-27B), D/E 5.53, 2025
  technical defaults on a $7.6B Blackstone facility, $2.6B loan restructured
  Aug 2026, active insider selling Sep 10 2026. Microsoft anchor; "key clients"
  = 65% of $2.58B quarterly revenue.
- Used H100 80GB = $15-28k (60-70% of new); burst-scenario residual 15-25% of MSRP;
  collateral shortfall gap ~46% (bank books 66% vs real 20% flooded).
