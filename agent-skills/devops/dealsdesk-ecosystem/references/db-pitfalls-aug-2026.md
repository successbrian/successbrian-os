# DealsDesk DB Pitfalls — Fixed Aug 5, 2026

## 1. EXCLUDED.price Column Mismatch

**Symptom:** `[pipeline] Failed to route deal to deal_pipeline: column excluded.price does not exist`

**Root cause:** `dealsdesk_agent.py` was running stale code from Jul 29 (commit `42fe3e1`) that used `price = EXCLUDED.price` in the `deal_pipeline` ON CONFLICT clause. The column had been renamed to `acquisition_cost`. The systemd service (PID 54020) was running for 6 days without restart — code fixes were committed to git but never loaded.

**Fix:** `sudo systemctl restart dealsdesk-agent.service`

**Pattern:** After any git commit to a systemd-managed Python agent, ALWAYS restart the service. Check `ps aux | grep <agent>` for process start time vs git log timestamp.

## 2. Param Count Mismatch

**Symptom:** `Postgres error: not all arguments converted during string formatting`

**Root cause:** `marketplace_listings` INSERT had 12 Python params but only 11 `%s` placeholders. The orphan `f"p{priority}"` param had no matching column in the INSERT column list.

**Fix:** Remove the orphan param or add the missing `%s` placeholder. Count both sides manually — psycopg2 gives a Python `%`-formatting error that's misleading.

**Location in code:** `dealsdesk_agent.py` line 287 — `f"p{priority}"` was between `find.get("item","General")` and `deal_score`.

## 3. Partial Unique Index + ON CONFLICT

**Symptom:** `Postgres error: there is no unique or exclusion constraint matching the ON CONFLICT specification`

**Root cause:** `marketplace_listings` has a partial unique index:
```sql
CREATE UNIQUE INDEX idx_marketplace_listings_source_url 
ON public.marketplace_listings (source, url) 
WHERE ((url IS NOT NULL) AND (url <> ''::text));
```
PostgreSQL requires the ON CONFLICT clause to include the index predicate when the unique constraint is partial.

**Fix:** Change `ON CONFLICT (source, url) DO UPDATE SET ...` to:
```sql
ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET ...
```

## 4. Duplicate Services

**Symptom:** Two instances of `dealsdesk_agent.py` running simultaneously.

**Root cause:** `dealsdesk-agent.service` AND `dealsdesk-pipeline.service` (triggered by timer) both execute the same script. They show different cgroups: `/system.slice/dealsdesk-agent.service` vs `/system.slice/dealsdesk-pipeline.service`.

**Diagnosis:** Check cgroups, not just process names:
```bash
sudo cat /proc/<PID>/cgroup | head -1
```

**Status:** Flagged Aug 5, 2026 — not yet consolidated.
