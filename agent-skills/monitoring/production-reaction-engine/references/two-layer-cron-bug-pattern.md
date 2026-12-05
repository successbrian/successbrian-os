# Two-Layer Cron Bug Pattern — Fleet-Wide Confirmation (Sep 6 2026)

## Summary
A two-layer cron failure mode was confirmed across the fleet. An agent's cron may report "healthy" (gateway valid, keys present) while actually producing no output due to **both** scheduler issues (Layer 1) **and** job execution issues (Layer 2). Both layers must be checked before escalating.

## Layer 1 — Scheduler Health
**Check before assuming the job will execute:**

- `last_run_at` timestamps: Are they recent (not stale since weeks/months)?
- Gateway status: Is the gateway showing healthy status?
- Valid API keys: Are credentials present and not expired?
- DeepSeek balance > $0?: For enrichment jobs, verify balance is positive.

**Real-world example:** Oliabo-lead had a healthy gateway but `last_run_at` stale since Jun 15 despite valid keys.

**Detection:** If `last_run_at` is old (e.g., >24h old) despite gateway health + valid keys → Layer 1 failure.

## Layer 2 — Job Execution
**Check after Layer 1 is confirmed healthy:**

- Followup job querying correct table?: Verify the SQL/script references the right table (e.g., `people.email_tracking` not `lead_scraper.email_events`).
- Script field points to existing file?: The cron script referenced actually exists and is executable.
- No auth errors in logs?: Check for authentication failures in service logs.

**Real-world example:** Vera-enrich-cycle-001 used 'prospecting' (category misused as skill) instead of enrichment-pipeline.

**Detection:** If Layer 1 is healthy but job produces zero output → check Layer 2 SQL/table references.

## Detection Procedure (Enhanced)
Any agent with "healthy but silent" cron must check **BOTH** layers before escalating:

### Step 1 — Layer 1 Verification
```bash
# Check last_run_at is recent (not stale)
psql -c "SELECT last_run_at FROM agent_schedulers WHERE agent = 'altair';"
# Compare against current time — if stale >24h, Layer 1 failure

# Gateway health check
hermes gateway status --profile altair
# Or check gateway process is running and accepting connections

# API key validity
hermes --profile altair config dump | grep -i api_key
# Or: test a lightweight API call
```

### Step 2 — Layer 2 Verification
```bash
# Verify the script/file exists and is executable
ls -la /home/successbrian/.hermes/profiles/altair/cron/$
# Or: hermes cron list --profile altair

# Verify SQL references correct table
grep -r "FROM people\\." /home/successbrian/.hermes/profiles/altair/cron/$
# Or check the specific job's SQL for correct table names

# DeepSeek balance check (for enrichment jobs)
bash /home/successbrian/.hermes/profiles/altair/scripts/check-deepseek-balance.sh
# Or: hermes --profile altair fallback
```

### Step 3 — Decision Matrix
| Layer 1 | Layer 2 | Action |
|---------|---------|--------|
| ✅ Healthy | ✅ OK | Escalate if alert is actionable |
| ✅ Healthy | ❌ Broken | Fix Layer 2, do NOT escalate |
| ❌ Stale | ✅ OK | Fix scheduler, do NOT escalate |
| ❌ Stale | ❌ Broken | Fix both, do NOT escalate |

**Only escalate to Brian when BOTH layers are healthy AND the metric problem persists.**

## Session-Specific Examples (Sep 6 2026)
- **Oliabo-lead**: Healthy gateway but `last_run_at` stale since Jun 15 (Layer 1) + querying wrong table (Layer 2)
- **Vera-enrich-cycle-001**: Used 'prospecting' (category misused as skill) instead of enrichment-pipeline (Layer 2 misconfiguration)
- **DeepSeek enrichment jobs**: Showing `last_status: ok` with recent `last_run_at` but zero output due to negative balance (Layer 2 credential failure, not scheduler issue)

## Escalation Gate
When investigating a "healthy but silent" cron alert:
1. **Check Layer 1 first** — if scheduler is dead, the alert is a infrastructure issue, not a pipeline issue. Silent until fixed.
2. **If Layer 1 healthy, check Layer 2** — if job queries wrong table or has auth errors, fix the job config, do NOT escalate.
3. **If both layers healthy** — then check the metric (revenue, MSV throughput, etc.) and escalate per normal cooldown gates.

## Key Reference
See `references/sep04-2026-pre-run-discrepancy.md` for the session that confirmed this pattern fleet-wide, including the DeepSeek balance crisis (−$0.35 @ 22:40 UTC Sep 4) and the 115 people records with NULL occupation that prevent targeted enrichment routing.