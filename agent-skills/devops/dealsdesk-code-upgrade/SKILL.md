---
name: dealsdesk-code-upgrade
description: DealsDesk infrastructure hardening and code upgrade patterns — one fix at a time, verify before moving on, syntax check every file, log to PostgreSQL, report completion before starting next.
version: 1.1.0
author: Altair + DealsDesk
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [dealsdesk, infrastructure, hardening, code-upgrade, price-intelligence, vendor-discovery]
    related_skills: [deal-desk-operations, price-intelligence, vendor-discovery-pipeline, ai-infrastructure-fleet-management, business-platform-migration]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DealsDesk Code Upgrade Patterns

This skill captures the patterns established for DealsDesk infrastructure hardening and code upgrades. Follow these patterns for any future DealsDesk work.

## Core Principles

1. **One fix at a time** — never bundle multiple fixes into a single change
2. **Verify before moving on** — every fix must be verified with tool output before the next one starts
3. **Syntax check every file** — run syntax checks after every edit
4. **Log to PostgreSQL** — all logging goes to `system_operations_log`, no file-based logs
5. **Report completion before starting next** — report each fix's result to Brian before starting the next

## Upgrade Pattern

### Step 1: Understand the Fix
- Read the prompt or requirement carefully
- Identify what needs to change and why
- Check if the fix touches existing code or adds new code

### Step 2: Make the Change
- Edit the specific file(s) — never mass-edit
- Keep changes minimal and targeted
- Follow existing code patterns and conventions

### Step 3: Syntax Check
- Run `python3 -m py_compile <file>` for Python files
- Run `python3 -c "import yaml; yaml.safe_load(open('<file>'))"` for YAML files
- Fix any syntax errors before proceeding

### Step 4: Verify the Fix
- Query the database to confirm the change took effect
- Check that the new function/class/method exists and is callable
- Verify no regressions in existing functionality

### Step 5: Log to PostgreSQL
- Insert a log entry into `system_operations_log` with the fix details
- Include: what was changed, what was verified, any issues encountered

### Step 6: Report Completion
- Report the fix result to Brian before starting the next fix
- Include: what was done, what was verified, any remaining concerns

## Infrastructure Hardening Fixes (Completed)

| Fix | What | Verification |
|-----|------|-------------|
| 1. Dead Crontab References | No references to non-existent scripts | `crontab -l` clean |
| 2. Monitoring Summary | `get_monitoring_summary()` added | 467 entries in last 24h, 82.87% success rate |
| 3. End-to-End Pipeline Test | Test deal flowed through all 6 stages | 13 pipeline rows, 5 ledger rows, 4 expense rows |
| 4. Model Routing in Agent Profiles | dealsdesk.yaml updated with penny tiers | `model_routing_source` set, tiers use penny/q8/g12/d32/d70 |
| 5. Penny Cluster Config | model_routing.yaml updated with cluster settings | round_robin, 30s health check, auto failover |
| 6. Memory Compression | MEMORY.md compressed | 1,877 bytes, well under 2,200 limit |

## Price Intelligence System (Completed)

### Phase 1: Price Tracking Calculators
5 calculators in `/home/dealsdesk/scripts/price_trackers/`:
- `ram_price_calculator.py` — 64GB DDR5 SODIMM across 6 sources
- `nvme_price_calculator.py` — 1TB/2TB/4TB NVMe across 6 sources
- `gpu_price_calculator.py` — RTX 3090/4090/3080/4080/3070/4070/RX 7900 XTX/7800 XT
- `system_total_cost_calculator.py` — base system + RAM + storage + GPU + accessories
- `price_change_detector.py` — all tracked items, >10% change detection

### Phase 2: Weekly Price Verification Cron
- Script: `weekly_price_verification.py`
- Cron: `0 6 * * 1` (every Monday at 6am)
- Runs all 5 trackers, compares against last week's prices
- Flags items with >10% change
- Inserts alerts into `price_alerts` for drops >15% and rises >20%

### Phase 3: Budget Impact Analysis
- `budget_impact(build_config)` checks build cost against budget envelopes
- Returns structured dict with total_cost, remaining_budget, within_budget, items_over_budget

### Phase 4: Price History Dashboard
- `get_price_history(item_name, days=30)` returns 30/60/90-day trends
- Calculates 30-day average, 90-day average, deviation from average
- Returns trend direction: rising, falling, or stable

### Phase 5: Integration with Existing Functions
- `check_circuit_breaker()` — BUDGET_STALE alert when prices rise >25%
- `route_model()` — budget_impact check for hardware-dependent workloads
- `reinvest_profit()` — price verification before allocation

## Vendor Discovery Integration (Jul 26 — Complete)

All 7 phases complete. Vendor discovery pipeline fully wired into DealsDesk agent.

### Completed Integration

| Function | Line | Status |
|----------|------|--------|
| `run_jawa_gg_discovery()` | 2199 | Defined |
| `run_wholesale_pallet_discovery()` | 2273 | Defined |
| `run_craigslist_discovery()` | 2344 | Defined |
| `run_vendor_enrichment()` | 2415 | Defined |
| `run_cross_channel_comparison()` | 2492 | Defined |
| `run_arbitrage_detection()` | 2572 | Defined |
| `vendor_discovery_summary()` | 2646 | Defined |
| All 6 steps called from `scan_cycle()` | 2100-2145 | Wired |
| Telegram alerts for BUY recommendations | 2134-2148 | Wired |
| Vendor discovery logging to `system_operations_log` | Throughout | Wired |
| Core 4 Solutions added to `dealsdesk.yaml` | marketplace sources | Configured |
| Core 4 vendor contact in `vendor_discovery` DB | DB entry | Created |
| Penny routing for vendor discovery | model_routing.yaml | Configured |
| Arbitrage engine | `/home/dealsdesk/scripts/arbitrage_engine.py` | 516 lines |
| Vendor profiles | `/home/dealsdesk/scripts/vendor_profiles.py` | 544 lines |
| Weekly vendor health check | `/home/dealsdesk/scripts/weekly_vendor_health_check.py` | 354 lines |
| Weekly health check cron | Sunday 8am | Configured |

### Database Tables Created

| Table | Purpose |
|-------|---------|
| `arbitrage_opportunities` | Cross-channel arbitrage findings |
| `vendor_scorecard` | Vendor reliability scores and trust tiers |

### Gaps Remaining

| Gap | Impact | Fix |
|-----|--------|-----|
| `arbitrage_opportunities` table may not exist | Cross-channel results can't persist | Table created ✅ |
| `run_arbitrage_detection()` INSERT column mismatch | Runtime error on insert | Fixed to use correct column names ✅ |
| Weekly health check cron had file-based logging | Violates no-file-logging rule | Fixed — removed file redirect ✅ |
| dealsdesk-pipeline.service pointed to wrong path and had file-based logging | Service inactive, wrong working directory | Fixed — correct path, Type=simple, no file logging ✅ |
| `CYCLE_COUNTER` not initialized in `main_loop()` | NameError on startup | Fixed — initialized to 0 ✅ |
| Platform price tracking not in DB | 4 platforms in `platforms` table, daily cron ✅ | Complete ✅ |
| K11/K12 `price_64gb_model` is NULL | Update with DDR5 SODIMM pricing when known | Pending |
| Core 4 Solutions pre-built pricing | Unknown — no comparison made | Brian must visit or contact Core 4 for actual pricing |
| Barebones vs pre-built comparison | Apples-to-oranges price comparison | 5 phases complete, 22 components, K11 build cost $750 not $340, total $1,229 not $819 ✅ |

### ⚠️ PITFALL — Nested Dict Extraction from Arbitrage Engine

### Scraper Module Pattern

Each scraper follows: `scrape() → parse() → validate() → save() → log()`. All logging to PostgreSQL `system_operations_log` (no file-based logs).

### ⚠️ PITFALL — INSERT Column Mismatch

When `run_arbitrage_detection()` inserts into `arbitrage_opportunities`, the column names in the INSERT statement MUST match the actual table schema. The arbitrage engine outputs keys like `item_name`, `buy_source`, `sell_source`, `confidence_score`, but the table has `item_group`, `buy_channel`, `sell_channel`, `arbitrage_score`. Always verify column names with `psql -U successbrian -d ecosystem_central -c "\d arbitrage_opportunities"` before writing INSERT statements.

### ⚠️ PITFALL — CLI Output Format for Programmatic Consumption

When calling external scripts from `dealsdesk_agent.py`, always use `--json` flag for parseable output. Without `--json`, scripts return human-readable text that cannot be parsed with `json.loads()`. Example: `subprocess.run([sys.executable, "arbitrage_engine.py", "--find", "--json"], ...)` not `subprocess.run([sys.executable, "arbitrage_engine.py", "--find"], ...)`.

### ⚠️ PITFALL — Local Wholesale vs Online Sourcing Margins

Local wholesale sources (Core 4 Solutions, Twin Cities ITADs) have $0 shipping. Do NOT apply the standard $15 shipping cost. Instead, use `shipping_adjustment: 0` and subtract a fuel/travel cost (~$5-10 round trip) from net profit. The margin calculation differs:

| Source Type | Shipping | Fuel Cost | Fee Rate |
|-------------|----------|-----------|----------|
| Online (eBay, jawa.gg) | $15 | $0 | 13% |
| Local Wholesale (Core 4, ITADs) | $0 | $5-10 | 13% |

## Infrastructure Hardening Patterns

These patterns emerged from the DealsDesk Daily Data Flow architecture audit. Apply them when hardening the DealsDesk pipeline.

### 1. Database Indexing & Table Bloat

**Problem:** With continuous inserts into `system_operations_log`, 4-6 hour discovery scrapes, and daily price histories, table bloat becomes a performance bottleneck.

**Patterns:**

- **Log Partitioning:** Partition `system_operations_log` by month using PostgreSQL declarative partitioning (`PARTITION BY RANGE (created_at)`). Auto-create next month's partition with a PL/pgSQL function.
- **Hot-Path Indexes:** Composite indexes on `deal_pipeline (status, created_at DESC)` and `vendor_discovery (status, created_at DESC)`. Index `arbitrage_opportunities (recommended_action, net_margin_pct DESC)` for recommendation queries.
- **Dedup Constraints:** `deal_pipeline` uses `UNIQUE (platform, listing_id)` with `ON CONFLICT DO UPDATE`. `vendor_discovery` uses `UNIQUE (source, search_query, DATE(created_at))`. `arbitrage_opportunities` uses `UNIQUE (item_group, buy_channel, sell_channel, buy_price, sell_price)`.
- **Log Retention:** Drop partitions older than 90 days via a scheduled function.

### 2. Cron Race Condition Prevention

**Problem:** Temporal intersections where heavy scripts overlap (e.g., daily_vendor_discovery.py at 00:00/06:00/12:00/18:00 UTC overlapping with heartbeat, deep_audit, and main_loop).

**Pattern:** Use `flock -n` in cron definitions for all heavy scripts:

```bash
# Heavy scripts get flock locks
0 */6 * * * flock -n /home/dealsdesk/locks/vendor_discovery.lock python3 scripts/daily_vendor_discovery.py --run
0 */2 * * * flock -n /home/dealsdesk/locks/deep_audit.lock /home/dealsdesk/scripts/deep_audit.sh
0 */4 * * * flock -n /home/dealsdesk/locks/health_audit.lock python3 -c "from system_health_auditor import run_system_health_audit; run_system_health_audit()"

# Lightweight scripts don't need locks
*/30 * * * * /home/dealsdesk/scripts/heartbeat_monitor.sh
0 8 * * * python3 scripts/price_trackers/platform_price_tracker.py --run
```

### 3. Deduplication Strategy

**Problem:** Scrapers hitting the same sources every 4-6 hours encounter overlapping listings.

**Pattern:** All INSERT statements use `ON CONFLICT DO UPDATE` to update timestamps and prices rather than appending duplicates:

```sql
INSERT INTO deal_pipeline (platform, listing_id, title, price, source, status, created_at)
VALUES (%s, %s, %s, %s, %s, %s, NOW())
ON CONFLICT (platform, listing_id)
DO UPDATE SET price = EXCLUDED.price, status = 'updated', updated_at = NOW();
```

### 4. Alert Hysteresis

**Problem:** Dip alerts firing every morning for the same dip, causing alert fatigue.

**Pattern:** Add a cooldown state — don't re-alert within 24 hours of the last alert for the same platform:

```python
HYSTERESIS_COOLDOWN_HOURS = 24

def check_dip_alerts(platform_name, current_price):
    recent_alert = get_recent_alert(platform_name, hours=HYSTERESIS_COOLDOWN_HOURS)
    if recent_alert:
        return []  # Skip — already alerted within cooldown
    # ... rest of alert logic
```

### 5. Proxy & Fingerprint Rotation

**Problem:** Daily storefront scraping triggers Cloudflare/Akamai rate limits.

**Pattern:** Rotate User-Agent headers, use residential proxies, and implement exponential backoff:

```python
def fetch_with_retry(url, max_retries=3, base_delay=1):
    for attempt in range(max_retries):
        try:
            proxy = random.choice(PROXY_POOL)
            response = requests.get(url, headers=REQUEST_HEADERS, proxies=proxy, timeout=30)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException:
            delay = base_delay * (2 ** attempt)  # 1s, 2s, 4s
            time.sleep(delay)
    return None  # All retries failed
```

### 6. Transaction Wrapping for DIDS Capital Reservation

**Problem:** When a STEAL-tier find triggers capital reservation, a failure in Telegram dispatch or A2A routing leaves orphaned reservations.

**Pattern:** Wrap DIDS scoring, ledger entry, and pipeline insert in a single transaction. If any step fails, rollback everything and trigger an orphaned-fund alert:

```python
def execute_dids_with_transaction(item):
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        dids_score = calculate_dids_score(item)
        if dids_score >= STEAL_THRESHOLD:
            cur.execute("INSERT INTO capital_reservations ...")
        cur.execute("INSERT INTO deal_pipeline ... ON CONFLICT DO UPDATE ...")
        conn.commit()
        send_telegram_alert(...)  # Outside transaction
        return {"success": True}
    except Exception as e:
        if conn: conn.rollback()
        send_telegram_alert(f"ORPHANED RESERVATION: {e}")
        return {"success": False, "error": str(e)}
    finally:
        if conn: conn.close()
```

### ⚠️ PITFALL — Platform-Level vs Component-Level Price Tracking

The price tracking system tracks component-level prices (RAM sticks, NVMe drives, GPUs) but does NOT track platform-level pricing (complete system builds like EVO-X1, EVO-X2, K11, K12). When building price trackers, distinguish between:
- **Component trackers** — track individual parts across sources
- **Platform trackers** — track complete system builds, including bundled pricing

Platform trackers need different sources (manufacturer storefronts, eBay sold listings for complete systems) and different alert thresholds (e.g., EVO-X1 64GB dip below $1,300 = BUY signal).

### ⚠️ PITFALL — Cron Job File-Based Logging

All cron jobs must NOT write to log files. The no-file-logging rule applies to cron jobs too. If a cron entry has `>> /path/to/log.file 2>&1`, remove the redirect and ensure the script logs to PostgreSQL `system_operations_log` instead.

### ⚠️ PITFALL — Systemd Service Configuration for Long-Running Agents

When creating a systemd service for a long-running Python agent (like `dealsdesk_agent.py` main_loop()), watch for these common issues:

1. **Wrong WorkingDirectory** — the service must point to the actual code directory, not a legacy path. Verify with `systemctl show dealsdesk-pipeline | grep WorkingDirectory`.
2. **File-based logging** — `StandardOutput=append:/path/to/log` violates the DB-only logging policy. Remove it; let systemd journal capture output.
3. **Type mismatch** — `Type=oneshot` for a service that runs an infinite loop (`while True:`) will cause the service to exit immediately. Use `Type=simple` for long-running processes.
4. **Missing Restart policy** — add `Restart=on-failure` and `RestartSec=30` so the agent recovers from crashes.

```ini
[Unit]
Description=DealsDesk Pipeline
After=network.target

[Service]
Type=simple
User=successbrian
Group=successbrian
WorkingDirectory=/home/dealsdesk
ExecStart=/usr/bin/python3 /home/dealsdesk/dealsdesk_agent.py
Environment=HOME=/home/successbrian
Restart=on-failure
RestartSec=30

[Install]
WantedBy=multi-user.target
```

### ⚠️ PITFALL — CYCLE_COUNTER Must Be Initialized

`main_loop()` uses `global CYCLE_COUNTER` but the variable must be initialized to 0 before the while loop. Without initialization, the service crashes with `NameError: name 'CYCLE_COUNTER' is not defined` on startup.

```python
def main_loop():
    global CYCLE_COUNTER
    CYCLE_COUNTER = 0  # MUST be initialized before the while loop
    ...
```

### ⚠️ PITFALL — Placeholder Pricing in Vendor Discovery Prompts (CRITICAL)

**CRITICAL RULE:** Never insert unverified or placeholder pricing into vendor discovery prompts, comparison tables, or any system that drives buy/skip decisions. The Core 4 Solutions incident (Jul 26) demonstrated how a placeholder $899 pre-built price was used in comparisons against K11 barebones — this is complete and utter bullshit.

**Rules:**
1. Every price in a vendor discovery prompt or comparison table MUST come from a verified retail source (Newegg, Amazon, eBay, manufacturer storefront).
2. If pricing is unknown, state "unknown — no comparison made" — never insert a fake number.
3. Never compare a barebones price directly to a pre-built price without accounting for build-out costs.
4. Never use placeholder prices as the basis for dip alerts, budget impact calculations, or arbitrage margin calculations.
5. If a vendor's pricing cannot be verified, flag it as UNVERIFIED and remove it from all comparison tables until verified.

**Known issues found and fixed:**
- Core 4 Solutions pre-built price was listed as $899 — placeholder, not actual pricing. Removed from all comparison tables.
- K11 build-out cost was listed as $340 — actual 64GB DDR5 SODIMM pricing is $750 (2026 rates), making the correct build-out $750 and total $1,229.
- K11/K12 dip alert thresholds were set at $450 (barebones price) — should be $1,229 (total cost with build-out).
- 48GB DDR5 SODIMMs don't exist — the "96GB (2x48GB)" entry was fictional and removed.
- 32GB DDR5 SODIMM pricing was $89.99 (2024 prices) instead of $375 (2026 prices) — corrected to $375/stick.

**Enforcement:** Before any price enters a comparison table, vendor discovery prompt, or dip alert configuration, verify it against at least one retail source. If you cannot verify it, do not use it.

### ⚠️ PITFALL — Database Table Permissions After CREATE TABLE

Tables created by the `postgres` superuser are owned by `postgres`, not by the application user (`successbrian`). This means `successbrian` has SELECT only — INSERT/UPDATE/DELETE require explicit grants.

**Pattern:** After creating new tables, grant full privileges to the application user:

```sql
GRANT ALL PRIVILEGES ON platform_components TO successbrian;
GRANT USAGE, SELECT ON SEQUENCE platform_components_id_seq TO successbrian;
```

**Verification:** After granting, test with a sample INSERT and check table ownership:
```sql
SELECT tableowner FROM pg_tables WHERE tablename = 'platform_components';
```

### ⚠️ PITFALL — Barebones Build-Out Cost Must Exclude Included Components

The `platform_components` table tracks ALL possible upgrade components, but the `get_barebones_build_cost()` function sums ALL non-zero, non-case/cooler components. This can inflate the build-out cost by including components already included with the barebones (1TB NVMe, SFX PSU, case, cooler).

**Rule:** The essential build-out for K11/K12 is ONLY the RAM upgrade to 64GB ($750). The 1TB NVMe and SFX PSU are already included with the $479 barebones. The 2TB NVMe is an optional upgrade, not essential.

| Component | Included with Barebones? | Build-Out Cost |
|-----------|--------------------------|----------------|
| 64GB RAM (2x32GB DDR5) | NO — must be added | $750 |
| 1TB NVMe | YES — already included | $0 |
| 2TB NVMe | NO — optional upgrade | $190 |
| SFX 650W PSU | YES — already included | $0 |
| SFF case | YES — already included | $0 |
| CPU cooler | YES — already included | $0 |

**Correct build-out cost:** $750 (RAM only) or $940 (RAM + 2TB NVMe)
**Incorrect build-out cost:** $1,030 (includes 1TB NVMe and SFX PSU already included)
**Incorrect build-out cost:** $1,030 (includes 1TB NVMe and SFX PSU already included)

### ⚠️ PITFALL — Dip Alert Thresholds Must Use Total Cost (Barebones + Build-Out)

When setting dip alert thresholds for barebones systems, the threshold must account for the build-out cost (RAM). A K11 barebones at $479 with $750 build-out has a total cost of $1,229 — not $479. Using the barebones price alone as the threshold will trigger false BUY signals.

```python
# WRONG — uses barebones price only
DIP_ALERTS = {
    "GMKtec K11": {"buy_below": 450.00},  # Ignores $750 build-out!
}

# CORRECT — uses total cost (barebones + build-out)
DIP_ALERTS = {
    "GMKtec K11": {"buy_below": 1229.00},  # $479 + $750 build-out
}
```

### ⚠️ PITFALL — Barebones vs Pre-Built Classification

Not all platforms are barebones. EVO-X1 and EVO-X2 are pre-built systems that include RAM, storage, PSU, and GPU. GMKtec K11 and K12 are barebones systems that need additional components. When comparing prices or calculating build costs, classify each platform correctly:

| Platform | Type | Essential Build-Out | Total Cost |
|----------|------|---------------------|------------|
| GMKtec K11 | barebones | $750 (64GB RAM) | $1,229 |
| GMKtec K12 | barebones | $750 (64GB RAM) | $1,229 |
| EVO-X1 | pre-built | $0 (128GB LPDDR5X included) | $1,399.99 |
| EVO-X2 | pre-built | $0 (128GB LPDDR5X included) | $3,499.99 |

Never compare a barebones price directly to a pre-built price — always add build-out costs to barebones first.

### ⚠️ PITFALL — Component Pricing Can Be Wrong in DB

The `platform_components` table can contain incorrect pricing from outdated or fictional entries. Always verify component prices against current market rates before using them in build cost calculations.

**Known issues found and fixed:**
- 48GB DDR5 SODIMMs don't exist — the "96GB (2x48GB)" entry was fictional and removed
- 32GB DDR5 SODIMM pricing was $89.99 (2024 prices) instead of $375 (2026 prices) — corrected to $375/stick
- NVMe pricing was 50-70% below current rates — corrected to $90-$190
- SFX PSU was listed as a separate component when it's included with barebones systems — removed
- 1TB NVMe was listed as a build-out component when it's already included with barebones — removed from essential build-out
|----------|----------|-------------|---------|--------|
| Alta Technologies | Plymouth, MN | Dell PowerEdge, HPE ProLiant, Cisco, storage, R2v3 | TBD | Not contacted |
| WDPI | Minnetonka, MN | Cisco, UCS, HPE blade/rack, Dell, IBM/Lenovo, storage | TBD | Not contacted |
| Integrity Global Solutions | Plymouth, MN | HPE, Dell/EMC, Cisco, IBM/Lenovo, NetApp | TBD | Not contacted |
| GreenTek Solutions | Eden Prairie & St. Paul | Servers, switches, storage drives, fleet hardware | TBD | Not contacted |
| Repowered | St. Paul & Golden Valley | R2v3 ITAD, corporate decommissioning | TBD | Not contacted |

## CyberPower Systems (Shakopee, MN)

- **HQ and warehouse:** 4241 12th Ave East, Shakopee, MN
- **Channel Partner Alliance Program:** VAR/MSP with dedicated rep, deal registration, volume discounts
- **B2B surplus:** Contact vendor management at 1-877-297-6937 or sales@cyberpower.com
- **No public walk-up counter** — surplus routed through B2B liquidation contracts
- **Relationship status:** Channel inquiry pending

## Platform Price Tracking (Recommended)

Track complete system builds daily, not just components:

| Platform | Target Price | Alert Threshold | Notes |
|----------|-------------|-----------------|-------|
| EVO-X1 64GB | $1,399.99 | Alert below $1,300 | 64GB RAM is the target model |
| EVO-X1 32GB | $1,149.99 | No alert | Not worth it — half the RAM for $250 less |
| EVO-X2 | $3,499.99 | Alert below $3,200 | Training king |
| K11 barebone | $479 | Alert below $1,229 | Total cost with 64GB RAM build-out ($750) |
| K12 barebone | $479 | Alert below $1,229 | Total cost with 64GB RAM build-out ($750) |

## Gaps Remaining

| Gap | Impact | Fix |
|-----|--------|-----|
| K11/K12 `price_64gb_model` is NULL | Update with DDR5 SODIMM pricing when known | Pending |
| No DDL indexes on hot-path tables | Slow queries during 4-hour cycle | See Phase 1 of Infrastructure Hardening prompt ✅ |
| No cron lock management | Race conditions between concurrent scripts | See Phase 2 of Infrastructure Hardening prompt ✅ |
| No dedup constraints | Duplicate rows from overlapping scrapes | See Phase 3 of Infrastructure Hardening prompt ✅ |
| No alert hysteresis | Alert fatigue from repeated dip alerts | See Phase 4 of Infrastructure Hardening prompt ✅ |
| No proxy rotation | IP bans from storefront rate-limiting | See Phase 5 of Infrastructure Hardening prompt ✅ |
| No transaction wrapping for DIDS | Orphaned capital reservations on failure | See Phase 6 of Infrastructure Hardening prompt ✅ |
| Component pricing can be wrong in DB | Build cost calculations off by 2-4x | Verify against current pricing ✅ |
| Dip alert thresholds must use total cost | Barebones $450 threshold ignores $750 build-out | Updated to $1,229 ✅ |
| EVO-X1/X2 listed as barebones | They are pre-built systems | Corrected in vendor prompt ✅ |

### Scraper Module Pattern

| Table | Purpose |
|-------|---------|
| `system_operations_log` | Centralized DB-only logging |
| `price_history` | Item name, price, source, timestamp |
| `price_alerts` | Alerts for >15% drops and >20% rises |
| `price_reference` | Baseline/reference prices |
| `price_refresh_weeks` | Weekly refresh tracking |
| `price_snapshot_log` | Snapshot audit trail |
| `price_tracking` | Active tracking items |

## Key Access Patterns

- **DB queries:** Always use `psql -U successbrian` (not `psql -U altair`)
- **No file-based logging:** All logging goes to `system_operations_log` in PostgreSQL
- **`remaining_amount` in `budget_envelopes`** is a GENERATED column — update `monthly_amount` or `used_amount` instead
- **`upgrade_expenses.upgrade_id`** references `upgrade_goals.goal_id` (UUID), not `upgrade_goals.id` (integer)
- **Model routing:** Penny (qwen25_7b_q6) is the base tier. Escalation chain: penny → q8 → g12 → d32 → d70

## Support Files

| File | Purpose |
|------|---------|
| `references/daily-vendor-discovery-architecture.md` | daily_vendor_discovery.py 7-step pipeline architecture, DIDS scoring, CRM binding, data flow |
| `references/twin-cities-itad-providers.md` | Twin Cities ITAD provider details and outreach patterns |
| `references/infrastructure-hardening-ddl.md` | **ADDED Jul 26** — PostgreSQL DDL indexes, constraints, partitioning, cron locks, dedup, hysteresis, proxy rotation, transaction wrapping |
| `references/ecosystem-deep-dive-fixes.md` | **ADDED Jul 26** — 11 ecosystem deep dive issues with root causes, fixes, and verification commands (DealsDesk prompt at `/home/dealsdesk/prompts/ecosystem_deep_dive_fixes.md`) |
| `references/build-conversation-workflow.md` | **ADDED Aug 1** — Build conversation workflow: BUILD_TRACKER.md, PicClick pricing fallback, server-vs-gaming framing, RAM type awareness |
| `references/model-hosting-needs-tracking.md` | **ADDED Jul 26** — Altair weekly analysis → DealsDesk build sequence, model registry, instance needs, machine mapping, penny RAM math |
| `references/price-refresh-automation.md` | **ADDED Jul 26** — Automated 6-hour price freshness system, staleness enforcement, calculator blocking, systemd timer/service setup |
| `references/ecosystem-deep-dive-fixes.md` | **ADDED Jul 26** — 11 ecosystem deep dive issues with root causes, fixes, and verification commands (DealsDesk prompt at `/home/dealsdesk/prompts/ecosystem_deep_dive_fixes.md`) |

## Common Pitfalls

1. **Assuming `psql -U altair` works** — it doesn't. Always use `psql -U successbrian`
2. **Updating GENERATED columns directly** — `remaining_amount` is generated; update source columns instead
3. **File-based logging** — always use `system_operations_log` in PostgreSQL
4. **Bundling multiple fixes** — one fix at a time, verify each before moving on
5. **Skipping syntax checks** — always syntax check after every edit
6. **Not reporting completion** — report each fix result before starting the next
7. **Applying standard shipping to local wholesale** — Core 4 Solutions is local_wholesale with $0 shipping. Do NOT apply the $15 shipping cost. Use `shipping_adjustment: 0` and subtract fuel cost (~$5-10) from net profit instead.
8. **Model hosting needs tracking** — `ai_models` (5 models: penny/q8/g12/d32/d70), `model_instance_needs` (5 needs). Penny RAM corrected: 11GB not 8GB for 32K context. VRAM stays 9GB. 3 penny instances need 33GB → K12/EVO-X2 (96GB+). Altair weekly analysis → DealsDesk build sequence. ✅ |
### ⚠️ PITFALL — Connection Pool Exhaustion (db_close vs conn.close)

The `db_connect()` function returns connections from a pool. Using `conn.close()` directly does NOT return the connection to the pool — it closes the underlying socket. This exhausts the pool after a few iterations, causing `pool_exhausted` errors.

**Always use `db_close(conn)` instead of `conn.close()`:**
```python
# WRONG — exhausts the connection pool
conn = db_connect()
cur = conn.cursor()
cur.execute("SELECT ...")
conn.close()  # Closes the socket, doesn't return to pool

# CORRECT — returns the connection to the pool for reuse
conn = db_connect()
cur = conn.cursor()
cur.execute("SELECT ...")
db_close(conn)  # Returns connection to pool
```

This affects any code that opens multiple DB connections in a loop (e.g., batch inserts, research pipelines, webhook handlers). The `db_close()` function uses `pool.putconn(conn)` which properly returns the connection to the pool.

### ⚠️ PITFALL — Schema Mismatch: Tables Created in Wrong Schema

The `db_connect()` pool sets `search_path TO "$user", public` but `current_schema()` may return `altair` depending on the role. Tables created without explicit schema prefix go into the `altair` schema, not `public`.

This causes permission issues when the `successbrian` user tries to query tables — they can't access `altair` schema tables without the schema prefix.

**Fix:** Set search_path explicitly at session start:
```sql
SET search_path TO public, altair;
```

Or use explicit schema prefix in all table references:
```sql
SELECT * FROM public.research_sessions;
```

After moving tables from `altair` to `public` schema, grant permissions:
```sql
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO successbrian;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO successbrian;
ALTER ROLE successbrian SET search_path TO "$user", public, altair;
```

### ⚠️ PITFALL — A2A Send Signature Mismatch

The `a2a_send()` function signature is `a2a_send(target_agent, message, source_agent, timeout)`. It does NOT accept a `body` keyword argument. Passing `body=...` causes a TypeError.

```python
# WRONG
a2a_send("all", "source", "message", body=payload)

# CORRECT — pass payload as part of the message dict
a2a_send("all", {"source": "source", "message": "message", "payload": payload})
```

### ⚠️ PITFALL — log_event Schema Mismatch

The `log_event()` function inserts into `system_operations_log` with columns `source, action, status, detail`. But the actual table has columns `subsystem, action_type, status, payload`. The function will fail with `column "source" does not exist`.

**Workaround:** Use direct SQL INSERT with correct column names, or wrap `log_event()` calls in try/except to prevent pipeline crashes. The research integration module handles this by using try/except around log_event calls.

The `vendor_enrichment.py` script queries `vendor_profiles` but the actual table is `vendor_reputation_score`. The `vendor_scorecard` table also has a different schema — it uses `overall_score` not `reliability_score`.

**Fix:** Change `vendor_profiles` → `vendor_reputation_score` and `reliability_score` → `overall_score` in vendor_enrichment.py. Verify with `psql -U successbrian -d ecosystem_central -c "\dt vendor_*"`.

**Verification:**
```bash
grep -rn "vendor_profiles\|reliability_score" /home/dealsdesk/
# Should show zero results after the fix
```

### ⚠️ PITFALL — jawa.gg Scraper Returns String Instead of Dict

At line 203 of `jawa_gg_scraper.py`, `raw_listing.get("title", "")` fails because `raw_listing` is a string, not a dict. Root cause: `json.loads(m)` at line 1886 returns strings instead of dicts for some regex matches. Some matches contain malformed or concatenated JSON.

**Fix:** Add type checking before calling `.get()`:
```python
if isinstance(raw_listing, str):
    try:
        raw_listing = json.loads(raw_listing)
    except (json.JSONDecodeError, TypeError):
        LOG.error("Cannot parse raw_listing as dict: %s", raw_listing[:100])
        continue
```

Add a try/except around `.get()` to catch AttributeError. Fix the JSON parsing at line 1886 — some regex matches contain concatenated JSON objects.

**Verification:**
```bash
# Run the scraper and check for JSON parse errors
grep -i "json.*error\|extra data\|str.*object.*has no attribute" /var/log/syslog | tail -5
# Should show zero JSON errors
```

### ⚠️ PITFALL — Failed Systemd Services (price-intel-scanner, nightly-pipeline-log)

Both `price-intel-scanner.service` and `nightly-pipeline-log.service` failed with no journal entries. The scripts are missing or have import errors.

**Fix:** Check if the scripts exist at the paths specified in the service files. If missing, either create them or update the service files to point to the correct scripts. Run the scripts manually to see the actual error. Restart the services and verify they stay running.

**Verification:**
```bash
systemctl is-active price-intel-scanner.service
# Should return "active"
systemctl is-active nightly-pipeline-log.service
# Should return "active"
journalctl -u price-intel-scanner.service --since "1 hour ago" --no-pager
# Should show successful runs, no errors
```

### ⚠️ PITFALL — Empty alert_type in price_alerts

All rows in `price_alerts` have `alert_type = ''` (empty string). The column exists but isn't being populated.

**Fix:** Find where price_alerts are inserted and add the alert_type field. Determine the correct alert_type values (e.g., "dip", "surge", "threshold", "new_listing"). Update the INSERT statement to include alert_type. Backfill existing rows with appropriate alert_type values.

**Verification:**
```bash
psql -U successbrian -d ecosystem_central -c "
    SELECT alert_type, COUNT(*) FROM price_alerts GROUP BY alert_type;
"
# Should show non-empty alert_type values
```

### ⚠️ PITFALL — Sparse Data in Key Tables

`platform_price_history` has only 4 rows, `deal_pipeline` has only 13 rows, and `vendor_discovery` has only 2 rows. The daily cron should run every 8 hours but data is sparse. The scraper may not be finding new deals or the vendor discovery pipeline may not be running frequently enough.

**Fix:** Check if the price tracker cron is running on schedule. Verify the scraper is finding deals (check for API errors or rate limiting). Add more vendor sources to increase deal volume. Increase the frequency of vendor discovery runs. Add cron job checks that alert if the tracker or discovery hasn't run in >12 hours.

**Verification:**
```bash
psql -U successbrian -d ecosystem_central -c "
    SELECT platform_name, COUNT(*) as price_count, MAX(checked_at) as last_check
    FROM platform_price_history
    GROUP BY platform_name
    ORDER BY last_check DESC;
"
# Should show all platforms with recent price checks
```

### ⚠️ PITFALL — datetime.utcnow() Deprecation

In `log_to_db` function, `datetime.utcnow()` is deprecated in Python 3.12+. Should use `datetime.now(timezone.utc)`.

**Fix:** Replace `datetime.utcnow()` with `datetime.now(timezone.utc)`. Add `from datetime import timezone` import if not already present.

**Verification:**
```bash
grep -n "utcnow\|timezone.utc" /home/dealsdesk/dealsdesk_agent.py
# Should show timezone.utc, not utcnow()
```

### ⚠️ PITFALL — dealsdesk-agent Service Crash (NRestarts=1)

The dealsdesk-agent service crashed once (NRestarts=1). The crash reason isn't clear from the logs — it was "Deactivated successfully" which could mean a manual stop or OOM kill.

**Fix:** Check journalctl for the crash. If OOM kill, increase service memory limit. If segfault, check for corrupted data or infinite loop. Add a health check that restarts the service if it's not responding. Ensure the PID file lock prevents duplicate instances.

**Verification:**
```bash
systemctl status dealsdesk-agent.service --no-pager
# Should show active (running) with 0 restarts
journalctl -u dealsdesk-agent.service --since "1 hour ago" --no-pager
# Should show clean startup, no errors
```

Long-running Python agents (like `dealsdesk_agent.py`) can spawn duplicate instances if the systemd service restarts while a previous instance is still running, or if a manual restart doesn't kill the old process.

**Pattern:** Add a PID file lock at the top of the agent's main script. The lock:
1. Checks if a PID file exists at `~/.hermes/profiles/altair/dealsdesk_agent.pid`
2. If it exists, checks if that PID is still running (`os.kill(pid, 0)`)
3. If the old process is still running, exits immediately
4. If the old process is gone (stale lock), removes the lock file and continues
5. Writes the current PID to the lock file
6. Removes the lock file on clean exit (KeyboardInterrupt or Exception)

```python
PID_FILE = os.path.expanduser("~/.hermes/profiles/altair/dealsdesk_agent.pid")

def acquire_pid_lock():
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, "r") as f:
                old_pid = int(f.read().strip())
            os.kill(old_pid, 0)  # Check if process exists
            LOG.error("Another instance is already running (PID %d). Exiting.", old_pid)
            sys.exit(1)
        except (ProcessLookupError, ValueError):
            os.remove(PID_FILE)  # Stale lock
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

def release_pid_lock():
    try:
        os.remove(PID_FILE)
    except FileNotFoundError:
        pass

acquire_pid_lock()
# ... at exit points ...
release_pid_lock()
```

**Verification:** After applying the lock, restart the service and confirm only one instance is running:
```bash
sudo systemctl restart dealsdesk-pipeline.service
ps aux | grep dealsdesk_agent | grep -v grep
# Should show exactly 1 process
cat ~/.hermes/profiles/altair/dealsdesk_agent.pid
# Should match the running process PID
```

**Pitfall:** If the PID file directory doesn't exist or isn't writable, the lock fails silently. Use `os.path.expanduser()` for the path and ensure the directory exists before writing.

### ⚠️ PITFALL — PID File Lock Permission Errors

The PID file must be written to a directory the running user can access. `/var/run/` is typically owned by root and not writable by application users. Use `~/.hermes/profiles/altair/` or `/tmp/` instead.

**Wrong:** `PID_FILE = "/var/run/dealsdesk_agent.pid"` → PermissionError on write
**Right:** `PID_FILE = os.path.expanduser("~/.hermes/profiles/altair/dealsdesk_agent.pid")` → Writable by the user

### ⚠️ PITFALL — Barebones Systems Must Be Tagged with `build_type`

Every platform in the `platforms` table MUST have `build_type` set to either `barebones` or `pre-built`. This tag controls how ALL comparison calculators and algorithms handle the platform.

**Why it matters:** Barebones platforms (K11, K12) need additional components (RAM, storage) to be functional. Pre-built platforms (EVO-X1, EVO-X2) include everything. Comparing a barebones price to a pre-built price without accounting for build-out cost produces incorrect buy/skip signals.

**Enforcement:**
- `platforms.build_type` must be set and correct for every platform
- All comparison calculators must check `build_type` before calculating total cost
- Barebones: `total_cost = base_price + build_cost` (sum of `platform_components` where `unit_price > 0`)
- Pre-built: `total_cost = base_price` (build_cost = 0)
- Dip alerts for barebones must use `total_cost`, not `base_price`
- If `build_type` is missing or wrong, the platform must be corrected before any comparison is made

### ⚠️ PITFALL — Funding Cycle: Wed Payday → Thu DealsDesk Funding

Brian's pay checks alternate between Idemia and Crew2, but he is paid every Wednesday. Each Thursday, Brian provides the exact funding amount available for DealsDesk system operations.

**Workflow:**
1. **Wednesday**: Payday — Brian receives pay (alternates Idemia/Crew2)
2. **Thursday**: Brian provides exact funding amount for DealsDesk
3. **DealsDesk** uses the Thursday funding amount for all build cost calculations and budget checks

**Implication for DealsDesk:**
- The `check_budget()` step in the build sequence must use the Thursday funding amount, not a running balance
- If Thursday funding hasn't been provided yet, the build sequence should wait
- Budget checks should reference the `budget_envelopes` table with the latest `monthly_amount` updated on Thursday

**Pattern:**
```python
def get_weekly_funding():
    """Get Brian's Thursday funding amount for DealsDesk operations.
    Returns the exact amount available for build calculations.
    """
    cur.execute("""
        SELECT monthly_amount FROM budget_envelopes
        WHERE envelope_name = 'working_capital'
    """)
    return cur.fetchone()[0]
```

**Verification:**
- Confirm `price-refresh.timer` is active and enabled
- Confirm `dealsdesk-pipeline.service` is running (1 instance only)
- Confirm PID file lock is working at `~/.hermes/profiles/altair/dealsdesk_agent.pid`
- Confirm all calculators call `check_price_freshness()` before using prices

**Brian's explicit requirement:** Automated 7-day price updates must work reliably. This has failed repeatedly in the past. The system must enforce price freshness automatically — no manual intervention, no "dealsdesk is busy" excuses.

**Rules:**
1. Price freshness check runs automatically every 6 hours via `price-refresh.timer`
2. Stale prices (>7 days) trigger an automatic update routine
3. All calculators MUST call `check_price_freshness()` before using any price
4. If prices are stale, calculators block and return 0.0 — no calculation proceeds with stale data
5. If the refresh fails, the calculator returns 0.0 and logs the error — no bad data ever gets through
6. The `price-refresh.timer` must be active and enabled at all times
7. If the timer is not running, it must be restarted immediately

**Why this matters:** Brian has asked for automated price freshness many times and it has failed repeatedly. The system must be reliable and self-enforcing. No manual steps, no "I'll do it later" excuses.

**Enforcement:** Before any calculator uses a price, check `checked_at` in the relevant price table. If `NOW() - checked_at > 7 days`, call the price update routine to fetch current pricing from retail sources (Amazon, Newegg, eBay, manufacturer storefronts).

**Automation:**
- `/home/dealsdesk/scripts/price_refresh.py` — automated staleness checker and updater
- `/etc/systemd/system/price-refresh.service` — systemd service for the refresh script
- `/etc/systemd/system/price-refresh.timer` — triggers every 6 hours (00:00, 06:00, 12:00, 18:00)

**Calculator enforcement:** All calculators (arbitrage_engine, cross_channel_comparator, platform_price_tracker) must call `check_price_freshness()` before using any price. If prices are stale, the calculator blocks and triggers an automatic refresh. If refresh fails, the calculator returns 0.0 and logs the error — no bad data ever gets through.

```python
def check_price_freshness(max_age_days=7):
    """Check if all prices in price_history are fresh enough for calculations.
    Returns (is_fresh, stale_items).
    If not fresh, triggers price refresh and returns False.
    """
    import os, subprocess, logging
    import psycopg2
    LOG = logging.getLogger("arbitrage")
    conn = None
    try:
        conn = psycopg2.connect(
            host="127.0.0.1", port=5432,
            dbname="ecosystem_central", user="postgres",
            password=os.environ.get("PGPASSWORD", "")
        )
        cur = conn.cursor()
        cur.execute("""
            SELECT item_name, price, source, checked_at
            FROM price_history
            WHERE checked_at < NOW() - INTERVAL '%s days'
            ORDER BY checked_at ASC
        """, (max_age_days,))
        stale = cur.fetchall()
        cur.close()

        if stale:
            LOG.warning("Price freshness check: %d stale prices found", len(stale))
            subprocess.run(
                ["python3", "/home/dealsdesk/scripts/price_refresh.py"],
                timeout=60, capture_output=True
            )
            return False, stale
        return True, []
    except Exception as e:
        LOG.error("Price freshness check failed: %s", e)
        return False, []
    finally:
        if conn:
            conn.close()
```

**Verification:**
```bash
# Check timer is active
systemctl is-active price-refresh.timer
# Should return "active"

# Check timer is enabled
systemctl is-enabled price-refresh.timer
# Should return "enabled"

# Run refresh manually
python3 /home/dealsdesk/scripts/price_refresh.py
# Should report stale count and refresh results

# Check for stale prices in DB
psql -U successbrian -d ecosystem_central -c "
    SELECT item_name, price, source, checked_at
    FROM price_history
    WHERE checked_at < NOW() - INTERVAL '7 days'
    ORDER BY checked_at ASC;
"
# Should return 0 rows after a successful refresh
```

### ⚠️ PITFALL — Stale Prices Block Calculations

When `check_price_freshness()` finds stale prices, calculators MUST block and return 0.0 instead of using stale data. This is non-negotiable — stale prices have caused incorrect build costs, wrong dip alerts, and bad buy signals.

**Rule:** If `check_price_freshness()` returns `False`, the calculator returns 0.0 and logs the error. No calculation proceeds with stale data.

```python
is_fresh, stale = check_price_freshness()
if not is_fresh:
    LOG.error("Calculation blocked: %d stale prices found", len(stale))
    return 0.0
```

### ⚠️ PITFALL — Automated Price Refresh Must Be Enabled

The `price-refresh.timer` must be active and enabled. If it's not running, prices will go stale and all calculations will be blocked.

**Verification:**
```bash
systemctl is-active price-refresh.timer
# Should return "active"

systemctl is-enabled price-refresh.timer
# Should return "enabled"
```

If the timer is not active, enable it:
```bash
sudo systemctl daemon-reload
sudo systemctl enable price-refresh.timer
sudo systemctl start price-refresh.timer
```

### ⚠️ PITFALL — Labor Cost Is Zero for Brian's Builds

When Brian builds a system himself, labor cost = $0. The system must NOT factor in labor costs for Brian's builds. This applies to ALL build cost calculations, margin calculations, and total cost comparisons.

**Rule:** `total_cost = base_price + build_cost + labor_cost` where `labor_cost = 0` for Brian's builds. Only apply labor cost if a third-party build is specified.

**Implication:** A barebones K11 at $479 + $750 RAM build-out = $1,229 total. If Brian builds it, the total is $1,229. If a third-party charges $200 for assembly, the total would be $1,429. Never assume labor cost — it's $0 unless explicitly specified otherwise.

### ⚠️ PITFALL — Altair Weekly Analysis Feeds DealsDesk Build Sequence

Altair runs a weekly analysis every Monday at 6am that determines LLM model hosting needs. After Altair updates `model_instance_needs`, DealsDesk begins a build sequence to provision new capacity.

**Workflow:**
1. Altair analyzes current usage and capacity (Monday 6am)
2. Altair updates `model_instance_needs` with new needs data
3. DealsDesk reads pending needs (`status = 'pending'`)
4. DealsDesk determines build requirements per need
5. DealsDesk checks budget via `budget_envelopes`
6. DealsDesk generates build plan
7. DealsDesk executes build plan (Brian's labor = $0)
8. DealsDesk updates status to `built`
9. DealsDesk triggers next weekly analysis

**Key tables:**
- `ai_models` — model registry (penny, q8, g12, d32, d70)
- `model_instance_needs` — how many instances needed per model
- `ai_compute_capacity` — current hosting capacity per machine
- `budget_envelopes` — available funds for builds

### ⚠️ PITFALL — n8n v2.x REST API Auth Changed

n8n v2.x changed its REST API authentication model. The `N8N_API_KEY` environment variable (used in v1.x systemd services) does NOT map to simple header-based Bearer token auth in v2.x. The v2.x API uses JWT tokens generated from the n8n internal authentication system, not the `N8N_API_KEY` env var.

**Impact:** Workflows deployed via SQLite DB insert (bypassing the REST API) work fine on schedule. But REST API management (listing workflows, updating them, triggering executions via API) requires a JWT token, not the `N8N_API_KEY` value.

**Workaround for workflow deployment:**
1. Insert workflows directly into the n8n SQLite database (`/root/.n8n/database.sqlite`) as was done for the 3 DealsDesk workflows.
2. Activate them via the `active` column in the `workflows` table.
3. For REST API management, generate a JWT token via the n8n internal auth endpoint or use the n8n UI to create an API token.

**Verification:**
```bash
# Check if workflows are active in the DB
sqlite3 /root/.n8n/database.sqlite "SELECT id, name, active FROM workflows WHERE active = 1;"
# Should list all active workflows

# Check n8n service health
systemctl is-active n8n
# Should return "active"

# Test REST API with JWT (not N8N_API_KEY)
curl -H "Authorization: Bearer <JWT_TOKEN>" http://localhost:5678/api/v1/workflows
```

### ⚠️ PITFALL — price_refresh.py Was Silently Dead (Aug 6 2026)

`price_refresh.py` (systemd timer every 6h) was 100% non-functional while reporting "0 stale prices":
1. **DB_USER = "postgres"** with socket connection → peer auth fails for service user `successbrian` → every `psql()` call returns rc!=0 → functions return `[]` → "0 stale" false OK. Fix: `DB_USER = "successbrian"` (socket peer auth works as successbrian).
2. **`platform_components` has NO `updated_at` column** — only `created_at`. The SELECT (WHERE/ORDER BY) and UPDATE both referenced `updated_at` → silent failures. Fix: use `created_at`.
3. **`refresh_price()` / `refresh_component_price()` are STUBS** — they log "refresh attempted" and return None. Nothing has EVER actually refreshed. Wiring real scrapers (eBay Browse API) is the outstanding work.
4. **`log_to_system_ops()` inserted `(action, details, created_at)`** but table has `(subsystem, action_type, status, payload)`. Fix: `INSERT INTO system_operations_log (subsystem, action_type, status, payload) VALUES ('price_refresh', '{action}', 'OK', jsonb_build_object('detail', '{safe_msg}'))`.
5. **cron_watchdog.py stale check used `marketplace_listings.created_at`** — an accumulation table (33K rows) → false "31,483 stale listings" alert. Real freshness = `price_history.checked_at` + `platform_components.created_at WHERE unit_price > 0`.
6. **cron_watchdog.py ran as root over unix socket** → peer auth fails (`local all all peer`). Use `-h localhost` (trust for 127.0.0.1) when cron runs as root.

Verification: run `sudo -u successbrian /usr/bin/python3 /home/dealsdesk/scripts/price_refresh.py` — should now report real stale counts (e.g., "Found 6 stale component prices").

### ⚠️ PITFALL — sales_orders FK Failure (customer_id=0)

`deal_decision_engine.py` calls `create_sales_order(listing_id, 0, deal_data)` with hardcoded `customer_id=0`, but `flip_customers` may be EMPTY → every insert fails with `sales_orders_customer_id_fkey` violation → exception aborts before `list_inventory_item` → purchased inventory stranded unlisted. Fix applied Aug 6: wrapped sales order creation in try/except (non-fatal, WARN log) so purchase → inventory → listing completes. `dealsdesk_agent.py` imports `deal_decision_engine` at module load — restart `dealsdesk-agent.service` after patching the engine.

### ⚠️ PITFALL — Scheduler frozen warnings (dealsdesk gateway)

`scheduler_watchdog.sh` logs "CRITICAL: Scheduler frozen!" when the dealsdesk Hermes gateway scheduler lags; a tick force-runs (10:30 job ran at 10:45, 11:00 at 11:26). This lag can drop the daily production report (missed Aug 5). Watch: if the ~13:00 daily report is late twice in a row, investigate the gateway scheduler.

### ⚠️ PITFALL — Content Planning Directive Required Before DealsDesk Drafting

Before DealsDesk begins research and drafting for any content topic, a content planning directive must be formally issued and approved by Brian. The directive format is defined in `vp-content-strategies/references/content-planning-directive.md`.

**Workflow:**
1. Altair writes the directive with topic, channels, blog count, and tone.
2. Brian reviews and approves channel mix and blog count.
3. Altair sets `GO AHEAD: yes` and delivers the directive to DealsDesk.
4. DealsDesk begins the research phase (benchmarks, platform specs, pricing).
5. DealsDesk drafts content pieces per the plan.
6. Each piece is verified against Brian's preferences before publishing.

**Brian's content rules (non-negotiable):**
- No flip narrative — do not frame content around hardware flipping
- No struggle story — do not narrate the personal build journey
- AI infrastructure focus — when the topic is AI, talk about the hardware that enables it
- Authoritative, data-driven tone — lead with benchmarks, specs, and verified data
- Be nice — professional and helpful, not pushy or salesy

**Verification:**
- Confirm `GO AHEAD: yes` is set in the directive before starting research
- Confirm channel mix and blog count have Brian's explicit approval
- Confirm all pricing has source attribution (Gemini Pro with date, PicClick, eBay sold comps, or seller URL)

## Scraper Module Pattern (For Vendor Discovery)

Each scraper module follows this structure:

```python
def scrape() -> list[dict]:
    """Fetch raw data from source."""
    pass

def parse(raw_data: list[dict]) -> list[dict]:
    """Parse into structured dict: title, price, source_url, specs, seller."""
    pass

def validate(parsed: dict) -> dict:
    """Scam detection, spec verification, price cross-check."""
    pass

def save(parsed: dict) -> bool:
    """DB write to system_operations_log + deal_pipeline."""
    pass

def run() -> dict:
    """Orchestrate: scrape → parse → validate → save → log."""
    pass
```

**All scrapers follow the same pattern as the price calculators:**
- DB logging to `system_operations_log` (no file-based logs)
- Structured output dicts
- Penny-tier routing for grunt work
- Callable with `--check` flag