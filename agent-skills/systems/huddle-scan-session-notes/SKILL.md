---
name: huddle-scan-session-notes
description: Use when running manual huddle scan/agenda cycles.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Scan Session Notes

Companion reference for the **huddle-management-system** skill. Contains session-specific operational details and recurring pitfalls discovered during manual scan/agenda runs.

## huddle_requests Table Columns (verified in DB)

```
id | source_agent | request_type | title | description | priority | status |
target_vps | related_systems | created_at | updated_at | assigned_huddle_id | resolved_at | resolution_notes
```

**Common gotcha:** The column is `resolution_notes`, NOT `resolution_note`.

### Manual stale-request resolution
When the scanner finds 0 upgrade potentials but old "Unmanaged gateway processes" requests remain `pending` (because the underlying PIDs died), resolve them manually:

```sql
UPDATE public.huddle_requests
SET status = 'resolved', resolved_at = NOW()
WHERE status = 'pending'
  AND request_type = 'upgrade_potential'
  AND title = 'Unmanaged gateway processes';
```

## Postgres Connection — PGPORT Mismatch (Sep 16 2026)

Cron environment exports `PGPORT=6432` but Postgres listens on **5432**. Any manual psql query after a cron-based scan will fail with `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory`.

**Fix**: Always specify host and port explicitly:
```bash
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central -c "SELECT ..."
# Or clear all PG* env vars to use .pgpass:
env -u PGPORT -u PGPASSWORD psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central
```

This is distinct from the `PGPASSWORD` issue (see `pgpassword-cron-fix`). PGPORT is set to a non-listening port; PGPASSWORD overrides .pgpass credentials.

## Post-Scan Investigation Workflow

When a scan returns "0 upgrade potentials" but you need to verify system health:

1. Query `public.huddle_requests` in `ecosystem_central` for pending items:
   ```sql
   SELECT id, source_agent, request_type, title, priority, status, created_at, updated_at
   FROM public.huddle_requests
   WHERE status = 'pending'
   ORDER BY created_at DESC LIMIT 20;
   ```
2. **`huddle_issues` table does NOT exist** — all tracking is via `huddle_requests`.
3. Items with `priority='high'` or `priority='critical'` and `status='pending'` for >12h are stale — flag for huddle attention.
4. Items older than 48h are invisible to `determine_todays_huddle_targets()` (see huddle-management-system pitfall #19).

> See `references/postgres-connection.md` for connection params and post-scan investigation SQL.
> See `references/stale-backlog-resolution.md` for the post-scan backlog pattern — what to do when the scan is clean (0 upgrade potentials) but stale pending requests persist and the agenda reports no targets.
> See `references/huddle-health-verification.md` for the full post-scan verification protocol — A2A hub agent count, stale pending requests, session quality, and VP cadence checks.

## Shell Pitfalls

### `tee -a` with glob expansion
`tee -a /tmp/huddle_scan_*.txt` expands the glob to ALL matching files, appending to every one — corrupting historical files. Always use an explicit filename variable:

```bash
OUTFILE="/tmp/huddle_scan_$(date +%Y%m%d_%H%M).txt"
python3 huddle_management.py scan ... 2>&1 | tee "$OUTFILE"
python3 huddle_management.py agenda ... 2>&1 | tee -a "$OUTFILE"
```

### File finding with equal mtimes
`ls -t | head -1` is unreliable when files share the same mtime (common with cron-bulk-created files). Use filename-based sort:

```bash
$(ls -1 /tmp/huddle_scan_*.txt | sort | tail -1)
```

## Python / PostgreSQL Pitfalls

### psycopg2 timezone-aware datetime subtraction
PG `timestamp with time zone` returns tz-aware `datetime` objects. Subtracting with naive `datetime.now()` raises `TypeError`. Let PG calculate, or use `datetime.now(timezone.utc)`:

```python
from datetime import timezone
now = datetime.now(timezone.utc)
age = now - row[7]  # safe: both tz-aware
```

## Stale Request Blind Spot (see huddle-management-system pitfall #19)

`get_pending_requests(since_hours=48)` excludes requests older than 48h from agenda generation. Manually-created requests (e.g. `ecosystem_service_proposal`, `cross_agent_issue`) that survive 48h NEVER re-surface automatically — only scanner-generated `upgrade_potential` requests get re-created. **Action:** periodically sweep for stale >48h pending requests and either re-create with fresh timestamps or mark resolved.

## Post-Scan Verification — When Scan=0 + Agenda=Empty ≠ All Clear

A scan returning "0 upgrade potentials" + an empty agenda does NOT guarantee the ecosystem is healthy. Three blind spots exist:

1. **Stale pending requests** — items older than 48h are invisible to the agenda but remain in `huddle_requests` (see above).
2. **Empty A2A hub** — `scan_for_upgrade_potentials` checks A2A via curl and flags it only when there's an error string in the response. An empty `{"agents":{}}` response has no "error" and passes undetected. **Always verify A2A agent count independently** after a scan.
3. **Session quality** — enrichment-specialist auto-huddle sessions have `topics_count=0` and `rounds_total=0`. These don't count toward VP cadence.

**Verification queries after every scan+agenda cycle** (PGPORT mismatch caveat: see Postgres Connection section):

```sql
-- 1. Stale pending requests (invisible to agenda but still unresolved)
SELECT id, source_agent, request_type, title, priority, status, created_at
FROM public.huddle_requests
WHERE status = 'pending'
ORDER BY created_at DESC;

-- 2. A2A hub agent count (should be > 0)
SELECT COUNT(*) FROM a2a_agents;  -- altair DB, should match hub agents/list

-- 3. Huddle session quality — exclude 0/0 enrichment-specialist auto-huddles
SELECT left_agent, right_agent, topics_count, rounds_total, status, started_at
FROM public.huddle_sessions
WHERE started_at >= DATE_TRUNC('week', NOW()) AND status='completed'
ORDER BY started_at DESC;
```

See `references/huddle-health-verification.md` for the full verification protocol and connection parameters.

## Workflow Examples (added Sep 2026)

### Scan + Agenda Pipeline

This skill documents the canonical scan-and-agenda pipeline for the Huddle Management System, as observed in session Sep 2026.

**Scan command** (run as cron, every 4h):
```bash
cd /home/successbrian/.hermes/profiles/altair/skills/huddle-management-system/scripts && \
python3 huddle_management.py scan --interval 4 --iterations 1 > /tmp/huddle_scan_$(date +%Y%m%d_%H%M).txt 2>&1
```

**Agenda command**:
```bash
python3 huddle_management.py agenda --date $(date +%Y-%m-%d) >> /tmp/huddle_scan_$(date +%Y%m%d_%H%M).txt 2>&1
```

**Combined pipeline** (writes both scan results and daily agenda to one file):
```bash
cd /home/successbrian/.hermes/profiles/altair/skills/huddle-management-system/scripts && \
python3 huddle_management.py scan --interval 4 --iterations 1 > /tmp/huddle_scan_$(date +%Y%m%d_%H%M).txt 2>&1 && \
python3 huddle_management.py agenda --date $(date +%Y-%m-%d) >> /tmp/huddle_scan_$(date +%Y%m%d_%H%M).txt 2>&1
```

**Output format**: The combined file contains:
1. Scan results: "Scanning for upgrade potentials (every 4h, 1 iterations)...", "--- Scan 1/1 ---", "Found 0 upgrade potentials", "Scan complete. Requests documented in huddle_requests table."
2. Daily agenda: "=== Daily Huddle Agenda (YYYY-MM-DD) ===", "## Huddle with meghan-alpha", "Reason: minimum_cadence (need 2/week, have 0)", "Priority: high", plus pending requests, training needs, and CEO decision flags.

### meghan-alpha Minimum Cadence — Monday Morning Artifact

**Observed behavior**: `determine_todays_huddle_targets()` reports meghan-alpha as `0/2` (need 2/week, have 0) on Monday mornings.

**Root cause**: The week counter `DATE_TRUNC('week', NOW())` resets at the start of each week (typically Sunday midnight). The nightly CEO huddle cron runs at ~23:00 CT, two sessions/night (altair + dealsdesk), which reliably restores meghan-alpha's cadence. On Monday morning, before that nightly huddle has fired, the counter shows 0/2 — this is a timing artifact, not a genuine cadence failure.

**How to distinguish**: 
- **Monday morning (before ~23:00 CT)**: `0/2` is normal. Do not escalate. The cadence will be restored when the nightly CEO huddle completes.
- **Any other day**: `0/2` is a genuine cadence gap. Treat as high priority and schedule the nightly CEO huddle (~23:00 CT) to restore cadence.

**Session context**: This pattern emerged from the Sep 7 2026 scan+agenda run. The agenda correctly flagged meghan-alpha at high priority, but the Monday timing means this will self-correct after the nightly CEO huddle cycle. If the condition persists past Monday 23:59 CT, escalate.

### Shell Pitfall — Glob Expansion with tee -a

Already documented in this skill: `tee -a /tmp/huddle_scan_*.txt` expands the glob to ALL matching files. Always use an explicit filename variable:

```bash
OUTFILE="/tmp/huddle_scan_$(date +%Y%m%d_%H%M).txt"
python3 huddle_management.py scan ... 2>&1 | tee "$OUTFILE"
python3 huddle_management.py agenda ... 2>&1 | tee -a "$OUTFILE"
```