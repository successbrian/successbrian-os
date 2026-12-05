# Data Purity Rule — PostgreSQL-First
# Established Aug 8, 2026 after ecosystem-wide purge

## The Rule

**If it's not queryable in PostgreSQL with a verifiable source URL, it does not exist.**

## What This Means

- Huddle reports must query LIVE database tables, not reference training context or session memory
- Revenue numbers come from `velocity_events` with real timestamps, not from training summaries
- Lead counts come from `SELECT COUNT(*)` queries, not from "Phase 2 found X"
- "11 cash buyers" means 11 rows in a database table, not a number in a markdown file
- Every agent claim must be reproducible: another agent running the same SQL gets the same number

## What Got Purged (Aug 8, 2026)

| Data | Count | Reason |
|------|-------|--------|
| velocity_events | 47 rows | Test entity IDs (TEST-MKT-*, MKT-*, LOW-*) |
| velocity_metrics | 10 rows | Test week (Jul 6) + zero-activity week (Jul 27) |
| real_estate_leads.json | 8 of 25 | Placeholder names ("Absente Tax Owner", "Foreclosure Investor") |
| huddle agreements | 2 flagged | Based on unverifiable test data (-$125 claim, 51 mobile home claim) |
| MSV scrapers | 15 of 19 | Dead-browser, misconfigured, blocked, idle — running but not producing |

## Verification Before Reporting

Before reporting ANY number or claim:
1. Query PostgreSQL for the actual current state
2. If the data doesn't exist in a table, say "data not available" — don't substitute from training context
3. If the number is from a past report, re-query — don't trust stale numbers
4. Trust raw events (velocity_events) over aggregated metrics (velocity_metrics) — metrics can be synthetic

## The -$125 Lesson

The Monetization Specialist huddle reported DealsDesk lost -$125. This came from `velocity_metrics` which aggregated test data from July 6. The raw `velocity_events` had entity IDs like TEST-MKT-001 through TEST-MKT-005 — clearly synthetic. The aggregated view hid this. Always trust raw events over aggregated views, and always inspect entity IDs for test patterns.

## Brian's Words (Aug 8, 2026)

"Get rid of all unverifiable data in our ecosystem. It's bull shit that we keep reporting things that never got verified, never got stored, was 'test data', etc. This stinky mess is holding up our future actions and knowledge."
