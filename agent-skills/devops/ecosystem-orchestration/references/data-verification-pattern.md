# Data Verification Pattern — Trust Raw Events, Not Aggregates
# Learned: Aug 8, 2026 — Brian corrected Altair on -$125 DealsDesk "loss"

## The Rule

**Never present derived metrics as facts without verifying the raw source data.**
Aggregated tables (velocity_metrics, dashboards, weekly rollups) can contain test data,
synthetic entries, or measurement errors that look real in aggregate but are garbage
at the event level.

## The Pattern

1. When a metric claims revenue/profit/loss → trace it to raw events
2. Check entity IDs — test data often has prefixes like `TEST-`, `MKT-`, `LOW-`
3. Check timestamps — is the data from a real operational period or a test burst?
4. Check provenance — which agent wrote it? Is `agent_source` a real agent or test?
5. If in doubt, ask Brian before presenting as fact

## Example: The -$125 That Wasn't

velocity_metrics showed marketplace: -$125 profit on 2 flips (week of Jul 6).
velocity_events revealed the truth:
- `TEST-MKT-001`: bought $140, "sold" $280 → test entry
- `TEST-MKT-003`: bought $85, never flipped → test entry
- `MKT-001`: bought $95, "sold" $150 → test entry
- `LOW-PASS-001`: listed/qualified, never bought → test entry

All entity IDs contained `TEST-` or synthetic prefixes. Zero real flips had occurred.
The metric was a measurement artifact, not a business loss.

## Corrective Actions Taken (Aug 8, 2026)

- Purged 47 test velocity_events (all `TEST-%`, `MKT-%`, `LOW-%` prefixes)
- Purged 5 test velocity_metrics rows (entire Jul 6 week)
- Updated altair.issues I-003 to reflect reality: pipeline never activated, not losing money

## When to Apply This Pattern

- Any time a revenue figure is cited in a huddle, briefing, or Brian report
- Any time a velocity_metrics row shows non-zero values
- Any time an entity_id pattern looks suspicious (prefixes, sequential numbers, low-####)
- Before presenting any "cost" or "loss" figure to Brian

## Brian's Reaction (Verbatim)

"ok, i dont believe there have been any actual flips. why do you feel dealsdesk lost -125?"
→ Brian's intuition was correct. The data was synthetic. Altair failed to verify.
