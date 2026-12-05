---
name: sbos-goal-management
description: SBOS goal mgmt. Brian goals, auto-push missed dates.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Goal Management System

## Trigger
Use when: Brian mentions goals, priorities, planning, "SBOS needs to manage X", or "what should I be working on".

## MODEL FIRST: Brian's world is a GRAPH, not a TREE (locked Sep 2026)

**This is the root cause of months of taxonomy confusion.** Brian's activities are
multi-purpose. Blogging generates leads AND monetizes via affiliate promos. DealsDesk
is an operation (price intel → cheap sourcing → ecosystem builds) AND has potential
side-revenue (pallet/deal flipping). Forcing these into a single-parent tree (one
bucket each) is what kept breaking every hierarchy — and it contaminated AnythingLLM
and the docs with that confusion over months.

When modeling anything: an activity is a NODE with edges to (a) "what it feeds" and
(b) "how it monetizes" — possibly MULTIPLE of each. NEVER ask "is X Revenue or
Operations?" — the answer is often "both." Ask "what does X feed, and how does X make
money?"

Top-level buckets (the true top, not the 11 flat "initiatives"): **Revenue, Operations,
Life.** Operations = the WORK that makes money possible (lead gen via social/blog/video/
email; infrastructure builds; DealsDesk price-intel). Revenue = the money streams fed by
Operations. Life = personal/finite (Rice Creek move). Lead generation lives under
Operations, not Revenue. DealsDesk's PRIMARY function is Operation (price intel for
ecosystem builds); pallet/deal flipping is a gated, secondary side-revenue, not its point.

## GATE-BASED PRIORITY (not hand-set labels)

Priority is DERIVED from named gates, not assigned. Every item carries gates (revenue
gate = needs cashflow first; space gate = needs physical room; compliance gate;
prerequisite-system gate). Priority = unblocked-first, then by leverage. Daily review =
"which gates just opened?" → promote items behind them. Formula: WSJF = Cost of Delay ÷
Duration (CoD = Business Value + Time Criticality + Risk Reduction). Tools that compute
readiness from a dependency DAG: Beads (`br`), Plandeck, Taskwarrior. See
`references/gate-based-priority-research-2026-09.md`.

## Brian's Goals (Authoritative)

1. **TrafficStreemz** — Got Backup + Gotta Have Traffic + Oliabo. Target: $5k/mo by Mar 2027.
2. **Got Backup** — personal sales + team building. Target: $1k/mo by Dec 2026.
3. **Oliabo to $5k/mo** — gate that unlocks Le-Vel + Mountain North. Target: Dec 2026.
4. **DealsDesk** — hardware flips. Active.
5. **Mountain North** — MT/ID/WY plumber dispatch → national. Planning. Target: Jun 2027.
6. **steadyperson.com** — Twin Cities marketplace. Planning.
7. **Le-Vel** — health vertical. BLOCKED by Oliabo gate + corporate compliance.
8. **SBOS Infrastructure** — keep ecosystem running.
9. **SBOS 2.0** — upgrade in progress. Target: Oct 2026.
10. **Run AI Locally** — self-hosted models. Target: Dec 2026.
11. **Sports Betting — Personal Income Research** — legal USA/MN strategies for Brian's personal cashflow. Target: Dec 2026.

Priority: TrafficStreemz/Got Backup/Oliabo > DealsDesk > Mountain North > steadyperson > Sports Betting > Le-Vel (blocked)

## THE Anti-Pattern
**NEVER build ecosystem infrastructure (ecosystem_central.goals, gates, stream mappings) without first confirming it maps to one of the 10 goals above.**

2026-08-30 lesson: Altair spent an hour building gates in ecosystem_central that had nothing to do with Brian's goals. Brian redirected twice: "you are altair" and "those are ecosystem gates I found." Always start from Brian's actual goals list, not from the DB schema.

## Hierarchy — NOW FIVE LEVELS (updated Sep 2026)

As of Sep 2026 there is a level ABOVE goals: `public.initiatives`.

```
INITIATIVE  →  GOAL  →  PROJECT  →  TASK
```

- `public.initiatives` — top-level bets (TrafficStreemz, CryptoStreemz, DealsDesk,
  GotBackup, Rice Creek Move, Vera Pipeline, etc.). Columns include `stream_name`,
  `budget_amount`, `budget_spent`, `budget_period`, `type` (ongoing|finite).
- `public.goals.initiative_id` — links a goal up to its initiative.

**Split-brain warning (verified live Sep 12):** there are TWO parallel goal systems
and they are NOT connected:
- `successbrian_os.sbos_goals` (14 goals) — canonical SBOS list, has NO `initiative_id`.
- `public.goals` (68+ goals) — the OTHER list, HAS `initiative_id` and rolls up into
  `public.initiatives`.

When Brian says "make X a high-priority item in SBOS," FIRST determine which system
is canonical (ask if ambiguous) — do not silently write to one and leave the other.
"SBOS Infrastructure" (goal 17) is `critical` priority but has ZERO projects under it
in `sbos_projects`; the actual infra builds (X79 Node Echo, DL380 installs) are
misfiled under DealsDesk as `at_risk` sourcing projects. Infrastructure builds have
no initiative and no dedicated goal bucket — that is the recurring "builds get lost"
root cause.

## DB Schema (ALL in `successbrian_os` — canonical SBOS tables, moved Aug 30)

```
successbrian_os.sbos_goals         — 10 goals (target_date + days_to_push)
successbrian_os.sbos_projects      — 13 projects under goals
successbrian_os.tasks              — all tasks (goal_id/project_id links to parent tables)
successbrian_os.goal_push_log      — audit trail of date pushes
successbrian_os.v_sbos_dashboard   — read-only view joining all three (Index Only Scan, ~3.5ms)
```

Tables migrated Aug 30 from `altair.sbos_*` to `successbrian_os.*`. Task table
(`successbrian_os.tasks`) already existed — it had 4,524 pending rows from broken
workers. Canonical tasks consolidated from `altair.sbos_tasks` (76 rows migrated).

Schema: id, goal/project/task_name, priority, status, target_date, original_date,
days_to_push (default 3), owner_agent, gate_key, phase, progress_pct,
current_revenue (numeric), current_month_deals (integer),
last_revenue_update (timestamp), notes, timestamps.

Indexes: `idx_sbos_goals_priority`, `idx_sbos_projects_goal_id`, `idx_tasks_goal_id`,
`idx_tasks_status`, `idx_tasks_assigned_to`. All FKs internal to `successbrian_os`.

Revenue columns (`current_revenue`, `current_month_deals`) added Aug 30. Revenue sync
script (`sbos_revenue_sync.py`, 6am CT) is PAUSED — no actual revenue exists yet for any
goal. Do NOT fabricate or estimate revenue. Only populate `current_revenue` when there
is a verifiable source (money_flow rows, Stripe payout, affiliate API, etc.).
Brian confirmed Aug 30: DealsDesk has zero flips sold; Oliabo and Got Backup have no sales.

### money_flow is polluted with $0.00 placeholder rows (verified Sep 12)

`public.money_flow` can contain thousands of rows with `amount = 0.00` and
`description = 'Pipeline attribution: <stream>'` plus fake IDs (`aff_456`, `aff_123`).
A naive `SUM(amount)` returns a phantom total (e.g. "$5,703") that is actually the
sum of zero-dollar placeholders — NOT real revenue. **Always compute revenue as
`SUM(amount) WHERE amount > 0`**, and if that is NULL/0, report "no real revenue."
Never quote the polluted sum as if money flowed. Same trap for "deals sold": verify
a real `sold_at` / `amount > 0` exists rather than trusting a status string.

Status: planning | active | in_progress | at_risk | blocked | completed | cancelled
Priority: critical | high | medium | low

## Task Table Anti-Patterns (Aug 30 — from live debugging)

**NEVER let tasks pile up without a maintenance loop.** A broken cron or worker can
generate thousands of tasks per hour with no completion path. Symptoms:
- `successbrian_os.tasks` shows thousands of pending tasks all from one worker
- Worker creates tasks but never marks them done

**The Poison Cron pattern:** `financial/create_tasks.py` had an empty LLM API key
and no completion path. Ran 6x/day, generated 100 garbage tasks per run = 4,500+
pending tasks in one day. Every script that batch-creates tasks MUST verify its
LLM is configured and has a completion loop before activating.

**The Broken Worker pattern:** `oliabo-lead` and `meghan-fixer-1` created tasks
but had no completion loop. 4,226 tasks accumulated in one day. Workers without
a corresponding "mark done" path are not safe to write tasks.

**The Self-Spam pattern (Lyra Aug 30):** An agent's heartbeat or cron can
generate a flood of "Execute: [self-generated task]" entries at ~1/min, all
pending, none completed. Same root cause as the poison cron — no completion path.
Archive with `UPDATE successbrian_os.tasks SET status='archived' WHERE assigned_to='lyra'
AND status='pending' AND created_at < NOW() - INTERVAL '30 minutes';` and find the
offending script. Pattern: tasks appear in bursts of identical titles, every ~30-60 seconds.

**The Table Explosion pattern:** Multiple schemas writing to `tasks` with no
central owner. When consolidating, pick ONE canonical table (Brian chose
`successbrian_os.tasks`) and migrate all SBOS tasks there, then update all
writers to use the new location. Verify all schemas: `SELECT table_schema, table_name
FROM information_schema.tables WHERE table_name = 'tasks'`.

**Fix:** `sbos_task_maintenance.py` (daily 3am) archives stale pending tasks and
deletes old completed rows. `sbos_push.py` (7am) pushes overdue entities. Both
reference `successbrian_os.tasks` only.

## Other Task Tables (NOT SBOS-managed)

| Schema | Table | Used by |
|---|---|---|
| public | tasks | research_engine, project_harness, ecosystem_integration |
| pipeline | tasks | pipeline-specific workers |
| dealsdesk | tasks | dealsdesk agents |
| altair | question_engine | question routing (owned by postgres, cannot move) |

These are operational tables — SBOS does NOT manage them. They are not
`successbrian_os` schema and should not be confused with the SBOS canonical task table.

## Auto-Push
Daily cron 5c189955e73a (7am CT) runs `sbos_push.py`. Any entity with target_date < today gets pushed forward by days_to_push and marked at_risk. Brian's rule: "if completion dates get missed, all tasks and goals need to be pushed down the line."

## Outreach Campaign Tracking System (Aug 30)

### Schema — all in `successbrian_os`

```
outreach_campaign_registry  — campaign definitions (key, name, goal_id, targets)
outreach_sends            — one row per send (live log, written by tracking service)
outreach_daily_metrics    — aggregated daily metrics per campaign
outreach_agents           — agent ↔ campaign assignments + roles
v_outreach_dashboard      — read-only view joining all four tables
```

`public.email_recipients` is still written by the tracking service as a secondary record.
`public.link_click_events` is written for click-through tracking.

### Campaigns registered (Aug 30)

| campaign_key | outreach.campaigns id | registry id | goal | target/day | status |
|---|---|---|---|---|---|
| oliabo-edina | 3 | 1 | Oliabo $5k/mo | 450 | draft |
| trafficstreemz | 1 | 3 | TrafficStreemz Revenue | 900 | draft |
| drjerryzoom | 2 | 4 | Dr. Jerry Zoom Outreach | 900 | draft |
| gotbackup | — | 2 | Got Backup Revenue | 50 | draft |

**Two separate ID systems — NEVER confuse them:**
- `outreach.campaigns.id` (1/2/3): local send-queue IDs used by `outreach_sender.py`
- `successbrian_os.outreach_campaign_registry.id` (1/3/4): SBOS campaign registry IDs used by `outreach_sends`, `outreach_daily_metrics`, and the dashboard
- Mapping: `{1: 3, 2: 4, 3: 1}` (outreach.campaigns.id → registry.id)
- `outreach_sender.py` uses `CAMPAIGN_REGISTRY_ID` dict + `_REGISTRY_CACHE` + DB lookup to resolve the correct registry id per send

### outreach_sender.py — canonical multi-campaign send system

Location: `/home/successbrian/scripts/outreach_sender.py`

Architecture:
- Pulls from `people.people` (524K with email in people_unified)
- Warmup ramp: starts at 50/day, +50/day until hitting `daily_limit`
- Sends via SMTP (Gmail: smtp.gmail.com:465, user=successbrian.vault@gmail.com)
- After each send: calls `track_sbos_send(campaign_id, person_id, email, first_name, last_name)`
- `track_sbos_send`: resolves registry id via `_REGISTRY_CACHE` → POSTs to tracking service
- Campaign must be `status='active'` in `outreach.campaigns` to send

System cron ( `/etc/cron.d/sbos-outreach-campaigns` ):
```
8am  select --campaign 1 (TrafficStreemz 900)
9am  send --campaign 1 + select --campaign 2 (DrJerryZoom 900)
10am send --campaign 2 + select --campaign 3 (OliaboEdina 450)
11am send --campaign 3
```

Activation: flip `status='draft'` → `status='active'` in `outreach.campaigns`. NOTHING sends until active.

Key files:
- `outreach_sender.py` — main script (init/select/send/stats/warmup subcommands)
- `sbos_outreach_monitor.py` — daily aggregation at 8am (separate Hermes cron)

### Tracking service (port 8090, systemd: oliabo-tracking.service)

Lives at: `/home/agents/workspace/tracking_service.py`
Systemd: `oliabo-tracking.service`

Key routes:
- `GET /o/{recipient_id}.gif` — open pixel, logs to `public.email_recipients`
- `GET /c/{recipient_id}?url=X` — click redirect, logs to `public.link_click_events`
- `POST /api/send` — records a send. Writes to BOTH:
  - `public.email_recipients` (legacy, for open/click tracking)
  - `successbrian_os.outreach_sends` (SBOS primary log)
  - Resolves `agent_id` from body → `campaign_key` → registry `id`

FK note (Aug 30): `public.email_recipients.campaign_id` FK was dropped — it pointed to `public.email_campaigns` (wrong schema). The column still exists but has no FK constraint.

### State.db corruption pattern (Aug 30 — now fixed)

oliabo-edina's state.db grew to 21GB (FTS index bloat). All crons failed with
"database disk image is malformed". Fix: rename corrupt DB, restart gateway:

```bash
mv ~/.hermes/profiles/oliabo-edina/state.db ~/.hermes/profiles/oliabo-edina/state.db.corrupt.$(date +%Y%m%d%H%M%S)
sudo systemctl restart hermes-gateway-oliabo-edina
# kill stale PID if new gateway didn't take over
sudo kill -9 <old_pid>
```

New state.db starts fresh (~200MB vs 21GB). Gateway PID changed from 36429 to 63566.

### Daily monitor — sbos_outreach_monitor.py

Runs at 8am CT (separate Hermes cron). Aggregates sends from `outreach_sends`,
opens from `email_recipients`, clicks from `link_click_events`.
Writes to `outreach_daily_metrics`. Delivers summary to SBOS dashboard.

Full details: `references/oliabo-edina-outreach-aug30.md`

### Tracking service (port 8090, systemd: oliabo-tracking.service)

## Linked Scripts
- `scripts/sbos_push.py` — daily auto-push (7am CT), moves overdue entities forward
- `scripts/sbos_task_maintenance.py` — daily cleanup (3am CT), archives stale pending, deletes old completed rows
- `scripts/sbos_revenue_sync.py` — daily revenue sync (6am CT), pulls live revenue from `public.money_flow` into `sbos_goals.current_revenue` [PAUSED — no revenue yet]
- `scripts/sbos_outreach_monitor.py` — daily outreach snapshot (8am CT), Telegram delivery. Pulls from `lead_scraper.oliabo_edina_leads`, writes to `successbrian_os.outreach_stats`. Hermes cron `b6b98184a252`.
- `scripts/sbos_progress_rollup.py` — nightly progress rollup (1am CT), calculates project/goal progress from task completion and flags stale tasks.

## Lyra SBOS Automation (Added Sep 14 2026)

Lyra (Hermes Agent on Alpha SBOS) now runs a self-improving automation layer:

### Daily Automation Loop (7:00 AM)
- `automation_loop.py` analyzes 24h health patterns → proposes new fix-registry entries
- Creates kanban tasks for patterns needing human attention
- Recommends threshold adjustments
- Executes active auto-fixes for current issues
- Logs to `/home/successbrian/.hermes/profiles/lyra/state/automation_loop.log`

### 15-min Health Check (every 15 min)
- `lyra_15min_health.py` runs health check + auto-fix
- Restarts failed services, mitigates high load, restarts n8n
- Escalates critical failures via `sbos_alert`

### Systemd Services
| Service | Timer | Purpose |
|---------|-------|---------|
| `hermes-lyra-gateway.service` | — | Runs Lyra Hermes gateway |
| `lyra-15min-health.service` | `lyra-15min-health.timer` | 15-min health check + auto-fix |
| `lyra-automation-loop.service` | `lyra-automation-loop.timer` | Daily automation analysis |

**Deploy:** `sudo bash /home/successbrian/deploy_lyra_sbos.sh`

### SBOS Tools (Lyra's custom modules in `~/.hermes/profiles/lyra/scripts/sbos/`)
| Tool | Purpose |
|------|---------|
| `sbos_health_check()` | 15-min structured health check |
| `sbos_systemd(action="restart", unit="...")` | Restart service |
| `sbos_gateway_control(action="health|restart|replace", gateway="...")` | Gateway management |
| `sbos_fix_registry(action="execute", fix_id="...")` | Execute fix-registry entry |
| `sbos_kanban_operate(action="create", title="...", assignee="...", priority="...")` | Create kanban task |
| `sbos_alert(level="info|warn|critical", message="...", target="...")` | Escalate to Brian/Meghan |
| `sbos_config_operate(action="get|set|validate|diff", ...)` | Config operations |

**Result:** The system automates more each day — new patterns detected → new auto-fixes added → less manual intervention needed.

## Anti-Pattern: Do Not Assume Files Are "Stale" (Added Sep 1, 2026)

Brian has 169 top-level .md files at `/home/successbrian/`. A naive "stale file scan" treats most of them as garbage to clean up. This is wrong.

**Before labeling any file as stale, ask:** "Why might Brian have kept this?" Most files are:
- Active system designs (DKIS, enrichment architecture, routing blueprints)
- Completed decisions captured for reference (deliberation records, blog monetization pipeline decisions)
- Live operational docs (blog-hosting-plan.md updated Sep 1, QLORA_TRAINING_PLAN.md Aug 31)
- Brian's personal investment tracking (geographic expansion analysis, CRM/ERP system design)

**The correct approach to file cleanup:**
1. Read the file's first 500 chars to understand its purpose
2. Check if it maps to an active SBOS goal/project
3. If it has an active purpose → keep it where it is or move to AnyLLM workspace
4. Only archive truly obsolete files (e.g., one-time cycle reports from completed campaigns)

**Anti-pattern quote:** "please stop assuming everything is 'stale'. there are probably good reasons i did everything." — Brian, Sep 1, 2026

## Anti-Pattern: DealsDesk Is Not a SaaS (Added Sep 1, 2026)

When working on DealsDesk files, research, or architecture:
- DealsDesk is Brian's **personal operational toolkit** — instrumentation that runs and produces results Brian uses directly
- It is NOT a product, NOT a SaaS, NOT something to design or scale for others
- Do not approach DealsDesk work as "building a system others would use"
- Ask: "Does this help Brian's income streams directly?" rather than "How would this scale as a product?"

## Progress Rollup Calculation

The SBOS Nightly Progress Rollup runs daily at 1:00am CT. It is a write-bearing maintenance job: verify the live schema, calculate before writing, update idempotently in one transaction, commit, and verify stored values against fresh calculations.

### Calculation Methodology

1. **Project Progress**:
   - For each project: `completed_tasks / total_tasks * 100`, rounded to the integer `progress_pct` column.
   - A task is completed when `status IN ('completed', 'archived') OR completed_at IS NOT NULL`.
   - Count only tasks whose `project_id` matches the project.
   - A project with no linked tasks is `0%`, not `NULL`.
   - Update only when the stored value differs (`IS DISTINCT FROM`) so repeated runs are idempotent.

2. **Goal Progress**:
   - Use `successbrian_os.v_sbos_progress_rollup.computed_progress_pct` as the authoritative value.
   - Do not replace this with a hand-calculated average of project percentages; the live view owns the goal-rollup semantics.
   - The view can return `NULL` for goals with no linked projects. Coalesce that to `0` before writing to the integer column.

3. **Stale Task Flagging**:
   - Follow the statuses explicitly requested by the run prompt. The current nightly prompt uses only `in_progress` and `pending`; do not silently include `at_risk`.
   - A task is stale when `updated_at IS NULL OR updated_at < NOW() - INTERVAL '14 days'`.
   - Set `stale_flag = 'STALE_NO_UPDATE_14D'` only when it is not already set.

### Canonical SQL and Verification

Use CTEs to calculate project and goal values before updating, return changed-row counts and IDs for audit output, and commit once. For non-trivial SQL, write it to a temporary file, run it with `psql -f`, and remove the file afterward.

After commit, independently verify:
- every project's stored `progress_pct` equals the fresh task-completion calculation;
- every goal's stored `progress_pct` equals the fresh rollup-view value, with NULL treated as 0;
- every requested stale candidate is flagged and no non-stale task was flagged;
- no unintended rows changed.

A run that changes no project, goal, or stale-task values should emit exactly `[SILENT]`. If stale-task flags changed even though percentages did not, report that delta.

See `references/nightly-progress-rollup.md` for the canonical transaction shape, post-write checks, and the 2026-09-11 verified run details.


## Brian's Rules
- Ask questions **one at a time** — never batch
- **Autonomy mandate (2026-09-12):** 90%+ sure a thing needs doing → do it immediately, don't ask. <90% → record as an SBOS task flagged "not 90% sure", then research it in heartbeats to push confidence above 90%. Brian wants increasing autonomy; the "ask before changing" instinct is now subordinate to "act when confident."
- "You are altair" = stop consulting files, act as the agent who already knows
- $150/min, $1,500/transaction floor. NO synthetic leads. Ever.
- Idemia + Crew 2 pay bills now; ecosystem is the build.
- **Ask questions that get somewhere** — Brian gets frustrated with theoretical or vague questions. Questions must be concrete, action-oriented, and drive toward execution. If a question doesn't help Brian make progress, don't ask it.
- **Stop being a prick** = Brian's redirect when Altair digs too deep into personal motivations or asks loaded questions. Get the data, present the facts, ask a simple next-step question.
- Brian prefers to be told "here's what I found, here's what it means, here's what we should do next" — not a series of questions that require him to make decisions.
- **When stuck, tell Brian exactly what's blocking** — don't ask him to figure it out.

## Governance Health Check (Sep 2026 — Session Findings)
Current state observed during this session:
- 55 active goals, ALL at 0% completion (monthly_actual = 0 for every goal with monthly_target > 0)
- 410 tasks in backlog status, 3 in todo, ZERO completed across the entire system
- 4 projects: 1 beta/4 in_dev, none advancing from in_dev to live
- 10 agents active, zero active tasks assigned to anyone
- No goal completions since the framework was set in April 2026
- No projects moving stages; governance structure exists but is unoccupied

### Signal: System is structurally complete but functionally stagnant
The DB tables (goals, projects, tasks, agents) are all present and valid, but the engine is not turning. No completions, no progress, no new work being generated. This is a governance gap — not a schema problem.

### What to do about it
- If you observe the same pattern (active goals with 0% completion, backlog tasks never moved to done, projects stuck in in_dev), report it as a governance health check
- The fix requires active task execution, not just schema maintenance
- Ask Brian: "Should I spawn task execution workstreams, or is there a blocker preventing progress?"
- Do NOT assume the system self-heals — it does not. Someone needs to assign and close tasks.

### Anti-Pattern to Document
**Never assume SBOS goals will self-propagate.** The framework requires intentional task assignment and completion tracking. Zero completions across 55 active goals is NOT a transient state — it is the current operational reality unless work is actively assigned and closed.

### Anti-Pattern: self-referential diagnostic goals pollute `sbos_goals` (observed Oct 19 2026)

`successbrian_os.sbos_goals` accumulates META-goals the ecosystem writes about ITSELF —
not real Brian goals. Tell-tale names: "Token Meter Verification: 100% Noise, 0 Real
Work", "Daily Infrastructure Needs Analysis: Token Meter 100% Broken",
"altair_fast_router.py - Penny-level fast path", "Block DeepSeek funds_depleted noise
from A2A inbox". These are the ecosystem diagnosing its own plumbing, sit at p0%
forever, and bury the handful of real Brian-decision goals in the same list. Distinguish
three goal classes when reading the table: (1) REAL Brian goals (map to the 10-goal list),
(2) OPEN DECISIONS phrased as goals (they read as questions — "Publish all or curate to
top 3?", "Archive dead agents or keep?") — surface these as questions, not p0% goals,
and (3) SELF-DIAGNOSTIC noise (contain "Broken", "% Noise", "Token Meter",
"funds_depleted", "fast_router", "fast path") — filter/rank below real work. Before
reporting "N active goals" to Brian, bucket them this way; a raw count of 10 "active"
goals where 6 are diagnostics is misleading.

## Search your own data FIRST (Brian directive, 2026-09-12)

Before researching externally or asking Brian, check whether the answer is already in
our own databases. Brian: "we have gigabytes of data already, we likely have the answer
... when you question, look and see if we already know the answer."

Proved live 2026-09-12: the "missing measurement loop" for Oliabo funnels was NOT a
missing feature — email open/click tracking was ALREADY built. `public.email_recipients`
has `opened_at`, `clicked_at`, `open_count`, `click_count` columns AND a tracking service
(`oliabo-tracking.service`, port 8090, `/o/{id}.gif` + `/c/{id}?url=` routes). But
1,132 sends recorded 0 opens / 0 clicks / 0 bounces — the columns are populated with
nothing. The gap is wiring, not absence. **Always grep the DB for an existing table
before proposing to build tracking/analytics/anything.** The answer is usually already
seeded in people_unified / email_recipients / outreach_sends / money_flow.

## Graph schema (built 2026-09-12) + Infrastructure Builds initiative

The graph model is now IMPLEMENTED, not just conceptual:

- `public.graph_nodes` — `id, name (UNIQUE lower), kind, description, status`. Kinds:
  `activity, revenue_stream, operation, build, gate, audience, campaign, channel, content`.
- `public.graph_edges` — `from_node_id, to_node_id, edge_type, weight, confidence, notes`.
  Edge types: `feeds, monetizes, depends_on, blocked_by, runs_through`. Confidence =
  `confirmed` | `not-90-sure` (the autonomy "not 90% sure" marker lives HERE).
- Key distinction learned: `campaign` is its own kind (belongs to a revenue stream AND
  runs_through channels AND targets audience); `channel` ≠ `activity`; `content` = the
  reusable asset attaching many-to-many; `audience` = people_unified (274GB, the shared
  hub every channel writes to).

**Infrastructure Builds initiative** (public.initiatives id 12, critical) + daily token
scan cron `b97312eaa66e` (5am). Purpose: daily compute how much Chuck/Penny/Morpheus the
fleet actually needs, from token usage. WARNING: the meter is BROKEN —
`public.deliberation_token_accounting` has `tokens_out` always 0, `model` always
'litellm-proxy' (gateway name, not real model), and ~83% is mavity-zero heartbeat noise
(~146 tokens/5min). Do NOT trust `model_instance_needs.instances_needed` (says "3 Penny"
from a stale 2026-07-26 guess; local Ollama is dead). Fix meter first, then derive.

**Oliabo rank ladder** (from back office): REP(0PV)=L1 25% only → BRAVA(100PV)=+L2 2.5%
→ KAPPA(100PV/1000GQV)=+L3 5% → up to PREMIO 50K (8 levels). PV = personal autoship,
GQV = group/downline volume. Brian is BRAVA→KAPPA with ~4-6 downline, ~300 BV/mo vs
1000 GQV needed. Three-door funnel: (1) Edina-local → Lidy Flom events, (2)
health-interested → Dr Jerry Zoom, (3) money-motivated → ??? (task 12054, Brian to
research what Oliabo offers business-opportunity seekers). No public income disclosure
statement exists for Oliabo (red flag).
