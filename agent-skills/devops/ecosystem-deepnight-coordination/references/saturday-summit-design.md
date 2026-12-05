# Saturday AI Summit — Full Design (Schema v3)

## Evolution

```
v1 (June 2026):  A2A pings + chase sequences → 0/37 agents responded
v2 (July 11):    5 DB tables + 45 prep scripts + monolithic moderator prompt → worked but context-blown by R6
v3 (July 11):    Same DB tables + pre-population engine + 5-phase cron pipeline + dormant wake-up → S-tier
                 Monolithic prompt (6,917 chars) replaced by 3 focused prompts (2,974 / 2,771 / 4,314 chars)
                 Old job altair-saturday-summit paused.
```

## Pipeline Timeline

```
Fri 7pm   summit-dormant-wakeup       Push KB to dormant agents, flag long-dormant to Meghan
Sat 7am   45 agent prep scripts        Self-reports to summit.round1_responses
Sat 7:30  summit-prepopulate           AgentScore + objective pre-fill (no_agent Python)
Sat 8am   summit-phase1-synthesis      LLM: Synthesize + Hot Seats (2,974c prompt)
Sat 9:30  summit-phase2-strategy       LLM: Contradictions + Pitches (2,771c prompt)
Sat 11am  summit-phase3-commitments    LLM: Commitments + 3 deliverables (4,314c prompt)
```

## Why Multi-Phase Beats Monolithic

The old single-prompt design started with 6,917 chars and by R6 carried 5+ hours of conversation context. The model degraded noticeably by Round 5. The 3-phase split means each LLM run starts fresh.

State is shared via PostgreSQL (session_log table), not fragile file passing or cron chaining.

## DB Tables (leads_db, schema summit)

Schema v3 uses 5 tables. See SQL definitions in summit_create_tables.sql (deployed at schema creation).

## AgentScore Formula

```
AgentScore = dreams_written × 3 + kb_messages_total + tasks_completed × 2 + roi_score
           + (revenue_cents / 10000)   # revenue bonus

Tiers:  A+ ≥ 20,  A ≥ 10,  B ≥ 5,  C ≥ 1,  D = 0
```

Data sources (all in llm_trainer):
- altair.agent_roi (dreams_written, knowledge_bridge_msgs, dev_tasks_created, roi_score, estimated_revenue_cents)
- altair.agent_dreams (dream count + mood data for Hot Seat cross-reference)
- altair.knowledge_bridge (message counts per agent, with actionable flag)
- altair.agent_daily_status (tasks_completed, tasks_failed)

## The One-Question Test

Q: "What did the summit produce?"
A: "4 greenlit opportunities worth $X, 7 dev tasks for pipeline gaps, 3 dormant agents flagged, 12 training gaps scored, 2 dependency conflicts resolved."

## Key Design Decisions

| Decision | Choice | Why |
|---|---|---|
| State handoff | session_log DB reads | Self-healing; one failed phase doesn't break the chain |
| Pre-pop timing | 7:30am (after agent prep at 7am) | Agents write their own reports first; pre-pop fills gaps |
| no_agent for scripts | summit-prepopulate, summit-dormant-wakeup | Zero LLM cost for data collection |
| Dormant threshold | 7 days silent = dormant; 14 days = retirement candidate | Agents run on cron; 7 days without activity is a clear signal |
| AgentScore weights | dreams×3, KB×1, tasks×2, ROI bonus | Dreams = self-awareness signal (highest weight); tasks = execution; revenue = output quality |
