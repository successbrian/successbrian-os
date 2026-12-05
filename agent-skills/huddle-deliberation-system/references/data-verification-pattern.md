# Data Verification Pattern — Trust Raw Events, Not Aggregated Metrics

## The Lesson (Aug 8, 2026)

The Monetization Specialist huddle queried `velocity_metrics` and reported:
> DealsDesk: -$125 loss on 2 flips

This was WRONG. Brian caught it immediately: "i dont believe there have been any actual flips."

Cross-checking `velocity_events` revealed every entity_id was `TEST-*` or `MKT-*` — synthetic test data. The -$125 was a math artifact of test entries, not real money. 47 test rows purged.

## The Pattern

Never report a number from an aggregated table without cross-checking raw source events.

```
1. Query the metric table:  SELECT * FROM velocity_metrics WHERE stream = 'X'
2. Query the raw events:    SELECT * FROM velocity_events WHERE stream = 'X'  
3. Match entity_ids between the two
4. Check entity_id patterns for test/synthetic markers:
   - TEST-*, MOCK-*, DEV-*, SYNTH-*, DEMO-*, SAMPLE-*
   - Generic IDs: MKT-001, DEAL-001, LEAD-001
5. If any entity_id matches a test pattern, flag it
6. Recompute the metric excluding test data before reporting
```

## When to Apply

- Revenue numbers (velocity_metrics, profit calculations)
- Deal/flip counts (deal_pipeline, marketplace_listings)
- Lead counts (oliabo_leads — check for fabricated leads)
- Any aggregated dashboard number presented to Brian
- Any claim with a dollar sign or a count over 100

## Cleanup

When test data is found:
1. Show the count of affected rows
2. DELETE with clear WHERE clause
3. Log the cleanup to altair.event_log
4. Correct any issues in altair.issues based on bad data
