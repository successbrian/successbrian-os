# Session: Production Reaction Engine — Sep 5 2026 19:47 CDT

## Trigger
`production_reactions.py --dry-run` at 19:47 CDT returned: **"No active alerts to react to."**

## Context: Pre-run script vs dry-run discrepancy (19:32 → 19:45)

The pre-run script (collected before this session) showed 4 alerts being reacted to:
- `msv_pipeline.msv_enrich_throughput` — 82/400 (HUP restart of 27 PIDs sent)
- `revenue.revenue_hour` — 0/6.85 (pipeline diagnosed, escalations suppressed)
- `vera_enricher.vera_throughput` — 0/100 (worker restarted, ineffective)
- `email_engagement.email_engagement_hour` — 0/5 (pipeline checked, 0 enriched records)

By the time `--dry-run` ran at 19:47, all 4 alerts had been **acknowledged at 19:45:01-03** by the ecosystem-health-scan monitoring cycle (msv_spotchecks `check_time` = 19:45:02). `get_active_alerts()` filters `WHERE resolved = false AND acknowledged = false` → returns 0 rows → "No active alerts."

## Key Learning: Monitoring cycle acknowledgment timing

**The ecosystem-health-scan monitoring cron runs every 15 minutes** (spotchecks at :15, :30, :45 past each hour). As part of its cycle, it **acknowledges all active alerts**. This creates a **timing window**:

- Alerts triggered at :32 → acknowledged at :45 (same cycle)
- `--dry-run` at :47 → "No active alerts to react to" (all acknowledged)
- Underlying problems persist but are invisible to the dry-run

**Pattern for future sessions**: When dry-run says "No active alerts," check `production_alerts` for `acknowledged = true AND resolved = false` to find recently-acknowledged-but-unresolved alerts. Also check `msv_spotchecks.check_time` to confirm when monitoring last ran.

## DeepSeek 401 auth failure (confirmed)

Outbox message at 18:42:33 CDT:
> 🔴 DEEPSEEK AUTH FAILURE — HTTP 401 (not 402). Balance check at 15:10 UTC shows auth_failed, balance_rub=null. Fallback chain active: kilo-auto/free ✅, nvidia/nemotron-3.5-lightning:free ✅, minimax/minimax-m3:free ✅. stepfun/step-3.7-flash:free ❌ 503.

**HTTP 401 = key invalid/expired** (not just balance). Key belongs to InstantlyClaw.com. Manual review required at platform.deepseek.com/account.

## MSV HUP partial recovery

Pre-run script sent HUP to 27 `msv_scraper.py` PIDs. MSV throughput improved from 33→82/hr (target 400). Partial recovery — acknowledge but monitor for re-trigger.

## Cooldown check

`should_escalate_to_brian()` for all 4 pipeline.metric pairs returns False (last outbox escalations: email/vera at 18:15:27, revenue at 15:30:15 — all within 6h cooldown).

## Decision

No new fixable problems. Fixes already executed by pre-run script. Cooldowns active. DeepSeek hard-stop known and documented.

→ **[SILENT]**