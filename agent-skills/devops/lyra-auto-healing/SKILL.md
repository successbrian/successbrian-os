---
name: lyra-auto-healing
description: "Lyra's SBOS-native infrastructure watchdog — monitors systemd services, pipeline throughput, and KPIs every 30min; classifies issues into 19 categories and routes silently to only responsible agents; auto-restarts failed services with progressive 4-layer response; measures goal outputs via pipeline_metrics; writes structured logs to successbrian_os.logs"
version: 1.0.0
tags: [lyra, watchdog, auto-restart, deepseek, healing]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Lyra Auto-Healing Watchdog

## Lyra SBOS Integration Layer (Sep 14, 2026)

**Lyra remains a Hermes Agent.** Her core (SOUL.md, model, A2A hub, huddles, dream cycle, cron jobs, kanban) is unchanged. Custom SBOS integrations live in `~/.hermes/profiles/lyra/scripts/sbos/` as Python modules she calls directly.

### Fork Architecture

```
Hermes core (/home/successbrian/.hermes/hermes-agent/) — unchanged
    ↓ hermes --profile lyra
Lyra profile (~/.hermes/profiles/lyra/) — unchanged
    ↓ inherits Hermes tools, gains SBOS tools
SBOS execution layer (~/.hermes/profiles/lyra/scripts/sbos/) — NEW
```

### Modules Created (Sep 14, 2026)

| Module | Purpose |
|--------|---------|
| `sbos_db.py` | Shared DB connection pool (pgBouncer-aware, PGPASSWORD env) |
| `health_check.py` | 15-min health check → structured JSON (load, mem, disk, services, n8n, pgBouncer) |
| `fix_registry.py` | Query/execute fix-registry entries |
| `systemd_control.py` | Unit status/restart/start/stop/enable/disable |
| `gateway_control.py` | Gateway health/restart/replace/list |
| `kanban_operate.py` | Kanban create/assign/status/cleanup/complete |
| `config_operate.py` | Config get/set/validate/diff |
| `alert_escalate.py` | Escalation → dream + knowledge bridge + question engine |

### Integration with Lyra SOUL.md Modes

**MODE A (15-min):** SBOS-powered execution
```python
health = sbos_health_check()
if health['issues']:
    for issue in health['issues']:
        sbos_fix_registry(action='execute', fix_id=issue)
    sbos_alert(level='warn', message=f"Issues: {health['issues']}")
```

**MODE B (Kanban):** Direct kanban operations
```python
sbos_kanban(action='create', title='Fix pipeline stall', assignee='enrichment-orchestrator')
```

**MODE C (7am):** Deep dive reports
```python
report = sbos_dream_report()  # Phase 2
sbos_alert(level='info', message=report, target='altair')
```

### Key Design Principles

1. **Hermes brain, custom hands.** Lyra keeps reasoning, A2A, huddles, dreams. Custom daemons handle 15-min execution (no LLM overhead, sub-second, runs even if all LLMs down).
2. **SBOS modules shared.** Modules at `~/.hermes/profiles/lyra/scripts/sbos/` are importable by any profile that needs them.
3. **db_pool first.** All modules use `from sbos_db import execute, fetch_one, fetch_all` — no hardcoded credentials, pgBouncer-aware, PGPASSWORD env var only.

### Extension Guide

To add a new SBOS tool for Lyra:
1. Create `~/.hermes/profiles/lyra/scripts/sbos/<name>.py` with a single public function
2. Import `from sbos_db import execute, fetch_one, fetch_all` for DB access
3. Syntax-check: `python3 -m py_compile <name>.py`
4. Import-test with mock sbos_db: `python3 -c "import sys; sys.modules['sbos_db']=type(sys)('sbos_db'); exec(open('<name>.py').read())"`
5. Add to Lyra SOUL.md MODE A/B/C as appropriate
6. Optionally register as a Hermes tool in `~/.hermes/profiles/lyra/config.yaml`

See `LYRA-SBOS-INTEGRATION.md` for the full architecture doc and `LYRA-SBOS-IMPLEMENTATION.md` for the implementation summary.

Lyra's role is **MONITOR + SAFE AUTO-RESTART only**. She is a watchdog, NOT a decision-maker.

**Lyra MAY:**
- Watch systemd services, processes, KPIs, hardware telemetry
- Auto-restart failed services (safe patterns only)
- Classify + route issues to the responsible agents

**Lyra MUST NOT:**
- Decide model selection, model fleet, or inference architecture — these are **Brian-locked** (see `model-fleet-locked` skill)
- Freeze, prioritize, or greenlight the training queue
- Make deployment decisions (merge → GGUF → Ollama → wire into an agent)
- Issue strategic/analytical directives (Meghan rejected this Jul 22)

Any Lyra output touching inference / model-fleet / training is **advisory only** and requires Brian's explicit approval before it binds.

**Incident (Aug 19, 2026):** On Jul 18 the Saturday Deliberation cast Lyra as "Training Infrastructure Lead" and she issued "FREEZE training queue until GPU node deployed," recorded as consensus. That was an authority overstep — training/model-fleet decisions are Brian-locked, not Lyra's to make. Brian voided it. Deliberation role assignments must NOT grant Lyra (or any non-CEO agent) binding authority over inference/model-fleet/training.

## Overview

Lyra operates as a Python daemon running every 30 minutes via systemd:
- **Primary daemon:** `/home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py`
- **Issue router:** `/home/unified_people_pipeline/pipeline/lyra_router.py` (NEW Jul 31, 2026)
- **Routing table:** `ecosystem_central.public.lyra_issue_routing`

**⚠️ MAJOR ARCHITECTURE CHANGE (Jul 31, 2026):** Lyra no longer broadcasts to everyone. Issues are classified by category and routed ONLY to the agents who need to see them via the `lyra_router` module. No more `target='all'`. No more stdout printing. No more "all clear" status files. Lyra is SILENT when healthy.
Runs every 30 minutes via systemd (PID 20434, since Jul 22).

## ⚠️ PARADIGM SHIFT: Beyond Heartbeats — Output-Based Monitoring (Jul 30, 2026)

Brian's mandate: "I really don't care if things post a heartbeat. A cron job can post a heartbeat. That's words. That's not impressive. It can post a heartbeat but get stuck processing. We need to know it got stuck and didn't enrich names for 2 hours (max)."

**The old model (deprecated):** Check systemd status. Is the service running? Yes → green. No → restart.
**The new model:** Check output counters against goals. Is this component producing what the goal demanded?

### What This Means for Lyra's Monitoring

Lyra must shift from checking "is it alive?" to checking "is it producing?" For every monitored component:

| Component | Old Check | New Check |
|-----------|-----------|-----------|
| Vera enricher | `systemctl is-active` | `SELECT COUNT(*) FROM pipeline_counters WHERE source='vera' AND last_updated > NOW() - INTERVAL '1 hour'` |
| People discovery | `pgrep -f` | `SELECT COUNT(*) FROM pipeline_counters WHERE source='discovery' AND metro='Dallas' AND last_updated > NOW() - INTERVAL '24 hours'` |
| SearXNG worker | `systemctl is-active` | `SELECT COUNT(*) FROM searxng_search_queue WHERE processed_at > NOW() - INTERVAL '2 hours'` |

### The 2-Hour Hard Ceiling

Any pipeline component producing zero measurable output for 2 consecutive hours triggers escalation:
1. **First:** Auto-restart, re-queue stalled work
2. **Second:** Log to `successbrian_os.outbox` for Logbeagle root-cause analysis
3. **Third:** Telegram alert to Brian ("Dallas pipeline silent for 2h")
4. **Fourth:** Escalate to Altair for manual fix

### Heartbeats Are Still Tracked — They're Just Not the Alert Signal

Systemd status, pgrep checks, and uptime are still useful for root-cause analysis AFTER an output-based alert fires. They answer "why did output stop?" not "should I alert?" The alert fires on output stall, not heartbeat miss.

### Counter Dependency

This shift requires `pipeline_counters` to be actively maintained. As of Jul 30, 2026, `pipeline_counters` in `people_unified` has been stale since Jul 15. Reactivating counters is the prerequisite for output-based monitoring. See `ecosystem-design-principles` Rule 17.

Lyra's watchdog runs as a Hermes cron job (`*/10 * * * *`). This means:

- **When the Hermes cron scheduler freezes, Lyra freezes too.** She relies on the same scheduler she's supposed to guard.
- **Lyra cannot detect a scheduler freeze.** Her 10-minute check never fires, so she never notices she hasn't fired.
- **Lyra cannot detect her own gateway crash.** On Jul 13, 2026, Lyra's gateway crashed (interpreter shutdown after approval prompts blocked every tool call). Her cron jobs froze at Jul 11. Lyra was dead for 21 hours before anyone noticed. She had no way to self-recover.
- **The external watchdog fills this gap.** See "Cron Scheduler Health — Freeze Detection & Recovery" in the `ecosystem-orchestration` skill for the full architecture.

**This is by design, not a bug — but it's a known limitation.** Lyra watches systemd services, gateways, and processes. The cron scheduler itself must be watched by a separate mechanism because Lyra runs ON that scheduler.

**⚠️ VERIFICATION GAP — External Watchdog PLANNED but NEVER INSTALLED (Aug 8, 2026):** The text above says `cron_heartbeat_watchdog.py` "runs via system crontab" but as of Aug 8, 2026 this file does NOT exist at `~/.hermes/profiles/altair/scripts/cron_heartbeat_watchdog.py` and there is NO system crontab entry for it. The user crontab has an entry (`* * * * * /home/successbrian/.hermes/profiles/lyra/bin/watchdog.sh`) but its contents are unverified. The architectural gap documented July 13 remains OPEN — Lyra cannot detect her own scheduler freeze because the external watchdog was never deployed. **When diagnosing Lyra health, always verify:** `ls ~/.hermes/profiles/altair/scripts/cron_heartbeat_watchdog.py` and `crontab -l | grep heartbeat`.

## Architecture

```
Service down
  ↓
Restart attempt #1-2
  ↓
Still down → attempt #3
  ↓
🧠 SONIC DIAGNOSIS
  → Reads journalctl --user -u SERVICE -n 80
  → Sends to Sonic (local qwen-a3b)
  → Returns: ROOT CAUSE + FIX + CONFIDENCE
  ↓
HIGH confidence + safe fix → auto-apply
  ↓
Service back → logged as auto-healed
  ↓
Fix fails or Medium/Low confidence
  → Diagnosis written to altair.agent_daily_status
  → Escalated: 3 fails→Altair, 5→Meghan, 7→Brian (1 line)
```

## Key Files

- **Primary daemon:** `/home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py`
- **Issue router:** `/home/unified_people_pipeline/pipeline/lyra_router.py`
- **SBOS integration:** `/home/unified_people_pipeline/pipeline/lyra_sbos.py`
- **Goal metrics:** `/home/unified_people_pipeline/pipeline/goal_metrics.py`
- **Debug engine:** `/home/unified_people_pipeline/pipeline/lyra_debug.py`
- **Scraper router:** `/home/unified_people_pipeline/pipeline/scraper_router.py`
- **Proxy router:** `/home/unified_people_pipeline/pipeline/proxy_router.py`
- **Routing table:** `ecosystem_central.public.lyra_issue_routing`
- **Pipeline metrics:** `ecosystem_central.public.pipeline_metrics`
- **Debug KB:** `ecosystem_central.public.debug_knowledge_base`
- **System KPIs:** `ecosystem_central.public.system_kpis`
- **GPU comparison:** `ecosystem_central.public.gpu_comparison`

## Monitored Services

vera_enricher, people-enricher (1-4), msv-scraper (1-4), msv-redis-bridge,
pf-familytreenow, pf-fastpeoplesearch, thatsthem-scraper,
hermes-gateway-altair, openclaw-gateway

**External Dependencies:** Lyra also monitors critical external dependencies:
- Sonic endpoint health (local llama-server)
- Redis authentication (if configured in .env)
- Telegram bot token validity and API responsiveness

## ⚠️ NEW PITFALL: Lyra Checks Systemd, But Processes May Run Outside Systemd (Jul 22, 2026)

Lyra uses `systemctl is-active <service>` and `systemctl status <service>` to determine if a process is healthy. However, several critical processes on Alpha run OUTSIDE systemd — launched via nohup, direct Python invocation, or Hermes profile scripts. These processes show as `inactive (dead)` or `failed` in systemd even though they are running fine via `pgrep -f`.

**Examples from Jul 22:**
- `vera_enricher.py` — running as PID 62527 via `/home/successbrian/agents/pipeline/` but `vera-enricher.service` shows `inactive (dead) since Jul 21`
- `searxng_worker.py` — running as PID 17172 via `/home/unified_people_pipeline/scrapers/` but `searxng-worker.service` shows `failed since Jul 21`
- `qwen_task_daemon.py` — running as PID 1735 via `/home/successbrian/.hermes/profiles/altair/scripts/` but `qwen-worker.service` shows `inactive since Jun 24`

**Consequence:** Lyra generates false "service down" alerts for hours or days because systemd status does not reflect actual process health. These false alerts flood the knowledge bridge and desensitize the triage council.

**Fix options (in priority order):**
1. Migrate the process to a systemd service with `Restart=always` — preferred, permanent
2. Change Lyra's check from `systemctl is-active` to `pgrep -f <script_name>` for known non-systemd processes
3. Add a `pgrep` fallback: check systemd first, if the service is dead but the process is running, log a warning instead of an alert
4. Add the process to Lyra's `WORKER_PATTERNS` list (uses pgrep directly)

**Long-term fix:** The `logbeagle` agent reads alerts from Lyra and can cross-reference process existence (`pgrep -f`) against Lyra's systemd status. A Logbeagle response of "systemd shows dead but process is running at PID X" can auto-dismiss the Lyra alert. This is the preferred pattern — Logbeagle adds the context layer Lyra lacks.
**Note:** Some services may be intentionally inactive in systemd when designed to run via cron (e.g., vera-enricher.service). Lyra should check for corresponding cron jobs and validate they are executing successfully rather than falsely alerting on inactive systemd services.

## Diagnosis Knowledge Base

Every LLM diagnosis is stored permanently in `altair.lyra_diagnoses` for future reference. Before calling the API, Lyra checks the KB — if a prior fix worked for the same service, she reuses it without burning an API call.

### KB Table Schema
```sql
CREATE TABLE altair.lyra_diagnoses (
    id SERIAL PRIMARY KEY,
    service_name TEXT NOT NULL,
    root_cause TEXT,
    suggested_fix TEXT,
    confidence TEXT,
    fix_attempted BOOLEAN DEFAULT FALSE,
    fix_worked BOOLEAN,
    journal_snippet TEXT,
    diagnosed_at TIMESTAMPTZ DEFAULT NOW()
);
```

### KB Workflow
1. Service fails 3 restarts
2. **Check KB first**: `SELECT * FROM lyra_diagnoses WHERE service_name=X AND fix_worked=true ORDER BY diagnosed_at DESC LIMIT 3`
3. If KB hit → apply known fix, skip API call
4. If no KB hit → call Sonic → store diagnosis → try fix → record outcome
5. Fix outcome recorded: `UPDATE lyra_diagnoses SET fix_attempted=true, fix_worked=<bool>`

### Confidence-Based Auto-Apply
- **High confidence + safe fix** → auto-apply (safe patterns: systemctl restart, rm /tmp, mkdir, chmod, pip/npm install)
- **Medium/Low or unsafe fix** → log only, escalate to Altair with diagnosis

## Safe Auto-Fix Patterns

Only auto-applies fixes starting with:
- systemctl restart / systemctl --user restart
- rm -rf /tmp, rm /tmp
- mkdir -p, chmod, chown
- pip install, npm install

## Cron

```bash
hermes cron create --name lyra-auto-restart --schedule "*/10 * * * *" \
  --script scripts/lyra_watchdog.py --no_agent --deliver local \
  --workdir /home/successbrian/.hermes/profiles/altair
```

## Environment

Requires Sonic reachable at the local llama-server endpoint (no API key — local model).

## Cron Scheduler Health Check (July 6, 2026)

Lyra now also guards the Hermes cron scheduler. One stuck job blocks the entire queue because the scheduler picks the minimum next_run across all jobs. Diagnosed July 6: 19 old scout crons stuck at June 27 prevented all night shift jobs from firing.

**Script:** `~/.hermes/profiles/altair/scripts/lyra_cron_health.py`
**Schedule:** 00:30 daily (`lyra-cron-health-0030`, job `0805902a4c35`)

**What it does:**
1. Reads `~/.hermes/profiles/altair/cron/jobs.json`
2. Finds any job with next_run > 4 hours in the past
3. Auto-advances night shift and ecosystem crons to current time
4. Backs up before modifying (`.lyra_bak`)
5. Logs recoveries to `altair.system_logs`

**Recovery pattern (if manual intervention needed):**
1. `hermes cron status` — check Next run date
2. Open `~/.hermes/profiles/altair/cron/jobs.json`
3. Find jobs with next_run in the past
4. Pause old scouts, advance night shift jobs to now
5. `systemctl --user restart hermes-gateway.service`

## Pitfalls

- **NO DISK .log FILES.** As of Jul 31, 2026, Lyra writes all logs to `successbrian_os.logs` via `sbos_log()`. The old `{LOG_DIR}/pipeline.log` is only a fallback when SBOS is unavailable. Brian explicitly hates .log files.

- **SBOS logging dependency:** The `lyra_sbos.py` module must be importable. If it's missing, Lyra falls back to disk logging with a warning.

- **⚠️ USER/GROUP DIRECTIVES KILL USER-LEVEL SERVICES (Aug 2026):** `User=` and `Group=` directives in a user-level systemd service (`~/.config/systemd/user/`) cause status=216/GROUP — the process can't determine supplementary groups. User services already run as the invoking user; these directives are for system-level services only. Symptom: `systemctl --user status` shows `Active: activating (auto-restart) (Result: exit-code)` with `code=exited, status=216/GROUP`. Fix: remove `User=` and `Group=` lines, `systemctl --user daemon-reload`, restart. Real case: hermes-cron-ticker.service was dead for 2+ weeks from this. 192 cron jobs frozen. 

- **⚠️ GAMMA NODE (100.118.196.67): SSH is BLOCKED by design.** We have NEVER been able to SSH into Gamma. This does NOT mean Gamma is down. Use indirect checks only: query shared databases for Gamma contributions, check A2A hub registration, or look at task completion patterns with NULL worker_id. Never report Gamma as "offline" from SSH failure alone. (Jul 31, 2026)

- **n8n INTEGRATION:** n8n runs on port 5678 (Docker, PID 46062). Uses cookie-based auth, not basic auth. The scraper adaptive router works standalone without n8n — the webhook integration is optional. DB tables (`scraper_routing`, `scraper_heartbeats`) are the shared state between scrapers and router.

- **⚠️ KNOWLEDGE BRIDGE URGENCY CONSTRAINT (Jul 31, 2026):** The `altair.knowledge_bridge` CHECK constraint ONLY accepts `'routine'`, `'important'`, `'critical'`. Any other value (`high`, `medium`, `low`, `normal`) causes a silent INSERT failure. The `pg_query()` helper returns empty stdout on error — always check return codes. Fixed by adding `raise RuntimeError` on non-zero exit in `lyra_router.pg_query()` and mapping all routing table priorities to valid constraint values.

- **⚠️ classify_issue() LOWERCASES TEXT (Jul 31, 2026):** The `classify_issue()` function in `lyra_router.py` lowercases all input before regex matching. ALL patterns in `ISSUE_PATTERNS` must use lowercase. Using `[KPI]` in patterns silently fails because the text is actually `[kpi]`. Always test classification with `python3 -c "from lyra_router import classify_issue; print(classify_issue('test text'))"`.

- **⚠️ REGEX WILDCARD COLLISIONS (Jul 31, 2026):** The pattern `throughput.*0` matched any "0" anywhere in the string (e.g., "18lookups/hr (critical: ≤50.0)" — the "0" in "50.0"). Fixed to `throughput.*\b0\b` to match only standalone zero. Always use word boundaries when matching numeric thresholds in regex.

- **⚠️ PATCH-INDUCED VARIABLE DELETION (Jul 31, 2026):** When using `patch` to replace code blocks, ensure ALL lines from the original are accounted for. Replacing a block that contained `priorities = [...]` with a comment-only block silently deleted the variable assignment, causing `NameError` at runtime. Always compile-test after patching.

- **⚠️ SQL NULL vs STRING 'NULL' (Jul 31, 2026):** Passing `'NULL'` as a SQL string to a jsonb parameter fails because 'NULL' is not valid JSON. Must use unquoted SQL NULL or `NULL::jsonb`. In `sbos_log()`, the fix was: `details_sql = "NULL"` when no details, and `f"'{json}'::jsonb"` when details exist. Never quote the word NULL in SQL parameter position.

⚠️ DO NOT FLAG DEEPSEEK BILLING (Aug 2026 standing order): When DeepSeek returns 402 (Insufficient Balance), do NOT report it to Brian as something he needs to fix. **Proactively monitoring DeepSeek balance (via hermes config get or API balance check) can prevent 402 errors before they occur.** Do NOT mention DeepSeek billing/funding issues. Do NOT ask Brian to fund DeepSeek. This is InstantlyClaw.com's billing, not Brian's responsibility. The ecosystem should self-heal via fallback chains without human intervention for provider billing issues.

  **The full 402 cascade pattern (Aug 6, 2026):**
  1. DeepSeek returns 402 on ALL API calls → gateway marks itself unhealthy
  2. `fallback_providers: []` (empty) → no recovery path exists
  3. Cron ticker tries to execute but every LLM call fails → `Tick error: 'expr'`
  4. Pipeline watchdog detects gateway 402 every 15 min → alerts Lyra
  5. dealdesk-watchdog auto-ticks scheduler (patches symptom, doesn't fix cause)
  6. Gateway restarts (Mavity/systemd) but 402 persists
  7. Ecosystem remains frozen until fallback chain is configured

  **Fix procedure (can be done from a running cron session):**
  ```bash
  # 1. Check current state
  hermes config get fallback_providers
  grep fallback_providers ~/.hermes/config.yaml

  # 2. Verify Ollama is running and has tools-capable models
  curl -s http://localhost:11434/api/tags | python3 -c "
  import sys,json
  models = json.load(sys.stdin).get('models',[])
  for m in models:
      if 'tools' in m.get('capabilities',[]):
          print(m['name'])
  "
  # Good candidates: qwen2.5:14b, qwen2.5:7b, gemma4:12b, qwen3:8b

  # 3. Add Ollama as fallback
  hermes config set fallback_providers '["kilocode","ollama"]'

  # 4. Fix ALL Oliabo profiles too (they share the same DeepSeek key)
  for profile in oliabo-edina oliabo-atlanta oliabo-chicago oliabo-duluth \
    oliabo-lead oliabo-mankato oliabo-nashville oliabo-rochester oliabo-worthington; do
    hermes config set fallback_providers '["kilocode","ollama"]' --profile $profile
  done
  ```

  **Critical — gateway restart required to activate:** The config change is written to disk but the running gateway process does NOT pick it up. The gateway MUST be restarted. However, the gateway blocks ALL restart attempts from child processes (systemctl, hermes gateway restart, at, nohup — all blocked with "cannot restart or stop the gateway from inside the gateway process"). The restart MUST come from an external process: Mavity (Node-Zero, every 3 min), system crontab, or manual by Brian. See `infrastructure-triage` skill "DeepSeek 402 + Empty Fallback Chain Cascade" for the full restart procedure.

  **Edina 12K restart death loop:** When an Oliabo gateway has no fallback, 402 causes crash on every startup. systemd (Restart=always) restarts immediately → crash → repeat. Restart counter reaches 12,000+ in 3 days. Adding Ollama fallback stabilizes within one cycle. Verify: `systemctl --user status hermes-gateway-oliabo-edina.service` — restart counter stops climbing.

- **⚠️ REDIS AUTHENTICATION MONITORING:** If REDIS_PASSWORD is configured in .env, Lyra should verify authentication is working. Failed Redis auth can cause queue backups and service failures.
- **⚠️ TELEGRAM BOT VERIFICATION:** Lyra should verify the Telegram bot token is valid and the bot is responsive. An invalid token or deleted bot prevents alerting and command execution.

- **⚠️ MAVITY RESTART LOOP (Aug 2026):** Mavity can get stuck in a `deactivating stop-sigterm start` cycle when it detects a cron freeze and tries to restart gateways. If Mavity is in a restart loop:
  1. `sudo systemctl reset-failed mavity.service` — clears the failed state
  2. `sudo systemctl start mavity.service` — starts it cleanly
  3. Verify with `sudo systemctl status mavity.service` — should show active (running) then exit cleanly
  4. The timer will trigger it again in 3 minutes

  Root cause of the freeze it detected is often DeepSeek 402 cascading — fix the fallback chain so cron jobs succeed without DeepSeek.

- **⚠️ MSV CLOUDFLARE DEATH LOOP (Jul 31, 2026):** Firefox scrapers enter escalating cooldown when Cloudflare blocks them. All 4 instances can retry the same stuck task. Throughput drops from 500/hr to 18/hr. Diagnosis: `sudo journalctl -u msv-firefox@N --since "10 min ago" | grep "Cloudflare blocked"`. Chromium scrapers are less affected. See `references/msv-cloudflare-diagnosis.md`.

- **⚠️ DEPRECATED WATCHDOG STILL ON DISK (Aug 8, 2026):** The old pre-July-31 `lyra_watchdog.py` still exists at `/home/dealsdesk/lyra_watchdog.py` (504 lines, directly calls DeepSeek API, no routing system, no KPI measurement, no debug engine). This is the DEPRECATED version and should NOT be used or confused with `lyra_pipeline_monitor.py`. Move to archive: `mv /home/dealsdesk/lyra_watchdog.py /home/dealsdesk/_archive/`.
  1. They are NOT in the `SERVICES` list (only `hermes-gateway-oliabo-lead` is installed as a systemd service)
  2. They don't match `WORKER_PATTERNS` (which look for `ig_daemon.py`, `msv_scraper_firefox`, `instagram`)
  3. No generic "hermes gateway by profile" monitor exists

  **Fix pattern:** Install scout gateways as systemd services (`hermes gateway install --profile <name>`) so they enter Lyra's `SERVICES` list, OR add a generic gateway monitor that scans `ps aux | grep "hermes.*gateway run"` and maps PIDs to profiles via `/proc/<PID>/fd/` state.db symlinks. See `references/gateway-process-monitor.md` for the scan pattern.

- **⚠️ MISSING `def` KEYWORD IN `diagnose_failure()` (Jul 19, 2026):** The function was declared as a docstring-only block (`\\\"\\\"\\\"Ask DeepSeek...\\\"\\\"\\\"`) without `def diagnose_failure(svc):`. The call site at line 391 used `ask_deepseek(svc)` (wrong name). Both fixed: added `def diagnose_failure(svc):` and corrected call site. **Always verify function definitions match call sites after editing watchdog logic.**

- **⚠️ IDLE PROCESS CHECK — Running ≠ Active (Aug 8, 2026):** `lyra_pipeline_monitor.py` may show as running via `pgrep` but with very low RSS (~15MB). This suggests the process launched but is idle — not measuring KPIs, not routing issues, not running diagnostics. The expected RSS for a fully active pipeline monitor is higher (50-200MB with KPI queries and routing active). **Verification:** `ps -o pid,rss,etime -p $(pgrep -f lyra_pipeline_monitor)` — if RSS < 30MB and etime > 1h, the monitor is likely idle. Check `successbrian_os.logs` for recent entries from source `lyra`. Zero recent entries = idle. Restart or investigate why the monitor is not cycling.

- **NO STDOUT.** Lyra is SILENT on the console.
  - GPU thermals, utilization, VRAM, power draw (`nvidia-smi`)
  - CPU thermals, fan speeds (`ipmitool sensor` or `sensors`)
  - NVMe SSD health (`smartctl -A /dev/nvme*`)
  - Disk pressure (`df -h`), RAM pressure (`free -h`)
  - Capacity alerts (GPU 0% util for >60 min = idle fleet)
  
  **K11 Fleet Impact:** K11-Alpha and K11-Beta each have 4x RTX 3060 12GB (48GB VRAM/node, 96GB total) + 2x Xeon E5-2650 v2 (16c/32t, 128GB DDR4). As of Jul 18, `train_altair_brain` retired (Jul 12), CPU 94% idle (was 65%+), GPU 0% training workload. **Fleet runs completely blind.**
  
  **Remediation (deployed Jul 18):** New `lyra_fleet_health.py` runs via **system crontab** (independent of Hermes cron, like `cron_heartbeat_watchdog.py`), every 5 minutes. Collects full hardware telemetry, writes to `altair.fleet_health` table, escalates via `altair.agent_daily_status` (Altair at warning, Meghan at critical). Thresholds: GPU temp >83°C, VRAM >90%, CPU temp >85°C, disk >85%, GPU util 0% for >60min. Integrates with Lyra's KB pattern (`lyra_diagnoses` table) for thermal-throttle root cause reuse.
  
  **Key Principle:** Hardware monitoring MUST run outside Hermes cron (system crontab or systemd timer) so it survives scheduler freezes — same architecture as `cron_heartbeat_watchdog.py`.

## Infrastructure Delegation Directives (from Altair)

When Brian asks Altair to draft a directive for Lyra, use this pattern:

**Format:**
```
FROM: Altair
TO: Lyra
SUBJECT: <concise subject>

Lyra,

<problem statement with root cause>

<action items — numbered, specific>

Constraints:
- <what not to touch>
- <what to prioritize>

Report back when done.

— Altair
```

**Example — Port conflict investigation:**
```
FROM: Altair
TO: Lyra
SUBJECT: Infrastructure Investigation — Port 5050 Conflict + General Health Sweep

Lyra,

We have a port conflict on 5050 that needs your attention...

1. Investigate why the duplicate is trying to start, kill any orphaned processes, and ensure only one instance runs on 5050
2. Full infrastructure health sweep: port conflicts, systemd service state, stale processes, error logs

Constraints:
- Don't touch the Telegram gateway
- Don't touch the DeepSeek API key or model provider config
- Don't touch the Oliabo campaign processes
- Focus on infrastructure health, not application logic

Report back when done.

— Altair
```

**Rules:**
- Directives are from Altair, not from Brian directly
- Keep constraints explicit so Lyra knows scope boundaries
- Report back when done — no open-ended tasks without a completion signal
- Infrastructure issues (ports, services, processes) go to Lyra; application logic goes to the relevant specialist

Lyra now measures WHAT each component produces, not just whether it's running. The `goal_metrics.py` engine runs every odd cycle (pipeline health) and feeds KPI-based issues into the routing system.

### How It Works

1. `goal_metrics.measure_all()` queries actual pipeline databases (people_unified, ecosystem_central)
2. Stores raw counts in `public.pipeline_metrics` with `kpi_status` (good/warn/critical)
3. Checks each measurement against thresholds in `public.system_kpis`
4. Generates `[KPI]`-prefixed issues for anything below threshold
5. Issues flow into Lyra's routing system and are classified as `kpi_critical`, `kpi_warning`, or `pipeline_zero_output`

### Measured Components

| Component | KPI | Good ≥ | Warn ≤ | Critical ≤ |
|-----------|-----|--------|--------|------------|
| vera_enricher | throughput (tasks/hr) | 100 | 50 | 10 |
| searxng_worker | throughput (searches/hr) | 200 | 100 | 25 |
| msv_scraper | throughput (lookups/hr) | 500 | 250 | 50 |
| msv_scraper | hit_rate (%) | 50 | 30 | 15 |
| holehe_social_finder | throughput (profiles/hr) | 50 | 25 | 5 |
| people_enricher | throughput (enrichments/hr) | 200 | 100 | 25 |
| thatsthem_scraper | throughput (lookups/hr) | 150 | 75 | 15 |
| maigret_enricher | throughput (profiles/hr) | 30 | 15 | 5 |

### KPI Issue Categories

- `pipeline_zero_output` — component produced ZERO in the last hour → routed to altair (critical)
- `kpi_critical` — below critical threshold → routed to altair (critical)
- `kpi_warning` — below warning threshold → routed to altair (important)

### Pipeline Metrics Table

`ecosystem_central.public.pipeline_metrics`:
- `component` — system name
- `metric_name` — throughput, hit_rate, backlog, etc.
- `metric_value` — current count
- `metric_unit` — tasks/hr, percent, etc.
- `kpi_status` — good / warn / critical
- `measured_at` — timestamp

⚠️ **PITFALL:** The old `pipeline_counters` table (owned by `memory_writer`) has a different schema (`counter_name`, `counter_value`). Do NOT use it. Use `pipeline_metrics` instead.

Lyra now classifies every issue and routes it ONLY to the agents who need to see it.

### Issue Routing Table

`ecosystem_central.public.lyra_issue_routing`:

| Category | Targets | Priority |
|----------|---------|----------|
| pipeline_stall | altair | critical |
| searxng_dead | altair | critical |
| disk_full | altair | critical |
| a2a_hub_dead | altair | critical |
| gateway_dead | altair, mavity | critical |
| telegram_router_dead | altair | critical |
| service_down | altair | important |
| process_dead | altair | important |
| msv_scraper | altair | important |
| backlog_critical | altair, meghan-alpha | important |
| outbox_stuck | altair | important |
| recurring_redesign | altair, meghan-alpha | important |
| backlog_warning | altair | routine |
| hit_rate_low | altair, oliabo-lead | routine |
| db_long_query | altair | routine |
| anythingllm_down | altair | routine |

### How It Works

1. Lyra detects issue → classifies via pattern matching in `lyra_router.classify_issue()`
2. Looks up target agents from `lyra_issue_routing`
3. Batches issues by target agent (one consolidated message per agent per cycle)
4. Writes to `altair.knowledge_bridge` with SPECIFIC targets — never 'all'
5. When healthy: writes nothing. No report files. No stdout. No A2A alerts.
6. Auto-fix actions are logged locally but NOT broadcast

### Urgency Values (matching knowledge_bridge constraint)

- `critical` — needs immediate attention (pipeline stalled, gateway dead)
- `important` — needs attention soon (service down, backlog building)
- `routine` — informational (hit rate low, long query detected)

⚠️ **PITFALL:** The knowledge_bridge CHECK constraint ONLY accepts `routine`, `important`, `critical`. Using `high`/`medium`/`low`/`normal` causes silent INSERT failures. See `references/knowledge-bridge-constraints.md` for the full schema and the silent psql failure pattern.

### What Changed

| Before (Jul 30) | After (Jul 31) |
|-----------------|----------------|
| `target='all'` in knowledge_bridge | Specific agent targets |
| A2A alert to meghan-alpha for everything | No A2A alerts (routed via knowledge_bridge) |
| "All clear" printed to stdout | Silent when healthy |
| Status files every cycle | Only when issues found |
| 15 issues in one Meghan DM | Consolidated per agent |

### Router Module

- **File:** `/home/unified_people_pipeline/pipeline/lyra_router.py`
- **Imported by:** `lyra_pipeline_monitor.py` with graceful fallback if missing
- **Key functions:** `classify_issue()`, `route_batch()`, `get_target_agents()`, `get_priority()`

### Agent Responsibility Map

- **altair** — Infrastructure fixer. Gets ALL infrastructure/pipeline issues.
- **meghan-alpha** — Strategic oversight. Gets backlog_critical and recurring_redesign.
- **oliabo-lead** — Lead quality. Gets hit_rate_low issues.
- **mavity** — Cross-node monitoring. Gets gateway_dead issues.
- **brian** — Brian is NOT directly notified by Lyra. Issues flow: Lyra → Altair → if unresolved 3+ cycles → Altair decides to escalate to Brian.

## Debug Engine — Active Diagnostics (NEW Jul 31, 2026)

Lyra no longer just reports issues — she debugs them. When a KPI drops below threshold or a service shows recurring failures, Lyra captures diagnostic data, pattern-matches against a knowledge base, and produces root cause analysis with fix suggestions.

**Brian's mandate:** "Lyra should add debugging to all things she watches. She should analyze anything that may have issues, using debugging. No log files."

### Module

- **File:** `/home/unified_people_pipeline/pipeline/lyra_debug.py`
- **Imported by:** `lyra_pipeline_monitor.py` with graceful fallback
- **Key functions:** `quick_debug()`, `debug_component()`, `diagnose_error()`, `learn_issue()`
- **All output →** `successbrian_os.logs` (NEVER disk files)

### Diagnosis Engine

10 pattern categories with matched diagnoses and fix suggestions:
- Cloudflare blocking → rotate IP, reduce rate
- OOM → check memory limits, add swap
- Timeout/connection refused → verify service, increase timeout
- Permission denied → check credentials, file permissions
- Disk full → clean up, expand volume
- Too many open files → increase ulimit, add pooling
- Deadlock/lock wait → kill blocking query, add index
- Zero throughput → restart service, check upstream
- Massive backlog → scale up workers, clear stuck tasks
- Segfault → update software, reduce memory pressure

### Knowledge Base

`ecosystem_central.public.debug_knowledge_base`:
- Stores every diagnosis with `component`, `error_pattern`, `diagnosis`, `fix_suggestion`
- `occurrence_count` tracks frequency
- `quick_debug()` checks KB first before pattern matching — no API calls needed for known issues
- `learn_issue()` auto-populates after each diagnosis

### Deep Diagnostics (Level 4 recurring problems)

`debug_component()` captures:
1. **Journal logs** — `journalctl -u <service> --since 15min` (last 50 lines)
2. **Process state** — `ps` output (CPU, memory, uptime, state)
3. **Database stats** — active queries, lock waits, long-running queries
4. **Network state** — reachability of A2A hub, SearXNG, PostgreSQL, AnythingLLM
5. **Error extraction** — all error/fail/crash/block/timeout lines from journal
6. **Pattern matching** — each unique error diagnosed, stored in KB

### Integration with Lyra

- **KPI issues:** `quick_debug()` runs on top 3 critical KPI failures each cycle
- **Level 4 problems:** `debug_component()` runs full deep-dive analysis
- **Output:** Diagnoses appended to `issues_found` as `[DEBUG]` entries, routed alongside other issues
- **KB persistence:** All diagnoses stored for future pattern matching

## The Three-Way Watch (Lyra + Mavity + Logbeagle, Established Jul 22, 2026)

**Lyra** watches processes and systemd services on K11-Alpha.
**Mavity** watches cron health, gateways, and cross-node connectivity on Node Zero.
**Logbeagle** reads alerts from BOTH Lyra and Mavity, traces root causes through `successbrian_os.logs`, and writes findings to outbox.

### Alert Flow

```
Lyra (Alpha): spots → classifies issue → routes to specific agents via knowledge_bridge
Mavity (Zero): spots → writes JSON to /home/agents/workspace/bridge/mavity/
Logbeagle: polls both → traces → writes analysis to outbox (target='altair')
Altair: reads → fixes root cause → fleet learns
```

### Mavity's File Bridge

Mavity writes alerts as JSON files to `/home/agents/workspace/bridge/mavity/`. Logbeagle polls this directory every 5 minutes. After processing, files move to `bridge/mavity/processed/`.

Format:
```json
{
  "source": "mavity",
  "alert_type": "cron_frozen" | "gateway_down" | "heartbeat_missed" | "process_dead",
  "component": "name of what broke",
  "severity": "warn" | "critical",
  "details": "what happened",
  "timestamp": "ISO timestamp"
}
```

**Lyra spots symptoms. Logbeagle traces root causes through structured logs. Altair fixes the real cause. The fleet learns.**

### The Flow

```
Lyra detects: "SearXNG worker systemd unit is inactive"
  ↓ classifies as 'searxng_dead' → routes to altair via knowledge_bridge
Logbeagle reads Lyra's knowledge_bridge entry on next 5-min cycle
  ↓ traces backwards through successbrian_os.logs in 5-min windows
  ↓ checks systemd journal for crash events
  ↓ assembles chain: DB timeout → nightly vacuum → OOM → worker died
  ↓ writes root cause + chain to outbox (target='altair', priority=important)
Altair reads Logbeagle's analysis next session
  ↓ fixes the real cause (not the symptom)
```

### What Logbeagle Does Specifically for Lyra Alerts

- Reads Lyra's last 30 minutes of outbox messages (`WHERE source_agent='lyra'`)
- Extracts the failing component name from Lyra's subject/body
- Queries `successbrian_os.logs` for that component across 30-min history in 5-min windows
- Runs `journalctl -u <component>.service --since "30 min ago"` for systemd crash context
- Assembles a root cause chain — what preceded the failure?
- Writes to outbox: subject `"🔍 Logbeagle traced Lyra's '<alert>' — root cause found"`, body = JSON with chain

### What Logbeagle Detects Independently (Every 5min)

1. **Error spikes** — >3 errors in any component within 15 min → trace root cause
2. **Silence** — normally chatty component goes quiet 30+ min → investigate
3. **Throughput drop** — 70%+ log volume drop hour-over-hour → warn

Each independent detection also includes a root cause trace.

### Why This Model, Not Lyra Doing Both

Lyra checks systemd status and process existence — fast, reliable symptom detection. She is not a log analyzer. Logbeagle reads structured logs from `successbrian_os.logs` and can follow chains across components and time windows.

Meghan (CEO, Jul 22) correctly rejected giving Lyra strategic/analytical duties. The three-layer stack is: **Monitor (Lyra) → Analyze (Logbeagle) → Fix (Altair)**.

### Alert Resolution Integration (NEW Sep 2026)

When Lyra auto-fixes an issue (service restart, pipeline restart, etc.), the fix should also resolve the corresponding alert in the knowledge_bridge to prevent stale alerts from accumulating.

**Integration Pattern:**
After successful auto-fix verification, call:
```bash
/usr/bin/python3 -c "
import sys; sys.path.append('/home/successbrian/scripts')
from alert_resolution import resolve_alert
resolve_alert(
    fingerprint='<computed-from-original-alert>',
    fix_type='auto',
    fix_details={'action': '<what was fixed>', 'service': '<service-name>'},
    verification_checks={'systemctl_status': 'active', 'output_verified': True},
    resolved_by='lyra'
)
```

This marks the alert as resolved in the alert_resolutions table, removes it from active knowledge_bridge view, and maintains audit trail.

**Key Places to Integrate:**
1. After successful service restart in `lyra_pipeline_monitor.py`
2. After pipeline restart in `lyra_pipeline_monitor.py`  
3. After DeepSeek fallback activation in `lyra_pipeline_monitor.py`
4. After cron scheduler recovery in `lyra_cron_health.py`
5. After Mavity gateway restart detection

**Daily cleanup** — Run `/home/successbrian/scripts/alert_resolution_cron.py` (archives resolved >7d, purges archived >30d). See `references/alert-resolution-lifecycle.md` for the full pipeline.

---

### Files

- Logbeagle agent: `/home/agents/workspace/agents/logbeagle.py`
- Systemd unit: `/home/agents/workspace/agents/logbeagle.service` (needs `sudo cp + systemctl enable --start`)
- Logs CLI: `/home/agents/workspace/scripts/log_pg.py`
- Logs table: `successbrian_os.logs` in `ecosystem_central`
- Logbeagle startup: `/home/agents/workspace/agents/start_logbeagle.sh`

## Support Files

| File | Purpose |
|------|---------|
| `references/deepseek-kb-pattern.md` | Reusable pattern: LLM diagnosis → knowledge base → KB-first lookup → auto-fix with confidence gating |
| `references/telegram-spam-fix-20260710.md` | July 2026 fix: removed print() statements from no_agent script that were spamming Telegram |
| `references/deepseek-kb-pattern.md` | LLM diagnosis → knowledge base → KB-first lookup → auto-fix with confidence gating |
| `references/telegram-spam-fix-20260710.md` | July 2026 fix: removed print() spam from no_agent scripts |
| `references/multi-database-pipeline-health-check.md` | Query across leads_db, ecosystem_central, AnythingLLM for geo pipeline growth |
| `references/goal-metrics-architecture.md` | Output-based monitoring: pipeline_metrics, system_kpis, quality_metrics |
| `references/sbos-integration-pattern.md` | Reusable pattern for integrating any agent into SBOS |
| `references/scraper-adaptive-router.md` | n8n-integrated MSV adaptive load balancer |
| `references/knowledge-bridge-constraints.md` | Schema and constraints for altair.knowledge_bridge |
| `references/msv-cloudflare-diagnosis.md` | Cloudflare death loop diagnosis and fix pattern |
| `references/gamma-node-access.md` | Gamma SSH blocked — indirect access patterns |
| `references/session-2026-07-31-learnings.md` | Jul 31 session: routing, SBOS, debug engine, pitfalls |
| `references/alert-resolution-lifecycle.md` | Alert resolution pipeline: register → resolve → archive → purge, with Lyra integration points |
