# Cycle #1177 — Cron Configuration Diagnostic Reference

**Date**: 2026-09-15
**Result**: 0 verified new prospects (848 raw, ALL rejected)
**Root cause**: Cron prompt pointed to workspace script with EMPTY SQL_FREE_EMAIL_FILTER

## Cron Job Configuration (what actually executed)

```
Job ID:    0d8049b65b69
Name:      gotbackup-heartbeat
Script:    cycle1177_find_apply.py
Workdir:   /home/successbrian/gotbackup-agent-output
Prompt:    Run: python3 /home/agents/workspace/cycle1177_find_apply.py
Last run:  2026-09-15T20:22:54-05:00
Last status: ok
```

**Key mismatch**: `workdir` says gotbackup-agent-output, but `prompt` explicitly runs `/home/agents/workspace/cycle1177_find_apply.py` — a DIFFERENT file with EMPTY filter.

## Three Script Versions (Cycle #1177)

| Location | SQL_FREE_EMAIL_FILTER | Status |
|----------|----------------------|--------|
| `/home/agents/workspace/cycle1177_find_apply.py` | `''` (EMPTY) | **BROKEN — cron ran this** |
| `/home/agents/workspace/scripts/cycle1177_find_apply.py` | Production regex + `ymail` | Correct (enhanced) |
| `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py` | Production regex | Correct (analysis copy) |

## Rejection Breakdown (848 candidates)
- ~85% bad email (role-based, free-email, join errors)
- ~5% placeholder names (Hugo Rosales, Michael Camacho, etc.)
- ~5-8% name/email mismatch
- ~3-5% duplicates (especially fastexpert_realtor)

## Contributing Factors
- DeepSeek balance NEGATIVE (-$0.35) — enrichment hard stop
- six_state_scraper 91% contamination (282/311 fresh non-free)
- health-scout AI-generated garbage names (Most Oplesam, Gly Coresetdrops, Rem Edikurnool, Alignlab AI)

## Viable Leads Available
Live DB diagnostic: 5,188 fresh non-free records across all 10 sources. Source data NOT depleted.

## Fix Options
A) Copy correct filter into workspace cycle1177 (quickest)
B) Update cron prompt to cycle1178 (correct filter in workspace, exists Sep 7)
C) Bump to cycle1179 (enhanced filter: production + ymail + charter.net) — needs copy to workspace