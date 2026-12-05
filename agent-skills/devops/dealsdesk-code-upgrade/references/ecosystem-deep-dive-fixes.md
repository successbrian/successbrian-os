# Ecosystem Deep Dive Fixes — Reference

## Overview

11 issues found in the ecosystem deep dive (Jul 26). Fixed via DealsDesk prompt at `/home/dealsdesk/prompts/ecosystem_deep_dive_fixes.md`.

## Issues Fixed

| # | Severity | Issue | Fix |
|---|----------|-------|-----|
| 1 | 🔴 Critical | vendor_enrichment.py queries non-existent `vendor_profiles` table | Changed to `vendor_reputation_score`; `reliability_score` → `overall_score` |
| 2 | 🔴 Critical | jawa.gg scraper `raw_listing` is string not dict | Added `isinstance` check before `.get()`; fix JSON parsing at line 1886 |
| 3 | 🔴 Critical | dealsdesk-agent.service crashed (NRestarts=1) | Check journalctl for crash reason; add health check restart policy |
| 4 | 🟡 Medium | price-intel-scanner.service FAILED (exit code 2) | Script missing or has import errors; investigate and fix |
| 5 | 🟡 Medium | nightly-pipeline-log.service FAILED (exit code 1) | Script missing or has import errors; investigate and fix |
| 6 | 🟡 Medium | JSON parse error in vendor discovery | Multiple JSON objects concatenated; fix `json.loads(m)` at line 1886 |
| 7 | 🟡 Medium | price_alerts have empty alert_type | Populate alert_type column in INSERT statements |
| 8 | 🟢 Low | datetime.utcnow() deprecation | Replace with `datetime.now(timezone.utc)` |
| 9 | 🟢 Low | platform_price_history has only 4 rows | Check if daily cron is running on schedule |
| 10 | 🟢 Low | deal_pipeline has only 13 rows | Check scraper for errors or rate limiting |
| 11 | 🟢 Low | vendor_discovery has only 2 rows | Increase vendor discovery frequency |

## Prompt Location

Full prompt for DealsDesk: `/home/dealsdesk/prompts/ecosystem_deep_dive_fixes.md`

## Key Patterns

- Always verify table names before referencing them in scripts
- JSON parsing must handle malformed/concatenated JSON gracefully
- Systemd services must point to existing scripts
- All price_alerts must have non-empty alert_type
- All cron jobs must produce log entries in PostgreSQL, not files