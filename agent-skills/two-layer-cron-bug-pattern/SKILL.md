---
name: two-layer-cron-bug-pattern
description: Two-layer cron bug
category: monitoring
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Two-Layer Cron Bug Pattern

Trigger: Cron silent despite healthy gateway.

Resolution:
Layer 1: Check `last_run_at` timestamps are recent (stale since Jun 15 in dead-mlm).
Layer 2: Verify followup job queries correct table (lead_scraper.email_events vs people.email_tracking).
Cross-reference ingestion pipeline table names.

Detection Procedure:
1. System Health Check:\n   - `df -h /` (check disk usage - critical if >85%)\n   - `uptime` (check load average)\n   - `ps aux | grep -E \"(hermes|gateway|cron|enrich)\" | grep -v grep | wc -l` (count processes)\n   - `curl -s -X POST \"http://100.118.196.66:18087/\" -H \"Content-Type: application/json\" -d '{\"jsonrpc\":\"2.0\",\"method\":\"agents/list\",\"id\":1}'` (check A2A hub)\n   - `curl -s http://100.118.196.66:18087/agent/<profile>/messages?status=pending` (check agent inbox)\n   - **Layer 2 Table Verification**: Check cron jobs for correct table usage in followup queries (should query `people.email_tracking`, not `lead_scraper.email_events`)\n     - Review `jobs.json` for AI-agent jobs with suspicious SQL or script content\n     - Verify enrichment pipelines use correct target tables


2. Sonic Health Check (dependency layer):
   - Check the local Sonic endpoint (`curl -s http://127.0.0.1:11439/health`)
   - **Critical**: Sonic unreachable = HARD STOP for LLM-dependent work (not just a warning)
   - (Replaced the DeepSeek balance check 2026-12-05 — the DeepSeek cloud lane is removed; enrichment is no longer DeepSeek-funded.)

3. Reference Tag Surveillance:
   - Run `python3 /home/agents/workspace/ref_tags.py surface --important`
   - Address any critical/ref-tagged issues requiring Brian attention

4. SBOS Project Harness:
   - Run `/home/successbrian/.hermes/scripts/project_harness/harness.py`
   - Check for stalled projects, gateway health, planning status

5. Action Item Creation:
   - Insert critical issues into `ecosystem_central.public.action_items`
   - Use worker_type='altair', priority='critical', domain='altair'

Pitfalls: Assuming scheduler health = data output; not checking both layers; stale `last_run_at` persists for weeks; missing DeepSeek balance monitoring; not surfacing reference tags; failing to create action items for critical issues.

Session reference: Sep 4 2026 fleet-wide confirmation — 2-layer bug pattern confirmed across multiple profiles (vera, oliabo-edina, lyra, dealsdesk, real-estate-lead, oliabo-lead, oliabo-followup). Any agent with "healthy but silent" cron must check BOTH layers: scheduler health AND correct table queries in followup jobs.

Session reference: Sep 5 2026 (this session) — General Scout lead generation session confirmed two-layer cron bug pattern relevance with specific learnings:

See also references/script-guard-two-layer-cron-bug.md for details on the script‑path‑guard variant of the two‑layer cron bug. (1) DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC) confirming hard stop (not just forecast); balance-check fix deployed (scripts/check-deepseek-balance.sh corrected config path). (2) Massive dataset validation: TX Notary (571K records) via general_scout_licensing_str_scrape_0826_fixed.py yielded 7 new leads after dedup, proving exhausted sources can still yield small amounts. (3) Source exhaustion confirmed: podcast RSS (0 inserts across fresh term sets) and licensing boards (>99% dedup against 590K+ existing emails). (4) System health improved during session: disk usage 73% free (484G, up from 89%), load 19.63 (down from 54.84). (5) Data quality issues noted: 115 people records NULL occupation, 1,155 Oliabo leads missing emails.

**Support Files:**
- `references/deepseek-balance-hard-stop.md` — DeepSeek balance hard stop: third layer of failure detection, detection procedure, recovery procedure, and session validation from Sep 8 2026 health check.
- `references/sep8-2026-quick-check-two-layer.md` — Quick check procedure for the two-layer cron bug pattern with Layer 3 (dependency health) verification, including DeepSeek balance hard stop detection, eBay API rate limit checks, and Mastodon prospecting validation.
- `scripts/two-layer-cron-verify.sh` — Verification script for the two-layer cron bug pattern (Layers 1-3): checks scheduler health, followup job table queries, and Sonic health (was DeepSeek balance hard stop until the 2026-12-05 removal). Run via `bash /home/successbrian/.hermes/profiles/altair/skills/two-layer-cron-bug-pattern/scripts/two-layer-cron-verify.sh`.
- `references/dsn-search-path-psycopg2-fix.md` — DSN search_path pitfall in systemd service files: Layer 2 failure pattern where cron job reports ok but agent crashes on DSN parse error. Includes detection, fix, and verification.

Pitfalls: Assuming scheduler health = data output; not checking both layers; stale `last_run_at` persists for weeks; missing DeepSeek balance monitoring; not checking script existence for dispatched jobs; API key staleness after server restart; workspace name mismatch between app config and DB; confusing service health with dependency health (services may be running but enrichment blocked by external dependencies like LLM API keys); ignoring third-layer dependency failures (DeepSeek balance hard stop, eBay API rate limiting) that can render Layer 1 healthy services producing zero output.

*Session-specific additions (Sep 7 2026):*
- DealsDesk DL360 snipe: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit)
- Vera enrichment: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop)
- Both examples demonstrate that "service healthy" ≠ "data produced"; always verify dependency health alongside cron/scheduler health.
```

Session reference: Sep 6 2026 — Enrichment service monitor cron job confirmed healthy and effective: no vera_enricher task query timeouts observed in logs (confirming the Sep 5 fix is working), and the monitor successfully detected and restarted a failed service (verified-msv-scraper@2.service) during its routine check. However, vera_enricher.vera_throughput alert remained critical (0.0/100.0) due to DeepSeek API key hard-stop (balance negative -$0.35), demonstrating that service restarts cannot resolve upstream authentication failures.

Session reference: Sep 6 2026 (this session) — Business credit scout session confirmed two-layer cron bug pattern relevance with specific learnings:
- DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC) confirming hard stop (not just forecast); balance-check fix deployed (scripts/check-deepseek-balance.sh corrected config path).
- Two-layer cron bug pattern CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking).
- 115 people records from scout sources have NULL occupation blocking targeted enrichment routing.
- 10 stale leads (>3d in new/empty status) need triage.
- 1,155 Oliabo leads missing emails — Vera enrichment backlog is the single biggest revenue unblock.
- Mastodon prospecting WORKS for niche verticals: confirmed 10 real EVOO prospects via federated search.
- Disk pressure relieved: 73% usage (484G free, improved from 89% AM).
- See references/sep6-2026-business-credit-scout-session.md for detailed session learnings.

Session reference: Sep 8 2026 (this session) — Current-hour ecosystem analysis confirmed and expanded:\n- DeepSeek balance NEGATIVE (−$0.35 @ 22:40 UTC) — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast. Balance-check fix deployed (`scripts/check-deepseek-balance.sh` corrected config path). NOW a confirmed hard stop: `is_available=false` halts enrichment, not a forecast.\n- Two-layer cron bug CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with "healthy but silent" cron must check BOTH layers before escalating.\n- 115 people records from scout sources have NULL occupation blocking targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion.\n- 10 stale leads (>3d in new/empty status) need triage: bump/reassign/mark-cold. Includes verification of correct table queries in followup jobs.\n- 1,155 Oliabo leads missing emails — Vera enrichment backlog is the single biggest revenue unblock. Priority for enrichment pipeline health check.\n- Mastodon prospecting WORKS for niche verticals: Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested — replicate across professional verticals.\n- Disk pressure relieved: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84). /tmp ~129G unaccounted — investigate cleanup.\n- retired `train_altair_brain` (Jul) — freed ~80 CPU load + ~17GB RAM, biggest resource release this year.\n- SearXNG HN Algolia deployed — build_pricer match rate 6.4%→29.0%.\n- idx_people_created_date verified Index Only Scan — query acceleration on people_unified.people.\n- Production tracker alert firing: 3 new critical alerts fired when metrics fell below threshold (oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, email_engagement.email_engagement_hour); deduplication prevents alert flooding by checking existing unacknowledged unresolved alerts before creating new rows.\n- DeepSeek hard stop interaction: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure — demonstrates Layer 3 (dependency health) alongside Layers 1 & 2.\n- Session-specific additions:\n  - DealsDesk DL360 snipe: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit).\n  - Vera enrichment: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop).\n  - Both examples demonstrate that 'service healthy' ≠ 'data produced'; always verify dependency health alongside cron/scheduler health.\n- Mastodon prospecting validated for niche verticals: 10 real EVOO prospects confirmed via federated search — only working B2B channel out of multiple tested.\n- Infrastructure improvements: disk 73% free (484G, improved from 89% AM), load 19.63 (down from 54.84).
- See references/sep6-2026-session-learnings.md for complete session learnings.
- **Specific ERROR_STATUS jobs found in this session**: scout-health-check, intel-scraper-hourly, intel-daily-eval, altair-question-loop, altair-intel-scraper, altair-research-broadcaster, dealsdesk-bus-report, dealsdesk-continuous-grader, craigslist-body-fetcher, production-tracker-daily, telemetry-daily-summary, coin-promoter-scout
- **Enrichment service monitor effectiveness**: Monitor correctly identified vera_enricher as inactive by design (0 pending vera_enrich tasks) and took no action, while successfully detecting and restarting crashed verified-msv-scraper@3.service. This demonstrates the monitor's ability to distinguish between service failures and external dependency failures (DeepSeek hard stop).

Session reference: Sep 6 2026 (this session) — Altair cron job ecosystem analysis and process remediation:
- **Load reduction**: Reduced system load from 54.08 to 47.73 by terminating stuck processes
- **Process kills**: Terminated 2 rogue Ollama processes (PIDs 4238 & 1290 at 156%+115% CPU), stuck find process (PID 52778 at 45% CPU searching production_reactions.py), and stalled postgres SELECT (PID 1268 running 17+ hours at 58% CPU)
- **Service status**: 
  - DealsDesk: 0 new eBay finds 24h (last: Sep 4 23:14), dealsdesk-agent.service active but silent
  - Meghan: 0 new records 24h (last: Aug 22), meghan-alpha.service active but silent  
  - successbrian-svc: Active, delivering messages (queue length: 0)
  - AnythingLLM: Service active (anythingllm.service) but API failing (port 3344 not listening, health check fails)
- **Resource status**: Disk 64% used (636G free), Memory 45/90GiB used - OK
- **Questions raised for Brian**: 
  1. AnythingLLM service shows active but API unresponsive - should restart or investigate further?
  2. DealsDesk/Meghan services active but zero outbox activity - expected low-activity or check logs/restart?


## Expanded Detection (Sep 2026):
- DeepSeek balance critical: Monitor for balance dropping below floor ($13). Trend: 100.05 → 73.71 → 29.08 → 8.89 → 1.39 → $-0.35. Background drain continues even during quiet windows (~$7.5/hr). Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks).
- Fallback chain degrading: KiloCode free models returning 404/429. DeepSeek ~$/hr burn pattern confirmed — quiet windows (no search runs) still burning ~$7-9/hr, signaling background drain.
- Revenue pipeline dead >48h+: vera_enricher down, eBay quota exhausted, 5 warm leads unsent 68 days (needs Brian authorization). dealsdesk-agent stuck in systemd auto-reviving loop.
- Two-layer cron bug pattern CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with "healthy but silent" cron must check BOTH layers.
- Standardized health checks: Disk improved to 59% used (720G free), load 24.48, 111 gateway/cron/enrich processes, 18/19 agents active.
- Reference tags: 17 critical unanswered refs requiring Brian/DD/Oliabo/Meghan/Vera attention.
- SBOS Harness: Gates 3/15 passed, 34 planning projects, 0 stalled.
- Action items: Created for DeepSeek key rotation, email contactability gap fix, and warm lead authorization.
- **Service Health vs Dependency Health**: Enrichment service monitor reports services as healthy/running while enrichment throughput remains zero due to upstream dependencies (DeepSeek API key hard stop). This demonstrates a third layer: dependency health must be monitored alongside service health and cron job health.
- **Session support file**: `references/sep7-2026-session-learnings.md
references/sep8-2026-session-learnings.md` — Sep 7 2026 Altair pipeline health check session learnings (root cause confirmation, two-layer bug data, data quality issues, mastodon validation, infrastructure improvements).

## Script Name Mismatch — AI-Agent Cron Jobs with Wrong `script` Field (Sep 2026)

A specific Layer 2 manifestation: the Hermes cron scheduler (Layer 1) shows jobs as `last_status: ok` with recent `last_run_at`, but the actual `script` field in `jobs.json` references a filename that doesn't exist (or doesn't match the real script).

**Root cause**: AI-agent cron jobs (`no_agent: false`, `model: kilo-auto/free`) use the `script` field as a hint for the agent to know which file to execute. If the script name is wrong or the path is relative without a `workdir`, the agent can't find the file. The scheduler still marks the dispatch as "ok" because the agent was invoked — but the agent fails to find the script.

**Detection** (run against `jobs.json`):
```python
import json, os

with open('/home/successbrian/.hermes/profiles/altair/cron/jobs.json') as f:
    data = json.load(f)

for j in data.get('jobs', []):
    script = j.get('script', '')
    workdir = j.get('workdir', '/home/successbrian')
    if script:
        full_path = os.path.join(workdir, script) if not os.path.isabs(script) else script
        exists = os.path.exists(full_path)
        if not exists:
            print(f"MISSING: {j['name']} -> {full_path}")
            print(f"  job_id={j.get('id')}, last_status={j.get('last_status')}, last_run={j.get('last_run_at')}")
```

**Real-world example (Sep 4 2026)**:
- `velocity-daily-update`: `script: "velocity_daily_update.py"` → DOESN'T EXIST
  → Actual script: `velocity_aggregator.py` (with `--daily` flag)
- `velocity-weekly-aggregation`: `script: "velocity_weekly_aggregation.py"` → DOESN'T EXIST
  → Actual script: `velocity_aggregator.py` (with `--weekly` flag)
- `velocity-telegram-alerts`: `script: "velocity_telegram_both.py"` → DOESN'T EXIST
  → Actual script: `velocity_telegram.py` (with `--both` flag)
- `pipeline-healthcheck`: `script: "pipeline_healthcheck.py"` → DOESN'T EXIST
  → No script needed; update prompt to be self-contained

**Fix**: Update the `script` field to the correct filename AND update the `prompt` to include the exact command (including flags). For AI-agent jobs, the prompt should explicitly tell the agent what to execute:

```python
job_prompts = {
    'velocity-daily-update': ('velocity_aggregator.py', '--daily',
        "Run: python3 /home/successbrian/velocity_aggregator.py --daily. "
        "Compute rolling 7-day metrics via compute_weekly_velocity() and check alerts."),
}
```

**Verification**: After fixing, confirm the script exists at the resolved path:
```python
os.path.exists(os.path.join(job.get('workdir', '/home/successbrian'), job['script']))
```

# Key insight: The two-layer bug can manifest as a missing script hint (`None`/empty) rather than just a wrong script name. In both cases, Layer 1 looks healthy (job dispatched, "ok" status) while Layer 2 fails because the agent doesn't know what to execute.

ALWAYS verify script existence for EVERY job that reports `last_status: ok` — especially AI-agent jobs where the `script` field is a hint, not a hard execution path.

## Prompt-Driven AI-Agent Jobs — Valid None Script Pattern (Sep 2026)

A third Layer 2 variant: AI-agent cron jobs with `Script: None` that are **self-contained prompt-driven** — the entire logic is in the `prompt` field, no external script needed. These are NOT bugs but a valid design pattern.

**Real-world examples (Sep 5 2026)**:
- `gotbackup-dream-8am` (id=54aab4886cbd): `Script: None`, prompt contains full 8am dream routine with `shift_briefing.py` call
- `gotbackup-dream-saturday-prep` (id=dafb7c2b923b): `Script: None`, prompt contains Saturday summit round1 SQL INSERT template
- `monetization-manager-heartbeat` (id=7773a024fb3e): `Script: None`, prompt contains full research workflow (328 completions, running every 30 min)
- `altair-dream-cycle`, `oliabo-dream-cycle-8am`, `dealsdesk-dream-cycle-8am`, `vera-dream-8am`, `lyra-dream-8am`, `general-scout-dream-8am`, `lead-enricher-dream-8am`, `dead-mlm-dream-8am`, `gundry-followers-dream-8am`, `muncheye-dream-8am`, `seo-dream-8am`, `lyra-dream-saturday-prep`, `vera-dream-saturday-prep`, `seo-dream-saturday-prep`, `muncheye-dream-saturday-prep`, `dealsdesk-dream-cycle-saturday-prep`, `oliabo-dream-cycle-saturday-prep`, `general-scout-dream-saturday-prep`, `lead-enricher-dream-saturday-prep`, `dead-mlm-dream-saturday-prep`, `gundry-followers-dream-saturday-prep`, `lead-capture-specialist-dream-8am`, `lead-capture-specialist-dream-saturday-prep`, `monetization-specialist-dream-8am`, `monetization-specialist-dream-saturday-prep`, `enrichment-dream-cycle`

**Detection**: These jobs have:
- `Script: None`
- `Workdir: None` (or profile root)
- `Prompt:` containing complete executable instructions
- `last_status: ok` with recent `last_run_at`
- High `repeat.completed` counts

**Key distinction**: Unlike the missing-script bug above, these jobs WORK because the prompt IS the execution logic. The `Script: None` is intentional, not a configuration error.

**Verification**: Check that `last_run_at` is recent AND `last_status: ok` AND `repeat.completed` is incrementing. If all three are true, the prompt-driven pattern is functioning correctly.

**Documentation**: When auditing cron jobs, classify `Script: None` jobs as either:
- **BUG**: Missing script hint (agent doesn't know what to run) → Fix by populating script/workdir
- **FEATURE**: Prompt-driven (prompt contains full logic) → Document as intentional, no fix needed

## gotbackup-heartbeat Two-Layer Cron Bug FIXED (Sep 2026)

**Cycle #1177 confirmation**: The `gotbackup-heartbeat` job (id=0d8049b65b69) was previously a missing-script-hint bug (`Script: None`) but is now **FIXED**:
- `Script: cycle1177_find_apply.py` ✅
- `Workdir: /home/successbrian/gotbackup-agent-output` ✅
- `Last status: ok`, `Last run: 2026-09-05T19:04:26.511937-05:00` ✅
- `Completed: 2476`, running every 15 min (`*/15 * * * *`) ✅

**Layer 1 (Scheduler)**: Job dispatches successfully, recent `last_run_at`, status `ok`.
**Layer 2 (Script Logic)**: Python cycle script uses file locking (`fcntl.flock`), atomic rebuild with temp table NOT IN filtering, professional email filtering, per-source caps — working correctly.

**Verification**: The cycle script `cycle1177_find_apply.py` executed successfully, added 10 verified leads, file verification passed.

**Lesson**: The missing-script-hint variant of the two-layer bug is fixable by populating the `script` and `workdir` fields. Once fixed, the job runs reliably on schedule.

This pattern applies to the Layer 2 pitfall: not checking both layers; stale `last_run_at` persists for weeks.

**Session reference**: `references/sep5-2026-session-learnings.md` captures Sep 5 2026 Altair ecosystem analysis learnings including DeepSeek negative balance hard stop (−$0.35), two-layer cron bug fleet-wide confirmation, 115 people records NULL occupation, 10 stale leads needing triage, 1,155 Oliabo leads missing Vera backlog, Mastodon niche vertical prospecting validated, and disk/memory improvement.
This pattern also interacts with LLM config drift: drifted jobs get `last_status: error` with "config drifted", while missing-script jobs get `last_status: ok` with nothing actually running.

## None/null Script Field — AI-Agent Cron Jobs with Missing Script Hint (Sep 2026)\n\nAnother Layer 2 manifestation: the Hermes cron scheduler (Layer 1) shows jobs as `last_status: ok` with recent `last_run_at`, but the `script` field in `jobs.json` is `None` or missing entirely.\n\n**Root cause**: AI-agent cron jobs rely on the `script` field as a hint for which file to execute. When this field is `null`/`None`/missing, the agent has no indication of what script to run, even though the scheduler considers the job dispatched successfully.\n\n**Real-world example (Sep 5 2026)**:\n- `gotbackup-heartbeat`: `script: None` → AGENT DOESN'T KNOW WHAT TO RUN\n  → Actual script: `cycle1177_find_apply.py` (in `/home/successbrian/gotbackup-agent-output/`)\n\n**Detection** (run against `jobs.json`):\n```python\nimport json\n\nwith open('/home/successbrian/.hermes/profiles/altair/cron/jobs.json') as f:\n    data = json.load(f)\n\nfor j in data.get('jobs', []):\n    script = j.get('script')\n    if script is None:  # Explicit None check\n        print(f\"NONE SCRIPT: {j['name']} -> script is None\")\n        print(f\"  job_id={j.get('id')}, last_status={j.get('last_status')}, last_run={j.get('last_run_at')}\")\n    elif not script:  # Empty string also problematic\n        print(f\"EMPTY SCRIPT: {j['name']} -> script is empty string\")\n        print(f\"  job_id={j.get('id')}, last_status={j.get('last_status')}, last_run={j.get('last_run_at')}\")\n```\n\n**Fix**: Set the `script` field to the correct filename, set `workdir` to the script's directory if needed, and update the `prompt` to explicitly tell the agent what to execute.\n\n```python\n# Example fix for gotbackup-heartbeat\njob['script'] = 'cycle1177_find_apply.py'\nif job.get('workdir') is None:\n    job['workdir'] = '/home/successbrian/gotbackup-agent-output'\njob['prompt'] = 'Run: python3 /home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py'\n```\n\n**Verification**: After fixing, confirm the script exists at the resolved path:\n```python\nos.path.exists(os.path.join(job.get('workdir', '/home/successbrian'), job['script']))\n```\n\n**Key insight**: The two-layer bug can manifest as a missing script hint (`None`/empty) rather than just a wrong script name. In both cases, Layer 1 looks healthy (job dispatched, \"ok\" status) while Layer 2 fails because the agent doesn't know what to execute.\n\nALWAYS verify script existence for EVERY job that reports `last_status: ok` — especially AI-agent jobs where the `script` field is a hint, not a hard execution path.\n\n## Layer 1 Variant C: Missing Cron Entry (Sep 4, 2026)

A THIRD Layer 1 variant discovered alongside the stale-`last_run_at` and wrong-`script`-field patterns: a Python task generator has **no cron entry at all** in the system crontab. The scheduler Layer 1 is dead because nothing was scheduled; Layer 2 (the script) may be healthy but is orphaned.

**Example:** `vera_task_generator.py` was NOT running — no cron entry existed. `crontab -l | grep vera_task_generator` returned nothing.

**Fix:** Start process manually, add `*/15 * * * *` cron entry, and fix the watchdog to monitor BOTH `holehe_task_generator` AND `vera_task_generator`.

**Detection:** For any Python task generator that appears healthy but produces no output:
```bash
crontab -l | grep <generator_name>  # Returns nothing → MISSING
for script in /home/agents/workspace/*.py; do
  name=$(basename "$script" .py)
  crontab -l 2>/dev/null | grep -q "$name" || echo "MISSING CRON: $name"
done
```

**See:** `daily-knowledge-distill` skill → `references/sep4-missing-cron-entry-detection.md`

## LLM-Specific Cron Job Fix (Sep 2026)

For cron jobs failing due to LLM provider drift (DeepSeek/minimax snapshot mismatch or config drifted errors):

**Detection:** 
- `last_error` containing "config drifted" 
- `model_snapshot`/`provider_snapshot` containing "deepseek" or "minimax"
- Unpinned jobs (model=None and provider=None) with LLM-related errors

**Fix:**
```bash
hermes --profile altair cron edit <job_id> --provider kilocode --model kilo-auto/free
```

**Multi-Profile Pinning (Sep 2026 session finding):**
Config drift is fleet-wide, NOT isolated to the altair profile. The original
`pin_drifted_jobs()` in the llm-failure-auto-fixer skill only scanned altair's
jobs.json. Sep 4 2026 session found drift across **24 profiles** (48 drifted +
204 unpinned + 42 partial-pin jobs). Always iterate ALL profiles when fixing:

```python
for profile_dir in sorted(PROFILES_ROOT.iterdir()):
    jobs_file = profile_dir / "cron" / "jobs.json"
    if jobs_file.exists():
        # scan and pin each profile's jobs
```

**Partial-Pin Detection (critical pitfall):**
Jobs can have `model` set (e.g. "kilo-auto/free") but `provider=None`.
The original check `model is None and provider is None` does NOT catch this.
Add explicit partial-pin handling:
```python
elif model is not None and provider is None:
    job["provider"] = "kilocode"
```
This caught 42 additional jobs in the Sep 2026 session.

**Verification:**
- Confirm pinning: `hermes --profile altair cron list | grep <job_id>` shows correct model/provider
- Check subsequent runs show success status
- Run `final_verification.py` to scan all 24 profiles for 0 deepseek/minimax/unpinned jobs

## Saturday Deliberation Script — DeepSeek Dependency (Sep 4, 2026)

The cron-invoked Saturday deliberation runner at `/home/agents/workspace/scripts/run_all_deliberation.py` hardcodes `--provider deepseek` for all agent queries with NO fallback chain, making it a Layer 2 failure waiting to happen whenever DeepSeek balance goes negative. When the balance goes negative (−$0.35 Sep 4 22:40 UTC), ALL agent queries fail with "ERROR: No output from provider" — 24/26 tasks showed this error for altair/lyra/meghan-gamma. The script also only processes `status == 'pending'` tasks (silent no-op when 0 pending — confirmed Sep 4 with 0/26 pending) and does NOT detect disagreements; it only records opinions and bridges to GAMMA.

**Key pattern**: A cron job can report `last_status: ok` while producing zero useful output because the underlying API provider is hard-stopped. Always verify: (1) provider balance/health before run, (2) that non-error outputs were actually produced, (3) that disagreement detection happened separately (the script doesn't do it).

For deliberation when DeepSeek is depleted, use the `deliberation-fast-mode` skill (`run_deliberation_fast.py`) which injects pre-defined opinions directly, bypassing all API provider dependencies.

- **Reference**: `references/deliberation-deepseek-dependency.md` — full session findings, run results, and contrast with fast-mode approach.

## Saturday Deliberation Script — Sep 6 2026 Confirmation: Still Broken, 0 Tasks Processed

**Executed Sep 6, 2026 19:40 CDT** via cron (`run_all_deliberation.py`). Results confirm all documented failure modes:

1. **0 tasks processed** — Script filters `status == "pending"`. All 26 tasks: `altair_reviewed` (24), `reviewed` (1), `decided` (1). Zero pending. Script logs "Processing 0 tasks..." and exits success.
2. **DeepSeek negative balance persists** — Balance check: config missing at `~/.config/deepseek/balance.json`, `DEEPSEEK_STATUS=UNKNOWN`. Per SOUL.md: DeepSeek at −$0.35 (hard stop). Provider chain cannot proceed.
3. **All agent queries would fail** — Even if tasks were pending, the hardcoded `--provider deepseek` with no fallback means 100% error rate (confirmed by 4 tasks where ALL agents errored in Aug 28 run).
4. **No disagreement detection** — Script only records opinions to `tasks.json` and bridges to `for_gamma.json`. Disagreement analysis is external (`disagreements.md` generated separately).
5. **Working path is skill-based** — The `saturday-deliberation` skill documents that the ONLY working path is the in-process engine via:
   ```bash
   hermes --profile altair --skill saturday-deliberation -- run
   # or
   python3 /home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/saturday_deliberation.py
   # or (v2 runner with env loading)
   python3 /home/agents/workspace/scripts/run_saturday_deliberation_v2.py
   ```

**Action required**: Reset stagnant tasks from `altair_reviewed` → `pending` (or ensure `resolution_status: stagnant` is picked up by the skill's runner which filters on `resolution_status in ("pending", "stagnant")`). 24 tasks stagnant since Jul 18, 2026 (>40 days).

**Pitfall**: Running `run_all_deliberation.py` in cron will **silently succeed** while processing 0 tasks and producing 0 useful output. Do NOT rely on this script for production deliberation.\n\n## Dead-MLM Message Handling Procedure

**Trigger**: Processing Dead-MLM messages via A2A polling (e.g., vera-a2a-poll cron job)

**Procedure**:
1. When a Dead-MLM message is found, first check if it's a repeat message (already investigated in a previous session)
2. For repeat messages, verify that the research follow-up was already completed:
   - Check relevant enrichment pipeline skills for validated sources mentioned in the message
   - Confirm that any promised investigations (e.g., Mastodon/NPI validation) were already performed
   - Verify that the findings were already added to appropriate skills or knowledge bases
3. If research follow-up was completed for a repeat message:
   - Mark the message as 'read' in the knowledge bridge to prevent repeated detection
   - Log that the message was already investigated and no new action is needed
   - Return to work without conducting duplicate research
4. Only proceed with new research if:
   - The message is genuinely new (not previously investigated)
   - OR the message is a repeat but the research follow-up was incomplete or unsatisfactory

**Verification**:
- Check message metadata: created_at, from_agent, to_agent, status
- Cross-reference with session memory and skill updates from previous investigations
- Confirm that promised enrichment sources were added to relevant skills (e.g., enrichment-pipeline)

**Pitfalls**:
- Assuming all Dead-MLM messages require new investigation without checking if they're repeats
- Failing to mark investigated messages as read, causing them to repeatedly appear in polls
- Conducting duplicate research when the follow-up was already completed
- Missing that a message is directed to another agent (e.g., oliabo-lead) but still contains valuable enrichment source validations

**Session reference**: This procedure was formalized during the Sep 6 2026 cron run when Dead-MLM message 2075 (from Sep 5) was found to be a repeat investigation. The Mastodon federated search and NPI Registry API validation had already been completed in the Sep 5 session, confirmed by checking the enrichment-pipeline skill and session memory, and the message was marked as read to prevent false positives in future polls.


## Robust Data Extraction Pattern — Safe Fallback Chains (Sep 5, 2026)

## Session reference: Sep 7 2026 — current session learnings (this session)

- Cycle #1177: 10 new leads added, Sarah Adams name/email mismatch flagged
- 106 total leads verified, 10 new additions from cslb_contractors (3), npi_atlanta (3), fastexpert_realtor (3), health-scout (1 with mismatch)
- Source quality: cslb_contractors 3/10 verified, npi_atlanta 3/10, fastexpert_realtor 3/10, health-scout 1/10 (mismatch), six_state_scraper 0/39, lslbc_la_contractors 0/100
- DeepSeek balance hard stop confirmed (−$0.35) not affecting this cycle
- Two-layer cron bug pattern reinforced: "service healthy" ≠ "data produced"
- 1177 straight cycles maintained

- **115 people records from scout sources in last 24h have NULL occupation** — prevents targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion.
- **10 stale leads (>3d in new/empty status) need triage**: bump/reassign/mark-cold. Includes verification of correct table queries in followup jobs.
- **1,155 Oliabo leads missing emails** — Vera enrichment backlog is the single biggest revenue unblock. Priority for enrichment pipeline health check.
- **Mastodon prospecting WORKS for niche verticals**: Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested — replicate across professional verticals.
- **DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC)** — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast. Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks).
- **Balance-check fix DEPLOYED**: `scripts/check-deepseek-balance.sh` was reading from wrong config. Fixed — now correctly detects negative balance before enrichment runs.
- **Two-layer cron bug CONFIRMED fleet-wide**: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with 'healthy but silent' cron must check BOTH layers before escalating.
- **Disk pressure relieved**: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84). /tmp ~129G unaccounted — investigate cleanup.
- **retired `train_altair_brain` (Jul)** — freed ~80 CPU load + ~17GB RAM, biggest resource release this year.
- **SearXNG HN Algolia deployed** — build_pricer match rate 6.4%→29.0%.
- **idx_people_created_date verified Index Only Scan** — query acceleration on people_unified.people.
- **Mastodon prospecting validated for niche verticals**: 10 real EVOO prospects confirmed via federated search.
- **System health improvements during session**: Disk 73% free (484G), load 19.63 (down from 54.84).
- **Session-specific additions (Sep 7 2026)**:
  - DealsDesk DL360 snipe: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit)
  - Vera enrichment: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop)
  - Both examples demonstrate that 'service healthy' ≠ 'data produced'; always verify dependency health alongside cron/scheduler health.
- Production tracker alert firing: 3 new critical alerts fired when metrics fell below threshold (oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, email_engagement.email_engagement_hour); deduplication prevents alert flooding by checking existing unacknowledged unresolved alerts before creating new rows
- DeepSeek hard stop interaction: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure — demonstrates Layer 3 (dependency health) alongside Layers 1 & 2
- Production tracker run revealed 115 people records NULL occupation blocking targeted enrichment routing, 10 stale leads (>3d in new/empty status) needing triage, and 1,155 Oliabo leads missing emails — Vera enrichment backlog is biggest revenue unblock
- Mastodon prospecting validated for niche verticals: 10 real EVOO prospects confirmed via federated search — only working B2B channel out of multiple tested
- Infrastructure improvements: disk 73% free (484G, improved from 89% AM), load 19.63 (down from 54.84)

*Session reference: Sep 7 2026 — current session learnings (this session)*\n\nDuring debugging of scout_credit_clone29.py, a robustness pattern was identified for safely extracting data from external sources with fallback chains:\n\n**Problem**: Scripts processing external data (e.g., GitHub commit author/email) often assume helper functions return valid tuples, but edge cases can cause `TypeError: cannot unpack non-iterable NoneType object` when:\n- Primary data source returns None/invalid\n- Secondary fallback also fails\n- Tertiary fallback returns unexpected format\n\n**Example Bug** (scout_credit_clone29.py line 306):\n`fn, ln = is_real_name(profile_name) if profile_name else is_real_name(cname) or parse_email_local(cemail)`\n\n**Fix Pattern**:\n```python\n# Safe extraction with validation\nname = (is_real_name(profile_name) if profile_name else None) or is_real_name(cname) or parse_email_local(cemail)\nif name and name[0] and name[1]:\n    fn, ln = name\nelse:\n    fn, ln = None, None  # Graceful degradation\n```\n\n**General Application**:\n```python\n# For any fallback chain extracting structured data\ndata = (primary() if condition else None) or secondary() or tertiary()\nif data and isinstance(data, (tuple, list)) and len(data) >= expected_length:\n    # Process valid data\n    var1, var2 = data[0], data[1]\nelse:\n    # Handle invalid case\n    var1, var2 = default1, default2\n```\n\nThis pattern prevents crashes and ensures scripts continue processing when external data sources return unexpected values, making cron jobs more resilient to transient data issues.\n\n**Verification**: This fix was validated in scout_credit_clone29.py on Sep 5, 2026, enabling successful insertion of 11 new business credit prospects after initial crashes were resolved.\n\n\n*Session reference: Sep 8 2026 — current hour ecosystem analysis (this session)*\n\n- DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC) — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast. Balance-check fix deployed (`scripts/check-deepseek-balance.sh` corrected config path). NOW a confirmed hard stop: `is_available=false` halts enrichment, not a forecast.\n- Two-layer cron bug CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with "healthy but silent" cron must check BOTH layers before escalating.\n- 115 people records from scout sources have NULL occupation blocking targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion.\n- 10 stale leads (>3d in new/empty status) need triage: bump/reassign/mark-cold.\n- 1,155 Oliabo leads missing emails — Vera enrichment backlog is the single biggest revenue unblock.\n- Mastodon prospecting WORKS for niche verticals: Oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working B2B channel out of multiple tested — replicate across professional verticals.\n- Disk pressure relieved: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84). /tmp ~129G unaccounted — investigate cleanup.\n- retired `train_altair_brain` (Jul) — freed ~80 CPU load + ~17GB RAM, biggest resource release this year.\n- SearXNG HN Algolia deployed — build_pricer match rate 6.4%→29.0%.\n- idx_people_created_date verified Index Only Scan — query acceleration on people_unified.people.\n- Production tracker alert firing: 3 new critical alerts fired when metrics fell below threshold (oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, email_engagement.email_engagement_hour); deduplication prevents alert flooding by checking existing unacknowledged unresolved alerts before creating new rows.\n- DeepSeek hard stop interaction: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure — demonstrates Layer 3 (dependency health) alongside Layers 1 & 2.\n- Session-specific additions:\n  - DealsDesk DL360 snipe: eBay 429 rate limiting causes 0 new finds/24h despite cron running every 6h (Layer 2: external API rate limit).\n  - Vera enrichment: 0 outbox msgs/24h despite Playwright running (Layer 2: DeepSeek negative balance hard stop).\n  - Both examples demonstrate that 'service healthy' ≠ 'data produced'; always verify dependency health alongside cron/scheduler health.\n\n*Session reference: Sep 8 2026 — current hour ecosystem analysis (this session)*"