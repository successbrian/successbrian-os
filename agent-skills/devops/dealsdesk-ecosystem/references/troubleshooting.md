# DealsDesk Troubleshooting Guide

Last updated: 2026-08-05

## Quick Reference

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Gateway won't open | Not installed as systemd service | `hermes gateway install --profile dealsdesk` |
| `ON CONFLICT` error on marketplace_listings | Partial unique index missing WHERE predicate | Add `WHERE url IS NOT NULL AND url <> ''` to ON CONFLICT |
| `not all arguments converted` | Param count mismatch (%s ≠ values) | Count placeholders vs params, remove orphan values |
| Bug fixed but error persists | Stale code in running process | `sudo systemctl restart <service>` |
| Two instances of same script | Two services running same entry point | Check cgroups, consolidate services |

---

## 1. Hermes Gateway Dead — Not Under Systemd

**Symptom:** `hermes gateway list --profile dealsdesk` shows ✗ not running. `gateway_state.json` shows `"gateway_state": "stopped"` with a date weeks ago. The Python scanner service is active but the interactive agent profile won't open.

**Root cause:** The Hermes gateway was started from a bash shell (`hermes gateway restart`), not installed as a systemd service. When it crashes, nothing restarts it.

**Real case (Aug 2026):** Gateway down for 16 days (July 20 → Aug 5). Killed by SIGTERM under loadavg 23.49. Parent was bash, not systemd — no auto-restart.

**Fix:**
```bash
hermes gateway install --profile dealsdesk
systemctl --user status hermes-gateway-dealsdesk
```

**Prevention:** Always use `hermes gateway install --profile <name>` for persistent gateways.

---

## 2. marketplace_listings Partial Unique Index — ON CONFLICT Trap

**Symptom:** PostgreSQL error: `there is no unique or exclusion constraint matching the ON CONFLICT specification` on INSERT to `marketplace_listings`.

**Root cause:** The unique constraint is PARTIAL:
```sql
CREATE UNIQUE INDEX idx_marketplace_listings_source_url 
ON marketplace_listings (source, url) 
WHERE ((url IS NOT NULL) AND (url <> ''::text));
```
`ON CONFLICT (source, url)` without the `WHERE` predicate doesn't match the partial index.

**Fix:** Include the index predicate:
```sql
ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET ...
```

**Diagnosis query:**
```sql
SELECT indexname, indexdef FROM pg_indexes 
WHERE tablename = 'marketplace_listings' AND indexname LIKE '%source%url%';
```

---

## 3. Param Count Mismatch — psycopg2 "not all arguments converted"

**Symptom:** Python error: `not all arguments converted during string formatting` on INSERT, caught by psycopg2 and logged as `Postgres error`.

**Root cause:** Number of `%s` placeholders in the SQL doesn't match the number of values in the params tuple.

**Real case (Aug 2026):** `dealsdesk_agent.py` line 287 — 12 params passed but only 11 `%s` placeholders. The orphan `f"p{priority}"` had no matching column.

**Detection:** Count carefully — nested commas in expressions like `find.get("url", "")` fool simple comma-splitting. Count `%s` in the SQL, then count Python expressions (not raw commas) in the params tuple.

**Verification:** Test the exact SQL + params against the live DB with a dummy record, then DELETE it:
```python
cur.execute(sql_with_placeholders, param_tuple)
conn.commit()
cur.execute("DELETE FROM marketplace_listings WHERE source = '__VERIFY__'")
conn.commit()
```

---

## 4. Stale Code in Running Process

**Symptom:** A bug was fixed in source code on disk, but the error persists in logs. Multiple restarts confirmed the fix is on disk but errors continue.

**Root cause:** The running process was started BEFORE the fix was applied. Python loads code at startup — no hot-reload.

**Real case (Aug 2026):** `dealsdesk-agent.service` (PID 54020) was started July 29 with `EXCLUDED.price` bug. Source was fixed on disk Aug 4 at 11:34. Process still running old code until manual restart.

**Diagnosis:**
```bash
systemctl status <service> | grep since    # process start time
stat <source_file> | grep Modify           # source modification time
```
If `since` < `Modify`, the process has stale code.

**Fix:** `sudo systemctl restart <service>`

**Watch for:** Multiple instances (e.g., a timer-triggered pipeline service) — restart ALL of them.

---

## 5. Two Services Running Same Script

**Symptom:** Two instances of the same Python script, both with PPID 1, identical memory usage, different PIDs.

**Root cause:** Two different systemd services both run the same ExecStart.

**Real case (Aug 2026):** `dealsdesk-agent.service` and `dealsdesk-pipeline.service` both run `/home/dealsdesk/dealsdesk_agent.py`. Pipeline is triggered by `dealsdesk-pipeline.timer` every 2 hours.

**Diagnosis:**
```bash
ps aux | grep dealsdesk_agent | grep -v grep
cat /proc/<pid>/cgroup | head -1    # reveals which service owns the process
```

**Impact:** Duplicate scan cycles, double-inserts to marketplace_listings and deal_pipeline, double Telegram alerts.

**Fix options:**
1. Disable the pipeline timer if the agent service handles everything
2. Create a separate one-shot entry point for the timer that runs a single scan and exits
3. Consolidate into one service