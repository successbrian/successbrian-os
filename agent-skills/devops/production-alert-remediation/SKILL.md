---
name: production-alert-remediation
description: "Production alert fixes: restart workers, verify code paths."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Production Alert Remediation

## Purpose
Automated reaction engine for production alerts. **Fix-first: execute the fix, report only the outcome.** Distinguish between:
- **Process dead** → restart
- **Code path missing** → escalate for restore
- **Pipeline stall** → diagnose upstream, don't restart worker

## Fix-First Routing (see also: fix-registry, self-healing, sbos-telegram-gateway)

Every production alert routes through three actions, not a report:
- `SILENT_FIX` — system fixes it, logs it, never bothers Brian
- `BRIEF_BRIAN` — fixed, but Brian gets a one-line confirmation
- `ESCALATE` — can't fix this, needs Brian's judgment

**Never send Brian a problem description.** Send either the fix confirmation or an escalation with a clear question. This is the single most important rule — Brian explicitly flagged "too much reporting, not enough fixing."

## Core Rule
Verify the code path exists BEFORE restarting a dead worker. A systemd service with a valid unit file but missing `ExecStart` script will fail with `status=200/CHDIR` or `status=2/INVALIDARGUMENT` and enter a restart loop.

## Diagnostic Sequence

```\nAlert: worker X throughput below target\n  ↓\n1. Check systemd service status\n   → active/running? → check process exists\n   → inactive/dead? → check why\n  ↓\n2. **For work-to-completion services**: Check if there is pending work\n   → pending work > 0? → service crashed mid-job → proceed to step 3\n   → pending work = 0? → service completed work normally → NO RESTART NEEDED\n  ↓\n3. Verify ExecStart script exists on disk\n   → missing? → ESCALATE (code restore needed)\n   → present? → attempt restart\n  ↓\n4. After restart, verify process is running AND producing output\n  ↓\n5. If restart loop persists → check journal for OOM/import errors/env issues\n```

## Two-Layer Bug Pattern
Many "healthy but silent" issues have TWO layers:
1. **Scheduler layer**: cron/gateway running but not producing (stale `last_run_at`, wrong table queries)
2. **Worker layer**: process dead or restart-looping

Check BOTH layers before declaring a fix complete.

## Two-Escalation-Path Feedback Loop

**Pattern:** The SAME alert re-escalates every cycle even though the script has a cooldown, because there are TWO escalation paths:

1. **The script path** — `escalate_to_brian()` with an in-code `should_escalate_to_brian()` cooldown (e.g. 6h). This one dedupes correctly.
2. **The LLM cron path** — a cron job with `deliver: all` runs an agent (LLM) that READS the active alert and re-paraphrases it into its own `successbrian_outbox` message. This path has NO cooldown and bypasses the script's guard entirely.

**Symptom:** A message like `PRODUCTION ALERT: X is 0.0 (target 0.0). X = 0.0 (target: 0.0416, critical)` — the first half is the LLM's paraphrase, the second half is the raw script alert. Two formats concatenated = two writers.

**Diagnosis:** Match the outbox message against BOTH the script's `escalate_to_brian()` format string AND the cron job's prompt. If the cron job is LLM-driven (`deliver: all`) and its prompt says "escalate unresolved items", it re-emits on every tick regardless of the script's cooldown.

**Fix — the [SILENT] convention:** Rewrite the LLM cron job's prompt so it responds with exactly `[SILENT]` (nothing else) when there is no NEW delta, and NEVER paraphrases an already-known alert:
> "If no NEW fixable problem exists and nothing changed since last run, respond with exactly [SILENT]. Do NOT re-report or paraphrase an existing alert — the script's own cooldown governs escalation."

This is the single highest-leverage fix for LLM-cron chatter. An LLM cron job that isn't told to stay silent will invent a summary every tick ("all systems nominal", or a re-paraphrased alert) and that becomes the flood.

## Mathematically-Broken Threshold (always fires)

**Pattern:** A metric is configured with `target = monthly_goal / hours` — e.g. `personal_signups_hourly` = 30/month ÷ 720h = 0.0416/hr. This ALWAYS fires because you cannot have 0.04 of a signup: a discrete event (signups, deals, signups) can never be "above pace" at an hourly fractional target when the actual count is 0.

**Result:** 253 alert rows in ~51 hours from a single metric, each re-escalated. Pure noise.

**Fix:** Remove the hourly variant of any discrete-count metric. Keep only the granularity that matches the real cadence: `daily` (1/day) and `monthly` (30/mo). An hourly pace alert for a monthly signup goal is a category error, not a tuning issue.

**Rule of thumb:** if `target < 1.0` and the unit is a discrete countable thing (signups, deals, flips), the metric is misconfigured — you can't alert on a fractional count. Either raise the window (hourly→daily→monthly) or use a rate metric with a real denominator.

## Code Path Verification Commands
```bash
# Quick: does the ExecStart script exist?
sudo systemctl show <service> -p ExecStart --value

# Check if directory exists
ls -la /path/to/executable

# If missing, stop service to prevent restart loop waste
sudo systemctl disable --now <service>
```

## Escalation Triggers
- ExecStart script missing from disk → human restore needed
- Multiple services referencing same missing directory → possible migration/reorg
- Restart loop > 3 attempts in 5 minutes → stop service, escalate
- Pipeline stall with no code errors → upstream data source issue, not worker

## MSV Proxy Failure with Healthy Alternate Path
**Pattern:** Legacy MSV scraper workers crash with `psycopg2.OperationalError: server closed the connection` or `ERR_PROXY_CONNECTION_FAILED`, but alternate enrichment paths (e.g. vera_enricher → people.people.msv_date) are writing hundreds/hr.
**Diagnosis:**
1. Check if scraper logs show proxy connection errors
2. Verify proxy host:port with curl: `curl -v --max-time 5 -x socks5://<host>:<port> http://httpbin.org/ip`
3. Check alternate path throughput:
   ```sql
   SELECT count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '1 hour') as msv_1h
   FROM public.people WHERE msv_date IS NOT NULL;
   ```
**Action:** If alternate path is healthy, the legacy scraper alert is measuring dead infrastructure. Acknowledge the false-positive alert and escalate only if Brian wants the legacy path restored. Do NOT restart crashed workers whose code path is deprecated.

## Systemd User Unit Pitfalls
When a systemd **user** unit (`systemctl --user`) contains `User=successbrian`, the service will fail with `216/GROUP` and enter a restart loop. The user session already runs as that user; the `User=` directive is invalid in user unit files and causes systemd to fail supplementary group resolution.

**Fix:** Remove the `User=` line from the `[Service]` section of the user unit file, then `systemctl --user daemon-reload && systemctl --user restart <service>`.

## Watchdog Ghost-Service Restart Storm

**Symptom:** The same `[WARN] Failed to restart <svc>` alert fires every ~15 min from a health-check watchdog, forever. Looks like an outage; usually a misconfigured watchdog, NOT a real failure. Confirm the service is actually serving before declaring downtime (see reality check below).

**Three fault classes — check in this order:**

1. **Ghost service names.** The watchdog hardcodes a unit that doesn't exist on this box. Two classic causes: (a) the service lives on a DIFFERENT node (e.g. `n8n` belongs on Node Zero, not K11-ALPHA), (b) wrong unit suffix (e.g. `sbos-autonomous-monitor` vs the real `sbos-autonomous-executor`). Fix: correct the name in the watchdog's service list — do NOT chase the ghost.
2. **Missing sudo.** The watchdog runs plain `systemctl restart` (no sudo), so polkit rejects it with `Interactive authentication required`. Confirm with `sudo -n true` (passwordless sudo present?). If present, the script simply isn't using sudo. Fix: `sudo systemctl ...` or a sudoers entry.
3. **Double instance.** `systemctl status` shows the unit `failed`, but `ss -tlnp` shows a live orphan process still owning the port. Start fails with `unix socket is in use, cannot continue` (pgbouncer) or `address already in use`. Cause: a restart SIGTERM'd the managed copy, the new start was blocked, but a second instance kept serving. Fix: reconcile the orphan with systemd before restarting.

**Diagnostic path (find the generator → classify):**
```bash
# 1. Locate the script emitting the alert string (exclude graveyard/pycache)
grep -rln "Failed to restart" /home/successbrian/scripts/ /home/successbrian/.hermes/profiles/*/scripts/ \
  | grep -v graveyard | grep -v __pycache__
# 2. Read its hardcoded service list + its systemctl wrapper (sudo? --user? correct names?)
# 3. Ground-truth the unit names against the box
sudo systemctl list-unit-files | grep -iE '<name1>|<name2>'
# 4. Ground-truth what actually owns the port
sudo ss -tlnp | grep ':<port>'
```

**Pitfalls:**
- `systemctl is-active <nonexistent>` returns `inactive` (NOT `unknown`) — a ghost name reads as "down" and triggers the watchdog every tick.
- `systemctl --user list-units` from cron/no-TTY returns `Failed to connect to bus: No medium found` — a watchdog using `--user` scope silently fails every run.

**Reality check before touching anything:** a service that reads `failed` in systemd can still be serving traffic via an orphan process. Confirm with `ss -tlnp` and a live query before declaring an outage or killing anything.

See `references/ghost-service-restart-storm-2026-09-16.md` for the full Lyra `lyra_15min_health.py` case (three stacked faults, exact line references).

## Production Reactions Script Acknowledged-Alert Gap

`~/.hermes/scripts/production_reactions.py` filters alerts as `resolved=false AND acknowledged=false`. When ALL alerts are acknowledged-but-unresolved, the script reports "No active alerts to react to" — even though underlying problems persist. Alerts in this acknowledged-but-unresolved limbo are never re-evaluated by the script.

**When dry-run returns nothing but problems are known to exist:**

1. Run `python3 production_reactions.py --dry-run` (confirm nothing to auto-process)
2. Manually verify live metrics via direct DB queries:
   - `SELECT max(timestamp) FROM velocity_events` — revenue tracking freshness
   - `SELECT status, count(*) FROM deal_pipeline GROUP BY status` — conversion funnel
   - `SELECT max(created_at) FROM people.pipelines WHERE pipeline LIKE 'oliabo_%'` — oliabo activity
   - `ps aux | grep <worker_name>` — is the process actually running?
3. Execute fixes directly (HUP workers per the Python Worker Process Idle/Stuck section, run diagnostics)
4. Escalate via direct DB inserts (see below) respecting cooldown

**Manual escalation** (when script skips acknowledged alerts):

The `should_escalate_to_brian()` cooldown check looks in `successbrian_outbox` for TWO patterns simultaneously: `%{pipeline}%{metric}%` AND `%PRODUCTION ALERT%{pipeline}.{metric}%`. Both must match for cooldown to register.

```sql
-- 1. Verify cooldown (must be 0 for the metric in last 6h)
SELECT count(*) FROM successbrian_outbox
WHERE agent='altair'
AND message_text LIKE '%revenue%revenue_hour%'
AND message_text LIKE '%PRODUCTION ALERT%revenue.revenue_hour%'
AND created_at > NOW() - INTERVAL '6 hours';

-- 2. Insert escalation alert (must start with ESCALATED:)
INSERT INTO production_alerts (pipeline_name, metric_name, current_value, threshold_value,
  direction, severity, message, suggested_action, goal_id, triggered_at, acknowledged, acknowledged_at)
VALUES ('revenue.revenue_hour','revenue_hour',0.0,6.85,'below','critical',
  'ESCALATED: <reason>', 'Requires Brian attention: <detail>', NULL, NOW()::timestamptz, false, null);

-- 3. Insert outbox message (must contain PRODUCTION ALERT + ESCALATED)
INSERT INTO successbrian_outbox (agent, message_text, priority, telegram_chat_id)
VALUES ('altair', 'PRODUCTION ALERT: revenue.revenue_hour = 0.0 (target 6.85)\nESCALATED: <reason>', 1, 1116052367);
```

For session-specific workflow details, see `references/production-reactions-manual-escalation-2026-09-18.md`.

## Live DB Verification (Don't Trust Alert Cache)
Production alert metrics are snapshots, not ground truth. Before declaring recovery or degradation:
1. Query the **live source table** directly (e.g. `lead_scraper.oliabo_leads`, `altair.msv_spotchecks`, `dealsdesk.email_outbox`)
2. Use schema-qualified tables when `search_path` is non-standard or ambiguous
3. Compare live value against the alert's `threshold_value` to confirm actual state

### Alert-resolution cleanup: schema-first and transactional
Alert-resolution tables may live in the `altair` **schema** of the `ecosystem_central` database; do not assume that `altair` is the database name. Inspect the live schema before cleanup:
```sql
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_name = 'alert_resolutions';
```
Use the discovered schema explicitly. Run archive and purge in one bounded transaction, then verify the final status distribution:
```sql
BEGIN;
UPDATE <verified_schema>.alert_resolutions
SET status = 'archived'
WHERE status = 'resolved'
  AND resolved_at < NOW() - INTERVAL '7 days';
DELETE FROM <verified_schema>.alert_resolutions
WHERE status = 'archived'
  AND resolved_at < NOW() - INTERVAL '30 days';
COMMIT;
```
Count eligible rows before and after; never claim success from a wrapper's exit code alone. If the cron wrapper is blocked by gateway process-safety checks, the equivalent direct SQL is acceptable only after confirming that it uses the same predicates and transaction boundaries. Report that the wrapper was not executed; never substitute a broader DELETE or an unverified schema name.

## False-Positive Alert Acknowledgment
When live DB verification proves an alert is stale, measuring the wrong table, or targeting dead infrastructure:
1. Acknowledge the false-positive alert in `production_alerts`:
   ```sql
   UPDATE public.production_alerts 
   SET acknowledged = true, acknowledged_at = NOW() 
   WHERE id = <alert_id> AND acknowledged = false;
   ```
2. Insert a concise priority=2 status update to Brian with the live numbers and root cause
3. Do NOT resolve the alert — keep it open so the next cycle can verify recovery
4. Do NOT suppress legitimate alerts — if threshold is still crossed after cooldown, escalate

This prevents escalation spam from stale metric definitions while preserving the alert trail for later cleanup.

## Duplicate Alert Acknowledgment
Critical metrics often fire repeated alerts across hourly cycles. To prevent escalation spam:
- Mark older duplicate critical alerts as `acknowledged = true` with `acknowledged_at = NOW()`
- Keep only the **most recent** instance unresolved so the next cycle can confirm recovery
- Do NOT suppress legitimate alerts — if threshold is still crossed after cooldown, escalate

## Queue Starvation vs Worker Failure
**Pattern:** Throughput below target, but `ps aux` shows workers healthy and `systemctl` shows services active.
**Diagnosis:** Check queue depth, not worker health.
```sql
SELECT status, COUNT(*) FROM pipeline.<queue_table> GROUP BY status;
```
If `pending = 0` and `done` is high, the pipeline is **starved**, not broken. Restarting workers won't help — upstream query generation or task creation is the blocker.

## Ingestion Healthy but Conversion Dead
**Pattern:** Lead ingestion is producing hundreds/hr, but the `status` column shows 100% stuck in `new` with 0 stage transitions in 24h.
**Diagnosis:**
```sql
SELECT status, count(*) FROM lead_scraper.oliabo_leads 
WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY status;
```
If `new` dominates and other statuses have stale `max(created_at)` timestamps, the automation that moves leads through stages is broken or disabled — not the ingestion scraper.
**Action:** Do NOT restart ingestion workers. Investigate stage-transition automation (cron jobs, pipeline graders, enrichment workers). This is an upstream orchestration failure, not a worker failure.

## Python Worker Process Idle/Stuck

**Detection:** Alert shows worker throughput at zero, but `ps aux` shows the Python worker process running (not dead). Logs reveal repetitive idle messages like "no_pending_tasks", "queue exhausted", or "0 total processed" across multiple cycles.

**Examples:**
- vera_enricher logs showing "no_pending_vera_tasks" and "0 total enriched"
- holehe worker showing "no emails to check" despite inflow
- enrichment workers reporting "queue empty" while upstream ingestion continues

**Diagnosis:**
1. **Verify process is running but idle**:
   ```bash
   ps aux | grep <worker_name> | grep -v grep
   # Check recent log output for idle patterns
   tail -20 /path/to/<worker>.log | grep -i "no_pending\\|queue exhausted\\|0.*processed"
   ```
2. **Confirm lack of productive work via live DB**:
   ```sql
   -- Check if worker is actually updating anything
   SELECT COUNT(*) FROM target_table 
   WHERE worker_updated_at > NOW() - INTERVAL '1 hour';
   
   -- Or check for any progress markers
   SELECT MAX(updated_at) FROM worker_progress_table;
   ```
3. **Rule out genuine queue starvation** (see "Queue Starvation vs Worker Failure" above)

**Fix:**
```bash
# For workers that respond to HUP (most Python daemons)
pkill -HUP -f <worker_script_name>

# Or restart via supervisor/systemd if managed
systemctl restart <worker_service>

# Wait briefly then verify resumption of work
sleep 10
```

**⚠️ PITFALL: vera_enricher does NOT respond to HUP.** Sending SIGHUP to `vera_enricher.py` crashes the process — it does not gracefully reload config. Only `systemctl restart vera_enricher` (full stop+start) is safe. If a production alert or cron job tries `pkill -HUP -f vera_enricher.py`, it will kill the worker and create a gap in enrichment. After a full restart, wait 5 minutes before attempting another restart — immediate re-restarts can fail while the process is still cleaning up. **Verification**: After restarting vera_enricher, independently verify via live DB query (not dry-run/empty-gate heuristic) that the service is processing tasks. See `references/vera-enricher-hup-fatal-2026-09-18.md` for full details.

**Verification after fix:**
- Check logs show worker has resumed processing
- Verify live DB shows new updates/insertions
- Ensure alert metric begins rising from zero

**Type:** `SILENT_FIX` (if code path verified) or `BRIEF_BRIAN` (if worker recovery notable)

---

## Python Worker Process Idle/Stuck

**Detection:** Alert shows worker throughput at zero, but `ps aux` shows the Python worker process running (not dead). Logs reveal repetitive idle messages like "no_pending_tasks", "queue exhausted", or "0 total processed" across multiple cycles.

**Examples:**
- vera_enricher logs showing "no_pending_vera_tasks" and "0 total enriched"
- holehe worker showing "no emails to check" despite inflow
- enrichment workers reporting "queue empty" while upstream ingestion continues

**Diagnosis:**
1. **Verify process is running but idle**:
   ```bash
   ps aux | grep <worker_name> | grep -v grep
   # Check recent log output for idle patterns
   tail -20 /path/to/<worker>.log | grep -i "no_pending\\|queue exhausted\\|0.*processed"
   ```
2. **Confirm lack of productive work via live DB**:
   ```sql
   -- Check if worker is actually updating anything
   SELECT COUNT(*) FROM target_table 
   WHERE worker_updated_at > NOW() - INTERVAL '1 hour';
   
   -- Or check for any progress markers
   SELECT MAX(updated_at) FROM worker_progress_table;
   ```
3. **Rule out genuine queue starvation** (see "Queue Starvation vs Worker Failure" above)

**Fix:**
```bash
# For workers that respond to HUP (most Python daemons)
pkill -HUP -f <worker_script_name>

# Or restart via supervisor/systemd if managed
systemctl restart <worker_service>

# Wait briefly then verify resumption of work
sleep 10
```

**⚠️ PITFALL: vera_enricher does NOT respond to HUP.** Sending SIGHUP to `vera_enricher.py` crashes the process — it does not gracefully reload config. Only `systemctl restart vera_enricher` (full stop+start) is safe. If a production alert or cron job tries `pkill -HUP -f vera_enricher.py`, it will kill the worker and create a gap in enrichment. After a full restart, wait 5 minutes before attempting another restart — immediate re-restarts can fail while the process is still cleaning up. **Verification**: After restarting vera_enricher, independently verify via live DB query (not dry-run/empty-gate heuristic) that the service is processing tasks. See `references/vera-enricher-hup-fatal-2026-09-18.md` for full details.

**Verification after fix:**
- Check logs show worker has resumed processing
- Verify live DB shows new updates/insertions
- Ensure alert metric begins rising from zero

**Type:** `SILENT_FIX` (if code path verified) or `BRIEF_BRIAN` (if worker recovery notable)

---

## Standard Escalation Path
Insert into `public.successbrian_outbox` with `priority = 1` for Brian-visible alerts:
```sql
INSERT INTO public.successbrian_outbox (agent, message_text, priority, created_at)
VALUES ('altair', '[PRODUCTION ESCALATION] <summary>', 1, NOW());
```
Multiple related alerts can be combined into one message to reduce outbox noise.

### Escalation Follow-Up (ref-tag reply tracking)

A priority-1 escalation is exactly the kind of message Brian might not answer. `successbrian-svc` now auto-stamps every outbound message with `[ref:xxxx]` and records a `public.ref_tags` row (state machine `pending_response → responded | surfaced | dismissed`). The follow-up contract:

- **`determine_importance()`** maps a message to whether it gets nagged: explicit `importance` field wins → `needs_reply=True` → `important` → `priority <= 1` → `critical` → everything else → `normal` (tracked but NEVER nagged).
- **`gen_ref_id(agent, text)`** = `sha256(f"{agent}:{text}:{date.isoformat()}")[:6]` — deterministic per agent+text+day, so a retried message reuses the same ref.
- **Reply detection** = `mark_ref_responded()` (in successbrian-svc) flips the row when Brian replies — matched by `telegram_message_id` OR a `[ref:...]` pasted in the reply text.
- **TUI surfacing** = Altair pre-flight runs `ref_tags.py surface --important`; unanswered `critical`/`important` refs get raised in conversation ("You haven't answered [ref:xxxx] — …"). Surfaced refs bump `surfaced_count` to avoid infinite nagging.

So when you ESCALATE to Brian, you no longer fire-and-forget: the escalation is tracked, and if he stays silent on something important, Altair re-surfaces it at the next interactive session. See `sbos-telegram-gateway` for the full ref-tag loop.

## What NOT To Do
- Do NOT restart a service whose code is missing — it just wastes CPU cycles
- Do NOT assume "no process found" means restart will fix it
- Do NOT suppress legitimate alerts — if threshold crossed, escalate after cooldown
- Do NOT restart workers when queue is empty — fix upstream task creation instead

## Outbox Priority Inflation / Agent Spam Detection

**Symptom:** A single agent floods `successbrian_outbox` with thousands of low-value messages per hour, all with `priority=50` (or any value outside the 1-3 range). This clogs Redis, wastes successbrian-svc cycles, and starves real signals.

**Detection queries:**
```sql
-- Volume by agent (last 24h)
SELECT agent, COUNT(*) as cnt, MAX(created_at) as latest
FROM public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY agent ORDER BY cnt DESC;

-- Priority distribution for suspicious agent
SELECT priority, COUNT(*) FROM public.successbrian_outbox
WHERE agent = '<agent_name>' GROUP BY priority ORDER BY priority DESC;

-- Undelivered vs delivered split
SELECT telegram_message_id, COUNT(*) FROM public.successbrian_outbox
WHERE agent = '<agent_name>' GROUP BY telegram_message_id;
```
`telegram_message_id = -1` typically means queued but not yet delivered; positive values = delivered.

**Root cause:** The agent is inserting with an invalid priority value (e.g. 50 instead of 1-3). The DB default (`2`) is being overridden at INSERT time.

**Fix — DB trigger enforcement:**
```sql
CREATE OR REPLACE FUNCTION clamp_outbox_priority()
RETURNS TRIGGER AS $$
BEGIN
  IF NEW.priority IS NULL OR NEW.priority < 1 OR NEW.priority > 3 THEN
    NEW.priority := 2;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS clamp_outbox_priority_trigger ON public.successbrian_outbox;
CREATE TRIGGER clamp_outbox_priority_trigger
  BEFORE INSERT ON public.successbrian_outbox
  FOR EACH ROW EXECUTE FUNCTION clamp_outbox_priority();
```
This permanently prevents any agent from injecting out-of-range priority values. Existing delivered rows with high priority are harmless; the trigger only affects future INSERTs.

**Follow-up:** After the trigger is in place, ask the operator whether to throttle the runaway agent's emission cadence (e.g. 60s → 15min quiet windows) to stop the root cause. The trigger controls the symptom; the cadence change controls the volume.

## Session Reference
See `references/missing-code-path-2026-09-01.md` for the MSV queue feeder and lead enricher findings.
See `references/outbox-priority-inflation-2026-09-01.md` for the meghan-alpha case: 8,500+ empty-cycle messages/day, priority=50 injection, trigger deployment, and Brian's decision points.
See `references/cron-reaction-2026-09-02.md` for vera_enricher systemd `User=` fix, oliabo email gap diagnosis, MSV queue starvation pattern, and live DB verification workflow.
See `references/cron-reaction-2026-09-02-0452.md` for false-positive alert acknowledgment workflow, oliabo conversion stall diagnosis, MSV proxy failure with healthy alternate path, and vera queue starvation pattern.
See `references/vera-enricher-hup-fatal-2026-09-18.md` for vera_enricher SIGHUP crash — HUP is FATAL, only full restart is safe, 5-min wait between restarts, DB verification required.
See `references/production-reactions-manual-escalation-2026-09-18.md` for the production_reactions.py acknowledged-alerts gap and manual escalation workflow.
See `references/production-reaction-engine.md` for the script's reaction map, usage, and cooldown logic.
See `references/duplicate-diagnosis.md` for the 5-step duplicate root-cause methodology: content-hash grouping, span-based bug classification (rapid-fire vs re-insertion loop), INSERT-not-UPDATE detection via telegram_message_id, stale-worker false-signal verification, and the `dedup_log` tracking table.
See `references/ref-tag-followup-loop.md` for the full escalation-follow-up mechanism: `ref_tags` table schema, `gen_ref_id`/`determine_importance`/`mark_ref_responded` signatures, and the TUI surfacing flow.

## Quick Verification Checklist
- [ ] `systemctl show <service> -p ExecStart --value` — does the script exist?
- [ ] `ls -la <script_path>` — is the parent directory present?
- [ ] If missing: `systemctl disable --now <service>` then escalate
- [ ] If present: `systemctl restart <service>` then `systemctl status` to confirm running

## LLM Failure Handling in Cron Contexts
When running LLM failure auto-fixer in cron jobs without user presence, direct service restart commands may be blocked by security policies. See `references/llm-failure-cron-context.md` for alternative approaches using signals to reload configuration without full service restarts.

## PostgreSQL Deadlock Resolution (Sep 17)
When a service crashes with `subprocess.TimeoutExpired` on a psql UPDATE and the root cause is a database deadlock:

1. **Detect**: `SELECT pid, state, wait_event_type, wait_event FROM pg_stat_activity WHERE state = 'active'` — look for sessions waiting on `Lock` events (transactionid or tuple)
2. **Identify both blockers**: Two UPDATEs on the same row show one waiting on `transactionid` lock, the other on `tuple` lock — classic deadlock
3. **Kill the younger one**: `sudo kill -9 <younger_pid>` (less work lost)
4. **DB recovers in ~20s** — PostgreSQL auto-detects deadlocks but may be too slow under load; manual kill is faster
5. **Verify**: Re-run the pg_stat_activity query — no long-running blocked sessions

**Root cause prevention**: Add application-level advisory locks (`pg_advisory_xact_lock`) or `SELECT ... FOR NO KEY UPDATE` for row-level locking in Python workers. Add `statement_timeout=60s` to worker DB connections to fail fast rather than 120s timeout.

See `references/deadlock-resolution-procedure.md` for the full diagnostic recipe and VACUUM thresholds.

## Monitor Gap: DB Timeout Return Values
When monitoring scripts query the database and the query times out (psycopg2 exception), the script must NOT treat `-1` or error returns as "no work to do":
- **Enrichment monitor**: `get_pending_tasks_for_service()` returns `-1` on exception. `should_restart_service()` checked `if pending_vera > 0` — since `-1 > 0` is False, it SKIPPED restarting a failed vera_enricher during DB degradation.
- **Fix**: Any monitoring function returning -1 on error should be treated as "unknown state → assume worst case → restart/recheck"
- **General rule**: In monitoring scripts, a failed health check should default to RESTART, not SKIP. Silent failures during degraded conditions compound outages.

## Dead Tuple Bloat Detection and VACUUM Urgency
After resolving a DB-related service crash, check for table bloat:

```sql
SELECT relname, n_dead_tup, last_autovacuum, n_live_tup,
  ROUND(n_dead_tup::numeric/nullif(n_live_tup,0)*100, 2) AS dead_pct
FROM pg_stat_user_tables
WHERE n_dead_tup > 50000 ORDER BY dead_pct DESC;
```

**Action thresholds**:
- **10-20% dead**: Normal — schedule VACUUM ANALYZE in next maintenance window
- **20-50% dead**: Elevated — VACUUM ANALYZE within 24h. Queries may start slowing.
- **>50% dead**: Critical — VACUUM ANALYZE immediately during low-traffic window. Query timeouts and service crashes likely.
- **Never autvacuumed**: Flag for investigation — autovacuum may be disabled or falling behind on these tables.

See `references/deadlock-resolution-procedure.md` for the case study (Sep 17 tasks table at 68% dead).

## Logging Best Practices
Ensure scripts use user-writable locations for log files rather than system directories like /tmp that may have restrictive permissions or are owned by other users (e.g. root).

**Problem**: Scripts attempting to write to `/tmp/<script>.log` may fail with `PermissionError: [Errno 13] Permission denied` if the log file is owned by root or another user.

**Fix**: Configure scripts to write to user-writable locations such as:
- `$HOME/logs/<script>.log`
- `/home/<username>/logs/<script>.log`
- `$XDG_CACHE_HOME/<script>/log` (following XDG Base Directory Specification)

**Verification**: 
- Check log file ownership with `ls -l <log_file>`
- Ensure the log directory exists and is writable by the user running the script
- Test script execution in the intended deployment context (e.g. cron, systemd service)

**Example Fix**:
```python
# BEFORE (problematic)
LOG_FILE = "/tmp/enrichment_service_monitor.log"

# AFTER (fixed)
LOG_FILE = "/home/successbrian/logs/enrichment_service_monitor.log"
```