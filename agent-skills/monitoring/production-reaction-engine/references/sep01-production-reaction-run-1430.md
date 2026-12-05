# Sep 1 2026 Production Reaction Engine Run — 14:30 cycle

## Run context
- Executed from cron context (background=true, notify_on_complete=true)
- Script timed out at 120s; completed in ~180s via background process
- 21 active alerts found (6 pipeline + 15 revenue/signup duplicates)

## Actions taken

### MSV fleet restart
- `msv-scraper@1.service` restarted via systemd at 14:31:37 (Main PID 30196)
- Fleet: 34 MSV processes running (20 standard + 4 firefox + 8 verified + 2 extra)
- Throughput remains ~552/2,708 (~20%). Restart cleared browser state but external block persists.

### Vera enricher restart
- `systemctl --user restart vera_enricher.service` failed: "Unit not found"
- Fallback: TERM old PIDs (18450, 23365) + nohup spawn
- **NEW ISSUE**: systemd auto-restarted the service after TERM (restart counter 353)
- Result: duplicate processes existed briefly (30572 + 35158)
- Fix: manually killed duplicate PID 30572
- Final state: vera_enricher.service active (running), Cycle 1432, idle (no pending tasks)

### Oliabo leads — metric false positive
- `leads_produced_hour` reported 0.0; actual DB shows **231 leads in last hour** (1,047,866 total)
- `leads_with_email_hour` reported 0.0; actual DB shows **207 leads with email in last hour**
- `people_unified.people` (city-profile source): **2,021 leads in last hour, 12,553 in 24h**
- **Verdict**: Metric population script is stale. Lead pipeline is healthy. No action needed.

### Oliabo signups — enrollment gap
- `oliabo_pipelines` table is **empty** (0 rows)
- 638,994 leads have emails; 0 enrollments in last 7 days
- `enrolled_by_brian` stages: `{}`
- **Verdict**: Outreach/enrollment execution gap, not lead shortage. Escalated to Brian.

### Revenue — closing gap
- 47 deals graded, 0 sold, 0 velocity events in 7 days
- `deal_pipeline` has active deals but nothing closing
- **Verdict**: Execution gap in closing/outreach, not deal flow. Escalated to Brian.

### Email enrichment — healthy
- 240 enrichment completions in last hour
- 2,020 leads with emails in last hour
- **Verdict**: Metric false positive. Pipeline healthy.

## Escalation outcomes
- 5 alerts attempted escalation to Brian via `successbrian_outbox`
- All **deduplicated** — identical messages already exist from earlier today (11:44, 12:34, 13:43, 13:54, 14:15)
- No new Brian notifications sent
- 19/21 alerts marked `acknowledged=true`; 2 remain unacknowledged (monthly/daily signups — deferred escalation)

## New pitfalls discovered

### Vera enricher duplicate process on fallback restart
- When `systemctl --user restart` fails but system-level `vera_enricher.service` exists, the reaction engine's nohup fallback spawns a duplicate
- Systemd auto-restarts the killed PID, creating 2 concurrent processes
- **Fix**: After TERM, verify systemd restart counter. If service is `active (running)`, kill any stray nohup processes instead of spawning new ones.

### Reaction engine execution time
- Full 21-alert cycle takes ~180s
- Not suitable for cron with short timeouts; use background=true + notify_on_complete or run from foreground with timeout=300

### Metric false positive pattern
- `leads_produced_hour` and `leads_with_email_hour` reported 0 despite healthy pipeline
- Production tracker population script lags or checks wrong source
- **Rule**: Always query actual tables before trusting metric values. If discrepancy >2x, investigate population script before escalating.

### Enrollment vs lead shortage distinction
- Empty `oliabo_pipelines` + healthy lead flow = outreach execution gap
- Empty `oliabo_pipelines` + zero lead flow = lead generation gap
- Reaction engine should branch diagnostic based on which condition is true

## Files modified
- `production_reactions.py` — killed duplicate vera_enricher PID 30572 post-run
