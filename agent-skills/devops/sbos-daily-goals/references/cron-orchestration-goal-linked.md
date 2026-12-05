# Cron Orchestration — Goal-Linked Architecture Reference

**Created:** 2026-08-31
**Source:** Cron inventory audit + Goal hierarchy Q&A session with Brian
**Related:** agent-ecosystem workspace docs `cron-inventory-audit-2026-08-31`, `cron-goal-hierarchy-2026-08-31`

---

## 1. FULL AUDIT SUMMARY (Aug 31, 2026)

### Inventory: 277 total cron jobs
| Source | Count | Active | Paused | Erroring | Never Ran |
|--------|-------|--------|--------|----------|-----------|
| Hermes altair profile | 252 | 228 | 24 | 29 | 9 |
| /etc/cron.d/ (system) | 25 | 25 | 0 | 0 | 0 |

### 29 Silent Failures (active but erroring every cycle)
| Job | Schedule | Type |
|-----|----------|------|
| daily_lead_retention_cross_sell | daily 9am | Lead enrichment |
| serendipity-daily-brief | daily 7am | Research |
| serendipity-daily-comparison | daily 23:59 | Research |
| serendipity-ecosystem-integration | every 2h | Research |
| Canonical Hash Backfill | every 30m | Data integrity |
| librarian | every 2h | Knowledge |
| skill-discovery-daily | daily 5am | Research |
| search-quality-aggregator | daily 2am | SEO |
| search-quality-report | daily 8am | SEO |
| seo-shift-3am | weekdays 3:05am | Content |
| coin-promoter-scout | daily 6am | Lead gen |
| altair-deep-research-daily | daily 6am | Research |
| altair-intel-scraper | every 4h | Research |
| altair-fleet-research-hook | every 5m | Research |
| altair-cross-system-broadcaster | every 5m | Broadcast |
| altair-question-loop | every 15m | Knowledge |
| altair-research-broadcaster | every 15m | Broadcast |
| summit-monday-execution | Mondays 1pm | Summit |
| dead-mlm-dream-8am | daily 7:50am | Content |
| telemetry-daily-summary | every 24h | Monitoring |
| altair-dev-1pm | weekdays 1pm | Dev |

### 9 Dead-but-Enabled (never ran)
| Job | Schedule | Status |
|-----|----------|--------|
| SBOS Daily Goal Push | daily 7am | enabled, never ran |
| SBOS Auto-Huddle | daily 8/11pm | enabled, never ran |
| SBOS Outreach Monitor | daily 8am | enabled, never ran |
| altair-summit-week-aggregator | Fridays 11pm | enabled, never ran |
| summit-output-pipeline | Saturdays 1:30pm | enabled, never ran |
| real-estate-phase2-wave-tue | Tuesdays | enabled, never ran |
| Penny/Morpheus weekly | Mondays 8am | enabled, last Aug 24 |

### Collision Hotspots
| Time | Jobs Colliding | Resource Risk |
|------|----------------|---------------|
| 02:00-02:07 | 8 night-shift agents | High (all LLM calls) |
| 04:00-04:50 Sat | 17 *-saturday-prep | High (DB writes) |
| 07:30 | 5 jobs at minute 30 | Medium |
| 08:00 | 5 jobs at minute 0 | Medium |

### Duplicate/Overlapping Logic
| Job A | Job B | Issue |
|-------|-------|-------|
| gotbackup-heartbeat (15m) | ai-scout (2h) | Both lead gen |
| dealsdesk-grade-infra (2h) | dealsdesk-grade-infra-local (6h) | Same job, 2 schedules |
| altair-research-broadcaster | altair-research-broadcaster | LISTED TWICE |
| real-estate-phase2-wave (Mon) | real-estate-phase2-wave-tue (Tue) | Sequential, merge |
| saturday-deliberation-gate | saturday-deliberation-hourly | Same purpose |

---

## 2. GOAL HIERARCHY (Confirmed)

### Group Goals (TrafficStreemz Funnel)
| Goal ID | Daily | Monthly | Unit | Priority |
|---------|-------|---------|------|----------|
| ts-leads | 20 | 600 | leads | 1 |
| ght-buyers | 4 | 120 | signups | 1 |
| cfcrm-trials | 4 | 120 | trials | 2 |

### Brian's Personal Goals
| Goal ID | Daily | Monthly | Unit | Priority | Revenue |
|---------|-------|---------|------|----------|---------|
| oliabo | 1 | 30 | signups | 1 | $3,300 MRR |
| gotbackup | 2 | 60 | signups | 1 | Binary volume |
| dealsdesk | $333 | $10,000 | net $ | 1 | Flipping |

### Funnel Path (CORRECTED)
```
Lead (20/day, 600/mo)
  → GHT Purchase REQUIRED ($25 or $125/mo) — 20% conversion = 120/mo
    → ContactFlowCRM Free Trial (Brian's hook) — 120/mo
      ↓
    GBU / Oliabo wrapped (group-wide, not all Brian's personal)
```

---

## 3. DATABASE SCHEMA (ecosystem_central.sbos)

```sql
-- 1. Goal registry with targets
CREATE TABLE sbos.daily_goals (
  goal_id         text PRIMARY KEY,
  goal_name       text NOT NULL,
  daily_target    numeric NOT NULL,
  monthly_target  numeric NOT NULL,
  unit            text NOT NULL,
  priority        int NOT NULL DEFAULT 1,  -- 1=must, 2=should, 3=best-effort
  owner_agent     text NOT NULL,
  is_group_goal   boolean DEFAULT false,
  created_at      timestamptz DEFAULT now(),
  updated_at      timestamptz DEFAULT now()
);

-- 2. Daily actuals with auto hit/miss
CREATE TABLE sbos.daily_goal_status (
  date            date NOT NULL,
  goal_id         text REFERENCES sbos.daily_goals(goal_id),
  actual_value    numeric DEFAULT 0,
  hit_status      boolean GENERATED ALWAYS AS (
    actual_value >= (
      SELECT daily_target FROM sbos.daily_goals 
      WHERE goal_id = sbos.daily_goal_status.goal_id
    )
  ) STORED,
  blockers        jsonb DEFAULT '[]'::jsonb,
  evaluated_at    timestamptz,
  PRIMARY KEY (date, goal_id)
);

-- 3. Job registry linked to goals
CREATE TABLE sbos.cron_jobs (
  id              serial PRIMARY KEY,
  name            text UNIQUE NOT NULL,
  goal_cluster    text REFERENCES sbos.daily_goals(goal_id),
  schedule_expr   text NOT NULL,  -- cron or interval
  fallback_windows jsonb DEFAULT '[]'::jsonb,  -- [{"start":"14:00","end":"16:00"}]
  priority        int NOT NULL DEFAULT 1,  -- 1=must-run-daily, 2=should, 3=best-effort
  load_weight     int DEFAULT 1,
  owner_agent     text NOT NULL,
  command         text NOT NULL,
  enabled         boolean DEFAULT true,
  healthchecks_slug text UNIQUE,
  created_at      timestamptz DEFAULT now(),
  updated_at      timestamptz DEFAULT now()
);

-- 4. Execution history with performance metrics
CREATE TABLE sbos.cron_runs (
  id              bigserial PRIMARY KEY,
  job_id          int REFERENCES sbos.cron_jobs(id),
  scheduled_at    timestamptz NOT NULL,
  started_at      timestamptz,
  finished_at     timestamptz,
  exit_code       int,
  output_bytes    int,
  produced_metric jsonb,  -- e.g., {"leads": 12, "signups": 1, "trials": 0}
  error_text      text,
  ping_status     text,   -- 'start', 'success', 'fail'
  created_at      timestamptz DEFAULT now()
);

-- Indexes
CREATE INDEX idx_cron_jobs_goal ON sbos.cron_jobs(goal_cluster);
CREATE INDEX idx_cron_runs_job ON sbos.cron_runs(job_id);
CREATE INDEX idx_cron_runs_date ON sbos.cron_runs(scheduled_at);
CREATE INDEX idx_goal_status_date ON sbos.daily_goal_status(date);
```

---

## 4. JOB-TO-GOAL MAPPING (Priority 1 — ~15 jobs)

### Oliabo Signups (goal: oliabo)
| Job | Schedule | Fallback | Role |
|-----|----------|----------|------|
| ai-scout | */2 * * * * | 14:00, 20:00 | Lead discovery |
| general-scout | 24 */2 * * * | 14:00, 20:00 | Lead discovery |
| blog-lead-scout | 8 */2 * * * | 14:00, 20:00 | Lead discovery |
| outreach-trafficstreemz | 0 8,9 * * * | 14:00, 20:00 | Outreach send |
| outreach-drjerryzoom | 0 9,10 * * * | 14:00, 20:00 | Outreach send |
| outreach-oliabo-edina | 0 10,11 * * * | 14:00, 20:00 | Outreach send |
| oliabo-night-shift-3am | 3 * * 1-5 | 14:00 | Enrichment |
| vera-gemini-worker | */3 * * * * | 14:00 | Enrichment |

### Got Backup Signups (goal: gotbackup)
| Job | Schedule | Fallback | Role |
|-----|----------|----------|------|
| gotbackup-heartbeat | */15 * * * * | 14:00, 20:00 | Lead cycle |
| general-scout | 24 */2 * * * | 14:00 | Shared lead gen |

### DealsDesk Net Profit (goal: dealsdesk)
| Job | Schedule | Fallback | Role |
|-----|----------|----------|------|
| dealsdesk-night-shift-3am | 3 * * 1-5 | 14:00 | Sourcing |
| dealsdesk-grade-infra | */2 * * * * | 14:00 | Grading |
| dealsdesk-infra-sourcing | */6 * * * * | 14:00 | Sourcing |
| dealsdesk-infra-ranker | 15,45 * * * * | 14:00 | Ranking |
| dealsdesk-flip-engine | 0 6,18 * * * | 14:00 | Flipping |
| dealsdesk-daily-sweep | 0 6 * * * | 14:00 | Daily cycle |

### TrafficStreemz Leads (goal: ts-leads)
| Job | Schedule | Fallback | Role |
|-----|----------|----------|------|
| trafficstreemz_heartbeat | */2 * * * * | N/A | A2A registration |
| sbos-outreach-campaigns | 0 8,9,10,11 * * * | 14:00, 20:00 | Outreach |
| searxng-collaboration-monitor | */2 * * * * | N/A | Pipeline status |

### GHT Buyers (goal: ght-buyers)
| Job | Schedule | Fallback | Role |
|-----|----------|----------|------|
| Same as ts-leads | — | — | Funnel feeds GHT |

---

## 5. FALLBACK WINDOW PATTERNS

| Job Category | Primary Slot | Fallback 1 | Fallback 2 | Notes |
|--------------|--------------|------------|------------|-------|
| Lead Gen / Outreach | 7:00 AM CT | 2:00 PM CT | 8:00 PM CT | Must hit daily target |
| Enrichment / Grading | 3:00 AM CT | 2:00 PM CT | 8:00 PM CT | Priority 1 only |
| Continuous (heartbeat) | N/A | N/A | N/A | No fallback needed |
| Dream/Research/Prep | Scheduled | Alert only | — | Priority 2/3 |

### Implementation Rule
- Priority 1 jobs: orchestrator GUARANTEES ≥1 run/day
- If primary slot misses (exit_code ≠ 0 OR no start), auto-retry in fallback 1
- If fallback 1 misses, auto-retry in fallback 2
- If all miss: alert via knowledge_bridge, write to daily_goal_status blockers

---

## 6. HEALTHCHECKS.IO INTEGRATION

### Deployment
```yaml
# docker-compose.yml for K11
services:
  healthchecks:
    image: healthchecks/healthchecks:latest
    ports: ["3001:8000"]
    environment:
      - DEBUG=False
      - ALLOWED_HOSTS=k11-alpha,localhost
      - DEFAULT_FROM_EMAIL=alerts@successbrian.com
      - EMAIL_HOST=smtp.gmail.com
      - EMAIL_PORT=587
      - EMAIL_USE_TLS=True
    volumes:
      - healthchecks_data:/data
```

### Per-Job Ping Wrapper
```bash
# Wrapper script: /home/successbrian/scripts/ping_wrapper.sh
#!/bin/bash
SLUG=$1
CMD=$2

curl -fsS -m 10 --retry 2 "http://k11:3001/ping/${SLUG}/start" || true
eval "$CMD"
EXIT=$?
curl -fsS -m 10 --retry 2 "http://k11:3001/ping/${SLUG}/${EXIT}" || true
exit $EXIT
```

### Check Configuration (per job in cron_jobs table)
```json
{
  "healthchecks_slug": "ts-leads-outreach-0800",
  "grace_period": "2h",
  "channels": ["telegram", "email"],
  "alert_after_missed_pings": 1
}
```

---

## 7. MIGRATION PLAN

| Phase | Scope | Key Actions | Target |
|-------|-------|-------------|--------|
| **1** | Visibility | Deploy Healthchecks, add pings to top 15 priority-1 jobs | Week 1 |
| **2** | Core Engine | Create sbos tables, build orchestrator, migrate priority-1 jobs | Week 2 |
| **3** | Evaluation | 4pm CT daily goal check, knowledge_bridge alerts | Week 2 |
| **4** | Expand | Migrate priority-2 (weekly/research/monitoring) | Week 3 |
| **5** | Cleanup | Archive/kill 200+ dead/duplicate/paused jobs | Week 3-4 |

### Kill List (confirmed safe)
- 13 paused jobs with reason "migrated to system cron" → delete from Hermes
- gundry-followers-dream-* → dead thesis (Sipology failed)
- knowledge-sync-5pm, 6am-push → migrated
- bridge-routed-to-tasks → paused Aug 27
- scout-health-check, searxng-collaboration-monitor, dealsdesk-improve-cycle → duplicates
- 9 dead-but-enabled → disable
- 18 silent failures → fix or kill after review

---

## 8. DAILY GOAL QUERIES (Production Attribution)

### Oliabo Signups Today
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE signup_date = CURRENT_DATE AND subscription_status = 'active';
```

### Got Backup Signups Today
```sql
SELECT COUNT(*) FROM gotbackup.signups 
WHERE signup_date = CURRENT_DATE AND sponsor_id = 'brian-personal';
```

### DealsDesk Net Profit Today
```sql
SELECT COALESCE(SUM(net_profit), 0) FROM ecosystem_central.pallet_flips 
WHERE sold_date = CURRENT_DATE AND archived = false;
```

### TrafficStreemz Leads Today
```sql
SELECT COUNT(*) FROM trafficstreemz.leads 
WHERE created_at::date = CURRENT_DATE;
```

### GHT Buyers Today
```sql
SELECT COUNT(*) FROM trafficstreemz.ght_purchases 
WHERE purchase_date = CURRENT_DATE;
```

### CFCRM Trials Today
```sql
SELECT COUNT(*) FROM contactflowcrm.trials 
WHERE trial_start_date = CURRENT_DATE;
```

---

## 9. WORKSPACE 8 HYGIENE NOTES

**Current state:** 124 documents, ~119 stale (Feb-May 2026, metadata={})
- **Archive stale** to `stale-archive` workspace
- **Keep current** in agent-ecosystem:
  - 3 overview docs (UPDATE)
  - Council charter (keep)
  - Our 2 cron docs (keep)
  - A2A registry (CREATE)
  - Hardware fleet (CREATE)
  - Revenue attribution queries (CREATE)
  - Model fleet + fallbacks (CREATE)
  - DB schema ref (CREATE)
  - Cron orchestrator spec (CREATE)
- **Use workspace 14 (sbos-tools-services)** for SBOS operational docs

---

## 10. SESSION ARTIFACTS PUSHED TO ANYTHINGLLM

| Workspace | Doc ID | Purpose |
|-----------|--------|---------|
| agent-ecosystem | cron-inventory-audit-2026-08-31 | Full 277-job audit |
| sbos-tools-services | sbos-cron-orchestrator-spec-2026-08-31 | Orchestrator spec |
| agent-ecosystem | cron-goal-hierarchy-2026-08-31 | Goal hierarchy + funnel |
| knowledge_bridge | (broadcast) | Fleet-wide notification |

---

**Next Step:** Build Phase 1 (Healthchecks deploy + pings) or Phase 2 (tables + orchestrator)?