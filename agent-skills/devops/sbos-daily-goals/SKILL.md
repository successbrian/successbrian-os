---
name: sbos-daily-goals
description: Track 5 daily goals with fallback windows, 4pm eval.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Daily Goals — Goal-Linked Cron Orchestration

## Purpose

Track Brian's personal and group daily goals as measurable targets. Every cron job maps to a goal cluster. The system guarantees priority-1 jobs run at least once daily with fallback windows, evaluates goal achievement at 4pm CT, and alerts when goals are behind pace.

## Core Principle

**Goals are the ends. Jobs are the means.** The orchestrator doesn't just run jobs — it ensures the RIGHT jobs run to hit the daily targets. If a goal is behind, the orchestrator fires fallback jobs automatically.

## The 6 Daily Goals (Sep 01, 2026 — Live DB State)

| Goal ID | Name | Daily Target | Monthly | Unit | Priority | Owner | Verified Source |
|---------|------|-------------|---------|------|----------|-------|-----------------|
| `oliabo` | Oliabo Signups | 1 | 30 | signups | 1 | oliabo | `public.oliabo_pipelines.enrolled_at >= today` |
| `gotbackup` | Got Backup Signups | 2 | 60 | signups | 1 | gotbackup | **NO SOURCE YET** — needs GotBackup enrollment table |
| `dealsdesk` | DealsDesk Net Profit | $333 | $10,000 | dollars | 1 | dealsdesk | `public.flip_sales.profit sold_at >= today` |
| `ts-leads` | TS Leads to Funnel | 20 | 600 | leads | 1 | trafficstreemz | `successbrian_os.outreach_sends.sent_at >= today` (proxy) |
| `ght-buyers` | GHT Buyers | 4 | 120 | signups | 1 | trafficstreemz | **PROXY** — outreach_sends until GHT conversion events exist |
| `cfcrm-trials` | CFCRM Trial Starts | 4 | 120 | trials | 2 | brian | `public.cfcrm_trials.started_at >= today` |

### Goal Details (from Brian's clarifications)

**Oliabo:** 30 NET NEW signups/month, $110/mo Prima autoship starts IMMEDIATELY. $3,300 MRR added.

**Got Backup:** 60 signups/month @ $9.97/mo = Brian's personal binary MLM volume. No upsell expected. Signup count IS the metric.
- **⚠️ UNVERIFIED SOURCE:** As of Sep 01 2026, no Got Backup enrollment table exists in `ecosystem_central`. Evaluator returns `no_source_yet` and actual=0 until wired.

**DealsDesk:** $10,000/month NET profit (after parts + shipping + eBay fees + refunds). Daily = $333. Time-intensive, NOT easily scalable. Average flip ~$100 net = 3+ flips/day.
- **Verified source:** `public.flip_sales.profit` where `sold_at >= today`

**TrafficStreemz (Group Funnel):**
```
Lead (20/day, 600/mo) 
  → GHT Purchase REQUIRED before trial (20% conversion = 4/day, 120/mo)
    → ContactFlowCRM Trial (Brian's personal project, 4/day)
      ↓
  GBU / Oliabo wrapped (group-wide, not all Brian's personal)
```
- GHT group revenue: 96×$25 + 24×$125 = $5,400/mo (80/20 split assumed)
- Brian's Oliabo/GB goals are SUBSETS of group output, not the whole funnel

**CFCRM Trials:** 4/day = 120/month. This is Brian's "hook" — personal project, not affiliate/MLM.

## Funnel Correction History
- **Initial wrong assumption:** TrafficStreemz leads → trial → GHT
- **Corrected (Aug 31):** Lead → **GHT purchase REQUIRED** → trial
- **Group target update:** 500/mo → 600/mo (20/day) to hit 100+ GHT buyers

## Database Schema (ecosystem_central.sbos)

See `references/cron-orchestration-goal-linked.md` for full schema.

### Tables

1. `daily_goals` — registry of goals with targets
2. `daily_goal_status` — actuals per day, auto-calculated hit/miss
3. `cron_jobs` — every job linked to goal_cluster, priority, fallback windows
4. `cron_runs` — execution history with produced_metric (not just exit code)

## Orchestrator Service

**Runs:** Hermes cron job `635152369be1` at 16:00 CT + systemd timer `sbos-watchdog.timer` every 5 min
**Location:** `/home/successbrian/scripts/sbos_daily_eval.py`
**Logic:**
1. Read enabled goals from `daily_goals`
2. Pull actuals from real DB sources (oliabo_pipelines, flip_sales, cfcrm_trials, outreach_sends)
3. Calculate pace_pct, hit_miss, time-aware status
4. Write to `daily_goal_status` with ON CONFLICT upsert
5. Alert if behind pace before 4pm

## Fallback Window Pattern (Brian Confirmed)

| Job Type | Primary | Fallback 1 | Fallback 2 |
|----------|---------|------------|------------|
| Outreach / Lead Gen / Enrichment / Grading | 7:00 AM CT | 2:00 PM CT | 8:00 PM CT |
| Continuous (heartbeat, worker) | N/A | N/A | N/A |
| Dream cycles / Research / Prep | Alert only | — | — |

## Healthchecks.io Integration

**Deploy:** Docker on K11, port 3001
- 1 check per job in `cron_jobs`
- Grace period = interval + 10%
- Alert channels: Telegram + email
- Dashboard: `http://k11:3001`

**Per-job wrapper:**
```bash
curl -fsS -m 10 --retry 2 "http://k11:3001/ping/${SLUG}/start"
# ... run actual job ...
curl -fsS -m 10 --retry 2 "http://k11:3001/ping/${SLUG}/${exit_code}"
```

## Job-to-Goal Mapping (Priority 1)

See `references/cron-orchestration-goal-linked.md` for full table (~15 jobs).

## Migration Phases

| Phase | Scope | Timeline | Status |
|-------|-------|----------|--------|
| 1 | Schema + goals + cron_jobs seed | Sep 01 2026 | ✅ Complete |
| 2 | Evaluator script + watchdog + cron | Sep 01 2026 | ✅ Complete |
| 3 | 4pm evaluation + alerts | Sep 01 2026 | ✅ Live |
| 4 | Wire missing sources (Got Backup, GHT) | TBD | ⏳ Pending |
| 5 | Activate outreach campaigns | TBD | ⏳ Pending |
| 6 | Clean ghost tasks | TBD | ⏳ Pending |

## Key Pitfalls

1. **Monitor goals, not jobs** — 277 jobs is noise. 5 daily goals is signal.
2. **Goals FIRST, orchestrator SECOND** — never build infrastructure before writing the goals (Aug 30 cardinal sin).
3. **Fallback only for priority-1** — dream cycles, Saturday prep, deep research get alerts only.
4. **TrafficStreemz = group funnel** — Brian's goals are slices, not the whole.
5. **Healthchecks ping must include produced_metric** — not just "ran".
6. **4pm CT evaluation** — Brian's wake window, before EOD wrapup.
7. **Funnel direction matters** — Lead → GHT (required) → Trial, not Lead → Trial → GHT.
8. **Group vs personal split** — TrafficStreemz is a GROUP funnel; Brian's personal goals (Oliabo 30, GB 60) are SUBSETS, not the whole output.
9. **Stale workspace docs poison the well** — Workspace 8 has 124 docs but 119 are pre-June 2026 with empty metadata. Archive stale, keep only current operational docs.

## Audit Methodology (NEW)
When auditing an existing cron ecosystem:
1. **Inventory everything** — Hermes profile + /etc/cron.d/ + systemd timers
2. **Classify by status** — active / paused / erroring / never-ran
3. **Map to goal clusters** — every job must serve a defined goal
4. **Identify collisions** — same-minute firing across agents (resource contention)
5. **Find duplicates** — same logic, multiple schedules
6. **Find dead-but-enabled** — jobs that never ran but stay scheduled
7. **Quantify the gap** — "what SHOULD run" vs "what DOES run"
8. **Document in AnythingLLM** — workspace 8 for ecosystem, workspace 14 for SBOS tools

## AnythingLLM Workspace Hygiene (NEW)
Workspace 8 (agent-ecosystem) currently has 124 docs, ~119 stale (Feb-May 2026):
- **Archive stale to `stale-archive` workspace** — keep history, clear signal
- **Keep current in agent-ecosystem:**
  - 3 overview docs (UPDATE with current state)
  - Council charter (keep)
  - Our 2 new cron docs
  - A2A agent registry (CREATE)
  - Hardware fleet inventory (CREATE)
  - Revenue attribution queries (CREATE)
  - Model fleet + fallback chains (CREATE)
  - Database schema reference (CREATE)
  - Current cron orchestrator spec (CREATE)
- **Use workspace 14 (sbos-tools-services)** for SBOS operational docs
- **Always push decisions to AnythingLLM immediately** — don't let them live only in chat

## Related Skills

- `sbos-orchestration` — full SBOS goal→project→task pipeline
- `ecosystem-design-principles` — Build First, Wire Everything, quality gates

## References

- `references/cron-orchestration-goal-linked.md` — Full audit, architecture, migration plan, goal queries, and job-to-goal mapping
- `references/ecosystem-operational-status-2026-08-31.md` — Post-cleanup status, workspace hygiene, and current operational knowledge
- `references/daily-eval-implementation-2026-09-01.md` — Sep 01 2026 build: schema, script, verified sources, bugs fixed, next steps