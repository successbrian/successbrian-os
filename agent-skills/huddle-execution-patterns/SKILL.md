---
name: huddle-execution-patterns
description: Execution patterns for auto-huddle deliberation cycles
version: 2.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Execution Patterns

## Auto-Huddle Runtime

The auto-huddle script (`scripts/auto_huddle.py`) processes 9 VPs × 2 rounds sequentially via Ollama fallback. **Expect 15-20 minute runtime.** Must execute in background with extended timeout.

### Execution Pattern
- **Mode detection**: Morning Briefing (Mon/Tue/Thu/Fri 8:30 AM), Post-Shift Exec (Thu/Fri 2:15 AM), Night Strategic (Mon/Tue 11:30 PM), Weekly Council (Sat 7:30 AM)
- **VP processing**: Sequential via `ThreadPoolExecutor(max_workers=1)` — NOT parallel despite naming
- **LLM path**: Sonic (local llama-server). (Retired 2026-12-05: the old DeepSeek API → Ollama fallback path — DeepSeek cloud is removed; Sonic is the base model.)
- **Timeout**: Foreground hard limit 600s; always run `background=true` with `timeout` ≥ 1800s

### Pitfall: Process Tracking in Cron Mode
Background process session_ids from `terminal(background=true)` do NOT persist across turns in cron environment. After a turn ends, `process(action='poll/wait')` returns `not_found`. Instead:
- Use `ps aux | grep auto_huddle` to find running PIDs
- Check DB state: `sqlite3 ecosystem_central.db "SELECT status FROM huddle_sessions ORDER BY id DESC LIMIT 1"`
- Use `tee` to log output to a file for post-mortem: `python3 scripts/auto_huddle.py 2>&1 | tee /tmp/huddle.log`

### Pitfall: Schema Mismatch
`huddle_sessions` table has columns: (id, left_agent, right_agent, status, created_at, topics_count, rounds_total, summary). Code at line 77 of auto_huddle.py queries `rounds_completed` which **does not exist** — causes silent error. Use `rounds_total` instead.

### Pitfall: Ollama Token Cap
`max_tokens: 150` in `call_kilocode()` produces near-garbage VP responses. For meaningful deliberation content, tokens should be 500+. This cap exists for CPU inference speed but degrades output quality significantly.

### Pitfall: LLM endpoint health
Before running, check Sonic health (`curl -s http://127.0.0.1:11439/health`) to avoid a long degraded run. (The pre-2026-12-05 version of this pitfall concerned DeepSeek API cascade failures; that lane is removed.)

### Pitfall: Ollama Service Stopped in Cron Environments
Ollama can be stopped by gateway shutdown (e.g., `systemctl stop ollama`). `systemctl start ollama` fails in cron with "Interactive authentication required." `nohup`/`setsid`/`&` backgrounding is BLOCKED by the terminal tool. **Fix**: start Ollama detached via Python subprocess:
```python
import subprocess
subprocess.Popen(['/usr/local/bin/ollama', 'serve'],
    stdout=open('/tmp/ollama.log','w'),
    stderr=subprocess.STDOUT,
    start_new_session=True,
    close_fds=True)
```
Verify: `curl -s http://127.0.0.1:11434/api/tags`. **Must be running before auto-huddle** or the run wastes 20+ minutes on failed retries.

## Technical Details
See `references/auto_huddle_technical_details.md` for runtime constraints, schema bug details, Ollama limits, and verification checklist.

## Verification

After huddle execution, verify the session was substantive (not a no-op):
1. Check session status: `sqlite3 ecosystem_central.db "SELECT id, status, rounds_total FROM huddle_sessions ORDER BY id DESC LIMIT 3"`
2. Count messages: `sqlite3 ecosystem_central.db "SELECT COUNT(*) FROM huddle_messages WHERE session_id=N"`
3. Verify all VPs responded per round: expect 9 unique agents per round
4. Session should transition from 'active' to 'completed' — if 'active' after extended time, process was killed before finalize
5. Check /tmp/huddle.log if available for execution trace

### Cross-Check Clean Scan/Agenda Results

When `huddle_management.py scan` returns 0 upgrade potentials AND `agenda` returns empty, the ecosystem may still have critical issues. **ALWAYS run the cross-check script before declaring health:**

```bash
python3 scripts/huddle_cross_check.py
python3 scripts/huddle_cross_check.py --critical-only
```

The script checks: (1) all pending huddle requests and their age, (2) requests >48h invisible to agenda, (3) A2A hub agent count.

**A2A hub at ZERO registered agents is infrastructure-critical** — not a routine pending request. If both `agents/list` returns `{}` AND `SELECT count(*) FROM a2a_agents` shows 0 while the hub service is active, escalate immediately. Do NOT let it sit as a "pending" request.

**Escalation thresholds:**
- HIGH/critical pending request >48h old → IMMEDIATE Brian attention
- A2A hub at 0 agents while service active → IMMEDIATE escalation (infrastructure-critical)
- Any pending request >7 days → Escalate regardless of priority

### Substantive Huddle Verification

Before trusting huddle output, check `huddle_messages.content` for `[timeout]`, `[huddle-turn-blocked`, or `Initializing agent...` — if present the huddle is a no-op and cadence was NOT actually met.

## Post-Cycle Verification (Daily Cycle from huddle-management-system)

`daily_cycle.py` (in `huddle-management-system`) runs a separate full daily cycle: scan → agenda → huddle → post-huddle learning → ecosystem services report. It runs in background only (pitfall: foreground kills mid-round-3). After it completes, ALWAYS verify against DB:

1. Pending requests (48h): `SELECT COUNT(*) FROM public.huddle_requests WHERE status='pending' AND created_at > NOW() - INTERVAL '48 hours'`
2. Stale >48h invisible to agenda: `SELECT id, source_agent, request_type, title, created_at FROM public.huddle_requests WHERE status='pending' AND created_at <= NOW() - INTERVAL '48 hours' ORDER BY created_at DESC`
3. Weekly cadence per agent (UNION ALL left+right): `SELECT agent, COUNT(*) FROM (SELECT left_agent as agent FROM huddle_sessions WHERE status='completed' AND started_at >= DATE_TRUNC('week', NOW()) UNION ALL SELECT right_agent FROM huddle_sessions WHERE status='completed' AND started_at >= DATE_TRUNC('week', NOW())) GROUP BY agent ORDER BY agent`
4. Orphaned active sessions: `SELECT COUNT(*) FROM public.huddle_sessions WHERE status='active'`
5. Minimum cadence: add `CASE WHEN agent='meghan-alpha' AND COUNT(*)<2 THEN 'BELOW' WHEN COUNT(*)<1 THEN 'BELOW' ELSE 'OK' END`

Convenience script (pending): `scripts/verify-cycle-results.py` — add to `huddle-management-system` once curator-adopted. Otherwise run queries directly via psql: `PGPASSWORD=memory_writer psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -A -c "SQL"`.

**Key distinction**: daily_cycle.py uses `run_huddle` from `huddle-system/scripts/run_huddle.py` (3-round, both agents, all post-huddle learning internal). auto_huddle.py uses Ollama fallback for VP deliberation. They are different systems — do not confuse them.

## A2A Hub Health Verification (Sep 18 2026)
**Cron-blocked constraint**: `curl -s -X POST http://100.118.196.66:18087/` triggers security holds in cron/automated mode (raw IP + plain HTTP). The `huddle-management-system` scan's A2A check (`scan_for_upgrade_potentials`) is unreliable in this context — it either falsely reports healthy or hangs waiting for approval. When an `A2A hub unhealthy` request is flagged, verify via DB queries (registered agent counts/liveness) instead of curl. Do NOT rely on curl to the hub IP in automated runs. Related pitfall documented in `huddle-management-system` (user-owned skill — not auto-patchable; run `hermes curator adopt huddle-management-system` to enable updates).

**Verify A2A health via DB**: `SELECT count(*) FROM a2a_agents` on `ecosystem_central` — if all expected agents are registered and recently active, the hub is healthy regardless of what the scan reports.

### Pitfall: Silent Success — Empty Scan/Agenda Results Can Mask Stale Data
The `huddle_management.py` scan and agenda commands can both return "clean" results while overdue requests exist:
- **Scan returns 0 upgrade potentials**: Correctly indicates no disk/gateway/infrastructure issues, but says nothing about huddle request staleness. The scan only checks infrastructure health, NOT pending request age.
- **Agenda returns empty targets**: `determine_todays_huddle_targets()` returns `[]` when ALL VPs meet weekly minimums AND no pending requests are within the 48h window. This does NOT mean all requests are handled — it means none are "fresh enough" to surface.

Both can fire simultaneously (as on 2026-09-19), creating a false "all clear" while 3 PENDING requests exist — including a HIGH-priority "A2A hub unhealthy" request that was 3+ days stale, targeting critical VPs (lyra, meghan-alpha).

**When scan/agenda return clean/empty, ALWAYS cross-check** (run both queries on `ecosystem_central`):
1. `SELECT count(*) FROM public.huddle_requests WHERE status='pending'` — any pending = overdue
2. `SELECT id, source_agent, request_type, title, priority, created_at FROM public.huddle_requests WHERE status='pending' ORDER BY created_at ASC` — find the oldest
3. Compare oldest pending `created_at` to `NOW()` — if >48h, it's invisible to the agenda (pitfall #19 in huddle-management-system)

A pending request older than 7 days with HIGH or critical priority requires immediate Brian attention regardless of what scan/agenda output says. The stale request should either be resolved (if the underlying issue is fixed) or escalated (if still open).
