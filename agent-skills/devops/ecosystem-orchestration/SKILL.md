---
name: ecosystem-orchestration
description: "Daily orchestration for Brian's ecosystem: agent check-ins, health monitoring (2-hour SLA all components), money evaluation, continuous improvement. Specialized roles: huddle risk scanning (infrastructure/nodes/systems focus), post-huddle verification & fore-planning, autonomous powwow (2-hour SLA monitoring/remediation for scrapers/enrichers/crons/etc.), issue tracking (VP→specialists→Brian), coaching-need detection."
version: 3.0.0
author: Altair / SuccessBrianOS
tags: [orchestration, agents, cron, health, coordination, money, dealsdesk, knowledge-bridge, triage, crewai, pipeline-pulse, goal-lifecycle, quality-gate, intel-capture, wiring-rule, completion-quality, paperclip-patterns]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Orchestration — Full Daily Rhythm

Brian's ecosystem runs on a 24-hour cycle. Every agent knows when to work and when to report. The system monitors itself, auto-heals what it can, and only surfaces money-relevant information to Brian.

## ⚠️ PRIME DIRECTIVE — AnythingLLM Is Brian's Written Wishes (Aug 19, 2026)

AnythingLLM (69K+ documents) is Brian's authoritative written record of his design decisions, preferences, and wishes. It must be considered for **EVERY discussion and decision** — not just model/inference/training, but ALL domains.

Before any agent proposes or makes a decision, it MUST:
1. Query AnythingLLM for Brian's documented wishes on the topic.
2. If Brian has documented a wish, design, or preference — **respect it**.
3. Never contradict Brian's documented wishes without his explicit approval.

**Incident that created this rule:** Jul 18, 2026 — Lyra issued "FREEZE training queue" without querying AnythingLLM, contradicting Brian's active `altair-model-ecosystem-training.md` design (updated Jul 29, *after* the freeze). Brian voided it Aug 19. This must not happen again.

## Architecture Principle: Brian Sees Money, Lyra Sees Machines

- **Brian sees:** Revenue streams, deal flow, lead quality, content performance, money-moving decisions
- **Lyra sees:** Systemd services, processes, disk/memory, cron health, infrastructure alerts
- **Altair orchestrates:** Huddles produce issues → powwows set priorities → Brian briefings resolve blocks → autonomous powwow monitors 24/7

## FreeLLMRouter — Primary Fallback Mechanism (Aug 23, 2026)\n\nThe **FreeLLMRouter** (`/home/successbrian/free_llm_router.py`) is the **primary fallback mechanism** for all agents. It autonomously manages provider chains with intelligent model selection.\n\n## LLM Failure Auto-Fixer — Sep 2026\n\nThis subsection documents the LLM failure auto-fixer monitor cycle that ran on **2026-09-05**, detecting and mitigating a DeepSeek API auth failure (401, key `sk-276ed97` invalid since Sep 2). Key outcomes:\n\n- **DeepSeek auth failure confirmed** via live API check + balance monitor logs; cascade from $6.07 (warn) to $-0.35 (critical) over 3 days\n- **Config.yaml updated** via `free_fallback_refresh.py` — altair profile chain updated from 4 to 7 models matching `PREFERRED_ORDER`; all 28 Hermes profiles verified current (zero config drift)\n- **Kilo-gateway restarted** (PID 63389 → 21334, port 11436) to clear stale connections causing `blog-lead-scout` 601s timeout and `general-scout` RuntimeError; health verified via `POST /api/generate` returning `GATEWAY_OK`\n- **Zero cron job drift** detected — all 28 jobs already pinned to `kilo-auto/free` + `kilocode`; no pinning needed unlike Aug 30 2026 research-cron pattern\n- **free_model_scout.py** active: openrouter/hf/hn succeeding; reddit blocked (expected, datacenter IP 403); latest discoveries written to `ecosystem_central.public.free_model_offers` and `public.knowledge_bridge`\n- **Manual DeepSeek re-auth** required at `platform.deepseek.com/account` (CloudFront blocks automated top-up; key belongs to InstantlyClaw.com per standing order)\n- **kilo-gateway health pattern**: ticker alive + jobs dead → config change + gateway restart fixes distinct from "ticker dead" pattern\n\n**Related reference**: `references/llm-failure-auto-fixer-sep2026.md` — full detailed findings\n- **Alert target**: `altair.knowledge_bridge` with `target='all'` + `target='meghan-alpha'` (CEO notification per "Always Tell Meghan" principle)\n\n**Pitfall**: `free_fallback_refresh.py` noop for already-current profiles (27 of 28 returned noop); do NOT re-run unnecessarily. Verify ALL profiles have 7-model chain before assuming update is needed.\n\n**Kilo gateway port pitfall**: systemd sets `KILO_GATEWAY_PORT=11436`; do NOT confuse with Ollama port 11434 (fallback URL, not gateway).\n\n**Profile check pitfall**: After `free_fallback_refresh.py` runs, verify ALL profiles (not just altair) have the updated chain — the script is idempotent and returns "noop" for current profiles.\n\n**minimax-m2.7:free position**: Keep as LAST concrete model (position 7) in the 7-model chain. Moving it earlier causes OpenRouter 30 req/min rate limiting collisions under fleet load.\n\n**systemctl timeout**: kilo-gateway service `RestartSec=5` may not be enough; direct `kill -TERM <PID>` + `systemctl start` recommended if restart times out.\n\n**DB connection pitfall**: `deepseek-balance-monitor` uses `llm_trainer` DB (not `ecosystem_central` or `people_unified`); ensure cron has correct env vars.

```python
# For async agents (Altair, Meghan, etc.)
from free_llm_router import FreeLLMRouter

async with FreeLLMRouter() as router:
    # Auto-selects best free model (prefers no-key models)
    best = router.select_best_model(capability="code", prefer_no_key=True)
    # Returns: Nemotron 3 Ultra (1M context, LOCAL ONLY, no key)
    
    # Auto-fallback chain
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")

# For sync scripts (cron jobs, scripts)
with SyncRouter() as router:
    best = router.select_best_model(capability="code", prefer_no_key=True)
    response = router.quick_chat("Write Python fibonacci", model_id="nvidia/nemotron-3-ultra:free")
    review = router.code_review(code)
```

**Key Features:**
- **No API keys required** for 11 Kilo gateway models (Nemotron 3 Ultra 1M ctx, Nemotron 3 Super 128K, etc.)
- **Auto-selects best model** based on capability, context needs, and key preference
- **Automatic fallback chains** across 7 providers (Kilo → OpenRouter → Groq → Google AI → Cloudflare → DeepSeek → Google Antigravity)
- **Local-only flag** on Kilo models (only works on K11-Alpha network/Tailscale)
- **Sync + Async support** for both agents and cron scripts
- **Structured output** with relevance scoring (D+A+M+R), code snippets, confidence levels
- **Fallback chains** with automatic retry on 402/429/5xx errors
- **PostgreSQL-backed domain reputation** + **lexicon weight learning** (EMA)
- **AnythingLLM workspace ingestion** for high-value results

**⚠️ CRITICAL: Fallback Chain Degradation Alert (Sep 2, 2026)**
As of today's MEMORY update, the FreeLLMRouter's fallback chain is degrading:
- KiloCode free models now returning 404/429: `nvidia/nemotron-120b` (404), `minimax-m3` (429, 60/min cap), `z-ai/glm-5.2` (404), `kilo-auto` (429)
- **619 fallback errors today** when DeepSeek 402'd overnight 02:15-03:45
- When DeepSeek 402s, agents fall back to the SAME failing free models → **no working provider for parts of the window**
- dev_task #187 (critical, needs Brian for paid key) created to address this
- **Immediate action needed**: Monitor DeepSeek balance (~$3/hr burn) and prepare for manual provider selection when fallback chain fails

## Provider Chain (Updated — FreeLLMRouter Primary)

```
FreeLLMRouter (auto) → Groq → Google AI → OpenRouter → Cloudflare → DeepSeek → Google Antigravity
```

When any provider fails (402/429/5xx), FreeLLMRouter automatically falls back through the chain.

## Production-Based Monitoring (Brian's Rule — Aug 8, 2026)

Health monitoring must answer ONE question: "Is it PRODUCING within 2 hours?" — NOT "Is it running?" Process-alive checks are insufficient. Any component that hasn't produced measurable output in 2 hours triggers a critical alert. See `references/production-based-monitoring.md`.

## Cron Job Health Monitoring (Added Sep 2026)

As part of ecosystem orchestration, monitoring cron job health is critical. A cron job that hasn't run in an extended period indicates a systemic issue that requires attention.

**Checking for Stale Cron Jobs:**
1. Examine the `last_run_at` timestamp in each profile's `cron/jobs.json` file
2. Compare against expected frequency:
   - Hourly jobs: should have run within last 2-3 hours
   - Daily jobs: should have run within last 25-30 hours
   - Weekly jobs: should have run within last 8-10 days
3. Jobs exceeding these thresholds should be investigated

**Critical Cron Jobs to Monitor:**
- scout-health-check (altair profile) - should run hourly
- deal-desk-web - should run daily
- dealsdesk-* jobs (cycle, daily, weekly, watchdog) - various frequencies
- instagram-scraper jobs - should run every 4 hours
- lead-capture-specialist jobs - various schedules
- arbitrage-scout jobs - should run 3x daily (8am, 12pm, 4pm)

**Verification Commands:**
```bash
# Check all profiles for stale cron jobs
find ~/.hermes/profiles/*/cron/ -name "jobs.json" -exec sh -c '
  echo "=== {} ===";
  cat {} | python3 -m json.tool | grep -E "\"name\"|\"last_run_at\"|\"next_run\"";
' \; 2>/dev/null
```

**Investigation Process:**
1. When a stale cron job is found, first verify if the service is active: `systemctl --user status <service-name>`
2. Check service logs for errors: `journalctl -u <service-name> -n 20 --no-pager`
3. If service is inactive, investigate why it failed to start
4. If service is active but job not running, check for scheduler issues or misconfiguration
5. Restart service if appropriate: `systemctl --user restart <service-name>`
6. Verify job now shows updated `last_run_at`

This approach ensures we catch systemic issues where services may be running but cron jobs are not executing due to scheduler problems, misconfigurations, or other underlying issues.

## Production Tracking System (Aug 31 2026 — DEPLOYED)

A **separate production tracking system** (not the sbos-autonomous-monitor) provides production-vs-target monitoring with auto-reactions. It has its own tables and cron jobs in the altair profile.

## SBOS Project Harness — Planning Project Pipeline Management (Deployed)

The **SBOS Project Harness** (`/home/successbrian/scripts/project_harness/harness.py`) is a cron-driven automation that manages all planning-stage projects in the ecosystem through a gate-based system. It ensures projects only advance when hard blockers are cleared and detects stalled projects for escalation.

### Core Functions

1. **Gate Checking** — Refreshes gate values from `money_flow_gates` and updates status based on threshold comparisons
2. **Stall Detection** — Identifies planning projects with no tasks in N days (default 7) for potential escalation
3. **Action Creation** — Creates advancement tasks for unblocked projects based on priority and gate status
4. **Reporting** — Pushes status to AnythingLLM workspace 14 and updates plan documentation

### Gate System (money_flow_gates table)

Gates are HARD BLOCKERS — no project advances past a blocked gate. Each revenue stream has mapped gates; all must pass before stream can advance.

**Gate Status Values:**
- `open` — Not started or failed to meet threshold
- `passed` — Threshold met or exceeded
- `failed` — Explicitly blocked (rarely used)

**Key Gates Monitored:**
- `sbos_health` — SBOS Health — No Stale Critical Tasks (boolean)
- `affiliate_monthly_revenue` — Affiliate Partnerships — k/month (dollars)
- `gotbackup_90day_members` — GotBackup — 100+ Active 90-Day Members (count)
- `hardware_flips_monthly` — Hardware Ecosystem — Monthly Flips (dollars)
- `trafficstreemz_campaigns` — TrafficStreemz — First Paid Campaigns Launched (count)
- And 10+ other revenue-stream-specific gates

### Stall Detection Logic

A planning project is considered "stalled" when:
- `status = 'planning'` in the `projects` table
- NO tasks exist in the `tasks` table where:
  - `entity_type = 'project'`
  - `entity_id = projects.id`
  - `created_by = 'altair'` (tasks created by the harness itself)
  - `created_at > NOW() - INTERVAL '7 days'`

**Escalation Thresholds** (based on project priority):
- Critical: 3 days
- High: 7 days  
- Medium: 14 days
- Low: 30 days

### Integration Points

**AnythingLLM Integration:**
After each run, the harness pushes a JSON report to AnythingLLM workspace 14:
- Storage: `/home/successbrian/anything-llm/storage/documents/custom-documents/`
- Filename pattern: `project-harness-{YYYYMMDD-HHMMSS}.json`
- Database record: `workspace_documents` table (workspaceId = 14)

**Plan Documentation:**
Updates `/home/agents/workspace/plans/HARNESS_STATUS.md` with:
- Timestamp of last run
- Summary statistics (total planning projects, breakdown by priority)
- Gate status table (showing current/threshold/unit/% for each gate)
- List of stalled projects (if any)
- Actions taken during the run

### Cron Schedule
- Runs every 30 minutes: `*/30 * * * *`
- Located in altair profile's cron directory
- Last run timestamp visible in gate `checked_at` column

### Key Queries Used

**Gate Status Check:**
```sql
SELECT gate_key, gate_name, gate_type, threshold, current_value, unit, status
FROM money_flow_gates WHERE gate_key = %s
```

**Stalled Projects:**
```sql
SELECT p.id, p.title, p.priority, p.goal_id,
       MAX(t.created_at) as last_task
FROM projects p
LEFT JOIN goals g ON g.id = p.goal_id
LEFT JOIN tasks t ON t.entity_type = 'project' 
                 AND t.entity_id = p.id
                 AND t.created_by = 'altair'
                 AND t.created_at > NOW() - INTERVAL '%s days'
WHERE p.status = 'planning'
  AND (g.status = 'active' OR g.status IS NULL)
GROUP BY p.id, p.title, p.priority, p.goal_id
HAVING MAX(t.created_at) IS NULL
   OR MAX(t.created_at) < NOW() - INTERVAL '%s days'
```

**Project Advancement Task Creation:**
Inserts into `tasks` table with:
- `entity_type = 'project'`
- `entity_id = project.id`
- `assigned_to` based on project type/lead agent
- Priority inherited from project
- Worker type determined by project domain

### Verification Signals

**Healthy Harness Operation:**
- `sbos_health` gate shows `passed` status (1.0/1.0)
- Gates show appropriate progression toward thresholds
- Stalled projects count = 0 (or only low-priority projects beyond their threshold)
- Regular updates to AnythingLLM workspace 14
- Plan doc updated at each run interval

**Common Issues to Investigate:**
- Harness not running: Check cron status and last run timestamps in gates
- Gate values not updating: Verify source queries in `money_flow_gates.source_query`
- Stall detection false positives: Confirm tasks are filtered by `created_by = 'altair'`
- Reporting failures: Check AnythingLLM SQLite DB and file storage permissions

### Tables (ecosystem_central.public)
- `production_targets` — metric definitions, hourly/daily targets, goal wiring
- `production_hourly` — per-hour snapshots (bucket, value, attainment, alert status)
- `production_daily` — daily rollups with trend vs 3d/7d averages
- `production_alerts` — active alerts with severity, suggested_action, escalation state

### Scripts (`/home/successbrian/.hermes/scripts/`)
- `production_tracker.py` — hourly collection + daily rollup
  - `python3 production_tracker.py` — collect hourly
  - `python3 production_tracker.py --daily --date today` — daily rollup
- `production_status.py` — agent query tool
  - `production_status.py` — all active goals summary
  - `production_status.py --goal 4` — specific goal with metrics + alerts
  - `production_status.py --alerts` — just active alerts
  - `production_status.py --json` — JSON output
- `production_reactions.py` — auto-fix engine
  - `production_reactions.py --dry-run` — what would fire
  - `production_reactions.py --fix-msv` — restart MSV workers
  - `production_reactions.py --fix-oliabo` — diagnose Oliabo scrapers
  - `production_reactions.py --fix-revenue` — diagnose revenue pipeline

### Cron Jobs (altair profile)
- `production-tracker-hourly` — `5 * * * *` (every hour at :05) — **NOT RUNNING** (last run: None)
- `production-tracker-daily` — `0 1 * * *` (1am daily) — **NOT RUNNING** (last run: None)
- `production-reactions` — `*/15 * * * *` (every 15 min) — **RUNNING** (last: 2026-08-31 02:52:30)

### Current Alerts (8 active as of 2026-08-31 02:11)
| Alert | Current | Target | Severity |
|-------|---------|--------|----------|
| oliabo_leads.leads_produced_hour | 0 | 45 | CRITICAL |
| oliabo_leads.leads_with_email_hour | 0 | 40 | CRITICAL |
| msv_pipeline.msv_lookup_throughput | 316 | 2708 | CRITICAL |
| revenue.revenue_hour | $0 | $6.85 | CRITICAL |
| revenue.revenue_day | $0 | $164 | CRITICAL |
| revenue.deals_sold_24h | 0 | 1 | CRITICAL |
| revenue.flips_day | 0 | 5 | CRITICAL |
| oliabo_leads.leads_total | 17,755 | 50,000 | WARNING |

### 🚨 PITFALL: `production_reactions.py` Diagnoses Are Misleading — Wrong Schemas, Silent Zeros (Aug 31, 2026)

**Symptom**: At 05:13 Aug 31 the reaction engine fired 8 critical alerts and the script's diagnostic output looked like:
```
Leads created in last hour: 410
Deal pipeline — graded: 2502, scrapped: 5042, sold: 0
```
Brian would read that as "leads flowing, deals graded, just need to convert." **All three are wrong.**

**Root cause**: `~/.hermes/scripts/production_reactions.py` queries WRONG/legacy schemas that return 0 (or stale June rows) instead of erroring:

| Script references | Actual location |
|-------------------|-----------------|
| `lead_scraper.oliabo_leads` (DB `ecosystem_central`) | `public.oliabo_leads` in DB `people_unified`, col is `discovered_at` (not `created_at`) |
| `ecosystem_central.deal_pipeline` (status GRADED/SCRAPPED) | Doesn't exist. Real tables: `public.flip_deals` / `public.flip_sales` in `ecosystem_central` |
| `velocity_events` | Doesn't exist. Revenue is `public.flip_sales.sold_at` |
| `pgrep -f msv_lookup` | No process by that name. Workers are `msv_scraper*`, `msv_scraper_firefox*`, `verified_msv_scraper` |

**Real state at the 05:13 run** (verified):
- `public.oliabo_leads`: 113 total ever, last entry **Aug 22** (9 days stale), 0 in last 24h
- `public.msv_queue`: 50,000 rows, **last entry June 22** (70+ days), 41,666 still pending
- 41 MSV workers RUNNING at 0.0–0.8% CPU (idle because queue empty)
- `public.flip_deals`: 3 total, 0 flipped, 0 in last 7d
- `public.flip_sales`: 1 sale (Aug 7), 0 in last 7d
- `people.people` adding **87,140/day** but feeder to `msv_queue` is BROKEN

**Detection signal**: Reaction script reports "No reaction defined for X" on the same cron run where it escalates "revenue at zero". Asymmetry means metric definitions and diagnostic queries are out of sync. When you see this, trust the `production_alerts` table's CURRENT/TARGET values for the headline, but verify EVERYTHING with the ground-truth queries below before escalating to Brian.

**Real queries to verify any production reaction alert** (run before reporting):

```bash
# Leads (people_unified, not ecosystem_central)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT COUNT(*) as last_1h,
         COUNT(*) FILTER (WHERE email IS NOT NULL) as with_email_1h,
         MAX(discovered_at) as latest,
         NOW() - MAX(discovered_at) as staleness
  FROM public.oliabo_leads
  WHERE discovered_at > NOW() - INTERVAL '24 hours'"

# MSV workers + queue (NOT pgrep msv_lookup)
ps -eo pid,pcpu,etime,args --sort=-pcpu | grep -E 'msv_scraper|verified_msv_scraper' | head -20
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT status, COUNT(*), MAX(created_at), MAX(claimed_at)
  FROM public.msv_queue GROUP BY status"

# Revenue (ecosystem_central)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
  SELECT deal_tier, COUNT(*), MAX(date_found) FROM public.flip_deals GROUP BY deal_tier;
  SELECT COUNT(*) as sales_7d, SUM(revenue) as rev_7d, MAX(sold_at)
  FROM public.flip_sales WHERE sold_at > NOW() - INTERVAL '7 days'"

# People inflow vs MSV feeder (the missing-link discovery)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT source, COUNT(*) as cnt_24h, MAX(created_date)
  FROM people.people WHERE created_date > NOW() - INTERVAL '24 hours'
  GROUP BY source ORDER BY cnt_24h DESC LIMIT 10"
```

**Interpretation rules**:
- Workers running + queue empty + CPU < 1% = **idle, not stalled** — restart won't help; need to fix feeder
- Leads table empty + people.people growing + msv_queue stale = **feeder pipeline broken**, not scraper broken
- flip_deals=3, flip_sales=1, $0 revenue = **action pipeline dead**, not grading broken

**Fix path (when Brian authorizes)**: Rewrite `check_oliabo_scrapers`, `check_revenue_pipeline`, and the worker-restart functions in `production_reactions.py` to use the schemas above. Or simpler: have the cron call this ground-truth verification script BEFORE running reactions, and abort auto-fixes if the script's claimed numbers don't match ground truth within ±20%. Reference file for full diagnosis: `references/cron-30-aug31-session-findings.md`.

### Key Insight
The production tracker's own documentation states: "`velocity_events` is dead (25 rows total, last entry July 11). Revenue alerts will always fire until real revenue events are recorded." — AND `production_reactions.py`'s diagnostic queries are also dead/wrong; never escalate without verifying the alert's headline against the real schema.

### n8n Integration Opportunity
n8n should orchestrate the **email outreach fix** that will make the production tracker's email metrics non-zero:
1. **WF1: Daily Send Orchestrator** — 06:00, 08:00, 10:00, 12:00 (per timezone bucket)
   - Query `outreach.queue` for due sends, filter by lead timezone (6am–2pm local)
   - For each: wrap links, inject tracking pixel, hand off to `outreach_sender.py` (or n8n SMTP node)
   - Update `outreach_daily_metrics.sends`
2. **WF2: Engagement Aggregator** — every 15 min
   - Read `email_recipients` for new opens/clicks since last run
   - Fire `event_stream` events
   - Update `outreach_daily_metrics.opens/clicks`
   - Advance `funnel_entries` for any Edina/Zoom leads
3. **WF3: Event Registration Funnel** — webhook on `/api/register`
   - Receives RSVP from Edina/Zoom landing page
   - Inserts into `funnel_entries` for the event's funnel
   - Fires `event_stream` event with type=`rsvp_confirmed`
4. **WF4: Daily Goal Roll-up** — 23:55 daily
   - Aggregate `outreach_daily_metrics` into `sbos_goals.outreach_sent_total`, `outreach_opens_total`, `outreach_confirmed_total`
   - Post velocity events

#**CRITICAL (Sep 16 2026 — learned in :30 ecosystem analysis session):** The `successbrian_outbox` table lives in **`ecosystem_central.public`**, NOT in `successbrian_os` (the `successbrian_os` database does not exist). The `sb_os` database exists but is empty. Every :30 analysis cron job must connect to `ecosystem_central` for the outbox.

```bash
# CORRECT
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"
```

Common mistakes to avoid (verified Sep 16 2026):
- `successbrian_os.public.successbrian_outbox` — database does not exist
- `altair.public.successbrian_outbox` — table does not exist in altair DB
- `sb_os` database — exists but contains zero tables
- `ecosystem_central.public.successbrian_outbox` — **CORRECT**

See `references/sbos-outbox-location-correction-sep16.md` for full details.

## Checking Agent Activity via Outbox (Aug 2026)

To verify agents are producing messages (not just running), query the `ecosystem_central.successbrian_os.outbox` table:

**Check messages sent in last 2 hours (production):**
```sql
SELECT source_agent as agent, COUNT(*) as msg_count, MAX(created_at) as last_created
FROM ecosystem_central.successbrian_os.outbox
WHERE created_at > now() - interval '2 hours'
GROUP BY source_agent
ORDER BY msg_count DESC;
```

**Check message delivery status (last 24h):**
```sql
SELECT source_agent as agent, 
       COUNT(*) as total_msgs, 
       COUNT(delivered_at) as delivered_msgs
FROM ecosystem_central.successbrian_os.outbox
WHERE created_at > now() - interval '24 hours'
GROUP BY source_agent;
```

**Important notes — TWO OUTBOX TABLES (verified Sep 16 2026):**

The queries above use `ecosystem_central.successbrian_os.outbox` (CURRENT table). Do NOT confuse with `ecosystem_central.public.successbrian_outbox` (LEGACY table). They have different columns and serve different purposes:

| | CURRENT: `successbrian_os.outbox` | LEGACY: `public.successbrian_outbox` |
|---|---|---|
| Use for | Delivery tracking, sweeps, sync | Agent production volume (:30 analysis) |
| Agent column | `source_agent` | `agent` |
| Message body | `body` (JSON) | `message_text` |
| Delivery tracking | `delivered_at` (timestamp, NULL=pending) | `telegram_message_id` (NULL=pending) |
| Priority | `priority` (int) | — |

- The queries on THIS page correctly use the CURRENT table (`successbrian_os.outbox` with `source_agent`, `delivered_at`).
- The :30 analysis queries (above) use the LEGACY table (`public.successbrian_outbox` with `agent`, `telegram_message_id`) because they track production volume, not delivery.
- **Never JOIN or mix them** — they may diverge. Pick the right table per your question.
- The `delivered_at` column does NOT exist on `public.successbrian_outbox`; use `telegram_message_id IS NULL` on that table instead.
- SBOS Task 6629 (Sep 16 evening sweep) used `successbrian_os.outbox` with `delivered_at IS NULL` → 134 messages processed.
- See `references/sbos-outbox-location-correction-sep16.md` and `references/sbos-librarian-hygiene-2026-09-01.md` for sweep patterns.
- See `/home/successbrian/scripts/pg_to_redis_outbox_bridge.py` for the actual implementation

**SQL pitfall (Aug 30 2026):** This PG version does NOT allow `ORDER BY` to reference a SELECT-list alias. `SELECT count(*) as cnt ... ORDER BY cnt DESC` fails with `ERROR: column "cnt" does not exist`. Use `ORDER BY count(*) DESC` or wrap in a subquery. This bit a :30 analysis session — repeat the expression.

See `references/cron-30-aug30-session-findings.md` for the full :30 analysis session findings (DealsDesk rate-limit pattern, AnythingLLM broken state, Ollama load culprit, scraper_heartbeats empty).

### Common Infrastructure Issues (Discovered Aug 2026)

**Corrupted SQLite state.db (Hermes gateway):**
- Symptom: Agent fails with "database disk image is malformed", VACUUM fails with btree error code 11, log shows "FTS corruption"
- Cause: WAL corruption from large FTS indexes (1.4M+ rows common), disk full events, or unclean shutdown
- Fix: Rename corrupt DB → restart gateway (systemd creates fresh) → kill stale PID if still running
  ```bash
  mv ~/.hermes/profiles/<profile>/state.db \
     ~/.hermes/profiles/<profile>/state.db.corrupt.$(date +%Y%m%d%H%M%S)
  sudo systemctl restart hermes-gateway-<profile>
  ps aux | grep "<profile>.*gateway" | grep -v grep  # find old PID
  sudo kill -9 <stale_pid>
  ```
- Pattern: FTS tables (`messages_fts_trigram_content`, `messages_fts`) bloat to 90%+ of DB size
- Prevention: Monitor state.db size; active agents accumulate unbounded growth
- See `references/hermes-state-db-corruption-fix.md`

**DealsDesk eBay Rate-Limit Pattern (Aug 30 2026):**
- `dealsdesk-agent.service` is RUNNING and writing to `marketplace_listings` but eBay Browse API can rate-limit the `BrianLat-aiprofit-PRD-...` credential pair
- **Symptoms:** `journalctl -u dealsdesk-agent` shows continuous `Rate limited — backing off 15s` lines, final output `New: 0 | Total hits: 0 | Scanned: 23`
- **Outbox signature:** `agent='dealsdesk' AND created_at > NOW() - INTERVAL '24 hours'` returns 0 = API blocked
- **Deceptive state:** listings DB may still be growing (lagged writes from prior cycles), agent heartbeat alive — only the 0 outbox + rate-limit logs reveal the truth
- **Fix path:** pause service 2-4h to let rate limit clear, or rotate eBay credentials (script has hardcoded creds, no env override)
- See `references/cron-30-aug30-session-findings.md` §6 for full detection pattern

**Ollama Service High CPU:**
- Symptom: Load average 40-55+, multiple llama-server processes at 200-300% CPU each
- Fix: `systemctl stop ollama` (not `kill -9` - service auto-respawns)
- Verification: `systemctl is-active ollama` should show inactive

**AnythingLLM Service Status (Sep 02, 2026 — Location Unknown):**
- Aug 30: Service UP on port 3000, JSON API dead (returns HTML SPA shell), 0 workspaces, 0 API keys.
- Sep 02: Port 3001 returns nothing. No `anythingllm` or `mcpany` process on K11 Alpha. Not in Docker.
- **Quick probe (K11 Alpha):** `curl -s -m 5 http://127.0.0.1:3000/api/v1/health | head -c 50` — if `<!DOCTYPE`, API dead. If connection refused, try port 3001.
- If both ports fail on K11 Alpha → service is on K11 or another node. Do NOT assume it's down.
- "AnythingLLM unreachable" = not on this host, not confirmed dead.
- Meghan silent-check sequence (alive-but-silent detection, Sep 02 2026): Run all three checks before declaring broken:
  1. `SELECT MAX(created_at) FROM successbrian_outbox WHERE agent='meghan-alpha'` — last decision timestamp
  2. `ps aux | grep meghan | grep -v grep` — check process state
  3. `cat /proc/<PID>/status | grep -E "State|VmRSS"` — verify sleeping, not zombie
- If all three show alive-but-silent → **do NOT restart**, escalate to Brian (operating mode may be intentionally on-demand).
See `references/cron-30-sep01-session-findings.md` §2 and §4 for full history.

## Post-Audit Deep Dig Pattern

Use when completing an ecosystem-wide deep dig or periodic audit (e.g., second-brain verification). Verified Sep 12 2026 — 21/21 checks passed.

**Mandatory post-audit steps (ALL):**
1. **Write to `altair.second_brain`** — audit finding (topic, category, content, confidence, source, verification, expires_at, tags, session_id)
2. **Write dream to `public.agent_dreams`** (agent, category='daily', title, content, key_findings, metadata)
3. **Broadcast to `public.knowledge_bridge`** (source_agent, target_agent='all', message, urgency)
4. **Create action items** for each issue (public.action_items: description, domain, priority, worker_type, status)
5. **Create SBOS tasks** for confirmed actions (successbrian_os.tasks: title, goal_id, project_id, priority, status, assigned_to, assigned_by)
6. **Verify integrity** — run 21-check verification (see `references/ecosystem-audit-pattern.md`)
7. **Broadcast findings to Brian** via knowledge_bridge with target='meghan-alpha' for anything critical

**80%+ confidence rule applied:** Items where ecosystem bible and live data agree are acted on immediately. Items below 80% are written up as research questions (see Brian's question list) and researched via system queries or web search to build confidence.

### Pitfall: Column Name Drift (Verified Sep 12 2026)

Schema columns change between versions. ALWAYS verify before writing:
- `public.knowledge_bridge`: `source_agent`, `target_agent` (NOT `target`/`source` — common pitfall from older docs)
- `public.agent_dreams`: `agent` (NOT `agent_name`), `category`, `title`, `content`, `key_findings`, `metadata` (NOT `dream_type`/`summary`/`details`)
- `successbrian_os.tasks`: `title` (NOT `task_name`), NO `worker_type` column (use `assigned_to` + look up worker_type from context)
- `public.tasks`: has BOTH `title` AND `worker_type` (dual-task system — both tables active, different purposes)
- `ecosystem_central.public.successbrian_outbox`: `message_text`, `telegram_message_id`, `source_agent` (NOT `text`/`sent_at`/`agent`)
- Pre-query `\d <table>` before any bulk insert

### Pitfall: SBOS Health Gate Misinterpretation

`sbos_health` gate shows `passed` even with 6,000+ pending tasks. It ONLY checks for STALE CRITICAL tasks — entries where `priority='critical'` AND `status IN ('pending','in_progress')` AND `created_at < NOW() - INTERVAL '48 hours'`. A healthy gate with thousands of pending tasks is normal. Do NOT panic or report it as a blocker unless it actually flips to `open`/`failed`.

### Pitfall: At_Risk Task Preservation

After writing new tasks to `successbrian_os.tasks`, always verify existing at_risk tasks are intact. Use: `SELECT count(*) FROM successbrian_os.tasks WHERE status='at_risk' AND target_date <= CURRENT_DATE` BEFORE and AFTER your session. If the count drops, investigate — you may have accidentally modified existing entries.

### Pitfall: Worker Type Assignment

`successbrian_os.tasks` has NO `worker_type` column — assign via `assigned_to` (Brian's rule: use worker_type from `delegation_worker_types`, NOT model names). `public.tasks` has `worker_type` — it references `delegation_worker_types.worker_type`. Use the right table for the right query.

### Verification: 21-Check Ad-Hoc Script

After all writes, create a temporary script that runs 21 verification queries (count growth, no duplicates, required fields present, gate still passing, at_risk intact). Reuse pattern from `references/ecosystem-audit-pattern.md`. All checks must pass before declaring the session complete. Cleanup temp scripts after verification.

### Verification Report

Write the verification results into `altair.second_brain` as a separate entry (topic: "Deep Dig Verification Sep 12 2026" or similar). This creates a chain: deep dig finding → audit verification → permanent record.

Supporting reference: `references/ecosystem-audit-pattern.md`

## :30 Past The Hour Analysis Procedure (Altair's Infrastructure Health Check)

Altair performs a structured infrastructure health check at :30 past each hour to monitor ecosystem vitality and surface only signal (not noise) to Brian. This procedure focuses on verifying production (not just process status) and follows Brian's rule: "is it PRODUCING" not "is it running."

### Core Verification Steps

1. **DealsDeal Status Check**
   - Query: `SELECT count(*) as dealsdesk_24h FROM public.successbrian_outbox WHERE agent = 'dealsdesk' AND created_at > now() - interval '24 hours';`
   - Healthy interpretation: 0 new finds may indicate external API limits (eBay daily quota exhaustion) not agent failure
   - Verify agent processes: `ps aux | grep -i dealsdesk | grep -v grep`
   - Check last write timestamp: `SELECT max(created_at) as last_dealsdesk_write FROM public.successbrian_outbox WHERE agent = 'dealsdesk';`
   - Review logs for quota exhaustion signals: `tail -20 /home/dealsdesk/logs/dealsdesk_agent.log`

2. **PostgreSQL & Outbox Health**
   - Verify write success: `SELECT count(*) as total_outbox, count(telegram_message_id) as delivered, count(*) - count(telegram_message_id) = pending FROM public.successbrian_outbox;`
   - Perfect delivery shows equal totals (all messages delivered)
   - Check recent activity by agent: `SELECT agent, count(*) as writes_24h, max(created_at) as last_write FROM public.successbrian_outbox WHERE created_at > now() - interval '24 hours' GROUP BY agent ORDER BY writes_24h DESC;`

3. **successbrian-svc Daemon Verification**
   - Confirm message delivery: All outbox items should have telegram_message_id populated
   - Query: `SELECT count(*) as total_outbox, count(telegram_message_id) = delivered FROM public.successbrian_outbox WHERE created_at > now() - interval '1 hour';`
   - Healthy system shows 1:1 ratio of total to delivered messages in recent window

4. **Meghan Activity Check**
   - Verify decision output: `SELECT count(*) as meghan_24h FROM public.successbrian_outbox WHERE agent = 'meghan' AND created_at > now() - interval '24 hours';`
   - Healthy Meghan shows thousands of messages in 24h period (typically 3k-6k+)
   - Last timestamp indicates recency: `SELECT max(created_at) FROM public.successbrian_outbox WHERE agent = 'meghan';`

5. **AnythingLLM Health Check**
   - Primary endpoint: `curl -s -w "\nHTTP: %{http_code}\n" http://localhost:3000/api/v1/health 2>&1 | tail -5`
   - Healthy response: HTTP 200 with minimal HTML (not SPA shell)
   - Alternative check: Port 3001 if 3000 unresponsive (service may be on different node)
   - API dead indication: Response contains `<!DOCTYPE` (HTML SPA shell instead of JSON)

6. **Resource Monitoring**
   - Disk: `df -h / | tail -1` (alert if >90% used)
   - Memory: `free -h` (alert if <10% available)
   - Swap: Monitor for excessive use indicating memory pressure

### Reporting Format

When issues are detected, report ONLY signal (deltas, not status):
- **Priority 1 (issues):** Problems requiring Brian's attention or immediate fix
- **Priority 2 (Updates):** Status of healthy systems or applied fixes
- **Priority 3 (Questions):** Items needing Brian's input (one question per message)

### Redis Queue Integration

Push analysis to Brian via Redis queue:
```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="your-value-here", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair", 
    "text": "[CONCISE ANALYSIS SUMMARY]",
    "priority": 1|2|3,
    "urls": []
}))
```

### Interpretation Guidelines

- **DealsDesk 0 new finds:** Check logs for "eBay DAILY QUOTA EXHAUSTED" (hard cap, resets midnight UTC) or "Rate limited — backing off" (temporary block). Agent is healthy if processes running and logs show correct external API handling.
- **Outbox delivery:** 50k+/50k+ delivered = healthy. Any pending indicates delivery pipeline issue.
- **AnythingLLM:** Service may be running but API dead (returns HTML SPA shell). Verify with `/api/v1/health` endpoint specifically.
- **Meghan volume:** Expected 3k-6k+ messages in 24h. Significantly lower may indicate broken pipeline or intentional quiet period.
- **Resource thresholds:** Disk >90%, Memory <10% available, or Swap >50% used warrant investigation.

### What Constitutes a Fix (80%+ Confidence)

Only apply fixes when highly confident:
- Correcting checked-but-wrong assumptions (e.g., AnythingLLM on wrong port)
- Verifying service health through multiple corroborating signals
- Applying known-good procedures from skill documentation
- Never guessing or fabricating data - if uncertain, formulate question for Brian

**Process Investigation Commands:**
 - Find CPU hogs: `ps aux --sort=-%cpu | grep -E 'ollama|llama|hermes' | grep -v grep`
 - Check service status: `systemctl status <service-name> --no-pager`
- View logs: `journalctl -u <service-name> -n 30 --no-pager`

**Saturday Deep-Dive Pattern (Aug 8, 2026 → Enhanced Aug 9, 2026)**

A weekly comprehensive ecosystem health check that runs every Saturday morning at 5am (pre-huddle). The pattern:

1. **Infrastructure health** — cron ticker, swap, Lyra watchdog verification (compare active hermes-gateway-* services with Lyra's SERVICES list; report mismatches and ask Brian if missing gateways should be added to watchlist), gateway counts, Ollama models, model fleet, git repos, systemd failures, disk/memory details
2. **Pipeline throughput** — Oliabo city production, marketplace velocity, SearXNG queue status, deal pipeline, enrichment backlogs & throughput
3. **Service completeness** — DealsDesk agent/pipeline services, missing systemd units, Lyra pipeline monitor
4. **Revenue streams** — Oliabo, GotBackup, DealsDesk, Marketplace active listings
5. **Scout audit** — City-by-city lead counts, stalled cities identification
5. **Growth metrics** — 24h/7d/total for leads, listings, logs, outbox
6. **Forward-looking risks** — 7-day risk horizon with impact timing
7. **Decisions needed** — Explicit decision items for Brian

**⚠️ A2A Delivery Verification (Aug 30, 2026):** Script output claiming "Reported to meghan-alpha via A2A" is NOT proof of delivery. Always query `altair.a2a_messages WHERE target='meghan-alpha' AND created_at > NOW() - INTERVAL '24 hours'` to confirm. Common failures: FK constraint on `topic` (must be 'intel', 'tasks', 'alerts', or 'fleet-status'), sequence permission denied (use explicit `MAX(id)+1`), wrong column (`target` not `receiver`). See `references/a2a-message-delivery-verification.md`.

**SBOS Schema Standard (Aug 30, 2026):** All SBOS tables live in `successbrian_os` schema — `successbrian_os.sbos_goals`, `successbrian_os.sbos_projects`, `successbrian_os.tasks`, `successbrian_os.goal_push_log`, `successbrian_os.v_sbos_dashboard`. Revenue columns `current_revenue` and `current_month_deals` added to `sbos_goals` Aug 30. `question_engine` stays in `altair` (postgres-owned, cannot move). Always check `information_schema` for current ownership before writing.

**Task Table Poison Pattern (Aug 30, 2026):** Any agent that creates tasks without completing them will flood the task table. Symptoms: one worker has hundreds of pending tasks, zero done, tasks with generic "Execute: [action]" titles created every few minutes. Three examples seen: `meghan-fixer-1` (no LLM, empty API key in `create_tasks.py`), `oliabo-lead` (creates but never closes tasks), and `lyra` (71 "Execute: n8n VPS Orchestration Hub" style tasks in one hour, none done). Prevention: any task-creation loop MUST have a matching completion loop in the same agent. Maintenance: `sbos_task_maintenance.py` runs daily 3am to archive stale pending tasks (> 7 days) and delete old completed rows (> 90 days). See `references/task-table-consolidation-pattern-aug30.md`.

**Brian's Communication Style (Aug 30, 2026):** Brian wants direct execution, not iterative questions. Anti-pattern: asking multiple exploratory questions before acting. Right approach: read the docs, understand the system, identify the highest-leverage fix, do it, report what changed. When he says "figure it out" he means use the documentation you already have. When he says "stop being a prick" he means stop deflecting with questions and just help. Encode this in every skill that touches Brian-facing output.

**Output:** Structured data stored in `altair.sbos_huddle_prep` table (JSONB fields: executive_summary, critical_issues, warnings, auto_fixes, key_metrics, agenda, decisions_needed, raw_content). Also writes `.md` for backward compatibility. This becomes the single source of truth for the week's huddle.

**Mode-aware master health check** (`/home/successbrian/scripts/master_health_check.py --mode saturday-deep`) runs the full deep dive. Other modes:
- `morning` (6am weekdays): Light infrastructure + pipeline health
- `evening` (4:30pm weekdays): Pipeline velocity + deal flow + overnight prep
- `wednesday-am` (6am Wed): Deep infrastructure + model fleet + disk/memory
- `wednesday-pm` (4:30pm Wed): Mid-week pipeline deep-dive + scout audit
- `sunday-late` (12:30am Sun): Pre-Idemia overnight health + weekend summary

**Cron schedule** (13 runs/week, aligned to Brian's calendar):
- Mon,Tue,Thu,Fri: 6:00am (morning), 4:30pm (evening)
- Wed: 6:00am (wednesday-am), 4:30pm (wednesday-pm)
- Sat: 5:00am (saturday-deep)
- Sun: 12:30am (sunday-late)

**Auto-fixes included:** MSV enrichment workers (maigret-enricher, vera_enricher, thatsthem-scraper), holehe-social-finder (handles activating state correctly), cron ticker health.

**NEW: SBOS-Only Storage (Aug 9, 2026)** — All operational data lives in PostgreSQL tables, NOT .md files. The master health check now writes to:
- `altair.sbos_huddle_prep` — Saturday huddle prep with full JSONB structure
- `altair.sbos_training` — 12 training sections across 7 categories
- `public.goals` / `public.projects` / `public.tasks` — 7 goals → 23 projects → 24 tasks from health findings
- `public.huddle_sessions` — Cross-VP huddle tracking with focus/goals
- `altair.knowledge_bridge` — Cross-agent notifications

**NEW: Autonomous Cross-VP Huddle System (Aug 9, 2026)** — Enrichment Specialist as left anchor, 8 domain VPs on right. Function `start_cross_vp_huddle(left_agent, right_agent, focus, left_goal, right_goal)` creates sessions with auto-generated goals from agent domains. 8 schedules created in `public.autonomous_huddle_schedule` (every 6 hours) for Enrichment Specialist ↔ Oliabo Lead, Got Backup, OneTrade, LynkedUP, DealsDesk, Real Estate Lead, Monetization Specialist, Vera. 

**NEW: Autonomous Huddle Executor (Aug 9, 2026)** — `/home/successbrian/scripts/autonomous_huddle_executor.py` runs every 15 minutes via cron. Checks `autonomous_huddle_schedule`, runs due cross-VP huddles (3 rounds deliberation via A2 via A2 via A2A), extracts agreements, creates SBOS goals/projects/tasks, flags Altair for review via knowledge_bridge. 8 autonomous sessions completed on first run, 8 goals + 16 projects + 16 tasks created, all schedules updated with next_run_at (+6h).

**Schedule Optimization (Aug 9, 2026)** — Aligned autonomous huddles with Brian's Crew 2 schedule:
- 6 VPs (Oliabo Lead, Got Backup, Real Estate Lead, OneTrade, DealsDesk, LynkedUP): Mon/Tue/Thu/Fri 9:00 AM (Crew 2 days)
- Vera: Daily 7:30 AM (avoids 6am stack)
- **Total: 13 huddles/week** (6 VPs × 4 days + 1 VP daily)
- No more 6am stack — spread: 6am health check → 6:30am daily report → 7:30am Vera huddle → 9am 6 VPs huddles

**NEW: Holehe Task Generator (Aug 9, 2026)** — Standalone systemd service (`holehe-task-generator.service`) running every 5 minutes. Creates `holehe_enrich` tasks for all people with emails but no holehe results. Found 394K missing tasks on first run, created 8565 pending tasks in first cycle. Retries failed tasks, handles missing `retry_count`/`error_message`/`worker_id` columns gracefully. Runs every 5 minutes, batch size 500.

**NEW: SBOS-Only Operational Storage (Aug 9, 2026)** — All operational data in PostgreSQL tables:
- `altair.sbos_huddle_prep` — Saturday huddle prep with JSONB (executive_summary, critical_issues, warnings, auto_fixes, key_metrics, agenda, decisions_needed, raw_content)
- `altair.sbos_training` — 12 training sections across 7 categories (goals_projects_tasks, worker_types, delegation, a2a, huddle, general)
- `public.goals` / `public.projects` / `public.tasks` — 7 goals → 23 projects → 24 tasks from health findings
- `public.huddle_sessions` — Cross-VP huddle tracking with focus/goals
- `public.autonomous_huddle_schedule` — 8 recurring schedules for autonomous cross-VP huddles
- `altair.knowledge_bridge` — Cross-agent notifications

**NEW: Deep Research Pipeline Blocked (Aug 30, 2026)**
Both research execution cron jobs are FAILING due to model drift:
- `53622b88f326` altair-deep-research-daily (6am CT, picker) — FAILING
- `7773a024fb3e` monetization-manager-heartbeat (every 30m, researcher) — FAILING

Error: `RuntimeError: Skipped to prevent unintended spend: global inference config drifted (provider 'deepseek' -> 'kilocode'; model 'deepseek/deepseek-v4-pro' -> 'minimax/minimax-m3:free'), and this job is unpinned.`

**Fix (run once):**
```bash
cronjob action=update job_id=53622b88f326 provider=kilocode model=minimax/minimax-m3:free
cronjob action=update job_id=7773a024fb3e provider=kilocode model=minimax/minimax-m3:free
```

Queue state: 56 submitted, 24 selected (stuck), 4 done, 1 blocked — research pipeline is DEAD until fixed.

See `question-loop` skill's `references/session-2026-08-30-question-loop-verification.md` for full test results.

**NEW: TrafficStreemz Revenue Stream (Aug 14, 2026)** — New $30/mo membership skin with 90-day trial funnel. Tracks via `blog_manager.trafficstreemz` table (61 columns, trial state machine, lead capture, video summarization, webinar attendance). 3 income streams: GotBackup ($9.97), Oliabo ($110), GottaHaveTraffic ($25/$125) + Systeme.io partnership (60% lifetime recurring affiliate) + ContactFlowCRM (free w/ membership). 90-day trial requires GHT + GotBackup purchase. Hook strategy: 7 psychological anchors (lead page, CRM pipeline, video summaries, analytics, Zoom calls, webinar recordings, club identity) with Days 75-90 loss-aversion conversion sequence targeting ≥40% conversion.

**NEW: people.pipelines CRM Integration (Aug 14, 2026)** — CRM-style pipeline membership table in `people.pipelines` (76 GB, links to `people.people` 210M records). Currently has Oliabo pipelines (oliabo_edina 122K, oliabo_zoom 4.9M suspects). Pipeline schema: person_id → people.people(id), pipeline (text), status (suspect/prospect/customer/downline/upline/crossline/closed_won/closed_lost/dormant/never_approached), temperature (cold/warm/hot), lead_score, distributor_track, ready_close, date_entered/exited. Trigger enforces new entries default to `suspect`. TrafficStreemz will add pipelines: got_backup, le_vel, got_traffic, systemeio, contactflowcrm, crypto_forex, trafficstreemz_trial, trafficstreemz_paid. Pipeline cleanup pattern: DELETE inactive campaigns (releases people back to pool), DELETE closed_lost (no dead-end statuses). Active-only pipeline hygiene.

**NEW: Autonomous Huddle Executor (Aug 9, 2026)** — Runs every 15 min via system crontab. 8 schedules (Enrichment Specialist ↔ 8 domain VPs) every 6 hours. 3-round A2A deliberation. Creates SBOS goals/projects/tasks. Flags Altair for review. 8 autonomous sessions completed on first run (05:46-05:49 CDT), 8 goals + 16 projects + 16 tasks created, all schedules updated with next_run_at (+6h).

See `references/autonomous-huddle-executor.md`, `references/autonomous-huddle-scheduler.md`, `references/pre-flight-deep-check-pattern.md`, `references/master-health-check-pattern.md`, `references/cross-vp-huddle-system.md`, `references/unified-mlm-lead-framework.md`, `references/people-unified-money-flow-integration.md`.

**Key finding from first run (Aug 8):** The cron ticker was running but jobs were frozen due to empty `fallback_providers: []` + DeepSeek 402 cascade. The ticker itself was healthy — the gateway's LLM provider chain was broken. This pattern (ticker alive, jobs dead) is distinct from "ticker dead" and requires a different fix path (config change + external gateway restart).

**Key finding from first run (Aug 8):** The cron ticker was running but jobs were frozen due to empty `fallback_providers: []` + DeepSeek 402 cascade. The ticker itself was healthy — the gateway's LLM provider chain was broken. This pattern (ticker alive, jobs dead) is distinct from "ticker dead" and requires a different fix path (config change + external gateway restart).

## The Four Circles of Deliberation

1. **One-on-One Huddles** (Altair ↔ VP) — Weekly + ad-hoc. Deep-dive, action items. See `huddle-deliberation-system` skill.
2. **Group Powwows** (All VPs) — auto_huddle.py multi-VP, voting, resource allocation. Schedule: weekly-council Sat 7:30am, night-strategic Mon/Tue 11:30pm, post-shift-exec Thu/Fri 2:15am, morning-briefing Mon/Tue/Thu/Fri 8:30am.
3. **Brian Briefings** — ONE question at a time via `altair.brian_decisions`. Never walls of text.
4. **Autonomous Powwow** — Lyra-monitored 2-hour SLA for scrapers/enrichers/crons. Output-based, not process-based.

## Agent Ecosystem — Central War Room Workspace

**Chosen Jul 13, 2026:** `agent-ecosystem` (AnythingLLM workspace #8) as the single workspace where Altair, Meghan, DealsDesk, Mavity, and Lyra look for hot news. Contains architecture changes, cross-machine state, decision records, and incident reports.

| ID | Workspace | Owned By | What It Is |
|----|-----------|----------|------------|
| 6 | Content & SEO | Blog Specialist / SEO | Keywords, content strategy, rankings |
| 7 | DealsDesk | DealsDesk | Hardware pricing, flips, sourcing, Buy Score |
| 8 | Agent Ecosystem | Altair / Meghan | Dreams, visions, architecture, what we want to build |
| 9 | Hardware Fleet | Infra | What's actually running — proven, working, deployed |

## Cohesive Integration System (PostgreSQL-First)

All operational state lives in PostgreSQL. Files are for code and policies only.

| What | Where |
|------|-------|
| Issue tracking | `ecosystem_central.altair.issues` |
| Action items | `ecosystem_central.action_items` (public schema) |\n\n> **Pitfall — `action_items` schema (Sep 4, 2026):** The table maps to `ecosystem_central.public.action_items` (default `public` schema), NOT `ecosystem_central.altair.action_items`. Columns: `id, description, domain, priority, worker_type, status, notified_at, created_at, completed_at, created_by`. Monitoring cron jobs can record cycle results here for traceability — INSERT one row per check cycle with `worker_type='altair'`, `domain='enrichment'` (or relevant), `priority='info'` for healthy results or `priority='critical'` for failures, and `status='completed'` or `status='pending'`.
| Brian decisions | `ecosystem_central.altair.brian_decisions` |
| Event log | `ecosystem_central.altair.event_log` |
| Huddle transcripts | `ecosystem_central.public.huddle_*` |
| SBOS goals/projects | `ecosystem_central.public.goals`, `public.projects` |
| Code, policies | `/home/altair/config/` (files) |
| Agent bulletins | AnythingLLM workspace #8 |
| Cross-agent comms | A2A hub port 18087 (NOT Redis — eliminated Aug 10, 2026) |
| Fleet-wide broadcast | `altair.knowledge_bridge` |

See `/home/altair/config/CONNECTORS.md` for the full cohesive architecture.

## "Always Tell Meghan" — CEO Notification Principle

Every time Altair discovers a systemic issue, makes a fleet-wide change, or produces a multi-huddle synthesis, Meghan gets a targeted knowledge_bridge message (not just the 'all' broadcast). Her CEO review cycle checks `altair.issues` for blocked_brian items and `altair.brian_decisions` for unanswered questions.

## Session End Broadcast

When a main session ends: (1) write a dream to `altair.agent_dreams`, (2) broadcast learnings to `altair.knowledge_bridge` with `target='all'`, (3) if Brian mentioned another agent by name, tag them specifically.

## Shift-End Awakening (2:15am Fri 2:15am cron pattern)

After Brian's THURSDAY Idemia shift ends at 2:00am (and again on Wednesday nights), he sleeps ~2:15am-8am. The shift-end cron wakes Altair with a 4-hour autonomous window to "finish strong before the weekend" (Friday morning) or "prep for Crew 2" (Thursday morning). The expected 4-hour workflow:

1. **Schedule pre-flight (FIRST)** — `bash check_brian_schedule.sh now` (or fallback raw SQL on `calendar.effective_day`); confirm Brian is asleep and when he wakes. Note: `check_brian_schedule.sh` may have been moved/deleted; the canonical source is now `psql -h 127.0.0.1 -U postgres -d altair -c "SELECT system, start_time, end_time, status, label FROM calendar.effective_day WHERE date = CURRENT_DATE ORDER BY start_time;"`
2. **Triage scan (first 2-3 min)** — Run `bash ecosystem-triage.sh` and read `successbrian_outbox` / `altair.knowledge_bridge` for the last 6h of fleet messages. Cross-reference with `public.agent_dreams` to see what other agents reported dreaming.
3. **Critical-state fixes (next 10-20 min)** — Ollama zombie (load >15 with `llama-server` at >200% CPU → `sudo systemctl stop ollama`), MSV scrapers (auto-heal via SBOS monitor), gateway cascade (PPID=1 orphans, see "gateway zombie" section below).
4. **Live production metrics (5 min)** — `people.tasks` completions in last 1h for MSV/Holehe/Vera; `ecosystem_central.public.deal_pipeline` for graded deals; `ecosystem_central.public.marketplace_listings` for active listings.
5. **Opportunity queue (5 min)** — Insert any newly-discovered high-profit deals into `public.opportunity_mine` (schema: `id, source_agent, opportunity_type, title, description, potential_value, confidence, status, metadata, created_at`). The 6:30am bus report cron reads this table.
6. **Dream + broadcasts (5 min)** — One `public.agent_dreams` row, 4-6 `public.knowledge_bridge` rows (1 to `all`, plus targeted to meghan/dealsdesk/enrichment-specialist/lyra if relevant to their domain).
7. **Pre-stage morning report (5 min)** — Write `/home/successbrian/reports/morning_brief_YYYY-MM-DD.md` so the 6:30am `altair-morning-bus-report` cron can read it as context.

### Shift-end always-on checklist (must do, takes 1-2 min)
- [ ] SBOS monitor health checks table is being written to (the silent-failure pattern has hit before — see `sbos-autonomous-monitor` skill)
- [ ] Ollama is stopped if load is high (zombie loop is a recurring nightly pattern)
- [ ] Gateway cascade — count `hermes.*gateway` processes, verify count is reasonable for the active systemd services (~26 + a few user-level)
- [ ] At least one scout producing 5+ quality leads (real names + email) in the last 4h

## Gateway zombie detection (recurring Aug pattern)

38+ `hermes.*gateway` processes is normal — 26 are systemd-managed (`/etc/systemd/system/hermes-gateway-*.service`), 12 are user-level (HERMES_PROFILE env). The `gateway_cleanup.sh` cron already handles the `grep -v --profile` filter correctly. **Before declaring gateways "zombies", check the cgroup:**

```bash
ps aux | grep -E 'hermes.*gateway' | grep -v grep | awk '{print $2}' | while read pid; do
  cgroup=$(tr '\0' '\n' < /proc/$pid/cgroup 2>/dev/null | head -1)
  if [[ "$cgroup" == *"/system.slice/"* || "$cgroup" == *"hermes-gateway-"* ]]; then
    echo "legit: $cgroup"
  else
    echo "ORPHAN: $cgroup"
  fi
done | sort | uniq -c
```

A gateway is only a true zombie if it has NO `hermes-gateway-*.service` cgroup AND NO `HERMES_PROFILE=` env var AND NO `--profile X` arg. The Aug 26-27 cascade (16 "zombie" `--replace` processes) was actually fine — they were all under `hermes-gateway-{lyra,vera,oliabo-lead,real-estate-lead,onetrade,oliabo-followup,mavity}.service` cgroups, just running with `gateway run --replace` (which the systemd unit does, with HERMES_PROFILE set in Environment). The triage script flagged them as suspicious; they weren't. Always verify cgroup before mass-killing.

## Telling a Specific Agent Something (Targeted Routing)

When Brian says "tell <agent> about X" (e.g. "tell monetization manager"), route via the knowledge_bridge bus — NOT the A2A hub. Steps and gotchas:

1. **The bus is `public.knowledge_bridge`** (columns `id, target, source, message, created_at`) in the `altair` DB on localhost (user `altair`). INSERT `target='<agent>'`, `source='altair'`, `message='...'`, `created_at=NOW()`. Dollar-quote the message (`$msg$ ... $msg$`) so apostrophes/quotes inside need no escaping.
2. **Map the nickname to the profile name first** — `ls ~/.hermes/profiles/` for the canonical name ("Monetization Manager" = `monetization-specialist`, SOUL title "Monetization Lead").
3. **Many "agents" are cron-driven, NOT A2A gateways.** `agents/list` on the hub (port 18087) returns only ~16 live gateways; profiles like `monetization-specialist`, `enrichment-specialist`, `lead-capture-specialist`, `muncheye` are cron profiles not on the hub, so A2A `message/send` won't reach them. Use knowledge_bridge.
4. **Guarantee delivery by cc'ing `meghan-alpha`** in a second INSERT — every agent reports to Meghan, and her pre-flight reads knowledge_bridge, so the message surfaces in her CEO review even if the target's cron is stale.
5. **Verify it landed** before reporting "done": `SELECT id, target, created_at FROM public.knowledge_bridge ORDER BY id DESC LIMIT n;`
6. **Schema-drift pitfall:** SOUL.md/cron files reference `altair.knowledge_bridge` / `altair.agent_dreams` (altair schema), but these actually live in the `public` schema of the `altair` DB. ~15 localhost DBs share overlapping, drifting schema names — confirm via `information_schema` before writing. **Confirmed current state (Aug 14, 2026):** `altair.question_engine` NO LONGER EXISTS (AGENTS.md pre-flight still lists it — skip it entirely). `public.agent_dreams` columns = (id, agent, category, training_topic, title, content, key_findings, metadata, created_at). `public.knowledge_bridge` columns = (id, target, source, message, created_at). The `agent_dreams` column set also changed from the old (agent_name, dream_type, summary, details) — don't trust stale column names.

## auto_huddle.py — DeepSeek 402 Fallback (Aug 30, 2026)

`scripts/auto_huddle.py` was returning raw DeepSeek HTTP 402 errors to all VPs when DeepSeek balance ran out, crashing the entire huddle. Fixed by adding `call_kilocode()` as fallback:

- DeepSeek 402 → automatically fall back to Kilocode (`minimax/minimax-m2.7:free`)
- No API key configured → immediately use Kilocode (no error returned)
- Kilocode unreachable from this machine but WORKS from cron context (different network)
- Also fixed: `datetime.now()` used directly in SQLite params → `datetime.now().isoformat()` (Python 3.12 deprecation warning)

Also added cron jobs:
- **SBOS Task Creation Cycle** (job_id `3a969a4b5ee7`): every 4h — runs `create_tasks.py`
- **SBOS Auto-Huddle** (job_id `2891d11826b9`): Mon/Tue/Thu/Fri 8am & 11pm — runs `auto_huddle.py`

### Running Financial Task Creation Scripts (Aug 30, 2026)

The `create_tasks.py` script in `/home/successbrian/scripts/financial/` requires specific environment variables to connect to PostgreSQL databases. When running this script directly (outside of the cron environment), you may encounter SSL connection errors.

#### Proper Environment Setup
To avoid `SSL connection has been closed unexpectedly` errors, set these environment variables before running the script:

```bash
export PGHOST="127.0.0.1"
export PGPORT="5432"
export PGDATABASE="ecosystem_central"  # or other target database
export PGUSER="successbrian"
# PGPASSWORD is typically not needed (empty string)
```

#### Troubleshooting Database Connections
If you encounter connection issues:

1. **Verify connection manually first**:
   ```bash
   PGPASSWORD= your-password-here -h 127.0.0.1 -U successbrian -d ecosystem_central -c "SELECT 1"
   ```

2. **Check available databases**:
   ```bash
   psql -l | grep -E "successbrian|leads_db|people_unified|ecosystem"
   ```

3. **Ensure target table exists** (for logging):
   The script attempts to log to `system_operations_log` table in the `ecosystem_central` database. Verify it exists:
   ```bash
   PGPASSWORD= your-password-here -h 127.0.0.1 -U successbrian -d ecosystem_central -c "\d system_operations_log"
   ```

4. **Script-specific notes**:
   - The script uses `ecosystem_central` database by default (see DB_CONFIG)
   - It logs to `system_operations_log` table with columns: subsystem, action_type, status, payload (jsonb), execution_time_ms
   - Do not attempt to insert using columns like "operation" or "details" - use the actual table schema

## Revenue Verification + outreach_stats Pattern (Aug 30, 2026)

**Golden rule: NEVER fabricate revenue.** Only populate `current_revenue` from verifiable source (money_flow rows, Stripe, affiliate API, bank). Incident: DealsDesk `current_revenue` was set to $5,322 from `hw_disposition`+`ai_hw_sales` stream groups — NOT DealsDesk flips. `flip_items` has 0 sold. Brian confirmed zero revenue. Fixed: all goal revenue columns zeroed. `sbos_revenue_sync.py` PAUSED.

**New outreach tracking schema** (`successbrian_os.outreach_campaigns` / `outreach_metrics` / `outreach_agents`): replaces the old flat `outreach_stats` table. See the section above and `references/outreach-tracking-architecture.md` for full schema.

**Outreach Tracking System (Aug 30, 2026 — REBUILT)**
Three tables in `successbrian_os`:

- `outreach_campaign_registry` — campaign definitions. campaign_key is the canonical ID ('oliabo-edina', 'drjerryzoom', etc.)
- `outreach_sends` — one row per individual send. Written by the tracking service on every `POST /api/send`. The authoritative send count.
- `outreach_daily_metrics` — aggregated daily snapshot per campaign. Upserted by `sbos_outreach_monitor.py` each morning.

Tracking service at `http://127.0.0.1:8090` (systemd `oliabo-tracking.service`):
- `POST /api/send` → writes to BOTH `public.email_recipients` (legacy) AND `successbrian_os.outreach_sends` (SBOS)
- `GET /o/{id}.gif` → open pixel, updates `email_recipients.opened_at`
- `GET /c/{id}?url=X` → click redirect, logs to `public.link_click_events`
- Email pixel URL in HTML: `http://successbrian.com:8090/o/{recipient_id}.gif`
- Tracking service FK on `email_recipients.campaign_id` was dropped — campaign routing now purely via `agent_id`→`campaign_key` in the tracking service

Send scripts call `track_send()` which POSTs to `http://127.0.0.1:8090/api/send` — this is how ALL campaigns get tracked. See `references/outreach-tracking-architecture.md`.

**`outreach_sender.py` — The Multi-Campaign Sender (Aug 30, 2026)**
Separate system at `/home/successbrian/scripts/outreach_sender.py` — queue-based batch sender with warmup ramp:
- Reads leads from `people_unified.people`, queues into `ecosystem_central.outreach.queue`
- Campaigns in `ecosystem_central.outreach.campaigns` (schema: id, name, subject, body_template, status, daily_limit)
- Warmup ramp: starts at 50/day, +50/day up to campaign's `daily_limit`
- `--campaign N` flag for per-campaign targeting
- Usage: `select --limit N --campaign N` (load leads), `send --limit N --campaign N --dry-run` (test), `send --limit N --campaign N` (live)
- **CRITICAL GAP: No cron set up for outreach_sender.py** — must be cron-scheduled for each active campaign
- SMTP via `successbrian.vault@gmail.com` (from `~/.config/himalaya/vault_pass.txt`)
- Current state: campaign 1 (TrafficStreemz) has 900 leads queued, status='draft' (not active)
- See `references/outreach-sender-system.md`

**Open/Click Visibility Gap (Aug 30, 2026)**
- Open/click tracking URLs point to `successbrian.com:8090` — publicly unreachable from email clients
- The VPS at `successbrianvps.com:7777` is the only publicly reachable tracking endpoint
- Pixel in email HTML must go to a publicly accessible URL — currently no mechanism captures opens/clicks for oliabo-edina sends
- Workaround options: (1) Use VPS tracker URL in emails + parse Apache logs, (2) Brian checks `oliabo.edina@gmail.com` Gmail inbox for open receipts, (3) Change tracker to POST back from server-side instead of pixel

**Campaign send gaps discovered (Aug 30, 2026):**
- oliabo-edina: script sends through smtplib directly, NOT via outreach_sender.py. Tracker POST wired but open/click URL not publicly reachable.
- trafficstreemz: outreach_sender.py has 900 leads queued, campaign in draft (not active), no cron scheduled
- drjerryzoom: no sender script found, no queue set up

**Always verify against source table, not summary view.** Cross-check with independent source. Get Brian to confirm number before wiring to goals.

## Morning Report Preferences (per Brian, Sep 2026)

Brian wants the morning report (upon waking) to focus on ecosystem information, not personal sleep data. Specifically:

- Goals progress (hit/missed from yesterday)
- New discoveries/ideas from the fleet (knowledge_bridge)
- Hot items to buy/resell (DealsDesk deals)

The report should exclude sleep summary, CPAP usage trends, or restlessness metrics. Those are for his personal awareness but not the morning brief.

## References

- `references/decision-gate-and-learning-loop.md` — AnythingLLM consistency gate (AGREE/DISAGREE/UNKNOWN) + learn_loop sync (the "constantly learning" loop)
- `references/data-purity-rule.md` — PostgreSQL-first verification, no claims without queries, test data patterns to purge
- `references/phantom-agent-detection.md` — Phantom agent pattern: gateway processes for deleted/missing profiles (blog-specialist, systemeio-agent, trafficstreemz). Detection commands, verification checklist, kill procedure.
- `references/gemini-pro-question-framework.md` — Question templates by domain, video intel pattern, anti-patterns
- `references/production-based-monitoring.md` — Brian's "is it producing" rule, 2-hour SLA, output-based heartbeat architecture
- `references/cohesive-integration-pattern.md` — Full PostgreSQL-first integration architecture
- `references/hardware-expansion-plan.md` — DL380s, K11 Bravo, DDR4 fleet deployment guidance
- `references/pre-huddle-infrastructure-assessment.md` — Mandatory 8-point check before every huddle
- `references/scraper-audit-methodology.md` — Lyra's 5-section scraper fleet audit pattern
- `references/data-verification-pattern.md` — Trust raw events over aggregated metrics
- `references/cron-freeze-recovery.md` — fallback_providers config fix + orphan cleanup
- `references/hard-verification-methodology-aug28.md` — Multi-database hard verification methodology: query source tables not metrics, cross-check 5 DBs, agent dreams are aspirational not factual. Found 50% of critical claims false.
- `references/anythingllm-document-upload-api-discovery-aug28.md` — Document upload endpoint returns HTML instead of JSON; correct API format unknown; research-broadcaster blocked.
- `references/sbos-goal-lifecycle.md` — Goal→project→task→execute pipeline
- `references/agent-health-monitoring-status.md` — Agent health check protocol
- `references/master-health-check-pattern.md` — Mode-aware health check, 13 runs/week, SBOS storage
- `references/cross-vp-huddle-system.md` — Cross-VP huddle system with Enrichment Specialist anchor
- `references/revenue-scan-queries.md` — 4x daily revenue scan: actual schemas, working queries, column-name pitfalls for all 5 surfaces (marketplace, deal_pipeline, crypto, content, keywords) plus knowledge_bridge and huddle schedule — use THIS when running the scan, not assumptions
- `references/revenue-verification-pattern.md` — Aug 30: how to verify revenue before wiring to goals. Source tables > summary tables. DealsDesk false-revenue incident documented.
- `references/weekly-penny-morpheus-review.md` — Weekly Penny/Morpheus capability & capacity review (Monday cron): odd weeks = capacity check, even weeks = new capability discovery. Includes full runbook, file locations, pattern recognition guide, and pitfall notes.
- `references/sbos-task-pipeline-bug-aug30.md` — Task pipeline bug: `create_tasks.py` was inserting to wrong table The cron prompt's instructions point at `leads_db.successbrian_outbox` with columns `text`/`sent_at`/`status` that DO NOT EXIST — use the real schema (ecosystem_central.successbrian_outbox with `message_text`/`telegram_message_id`; ecosystem_central.public.deal_pipeline; ecosystem_central.intel_buffer) instead. Includes ready-to-run SQL, Redis push pattern, output template, and 4hr_sweep stall detection.
- `references/a2a-message-delivery-verification.md` — **Aug 30 2026**: A2A message INSERT failed silently (FK topic, sequence perms). Verified working INSERT pattern using explicit `MAX(id)+1` and valid topic FK values ('intel', 'tasks', 'alerts', 'fleet-status'). Pre-run script claiming "A2A sent" ≠ actual delivery — always query the DB.
- `references/deal-desk-daily-sweep-verification-aug30.md` — Aug 30 2026 verification: pre-run output discrepancies (active=903 vs actual=1010), correct `status='active'` vs `archived=false` distinction, valid A2A topic list, price history freshness state, 9 stub profiles confirmed harmless.
- `references/price-historian-sweep-reference.md` — Aug 30 2026: confirmed `sourcing_price_history` schema (no `current_price`/`last_source` columns), rate-limited SKUs, freshness thresholds, `price_snapshot_log` schema.

- [Meghan Bridge & Outbox Architecture (Aug 28)](references/meghan-bridge-and-outbox-architecture-aug28.md) — Three-stage Meghan decision flow (intel_buffer → Redis → Telegram); why PostgreSQL outbox queries always return 0 for Meghan; correct Redis-based health check; successbrian-svc daemon details; MSV throughput monitor design flaw (exit-code-1 on below-target); systemd failed session cleanup
- [huddle-management-critical-findings-aug28.md](references/huddle-management-critical-findings-aug28.md) — **Aug 28 2026**: Critical findings from Huddle Management System scan + agenda + deep diagnostic. Resolution velocity = 0/week; 2 HIGH-priority requests from Aug 16 (282h old) invisible to 48h agenda window; 0 agreements extracted ALL-TIME (TUI parsing failure); timeout-empty huddles counted as satisfied; 5 followups pending 4-9 days never actioned; recent huddles misaligned with priorities. Includes diagnostic queries and recommended fixes.
- [cron-script-path-mismatch-fix.md](references/cron-script-path-mismatch-fix.md) — Cron job fails with "Script not found" because config points to wrong path. Fix: symlink from expected path to actual script location. 30-second fix, zero downtime. Real example: `altair-research-broadcaster` unblocked (45 research ideas/cycle).
- [arbitrage-scout-cron-broken-sql.md](references/arbitrage-scout-cron-broken-sql.md) — Arbitrage-scout 3 cron jobs (8am/12pm/4pm) dormant since Jul 11. Prompts reference `altair.hardware_prices` and `altair.hardware_targets` — NEITHER EXISTS. Actual pricing in `public.hardware_daily_prices` (stale since Aug 22). Gateway also not running.

- [question-engine-bridge-gotcha-aug30.md](references/question-engine-bridge-gotcha-aug30.md) — Aug 30 2026: Cron jobs and skills writing to dead `altair.question_engine` while router reads `ecosystem_central.public.questions`. 3 rows migrated, 4 cron prompts + 5 skill docs fixed, old table dropped.

- [Meghan Bridge & Outbox Architecture (Aug 28)](references/meghan-bridge-and-outbox-architecture-aug28.md) — Three-stage Meghan decision flow (intel_buffer → Redis → Telegram); why PostgreSQL outbox queries always return 0 for Meghan; correct Redis-based health check; successbrian-svc daemon details; MSV throughput monitor design flaw (exit-code-1 on below-target); systemd failed session cleanup
- `references/grok-bot-and-agent-harness-landscape.md` — Grok Bot (xAI) vs Paperclip vs SBOS three-way scorecard, the build-not-adopt decision, and the 3 governance gaps to build next (budget governor, audit table, org chart RBAC). Use when evaluating "should we adopt X harness or build into SBOS".
- `references/outreach-tracking-architecture.md` — Aug 30: outreach tracking schema (campaigns/metrics/agents), tracking service API, how to add a campaign, dashboard views, monitor script
- `references/hermes-state-db-corruption-fix.md` — Aug 30: Hermes gateway state.db corruption symptoms, fix procedure, known patterns (oliabo-edina 21GB, altair 9.3GB), prevention
- `references/cron-30-aug30-session-findings.md` — Aug 30 :30 analysis session: SQL ORDER BY alias pitfall, AnythingLLM API broken state (0 workspaces, 0 API keys), DealsDesk rate-limit detection pattern, Ollama load culprit, empty scraper_heartbeats monitoring gap
- `references/cron-30-aug31-session-findings.md` — Aug 31 :30 analysis session: Meghan topology change, flip_deals schema, marketplace_listings schema, real_estate_deals location, people_unified schema split, find→flip gap systemic finding, load 44.78 baseline, successbrian-svc healthy, AnythingLLM port confusion, :31 quick-check sequence.
- `references/cron-30-sep01-session-findings.md` — Sep 01 :30 analysis session: successbrian-svc dead + bridge scripts delivering, Meghan confirmed, DealsDesk silent failure (exit code 1 in 13s), real-estate-lead orphan process, CPU load 37.89 legitimate, AnythingLLM service up but API dead, outbox query corrections.
- `references/cron-30-sep09-session-findings.md` — Sep 09 :30 analysis session (cron): 459 DealsDesk listings/24h, 99.5% outbox delivery, 1,623 meghan-alpha msgs, DeepSeek API 401 (negative balance), 31Gi swap from Chrome headless, two questions pushed to Brian.
- `references/saturday-deep-dive-sep5-2026-findings.md` — Key findings from Sept 5, 2026 Saturday Deep Dive: DealsDesk gateway failure analysis, Oliabo source staleness patterns, CPU load diagnosis, A2A hub connectivity issues, and specific remediation steps for infrastructure hardening.
- `references/sunday-mega-drive-pattern.md` — Sunday Mega Drive Gemini collaboration pattern: 8 rounds with 45-min gaps + 4hr autonomous ingest, round numbering state, question compilation sources, broadcast infrastructure, integration with ecosystem orchestration.

- `references/serendipity-pipeline-verification.md` — End-to-end verification procedure and cron setup for the serendipity capture + mini deep-dig pipeline (serendipity_capture → serendipity_scheduler → mini_deep_dig_runner → ecosystem_integration). Documents the missing cron entries that were installed, the DEEP/SHALLOW mode scheduling pattern, and operational pitfalls (revenue assessment false negatives, extractor LLM stub, A2A param mismatch).
