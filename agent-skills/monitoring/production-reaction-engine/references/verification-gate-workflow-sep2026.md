# Verification Gate Workflow (Sep 2026)

This document captures the full verification gate pattern confirmed during the Sep 2026 production reaction engine sessions. It should be followed before any escalation or fix execution to prevent ineffective restarts and duplicate escalations.

## Full Verification Gate Sequence

```text
1. DRY-RUN: python3 production_reactions.py --dry-run
   └─ If "No active alerts to react to" → DO NOT conclude no alerts exist
   └─ Proceed to step 2 (monitoring cron acknowledges at :15, :30, :45, masking dry-run)

2. DB VERIFICATION: Query production_alerts for acknowledged=true AND resolved=false
   └─ If no such rows → genuinely no active unresolved alerts → [SILENT]
   └─ If rows exist → proceed to step 3

3. 6H COOLDOWN CHECK: should_escalate_to_brian(conn, pipeline_name, metric_name)
   └─ Pattern: f"%{pipeline}%{metric}%" AND f"%PRODUCTION ALERT%{pipeline}.{metric}%" 
     in successbrian_outbox within last 6h
   └─ Returns True only if NO match (cooldown expired)
   └─ If False → in cooldown, suppress escalation (proceed to dedup check)
   └─ If True → cooldown expired, proceed to step 4

4. DEEPSEEK HARD-STOP STATUS: check-deepseek-balance.sh
   └─ States: DEPROVISIONED (no config/balance) | negative balance (<$0) | HTTP 401/402
   └─ DEPROVISIONED = no API key or billing account exists
   └─ ALL DeepSeek-funded enrichment halts at any of these states
   └─ Manual action required at platform.deepseek.com/account to restore
   └─ If hard-stop active → SKIP DeepSeek-dependent fixes (vera, email, oliabo email)
   └─ If no hard-stop → proceed to step 5

5. STALE-RECOVERY CHECK: production_hourly latest hour_bucket
   └─ Get latest bucket value and alert_triggered flag
   └─ If latest bucket shows alert_triggered=false OR metric_value above threshold →
     alert is stale, metric self-corrected → DO NOT ESCALATE
   └─ If latest bucket still shows trigger + below threshold → not self-corrected

6. ROOT-CAUSE DEDUP GATE
   ├─ DeepSeek hard-stop siblings: vera_enricher.vera_throughput,
     email_engagement.email_engagement_hour, oliabo_leads.leads_with_email_hour
   └─ Only one escalation permitted for this root cause
   ├─ Revenue siblings: revenue.revenue_hour, revenue.deals_sold_24h,
     revenue.flip_deals_24h, revenue.revenue_day
   └─ Only one escalation permitted for zero-revenue root cause
   └─ Decision: if any sibling already escalated root cause → [SILENT]
     even if cooldown expired for this metric

7. FINAL DECISION:
   └─ If all checks pass with no actionable issues → [SILENT]
   └─ If genuine new escalation needed → execute fix, then escalate via
     escalate_to_brian() if still failing after escalate_after_minutes
```

## Key Patterns from Sep 2026 Sessions

### DeepSeek Hard-Stop States (3 distinct states)
| State | Indicator | Effect | Resolution |
|---|---|---|---|
| **DEPROVISIONED** | `DEEPSEEK_STATUS=DEPROVISIONED`, `DEEPSEEK_BALANCE=0` | No API key or billing account exists | Create account+key at platform.deepseek.com/account |
| **Negative balance** | `DEEPSEEK_BALANCE` < 0 (e.g., −$0.35) | Account exists but needs top-up | Top-up at platform.deepseek.com/account |
| **HTTP 401/402** | API returns 401 (auth_failed) or 402 (payment_required) | Key invalid/expired or payment required | Regenerate key or top-up |

**Sep 5 2026 confirmation**: DeepSeek returned HTTP 401 (auth_failed), not 402. Key is invalid/expired.

### Column Name Pitfalls
- `production_hourly`: uses `metric_value` (not `value`), `pipeline_name`/`metric_name` (not `pipeline`/`metric`), `hour_bucket` + `recorded_at` (not `created_at`)
- `successbrian_outbox`: uses `agent`, `message_text`, `priority`, `created_at` (not `sent_at`/`recipient`/`subject`)
- Always verify with `information_schema.columns` before trusting metric queries

### Monitoring Cron Timing
- Ecosystem-health-scan runs every 15 min (spotchecks at :15, :30, :45)
- Acknowledges ALL active alerts as part of cycle
- This masks dry-run: "No active alerts" only means no *unacknowledged* alerts
- **Always** query `production_alerts` for `acknowledged = true AND resolved = false` to find unresolved-but-acknowledged alerts

### Root-Cause Dedup Gates
| Domain | Sibling Metrics | Dedup Rule |
|---|---|---|
| **DeepSeek hard-stop** | vera_enricher.vera_throughput, email_engagement.email_engagement_hour, oliabo_leads.leads_with_email_hour | Escalating one sufficiently communicates root cause to Brian; only escalate if cooldown expired, no sibling in cooldown covers same root cause, alert is critical, no partial-recovery fix in progress |
| **Zero revenue** | revenue.revenue_hour, revenue.deals_sold_24h, revenue.flip_deals_24h, revenue.revenue_day | Same pattern — revenue.* siblings share same zero-revenue root cause |

### Verification Gate Outcomes (Sep 2026)
- **Session 2026-09-07**: Full gate → [SILENT] (dry-run empty + cooldowns blocked + DeepSeek DEPROVISIONED + root-cause dedup)
- **Session 2026-09-06**: Gate confirmed [SILENT] after fixes applied + cooldown verification + stale-recovery
- **Session 2026-09-05**: Gate confirmed correct decisions both ways (escalate when warranted, [SILENT] when not)

## Support Files Referenced
- `references/vera-deepseek-hard-stop-guidance.md` — DeepSeek hard-stop procedure details
- `references/sql-verification-patterns.md` — Column-name pitfalls and cooldown SQL pattern
- `references/2026-09-05-late-cron-cooldown-verification.md` — Cooldown + dedup gate details
- `references/2026-09-07-cron-silent-validation.md` — Stale alert recovery check
- `references/2026-09-05-1947-silent-session.md` — Monitoring cron acknowledgment timing
- `references/sep6-2026-cooldown-dedup-validation.md` — Root-cause dedup confirmation