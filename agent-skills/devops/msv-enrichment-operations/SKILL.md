---
name: msv-enrichment-operations
description: "MSV enrichment ops: 30K/day full person writes (people.people.msv_date), scraper fleet, feeder, monitors."
tags:
  - msv
  - enrichment
  - playwright
  - throughput
  - operations
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


## 📚 SUPPORT FILES
- `references/msv-target-clarification.md` — Clarifies the evolution of MSV daily targets (6K → 30K) and how to interpret legacy diagnostics

# MSV Enrichment Operations Playbook

## ⭐ CANONICAL METRIC & MONITORING — Brian-locked 2026-09-09 (READ FIRST)

Overhaul session detail: `references/msv-metric-overhaul-2026-09-09.md`.
Canonical spec on disk: `/home/agents/workspace/specs/msv-30k-metric-spec.md`.

1. **1 scrape = 1 fully successful person write.** Count =
   `SELECT COUNT(*) FROM people.people WHERE msv_date >= <midnight America/Chicago>`.
   msv_date is set ONLY on a successful write of found data (emails/addresses/
   relatives as present). A person whose page legitimately has NO relatives/emails/
   addresses is STILL a success — never invent data for a fake success (Brian rule:
   never hallucinate).
2. **NEVER measure MSV via people.tasks status flips** ('done'/'completed' include
   mass markings with no person write — the old 89K-144K/day lie while real writes
   were ~13K/day).
3. **GOAL = 30,000 person writes/day = 1,250/hr avg** (floor 375/hr = behind,
   62/hr = stalled). Old 6K/15K/65K targets retired.
4. **Backlog = BY DESIGN (self-work-creating system):** each scrape reveals relatives
   -> each relative becomes new work. NEVER flag/alert queue size. Feeder's job is
   CLEANLINESS of the pool, not size.
5. **Feeder reality (msv_task_queue.py):** the old 80-99 scorer is DEAD — people.people
   has NO msv_task_score / msv_status / phone columns; that code crashed the moment
   the guard let it run. public.msv_queue (legacy fast queue) frozen since Jun 22 =
   dead path; scrapers claim people.tasks. Pending ~795K is 97.6% real unenriched
   people (superseded ~2.4%, junk ~1.4K = the only noise). Feeder now terminalizes
   superseded/junk (5K/tick) and tops the clean pool up to >=2,750 (MN/WI/ND/SD first).
   - **Free-model occupation enrichment (Sep 16, 2026):** When DeepSeek is NEGATIVE (hard stop), local llama.cpp on port 36909 can suggest occupations for missing records via simple text prompts (qwen2.5:7b). Safe for occupations only — do NOT fabricate emails/phones. public.msv_queue (41,720 pending) is legacy/frozen since Jun 22 — do NOT process from it; it's a dead path. Use `people.tasks` as the real queue. Occupation suggestions require human verification before being marked as verified contacts.
6. **Vera enrichment is UNRELATED to MSV** — separate pipeline, never mix metrics/
   goals/alerts (Brian directive).
7. **Consumers (all fixed 2026-09-09 to read the one metric):** SBOS 5-min bar
   (msv_metrics_tracker.sh -> successbrian_os.daily_msv_metrics, goal 30000);
   production_hourly + production_daily (production_tracker.py — MSV daily totals
   computed DIRECTLY from people.people.msv_date, never summed from running counters);
   15-min spotcheck (msv_spotcheck.py persons metric; relatives source IN
   ('msv_scraper','msv_verified')); hourly watchdog (check_msv_throughput.py: direct
   msv_date rate vs 1,250/h, floor 375); Lyra heartbeat (lyra ecosystem-health-monitor
   skill DIRECTIVE 2026-09-09). Deactivated: production_targets msv_enrich_pending +
   msv_lookup_throughput (backlog metrics = noise by design).
8. **Re-scrape churn:** msv_date stores the LATEST write; a re-scrape today moves a
   row out of yesterday's bucket, so historical day totals drift downward and today's
   count includes re-scrapes. Today's bar = unique people whose latest successful
   write is today (that IS the goal). Rollup equals the direct count only at the same
   instant — always verify that way.

## ⚠️ DATA QUALITY 2026-09-09 — addresses never canonicalized + bulk sources lump same-name people

Auditing write QUALITY (not just volume) exposed two compounding integrity problems:

1. **✅ FIXED 2026-09-10 — MSV now writes canonical addresses.** The three active
   scrapers (msv_scraper_v3.py, msv_scraper_firefox.py, verified_msv_scraper.py) now
   persist addresses to `people.addresses` via the shared helper
   `/home/people_enricher/scrapers/msv/msv_writers.py` (`write_addresses`), which
   normalizes both the dict shape `{street,city,state,zip}` and the legacy flat-string
   shape `"123 Main St, City, ST 12345"`, then inserts with `ON CONFLICT` against the
   existing partial unique index `people.idx_addresses_unique (person_id, street, city,
   state) WHERE street IS NOT NULL AND city IS NOT NULL`. Relatives already went to
   `personal_connections` via `_seed_relatives`/`_write_related_to`. Historical stranded
   blobs were backfilled (2.14M addresses, 550K relatives) by
   `/home/people_enricher/scrapers/msv/backfill_addresses_relatives.py` (idempotent).
   ALSO FIXED in the same session: msv_scraper_v3.py's "found" branch called
   non-existent functions (`_find_or_create_profile`, `_write_person_phones`,
   `_mark_person_verified`, …) left over from a bad copy-paste of verified_msv_scraper
   code, so the 20-instance v3 fleet scraped data then threw NameError and wrote
   NOTHING; its found-branch now mirrors firefox (`_update_people_enrichment` +
   `_seed_relatives`) and its emails are now gated via `email_gate`. `scraped_profiles`
   was also empty (0 rows) due to a `scraped_profiles` vs `profiles` key mismatch — fixed.

   Original problem this replaced: scrapers parked addresses + relatives in
   `extra_data` JSON (`msv_addresses` / `msv_relatives` keys) with NO
   `INSERT INTO people.addresses` in the scraper code. Result was
   `people.addresses` covering ~38,827 distinct people out of ~210M (~0.02%) while the
   fresh MSV cohort showed 0 canonical addresses and ~11.5% of records carried an
   address only in raw JSON. Emails/phones landed in their real tables; addresses
   stopped at the JSON blob.
2. **Name-only bulk sources lump distinct same-name people onto one person_id.**
   `people.addresses` = 1.1M rows for only 38,827 people (~29 rows/avg). 86% of
   address-bearing people have addresses in 3+ cities / 2+ states. Worst offenders:
   `fec_donor` "AMY ROY" = 249 addresses across 40 states (different donors nationwide),
   "PAUL GREENBERG" = 239 across 37 states. The writer keyed on first+last name with no
   state/city/age disambiguation, so every same-name donor merged onto one id.

**Reusable detection (any child table):** a long tail of 50–100+ child rows per parent =
lumping, not a frequent mover. Confirm with `count(DISTINCT state)`/`city` per parent —
a real person rarely spans 3+ states.
```sql
SELECT cnt, count(*) FROM (SELECT person_id, count(*) cnt FROM people.addresses GROUP BY person_id) x GROUP BY cnt ORDER BY cnt DESC;
SELECT count(*) FROM (SELECT person_id FROM people.addresses GROUP BY person_id HAVING count(DISTINCT state)>1) x;  -- lumped count
```

**Metric consequence:** `msv_date` writes count discovery, not completed enrichment.
Treat a record as "enriched" only when it has ≥1 email or phone; persist addresses to
`people.addresses` (not just JSON) and disambiguate bulk sources by state/city before
linking. The "30K/day full person writes" framing overstates usable output.

## Live Status Quick Check

When asked how MSV is doing right now, answer from current output rather than stored documentation:

1. Query successful `people.people.msv_date` writes over 5/15/30/60-minute windows, today, and `max(msv_date)`.
2. Confirm active scraper/worker units.
3. Inspect feeder/collector MainPID, Result, NRestarts, and recent logs.
4. Treat a oneshot unit shown as `activating/start` as unverified—not failed—until its process and logs are checked.
5. Report the current rate, today's writes, and last-write freshness. Do not lead with backlog.

Reference: `references/live-status-report-validation-2026-09-09.md`.

## PITFALLS — monitor/consumer class (Sep 9, 2026 cleanup session)

- **If MSV pace/feeder stalls but the fleet looks fine, suspect EXTERNAL DB
  saturation first.** 2026-09-09: load 51 with feeder ticks blocked ~1h and worker
  claims slowed — root cause was NOT MSV. Two Oliabo-side processes were
  full-scanning the 209M-row people.people table for days (scout-worker.service
  with 17× `city ILIKE '%x%'` scans; a 2-min while-true routing loop stacking with
  its own hourly cron). Full hunt + fixes + the pg_stat_activity→ss→ps diagnostic
  chain + the standing "no full scans on people.people" rule:
  `references/msv-db-saturation-hunt-2026-09-09.md`. TL;DR: pg_cancel_backend the
  orphaned queries first, then stop the parent/unit; a killed client never cancels
  its server-side query; flock-guard any cron that runs the same script as a loop.
- **Hourly full COUNT(*) on 209M-row people.people = 3.5-min saturator** (was in
  production_tracker collect_msv_people for people_with_email). Use the pg_stats
 estimate (null_frac × reltuples) — see reference above for the SQL.
 - **jsonb key lookups on people.people: gate on `extra_data ? 'key'` BEFORE any
 `->>'key' LIKE`.** The GIN (idx_people_extra_data) turns a 209M-row scan into the
 few-thousand rows that actually carry the key (real case: mirror_from exists on
 only 42,579 rows → ~5,000x). Semantically safe — rows missing the key never matched
 the LIKE anyway. For exact values prefer `extra_data @> '{"k":"v"}'`.
 - **CREATE INDEX CONCURRENTLY + client timeout = INVALID index.** Killing the client
 mid-build (foreground timeout, session drop) leaves an unusable index
 (`pg_index.indisvalid=f`); re-running IF NOT EXISTS can die INVALID again too.
 `DROP INDEX CONCURRENTLY IF EXISTS`, then rebuild as a background task with
 notify_on_complete — never babysit the build in a foreground command.
 - **Subprocess-psql scripts need `PGOPTIONS=-c statement_timeout=...`** in the env of
 every sql()/sql_rows() helper, or any rewritten query can still pin the DB on a bad
 plan. (scout_worker.py pattern.)
- **Source-tag drift after scraper-generation swap = false-zero monitors.** When one
  scraper generation is decommissioned and its successor writes the SAME table under a
  DIFFERENT source tag, every monitor filtering on the old tag silently reads zero while
  data flows. Real case: spotcheck "relatives: 0/hr" queried `personal_connections
  WHERE source='msv_verified'` (verified-msv-scraper@1-8, retired Aug 28) while the
  current v3/firefox writers tag `source='msv_scraper'` (~29K/24h, ~750-890/hr real).
  Rule: after any scraper replacement, grep the NEW code's INSERT source tags and update
  every consumer filter (IN both old+new tags during transition).
- **Hourly→daily rollups must MAX cumulative metrics, never SUM.** `completed_today` is a
  running since-midnight counter each hour; SUM over 24h produced the fake 144K/202K
  production_daily rows vs 12.3K real. Generic fix:
  `SELECT CASE WHEN bool_or(is_rate) THEN sum(metric_value) ELSE max(metric_value) END
  FROM production_hourly ...` — applies to ANY pipeline's rollup, not just MSV. MSV daily
  totals additionally compute DIRECT from people.people.msv_date (immune to missing
  hourly buckets from slow/orphaned hourly cron runs).
- **enrich_tracker.py (systemd msv-enrich-tracker, 30-min) also wrote task-flip
  `completed_today` into pipeline_throughput ('msv_enrich' rows).** Fixed to real
  msv_date writes (`get_writes_today()`); historical task-flip values were NULLed (not
  deleted) so readers see "unknown", not a lie. When you change a metric definition,
  sweep the legacy table for pre-change rows and NULL them.
- **Feeder coding traps (msv_task_queue.py, asyncpg):** `conn.execute()` returns a
  status STRING, not a cursor — for rowcounts use
  `await conn.fetchval("WITH upd AS (UPDATE ... RETURNING id) SELECT COUNT(*) FROM upd")`.
  In SQL regex char classes a dash before a space is an INVALID RANGE
  (`'^[A-Za-z''- ]+$'` crashes with InvalidRegularExpressionError) — put '-' last:
  `'^[A-Za-z'' -]+$'`.
- **205M-row people.people: never run 3 separate COUNT range scans** (hour/day/3h each
  seq-scan risk). One indexed pass with conditional FILTERs:
  `SELECT COUNT(*) FILTER (WHERE msv_date > now()-'1 hour'), COUNT(*) FILTER (WHERE
  msv_date >= CURRENT_DATE) FROM people.people WHERE msv_date > now()-'3 hours'` (~0.3s),
  plus partial indexes `people.emails(created_at) WHERE source='msv'` and
  `people.personal_connections(created_at) WHERE source IN (...)`.
- **Consumer completeness:** after this overhaul the full consumer set is: SBOS 5-min bar
  (msv_metrics_tracker.sh), production_hourly/production_daily (production_tracker.py),
  15-min spotcheck, hourly watchdog (check_msv_throughput.py), 30-min enrich_tracker
  (pipeline_throughput 'msv_enrich'), Lyra heartbeat, and the manual
  `enrich_tracker.py --daily/--status` reports (now real-writes too). Retired: stale
  python twin `msv_metrics_tracker.py` (moved to .legacy-superseded-20260909 — the .sh
  is canonical), production_targets msv_enrich_pending/msv_lookup_throughput (deactivated).
- **Verification gate pattern:** after editing metric consumers, write a drift-proof
  ad-hoc gate — rollup checks read rolled vs direct in the SAME python process (separate
  queries drift apart at ~20 writes/min), tracker checks use a ±50 tolerance, feeder
  asserts run read-only (limit=0). 15/15 passed 2026-09-09.

## Core Problem
Pipeline crashed at 06:44 daily (Playwright driver memory leak). Throughput ~12K/day vs 15K target.

## 1. Playwright Driver Health — Root Cause
**Crash:** 06:43:56 daily, "Connection closed while reading from driver" across all workers.
**Cause:** Node.js driver runs 10+ hrs, accumulates memory/fds, dies silently.

**Fix:** Hourly restart cron at :55
```bash
# /home/successbrian/scripts/hourly_browser_restart.sh
pkill -f "playwright/driver/node.*run-driver"
pkill -f "playwright_chromiumdev_profile"
pkill -f "playwright_firefoxdev_profile"
find /tmp -maxdepth 1 -type d -name "playwright_*" -mmin +60 -exec rm -rf {} +
```
Cron: `55 * * * * /home/successbrian/scripts/hourly_browser_restart.sh`

Max driver lifetime: ~65 min. Auto-reconnect on next `browser.new_context()`. ~45s overhead/hr = 1.2% loss. Eliminates 2-3hr crash recovery = net +8-12% throughput.

## 2. Batch Size Optimization — **Limited Impact Alone**
`BATCH_SIZE = 3` → `BATCH_SIZE = 8` in 3 files:
- msv_scraper.py, msv_scraper_firefox.py, msv_scraper_v3.py

**Test result:** Peak throughput 6-7 → 14-16/min (similar peak). **Sustained throughput unchanged** because per-record overhead dominates:
- `browser.new_context()` ~1-2s/record
- `page.goto()` + `wait_for_timeout(2500)` ~3-5s/record
- `human_delay()` 2-4s/record
- Parse ~1s/record
**Total: 7-12s/record sequential** — BATCH=8 just adds more delays per cycle.

## 3. Worker Scaling — Current State
| Workers | Rate/hr | Daily | Notes |
|---------|---------|-------|-------|
| 6 @ 80 | 480 | 11.5K | Current steady state |
| 6 @ 150 (parallel) | 900 | 21.6K | **Target hit with parallel** |
| 10 @ 60 | 600 | 14.4K | If sequential + no delay |
| 10 @ 80 | 800 | 19K | Best margin sequential |

Start workers 7-10:
```bash
cd /home/people_enricher/scrapers/msv
for i in 7 8 9 10; do nohup python3 msv_scraper.py --id=$i > /tmp/msv_scraper_$i.log 2>&1 &; done
```

## 4. Name Validation for Clean Slugs — Input Data Quality
**Requirement:** Only perfect firstname-lastname slugs allowed in work queue — no business names, no junk. (User requirement: Aug 29, 2026)

**Validation Logic** (in all scraper variants: msv_scraper.py, msv_scraper_firefox.py, msv_scraper_v3.py):
- Split full name into first and last name components
- Ensure both first and last name are non-empty
- Validate each part contains only alphabetic characters, hyphens (`-`), or apostrophes (`'`)
- Reject names containing digits, special characters, or business terms

**Code Implementation** (lines 751-755 in msv_scraper.py):
```python
# Ensure perfect firstname-lastname slugs: only letters, hyphens, apostrophes allowed
if not all(c.isalpha() or c in \\\\\\\\\\\\\\\"-'\\\\\\\\\\\\\\\" for c in first_name) or not all(c.isalpha() or c in \\\\\\\\\\\\\\\"-'\\\\\\\\\\\\\\\" for c in last_name):
    _handle_msv_failure(conn, record_id, \\\\\\\\\\\\\\\"Invalid characters in name\\\\\\\\\\\\\\\", \\\\\\\\\\\\\\\"invalid\\\\\\\\\\\\\\\")
    _mark_task_complete(conn, person_uuid, 'msv_lookup')
    return None
```

**Validation in Junk Name Check:**
Additionally, the `_is_junk_name()` function (lines 757-761) filters out obvious junk names before the slug validation, providing layered protection.

**Critical Fix: Missing Prompt_Data Handling (Aug 29, 2026)**
**Discovered:** Upstream `edina-msv-queue` was inserting tasks with `prompt_data = NULL` and `notes = \"auto-queued by edina-msv-queue\"`. Scrapers attempted to validate the notes field as a person name, causing false rejections of valid person records whose actual names were stored in the `people.people` table.

**Root Cause:** When `prompt_data` is missing (NULL), the scraper fell back to using the `notes` field as the name source, attempting to validate metadata like \"auto-queued by edina-msv-queue\" as a person name.

**Fix Applied:** Enhanced all scraper variants to:
1. First attempt to extract name from `prompt_data` (if present and valid)
2. If `prompt_data` missing/invalid, fetch `first_name`, `last_name`, `city`, `state` directly from `people.people` table using `person_id`
3. Only fall back to `notes` if still empty AND notes is not an auto-queue marker
4. Added validation to skip processing notes that contain queue metadata (e.g., \"auto-queued by edina-msv-queue\")

**Code Implementation** (added to all scraper variants):
```python
# If prompt_data is missing (e.g., edina-msv-queue tasks), fetch from people.people
if not first_name or not last_name:
    with conn.cursor() as cur:
        cur.execute(\"\"\"
            SELECT first_name, last_name, city, state
            FROM people.people
            WHERE id = %s
        \"\"\", [person_id])
        row = cur.fetchone()
        if row:
            first_name = first_name or row[0] or ''
            last_name = last_name or row[1] or ''
            city = city or row[2] or ''
            state = state or row[3] or ''

# Fallback to notes only if still empty (but skip if notes is the auto-queue marker)
if not first_name or not last_name:
    if notes and 'auto-queued by edina-msv-queue' not in notes:
        full_name_str = notes
        parts = full_name_str.split()
        first_name = parts[0] if parts else ''
        last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
```

**Validation Logic Enhancement (Aug 29, 2026):**
**Discovered:** Strict per-character validation failed on multi-word last names containing spaces (e.g., \"McCoy III\", \"van der Berg\", \"Clifford-Jones\") because spaces were incorrectly rejected.

**Fix:** Enhanced validation to allow spaces in last names while maintaining strict character rules for each name part:
- First name: only letters, hyphens (`-`), apostrophes (`'`) allowed (no spaces)
- Last name: split by spaces; each part must contain only letters, hyphens, or apostrophes
- This preserves the validation intent while accommodating legitimate multi-word surnames

**Code Implementation** (added to all scraper variants):
```python
# Ensure perfect firstname-lastname slugs: only letters, hyphens, apostrophes allowed
# Allow spaces in last_name (multi-word surnames like \"McCoy III\", \"van der Berg\")
def _valid_name_part(part):
    return all(c.isalpha() or c in \"-'\" for c in part)

first_valid = _valid_name_part(first_name)
last_valid = all(_valid_name_part(part) for part in last_name.split())
if not first_valid or not last_valid:
    _handle_msv_failure(conn, task_id, person_id, \"Invalid characters in name\", \"invalid\")
    print(f\"{prefix}   🚫 Invalid characters in name: {full_name_str}\")
    continue
```

**Session-Verified Effectiveness (Aug 29, 2026):**
- Validation logic confirmed active in both msv_scraper.py and msv_scraper_firefox.py
- Logs show successful processing of real Edina names (Athena Clifford, Maxwell Clifford, etc.) with enrichment results
- Workers processing: 16 Chrome + 16 Firefox instances (32 total) with validation enforced
- Clean names passing validation: MARIE-JANE, O'KEEFE, CABRERA-ALVARADO, BILLY PIERCE, Violet Daunheimer (hyphens/apostrophes allowed)
- Multi-word last names accepted: John Luman McCoy III (after fixing space handling)
- Business names/junk rejected: \"E Clifford\", \"G Clifford\" (too short/single initial), \"auto-queued by edina-msv-queue\" (metadata)
- Technical fixes applied during session:
  * Added missing SEED_BATCH = 100 and TASK_TYPE = 'msv_lookup' to msv_scraper.py
  * Restored missing helper functions (_complete_task, _update_people_enrichment, etc.) from firefox variant
  * Fixed syntax errors and import issues preventing worker startup
  * Implemented proper process management to avoid duplicate worker instances
  * Fixed missing prompt_data handling for edina-msv-queue tasks
  * Enhanced validation to allow spaces in multi-word last names

**Impact:**
- Prevents business names, numeric IDs, and malformed entries from wasting enrichment resources
- Logs invalid attempts for monitoring (_handle_msv_failure with reason \"invalid\" or \"junk\")
- Validation confirmed working via log analysis and direct observation
- Defense-in-depth complement to upstream queue enforcement
- Resolved false rejections of valid person records from edina-msv-queue
- Enabled processing of legitimate multi-word surnames

**Scheduled Cleanup of Garbage Names (Sep 5, 2026):**
The garbage names that bypassed validation (inserted by older scrapers before validation existed) were traced to these source groups in `people.tasks`:
- `msv_scraper` (~1.17M tasks) — recursive relative loops
- `thatsthem_relative` (~442K) — Thatsthem site scraping
- `msv_relative_seed` (~73K) — explicit relative seeding
- `edina_priority` / `edina_auto` (~114K combined) — public record dumps
- `intel_miner` (~40K) — generic open-source name pulls
- `name_resolver` (~26K) — placeholder-generating resolver
- `fl_agents`, `npi_nashville`, `auto_enrich_deepseek`, and smaller one-off scrapers

A scheduled cleanup SQL (`references/msv-garbage-names-cleanup.sql`) now runs every 4–6 hours to:
1. Mark bad pending `msv_lookup` tasks as `failed` (blank, <2 chars, numeric, non-alphabetic, or junk words: unknown/null/n/a/none/test/sample/placeholder)
2. Delete bad `people.people` records in batches (same criteria)
3. Verify the remaining pending task queue has >90% valid names

**Garbage Source Prevention:**
All feeder pipelines should call `is_valid_person_name(first, last)` before inserting into `people.tasks`. This function (to be added to the shared utilities) rejects the same patterns the cleanup SQL catches.

## 4. Real Bottleneck: Per-Record Overhead (Aug 29)
**Sequential processing is the bottleneck, not batch size.**

| Cost per Record | Time | ×8 (BATCH=8) |
|-----------------|------|--------------|
| `human_delay()` | 2-4s | 16-32s |
| `browser.new_context()` | ~1-2s | 8-16s |
| `page.goto()` + `wait_for_timeout(2500)` | ~3-5s | 24-40s |
| Parse/extract | ~1s | 8s |
| **Total per batch** | | **56-96s** |

**Cycles/hour: 37-64** | **Records/hour: 296-512** (same as BATCH=3!)

**Fix: Batch Context Reuse + Parallel Pages**
```python
# Current (sequential):
for rec in records:
    ctx = await browser.new_context(...)
    page = await ctx.new_page()
    await page.goto(url, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT)
    await page.wait_for_timeout(2500)
    result = await extract_person_jsonld(page)
    await page.close()
    await ctx.close()

# Target (parallel):
ctx = await browser.new_context(...)
pages = [await ctx.new_page() for _ in records]
await asyncio.gather(*[page.add_init_script(STEALTH_SCRIPT) for page in pages])
results = await asyncio.gather(*[fetch_profile(page, fn, ln) for page, (fn, ln) in zip(pages, records)])
await ctx.close()
```

**Expected:** 3-4x per-worker throughput → 150-200/hr/worker → 6 workers = 900-1,200/hr = 21K-29K/day.

## 5. human_delay() — Optimization
**Current:** `random.uniform(2.0, 4.0)` per record  
**Better:** Reduce to `random.uniform(0.5, 1.5)` per batch (applied once per batch of 8)  
**Rationale:** Per-record delay adds 16-32s per batch; batch-level delay adds only 0.5-1.5s  
**Impact:** +35% throughput per worker (saves ~15s per batch of 8)  
**Note:** UA/viewport rotation + per-context stealth script provides sufficient anti-bot measures

## 6. Per-Record Fingerprint Randomization — Cloudflare Elimination (Aug 29)
**Problem:** Shared browser context across 8 records = identical fingerprint × rapid requests = Cloudflare blocks (19/10min across 6 workers).

**Fix:** Create fresh context **per record** with randomized fingerprint:
```python
# Per-record randomized fingerprint
ua = random.choice(USER_AGENTS)
vp = random.choice(VIEWPORTS)
locale = random.choice(["en-US", "en-GB", "en-CA"])
timezone = random.choice(["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles"])

ctx = await browser.new_context(
    user_agent=ua,
    viewport=vp,
    device_scale_factor=random.choice([1, 1.25, 1.5]),
    locale=locale,
    timezone_id=timezone,
)
await ctx.add_init_script(STEALTH_SCRIPT)
```

**Result:** **Zero Cloudflare blocks in 60 min** (vs 19/10min before). Workers 4,5,6 previously hit hardest during high concurrency — now all clean.

## 7. Parallel Batch Processing — Architecture Fix (Aug 29)
**Implemented:** Single batch processes 8 records in parallel (max 4 concurrent via semaphore):
```python
semaphore = asyncio.Semaphore(4)
async def bounded_process(rec):
    async with semaphore:
        return await process_record(rec)
tasks = [bounded_process(rec) for rec in records]
results = await asyncio.gather(*tasks, return_exceptions=True)
```

**Per-record context creation inside the semaphore** — each record gets unique fingerprint, 4 run concurrently.

**Results:**
| Config | Rate/hr/worker | 12 Workers | Daily |
|--------|----------------|------------|-------|
| Sequential BATCH=8 | ~52 | 624 | 15K |
| **Parallel BATCH=8** | **100-200** | **1,200-2,400** | **28K-57K** |

**Actual achieved:** 1,333/hr (12 workers) = **31,992/day** (213% of 15K target).

## 8. Worker Process Deduplication — Critical
**Found:** Worker 4 running 3 processes (2 chromium + 1 firefox) vs others at 2 (1 chromium + 1 firefox) or 1.
**Cause:** Stale processes from restarts + firefox variant running independently.
**Fix:** `pkill -9 -f "msv_scraper"` then restart exactly 1 process per worker ID.
**Impact:** Normalized worker spread from 207/hr (top) vs 56/hr (bottom) to **218/hr vs 56/hr** — top 4 workers within 20%, new workers ramping.

## 9. Database Write Optimization — Current Bottleneck (Aug 29)
**Issues identified:**
| Issue | Impact | Fix |
|-------|--------|-----|
| Long transaction (3+ hr) | Holds AccessShareLock on `idx_people_msv_date_notnull` | `SELECT pg_terminate_backend(pid)` |
| DB bloat: 210M live, 4.9M dead tuples | Slow UPDATEs, index bloat | `VACUUM ANALYZE people.people` |
| Write throughput: ~20/min (1,200/hr) | Below task completion rate (1,333/hr) | Batch UPDATEs (8-16 per transaction) |
| 427 "None" msv_result | Confusing metrics | Separate msv_date from msv_result logic |

**Recommended patches:**
1. Kill orphan reconciliation transaction: `SELECT pg_terminate_backend(55425)`
2. Run `VACUUM ANALYZE people.people` (last was 2026-08-25)
3. Batch UPDATEs in `_update_msv_results` — commit per batch of 8, not per record
4. Add partitioning on `msv_date` for 210M row table

## 5. Monitoring Queries
```sql
-- Completions/min (30min)
SELECT DATE_TRUNC('minute', completed_at), COUNT(*)
FROM people.tasks
WHERE task_type='msv_enrich' AND status IN ('completed','done')
  AND completed_at >= NOW() - INTERVAL '30 minutes'
GROUP BY 1 ORDER BY 1;

-- Per-worker rate
SELECT assigned_to, COUNT(*) * 2 as per_hour
FROM people.tasks
WHERE task_type='msv_enrich' AND status IN ('completed','done')
  AND completed_at >= NOW() - INTERVAL '30 minutes'
  AND assigned_to IS NOT NULL
GROUP BY assigned_to ORDER BY 2 DESC;
```

## METRIC GROUND TRUTH — Which Counter Is Real (Sep 9, 2026)

Current goal: **30K scrapes/day** (successbrian_os.daily_msv_metrics.goal = 30000). Four counters exist for the same pipeline and DISAGREE by ~10x. Always verify with the ground-truth counter before reporting throughput or escalating:

1. **REAL scrapes (use this)**: `people.people.msv_date` — actual profile writes (upsert-by-name helper stamps it).
   ```sql
   -- daily real scrapes (people_unified)
   SELECT DATE(msv_date), COUNT(*) FROM people.people
   WHERE msv_date > NOW() - INTERVAL '10 days' GROUP BY 1 ORDER BY 1;
   -- current hourly pace; 30K/day = ~1,250/hr sustained
   SELECT COUNT(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '1 hour';
   ```
   Recent full days (Sep 2026): 3=12.1K, 4=9.0K, 5=5.5K, 6=0.8K (crash), 7=3.5K, 8=12.9K. **30K had never been reached on a full day** as of Sep 9; a sustained 1,200-1,300/hr pace = first genuine 30K day.

2. **INFLATED — people.tasks status flips**: `task_type IN ('msv_enrich','msv_lookup','verified_msv_enrich') AND status IN ('done','completed')`. Counted by `msv_metrics_tracker.sh` (5-min cron → successbrian_os.daily_msv_metrics, goal 30000) AND by ecosystem_central.production_daily `msv_enrich_completed_today`. Sep 8: tasks-based counters showed ~89K-144K "done" while real writes were **12.9K**. Mass task markings (conversions, cleanups) mark done without ever writing a person row. Do NOT govern on this — and do not trust production_daily's `on_track=true` at ~2,000% attainment; its target_value (10,000) is also stale. **BOTH FIXED 2026-09-09:** msv_metrics_tracker.sh now counts people.people.msv_date (goal 30000 row), and production_tracker.py write_daily_rollup computes MSV daily totals DIRECTLY from people.people.msv_date (target 30000; on_track=false + warning alert fired honestly for Sep 8's 12.3K). The inflated historical row (144K for Sep 8) was regenerated to the true 12,321.

3. **FROZEN/LEGACY — `public.msv_queue`**: 41,720 pending, nothing new since **2026-06-22**. Workers do not read it (real queue = people.tasks). Never diagnose from it; the Aug 31 "idle workers, feeder broken" pitfall below was based on this queue and is now a dead path — re-check which table the active scraper generation reads before repeating that fix.

PITFALL — scraper parent CPU is meaningless: `msv_scraper*.py` python parents sit at 0.0% CPU even while working (Playwright work happens in chromium child processes). ps CPU is NOT an idle/stall signal by itself. Real stall signals: journalctl `Cycle complete: processed=0` repeated + `Browser.new_context: Connection closed while reading from the driver` persisting, and flat msv_date hourly deltas. Driver-error spam 0-5 min after the :55 hourly browser restart is normal recovery; still erroring 15+ min after restart = real problem.

PITFALL — liveness ≠ output: `msv_spotcheck.sh` "scrapers: 8/8 active" is process liveness only — it reported 8/8 active while `new_people: 0/hr` and `relatives: 0/hr`. Always pair any liveness check with an output delta (msv_date/hr, emails/hr, new_people/hr) before declaring the fleet healthy.

PITFALL — capped feeder = demand exceeds supply: `msv_task_queue.py feeder` skips feeding when pending exceeds its cap ("Queue already has N pending tasks; feed skipped"). Backlog grew 765K→792K in ~10h net (~2.6K/hr, Sep 8-9); Lyra's recurring "MSV Lookup backlog ~1.42M" warning reflects the same real backlog. A skipping feeder means insert-rate > scrape-rate — fix throughput, not the feeder.

Full session evidence + counter inventory: `references/msv-metric-ground-truth-sep2026.md`.

## 6. Crash Recovery
1. Check driver: `ps aux | grep "playwright/driver/node"`
2. Kill old: `pkill -f "playwright/driver/node.*run-driver"`
3. Kill scrapers: `pkill -9 -f "msv_scraper.py"`
4. Restart fresh
5. Verify completions resume in 2 min

## 10. Duplicate People in mavity_msv Results (Aug 30) — Root Cause: Old Scrapers, Not Current Scraper
**Problem**: One real person (Brittney Brown, Chicago, IL) appears as 32 separate `people.people` records, all sharing `bridget.brown213@gmail.com`. Was initially blamed on the mavity_msv scraper — this was **WRONG**.

**Verification**: Code-traced the mavity_msv scraper end-to-end:
- `_claim_records()` reads existing `person_id` from `people.tasks` queue
- `_write_enrichment()` inserts emails/phones under that `person_id` — **NO** `INSERT INTO people.people`
- `ON CONFLICT (person_id, email) DO NOTHING` prevents duplicate email rows

The mavity_msv scraper does NOT create people. It receives `person_id` from the task queue and writes emails under that ID.

**Actual Root Cause**: 1.23M `msv_lookup` tasks with NULL `source_group`, created June 12 – July 9 by old scrapers that didn't set `source_group`. Those old scrapers created `people.people` records without proper dedup by name+city+state. The mavity_msv scraper processed those bad tasks faithfully.

**Evidence**:
- NULL source_group tasks: `MIN(created_at)='2026-06-12'`, `MAX(created_at)='2026-07-09'`, `COUNT=1,231,892`
- Same person, different `person_id`: `bridget.brown213@gmail.com` → 32 rows, all `Brittney Brown, Chicago, IL` with different IDs
- mavity_msv scraper PID 2301504 has been running clean since Aug 20 junk-email gate

**Fix Options**:
1. Clean up old NULL source_group tasks (1.23M stale `msv_lookup` from June-July)
2. Deduplicate existing `people.people` records (merge by name+city+state)

The email poisoning (role inboxes, list-literals) was real and was fixed. The duplicate people is a separate, older problem.

**Reference**: `references/mavity_msv_poisoning_aug30_2026.md`


## ⚠️ STATUS CORRECTION 2026-09-09 — the "prevention layer" was NOT enforcing
Sections 11-12 below claim idx_people_name_unique "guarantees no new duplicates."
**FALSE — verified 2026-09-09:** the unique index was INVALID (`pg_index.indisvalid=f`
— its Sep 5 concurrent build failed under load and nobody noticed), so it never
enforced. Duplicate (first_name,last_name) enriched groups re-accumulated to **7,188**
while docs and skills claimed the guard was active. RULES:
1. **Any index you rely on for integrity must be checked VALID** — invalid unique
   indexes enforce nothing. Probe:
   `SELECT c.relname, i.indisvalid FROM pg_index i JOIN pg_class c ON c.oid=i.indexrelid
    WHERE c.relname IN ('idx_people_name_unique', ...) AND NOT i.indisvalid;`
   Also sweep whole DBs: invalid indexes are dead weight and confusing — list them with
   `pg_index WHERE NOT indisvalid` (join pg_class/pg_namespace for name+schema).
2. **DROP INDEX ... IF EXISTS with UNQUALIFIED names silently no-ops for non-public
   schemas** — search_path is `$user, public`, so `DROP INDEX CONCURRENTLY IF EXISTS
   idx_people_name_unique` returns "does not exist, skipping" while the people.* index
   survives. ALWAYS schema-qualify: `DROP INDEX CONCURRENTLY IF EXISTS people.idx_...`.
3. **Rebuilding a UNIQUE index fails (→ another invalid) if duplicates exist.** Dedupe
   FIRST (Sep 5 pattern: per-name-group winner = richest extra_data arrays then latest
   msv_date; merge jsonb arrays + reparent emails/phones/personal_connections/pipelines;
   delete losers; batch ~500 groups/commit). 2026-09-09 dedupe tool:
   `/home/people_enricher/workers/msv_dedupe_20260909.py`. Only after duplicates = 0,
   rebuild `CREATE UNIQUE INDEX CONCURRENTLY people.idx_people_name_unique
   ON people.people (first_name, last_name) WHERE extra_data ? 'msv_source'` — as a
   BACKGROUND task with notify_on_complete (foreground timeout kills the build and
   leaves another invalid index).
4. Duplicate check query (fast, GIN-served): `SELECT COUNT(*) FROM (SELECT first_name,
   last_name FROM people.people WHERE extra_data ? 'msv_source' GROUP BY 1,2 HAVING
   COUNT(*)>1) d;`

## 11. Deduplication and Upsert-by-Name Fix (Sep 5, 2026)

**Problem**: The MSV enrichment helper updated rows by `person_id` only, causing duplicate `(first_name, last_name)` rows when the task queue contained multiple tasks for the same name (e.g., from legacy seeds). This led to redundant rows and fragmented enrichment data.

**Evidence**: Query showed dozens of duplicate names (e.g., 28 rows for “Don Hall”) each with partial enrichment (phones, addresses, relatives) that should have been merged into a single canonical record.

**Fix**: Two-part solution applied:

1. **Dedupe existing table** – Collapse each `(first_name, last_name)` group into a single “winner” row, merging enrichment data from all duplicates.
   - Used a set‑based SQL script with window functions to pick the best row per name (scored by non‑null enrichment arrays and latest `msv_date`).
   - Updated winners with concatenated `extra_data` and merged `phones`, `emails`, `addresses` arrays.
   - Deleted loser rows.
   - Ran in batches of ~10 k to avoid transaction timeouts on the 210M‑row table.

2. **Add unique constraint** – Prevent future duplicates:
   ```sql
   CREATE UNIQUE INDEX IF NOT EXISTS idx_people_name_unique
       ON people.people (first_name, last_name)
       WHERE extra_data ? 'msv_source';
   ```

3. **Change enrichment helper** – Upsert by name instead of updating by `id`:
   - First look up `(first_name, last_name)` for the given `person_id`.
   - Then perform:
     ```sql
     INSERT INTO people.people (first_name, last_name, extra_data, msv_result, msv_date, status)
     VALUES (%s, %s, %s, 'found', NOW(), 'enriched')
     ON CONFLICT (first_name, last_name) DO UPDATE SET
         extra_data = people.people.extra_data || EXCLUDED.extra_data,
         msv_result = 'found',
         msv_date   = NOW(),
         status     = 'enriched'
     RETURNING id;
     ```
   - The helper now merges `extra_data` on conflict, ensuring phones/addresses/relatives accumulate over time.

**Result**: Each real person now has exactly one row in `people.people`. Subsequent enrichments from the hardened MSV scraper (or any source) merge new contact data into that row, causing phone/address/relative lists to grow instead of proliferating duplicate rows. The unique index guarantees no new duplicates can appear, even if the task queue accidentally contains multiple tasks for the same name.

**Verification**: After the fix, queries for duplicate `(first_name, last_name)` return zero rows, and enriched records show growing arrays (e.g., one “Eloise Hernandez” row with 18 phones, 25 addresses, 45 relatives).

**Reference**: `references/dedupe-upsert-by-name-sep2026.md`

---

## 12. Recent Session: Upsert-by-Name Enhancement (Sep 2026)

**What changed in this session:**

- **Enrichment helper patched** (`_update_people_enrichment` in `/home/people_enricher/scrapers/msv/msv_scraper.py`, line 522) to perform `INSERT ... ON CONFLICT (first_name, last_name) DO UPDATE SET extra_data = people.people.extra_data || EXCLUDED.extra_data` instead of `UPDATE ... SET extra_data = COALESCE(extra_data, '{}'::jsonb) || %s::jsonb WHERE id = %s`.

- **Unique index created**: `idx_people_name_unique ON people.people (first_name, last_name) WHERE extra_data ? 'msv_source'` — prevents future duplicate enriched rows at the DB level.

- **Why this matters**: Prior code updated by `person_id`, so when the task queue had multiple tasks for the same name (e.g., 28 rows for "Don Hall"), each enrichment pass created a new enriched copy. Now each new enrichment merges into the existing canonical row by name, and the index blocks new duplicates.

- **Performance**: The dedupe of existing 7,220 enriched name groups with duplicates is handled via batched SQL; going forward the upsert pattern prevents the problem from recurring.

**Session notes**: Background dedup scripts hit `query_wait_timeout` on the 210M-row table; switched to row-by-row batched approach with FK reparenting. Full dedup not completed in this session but the *prevention* layer (upsert + unique index) is now active.

## 🚨 PITFALL: Production-Reaction Engine Says "Restart MSV" But Workers Are Already Idle (Aug 31, 2026)

**Symptom**: `production_reactions.py` fires `msv_pipeline.msv_lookup_throughput` critical alerts and tries to `pgrep -f msv_lookup` then `kill -HUP` the PID. Returns "No msv_lookup process found — may need to start fresh" and pings Brian.

**Reality**: The `msv_lookup` binary never existed. Real workers are `msv_scraper.py`, `msv_scraper_firefox.py`, `verified_msv_scraper.py`. At the Aug 31 05:13 run there were **41 of them running**, all at 0.0-0.8% CPU with 3+ hour etime. **They are IDLE, not stalled.** Restarting them does nothing — they have no work because `public.msv_queue` hasn't been fed since June 22.

**Detection sequence** (run BEFORE any kill/restart decision):
```bash
# 1. Are workers running? Count and CPU%
ps -eo pid,pcpu,etime,args --sort=-pcpu | grep -E 'msv_scraper|verified_msv_scraper' | head -20
# If ALL show pcpu < 1% with etime > 30min → IDLE, not stalled

# 2. Is queue empty or full?
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT status, COUNT(*), MAX(created_at), MAX(claimed_at)
  FROM public.msv_queue GROUP BY status"
# If status='pending' COUNT > 0 but MAX(created_at) is months old → queue stale, NOT worker issue

# 3. Is the feeder broken? (people.people → msv_queue)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT COUNT(*) FILTER (WHERE created_date > NOW() - INTERVAL '24 hours') as people_24h,
         (SELECT COUNT(*) FROM public.msv_queue WHERE status='pending' 
            AND created_at > NOW() - INTERVAL '24 hours') as new_queue_24h
  FROM people.people"
# people_24h=87K but new_queue_24h=0 → FEEDER BROKEN, not workers
```

**Distinction**:
| Symptom | Cause | Restart? |
|---------|-------|----------|
| Workers running, queue empty, CPU < 1% | FEEDER broken | No — restart feeder |
| Workers running, queue full, CPU < 1% | Workers crashed silently | Yes — kill + restart |
| Workers running, queue full, CPU > 50% | Workers fine, queue catching up | No — just slow |
| No workers running | Service stopped | Yes — restart service |
| Workers running, queue full, last `claimed_at` > 1h ago | Workers stuck on DB lock | Maybe — check `pg_stat_activity` first |

**Fix path** (when authorized):
1. Kill the 41 idle workers to free ~80GB RAM: `pkill -f msv_scraper.py; pkill -f msv_scraper_firefox.py; pkill -f verified_msv_scraper.py`
2. Restore feeder: 15-min cron that does `INSERT INTO public.msv_queue SELECT id, first_name, last_name, city, state, 5 FROM people.people WHERE created_date > NOW() - INTERVAL '1 hour' AND id NOT IN (SELECT person_id FROM public.msv_queue WHERE status='completed') LIMIT 1000`
3. Restart workers 6-10 fresh after feeder populates queue
4. Patch `production_reactions.py` to query `pgrep -E 'msv_scraper|verified_msv_scraper'` instead of `pgrep -f msv_lookup`

**Reference**: `references/business-enrichment-gap-sep2026.md`

## 12. Recent Session: Deduplication and Upsert-by-Name Enhancement (Sep 2026)\n\n**What changed in this session:**\n\n- **Enrichment helper patched** (`_update_people_enrichment` in `/home/people_enricher/scrapers/msv/msv_scraper.py`, line 522) to perform `INSERT ... ON CONFLICT (first_name, last_name) DO UPDATE SET extra_data = people.people.extra_data || EXCLUDED.extra_data` instead of `UPDATE ... SET extra_data = COALESCE(extra_data, '{}'::jsonb) || %s::jsonb WHERE id = %s`.\n\n- **Unique index created**: `idx_people_name_unique ON people.people (first_name, last_name) WHERE extra_data ? 'msv_source'` — prevents future duplicate enriched rows at the DB level.\n\n- **Why this matters**: Prior code updated by `person_id`, so when the task queue had multiple tasks for the same name (e.g., 28 rows for \"Don Hall\"), each enrichment pass created a new enriched copy. Now each new enrichment merges into the existing canonical row by name, and the index blocks new duplicates.\n\n- **Performance**: The dedupe of existing 7,220 enriched name groups with duplicates is handled via batched SQL; going forward the upsert pattern prevents the problem from recurring.\n\n**Session notes**: Background dedup scripts hit `query_wait_timeout` on the 210M-row table; switched to row-by-row batched approach with FK reparenting. Full dedup not completed in this session but the *prevention* layer (upsert + unique index) is now active.\n\n**Verification**:\n- Unique index exists: `idx_people_name_unique` on `(first_name, last_name) WHERE extra_data ? 'msv_source'`\n- Upsert patch confirmed: `_update_people_enrichment` uses `INSERT ... ON CONFLICT (first_name, last_name) DO UPDATE`\n- Enriched rows: 42,536 → unique names: 21,427 → duplicate rows to collapse: 21,109\n- Hardened MSV scraper active: 5 queries observed in `pg_stat_activity`\n\n### 🛠️ Action Items from Session
1. **DeepSeek**: Manual top-up required at platform.deepseek.com/account
2. **Data quality**: Add NOT NULL + default 'unknown' for occupation at ingestion
3. **Oliabo leads**: Triage 1,155 missing emails (bump/reassign/mark-cold)
4. **Cron jobs**: Verify BOTH layers for any "\\\"healthy but silent\\\" job"

## 14. Session 2026-09-06: MSV v3 deployment, feeder restart, worker pause, DeepSeek negative

**Critical actions taken:**
- Deployed v3 scraper (`msv_scraper_v3.py`) to the 20 Chrome `msv-scraper@*` services via `ExecStart` update, `daemon-reload`, and restart.
- Restarted feeder and collector services (`msv-task-queue-feeder`, `msv-task-queue-collector`) and their timers to replenish the 2,750‑record fast queue every 2 h.
- Paused crash‑loop workers (`msv-optimized-worker@1‑6`, `msv-hardened@1‑4`) to eliminate restarts while preparing v3 deployment.
- Verified per‑record fingerprint randomization and browser rotation (MAX_CONTEXTS_PER_BROWSER=50, MAX_PAGES_PER_CONTEXT=1) are active, eliminating Cloudflare blocks on stable workers.
- DeepSeek balance remained negative (−$0.35), maintaining hard stop for DeepSeek‑funded enrichment (vera_enricher, etc.); manual top‑up required at platform.deepseek.com/account.

**Results observed:**
- Enriched today rose from 1,755 to ~1,760 after v3 restart; per‑worker throughput began climbing as fresh tasks flowed from the feeder.
- Queue status: 41,720 pending / 8,280 completed (feeder actively refreshing).
- No further Cloudflare‑related errors in worker logs post‑v3 launch.

**Next steps:**
1. Bring paused workers to v3 (update their service files).
2. Allow feeder to replace stale backlog with freshly‑scored tasks.
3. Monitor per‑worker rate via `psql` query targeting `msv_enrich` completions.
4. Top up DeepSeek if vera enrichment is desired.

## 14. Session 2026-09-06: MSV v3 deployment, feeder restart, worker pause, DeepSeek negative

**Critical actions taken:**
- Deployed v3 scraper (`msv_scraper_v3.py`) to the 20 Chrome `msv-scraper@*` services via `ExecStart` update, `daemon-reload`, and restart.
- Restarted feeder and collector services (`msv-task-queue-feeder`, `msv-task-queue-collector`) and their timers to replenish the 2,750‑record fast queue every 2 h.
- Paused crash‑loop workers (`msv-optimized-worker@1‑6`, `msv-hardened@1‑4`) to eliminate restarts while preparing v3 deployment.
- Verified per‑record fingerprint randomization and browser rotation (MAX_CONTEXTS_PER_BROWSER=50, MAX_PAGES_PER_CONTEXT=1) are active, eliminating Cloudflare blocks on stable workers.
- DeepSeek balance remained negative (−$0.35), maintaining hard stop for DeepSeek‑funded enrichment (vera_enricher, etc.); manual top‑up required at platform.deepseek.com/account.

**Results observed:**
- Enriched today rose from 1,755 to ~1,760 after v3 restart; per‑worker throughput began climbing as fresh tasks flowed from the feeder.
- Queue status: 41,720 pending / 8,280 completed (feeder actively refreshing).
- No further Cloudflare‑related errors in worker logs post‑v3 launch.

**Next steps:**
1. Bring paused workers to v3 (update their service files).
2. Allow feeder to replace stale backlog with freshly‑scored tasks.
3. Monitor per‑worker rate via `psql` query targeting `msv_enrich` completions.
4. Top up DeepSeek if vera enrichment is desired.\n\n**Critical Learnings from Sep 4 2026 session that enhance the two-layer cron bug pattern:**\n\n### 🔴 DeepSeek Balance Went NEGATIVE −$0.35 @ 22:40 UTC\n- **Confirmed hard stop**: `is_available=false` is now a confirmed hard stop for enrichment, not just a forecast\n- **Automated checks blocked**: CloudFront checks are blocked — manual top-up at platform.deepseek.com/account required\n- **ALL DeepSeek-funded enrichment halts** at negative balance\n- **Balance-check fix DEPLOYED**: `scripts/check-deepseek-balance.sh` was reading from wrong config — now correctly detects negative balance before enrichment runs\n\n### 🔴 Two-Layer Cron Bug CONFIRMED Fleet-Wide\n**Layer 1 = scheduler dead despite healthy gateway + valid keys**\n- Example: last_run_at stale since Jun 15 in dead-mlm despite healthy gateway\n\n**Layer 2 = followup job queries wrong table**\n- Example: lead_scraper.email_events instead of people.email_tracking\n\n**Detection Procedure Enhanced**:\nAny agent with \"healthy but silent\" cron must check BOTH layers:\n1. **Layer 1 (Scheduler Health)**:\n   - `last_run_at` timestamps recent? (not stale since weeks/months)\n   - Gateway showing healthy status?\n   - Valid API keys present?\n\n2. **Layer 2 (Job Execution)**:\n   - Followup job querying correct table? (verify table names in SQL)\n   - Script field points to existing file?\n   - DeepSeek balance > $0? (for enrichment jobs)\n   - No auth errors in logs?\n\n**Real-World Examples from Session**:\n- **Oliabo-lead**: Healthy gateway but last_run_at stale since Jun 15 (Layer 1) + querying wrong table (Layer 2)\n- **Vera-enrich-cycle-001**: Used 'prospecting' (category misused as skill) instead of enrichment-pipeline (Layer 2 misconfiguration)\n- **DeepSeek enrichment jobs**: Showing last_status: ok with recent last_run_at but zero output due to negative balance (Layer 2 credential failure)\n\n### 📊 Session 2026-09-04 System State\n- **DeepSeek balance**: −$0.35 @ 22:40 UTC (confirmed hard stop)\n- **General Scout**: 67 fresh terms → 588 podcasts, 296 feeds w/ email, 67 unique emails (0 new - all dupes)\n- **Duplicate issue**: 115 people records NULL occupation (prevents targeted enrichment routing)\n- **Email gap**: 1,155 Oliabo leads missing emails — Vera enrichment backlog is biggest revenue unblock\n- **Disk pressure relieved**: 73% (484G free, improved from 89% AM)\n- **Load average**: 19.63 (down from 54.84)\n\n### 🛠️ Action Items from Session\n1. **DeepSeek**: Manual top-up required at platform.deepseek.com/account\n2. **Data quality**: Add NOT NULL + default 'unknown' for occupation at ingestion\n3. **Oliabo leads**: Triage 1,155 missing emails (bump/reassign/mark-cold)\n4. **Cron jobs**: Verify BOTH layers for any \"healthy but silent\" job\n