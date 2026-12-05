# Deal Desk Daily Sweep — Aug 30, 2026 Verification

## Critical Finding: Pre-run Output ≠ Actual Execution

A pre-run script claimed:
- "Reported to meghan-alpha via A2A" → **ZERO messages in DB**
- "Active: 903" → **Actual: 1,010** (`status='active'` column)
- "Below 10% threshold (active): 36" → **Actual: 1,529** (wrong filter applied)

**Lesson:** Script stdout/stderr is not authoritative. Always verify against live DB queries.

## Active Listings Discrepancy Explained

The `marketplace_listings` table has both an `archived` boolean and a `status` text column:
- `archived = false` → 32,607 rows
- `status = 'active'` → 1,010 rows (what the sweep actually reports as "active")
- `status = 'dropped'` → 35,391 rows

The sweep uses `status='active'` (not `archived=false`) for its "Active" count. The 1,529 below-threshold count used `discount_pct < 10` without properly filtering out `archived=true` listings, producing a misleading number.

## Deal Desk Cron Schedule (Verified Aug 30, 2026)

| Job | Schedule | Last Run | Status |
|-----|----------|----------|--------|
| dealsdesk-daily-sweep | `0 7 * * *` (7 AM CDT) | Aug 29 07:22 | pending today |
| dealsdesk-daily | `0 12 * * *` (12 PM CDT) | Aug 29 12:12 | pending today |
| dealsdesk-4hr-grader | `0 */4 * * *` (every 4h) | Aug 30 05:49 | ok |
| dealsdesk-ritual-30min | `*/30 * * * *` | Aug 30 06:00 | ok |
| jawa.gg daily scrape | `0 6 * * *` (6 AM CDT) | Aug 29 06:26 | pending today |

**Note:** `dealsdesk-daily` (12 PM) is the LLM-powered comprehensive sweep, NOT the 6 AM slot. The 6 AM "daily sweep" slot is `jawa.gg daily scrape`.

## A2A Message Topics (must use valid FK)

Valid topics in `altair.a2a_topics`:
- `intel` — market intelligence, pricing data (use for deal desk reports)
- `tasks` — task assignments
- `alerts` — critical infrastructure
- `fleet-status` — agent health

Never use freeform topic strings — FK constraint will reject them.

## Price History Freshness (Aug 30, 2026)

`sourcing_price_history`: 863 total | 611 fresh (<7d) | 252 stale (>7d)

`price_snapshot_log` (Aug 30): only 6 entries — script ran but many SKUs hit eBay rate limits.

The `daily_price_snapshot_cron.py` wrapper calls `/home/dealsdesk/scripts/price_historian_sweep_daily.py --json`. Timeout: 1500s (25 min).

**Known rate-limited SKUs:** CABLE-* (all 9 cable variants), GPU-RX580-8GB, GPU-RX590-8GB. These fail with "RATE LIMITED at offset 0, stopping" — non-fatal.

## Hermes Profile Audit (Aug 30, 2026)

28 active profiles checked for `fallback_providers` format. **All 28 = OK_DICT_LIST** (correct YAML list of dicts). The string-not-list bug from Aug 25 is resolved fleet-wide.

9 "missing" profile directories from prior memory are **stub directories with no config.yaml and no jobs.json** — they don't have cron jobs and aren't active. Not a gap.
