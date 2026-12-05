---
name: knowledge-reverification-cadence
description: Re-verify stale rules/decisions on Brian's 14-day cadence.
version: 1.2.0
tags: [knowledge, freshness, recheck, anythingllm, decisions]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Knowledge Re-verification Cadence

Brian's ecosystem changes very fast, so every rule/decision is re-verified on a schedule rather than assumed permanent.

## The Rule (Brian, Sep 2026)

- Default cadence: 14 days. Brian sets monthly/quarterly/annual case-by-case, or "never" for immutable facts.
- When an item passes its cadence, it's flagged and re-asked of Brian ONE at a time: "On [date] you locked [rule]. Still true?"
- Answer = confirm / change / drop. Either way, reset the clock (last_verified_at = now()).

## Registry

- Table: `ecosystem_central.altair.recheck_registry` (schema exists in the DB).
- Columns: subject, content, category, source, cadence_days (14/30/90/365, NULL=never), cadence_label ('14d'/'monthly'/'quarterly'/'annual'/'never'), last_verified_at, status ('active'/'pending_recheck'/'dropped'/'superseded'), verified_by, note.
- Bootstrapped Sep 2026: swept AnythingLLM -> 720 docs -> 568 unique rows (source-dedup), all cadence 14d, last_verified_at=now().
- Due logic: `last_verified_at IS NULL OR (cadence_days IS NOT NULL AND last_verified_at + (cadence_days||' days')::interval <= now())`.

## Workflow

1. Daily scan flags due items -> status='pending_recheck'.
2. Altair presents each to Brian one at a time (one idea/question, plain words).
3. Brian confirms/changes/drops -> update content + last_verified_at=now() + status='active'.

## Content-level drill (not yet built)

568 is the DOCUMENT count, not the rule count — each doc holds many individual facts/rules. The deeper pass: DeepSeek broad-scans docs for candidate discrepancies -> Chuck does pairwise "do these two claims conflict?" confirm (98% target) -> deterministic search finds the exact doc+line locations (models must NOT hallucinate locations).

## Registry Table Availability (UPDATED — 2026-11-14)

**Registry now PERSISTS across sessions** (as of 2026-11-14): `altair.recheck_registry` in `ecosystem_central` DB has 991 rows at cron start — the "does not persist" pattern ended. Still CREATE IF NOT EXISTS for safety, but expect it to be populated.

**Schema location:** `ecosystem_central.altair.recheck_registry`. All cron queries target `ecosystem_central` DB — always connect to that DB explicitly.

**CRITICAL: `altair.second_brain` is the target for reverification summaries, NOT `public.second_brain`.** In the SQL file, use `INSERT INTO altair.second_brain` — if you accidentally write `public.second_brain`, the INSERT will execute silently but rows go to the wrong table (the search_path in the altair DB routes it). Always verify post-write: `SELECT id, topic FROM altair.second_brain ORDER BY id DESC LIMIT 3;` to confirm rows landed where expected. (2026-11-09 lesson: INSERT into `public.second_brain` executed without error but rows appeared in `altair.second_brain` — trust the verification step.)

```sql
-- Create in altair schema (do this first, every run):
CREATE TABLE IF NOT EXISTS altair.recheck_registry (
    id SERIAL PRIMARY KEY,
    subject VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(100),
    source VARCHAR(255),
    cadence_days INTEGER,
    cadence_label VARCHAR(20),
    last_verified_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',
    verified_by VARCHAR(100),
    note TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
-- Then query: SELECT COUNT(*) FROM altair.recheck_registry;
```

## Cron Autonomous Mode (Continuous Fact Re-Verification)

The skill directive includes a continuous autonomous loop for cron jobs. When running in cron mode (no user present):

1. Scan `altair.second_brain` for 3 stale-fact categories:
   - `expires_at <= now() + interval '3 days'` (about to expire)
   - `created_at < now() - interval '14 days' AND (confidence NOT IN ('high', 'verified', 'confirmed', 'critical') AND confidence NOT LIKE '0.9%' AND confidence NOT LIKE '0.95%')` — confidence is VARCHAR, not numeric. Actual stored values include '0.7', '0.75', '0.85', '0.9', '0.90', '0.92', '0.95', '0.98', '8', '80', '95', 'confirmed', 'critical', 'expired', 'high', 'inferred', 'low', 'medium', 'verified'. Never compare confidence as a number.
   - `verification IS NULL OR verification = 'unverified'`
2. Also process any `altair.recheck_registry` rows due today (skip if table does not exist).

**Connection target**: On K11, PostgreSQL is LOCAL (no -h flag needed, connect to `ecosystem_central` directly). Remote host 100.118.53.47 is Node Zero — DO NOT use it for re-verification queries from cron running on K11. Use `psql -U successbrian -d ecosystem_central -f /tmp/query.sql` (no -h).
3. For each stale fact: re-check against live DB/web, UPDATE (refresh content/confidence/expires_at), or FLAG for Brian with a clear note. NEVER delete — mark expired (expires_at = now()) or update.
4. Write a summary to `altair.second_brain` with topic `reverification-YYYY-MM-DD-HH`, category `reverification`. **CRITICAL: `altair.second_brain` is the target table, NOT `public.second_brain`.** In the SQL file, use `INSERT INTO altair.second_brain` — if you accidentally write `public.second_brain`, the INSERT will execute silently but rows go to the wrong table (the search_path in the altair DB may route it, or it silently fails). Always verify post-write: `SELECT id, topic FROM altair.second_brain ORDER BY id DESC LIMIT 3;` to confirm rows landed where expected. (2026-11-09 lesson: INSERT into `public.second_brain` executed without error but rows appeared in `altair.second_brain` — trust the verification step.)
5. Verify DB writes with an ad-hoc script using INNER containment (not LEFT/STARTS WITH) since psql truncates long content at ~2000 chars in table format. Use `-t -A` flags for raw output and `RIGHT(content, N)` or `content LIKE '%substring%'` for verification checks.
6. **INSERT long content via file, not inline shell** — multi-line INSERTs with special chars fail under shell quoting in cron. Two approaches:
   - **Shell heredoc** (for terminal/execute_code): `cat > /tmp/insert.sql << 'SQLEOF'` works — shell creates the file, psql -f reads it.
   - **write_file tool**: Write ONLY pure SQL content to the .sql file. The tool handles multi-line natively — do NOT wrap in `cat >` or heredoc syntax. If you embed `cat > file << 'EOF'` inside the .sql file, `psql -f` will try to parse `cat` as SQL → "syntax error at or near 'cat'". (2026-11-04 lesson.)
   Single-quoted heredoc (`'SQLEOF'`) prevents shell variable expansion. Required for any INSERT with >200 chars of content in cron context.

### DeepSeek Balance Conflicts
Multiple second_brain entries may report conflicting DeepSeek balances (e.g., negative hard stop vs. recovered positive). When verifying:
- Check `~/.hermes/shared/llm_fallback_catalog.json` for current `deepseek.available` + `deepseek.balance`
- Check SOUL.md for Brian's most recent statement
- Live API may be blocked (auth fail) — cannot always verify live
- Mark stale balance entries as EXPIRED and flag the conflict for Brian

### Cron Batch Expiry Pattern
When running batch expiry in cron: use a ROLLING WINDOW (e.g., last 7 days of expired entries) rather than expiring ALL time-expired entries at once. This prevents mass-expiry events that blow up the expired count in one shot. Pattern: `UPDATE ... WHERE expires_at <= now() AND expires_at > now() - interval '7 days'`. This spreads expiry across cron runs and keeps the expired count manageable (target ~500-600, not 1000+ in one run).

**WARNING: 7-day window is too wide as default.** Cron 2026-11-09 hit 1072 rows expired. Cron 2026-11-23 hit 995 rows with 7-day window — 3 days is the safe default. Pattern: start with `interval '3 days'`. Only widen to 5-7 days if expired count drops below 200 across multiple consecutive runs. (2026-11-23 lesson: 995 rows expired in single run with 7-day window — confirmed too wide.)

### Lyra-Issue Duplicate Accumulation
Lyra-issue entries accumulate rapidly with near-identical topics (e.g., 'lyra-issue-hit_rate_low' with 108+ copies). Each cron run should check for duplicate-topic accumulation: if any single topic appears >20 times, flag it as systemic noise requiring bulk archival rather than individual re-verification. Pattern: `SELECT LEFT(topic,40), COUNT(*) FROM public.second_brain WHERE topic LIKE 'lyra-issue%' GROUP BY LEFT(topic,40) HAVING COUNT(*) > 20 ORDER BY COUNT(*) DESC`. 

**Archive table `altair.lyra_issue_archive` schema (CRITICAL — actual columns):**
```
id SERIAL PK, topic VARCHAR(255) UNIQUE, issue_description TEXT,
total_duplicates_archived INTEGER, date_range_start TIMESTAMP,
date_range_end TIMESTAMP, first_seen TIMESTAMP, last_seen TIMESTAMP,
most_recent BOOLEAN DEFAULT false, archived_at TIMESTAMP DEFAULT NOW()
```
**INSERT fails on duplicate key** (UNIQUE(topic) constraint). Use UPSERT pattern:
1. INSERT with `ON CONFLICT (topic) DO UPDATE SET total_duplicates_archived=EXCLUDED.total_duplicates_archived, last_seen=EXCLUDED.last_seen, archived_at=NOW()` — handles both new and existing archive rows in one call.
2. After archiving, bulk-expire all duplicate `second_brain` rows: `UPDATE public.second_brain SET expires_at=NOW(), content=content||' [EXPIRED_BY_CRON_LYRA_ARCHIVE]' WHERE topic LIKE 'lyra-issue-<name>' AND id NOT IN (SELECT MIN(id) FROM public.second_brain WHERE topic LIKE 'lyra-issue-<name>' GROUP BY topic)`. This keeps one representative per topic and expires the rest.
3. **Archive counts are historical/cumulative** — current live `second_brain` counts may be lower than archive counts. Each run should UPSERT archive with current live counts, not just INSERT.

**Cron 2026-11-02 lesson**: 3 groups hit >20 threshold (hit_rate_low=92, service_down=76, msv_scraper=37). 202 duplicates expired in 3 UPDATE statements. Existing archive entry (process_dead with 22) was preserved. After archival, verify: `SELECT LEFT(topic,40), COUNT(*) FROM public.second_brain WHERE topic LIKE 'lyra-issue%' GROUP BY LEFT(topic,40)` should show only the 1-representative-per-topic groups below threshold.

**SQL pitfall**: When updating `content` in the same statement as other columns, assign `content` only ONCE in the SET clause. `UPDATE ... SET content = expr, content = content||' [TAG]'` fails with "multiple assignments to same column". Always do: `content = expr || ' [TAG]'` in a single assignment.

### Systemic Registry Issues
- `recheck_registry` may contain many empty rows (vector-recovered placeholders with NULL content). These are NOT individually verifiable. Flag as systemic issue requiring bulk resolution.
- When >200 registry entries have `last_verified_at IS NULL` with empty content, recommend bulk content-fill or archival rather than per-row verification.
- **BULK ARCHIVAL PATTERN** (2026-11-11): When ALL registry entries are empty-content and overdue (e.g., 991/991), do NOT attempt per-row processing. Single UPDATE to mark all as pending_recheck: `UPDATE altair.recheck_registry SET status = 'pending_recheck' WHERE status = 'active'`. Then check if any have non-empty content and mark those too: `UPDATE altair.recheck_registry SET status = 'pending_recheck' WHERE content IS NOT NULL AND TRIM(content) != ''`. This handles the entire registry in two statements. Flag for Brian that the bootstrapped 568-row AnythingLLM sweep is gone and needs re-bootstrapping or archival.
- If `recheck_registry` table does NOT exist (as of 2026-09-18): note in summary, flag for DB creation, proceed without it.
- **Registry content decay pattern (2026-11-14):** 984 of 991 rows have NULL/empty content - systemic issue from vector-recovery placeholders. Only 7 entries have actual content (all operational items: cycle1177 SQL filter, velocity_aggregator, pipeline health, msv_enrich, deepseek balance, velocity_events_rebuild). These entries have no Brian-verified content to re-check against. Recommend bulk archival of empty rows or Brian-led re-bootstrapping.

## Pitfalls

- AnythingLLM "69K documents" figure is STALE — actual is ~720 docs / 568 unique. Query the DB, don't trust old counts.
- AnythingLLM text content lives in the SOURCE FILES on disk (workspace_parsed_files and cache_data are EMPTY in the DB). The metadata->>'url' column points to the original file path.
- A concurrent session/huddle automation appends huddle noise directly to MEMORY.md, pushing it past the 2,200-char limit and breaking the memory tool's round-trip guard. Clean it periodically.
- DL380 #2 is DDR3 (not DDR4); K11 RAM type unverified — don't assume DDR4.
- psql table format output truncates long text at ~2000 chars — always use `-t -A` flags and `content LIKE '%substring%'` or `RIGHT(content, N)` for post-write verification of content fields.
- `brian_decisions` entries may have EMPTY answer fields even when a decision was made — flag these as unresolved.
- DeepSeek balance data may differ across sources (SOUL.md, fallback catalog, second_brain) — always cross-reference all three and flag conflicts. See references/reverification-sql-cron-pattern.md for cross-reference procedure.
- **SQL edits via shell are fragile** — use single-quoted heredoc to file + `psql -f` for any INSERT/UPDATE with >200 chars of content. Inline `-c` fails on parentheses and special chars in cron context. See references/reverification-sql-cron-pattern.md.
- **`verified_by` column does NOT exist on `altair.second_brain`** — setting verification state goes in the `verification` column (string). Always check `\d altair.second_brain` before writing UPDATE statements.
- **`recheck_registry` table may not exist** — confirmed absent as of 2026-09-18. Always run existence check before querying. See Registry Table Availability section.
- **`public.second_brain` DOES NOT EXIST** — confirmed 2026-11-23. All second brain data is in `altair.second_brain`. The `second-brain` skill's references to `public.second_brain` are WRONG (that skill is user-owned, not curator-managed, cannot be patched — recommend `hermes curator adopt second-brain`). The `knowledge-reverification-cadence` skill uses the CORRECT table.
- **CRITICAL: psql delimiter — try pipe first, fall back to tab**. The old rule was "always use tab, pipe breaks on `|` in content." This is WRONG in practice: tab delimiter (`-F '\t'`) has been confirmed to produce single-element split results on multi-column queries (completely wrong). Pipe delimiter (`-F '|'`) worked reliably across all queries in 2026-11-03 scan. **Default to `-F '|'` with `split('|')`**. If a query result fails parsing, check whether content contains `|` — if so, use SQL-level `REPLACE(content, '|', '')` or use tab as fallback. Pattern: `psql -h host -p port -U user -d db -F '|' -t -c SQL` with Python `line.split('|')`. See references/sql-output-parsing.md.
- **psql single-column vs multi-column output** — when querying COUNT(*) or single columns, `split('|')` produces a list of length 1. Accessing `parts[1]` will raise `IndexError`. Always separate single-column queries (use `run_single()`) from multi-column queries (use `run_multi()`). Pattern: for COUNT queries, grab `lines[0]` directly; for multi-col, use `row.split('|')` with bounds checking. This is the #1 cause of cron failure in this skill.
- psql topic whitespace — `altair.second_brain.topic` often has leading/trailing whitespace (e.g., `'lyra-issue-hit_rate_low    '`). When querying with `-F '|'` and `topic` as the first column, pipe-splitting on the result includes the whitespace. Workarounds: (1) use `TRIM(topic)` in SELECT, (2) use `LEFT(topic, 40)` in SQL, or (3) strip in Python after split. Pattern: never trust raw `split('|')[0]` on topic fields without checking for leading whitespace.
- **Batch expiry must exclude `category='reverification'`** — reverification entries self-expire and get re-created each run. Adding them to the expired_by_cron count inflates the total. Always filter `AND category != 'reverification'` in batch expiry queries.

### Confidence Field Numeric Scores (2026-11-06)
Confidence is VARCHAR but may contain numeric score strings (e.g., '50', '29', '35', '95') for measurement data entries like 'Qwen worker hourly' metrics. The low-confidence query (`confidence NOT IN ('high','verified','confirmed','critical') AND confidence NOT LIKE '0.9%'`) will match numeric scores like '29' or '35' even though they're not low-confidence facts. Filter out `category='measured'` from the low-confidence scan to avoid false positives. Pattern: add `AND category != 'measured'` to the low-confidence query.

### people_unified.people Table Scale (2026-11-06)
`people_unified.people` is 211,340,060 rows (160 GB) — NOT the small 53-row table previously documented. Any COUNT(*) or scan on this table will take significant time. When checking enrichment state, query specific columns or use LIMIT. The 4-table schema (people, people_emails, people_occupations, people_addresses) still applies but at massive scale. Do NOT run full table scans on this table from cron.

### TRIM(topic) Dedup Fail Pattern (2026-11-15)
Dedup SQL using `LEFT(topic, N)` FAILS on topics with leading whitespace because `LEFT(' Board decision...', 50)` includes the space while `TRIM(LEFT(' Board decision...', 50))` does not. When a dedup UPDATE returns 0 rows on a known high-count group, check for leading whitespace: `LEFT(topic, N) != TRIM(LEFT(topic, N))`. Fix: use `TRIM(LEFT(topic, N))` in the WHERE clause AND in the GROUP BY. (Cron 2026-11-15: 46 "Redirect all resources" entries evaded dedup because LEFT(topic,50) matched 2 groups — 'Board decision: Redirect all resources...' and ' Board decision: Redirect all available resources...' — but TRIM(LEFT(topic,50)) would have matched them separately, allowing correct per-group MIN(id) selection.)

### Cross-Database Table Location (2026-11-20)
Tables referenced in second_brain entries may live in DIFFERENT databases than the one being queried. The 3 known databases: `ecosystem_central`, `successbrian_os`, `leads_db`. Never assume table location:
1. **Before querying a table, search across all 3 DBs:** `SELECT table_catalog, table_schema, table_name FROM information_schema.tables WHERE table_name='<name>' ORDER BY table_catalog, table_schema`
2. **Column mismatches are common** — `oliabo_pipelines` has `lead_id`/`notes`/`pipeline_stage` (NOT `name`/`pipeline`), `qwen_task_queue` lives in `successbrian_os` not `ecosystem_central`, `people_people` is in `public` schema but entries cite `people_unified.people`.
3. **Verify column names** with `SELECT column_name FROM information_schema.columns WHERE table_name='<name>' AND table_schema='<schema>' ORDER BY ordinal_position` BEFORE writing WHERE clauses.
4. **Pattern for safe table discovery:** run a preliminary `information_schema.tables` search as step 0 of any re-verification query. (2026-11-20 lesson: 5 execute_code failures in first 2 turns from querying `public.oliabo_leads` in wrong DB, `public.qwen_task_queue` wrong DB, wrong column names.)

### DeepSeek Catalog Staleness Check (2026-11-15)
When cron runs and `llm_fallback_catalog.json` shows `deepseek.available = False`, expire ALL second_brain entries with stale DeepSeek balance data (topics containing -0.01, -/usr/bin/bash.01, or similar corrupted balance strings). Pattern: `UPDATE altair.second_brain SET expires_at = NOW(), content = content || ' [EXPIRED_BY_CRON - DeepSeek API confirmed unavailable per llm_fallback_catalog.json]', verification = 'direct_query', category = 'stale' WHERE content ILIKE '%-0.01%' OR content ILIKE '%-/usr/bin/bash%' AND topic NOT LIKE '%reverification%';`. The fallback catalog is the ground truth; second_brain entries quoting old balance numbers are always stale when available=False. Cron 2026-11-15 expired 64 such entries.

### V4Pro Balance — Ground Truth is DB Table, NOT API (2026-11-24)
The DeepSeek API key file does NOT exist at expected paths (`~/.hermes/shared/deepseek_api_key`, `~/.config/DeepSeek/`, etc.). Do NOT attempt API calls to verify balance — they will fail. **Ground truth is `successbrian_os.v4pro_balance_history` in `ecosystem_central` DB** (NOT successbrian_os DB — it's a cross-schema table visible from ecosystem_central).
**Schema**: `id INTEGER, checked_at TIMESTAMP, available BOOLEAN, usd NUMERIC(10,2), source TEXT`.
**Query**: `SELECT checked_at, available, usd, source FROM successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 3;`
Latest entry as of 2026-11-24 06:07 CDT: available=false, usd=-0.01. Use this for all V4Pro balance verification in cron.

### people_people Schema — No enrichment_state Column (2026-11-24)
`public.people_people` in ecosystem_central has 11 columns: person_id, organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation. **There is NO enrichment_state column.** Multiple second_brain entries reference `enrichment_state` as if it exists — these entries are incorrect and should be flagged. When querying people_people enrichment state, use `SELECT COUNT(*) FROM public.people_people WHERE phone IS NULL` or similar column-based checks instead.

### msv_enrich_queue Table May Not Exist (2026-11-24)
Query on `successbrian_os.msv_enrich_queue` returned empty — the table may have been dropped or migrated. Before querying this table, always check existence: `SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name='msv_enrich_queue' AND table_schema='public')` in the target DB. If the table is gone, use pipeline_healthcheck.log as the alternative indicator of MSV service state.

### Batch Expiry Window Too Wide After second_brain Growth (2026-11-28 → 2026-11-29)
Cron 2026-11-28 hit 2106 rows with a 3-day window; cron 2026-11-29 hit 1150 with a 2-day window. **second_brain is 4872 rows with 3055 already expired — the growth rate means even a 2-day window produces mass expiry.** Pattern: **reduce to 1-day window**. Use `expires_at <= now() AND expires_at > now() - interval '1 day'`. This caps per-run expiry to ~300-600 rows instead of 1000+. Pre-compute the cutoff in the scan phase, then use it consistently in both batch expiry and about-to-expire queries. (2026-11-29 lesson: 2-day window still expires 1150 rows — 1 day is the new safe default.)

### V4Pro Balance Entries Are NOT Stale DeepSeek Entries (2026-11-28)
V4Pro balance is tracked separately from DeepSeek balance. The V4Pro balance table (`successbrian_os.v4pro_balance_history`) is the ground truth for V4Pro. The fallback catalog (`llm_fallback_catalog.json`) tracks DeepSeek. **When both are unavailable, V4Pro entries that report -0.01 are CORRECTLY reflecting reality — they are NOT stale.** Only expire entries that reference a DEEPCODE balance (e.g., old DeepSeek account balance that was once positive but is now stale), not V4Pro operational state entries. **The distinguishing pattern**: entries with topic containing 'v4pro' or 'enrichment-pipeline' or 'enrichment-people' are V4Pro operational state (CORRECT), while entries referencing DeepSeek API balance (old positive balance, API key references) are stale. **Fix: narrow the DeepSeek stale-expiry pattern** to only expire entries where the content references a DEEPCODE balance value that was previously believed to be positive. Pattern: `UPDATE ... WHERE content ILIKE '%-0.01%' AND content NOT ILIKE '%enrichment%' AND content NOT ILIKE '%pipeline%' AND content NOT ILIKE '%v4pro%'`. Cron 2026-11-28 incorrectly expired 100 valid V4Pro state entries — the DeepSeek stale-expiry pattern was too broad.

### Lyra Dedup with TRIM(topic) Works for Exact Matches (2026-11-28)
The TRIM(topic) dedup pattern works correctly for topics that are exact matches (no leading whitespace in the topic value). Cron 2026-11-28 successfully deduped 3 groups: hit_rate_low (635 archived, 1 kept), service_down (299 archived, 1 kept), msv_scraper (146 archived, 1 kept). The `TRIM(topic) = 'lyra-issue-<name>'` pattern in both the UPDATE WHERE clause and the MIN(id) subquery produces correct results when topics don't have leading whitespace. **When TRIM(topic) dedup returns 0 rows** (as documented in the TRIM(topic) Dedup Fail Pattern section), that indicates leading whitespace in some topics — use `TRIM(LEFT(topic, N))` in both WHERE and GROUP BY. The 2026-11-15 lesson remains valid for topics with leading whitespace.

### Registry State as of 2026-11-28
**Registry: 7 active entries, all non-empty content, 984 pending_recheck (all empty content).** The 7 active entries (cycle1177-sql-filter, velocity_aggregator, velocity_events_rebuild, pipeline_health, msv_enrich, deepseek_balance, velocity_aggregator-PGUSER-fix) were all verified and updated in-place. Key findings: cycle1177 SQL filter still correct, velocity_aggregator.py exists but no active cron jobs, pipeline_healthcheck and msv_enrich_queue tables DO NOT EXIST, V4Pro confirmed -$0.01. **Recommendation to Brian**: 984 empty-content pending_recheck rows require bulk archival or re-bootstrapping. This is a systemic issue — do NOT attempt per-row verification.
