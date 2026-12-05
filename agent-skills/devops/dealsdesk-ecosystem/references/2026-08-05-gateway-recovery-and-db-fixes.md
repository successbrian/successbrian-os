# DealsDesk Recovery — August 5, 2026

## Root Cause

DealsDesk Hermes gateway was down for 16 days (July 20 → August 5). The gateway was running as a bare `hermes gateway restart --profile dealsdesk` from bash — NOT under systemd. When it crashed under high system load (loadavg 23.49), systemd had nothing to auto-restart. The `gateway_state.json` showed `"gateway_state": "stopped"` since July 20.

Lyra was NOT the cause — her logs showed zero activity around July 20.

## Fixes Applied

### 1. Gateway Recovery
```bash
hermes gateway install --profile dealsdesk
```
Installed as `hermes-gateway-dealsdesk.service` (user systemd, enabled, `Restart=always`).

### 2. DB Bug: Param Count Mismatch
**Error:** `not all arguments converted during string formatting`
**Location:** `dealsdesk_agent.py` line 287
**Root cause:** 12 params passed to INSERT with only 11 `%s` placeholders. Orphan `f"p{priority}"` had no matching column.
**Fix:** Removed the orphan param from the tuple.

### 3. DB Bug: Partial Unique Index ON CONFLICT
**Error:** `there is no unique or exclusion constraint matching the ON CONFLICT specification`
**Location:** `dealsdesk_agent.py` line 266
**Root cause:** `marketplace_listings` has a PARTIAL unique index:
```sql
CREATE UNIQUE INDEX idx_marketplace_listings_source_url 
ON marketplace_listings (source, url) 
WHERE ((url IS NOT NULL) AND (url <> ''::text));
```
`ON CONFLICT (source, url)` without the `WHERE` predicate doesn't match the partial index.
**Fix:** Changed to `ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET`

### 4. Stale Code in Running Process
The `dealsdesk-agent.service` process (PID 54020) was started July 29 with code that had `EXCLUDED.price` in the `deal_pipeline` INSERT. The source was fixed on disk Aug 4 but the running process still had old code. Restart required to pick up the fix.

## Two-Service Collision Flagged
`dealsdesk-agent.service` and `dealsdesk-pipeline.service` both run `/home/dealsdesk/dealsdesk_agent.py` — the same infinite-loop script. The pipeline service is triggered by `dealsdesk-pipeline.timer` every 2 hours. This causes duplicate scan cycles and double-inserts.
