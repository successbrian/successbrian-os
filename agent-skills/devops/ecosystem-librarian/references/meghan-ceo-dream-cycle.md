# Meghan's CEO Dream Cycle

Meghan is the OpenClaw housekeeper agent (CEO role). Her dream cycle analyzes the ecosystem overnight and produces strategic intelligence. She was dead since May 24, 2026 — restored Jul 5, 2026.

## Schedule

4x nightly: 2am, 3am, 4am, 5am (Mon-Fri during deepnight window).

## Confidence Threshold

**75%** for auto-resolve (lower than Altair's 85%). Brian gives Meghan more flexibility as CEO. Below 75% → research project → delegates to Altair via A2A.

## Five-Phase Cycle

### Phase 1: GATHER
Pull yesterday's data from all databases:
- `people_unified`: leads by source_group, enrichment by task_type, errors by task_type, agent activity
- `leads_db`: active goals, stale tasks
- `ecosystem_central`: deal listings
- Memory files from `~/.openclaw/workspace/memory/`

### Phase 2: DIAGNOSE
- Win/loss analysis: task completions vs failures, agent activity, error rates
- Efficiency drain: stale tasks, stuck goals at 0% progress
- Money velocity: enriched leads ready, deal grading backlog, high-volume lead sources
- Intel gaps: task types with zero activity yesterday

### Phase 3: DECIDE
- Auto-resolve: archive dead goals (0% progress, inactive), close stale tasks >7 days
- Record money opportunities to `altair.meghan_money_opportunities`
- Generate research tasks for Altair

### Phase 4: PLAN
- Build today's top priorities
- Delegate research to Altair via A2A (http://100.118.196.66:18087)
- Tag win replication opportunities

### Phase 5: RECORD
- Write dream log to `~/.openclaw/workspace/housekeeper/dreams/YYYY-MM-DD_HHMM_dream.md`
- Save research tasks to `research_projects/YYYY-MM-DD_HHMM_research.json`
- Update database records

## Dream Log Format

```markdown
# 🌙 Meghan's Dream — YYYY-MM-DD HH:MM

## 📊 YESTERDAY'S SCORECARD
Win/Loss: [assessment]
Confidence: [X]%

## 🔍 OBSERVATIONS
1. [Finding]
2. [Finding]

## 💰 MONEY OPPORTUNITIES IDENTIFIED
- [Opportunity with evidence, value estimate, speed to revenue]

## 📊 REVENUE STREAM RANKINGS
| Rank | Stream | Score | Status |
|------|--------|-------|--------|
| 1 | [top] | [score] | [status] |

## 📤 DELEGATED TO ALTAIR
- [PRIORITY] Topic: Question

## ✅ AUTO-RESOLVED
- [Item resolved at 75%+ confidence]

## 🎯 TODAY'S PRIORITIES
- [Priority list]
```

## Money Opportunities Database

Table: `llm_trainer.altair.meghan_money_opportunities`
- `category`: deal_grading, enriched_leads_ready, high_volume_source
- `status`: identified (never proposed/approved without Brian)
- `confidence`: Meghan's confidence score
- `meghan_notes`: Always includes "IDENTIFY ONLY. No outreach without Brian authorization."

## Revenue Stream Scoring

Factors applied nightly:
- Already running: +30
- Speed: hours/days +25, weeks +20, months +10
- Confidence ÷ 5
- Capital required: -15
- Free/organic: +10
- Current momentum from real data: +10 if active pipeline

## Key Files

- Script: `~/.openclaw/workspace/housekeeper/meghan_ceo_dream.py`
- Hermes wrapper: `~/.hermes/profiles/altair/scripts/run_meghan_ceo_dream.py`
- Dreams output: `~/.openclaw/workspace/housekeeper/dreams/`
- Research output: `~/.openclaw/workspace/housekeeper/research_projects/`
- Cron: `cff048546af0` (meghan-ceo-dream-cycle)
