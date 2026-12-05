---
name: huddle-daily-cycle
description: "Use when running the daily huddle automation cycle."
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Daily Cycle

## When to Use

- Run the autonomous daily huddle cycle (`daily_cycle.py`) — typically as a cron job
  after Brian goes to sleep (e.g. 04:00 system cron).
- Diagnose why the daily cycle did or did not trigger huddles.
- Understand the trigger conditions for agenda-driven huddles.
- Verify the 48h dedup window and cadence-counting logic.
- Interpret "No huddles needed today" as a **healthy** state, not a bug.

## The Five Phases

`daily_cycle.py` runs in five phases:

1. **Scan** — `scan_for_upgrade_potentials()` checks disk space (>85%), unmanaged gateway
   processes (not backed by any systemd unit at system or user level), and A2A hub health.
   Each finding is passed to `create_request()`, which dedups on `(source_agent, request_type,
   title)` within a 48-hour window.
2. **Agenda** — `determine_todays_huddle_targets()` evaluates three conditions (see below).
3. **Huddle** — For each target VP (max 3 per cycle, skip Gamma-node agents with no local
   profile), calls `run_huddle()` from `run_huddle.py` (v2, from `huddle-system/scripts/`).
   The v2 `run_huddle` handles all post-huddle work internally and returns only `session_id`.
4. **Post-huddle** — Handled inside `run_huddle` v2: updates both agents' `memories/MEMORY.md`
   (NOT the root-level phantom `MEMORY.md`), broadcasts to `knowledge_bridge.target='all'`,
   writes `agent_dreams` rows, detects follow-up huddles and persists them to `huddle_followups`.
5. **Ecosystem services** — If 2+ pending requests reference the same topics, logs an
   ecosystem service opportunity for Meghan's review.

## Trigger Conditions

`determine_todays_huddle_targets()` adds a VP to today's huddle list if ANY of:

| Condition | Threshold | VP |
|-----------|-----------|-----|
| Minimum cadence | completed huddles this week < `min_huddles_per_week` | The VP below minimum |
| Pending requests | 2+ pending `huddle_requests` target the same VP | The VP with >=2 |
| CEO decision | any pending request with `request_type='ceo_decision_needed'` | meghan-alpha |

**Key insight**: A single pending request targeting a VP does NOT trigger a huddle.
The 2-request threshold prevents huddles from firing on routine single-item alerts
(e.g., one "Unmanaged gateway processes" alert for lyra).

## 0 Targets ≠ All Clear

When `daily_cycle.py` returns **0 targets**, autonomously verify before concluding the ecosystem is healthy:

1. **Actual cadence**: Cross-check `huddle_sessions` (status='completed', this week) against `vp_huddle_minimums` — the cycle logic is correct but don't blindly trust "all minimums met" without verifying.
2. **Stale pending requests**: Query `huddle_requests WHERE status='pending'` (ANY age, not just 48h) — requests older than 48h are invisible to the agenda but may need triage. Run: `SELECT id, source_agent, request_type, title, created_at, target_vps FROM huddle_requests WHERE status='pending' ORDER BY created_at DESC;`
3. **Production alerts**: Check `production_hourly` in `ecosystem_central` for `alert_triggered=true` + `alert_severity='critical'` — a healthy agenda can coexist with revenue=$0, VERA stalled, or funds depleted.
4. **Write a report**: Save findings to `/tmp/huddle_daily_cycle_YYYYMMDD_HHMM.txt` documenting the cycle result + verification. The cycle is working correctly — it just can't see everything outside its logic gates.

## Normal Success Path

**"No huddles needed today - all minimums met, no pending requests"** is the **healthy** state. It means:
- All VPs met their weekly minimums (UNION ALL count for left+right agents).
- No VP has 2+ pending requests.
- No CEO decisions needed.

The script exits in seconds with no `hermes chat` subprocess spawns. This is NOT a bug.

**"No huddles needed today - all minimums met, no pending requests"** is the **healthy**
state. It means:
- All VPs met their weekly minimums (UNION ALL count for left+right agents).
- No VP has 2+ pending requests.
- No CEO decisions needed.

The script exits in seconds with no `hermes chat` subprocess spawns. This is NOT a bug.

## Cadence Counting

`get_huddle_counts_this_week()` counts `huddle_sessions` (NOT `huddle_schedule`, which is
never populated) where `status='completed'` and `started_at >= week start`, using UNION ALL
over `left_agent` and `right_agent`. The `vp_huddle_minimums` table's `huddles_this_week` /
`last_huddle_at` columns are dead columns — always read from `huddle_sessions` directly.

### Canonical cadence query

```sql
SELECT agent, COUNT(*)
FROM (
    SELECT left_agent AS agent
    FROM public.huddle_sessions
    WHERE status = 'completed'
    AND started_at >= DATE_TRUNC('week', NOW())
    UNION ALL
    SELECT right_agent AS agent
    FROM public.huddle_sessions
    WHERE status = 'completed'
    AND started_at >= DATE_TRUNC('week', NOW())
) AS huddles
GROUP BY agent;
```

## VP Minimums

| VP | min_week | requires_ceo |
|----|----------|-------------|
| meghan-alpha | 2 | yes |
| dealsdesk | 1 | no |
| oliabo-lead | 1 | no |
| trafficstreemz | 1 | no |
| vera | 1 | no |
| real-estate-lead | 1 | no |
| lyra | 1 | no |

## Execution

```bash
# Background (recommended — a single huddle = ~13-18 min of hermes chat subprocesses)
cd ~/.hermes/profiles/altair/skills/huddle-management-system/scripts
python3 daily_cycle.py &
# Report: /tmp/huddle_daily_cycle_<YYYYMMDD>_<HHMM>.txt
```

**Important**: `daily_cycle.py` imports `run_huddle` from `huddle-system/scripts/run_huddle.py`
(v2), NOT the v1 in `huddle_management.py`. The v2 signature is
`run_huddle(left_agent, right_agent, focus, goals, rounds=3)` — returns only `session_id`,
and handles post-huddle learning internally. Do NOT pass `agenda_items=` (TypeError) or unpack
a tuple — fold agenda text into `goals["summary"]`.

### Gamma-node skip

`daily_cycle.py` skips VPs with no local profile dir. Meghan-alpha's other instances live on
the Gamma node and have no local profile. The local `meghan-alpha` profile on K11-Alpha is used.

## Pre-flight Checklist

1. **Check for orphaned active sessions**:
   ```sql
   SELECT id, left_agent, right_agent, started_at
   FROM public.huddle_sessions WHERE status='active';
   ```
   If any exist, verify no `daily_cycle.py` process is running, then clean up in FK order.

   **DB role note**: The `memory_writer` role cannot read `huddle_sessions` (permission denied).
   Run the queries below as `successbrian` (`PGPASSWORD='<pw>' psql -U successbrian -d ecosystem_central`)
   or via `sudo -n -u postgres psql -d ecosystem_central`. `daily_cycle.py` itself connects as
   `successbrian` (DB_CONFIG), so cron runs are unaffected — only interactive verification needs the role.

2. **Check cron contention**: scan and daily-cycle crons both fire at 04:00. Stagger the scan.

3. **Check kilocode/free health**: if degraded (afternoons/peak), all turns will timeout
   at 180s, producing an empty but `completed` huddle that counts as satisfied for cadence.

## Post-Huddle Verification

After a huddle completes, verify the post-huddle learning was effective:

```sql
-- Check agreements/tasks were extracted
SELECT COUNT(*) FROM public.huddle_agreements WHERE session_id = <session_id>;
SELECT COUNT(*) FROM public.huddle_tasks WHERE session_id = <session_id>;
SELECT COUNT(*) FROM public.huddle_followups WHERE source_huddle_id = <session_id>;
-- Check for timeout/blocked messages (pitfall: empty huddle)
SELECT agent, LEFT(content, 80) FROM public.huddle_messages
WHERE session_id = <session_id>
AND (content ILIKE '%[timeout]%' OR content ILIKE '%[huddle-turn-blocked%'
     OR content ILIKE '%Initializing agent%');
```

## Pitfalls

- **Background execution required**: A 3-round huddle spawns 6 `hermes chat` subprocesses,
  each capped at 180s (~13-18 min total). Foreground terminal cap (600s) kills it mid-round-3,
  leaving an orphan `active` session with `rounds_total=0`.
- **Cron contention**: scan and daily-cycle both fire at 04:00, doubling provider spend.
- **kilocode/free timeout**: All turns can time out at 180s on degraded provider, producing
  a mechanically `completed` but substantively empty huddle. Check `huddle_messages` for
  `[timeout]` before trusting cadence.
- **Dead columns in vp_huddle_minimums**: `huddles_this_week` / `last_huddle_at` are never
  updated. Always read from `huddle_sessions`.
- **Phantom MEMORY.md**: `update_agent_memory` writes to `memories/MEMORY.md`, NOT the
  profile-root `MEMORY.md` which Hermes never reads.
- **Follow-up huddles persist but never trigger agenda targets**:
  `persist_followup_huddles()` in `run_huddle.py` writes follow-ups to
  `public.huddle_followups`, but `determine_todays_huddle_targets()` never queries that
  table. As of Aug 30 2026, there are 5 pending follow-up huddles (from altair↔vera and
  altair↔dealsdesk sessions) sitting idle. Fix: add a query in
  `determine_todays_huddle_targets()` that reads pending `huddle_followups` and adds them
  as targets (priority normal-high), deduped against existing targets.

- **Stale pending requests invisible to 48h window**: `get_pending_requests(since_hours=48)`
  excludes requests older than 48h even if `status='pending'`. On Aug 30, 2026, two high-priority
  pending requests from Aug 16 (14 days old: "Shared campaign infrastructure as ecosystem service"
  and "Campaign flow logic decisions needed") were invisible to the agenda but remained unresolved.
  Operators must manually query for stale pending requests:
  `SELECT id, title, created_at, target_vps FROM huddle_requests WHERE status='pending' AND created_at < NOW() - INTERVAL '48 hours'`.

- **Scanner dedup freezes the request description → PID list drifts from live state (Sep 1 2026).** When `create_request` dedups within the 48h window, it returns the EXISTING request and does NOT refresh `description`. So the "Unmanaged gateway processes" request's embedded PID list is frozen at creation time. The bare `hermes-gateway.service` re-PIDs on each `--replace` restart, so a PID listed as orphaned in the description may already be managed by the time you read it (observed: description said 3 orphans `44317, 54430, 60268`; live truth was 2 — `54430` had re-PID'd to `50917` and was managed). ALWAYS re-verify live before acting; never trust the PID list in a deduped request's description. The two genuine orphans on K11-Alpha (both children of `cron_ticker.py` PID 38215) are `--profile arbitrage-scout` and `gateway run --profile meghan` (note: `meghan` carries the `--profile` flag AFTER the subcommand).
- **Verification script must include the BARE `hermes-gateway.service` unit.** A managed-PID regex like `hermes-gateway-[a-z0-9-]+\.service` requires a `-<profile>` suffix and MISSES the bare default unit (no suffix), falsely flagging it as unmanaged. Include `systemctl show -p MainPID hermes-gateway.service` explicitly, or use `hermes-gateway(?:-[a-z0-9-]+)?\.service`.

## Pre-flight: Target Count Dictates Execution Mode

Before launching `daily_cycle.py`, check `determine_todays_huddle_targets()`:

- **0 targets AND no active sessions** → completes in <5 seconds (scan only, no `hermes chat`
  subprocesses). Safe to run in foreground if you just want the scan.
- **1+ targets** → ~13-18 min per huddle (6 hermes chat turns × 180s cap). MUST use
  background mode — foreground terminal cap (600s) kills it mid-round-3.

```python
from huddle_management import determine_todays_huddle_targets
targets = determine_todays_huddle_targets()
print(f"Targets: {len(targets)} — {'background required' if targets else 'foreground OK'}")
```

## References

- See `references/daily-cycle-operational-patterns-2026-08-29.md` for the full verified
  operational patterns document (created in huddle-deliberation-system/references/).
- See `references/gateway-sprawl-verification-2026-08-30.md` for the technique to verify
  "Unmanaged gateway processes" findings by collecting managed PIDs from both system-level
  and user-level systemd units, plus parent-process investigation to avoid killing
  cron_ticker-spawned children that will respawn.
- See `references/huddle-field-length-overflow-2026-09-08.md` for details on mitigating
  "value too long for type character varying(255)" errors when combining detailed
  pending requests into huddle agenda text (observed Sep 8 2026 during trafficstreemz huddle).
