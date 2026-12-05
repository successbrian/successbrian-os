# Cron Orchestration — Goal-Linked Architecture

## Session Context: Aug 31, 2026

Brian requested: "SBOS to manage all ecosystem-wide cron jobs. Daily goals. Fallback windows. Performance measurement. Audit everything."

---

## The 5 Confirmed Daily Goals

| Goal ID | Goal Name | Daily Target | Monthly | Unit | Priority | Owner Agent |
|---------|-----------|-------------|---------|------|----------|-------------|
| `oliabo` | Oliabo Signups | 1 | 30 | signups | 1 | oliabo |
| `oliabo-rev` | Oliabo Commission | $27.50 | $825 | dollars | 1 | oliabo |
| `gotbackup` | Got Backup Signups | 2 | 60 | signups | 1 | gotbackup |
| `dealsdesk` | DealsDesk Net Profit | $333 | $10,000 | dollars | 1 | dealsdesk |
| `ts-leads` | TS Leads to Funnel | 20 | 600 | leads | 1 | trafficstreemz |
| `ght-buyers` | GHT Buyers | 4 | 120 | signups | 1 | trafficstreemz |
| `cfcrm-trials` | CFCRM Trial Starts | 4 | 120 | trials | 2 | brian |

### Oliabo Revenue Correction (Aug 31, 2026)

**Prev assumption:** 30 signups @ $110/mo = $3,300 MRR (WRONG)
**Verified truth:** 25% lifetime commission on personally referred sales
- Daily commission target: $27.50 (30 x $110 x 25%)
- Monthly commission: $825 (NOT $3,300 MRR)
- Source: OLIABO_OUTREACH_BLUEPRINT.md in AnythingLLM knowledge base

---

## TrafficStreemz Group Funnel (Corrected Path)

**Actual funnel order:**
1. Lead enters TrafficStreemz group funnel
2. **REQUIRED: Buy GHT ($25 or $125/mo)** - gate
3. **GHT buyers get ContactFlowCRM free trial**
4. GBU / Oliabo wrapped alongside (affiliate/MLM layers)

**Group targets (600 leads/mo = 20/day):**
- 600 leads -> 20% conversion -> 120 GHT buyers -> 120 CFCRM trial starts
- GHT tier split: 80/20 assumed (96x$25 + 24x$125 = $5,400/mo group revenue)

---

## Cron Inventory Findings (Aug 31)

- **277 total jobs**: 252 Hermes + 25 system cron
- **21 silently failing**: serendipity-*, librarian, skill-discovery, search-quality, seo-shift, altair-deep-research, altair-intel-scraper, altair-research-broadcaster (x2), summit-monday-execution, dead-mlm-dream-8am
- **9 dead-but-enabled**: SBOS Daily Goal Push, SBOS Auto-Huddle, SBOS Outreach Monitor
- **24 paused**: 13 duplicates of system cron, rest dead theses
- **Night-shift collision**: 8 agents firing minutes 1-7 of same hour

---

## SBOS Tables (ecosystem_central)

```sql
CREATE TABLE sbos.daily_goals (
  goal_id text PRIMARY KEY,
  goal_name text,
  daily_target numeric,
  monthly_target numeric,
  unit text,
  priority int,
  owner_agent text
);

CREATE TABLE sbos.daily_goal_status (
  date date,
  goal_id text REFERENCES sbos.daily_goals(goal_id),
  actual_value numeric DEFAULT 0,
  hit_status boolean,
  evaluated_at timestamptz,
  PRIMARY KEY (date, goal_id)
);

CREATE TABLE sbos.cron_jobs (
  id serial PRIMARY KEY,
  name text UNIQUE,
  goal_cluster text REFERENCES sbos.daily_goals(goal_id),
  schedule_expr text,
  fallback_windows jsonb,
  priority int,
  load_weight int DEFAULT 1,
  owner_agent text,
  command text,
  enabled boolean DEFAULT true,
  healthchecks_slug text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE sbos.cron_runs (
  id bigserial PRIMARY KEY,
  job_id int REFERENCES sbos.cron_jobs(id),
  scheduled_at timestamptz,
  started_at timestamptz,
  finished_at timestamptz,
  exit_code int,
  output_bytes int,
  produced_metric jsonb,
  error_text text,
  ping_status text
);
```

---

## Orchestrator + Fallback Windows

**Fallback pattern (Brian confirmed):**
- Primary: 7:00 AM CT
- Fallback 1: 2:00 PM CT
- Fallback 2: 8:00 PM CT
- At 4pm CT: evaluate all daily goals, alert if behind

---

## Migration Phases

| Phase | Scope | Timeline |
|-------|-------|----------|
| 1 | Healthchecks deploy + 15 priority-1 jobs | Week 1 |
| 2 | Tables + orchestrator + migrate priority-1 | Week 2 |
| 3 | Daily goal evaluation + alerts | Week 2 |
| 4 | Migrate priority-2 (weekly/research) | Week 3 |
| 5 | Kill 200+ dead/duplicate jobs | Week 3-4 |

---

## Workspace 8 Cleanup (Aug 31, 2026)

- Archived 108 stale docs to workspace 16 (ecosystem-archive)
- Kept 22 current docs in agent-ecosystem workspace 8
- Added 7 new operational docs (A2A registry, hardware fleet, model fleet, DB schema, revenue queries, goal hierarchy, Oliabo corr)

---

## Key Pitfalls

1. Don't monitor 277 jobs - monitor the 5 daily goals
2. Don't build orchestrator before goals are written
3. Fallback windows only for priority-1
4. TrafficStreemz is a group funnel - personal goals are slices
5. Oliabo revenue is 25% commission, NOT full MRR (verified Aug 31)
6. Daily goal evaluation at 4pm CT