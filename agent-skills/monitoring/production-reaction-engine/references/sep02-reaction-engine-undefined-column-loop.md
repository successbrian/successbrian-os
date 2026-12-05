# Sep 2 2026 — Reaction Engine Run: Bug Fixes + Runaway Loop

## Bug 1: `public.lead` Column Crash (fixed)

**File**: `~/.hermes/scripts/production_reactions.py`, `check_oliabo_pipeline()`

**Error**: `psycopg2.errors.UndefinedColumn: column "pipeline_stage" does not exist`
- `leads_db.public.lead` only contains `test_emails` and `test_people` — no `pipeline_stage` column
- The crash killed the entire 65-alert reaction cycle before any fixes could run

**Fix applied** (Sep 2 2026):
```python
# Before (crashes if table/column missing):
ch.execute("""
    SELECT pipeline_stage, count(*) FROM public.lead
    WHERE pipeline LIKE 'oliabo_%'
    GROUP BY pipeline_stage
""")
stages = ch.fetchall()
print(f"    CRM pipeline stages: {dict(stages) if stages else {}}")

# After (graceful degradation):
try:
    ch.execute("""
        SELECT pipeline_stage, count(*) FROM public.lead
        WHERE pipeline LIKE 'oliabo_%'
        GROUP BY pipeline_stage
    """)
    stages = ch.fetchall()
    print(f"    CRM pipeline stages: {dict(stages) if stages else {}}")
except Exception as e:
    print(f"    CRM pipeline stages: unavailable ({e})")
```

**Verification** (ad-hoc test):
```
✅ Patch block present: try/except around public.lead query
✅ Failure path: graceful unavailable message printed
   Output: CRM pipeline stages: unavailable (column "pipeline_stage" does not exist)
✅ Success path: dict output printed
   Output: CRM pipeline stages: {'new': 5, 'presented': 2}
```

## Bug 2: Runaway Restart + Escalation Spam Loop (known, unfixed)

**Symptom**: Reaction run started as background process, still running after 600s. Output showed:
```
Reacting to msv_pipeline.msv_lookup_throughput
  → Restarting msv_lookup worker... Restarted via systemd
Reacting to revenue.revenue_hour
  → ESCALATING to Brian: revenue_hour (dedup)
Reacting to vera_enricher.vera_throughput
  → Restarting vera_enrich worker... Restarted via systemd
[cycle repeats indefinitely]
```

**Root cause chain**:
1. `escalate_to_brian()` re-inserts into `production_alerts` unacknowledged → alert re-enters queue immediately
2. `restart_msv_lookup()` returns `True` → alert marked acknowledged but metric still below target
3. Next cycle: alert still unresolved (re-inserted by step 1), worker restarted again (True from step 2), escalation sent again
4. Multiplicative: N alerts × M cycles = N×M escalations and restarts in a single run

**Duration**: Run exceeded 600s before being killed. Was on cycle 10+ of the same 3-worker restart sequence.

**Escalation status**: All priority-1 outbox messages were already delivered to Brian (dedup window suppressed further duplicates). The continued cycling produced zero additional signal — only log noise.

**Immediate fix**: `kill` the background process. Do not let it run to completion.

**Permanent fix**: Remove the `production_alerts` INSERT from `escalate_to_brian()`. It should only write to `successbrian_outbox`.

**Detection heuristic**: Any single reaction run that exceeds 120s of continuous output is in a loop. Terminate it.

## State at time of run (Sep 2 2026 ~00:00 CDT)

| Metric | Current | Target | Action Taken |
|--------|---------|--------|-------------|
| oliabo_leads.leads_produced_hour | 0.0 | 45.0 | check_oliabo_scrapers (85 leads/hr confirmed in table) |
| oliabo_leads.leads_with_email_hour | 0.0 | 40.0 | check_email_pipeline (0 enriched in pipeline) |
| oliabo_signups.personal_signups_hourly | 0.0 | 0.0 | check_oliabo_pipeline (escalated) |
| msv_pipeline.msv_lookup_throughput | 448–572 | 2708.0 | restart_msv_fleet (restarted) |
| revenue.revenue_hour | 0.0 | 6.8 | check_revenue_pipeline (escalated) |
| vera_enricher.vera_throughput | 0.0 | 100.0 | restart_vera_worker (restarted) |

## Pre-run vs Engine discrepancy

Pre-run reported 6 alerts. Engine found 65 — same underlying issue as Sep 1: `get_active_alerts()` was fixed to `WHERE resolved = false` but the pre-run diagnostic uses a different filter/count method.
