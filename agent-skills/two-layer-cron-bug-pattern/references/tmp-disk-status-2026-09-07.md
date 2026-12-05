# /tmp Disk Usage — Sep 7 2026 Altair Ecosession Analysis

**Observation**: `/tmp` directory shows ~129G unaccounted usage across 2000+ files. The `tmp-cleanup` cron job runs successfully (last run: 2026-09-07T03:03:56 CDT) but the unaccounted space persists.

**Context**: Disk improved to 73% free (484G available, up from 89% at session start). Load average improved from 54.84 to 19.63 during the session.

**Finding**: Standard `tmp-cleanup` cleanup pattern does not account for this ~129G. May involve:
- Cache/work files from fleet processes (Playwright chromium instances, background jobs)
- Transient data from enrichment/scraping pipelines
- Agent working directories without explicit cleanup

**Recommendation**: 
1. Investigate top largest items in `/tmp` via `du -sh /tmp/* 2>/dev/null | sort -hr | head -20`
2. Identify process-specific temp dirs and add targeted cleanup
3. Consider adding a `du -sh /tmp/*` health check to the two-layer cron health checker (Layer 1 or 2 followup)
4. Document in fleet onboarding: "Expected ~100-150G transient /tmp usage from headless browser + agent workflows; investigate if >200G"

**Session Reference**: This observation was recorded during the :30 past the hour ecosystem analysis (2026-09-07 21:45 CDT). Added to `two-layer-cron-bug-pattern` skill references for fleet-wide visibility.

**Related**: Two-layer cron health checker confirmed the bug pattern (Layer 1: scheduler healthy but silent; Layer 2: correct table queries). The /tmp issue is a separate infrastructure monitoring item but shares the "healthy but silent" pattern theme — always verify dependency health alongside cron/scheduler health.