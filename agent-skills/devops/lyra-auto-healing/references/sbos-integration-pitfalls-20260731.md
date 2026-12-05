# SBOS Integration Pitfalls — Lyra Deep Integration (Jul 31, 2026)

## Chronology of bugs encountered during SBOS integration

### 1. Knowledge Bridge Urgency Constraint
**Symptom:** route_batch() reported success in logs but no knowledge_bridge entry appeared for oliabo-lead.
**Root cause:** `altair.knowledge_bridge` CHECK constraint: `urgency IN ('routine', 'important', 'critical')`. The routing table used `high`, `medium`, `normal`.
**Diagnosis path:** Direct INSERT test returned `ERROR: violates check constraint "knowledge_bridge_urgency_check"`. The pg_query() helper in lyra_router.py didn't check return codes — it returned empty string on error.
**Fix:** 
1. Added `raise RuntimeError` to pg_query() on non-zero exit
2. Updated lyra_issue_routing to use only 'routine'/'important'/'critical'
3. Updated route_batch() priority logic from 'high'/'medium'/'low' to 'important'/'routine'

### 2. SQL NULL vs String 'NULL'
**Symptom:** sbos_log() called successbrian_os.write_log() but no log entries appeared.
**Root cause:** When details=None, the code set `details_json = "NULL"` (string) and then passed `'NULL'` as a SQL literal to a jsonb parameter. 'NULL' (the string) is not valid JSON.
**Fix:** Changed to `details_sql = "NULL"` (unquoted SQL NULL) when no details, and `f"'{json}'::jsonb"` with explicit cast when details exist.

### 3. classify_issue() Case Sensitivity
**Symptom:** KPI-prefixed issues ([KPI] ...) were classified as `service_down` or `pipeline_stall` instead of `kpi_critical`/`pipeline_zero_output`.
**Root cause:** `classify_issue()` lowercases input text before regex matching. The patterns had uppercase `[KPI]` which never matched the lowercase `[kpi]`.
**Fix:** Changed all KPI patterns to lowercase: `[kpi]` instead of `[KPI]`.

### 4. Regex Wildcard Collision
**Symptom:** "MSV scraper throughput: 18/hr (critical: ≤50.0)" was classified as `pipeline_stall`.
**Root cause:** Pattern `throughput.*0` matched the "0" in "50.0".
**Fix:** Changed to `throughput.*\b0\b` (word boundary around zero).

### 5. Patch-Induced Variable Deletion
**Symptom:** After patching route_batch(), `NameError: name 'priorities' is not defined`.
**Root cause:** Replaced a code block containing `priorities = [...]` with a comment block, silently deleting the variable.
**Fix:** Re-added the `priorities = [get_priority(cat) for cat in by_category.keys()]` line.

### 6. Pipeline Counters Table Ownership
**Symptom:** `ERROR: must be owner of table pipeline_counters` when creating indexes.
**Root cause:** Existing `pipeline_counters` owned by `memory_writer`, different schema (`counter_name`, `counter_value` vs our `component`, `metric_name`).
**Fix:** Created new `pipeline_metrics` table with correct schema, left old table untouched.

### 7. Old Outbox Entries with target='all'
**Symptom:** Outbox showed lyra entries with `target_agent='all'` from Cycle 495/496.
**Root cause:** A different Lyra component (not the patched daemon) was writing to outbox. Likely the Hermes profile Lyra or a cron-based watchdog.
**Status:** Old entries cleaned up. New Lyra writes only with specific targets. Monitor for recurrence.

## Key Lessons

1. **Always check psql return codes.** The `_pg()`/`pg_query()` pattern of running psql via subprocess silently swallows errors. Add `raise RuntimeError` on non-zero exit.
2. **Test classification manually.** `python3 -c "from lyra_router import classify_issue; print(classify_issue('...'))"` saves hours of debugging.
3. **Test INSERTs directly.** `psql -c "INSERT INTO ..."` reveals constraint violations that subprocess-based helpers hide.
4. **Compile-test after every patch.** `python3 -c "import py_compile; py_compile.compile('file.py', doraise=True)"` catches syntax errors and missing variables.
5. **Check table ownership before assuming schema.** `\d tablename` and `SELECT tableowner FROM pg_tables` before creating/modifying.
