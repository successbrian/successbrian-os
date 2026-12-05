# Sep 11, 2026 — Pre-Flight Hardening Observations

## Context

This reference captures the Sep 11, 2026 pre-flight findings from the daily markets/AI brief cron run. The pre-flight sequence (schedule check, agent dreams, knowledge bridge, question engine, A2A inbox) was executed against the standard SBOS paths.

## What Was Observed

### 1. Zero-byte DB files — silent empty queries

The following SQLite files were all observed at exactly **0 bytes**:

- `/home/successbrian/data/ecosystem_central.db`
- `/home/successbrian/data/life_calendar.db`
- `/home/successbrian/data/altair.db`

Consequence: `sqlite3` queries returned empty results with exit code 0, making it appear as if "no data exists" when in fact the backing files were empty. This is a silent failure mode — the pre-flight must treat zero-byte DB files as **UNKNOWN**, not as a healthy empty state.

**Detection:**
```bash
for db in /home/successbrian/data/ecosystem_central.db /home/successbrian/data/life_calendar.db /home/successbrian/data/altair.db; do
  if [ ! -f "$db" ]; then echo "MISSING: $db"; continue; fi
  size=$(stat -c %s "$db" 2>/dev/null || echo 0)
  if [ "$size" -eq 0 ]; then echo "ZERO_BYTES: $db"; fi
done
```

**Recommended fallback:** If any required DB is zero-byte, skip dependent pre-flight queries and surface the state as "pre-flight data store unavailable" rather than reporting clean.

### 2. A2A hub JSON-RPC endpoint behavior

Verified working endpoint:
```bash
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
```
This returned a complete agent roster with status, host, role, heartbeat TTL.

Observed failing endpoint:
```bash
curl -s "http://100.118.196.66:18087/agent/altair/messages?status=pending"
```
This returned JSON-RPC error `-32601 Method not found` instead of inbox data.

**Implication:** The A2A hub exposes `agents/list` via JSON-RPC POST on the root endpoint, but the REST-style `/agent/<profile>/messages?status=pending` path is not a valid method on this hub version. Do not treat inbox state as verified until the correct message endpoint is confirmed.

### 3. Schedule check script failure

`bash /home/agents/workspace/scripts/check_brian_schedule.sh now` returned `SCRIPT_FAILED`.

**Implication:** The pre-flight schedule check is not reliable on this run. If the schedule script fails, the schedule state should be reported as "unverified" and the agent should not infer Brian's availability from absence of data.

### 4. MunchEye monitor dream exists

`/home/successbrian/.hermes/profiles/altair/memories/muncheye-monitor-dream-2026-09-11-8am.md` was present and contained the Sep 11 MunchEye monitor findings (DeepSeek negative balance, JVZoo ID blocker, WordPress gate closed, no n8n social_production trigger).

## Recommended Pre-Flight Sequence (Hardened)

1. **File size gate:** Verify all required DB files exist and are non-zero before querying. If zero-byte, skip dependent queries and flag pre-flight as incomplete.
2. **A2A hub JSON-RPC:** Use root POST `agents/list` for fleet status. Do not assume REST-style message endpoints are valid; verify the hub's method surface.
3. **Schedule fallback:** If the schedule script fails, do not infer availability. Report the schedule check as failed/unverified.
4. **Dream reading:** Check for the session-specific dream files (e.g., `muncheye-monitor-dream-2026-09-11-8am.md`) in the altair memories directory.
5. **A2A inbox:** If `~/.a2a-alert` exists, read and display `~/A2A-INBOX.md`, then clear both files. Note that the inbox content may be large; summarize high-signal items only.

## Session-Specific Findings from Sep 11

- **DeepSeek balance NEGATIVE (-$0.35):** Hard stop for all DeepSeek-funded enrichment. Balance-check fix deployed (`scripts/check-deepseek-balance.sh` corrected config path).
- **Two-layer cron bug CONFIRMED fleet-wide:** Layer 1 = scheduler dead despite healthy gateway + valid keys (`last_run_at` stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (`lead_scraper.email_events` instead of `people.email_tracking`).
- **115 people records** from scout sources have NULL occupation — add NOT NULL + default `'unknown'` at ingestion.
- **10 stale leads** (>3d in new/empty status) need triage: bump/reassign/mark-cold.
- **1,155 Oliabo leads missing emails** — Vera enrichment backlog is the single biggest revenue unblock.
- **Mastodon prospecting WORKS for niche verticals:** Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested.
- **Disk pressure relieved:** 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84). /tmp ~129G unaccounted — investigate cleanup.
- **retired `train_altair_brain` (Jul):** freed ~80 CPU load + ~17GB RAM, biggest resource release this year.
- **SearXNG HN Algolia deployed:** build_pricer match rate 6.4%→29.0%.
- **idx_people_created_date verified Index Only Scan:** query acceleration on people_unified.people.

## Key Lesson

The pre-flight sequence is only as reliable as its weakest dependency. A healthy-looking A2A hub or a zero-byte DB file can both produce misleading "clean" results. Always verify the backing store before trusting query results, and treat any failed pre-flight component as UNKNOWN rather than healthy.
