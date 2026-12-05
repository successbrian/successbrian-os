# Sep 6 2026 Session Learnings

## DeepSeek Balance Hard Stop
- DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC) — confirmed hard stop for enrichment (not just forecast).
- Balance-check fix deployed: `scripts/check-deepseek-balance.sh` corrected config path to properly detect negative balance.
- Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks).

## Two-Layer Cron Bug Fleet-Wide Confirmation
- Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm).
- Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking).
- Any agent with "healthy but silent" cron must check BOTH layers.

## Session 2026-09-06 — Systemic DB Query & Reaction Map Gaps
- **Reaction engine / status DB mismatch**: The production reaction engine queries `ecosystem_central` DB for alerts while `production_status.py --json` queries `people_unified` and other DBs. Cross-DB query patterns mean alerts can be acknowledged in one DB but remain unresolved in another, creating blind spots where dry-run reports "no active alerts" but live DB verification reveals persistent issues.
- **Reaction map coverage gaps**: The reaction map in `production_reactions.py` lacks defined reactions for `flip_deals_24h`, `flips_day`, and `deals_sold_24h` metrics. These metrics can escalate in `production_alerts` without any defined fix function or escalation path, causing them to be silently skipped by `react_to_alert()`.
- **Specific alert states from this session**: `flip_deals_24h=0` escalated 2026-09-04, `flips_day=0` since 2026-09-03, `deals_sold_24h=0` escalated 2026-09-04. Additionally, `oliabo_leads.leads_with_email_hour=0` has been at 0 since 2026-09-01, suggesting a persistent pipeline issue rather than a transient anomaly.
- **Cooldown gate interaction**: Even when dry-run reports "No active alerts to react to," the `production_alerts` table may contain `acknowledged = true AND resolved = false` entries. The 6h `should_escalate_to_brian()` cooldown gate must be checked per (pipeline, metric) pair before assuming no escalation is needed. Alerts with expired cooldowns may still be suppressed if a sibling metric shares the same root cause (e.g., DeepSeek hard-stop).

## Data Quality Issues
- 115 people records from scout sources have NULL occupation — blocks targeted enrichment routing. Add NOT NULL + default 'unknown' at ingestion.
- 10 stale leads (>3d in new/empty status) need triage: bump/reassign/mark-cold.
- 1,155 Oliabo leads missing emails — Vera enrichment backlog is the single biggest revenue unblock.

## Prospecting Wins
- Mastodon prospecting WORKS for niche verticals: Oliabo-lead confirmed 10 real EVOO prospects via federated search.
- Only working B2B channel out of multiple tested — replicate across professional verticals.

## System Health
- Disk pressure relieved: 73% usage (484G free, improved from 89% AM).
- Load 19.63 (down from 54.84).
- /tmp ~129G unaccounted — investigate cleanup.

## Service Monitoring
- Enrichment service monitor cron job confirmed healthy and effective: no vera_enricher task query timeouts observed in logs (confirming the Sep 5 fix is working).
- Monitor successfully detected and restarted a failed service (verified-msv-scraper@2.service) during routine check.
- However, vera_enricher.vera_throughput alert remained critical (0.0/100.0) due to DeepSeek API key hard-stop (balance negative -$0.35), demonstrating that service restarts cannot resolve upstream authentication failures.