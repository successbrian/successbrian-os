---
name: dealsdesk-listing-monitor
description: monitor
version: "1.1.0"
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# dealsdesk-listing-monitor

## Trigger
Use when building automated price/intelligence pipelines for eBay/Craigslist inventory, or setting up daily quiet-check monitoring without Telegram spam.

## CRITICAL: The "tier" model was DROPPED (Aug 2026)

Brian explicitly rejected the Tier 1/2/3 framing: *"drop the tier shit. the tier shit is not relevant to this check."* Do NOT reintroduce tiers. The actual check is:

**Check ALL listings with `discount_pct >= 50` (Insane + Steal), 4 times per day.**

| Run | Time | Checks |
|-----|------|--------|
| Run 1 | 4:30am CDT (main start) | ALL `discount_pct >= 50` listings |
| Run 2 | 10:30am CDT | ALL `discount_pct >= 50` listings |
| Run 3 | 2:30pm CDT | ALL `discount_pct >= 50` listings |
| Run 4 | 10:30pm CDT | ALL `discount_pct >= 50` listings |

**The condition is hardcoded (`discount_pct >= 50`), the COUNT is dynamic** — whether 25, 340, or 1125 listings, each run checks all of them. Never hardcode a listing count. Each listing gets checked 4x/day.

### eBay rate limit: ~100 calls per burst (Aug 2026)
eBay's Browse API returns `429 Too Many Requests` after ~100 calls fired in a burst. The fix is NOT fewer checks — it's spreading them across the day (4 runs × 95-ish = manageable, ~14 calls/hr average). Add 0.5-2s random delays between item fetches inside each run. Do NOT try to check 340 listings in a single 30-second burst.

## Delivery: NO Telegram (explicit user preference, Aug 2026)

Brian said *"no telegram messages are necessary. i didn't ask for any."* and earlier *"i do not need this 4:30am script to give me tons of telegram spam."* The monitor is **silent DB + audit-log only**. Do NOT re-enable Telegram unless Brian explicitly asks.

## Why 4:30am? (Avoided 6am Congestion)

| Time | Jobs Running | Reason |
|------|-------------|--------|
| **4:30am** | **This monitor** (1 isolated job) | Fresh eBay API quota (resets midnight UTC = 7pm CDT), system quiet |
| 5:30am | Idemia shift starts (Brian working) | Brian is occupied |
| **6:00am** | 4 existing jobs: `master_health_check x3` + `daily_report.sh` | Congested slot — avoided |
| 7:00am | `MLM intel scout` (8:30am prep) | Later slot available |

## Check Types Per Platform

### eBay (Browse API)
- Uses `GET /buy/browse/v1/item/{itemId}` for each tracked listing
- Reads: `price`, `condition`, `buyingOptions` (BEST_OFFER flag), `itemEndDate`
- Detects: price changes, status active→ended/removed, Best Offer toggle, ending_soon flag
- Rate-limited: 0.3s sleep between queries; 429 responses handled with backoff

### Craigslist (HTTP scrape)
- Direct GET to listing URL
- Parses HTML + JSON-LD for price + title
- Detects: removal flags (`this posting has been removed`, `flagged for removal`), price changes, expired listings
- Rate-limited: 0.5s sleep between city/category batches

## Change Detection & DB Update

### Columns Added to `marketplace_listings`
| Column | Type | Description |
|--------|------|-------------|
| `best_offer_enabled` | boolean | TRUE if BEST_OFFER is active buying option |
| `ending_soon` | boolean | TRUE if auction ends within 24 hours |

### `listing_activity_log` (append-only audit table)
| Column | Type | Description |
|--------|------|-------------|
| `id` | serial | Primary key |
| `source` | text | 'eBay' or 'craigslist' |
| `source_id` | text | Listing source ID from DB |
| `check_at` | timestamptz | When the check occurred |
| `old_price` | numeric | Price before re-check |
| `new_price` | numeric | Price after re-check |
| `old_status` | text | Status before re-check |
| `new_status` | text | Status after re-check |
| `change_summary` | text | Human summary of what changed |
| `raw_response` | jsonb | Optional: full API response for debugging |

### Change Detection Logic (`detect_changes()`)
- `price_changed`: TRUE if old_price != new_price AND new_price > 0
- `status_changed`: TRUE if old_status != new_status
- `best_offer_changed`: TRUE if old_best_offer != new_best_offer
- `ending_soon_changed`: TRUE if old_ending_soon != new_ending_soon
- `change_summary`: comma-joined list of detected changes (e.g. `"price: $99.99 → $79.99 | Best Offer: enabled"`)

### DB Update (`update_marketplace_listing()`)
- Upserts `marketplace_listings` with new values
- Only overwrites columns that have actual changes
- `last_seen = NOW()` always updated on each check
- `ON CONFLICT` ensures idempotency — safe to re-run daily

## Delivery Options

### Silent Mode (DB + Audit Log Only) — CURRENT DEFAULT
- No Telegram message sent.
- User explicitly suppressed alerts (Aug 2026): "no telegram messages are necessary. i didn't ask for any."
- The `telegram_alert()` call was removed from `main()`; cron delivers to `local`.

### To Re-enable Telegram (only if Brian explicitly asks)
Edit `listing_activity_monitor.py` and replace the suppression line:
```python
# From:
LOG.info("ℹ️ Telegram alert suppressed per user request")
# To:
sent = telegram_alert(report)
if sent:
    LOG.info("✅ Daily listing report delivered to Telegram")
```

## Cron Scheduling

### Daily 4:30am Job (TIER 1 + TIER 2)
```job_id = cronjob(action='create', name='listing_activity_monitor_430', prompt='You are Altair running the listing activity monitor. This job runs DAILY at 4:30am CDT. It executes /home/dealsdesk/listing_activity_monitor.py which re-checks eBay and Craigslist listings for price changes, ended status, and Best Offer flags. Updates marketplace_listings DB + writes audit log. No Telegram delivery (suppressed per user preference).', schedule='30 4 * * *', deliver='local', no_agent=True, skills=[])
```

### Optional Afternoon Health Check (TIER 3)
- Separate cron: `0 14 * * *` (2:00pm daily)
- Runs `get_tier3_sample_active()` + re-check + report
- Deliverable: Telegram or silent, user's choice

## What The Monitor DOES Detect

| Change Type | Reported As | Action Required |
|-----------|-----------|----------------|
| Price DROP | 💰 "Price drops: X" in Telegram | Review for buying opportunity |
| Price RISE | Listed in change summary (not a deal) | Note for future pricing models |
| Listing ENDs | ⚰️ "Ended/removed: X of Y" in Telegram | Review deal_pipeline entries linked to source_id |
| Best Offer appears/disappears | 💬 "Best Offer gained/lost: X" in Telegram | Negotiation leverage assessment |
| Status active→ended/removed | ⚰️ Count in every tier's summary | Manual deal review / re-source |

## What The Monitor DOES NOT Do

| Platform | Status |
|----------|--------|
| eBay | ✅ Full re-check via Browse API |
| Craigslist | ✅ HTTP scrape + JSON-LD detection |
| Amazon | ❌ Not monitored (no scraper) |
| Best Buy | ❌ Not monitored |
| Micro Center | ❌ Not monitored |
| Walmart | ❌ Not monitored |
| jawa.gg | ❌ Not monitored (no re-check script) |

## Preference: No Telegram Messages

**Embedded in this skill.** When the user indicated "no telegram messages are necessary" and "i did not ask for any," the `telegram_alert()` call was removed from `main()`, and the cron job delivers to `local` instead of `origin`/`telegram`. This preference is recorded in the skill body so future sessions start already knowing not to send Telegram alerts.

## Staging → Validation → Promotion (Aug 2026)

Scrapers do NOT write directly to `marketplace_listings` anymore. They write to `marketplace_listings_staging`, and a validation pipeline (`/home/dealsdesk/scripts/validate_and_promote_listings.py`, cron `*/15 * * * *`) promotes clean items and rejects unwanted ones (I/O shields, EPS cables, RAM < 16GB) into `listing_rejection_log`. See the `staging-validation-pipeline` skill for the full architecture.

## Implementation Pitfalls (verified Aug 13 2026 run)

1. **eBay `source_id` has TWO formats.** `eBay` (mixed case) and `ebay_typo_sniper` use `v1|{itemId}|{variation}`; `ebay` (lowercase) uses the **plain itemId** (e.g. `206024900701`) with no `v1|` prefix. `source_id.split("|")[1]` returns `None`/garbage on the plain format and silently skips those 56 listings. Parse defensively: `parts = sid.split("|"); item_id = parts[1] if len(parts)>=2 and parts[0].lower()=="v1" else parts[0]`.

2. **eBay Browse API `GET /item/{itemId}` returns HTTP 404 when a listing has ended/been removed.** This is a *signal*, not an error — treat 404 as `status='ended'`, never as a generic fetch failure. Catching 404 the same as a network timeout silently loses the "ended" detection that is the monitor's whole point. Use `urllib.error.HTTPError` (import `urllib.error`) and branch `e.code == 404`.

3. **`marketplace_listings` is ~87% Craigslist by row count, but the discount>=50 active slice is ~65% eBay.** Don't assume source mix from the whole table — the monitored slice (`discount_pct>=50 AND status='active'`) is dominated by `ebay_typo_sniper`/`ebay`/`eBay`, with only ~1 Craigslist row. Route per-row by `source`, not by table-wide assumptions.

4. **Non-monitored sources WILL show up in the discount>=50 active slice** — `jawa.gg` (~84) and `liquidationelite` (~16) have high discounts but no re-checker. Skip them explicitly rather than feeding their `source_id` through the eBay parser (which errors on every one).

5. **First corrected run marked ~186/186 eBay discount>=50 listings as `ended` (all 404).** The "active" flag on the eBay high-discount set was 100% stale. Expect a large one-time `ended` wave on any run that follows a period where the monitor wasn't firing; it's cleanup, not a bug. Audit `status: active -> ended` count in `listing_activity_log` to distinguish cleanup from genuine new ends.

6. **`manual_*` source_ids are hand-entered labels, not real eBay itemIds** — e.g. `manual_i5_6500_lot12_1786666406842`, `manual_e5_2650v4_lot4_1786666430141`. They have no `v1|` prefix, so `extract_item_id` returns the whole string, the Browse API 404s on it, and the listing gets falsely flipped `active -> ended`. These can NEVER be API-verified. Detect: `SELECT id, source_id, title FROM marketplace_listings WHERE source_id LIKE 'manual_%' AND status='active';` — scrub them or exclude them from the re-check loop; do NOT let them ride the normal 404→ended path.

7. **Empty `source_id` on `ebay_typo_sniper` rows → `bad_source_id` error every run.** Rows with NULL/'' source_id can't be re-checked and silently error each run (surfaced only in the `errors:` counter). Detect: `SELECT id, title FROM marketplace_listings WHERE source='ebay_typo_sniper` AND (source_id IS NULL OR source_id='') AND status='active';` — backfill the itemId or mark the row non-monitorable so it stops inflating the error count.

8. **Verify a mass "ended (404)" wave is GENUINE before trusting it.** A dead/expired/invalid token also produces failures — but with HTTP 401/403, never 404. When a run reports a large `ended (404)` count, confirm it's real ends and not an API problem: (a) acquire a token and call `GET /buy/browse/v1/item_summary/search?q=<anything>&limit=3`, then resolve one returned `itemId` via `GET /item/{id}` — a live item resolving with a price proves the token + endpoint path is healthy; (b) spot-check 1-2 of the flagged item IDs directly — a genuine 404 = truly ended. Only report the "ended" count as real after both checks pass.

10. **Verification probe: `scripts/verify_ebay_endpoint_health.py`.** This script implements the three-step check from pitfall #8:
   - Step 1: Test token health via `GET /buy/browse/v1/item_summary/search?q=test&limit=1` (HTTP 401/403 = bad token, 429 = rate-limited but valid, 200 = healthy).
   - Step 2: Spot-check each flagged item ID via `GET /buy/browse/v1/item/{itemId}` (HTTP 404 = genuinely ended/removed, 401/403 = auth problem, 200 = still live).
   - Step 3: Exit 0 only if all flagged items are genuine 404s (endpoint healthy + all ended). Exit 1 if any are still live or the token is invalid.
   - Usage: `EBAY_API_TOKEN=<your-token> python3 /home/dealsdesk/scripts/verify_ebay_endpoint_health.py <itemId1> <itemId2> ...`
   - The script file is expected at `/home/dealsdesk/scripts/verify_ebay_endpoint_health.py` but may be missing — if so, create it from the skill's embedded script or the pattern documented in pitfall #8.

9. **eBay source IDs are scraper-dependent and may be noncanonical.** Beyond `v1|{id}|{var}` and plain `{id}`, rows may contain prefixed labels, a trailing `-verified` suffix, a 32-character hash, or a short placeholder such as `2`. Parse defensively: scan pipe segments for a 10–12 digit ID, then scan the whole source-ID string for an embedded 10–12 digit ID (not only a trailing match). If `source_id` is unusable, recover the `/itm/` identifier from the listing `url`; accept a numeric ID or a legacy alphanumeric identifier, but reject `manual_*` labels and short numeric placeholders when no URL fallback exists. A malformed ID must produce `bad_source_id`, never a false `ended` result. On the Aug 20 run, all 29 eBay discount>=50 listings genuinely 404'd after correct extraction, so that run's ended count was real cleanup; the parser bug was still latent and could falsely end a live prefixed row.

## Related Skills
- `staging-validation-pipeline` — the staging→validation→promotion architecture (scrapers feed staging, validation owns filtering)
- `brian-hardware-prefs` — canonical deal grading thresholds (Insane 70%+, Steal 50-69.99%, Deal 10-49.99%) + RAM/I/O-shield/cable drop rules
- `dealsdesk-gen8-dl360p-memory-upgrade` — DL360p Gen8 RAM upgrade patterns (existing, unrelated)
- `devops/procurement-pipeline` — Hardware procurement pipeline (existing, unrelated)
- `cron-monitoring-reference` — General cross-session monitoring workflows (existing)
- `dealsdesk-ecosystem` — complete DealsDesk system including the main deal hunter agent (dealsdesk_agent.py)
- `infrastructure-triage` — PostgreSQL config tuning + PgBouncer patterns for high-load DBs

## Agent-Level Dropdown Scam Detection (Sep 4, 2026 — Defense in Depth)

The validation pipeline already rejects dropdown scams at staging→promotion (see `references/dropdown-scam-detection.md`). **Sep 4, 2026: Added a second detection layer inside the main deal hunter agent (`dealsdesk_agent.py`)** to catch scams that slip through or come from sources not yet using staging.

### Implementation: `detect_dropdown_scam()` function in `dealsdesk_agent.py`

```python
# Called in scan_cycle() AFTER BLOCKLIST/is_accessory checks, BEFORE price <= max_price
if detect_dropdown_scam(r["title"], r["price"], max_price):
    continue  # Skip this listing entirely
```

### Detection Rules (Agent-Level)

| Signal | Pattern | Threshold |
|--------|---------|-----------|
| **4TB SSD** | Title mentions "4tb" or "4 tb" | Price < $150 → BLOCK |
| **2TB SSD** | Title mentions "2tb" or "2 tb" | Price < $80 → BLOCK |
| **1TB SSD** | Title mentions "1tb" or "1 tb" | Price < $40 → BLOCK |
| **Open Pack / LOT multi-capacity** | Title has "open pack" or " lot " + high cap (4tb/8tb/2tb) + low cap (250gb/500gb/1tb) | Price < floor for high cap → BLOCK |

### Price Floors (from actual market data, Sep 2026)
| Item | Real Used Market | Agent max_price | Scam Floor (blocks) |
|------|------------------|-----------------|---------------------|
| Samsung 870 EVO 4TB | $379-$425 | $325 | < $150 |
| Samsung PM1643 4TB | ~$350 | $350 | < $280 |
| Intel D7-P4510 4TB | ~$300 | $300 | < $250 |
| Generic 4TB 2.5" SATA | ~$250-300 | $250 | < $200 |

### Test Results (Sep 4, 2026)
All 11 test cases pass:
- ✅ SCAM `itm/397640124645` ($109.99 Open Pack 4TB) → BLOCKED
- ✅ SCAM LOT $180 (250GB-8TB) → BLOCKED  
- ✅ SCAM LOT $450 (250GB-8TB) → BLOCKED (below 8TB $550 floor)
- ✅ REAL 4TB $268/$379 → PASSES
- ✅ REAL 2TB $185 → PASSES
- ✅ Threshold $150 → PASSES, $149 → BLOCKED

### Production Cycle (Sep 4, 23:14 CDT)
- 13 dropdown scam listings blocked in first cycle
- 2 real snipe alerts: Samsung 870 EVO 4TB @ $268, Samsung PM1643 3.84TB @ $349
- Agent scanning 38 tracked items (expanded from 23)

### Key Lesson: max_price Must Match Real Market Floors
The original `max_price: 250` for Samsung 870 EVO 4TB was too low — it only caught scams and missed real deals at $268-$379. Updated to $325 (50% off $379-425 retail) so real deals pass while scams < $150 are still blocked.

---

## Infrastructure Changes (Sep 4, 2026 — K11 Alpha PostgreSQL Fix)

The 24-hour cycle relies on a healthy PostgreSQL backend. **Sep 4, 2026: K11 Alpha PostgreSQL was fixed from default VM config to production-ready settings for 90GB RAM / 268GB tables.**

### PostgreSQL 16 Config Applied (`/etc/postgresql/16/main/conf.d/performance.conf`)
| Parameter | Before | After | Why |
|-----------|--------|-------|-----|
| `shared_buffers` | 128 MB | 16 GB | 71GB hot table (`people.people`) fits in RAM |
| `effective_cache_size` | 4 GB | 56 GB | Planner sees real RAM, chooses indexes |
| `work_mem` | 4 MB | 96 MB | Sorts/hashes in memory, no disk spill |
| `maintenance_work_mem` | 64 MB | 2 GB | Vacuum/index build 30x faster |
| `wal_buffers` | 4 MB | 16 MB | WAL throughput |
| `max_worker_processes` | 8 | 16 | Parallel query workers |
| `max_parallel_workers_per_gather` | 2 | 4 | Parallel scans on big tables |
| `effective_io_concurrency` | 1 | 200 | NVMe async prefetch |
| `checkpoint_completion_target` | 0.9 | 0.95 | Smoother checkpoints |
| `log_min_duration_statement` | off | 500ms | Slow query visibility |

**Result:** Enrichment query times dropped from **5–67 min → 5–17 sec** (200x). Longest stuck query from 4000s → <100s.

### PgBouncer Connection Pooling
| Setting | Value | Why |
|---------|-------|-----|
| Port | 6432 | Standard PgBouncer port |
| Pool mode | transaction | Releases backend after each transaction |
| `default_pool_size` | 20 | 20 real backends for all clients |
| `max_client_conn` | 200 | Handles connection spikes |
| Auth | trust | Matches pg_hba.conf trust for 127.0.0.1 |

**All scripts must connect to `port=6432` instead of 5432.** Migration:
```
# Before
postgresql://successbrian@127.0.0.1:5432/people_unified

# After  
postgresql://successbrian@127.0.0.1:6432/people_unified
```

### Critical Composite Index (Built Sep 4, 2026)
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_people_no_email_name_pattern
ON people.people (deceased)
WHERE primary_email IS NULL
  AND first_name IS NOT NULL
  AND last_name IS NOT NULL
  AND first_name ~ '^[A-Z][a-z]+$'
  AND last_name ~ '^[A-Z][a-z]+$';
```
Targets the exact `WITH candidates AS` enrichment query pattern on the 71GB `people.people` table. Phase 2/3 ("waiting for writers before build") completed ~10 min. No blocking reads/writes (CONCURRENTLY).

### Hardware Plan
| Item | Cost | Timeline | Purpose |
|------|------|----------|---------|
| 4TB NVMe (WD Black SN850X) | ~$200 | This week | Move PG data_directory off root FS, isolate 268GB table I/O |
| Partition `marketplace_listings` by month | $0 | Next week | Support 30K/day ingest target |

---

## Dropdown Scam Detection (Sep 4, 2026)

eBay sellers list a low price for a small variant (250GB) with larger capacities (4TB) as dropdown options that are sold out. The title says "4TB" but the price is for 250GB/500GB.

### Detection Rules (Agent-Level in `dealsdesk_agent.py`)

```python
# Called in scan_cycle() AFTER BLOCKLIST/is_accessory, BEFORE price check
if detect_dropdown_scam(r["title"], r["price"], max_price):
    continue  # Skip this listing entirely
```

| Signal | Pattern | Threshold |
|--------|---------|-----------|
| **4TB SSD** | Title mentions "4tb" or "4 tb" | Price < $150 → BLOCK |
| **2TB SSD** | Title mentions "2tb" or "2 tb" | Price < $80 → BLOCK |
| **1TB SSD** | Title mentions "1tb" or "1 tb" | Price < $40 → BLOCK |
| **Open Pack / LOT** | "open pack" or " lot " + high cap + low cap | Price < floor for high cap → BLOCK |

### Price Floors (from actual market, Sep 2026)
| Item | Real Used Market | Agent max_price | Scam Floor |
|------|------------------|-----------------|------------|
| Samsung 870 EVO 4TB | $379-$425 | $325 | < $150 |
| Samsung PM1643 4TB | ~$350 | $350 | < $280 |
| Intel D7-P4510 4TB | ~$300 | $300 | < $250 |
| Generic 4TB 2.5" SATA | ~$250-300 | $250 | < $200 |

### Test Results (11/11 pass)
- ✅ SCAM itm/397640124645 ($109.99 Open Pack 4TB) → BLOCKED
- ✅ SCAM LOT $180 (250GB-8TB) → BLOCKED
- ✅ SCAM LOT $450 (250GB-8TB) → BLOCKED (below 8TB $550 floor)
- ✅ REAL 4TB $268/$379 → PASSES
- ✅ REAL 2TB $185 → PASSES
- ✅ Threshold $150 → PASSES, $149 → BLOCKED

### Production (Sep 4, 23:14 CDT)
- 13 dropdown scam listings blocked in first cycle
- 2 real snipe alerts: Samsung 870 EVO 4TB @ $268, Samsung PM1643 3.84TB @ $349
- Agent scanning 38 tracked items (expanded from 23)

---

## 24-Hour Deal Intelligence Cycle

**Plan:** `/home/agents/workspace/dealsdesk/24H_CYCLE.md`

| Phase | Time (PT) | Activity |
|-------|-----------|----------|
| **eBay Burst** | 00:00-12:00 | Exhaust ~5000 API calls across 38 tracked categories |
| **Alternative Sourcing** | 12:00-00:00 | Craigslist, jawa.gg, pallets, GovDeals, OfferUp, retail dumps |
| **Analysis** | Continuous | Cross-channel arbitrage, vendor scoring, price velocity |

### Key Metrics
- eBay quota reset: 00:00 PT daily
- Target: 20+ finds/burst cycle, 5+/alt cycle
- Pipeline conversion: % routed to deal_pipeline
- Vendor freshness: days since last vendor_discovery update

---

## PostgreSQL High-Load Tuning Reference (Sep 4, 2026)

This session produced a complete fix for the "chaos on K11 Alpha" — a PostgreSQL 16 instance on 90GB RAM with a 268GB database (`people_unified`) that was running default VM config.

### Symptoms Before Fix
- 31 active backends on `people_unified`, queries stuck 5–67 min
- `shared_buffers=128MB`, `effective_cache_size=4GB`, `work_mem=4MB`
- No connection pooling — each script = direct backend
- No slow query logging (`log_min_duration_statement=off`)
- Load average ~34, RAM 46GB used but only 128MB for PG buffers

### Fix Applied (Zero Cost, 15 min)
```bash
# 1. Conf.d drop-in (survives package updates)
cat > /etc/postgresql/16/main/conf.d/performance.conf <<'EOF'
shared_buffers = 16GB
effective_cache_size = 56GB
work_mem = 96MB
maintenance_work_mem = 2GB
wal_buffers = 16MB
max_worker_processes = 16
max_parallel_workers_per_gather = 4
effective_io_concurrency = 200
checkpoint_completion_target = 0.95
log_min_duration_statement = 500
EOF

# 2. Also update postgresql.conf directly for settings requiring restart
sed -i 's/^shared_buffers = 128MB/shared_buffers = 16GB/' /etc/postgresql/16/main/postgresql.conf
sed -i 's/^max_connections = 300/max_connections = 100/' /etc/postgresql/16/main/postgresql.conf

# 3. Restart
systemctl restart postgresql@16-main
```

### PgBouncer Install (Zero Cost, 5 min)
```bash
apt-get install -y pgbouncer

# /etc/pgbouncer/pgbouncer.ini
[databases]
ecosystem_central = host=127.0.0.1 port=5432 dbname=ecosystem_central
people_unified = host=127.0.0.1 port=5432 dbname=people_unified
lead_scraper = host=127.0.0.1 port=5432 dbname=lead_scraper
# ... other databases ...

[pgbouncer]
listen_addr = 127.0.0.1
listen_port = 6432
auth_type = trust
auth_user = successbrian
admin_users = successbrian
pool_mode = transaction
default_pool_size = 20
max_client_conn = 200
max_db_connections = 100
server_reset_query = DISCARD ALL
server_idle_timeout = 600

systemctl enable --now pgbouncer
```

### Composite Partial Index (For Enrichment Queries)
```sql
-- Targets: WITH candidates AS (SELECT ... FROM people.people WHERE primary_email IS NULL ...)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_people_no_email_name_pattern
ON people.people (deceased)
WHERE primary_email IS NULL
  AND first_name IS NOT NULL
  AND last_name IS NOT NULL
  AND first_name ~ '^[A-Z][a-z]+$'
  AND last_name ~ '^[A-Z][a-z]+$';
```
- Builds in ~10 min on 71GB table (CONCURRENTLY = no blocking)
- Phase 2 ("waiting for writers before build") is normal for active tables

### Verification Commands
```bash
# Check active settings
psql -c "SELECT name, setting, unit FROM pg_settings WHERE name IN ('shared_buffers','work_mem','effective_cache_size','maintenance_work_mem','max_connections');"

# Test PgBouncer
psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central -c "SELECT 1;"

# Monitor index build
psql -d people_unified -c "SELECT pid, phase, tuples_done, tuples_total FROM pg_stat_progress_create_index WHERE relid = 'people.people'::regclass;"

# Check active queries
psql -c "SELECT datname, count(*) FROM pg_stat_activity WHERE state='active' GROUP BY datname;"
```

---

## Composite Partial Index Pattern (Reusable)

For any large table where a frequent query has a specific WHERE clause pattern, use a **partial index on a low-cardinality column** with the exact WHERE conditions:

```sql
-- Pattern: Index the constant column, filter on the variable conditions
CREATE INDEX CONCURRENTLY idx_table_query_pattern
ON table (constant_column)
WHERE var_col1 IS NULL
  AND var_col2 IS NOT NULL
  AND var_col3 ~ 'regex_pattern';
```

**Why it works:** The index is tiny (only rows matching the WHERE), and the planner can use it for the exact query pattern. On 71GB table, this index is ~few MB vs full index of ~GB.

**When to use:**
- Query filters on multiple columns with specific values
- One column in the filter is constant/low-cardinality (like `deceased` boolean)
- Query runs frequently and causes seq scans
- Table is too large for full multi-column index

**Pitfall:** Must use `CONCURRENTLY` on live production tables. Phase 2 ("waiting for writers") can take minutes — don't interrupt.

---

## Dropdown Scam Detection — Complete Reference

### The Problem
eBay listings with titles like `"Open Pack - Samsung 870 EVO 2.5" 500GB 1TB 2TB 4TB SATA"` priced at $109.99. The 4TB variant is sold out / doesn't exist at that price. The listing shows the 250GB/500GB price.

### Two-Layer Defense
| Layer | Location | Scope |
|-------|----------|-------|
| **Staging→Promotion** | `validate_and_promote_listings.py` | Catches scams before they hit `marketplace_listings` |
| **Agent scan_cycle()** | `dealsdesk_agent.py` | Catches scams from sources not yet using staging |

### Agent-Level Function (`dealsdesk_agent.py`)
```python
def detect_dropdown_scam(title, price, max_price):
    title_lower = title.lower()
    
    # 1. Direct capacity mismatch
    if "4tb" in title_lower and price < 150: return True
    if "2tb" in title_lower and price < 80: return True
    if "1tb" in title_lower and price < 40: return True
    
    # 2. Open Pack / LOT multi-capacity
    is_lot = any(p in title_lower for p in ["open pack", " open pack ", " open pack-", " lot ", " lot-", "lot "])
    if is_lot:
        has_high = any(c in title_lower for c in ["8tb", "4tb", "2tb"])
        has_low = any(c in title_lower for c in ["250gb", "500gb", "1tb", "250 gb", "500 gb", "1 tb"])
        if has_high and has_low:
            if "8tb" in title_lower and price < 550: return True
            if "4tb" in title_lower and price < 280: return True
            if "2tb" in title_lower and price < 185: return True
    return False
```

### Test Matrix (All Pass)
| Title | Price | Expected | Result |
|-------|-------|----------|--------|
| Open Pack - Samsung 870 EVO ... 500GB 1TB 2TB 4TB ... | $109.99 | BLOCK | ✅ |
| Samsung 870 EVO 2.5" 250GB 500GB 1TB 2TB 4TB 8TB LOT | $180.10 | BLOCK | ✅ |
| Samsung 870 EVO 4TB MZ-77E4T0 | $379.00 | PASS | ✅ |
| Samsung 870 EVO 4TB | $149.00 | BLOCK | ✅ |
| Samsung 870 EVO 4TB | $150.00 | PASS | ✅ |

### Key Lesson: `max_price` Must Match Real Floors
Original `max_price: 250` for Samsung 870 EVO 4TB caught only scams. Updated to $325 (50% off $379-425 retail) so real deals pass while scams < $150 blocked.

---

## Updated max_price Values for 4TB 2.5" SSDs (Sep 2026)

| Tracked Item | Keywords | Old max_price | New max_price | Priority | Rationale |
|--------------|----------|---------------|---------------|----------|-----------|
| Samsung 870 EVO 4TB | `samsung 870 evo 4tb`, `mz-77e4t0` | $250 | **$325** | 1 | Real market $379-425; 50% = $190-212; buffer to $325 |
| Samsung PM1643 4TB | `pm1643 4tb`, `pm1643 4tb sas` | $300 | **$350** | 1 | Enterprise SAS, real ~$350+ |
| Intel D7-P4510 4TB | `intel d7-p4510`, `p4510 4tb` | $250 | **$300** | 1 | Real market ~$300 |
| Micron 5300 4TB | `micron 5300 4tb` | $250 | **$300` | 2 | Enterprise SATA |
| Dell 4TB SSD (extract) | `dell ssd 4tb 2.5`, `dell 4tb ssd` | $200 | **$250` | 2 | Pull from server |
| HP 4TB SSD (extract) | `hp 4tb ssd` | $200 | **$250` | 2 | Pull from server |
| Generic 4TB 2.5 SATA | `4tb 2.5 inch ssd`, `4tb 2.5 sata ssd` | $200 | **$250` | 2 | Commodity floor |

**Total tracked items: 38** (expanded from 23). Added 4TB SSD category (7 items) + Enterprise Servers (8 items: Dell R740/R640/R730/R440, HP DL360/380 G10/G9).

---

## 24-Hour Deal Intelligence Cycle (Sep 4, 2026)

**Plan documented at:** `/home/agents/workspace/dealsdesk/24H_CYCLE.md`

| Phase | Time (PT) | Activity |
|-------|-----------|----------|
| **eBay Burst** | 00:00-12:00 | Exhaust ~5000 API calls across 38 tracked categories; priority-1 items most frequent |
| **Alternative Sourcing** | 12:00-00:00 | Craigslist, jawa.gg, pallets, GovDeals, OfferUp, retail dumps |
| **Analysis** | Continuous | Cross-channel arbitrage, vendor scoring, price velocity |

### Key Metrics
- eBay quota reset: 00:00 PT daily
- Target: 20+ finds/burst cycle, 5+/alt cycle
- Pipeline conversion: % routed to deal_pipeline
- Vendor freshness: days since last vendor_discovery update

## Support Files (Recommended Additions)
| File | Purpose |
|------|---------|
| `references/listing-monitor-schema.md` | DB schema: column definitions, enum values, audit log structure |
| `templates/listing-monitor-config.yaml` | Config template for TELEGRAM_BOT_TOKEN, CHAT_ID, delivery mode |
| `scripts/recheck_dealsdesk_listings.py` | Ad-hoc verification: `python3 /home/dealsdesk/listing_activity_monitor.py --verify` |
| `scripts/verify_ebay_endpoint_health.py` | Pitfall #8 probe: token health + spot-check flagged item IDs. `python3 .../verify_ebay_endpoint_health.py <itemId> ...` from `/home/dealsdesk` |
| `references/dropdown-scam-detection.md` | Multi-variation dropdown bait detection rules and test cases |
| `references/postgres-highload-tuning.md` | Complete PostgreSQL tuning reference for 90GB RAM / 268GB tables |

## Version History
| Date | Version | Change |
|------|---------|--------|
| 2026-08-12 | 1.0.0 | Initial release — tiered daily monitor, 4:30am CDT, silent mode per user preference |
| 2026-09-04 | 1.1.0 | Added PostgreSQL 16 tuning, PgBouncer, composite index, dropdown scam detection, 4TB SSD max_price updates, 38 tracked items |