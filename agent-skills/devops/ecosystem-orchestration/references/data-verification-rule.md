# Data Verification Rule — PostgreSQL-First (Aug 8, 2026)

## Brian's Rule

> "If it's not in PostgreSQL with a verifiable source, it doesn't exist."

Any claim made by any agent MUST be backed by a queryable database record. No exceptions.

## What's Forbidden

- Reporting numbers from training context
- "Phase 2 found X" without X in the database
- Velocity data from weeks with zero real activity
- Placeholder names like "Absente Tax Owner", "Foreclosure Investor"
- Test entity IDs (TEST-MKT-, MKT-, LOW-, etc.)
- Claims without source URLs

## Audit Pattern

When an agent reports a number, verify:
1. Query the database for the exact count
2. Check entity IDs for test/placeholder prefixes
3. Confirm source URLs exist for external data
4. Cross-reference with velocity_events for revenue claims

## Purge Methodology

When unverifiable data is found:
1. Identify pattern (test IDs, placeholder names, synthetic weeks)
2. DELETE or MARK (add verified=false flag)
3. Log to `altair.event_log`
4. Update affected huddle agreements with [VERIFIED: ...] flag
5. Update altair.issues with corrected descriptions

## Example — Aug 8, 2026 Purge

| Data | Count | Issue |
|------|-------|-------|
| velocity_events | 47 | TEST-MKT- entity IDs |
| velocity_metrics | 10 | Test week Jul 6 + zero-activity week Jul 27 |
| real_estate_leads.json | 8 of 25 | Placeholder names |
| huddle agreements | 2 | Based on unverifiable data |

After purge: 1 real lead remained from 25.
