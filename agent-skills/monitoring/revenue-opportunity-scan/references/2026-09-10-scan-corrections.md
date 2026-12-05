# Verified scan corrections — 2026-09-10

This reference records the live-schema and execution lessons from the 2026-09-10 revenue scan. It is a session-specific correction sheet; re-verify schemas and timestamps on every run.

## Canonical locations verified in this run

- `ecosystem_central.public.marketplace_listings`
- `ecosystem_central.public.deal_pipeline`
- `ecosystem_central.public.crypto_intel_log`
- `altair.altair.mlm_companies`
- `altair.altair.content_ideas`
- `altair.public.knowledge_bridge` for scan pushes

Do not redirect MLM to `business_prospects` or content to the ecosystem-central table unless the verified canonical table is absent. The same names exist in multiple databases with different schemas.

## Cutoff and delta rules

Use the previous scan's own KB timestamp, not a guessed clock time:

```sql
SELECT MAX(created_at)
FROM public.knowledge_bridge
WHERE source = 'altair_revenue_scan';
```

Use each table's discovery/update column: `created_at`/`last_seen` for marketplace, `created_at`/`updated_at` for deals, `discovered_at` for crypto, `created_at`/`updated_at` for MLM, and `created_at` for `altair.content_ideas`.

## Marketplace sanity gate

Compute Buy Score as `(market_value / NULLIF(price,0)) * 100`; there is no stored `buy_score` column. A candidate is not actionable until all of these are true:

- active status;
- non-Jawa and non-typo-sniper source, or independently verified comps;
- sane, non-repeated market value;
- `deal_flags->>'liveness'` is not `DEAD_*`;
- title describes a complete sellable item, not a bracket, fan kit, holder, cover, or other accessory;
- modeled gross clears Brian's $150 floor.

In the 2026-09-10 window, 31 rows computed above 200%, but all were typo-sniper false positives; the genuine non-Jawa/non-typo count was zero. The two Tesla matches were not-working M40 parts listings, not valid GPU flips.

## DIDS: distinguish ingest scoring from continuous grading

Do not answer “is DIDS wired?” from the existence of `dids_score` alone. Check both:

1. New `DISCOVERED` rows: how many have `dids_score > 0`?
2. `grading_results.graded_at`: is the continuous grader producing recent output?

In this run, 343 new `GRADED` rows were scored, while 18 new `DISCOVERED` rows had `dids_score = 0`; `grading_results.graded_at` was stale at 2026-08-29 22:07 CT. Report these as separate facts: ingest scoring is present, continuous grading is stale. Do not infer a missing script without checking the live service/script state.

## Safe knowledge-bridge writes

The verified scan target is `altair.public.knowledge_bridge` with `(id, source, target, message, created_at)`. Insert with `psql -d altair`.

Shell double quotes expand `$`, which can corrupt dollar amounts in the stored message. Use a dollar-quoted SQL literal, a parameterized client, or single-quoted shell quoting. Immediately read the row back and verify the exact text. In this run, a shell-expanded insertion produced a malformed message; the row was corrected by the table owner and the duplicate replacement was removed.

## No-change policy

Do not push KB messages for healthy/no-change tables. Push only actionable deltas. For this scan, crypto had zero actionable alerts, MLM had zero new/status changes, and content had zero new high-volume keywords, so no messages were warranted for those tables.