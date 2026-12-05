# SBOS Librarian Morning Sweep — 2026-09-05 (Task 6634)

**Executed by:** Altair (cron job)  
**Skill:** `librarian` (devops/librarian)  
**Date:** 2026-09-05 06:25 UTC

---

## Sweep Results

| Metric | Value |
|---|---|
| Outbox messages processed | 115 (10 critical, 105 normal) |
| Messages marked delivered | 116 (1 race-condition arrival) |
| Unprocessed remaining | 0 |
| Knowledge file | `2026-09-05-ecosystem-knowledge-sync.md` (9,206 bytes) |
| Hotdir location | `/home/successbrian/anything-llm/collector/hotdir/workspace-files/` |
| AnythingLLM ingestion target | Workspace 8 (Agent Ecosystem) |

---

## Verified Query Patterns (Schema-Accurate)

### 1. Unprocessed Outbox (ecosystem_central DB, successbrian_os schema)

```sql
-- Count
SELECT COUNT(*) FROM successbrian_os.outbox WHERE delivered_at IS NULL;

-- Full messages (for knowledge file)
SELECT id, source_agent, message_type, target_agent, subject, body, priority, created_at
FROM successbrian_os.outbox
WHERE delivered_at IS NULL
ORDER BY priority DESC, created_at ASC
LIMIT 200;

-- Aggregate by source + type
SELECT source_agent, message_type, target_agent, COUNT(*)
FROM successbrian_os.outbox
WHERE delivered_at IS NULL
GROUP BY source_agent, message_type, target_agent
ORDER BY COUNT(*) DESC;

-- Critical only
SELECT id, source_agent, message_type, target_agent, subject, body, created_at
FROM successbrian_os.outbox
WHERE delivered_at IS NULL AND priority = 'critical'
ORDER BY created_at ASC;

-- Mark delivered (post-processing)
UPDATE successbrian_os.outbox SET delivered_at = NOW() WHERE delivered_at IS NULL;

-- Race condition re-check
SELECT COUNT(*) FROM successbrian_os.outbox WHERE delivered_at IS NULL;
```

### 2. Agent Dreams (altair DB, public schema)

```sql
-- Columns: agent, category, training_topic, title, content, key_findings (jsonb), metadata (jsonb), created_at
-- NO dream_type column. NO agent_name column.
SELECT agent, category, training_topic, title, content, key_findings, metadata, created_at
FROM agent_dreams
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC
LIMIT 50;
```

### 3. Logs (ecosystem_central DB, successbrian_os schema)

```sql
-- Aggregated by source_agent, log_level, component
SELECT source_agent, log_level, component, COUNT(*) as count,
       MAX(created_at) as last_seen
FROM successbrian_os.logs
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY source_agent, log_level, component
ORDER BY count DESC
LIMIT 100;
```

### 4. Pipeline State — TABLE DOES NOT EXIST

```sql
-- This query FAILS — table pipeline.searxng_query_queue not found in altair DB
SELECT status, COUNT(*) FROM pipeline.searxng_query_queue
WHERE campaign_id = 'oliabo_fresno' GROUP BY status;
```

**Verification:** `SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'pipeline' AND table_name = 'searxng_query_queue'` returns 0.

---

## Anomalies Documented in Knowledge File

1. **10 critical Lyra cycles (161→181)** — Escalating 8-19 issues, all 0-fix. Odd cycles critical; even cycles standard (2 issues, 1 fix). Auto-fixer failing on `service_down`, `pipeline_zero_output`, `pipeline_stall`, `kpi_critical`.

2. **Fleet log silence** — 1,518 log entries all from Lyra. Zero from dealsdesk, oliabo-lead, librarian, logbeagle, meghan-fixer, sbos-watcher.

3. **Librarian daemon dead** — State file `last_run: 2026-09-02 14:06:40`. Systemd inactive. Cron script also broken.

4. **librarian.py schema bugs** — 3 bugs documented in skill's Known Script Bugs section.

5. **3 STUCK + 2 SILENT agents** per sbos-watcher pulses.

---

## Post-Sweep Verification

```bash
# Verify outbox empty
sudo -u postgres psql -d ecosystem_central -c "SELECT COUNT(*) FROM successbrian_os.outbox WHERE delivered_at IS NULL;"

# Verify file written
ls -la /home/successbrian/anything-llm/collector/hotdir/workspace-files/2026-09-05-ecosystem-knowledge-sync.md

# Verify AnythingLLM API
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/health
# Returns 200 (port 3000 is active instance)
```

---

## Evening Sweep (Task 6629 — 5:00pm CT)

**Executed by:** altair (cron job)
**Date:** 2026-09-05 23:38 UTC (18:38 CDT)

### Sweep Results

| Metric | Value |
|--------|-------|
| Outbox messages processed | 30 (delivered_at set to NOW()) |
| Remaining unprocessed | 0 (verified post-UPDATE, race-condition clean) |
| Agent dreams synced | 2 (both from gotbackup daily_dream) |
| Log entries aggregated | 1,582 (24h, lyra + dealsdesk only) |
| Evening knowledge file | `2026-09-05-evening-ecosystem-knowledge-sync.md` (9,508 bytes) |
| Hotdir location | `/home/successbrian/anything-llm/collector/hotdir/workspace-files/` |

### Outbox Breakdown

| Source | Type | Count | Priority |
|--------|------|-------|----------|
| sbos-watcher | Ecosystem Pulse broadcast | 14 | normal |
| lyra | Lyra Cycle findings | 11 | 7 critical, 4 normal |
| dealsdesk | DealsDesk Cycle broadcast | 3 | normal |
| create_tasks | Task Creation Report | 2 | normal |

### Key Findings

**Lyra Crisis Continues**
- 7 critical cycle reports (Cycles 195–205), most with **0 fixes**
- Latest (Cycle 205): 13 issues, 5 fixes — service_down, backlog_warning, kpi_critical, kpi_warning all routing to altair
- Cycle 200 showed recovery (6 issues, 5 fixes) but Cycles 201, 203 regressed
- Pattern: service_down + pipeline_stall + backlog_warning + hit_rate_low + kpi_critical + pipeline_zero_output

**STUCK Agents Worsening**
- **meghan-fixer-1**: 1,944 pending tasks, 0 in progress (grew from 1,654 yesterday → +290)
- **oliabo-lead**: 1,281 pending tasks, 0 in progress (grew from 1,091 → +190)
- **altair**: 52 pending, 0 in progress
- **lyra**: 135 pending, 0 in progress
- **BLOCKED**: dealsdesk — 1 blocked task

**SILENT Agents**
- dealsdesk-agent: no outbox activity in 6+ hours
- dealsdesk: no outbox activity in 6+ hours

**DealsDesk Growth**
- 39,470 total deals (23:30 UTC cycle)
- +120 new in last 4h
- All 35 crons green but showing "Jul 23 dates" (known cron date display bug)

**Morning Stub Anomaly (10th Consecutive Day)**
- 6:05am `daily_knowledge_sync.py` cron produced 193-byte stub at `2026-09-05-ecosystem-knowledge-sync.md`
- Same bug as Sep 4 morning — script fails to populate content (schema issues)
- Evening sweep (manual) produces full data; morning cron produces stubs
- 10 stub files in hotdir from Aug 4–Sep 5 (all 193 bytes)
- **Action needed:** Fix or replace `daily_knowledge_sync.py`, or remove broken morning cron

**AnythingLLM API Health Regression**
- `curl http://localhost:3000/api/health` returns HTML (index page) not JSON
- Service serves UI but API endpoint misrouted
- Fixed Aug 31 (returned 200 JSON), now regressed
- Hotdir file ingestion unaffected (collector auto-ingests from hotdir)
- **Monitor:** If HTTP API needed for ingestion, SQLite fallback required

**DeepSeek Balance Negative**
- Balance: −$0.35 (per MEMORY.md)
- All DeepSeek-funded enrichment hard-stopped
- Free-model fallbacks active in enrichment-worker
- Manual top-up at platform.deepseek.com/account required

**Log Aggregation Pattern Confirmed**
- `successbrian_os.logs` is primary log source (1,582 entries in 24h)
- `lyra` + `dealsdesk` only sources with entries
- `lyra_watchdog` = 93% of all activity (1,475/1,582)
- 46 warn-level from `lyra_cycle` correlates with 7 critical cycle reports
- Zero error-level logs — warnings but no hard errors

### Verified Working Patterns (Reconfirmed)

1. **Cross-database queries via separate psql connections** (not dblink):
   - `sudo -u postgres psql -d ecosystem_central` for outbox + logs
   - `sudo -u postgres psql -d altair` for agent_dreams
   - Proven pattern from Sep 4 sweeps

2. **Race-condition handling:**
   - UPDATE delivered_at = NOW() WHERE delivered_at IS NULL
   - Re-check COUNT(*) WHERE delivered_at IS NULL after UPDATE
   - Result: 0 stragglers, clean sweep

3. **Large dataset handling:**
   - Outbox > ~100K chars → use `-t -A -F'\t'` → redirect to `/tmp/*.tsv`
   - Page through with `read_file` offset/limit

4. **Evening knowledge file format** (matching Sep 4 pattern):
   - Sweep summary table
   - Agent dreams section
   - Fleet communications by source/type/target
   - System status from logs aggregation
   - Anomalies section
   - Daily optimization notes
   - Known priorities from SBOS tracking

### Files Written

- `/home/successbrian/anything-llm/collector/hotdir/workspace-files/2026-09-05-evening-ecosystem-knowledge-sync.md` (9,508 bytes)

---

## Next Actions (for SBOS)

- [ ] Fix `librarian.py` — 3 schema bugs + daemon→cron mode
- [ ] Fix `daily_knowledge_sync.py` — stub generation bug (10th consecutive morning stub)
- [ ] Clean up 10 stub files in hotdir (Aug 4–Sep 5 mornings)
- [ ] Restart dealsdesk-agent, dealsdesk, oliabo-lead, librarian
- [ ] Escalate Lyra critical cycle auto-fixer failure (0 fixes across 10+ cycles)
- [ ] Investigate AnythingLLM API health regression (HTML instead of JSON)
- [ ] Monitor STUCK agent task queues (meghan-fixer-1, oliabo-lead growing)
- [ ] Ping SILENT agents (dealsdesk, dealsdesk-agent) via outbox
- [ ] DeepSeek balance top-up (manual at platform.deepseek.com/account)