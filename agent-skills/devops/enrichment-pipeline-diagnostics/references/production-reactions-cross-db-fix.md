# production_reactions.py — Full Bug Audit + Fixes (Aug 31, 2026)

## Context

`production_reactions.py` lives at `/home/successbrian/.hermes/scripts/production_reactions.py`.
It reads from `ecosystem_central` via `get_conn()` but several tables it queries — and the
`production_alerts` it writes to — span two databases. Three bugs prevent it from running clean.

---

## Bug 1: `get_people_unified_conn()` Missing

**Symptom:** `check_email_pipeline()` crashes with:
```
psycopg2.errors.UndefinedTable: relation "people.pipelines" does not exist
```

**Root cause:** `get_conn()` connects to `ecosystem_central`. `people.pipelines` lives in
`people_unified`. The query always fails there.

**Fix:** Add a second connection factory to the script:

```python
PEOPLE_DB_HOST = "127.0.0.1"
PEOPLE_DB_USER = "memory_writer"
PEOPLE_DB_PASS = "Mem0ry_Wr1t3!2026"

def get_people_unified_conn():
    """Connect to people_unified — for tables that don't exist in ecosystem_central."""
    return psycopg2.connect(
        host=PEOPLE_DB_HOST, port=5432, dbname="people_unified",
        user=PEOPLE_DB_USER, password=PEOPLE_DB_PASS,
    )
```

Use `get_people_unified_conn()` in `check_email_pipeline()` for the `people.pipelines` query.
Leave `get_conn()` (→ `ecosystem_central`) for `production_alerts` reads/writes.

---

## Bug 2: `escalation` Column Removed from `production_alerts`

**Symptom:** `escalate_to_brian()` crashes with:
```
psycopg2.errors.UndefinedColumn: column "escalation" of relation "production_alerts" does not exist
```

**Root cause:** The `escalation` column was removed from `production_alerts` schema in a prior
migration. The INSERT in `escalate_to_brian()` still lists it.

**Fix:** Remove `escalation` from the column list and VALUES tuple:

```python
# BEFORE (broken):
(pipeline_name, metric_name, current_value, threshold_value,
 direction, severity, message, suggested_action, goal_id,
 triggered_at, acknowledged, acknowledged_at, escalation)
VALUES (..., NOW(), false, null, 'brian_escalated')

# AFTER (fixed):
(pipeline_name, metric_name, current_value, threshold_value,
 direction, severity, message, suggested_action, goal_id,
 triggered_at, acknowledged, acknowledged_at)
VALUES (..., NOW(), false, null)
```

---

## Bug 3: Dual oliabo_leads Tables — One Dead

**Symptom:** Queries using `created_at` silently return 0 against `people_unified`.

**Root cause — dual-table architecture:**

| Table | DB | Time column | Status |
|-------|----|-------------|--------|
| `ecosystem_central.lead_scraper.oliabo_leads` | ecosystem_central | `created_at` | **LIVE** (~55 leads/h) |
| `people_unified.lead_scraper.oliabo_leads` | people_unified | `discovered_at` | **DEAD** since Aug 29 16:46 |

`production_reactions.py` currently uses `get_conn()` → `ecosystem_central` → correct table.
But if a future edit switches to `get_people_unified_conn()`, it will silently return 0 because
`discovered_at` ≠ `created_at`. The existing pitfall in SKILL.md covers this.

---

## Bug 5: `enriched_pipeline` Ghost Table Breaks Email Alert Diagnosis (Aug 31, 2026)

**Symptom:** The pre-run data-collection script reports "Enriched pipeline records: 0" for the
`oliabo_leads.leads_with_email_hour` alert. The collection script exits with code 1. A direct
DB query of `enriched_pipeline` returns:
```
relation "enriched_pipeline" does not exist
```

**Root cause:** The pre-collection script (and `production_tracker.py` for this metric) queries
`lead_scraper.public.enriched_pipeline` — a table that **does not exist**. The query silently
fails and returns nothing, making enrichment appear dead.

**Actual email enrichment tables:**
- `people_unified.people.email_tracking` — activity log: 13 records/24h, 0/1h (stale, not dead)
- `people_unified.people.emails` — 7,802,224 total, ~1,001 added last hour (holehe working)
- `enrichment_worker.log` — holehe tasks completing every ~11 seconds, healthy

**Fix:** Replace `enriched_pipeline` with `email_tracking` in the pre-collection script and in
`production_tracker.py`'s email-enrichment metric query. Use `get_people_unified_conn()` so the
connection reaches `people_unified`.

---

## Bug 4: `vera_enricher.vera_throughput` Has No Reaction Handler (Aug 31, 2026)

**Symptom:** Alert fires at critical severity, script logs `"No reaction defined for
vera_enricher.vera_throughput"`, does nothing, never escalates.

**Root cause:** `production_tracker.py` emits this metric (reads `pipeline_metrics` table,
component=`vera_enricher`, metric_name=`throughput`, target=100 tasks/hr). But the reaction
map in `react_to_alert()` has no entry for it — it silently falls through to the "no reaction
defined" print.

**Fix:** Add to the reactions dict inside `react_to_alert()`:

```python
"vera_enricher.vera_throughput": {
    "fix": restart_vera_worker,
    "escalate_after_minutes": 30,
    "description": "Vera enrichment throughput at zero",
},
```

Escalation window is **30 minutes** (not 60) because vera is a fast-cycling worker that
should complete hundreds of tasks per hour — 30 min without throughput is a genuine stall.

**Live worker path:** `pgrep -f vera_enricher` matches
`/home/people_enricher/scrapers/vera/vera_enricher.py` (PID 63974 as of Aug 31 06:15).
The `restart_vera_worker()` function sends `kill -HUP` to any matching PIDs.

**Confirmed Aug 31 06:15:**
- Vera worker alive (PID 63974), parent `hermes-agent/venv`
- Also running: `holehe` (PID 15589) and `vera_a2a_db_poll.py` (PID 15766) — both normal
- `pipeline_metrics` reports `vera_throughput = 0` despite worker running → the worker is
  alive but not writing throughput records, OR the `throughput` metric hasn't been updated
  since the DeepSeek 402 outage earlier in the week

---

## Confirmed Production State (Aug 31 2026)

These are the real numbers the script's checks should reflect:

| Check | Real Value | Script Reads From | Status |
|-------|-----------|-------------------|--------|
| Oliabo leads (1h) | ~55 | `ecosystem_central.lead_scraper.oliabo_leads` | ✅ live |
| Email pipeline enriched | **0** | `people_unified.people.pipelines` | ✅ correct |
| Holehe validated (24h) | valid=0, unvalidated=166,444 | `people_unified.people.emails` | ✅ fixed |
| MSV throughput (1h) | 13 tasks | `people_unified.people.tasks` (verified pipeline) | ✅ |
| Deal pipeline graded | 2,502 | `ecosystem_central.deal_pipeline` | ✅ |
| Deal pipeline sold | 0 (actual_resale>0) | `ecosystem_central.deal_pipeline` | ✅ |
| Velocity events (7d) | 0 (last: Jul 11) | `ecosystem_central.velocity_events` | ✅ |

The **real production problems** are:
1. **Email enrichment pipeline: 0 enriched** — `people.pipelines` has 12.8M rows but ALL are
   `status='suspect'`, none in `('prospect','enriched','hot','contacted')`. Oliabo acquisition
   is running (55 leads/h), but enrichment gate is closed.
2. **Deal pipeline sold = 0** — 2,502 graded deals, zero actual_resale > 0. No revenue events
   in velocity_events since July 11 (51 days). Revenue engine is intact but hasn't fired.
3. **Holehe validation backlog: 166,444 unvalidated** in last 24h — Gate 1 (Holehe) is the
   bottleneck, consistent with the Aug 24 "dead gates" diagnosis.

---

## Verification

```python
# Fix 1: people_unified connection works
from importlib.util import spec_from_file_location, module_from_spec
spec = spec_from_file_location("pr", "/home/successbrian/.hermes/scripts/production_reactions.py")
pr = module_from_spec(spec); spec.loader.exec_module(pr)
conn = pr.get_people_unified_conn()
cur = conn.cursor()
cur.execute("SELECT count(*) FROM people.pipelines LIMIT 1")
assert cur.fetchone()[0] > 0  # 12,799,968 ✓

# Fix 2: escalation-column-free INSERT works
conn = pr.get_conn()
cur = conn.cursor()
cur.execute("""
    INSERT INTO production_alerts
        (pipeline_name, metric_name, current_value, threshold_value,
         direction, severity, message, suggested_action, goal_id,
         triggered_at, acknowledged, acknowledged_at)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),false,null)
    ON CONFLICT DO NOTHING
""", ('test','test',0,1,'below','warning','test','test',None))
conn.commit()  # ✓
```
