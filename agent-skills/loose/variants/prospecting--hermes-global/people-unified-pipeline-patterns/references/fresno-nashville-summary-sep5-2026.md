# Fresno Nashville Search Cycle - Sep 5, 2026

Execution of oliabo-nashville search cycle for Fresno metro under NPI-saturated conditions.

Key Results:
- NPI edge taxonomies: effectively saturated (99.1% dup in spot check)
- Meetup.com: 2 new leads (Jason Beghe, David Gantz)
- Direct web cURL: 13 new leads from wellness business sites
- Orphan reconciliation: 183 new pipeline links (highest yield)
- Total new people inserted: 15
- Pipeline links created: 15 + 183 = 198

Technical Fixes:
1. Bytes/string handling: Use .decode('utf-8', errors='replace') on curl responses
2. Orphan reconciliation: Added DISTINCT to temp table to avoid PK violations
3. Validation: Strict name/email/city filtering to prevent garbage inserts

Recommendations:
- Prioritize orphan reconciliation (150-200 links/cycle)
- Maintain Meetup.com extraction (1-5 new leads/cycle)
- Expand direct web cURL on wellness business sites
- Consider enrichment pivot for email-covered leads