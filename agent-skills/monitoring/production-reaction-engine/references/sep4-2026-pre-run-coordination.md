# Sep 4 2026 — Pre-Run Script Coordination & Escalation Cooldown

## Context
On Sep 4, the production_reactions.py cron job runs AFTER a pre-run script that
already takes initial actions. The pre-run output is labeled "PRODUCTION REACTIONS"
(not "DRY RUN") and shows actual execution: HUP signals sent, pipeline checks
run, cooldowns evaluated. This changes how production_reactions.py should behave.

## Pre-run script behaviors (verified Sep 4, ~19:06 CDT)

The pre-run script:
1. **Detects alerts** from `production_hourly` (current hour snapshots)
2. **Executes state-changing fixes**: sends `SIGHUP` to `vera_enrich_worker` PID
   (old PID 28911 killed, new PID 33713 spawned)
3. **Runs diagnostic checks**: `check_email_pipeline()` queries `people.pipelines`
   for records with status IN ('prospect','enriched','hot','contacted') → returns 0
4. **Evaluates escalation cooldown**: checks `successbrian_outbox` for recent
   "PRODUCTION ALERT" messages matching `pipeline.metric` within 6 hours
5. **Suppresses escalations** where cooldown is active (e.g., `revenue.revenue_hour`)
6. **Schedules pending escalations**: "Will escalate after X min if not resolved"
   — these are NOT immediate escalations
7. **Reports comprehensively** to Brian via outbox (ecosystem status reports at
   18:44, questions requiring authorization at 18:45)

## Key implication
When production_reactions.py runs AFTER the pre-run, it should NOT duplicate:
- **State-changing fixes** (HUP to vera_enricher) — already applied, process is
  running with 0 pending tasks (inactive by design, see
  `enrichment-monitor-patterns` → `vera_inactive_by_design`)
- **Diagnostic checks** (check_email_pipeline) — already run, same results
- **Escalation cooldown evaluation** — pre-run already determined cooldown status

## Escalation cooldown verification (Sep 4 method)
`should_escalate_to_brian()` uses successbrian_outbox LIKE matching:
```sql
SELECT COUNT(*) FROM successbrian_outbox
WHERE agent = 'altair'
  AND message_text LIKE '%{pipeline}%{metric}%'       -- e.g. '%vera_enricher%vera_throughput%'
  AND message_text LIKE '%PRODUCTION ALERT%{pipeline}.{metric}%'  -- e.g. '%PRODUCTION ALERT%vera_enricher.vera_throughput%'
  AND created_at > NOW() - INTERVAL '6 hours'
```
If count > 0: cooldown active, suppress escalation.

Sep 4 verification results (for 19:06 alerts):
| Metric | Outbox matches (6h) | Cooldown |
|--------|-------------------|----------|
| vera_enricher.vera_throughput | 1 (escalated 16:11, ref:vera-deepseek-topup-001) | ACTIVE |
| revenue.revenue_hour | 1 (ecosystem report 18:44) | ACTIVE |
| email_engagement.email_engagement_hour | 1 (escalated 14:49) | ACTIVE |
| email_engagement.emails_sent_hour | 1 (ecosystem report 18:44) | ACTIVE |
| oliabo_leads.leads_with_email_hour | 0 (no prior escalation in this exact format) | CLEAR |

Note: oliabo_leads had 0 outbox matches for the exact `leads_with_email_hour` pattern,
but the pre-run already scheduled escalation (pending, 60-min threshold not elapsed).
The issue was also reported comprehensively in the 18:44 ecosystem status report.

## Diagnostic vs. state-changing fix functions
- **State-changing**: `restart_vera_worker()`, `restart_msv_lookup()`, `restart_msv_enrich()`
  — these send HUP/SIGTERM and spawn new processes. When pre-run already applied these,
  re-running is REDUNDANT.
- **Diagnostic-only**: `check_email_pipeline()`, `check_revenue_pipeline()`,
  `check_oliabo_scrapers()` — these query the DB and return a boolean. They change NO
  system state. Running them again just confirms what the pre-run already found.

## Vera enrichment "inactive by design" (Sep 4 verified)
- Process PID 55054 running (third generation after HUP chain: 28911 → 33713 → 55054)
- 0 pending vera_enrich/vera tasks in `people.tasks` queue
- Root cause: DeepSeek API balance negative ($-0.35, per outbox ID 52622 at 17:14)
- Per `enrichment-monitor-patterns` → `vera_inactive_by_design`: restart SKIPPED
  when process running + 0 pending tasks
- Per outbox ID 52588: "Auto-fix restart_vera_worker SKIPPED per skill guidance:
  process is running, restart will not resolve financial block"

## Email outreach requires Brian authorization
Per outbox ID 52674 (18:44:53): email outreach shut for 20+ days, 5 warm leads
unsent for 68 days. "Per SOUL.md, these require YOUR authorization to fix
(not autonomous)." The diagnostic checks (check_email_pipeline → 0 records)
confirm this, but no autonomous fix exists.
