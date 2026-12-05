# Ecosystem Daily Rhythm

## Complete Mon-Fri Timeline (Central Time)

```
00:30  🤖 AGENT STATUS CHECK-IN
       All agents report status to altair.agent_daily_status.
       altair, meghan, dealsdesk, enrichment-pipeline, scout-fleet.
       Each writes: healthy/degraded/down + tasks + issues.

01:00  🔍 ECOSYSTEM HEALTH CHECK
       Reads 00:30 agent statuses + checks gateways, pipeline,
       grading quality, disk, training. Records metrics for trending.

02:00  DEEPNIGHT WINDOW BEGINS
       System unleashed. Brian sleeping.
       02:00  💭 Meghan mechanical dream (data gathering)
       03:00  💭 Meghan mechanical dream (data gathering)
       04:00  💰 MEGHAN MONEY EVALUATION (LLM — deepseek-v4-pro)
              Reads agent statuses, runs daily_flips.py,
              checks money opportunities and revenue streams.
              Writes unified report with top flips + money moves.
       05:00  💭 Meghan mechanical dream (report delivery)
       
       Every 10 min: training watchdog pulse
       Database VACUUM, batch processing window
       
06:30  🌅 MORNING BUS REPORT
       Reads Meghan's 4am report. Training, pipeline, overnight.
       "What happened overnight. What to expect today."
       Brian on bus to Crew 2. Pre-coffee format.
       
08:00  CREW 2 BEGINS
       Brian at work, unreachable.
       Librarian: aggressive auto-resolve mode.
       Every 30 min: ecosystem scan + accomplishment tracking
       
10:00  Deep check #1 (deepseek-v4-pro)
       Auto-resolve, surface critical only, deep analysis
       
14:00  Deep check #2
       Same. Fresh eyes on everything since morning.
       
16:30  🚌 AFTERNOON BUS REPORT
       "Today's wins. Needs attention. By the numbers."
       Brian leaving Crew 2. Post-work format.
       
16:31  CREW 2 ENDS
       Librarian switches to conservative off-hours mode.
       
       EVENING / OVERNIGHT
       Conservative mode. More surfacing, less auto-resolve.
       Training watchdog: 10-min pulse all night.

SUN 03:00  WEEKLY SELF-IMPROVEMENT
           Analyzes grading patterns, finds false positives,
           suggests new MARKET_VALUES, tracks pattern match trending.

00:30  Repeat.
```

## All Cron Jobs

| Job ID | Name | Schedule | Mode | Notes |
|--------|------|----------|------|-------|
| `9f2a93b4d7c5` | agent-status-checkin | 30 0 * * * | no_agent (script) | 5 agents report status |
| `0d443df82d02` | altair-ecosystem-health | 0 1 * * * | no_agent (script) | Full ecosystem scan + trending |
| `cff048546af0` | meghan-ceo-dream-mechanical | 0 2,3,5 * * 1-5 | no_agent (script) | Data gathering, recording |
| `7a2718f4df7b` | meghan-money-evaluation | 0 4 * * 1-5 | LLM (deepseek-v4-pro) | Top flips + money moves |
| `02bb7969957b` | altair-morning-bus-report | 30 6 * * 1-5 | LLM (deepseek-v4-pro) | Reads Meghan's report |
| `39ddeaec7092` | altair-training-watchdog | */10 * * * * | no_agent (script) | Training pulse |
| `fbc354d859b4` | altair-librarian-loop | */30 * * * * | no_agent (script) | Ecosystem scan |
| `15688fb5e51c` | altair-crew2-deep-check | 0 10,14 * * 1-5 | LLM (deepseek-v4-pro) | Auto-resolve, surface |
| `66e8d61a1091` | altair-daily-bus-report | 30 16 * * 1-5 | LLM (deepseek-v4-pro) | Afternoon report |
| `5383592a2776` | altair-training-status | 0 */2 * * * | LLM | Training checkpoint report |
| `be0c3b8e1204` | altair-weekly-improvement | 0 3 * * 0 | no_agent (script) | Grading pattern suggestions |

## Deals Desk Crons

| Job ID | Name | Schedule | Mode |
|--------|------|----------|------|
| `442f9e40e9b7` | dealdesk-4hour-cycle | 0 */4 * * * | no_agent (script) |
| `a13129ca845c` | dealdesk-daily-sweep | 0 6 * * * | no_agent (script) |

## State Files

| File | Purpose |
|------|---------|
| `scripts/daily_flips.py` | Top Insane/Steal deals query for Brian |
| `scripts/agent_status.py` | Agent status writer/reader |
| `scripts/status_*.py` | Per-agent status collection scripts |
| `scripts/ecosystem_health.py` | Full ecosystem health scan |
| `scripts/weekly_improvement.py` | Grading pattern + false positive analysis |
| `scripts/training_watchdog.py` | Check training alive, write step/loss to log |
| `scripts/librarian_check.py` | Ecosystem health scan |
| `reports/meghan_money_YYYY-MM-DD.md` | Meghan's daily money report (written at 4am) |

## Database Tables for Rhythm

| Table | Purpose |
|-------|---------|
| `altair.agent_daily_status` | 00:30 agent check-in records |
| `altair.ecosystem_health` | 01:00 health check metrics (trending) |
| `altair.meghan_money_opportunities` | Money opportunities from mechanical dreams |
| `altair.revenue_streams` | Scored/ranked revenue streams |

## Mode Behavior by Time Block

| Behavior | Deepnight (2-6am) | Crew 2 (8am-4:30pm) | Off-Hours |
|----------|-------------------|---------------------|-----------|
| Auto-resolve notes | Yes, aggressively | Yes, matching policies | No, surface |
| Surface threshold | Critical only | Critical/important | All |
| Stuck tasks | Auto-fix or escalate | Auto-escalate to external | Surface to Brian |
| Knowledge sweep | Run if due | Run if due | Defer |
| Heavy processing | Yes (VACUUM, batch) | No (preserve CPU) | Light only |
| Meghan's dreams | 3x mech + 1x LLM | No | No |
| Agent check-in | 00:30 daily | No | No |
| Training priority | Max resources | Normal | Normal |
