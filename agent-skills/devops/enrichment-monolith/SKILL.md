---
name: enrichment-monolith
category: devops
description: '5-min enrichment cycle: health, MSV, holehe, huddles.'
version: 1.0.0
author: altair
tags: [enrichment, monolith, monitoring, msv, holehe, huddles, sbos, autonomous]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Enrichment Monolith — Unified 5-Minute Cycle Health & Intelligence

## Overview
Class-level skill for the **Enrichment Monolith** — a unified, mode-aware 5-minute cycle that consolidates all enrichment pipeline health monitoring, autonomous cross-VP huddles, holehe task generation, MSV performance intelligence, and SBOS status reporting into a single systemd service.

**Trigger:** Runs every 5 minutes via systemd timer. Replaces fragmented cron jobs, separate watchdogs, and manual health checks.

**Owner:** Enrichment Specialist (Altair)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ENRICHMENT MONOLITH                      │
│  5-min cycle • Mode-aware • SBOS-integrated • Self-healing  │
└─────────────────────────────────────────────────────────────┘
         │                    │                    │
         ▼                    ▼                    ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│  MSV PERFORMANCE│ │  HOLEHE TASK    │ │ PIPELINE HEALTH │
│  MONITOR        │ │  GENERATOR      │ │  COLLECTOR      │
│                 │ │                 │ │                 │
│ • msv_lookup    │ │ • Missing tasks │ │ • holehe_enrich │
│ • msv_enrich    │ │ • Failed retries│ │ • vera_enrich   │
│ • Browser workers│ │ • Batch create  │ │ • maigret_enrich│
│ • Stuck detection│ │ • 500/batch     │ │ • Throughput    │
└─────────────────┘ └─────────────────┘ └─────────────────┘
         │                    │                    │
         └────────────────────┼────────────────────┘
                              ▼
                    ┌─────────────────┐
                    │  SBOS INTEGRATION│
                    │                 │
                    │ • pipeline_snapshots │
                    │ • os_agent_status │
                    │ • knowledge_bridge│
                    │ • autonomous huddles│
                    └─────────────────┘
```

---

## Modes (Cycle Types)

| Mode | Schedule | Purpose | Checks |
|------|----------|---------|--------|
| **morning** | Mon-Fri 6:00 | Light infra + pipeline | Core infra + pipeline health |
| **evening** | Mon-Fri 16:30 | Pipeline velocity + deal flow | + deal pipeline + cron recent + systemd |
| **wednesday-am** | Wed 6:00 | Deep infra + model fleet | + Ollama models + model fleet + git |
| **wednesday-pm** | Wed 16:30 | Mid-week pipeline deep-dive | + scout audit |
| **saturday-deep** | Sat 5:00 | Full deep dive + huddle prep | All checks + huddle prep doc |
| **sunday-late** | Sun 00:30 | Pre-Idemia overnight | Light + weekend summary |

**Configured in:** `autonomous_huddle_schedule` table (see references/autonomous_huddle_schedule.sql)

---

## Core Components

### 1. MSV Performance Monitor
Collects real-time MSV pipeline metrics every cycle:

```python
# Key metrics collected per cycle
msv_lookup: {pending, completed_1h, completed_24h, failed, avg_latency_sec}
msv_enrich: {pending, completed_1h, failed}
browser_workers: {total, active_10m, stale_30m}
stuck: {stuck_count, oldest_stuck}
```

**Stuck Detection Logic:**
- `stuck_tasks > 10` → Alert
- `stale_browsers > 5` → Alert  
- `lookup_throughput_zero` + `pending > 1000` → Alert

**Alerts:** Knowledge Bridge (altair + meghan-alpha) + A2A + Telegram

### 2. Holehe Task Generator
Runs every cycle (5 min), creates missing `holehe_enrich` tasks:

```python
# Per cycle logic:
1. Count missing: people with emails but no holehe_enrich task
2. Retry failed (up to 3 retries, checks column existence)
3. Create new tasks in batches of 500
```

**State Management:** Checks `retry_count`, `error_message`, `worker_id` column existence dynamically.

**Service:** `holehe-task-generator.service` (5-min interval, batch 500)

### 3. Autonomous Cross-VP Huddles
Runs per schedule in `autonomous_huddle_schedule`:

```sql
-- 6 VPs, 1x/day on Crew 2 days (Mon/Tue/Thu/Fri 9:00 AM)
enrichment-specialist ↔ {oliabo-lead, gotbackup, real-estate-lead, onetrade, dealsdesk, lynked-up}
```

**Auto-goal generation** if not provided:
- Left agent goal: "Align enrichment pipeline output with {right_domain} targeting"
- Right agent goal: "Provide {right_domain} requirements and feedback"

**Notifications:** Knowledge Bridge (both agents + altair + meghan-alpha)

### 4. Pipeline Health Collector
Aggregates enrichment pipeline status:

```python
holehe: {pending, done_1h, done_24h, failed}
vera: {pending, done_1h}
throughput: {task_type: {status: count}} for all types
```

---

## SBOS Integration

### Tables Written
| Table | Purpose |
|-------|---------|
| `enrichment.pipeline_snapshots` | Cycle snapshots (JSONB) |
| `altair.os_agent_status` | Enrichment Specialist status |
| `altair.knowledge_bridge` | Alerts + huddle intelligence |
| `public.huddle_sessions` | Autonomous huddle records |
| `public.huddle_agreements` | Huddle agreements |
| `public.tasks` | Holehe tasks + MSV tasks |

### Knowledge Bridge Alerts
| Alert Type | Target | Urgency |
|------------|--------|---------|
| MSV Stuck | altair, meghan-alpha, autonomous-huddle | critical/important |
| Cycle Complete | altair | routine |
| Huddle Started | both agents + altair + meghan | routine/important |

---

## Configuration

### Environment Variables
```bash
PG_CONN="host=/var/run/postgresql dbname=people_unified user=successbrian"
EC_CONN="host=localhost dbname=ecosystem_central user=successbrian"
A2A_HUB="http://100.118.196.66:18087/"
CYCLE_INTERVAL=300
BATCH_SIZE=500
```

### Systemd Service
```ini
# /etc/systemd/system/enrichment-monolith.service
[Unit]
Description=Enrichment Monolith — Unified 5-minute cycle
After=network.target postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python /home/successbrian/scripts/enrichment_monolith.py
Restart=always
RestartSec=30
Environment=PG_CONN=...
Environment=CYCLE_INTERVAL=300
Environment=BATCH_SIZE=500

[Install]
WantedBy=multi-user.target
```

### Systemd Timer (Alternative to Internal Sleep)
```ini
# enrichment-monolith.timer
[Unit]
Description=Run enrichment monolith every 5 minutes

[Timer]
OnBootSec=5min
OnUnitActiveSec=5min
Persistent=true

[Install]
WantedBy=timers.target
```

---

## Key Intelligence Patterns

### 1. JSON-Safe Serialization
All datetime/RealDictRow objects converted via `json_safe_dumps()` before KB insert.

### 2. Dynamic Column Detection
Checks `information_schema.columns` before using `retry_count`, `error_message`, `worker_id`.

### 3. Mode-Aware Check Depth
| Mode | MSV | Holehe | Pipeline | Deep Infra | Huddles |
|------|-----|--------|----------|------------|---------|
| morning | ✅ | ✅ | ✅ | ❌ | ❌ |
| evening | ✅ | ✅ | ✅ | ❌ | ❌ |
| wednesday-am | ✅ | ✅ | ✅ | ✅ | ❌ |
| wednesday-pm | ✅ | ✅ | ✅ | ❌ | ✅ |
| saturday-deep | ✅ | ✅ | ✅ | ✅ | ✅ |
| sunday-late | ✅ | ✅ | ✅ | ❌ | ❌ |

### 4. Cost Control
- Together AI blocked for general inference ($3/$7 per 1M for R1)
- Only approved: LoRA fine-tuning, async batch (50% off), LoRA inference
- Auto-revoke keys after TTL (default 4 hours)

### 5. Quality Metrics — THE ANTI-VOLUME TRAP

**The pipeline's #1 failure mode is measuring volume instead of quality.** 28K tasks/day completed means nothing if 80% of enriched people never get an email, 6.7 emails are found for the same person, and zero phones are produced.

**Required quality metrics (compute every cycle alongside throughput):**

```python
quality = {
    "unique_people_enriched": int,       # DISTINCT people, not task count
    "first_time_enrichment_rate": float, # % of tasks targeting never-enriched people
    "conversion_rate": float,            # enriched people with email / total enriched
    "duplication_factor": float,         # emails per enriched person (target: <2.0)
    "phone_find_rate": float,            # enriched people with phone / total
    "blocked_with_reason_pct": float,    # blocked tasks with reason / all blocked
    "re_enrichment_waste_pct": float,   # tasks targeting already-enriched people
}
```

**Alert thresholds:**
- `duplication_factor > 3.0` → CRITICAL: pipeline re-enriching same people
- `conversion_rate < 50%` → WARNING: more than half produce no email
- `phone_find_rate == 0%` → CRITICAL: phone enrichment path dead
- `blocked_with_reason_pct < 10%` → Pipeline running blind — no failure intelligence

The volume dashboard lie: "28K tasks completed today" hides that it may be the same 4K people enriched 7 times each. Always report unique people alongside task count. See `references/pipeline-quality-audit-aug10.md` for the baseline numbers that revealed this crisis.

### 5. Job Ad Scraper for AI Signal Detection

Scrapes job advertisements to detect companies signaling AI tool needs, feeding into company enrichment:

```python
# Per cycle logic (can be mode-aware):
1. Read job ad sources from ecosystem_central.job_ad_sources
2. Scrape recent posts (last 48h) from LinkedIn, Indeed, RemoteOK, company career pages
3. Filter for AI/ML-related keywords: LLM, RAG, fine-tuning, vector DB, LangChain, AutoGen, CrewAI, Hermes, etc.
4. Extract company name and match against ecosystem_central.companies
5. Parse mentioned tech stacks and role seniority (Lead, Manager, Director, etc.)
6. Upsert company signals:
   - ai_hiring_intensity: count of AI-related ads in last 30d
   - ai_tech_stack_mentioned: array of detected technologies
   - ai_roles_detected: array of detected role types
   - last_job_ad_scan: timestamp
7. Trigger vera_enrich tasks for companies with significantly changed signals
```

**Integration:** Can be implemented as an N8N workflow triggered by the enrichment-monolith, with results written directly to the companies table.

**Quality Metrics:** Track unique companies scanned, signal growth rate, and correlation with eventual Vera enrichment throughput.

**Schedule:** Recommended to run in evening and wednesday-pm modes when deal flow and pipeline deep-dive checks are active.

---

## Pipeline Stall Alert Checklist (Pre-Escalation)

Before escalating pipeline stalls to Brian, verify actual state:

```sql
-- 1. Revenue metric source (check production_hourly, not a missing revenue.revenue_hour table)
SELECT metric_value, target_value, hour_bucket
FROM production_hourly
WHERE pipeline_name = 'revenue' AND metric_name = 'revenue_hour'
ORDER BY hour_bucket DESC LIMIT 3;

-- 2. Lead intake aliveness
SELECT max(created_at) as last_lead,
       count(*) FILTER (WHERE created_at > now()-interval '1 hour') as last_hour
FROM lead_scraper.oliabo_leads;

-- 3. SearXNG queue (ecosystem_central, not lead_scraper)
SELECT status, count(*) FROM ecosystem_central.pipeline.searxng_query_queue GROUP BY status;
SELECT max(created_at), count(*) FILTER (WHERE created_at > now()-interval '24 hours') FROM ecosystem_central.pipeline.searxng_query_queue;

-- 4. Vera candidates (requires social_enrich OR maigret_deep completed — both dead)
SELECT count(*) FROM (
    SELECT DISTINCT t.person_id FROM people.tasks t
    WHERE t.task_type IN ('msv_lookup','msv_enrich') AND t.status = 'completed'
      AND EXISTS (SELECT 1 FROM people.tasks t2 WHERE t2.person_id=t.person_id AND t2.task_type IN ('maigret_deep','social_enrich') AND t2.status='completed')
      AND NOT EXISTS (SELECT 1 FROM people.tasks t2 WHERE t2.person_id=t.person_id AND t2.task_type='vera_enrich' AND t2.status IN ('pending','in_progress','completed'))
) x;

-- 5. social_enrich completion (required for vera queue refill)
SELECT status, count(DISTINCT person_id) FROM people.tasks
WHERE task_type = 'social_enrich' GROUP BY status;

-- 6. MSV throughput vs target
SELECT
    count(*) FILTER (WHERE msv_date > now()-interval '1 hour') as msv_last_hour,
    count(*) FILTER (WHERE msv_date > now()-interval '24 hours') as msv_last_24h
FROM people.people WHERE msv_date IS NOT NULL;

-- 7. New people vs enrichment task gap
SELECT source, count(*) FROM people.people
WHERE created_date > now()-interval '24 hours'
GROUP BY source ORDER BY 2 DESC;
```

---

## Pitfalls & Gotchas

| Issue | Solution |
|-------|----------|
| **MSV false "stuck" alarm (FIXED Aug 14 2026)** | `MSVPerformanceMonitor` was measuring the DEAD `msv_lookup` task queue (87.5% cancelled, abandoned) → fired `MSV STUCK` critical alerts every 5 min despite ~540/hr real throughput. Fixed: measure `people.people.msv_date` (direct-write source of truth) via bounded `WHERE msv_date > NOW() - INTERVAL '1 hour'`. Never use `COUNT(*) FILTER (WHERE msv_date IS NOT NULL)` — the FILTER clause forces a 206M-row seq scan (~85s); use a bounded `WHERE` clause to hit `idx_people_msv_date_notnull` (~5s). |
| **Autonomous Huddle Executor never deployed (FIXED Aug 23 2026)** | The executor script was designed to run every 60s via systemd but NO service existed. It ran manually Aug 9 (8 huddles), then stopped. `next_run_at` set to Aug 14 but no executor running. **Fix:** Created `/etc/systemd/system/autonomous-huddle-executor.service` with `Restart=always`, DB credentials via `Environment=`. Also fixed `RealDictCursor` bug: integer columns returned as strings (e.g., `max_rounds` = `"3"`). Cast with `int(sched["max_rounds"])`. |
| **Pipeline stall anti-pattern: monitoring task completion, not data flow** | Recurring failure mode (Aug 26 MSV, Aug 31 multi-system). Monitor may report "healthy" while writes are silently dropped. The fix: every pipeline stage needs a "write-path spot-check" counting actual INSERTs to downstream tables — not task transitions, not exit codes. See `references/pipeline-stall-patterns-aug31.md`. |
| **Revenue alert config referenced wrong table** | `revenue.revenue_hour` table doesn't exist. The actual source is a row in `production_hourly` where `pipeline_name='revenue'` and `metric_name='revenue_hour'`. |
| **Vera queue unfillable — candidate gate requires dead enrichment path** | `queue_vera_tasks.py` requires `social_enrich` OR `maigret_deep` completed. As of Aug 31: `social_enrich` has 304 pending but 0 completed; `maigret_deep` has 13 completed. Vera cycles exit with "no_pending_vera_tasks" indefinitely. |
| **general_scout_deploy.py doesn't feed pipeline queue** | The script runs searches and counts hits but never writes to `pipeline.searxng_query_queue`. Hits are lost. |
| **Discovery swarm creates people.people rows without enrichment tasks** | `people_discovery_swarm.service` adds ~10K people/hour to `people.people` but creates no tasks in `people.tasks`. The bridge is missing. |
| `RealDictRow` not serializable | Treat as dict in serializer |
| `updated_at` column missing in tasks | Use `created_at` for staleness checks |
| `os_agent_status` schema mismatch | Use `ecosystem` + `agent_name` not `agent` |
| Sequence permission denied | `GRANT USAGE ON SEQUENCE ... TO successbrian` |
| Schema permission denied | `GRANT USAGE ON SCHEMA enrichment TO successbrian` |
| Together AI rate limits | Use batch API (50% off), never direct inference |
| Groq rate limits | 30 RPM — limiter at 28 RPM with 2s spacing |
| Email contactability gap at ingestion | Email validation must be first-class filter at ingestion, not afterthought. Got Backup: 71% of 1,351 leads lack emails. Oliabo: 265 verified leads, zero emails sent. Lead-capture: 58,657 valid emails but outreach shut 20 days. Pipeline must validate email at lead capture, not enrich later. |

---

## Files in This Skill

```
enrichment-monolith/
├── SKILL.md                           # This file
├── references/
│   ├── autonomous_huddle_schedule.sql  # Schedule table + 7 VPs
│   ├── together_ai_pricing_2026.md   # 2026 pricing reality
│   ├── together_fallback_sop.md       # SOP-TOGETHER-001
│   ├── autonomous_huddle_executor.py  # Huddle executor script
│   ├── enrichment_monolith.py         # Main monolith script
│   ├── msv_performance_monitor.py    # MSV monitoring class
│   ├── holehe_task_generator.py       # Holehe task generator
│   ├── work_queue_router.py           # 2026 routing logic
│   ├── pipeline-quality-audit-aug10.md # Aug 10 2026: volume trap crisis
│   ├── msv-write-path-aug26.md       # Aug 26 2026: MSV write-path silent drop
│   ├── msv-write-path-sep6-2026.md   # Sep 6 2026: MSV write-path partial failure (email OK, relatives/new_people zero)
│   ├── pipeline-stall-patterns-aug31.md # Aug 31 2026: multi-system stall diagnosis
│   └── verification_scripts/
│       ├── verify_monolith.py
│       ├── verify_holehe_generator.py
│       └── verify_autonomous_huddle.py
├── templates/
│   ├── enrichment-monolith.service     # Systemd service
│   ├── enrichment-monolith.timer       # Systemd timer
│   ├── holehe-task-generator.service  # Holehe generator service
│   └── groq_vibe_coding.py           # Web vibe coding client
└── scripts/
    ├── create_together_key.py          # Time-bounded Together keys
    └── json_safe_dumps.py              # Shared serializer
```

---

## Verification Checklist

Run after deployment:

```bash
# 1. Service running
systemctl is-active enrichment-monolith

# 2. Pipeline snapshots written
psql -c "SELECT COUNT(*) FROM enrichment.pipeline_snapshots WHERE cycle > 0;"

# 3. MSV stuck alerts firing
psql -c "SELECT COUNT(*) FROM altair.knowledge_bridge WHERE sender='enrichment-monolith' AND subject='MSV Stuck Alert' AND created_at > NOW() - INTERVAL '10 minutes';"

# 4. Holehe tasks generating
psql -c "SELECT COUNT(*) FROM people.tasks WHERE task_type='holehe_enrich' AND source_group='holehe_task_generator' AND created_at > NOW() - INTERVAL '10 minutes';"

# 5. OS agent status updated
psql -c "SELECT metadata->>'last_cycle', metadata->>'msv_stuck' FROM altair.os_agent_status WHERE agent_name='enrichment-specialist';"

# 6. No JSON errors in logs
journalctl -u enrichment-monolith -n 50 | grep -i "TypeError\|datetime.*JSON"
```

All checks should pass ✅

---

## Related Skills

- `msv-scraper-optimization` — Monitored scrapers, pitfalls documented there
- `free-llm-routing` — LLM backend for monitor
- `ecosystem-orchestration` — Daily rhythm, monitor runs autonomously
- `lyra-auto-healing` — Lyra's watchdog (complementary, runs every 30min)
- `infrastructure-triage` — Manual triage patterns
- `pipeline-monitoring-system` — Pipeline metrics, monitor uses similar DB tables
- `ecosystem-orchestration` — References FreeLLMRouter as primary fallback
- `n8n-workflow-management` — Production tracking system integration (Aug 31 2026)
- `sbos-autonomous-monitor` — Infrastructure-level health checks (6 checks, self-healing)
