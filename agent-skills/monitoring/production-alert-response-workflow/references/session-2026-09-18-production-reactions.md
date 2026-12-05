Session 2026-09-18 Production Reactions — Key Learnings

## Dry-run workflow (confirmed this session)
`production_reactions.py --dry-run` returns "No active alerts to react to" when all alerts are acknowledged. The script only iterates `production_alerts WHERE resolved=false AND acknowledged=false`. Pre-run script output listing fix actions from prior sessions must NOT be treated as evidence those fixes need running NOW — always verify against actual `--dry-run` result and live DB state.

## Verification gate steps (from production-reaction-engine)
1. Dry-run — always `--dry-run` first (authoritative source for defined reactions)
2. DB state — query `production_alerts` for `acknowledged=true AND resolved=false`
3. 6h cooldown — check `should_escalate_to_brian()` per (pipeline, metric) via `successbrian_outbox`
4. DeepSeek hard-stop — verify status; DEPROVISIONED/negative/HTTP 401 blocks all DeepSeek-dependent fixes
5. Stale-recovery — cross-check latest `production_hourly` bucket; `alert_triggered=false` means recovered
6. Root-cause dedup — only one escalation per shared root cause across siblings

## Personal_signups_hourly removal (Sep 18)
This metric was REMOVED — it had a broken 0.0416/hr threshold that fired every hour (intended as daily fraction 0.0416 ≈ 1/24). The correct action for an obviously broken threshold is removal, not further tuning. Three versions of the script existed (workspace root, scripts/, gotbackup-agent-output) with fragmentation causing 0 leads from 758 candidates; 5,188 viable records in DB. All three versions now pass verification with production SQL filter pattern.

## Cooldown suppression pattern
When `should_escalate_to_brian` returns False (outbox has entry within 6h), do NOT re-escalate Brian even if metric still at 0. The script handles this automatically. Confirmed Sep 18 00:37 CDT: revenue at 0 with active cooldown — no new escalation written.

## Diagnostic vs restart fix types
The reaction map has two fix types: `restart_*` (restart_msv_lookup, restart_msv_enrich, restart_vera_worker, restart_holehe — actionable fixes that can resolve the problem) and `check_*` (check_oliabo_scrapers, check_email_pipeline, check_revenue_pipeline — diagnostic, return True/False but don't fix anything). Per Brian's standing order: "execute fixes ONLY for metrics that have a defined auto-fix AND where live DB verification confirms the problem still exists" — this means restart-type fixes only. Diagnostic checks are information-gathering, not fixes — when all alerts are acknowledged and only diagnostics are available for remaining metrics, respect cooldowns and report deltas without executing.

## Cascade: Vera → Email → Revenue
When Vera throughput is 0, cascade downstream: email enrichment returns 0 enriched records → email engagement shows 0 opens/clicks → revenue velocity_events ingests nothing. When Vera throughput is 0, DO NOT waste time diagnosing email and revenue independently — fix Vera first.

## MSV cooldown expiry isolated execution
When all metrics except MSV are in 6h cooldown, MSV is the only eligible restart-type fix target despite its alert being older and acknowledged. HUP'd 10 scraper + 10 enrichment processes; new scrapers auto-started but throughput remained 0 (2.48M pending, 0 in-progress). Lesson: when MSV cooldown expires alone, executing the fix is correct per Brian's standing order, but HUP alone won't break a deep-queue stall — verify downstream throughput after the fix, not just process liveness.

## Alphabetical ordering of reference files
Reference files in the `references/` directory should be ordered alphabetically by filename for discoverability. When adding new reference files, place them in alphabetical order among existing files.

## [SILENT] freeze pattern
When ALL the following conditions are met: (1) all alerts `acknowledged=true, resolved=false`, (2) `--dry-run` returns "No active alerts", (3) the only restart-type auto-fix (restart_vera_worker) targets an IDLE worker (0 pending tasks), (4) all other metrics have diagnostic-only fixes (check_*), and (5) escalation is cooldown-blocked → the result is [SILENT] even though genuine unresolved problems exist. This is a hard freeze — the system cannot self-heal. Monitor next hourly bucket for metric changes; escalate to Brian only when a fix becomes executable OR cooldown expires with no recovery.