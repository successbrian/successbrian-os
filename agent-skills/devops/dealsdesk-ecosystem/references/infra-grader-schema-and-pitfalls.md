# Infra Grader — Schema, Queries, and Pitfalls

Verified Aug 13, 2026 against a live 6-hourly grader run. Companion to `infra-grader-scheduling.md`.

## grading_queue schema (don't guess column names)

The queue status column is `status` (VARCHAR), **NOT** `grading_status`. Valid values:

| status | meaning |
|--------|---------|
| `pending` | queued, awaiting grader |
| `done` | completed by the full pipeline |
| `skipped` | grader rejected it (no price / no HW indicator / discount < 10%) |
| `graded` | infra grader set a tier |
| `completed` | (rare) single-row legacy state |

Key columns: `id`, `listing_id` (FK → `marketplace_listings.id`), `priority` (int, default 5), `status`, `claimed_by`, `claimed_at`, `started_at`, `completed_at`, `attempts`, `max_attempts` (default 3), `error_text`, `created_at`.

**Critical:** infra items are NOT identified by `scraped_via = 'infra_sourcing'` alone. Manual pushes land under `manual_infra_sourcing`. Always filter both:
`ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')`.

## Quick status queries

```bash
# Overall queue state
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT status, COUNT(*) FROM grading_queue GROUP BY status ORDER BY 2 DESC;"

# Infra backlog only (pending infra items awaiting next grader cycle)
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT gq.status, COUNT(*) FROM grading_queue gq
   JOIN marketplace_listings ml ON gq.listing_id = ml.id
   WHERE ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
   GROUP BY gq.status ORDER BY 2 DESC;"

# Dump the pending infra items (title + price) to eyeball what's queued
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT gq.id, ml.id AS lid, ml.price, ml.title
   FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id = ml.id
   WHERE gq.status = 'pending'
     AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
   ORDER BY ml.price DESC NULLS LAST;"

# Recent graded infra items (check for tier flapping on the same SKU)
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT ml.title, ml.price, ml.market_value, ml.discount_pct, ml.deal_tier
   FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id = ml.id
   WHERE gq.status = 'graded'
     AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
   ORDER BY gq.completed_at DESC NULLS LAST LIMIT 10;"
```

## ⚠️ Pitfall — SearXNG market-value volatility → tier flapping

`grade_infra_local.py` derives `market_value` via `searxng_search(title)` which averages **every `$N` figure** it can regex out of the top 15 SearXNG results (`http://127.0.0.1:8889/search`). This is non-deterministic and noisy:

- Same SKU swung ~2.5× across cycles in one observed day: SuperMicro X9DR3-F graded `$550 → 74.6% → Insane` in a prior cycle, then `$217.60 → 34.9% → Steal` on the next run.
- The `market_value` column is therefore **not** a stable price oracle — it's a per-run average of whatever SearXNG happened to return.

**Implication:** Do NOT treat a single-cycle tier as final. Before acting on a snipe tier (especially for low-price, high-duplicate SKUs like Xeon CPUs and DDR3 RDIMMs), cross-check `marketplace_listings.market_value` history. Expect tier instability; a one-off `Insane` on an obscure SKU is often a SearXNG sampling artifact.

## Throughput: continuous push vs 6-hourly batch

`infra_sourcing_engine.py` pushes candidates continuously — a batch of 20+ rows can land within a single minute (observed: 23 rows created 06:28:42–06:29:40 in one minute). The grader is a 6-hourly batch capped at `LIMIT 50`, ordered by `price DESC NULLS LAST`.

Therefore a standing `pending` backlog is **normal**, not a stall. After any grader run, "Graded N items" while `pending` still shows rows means the sourcing engine has re-filled the queue faster than the 6-hourly drain. The grader filters out noise (`skipped`) via: no/`<1` price, no `hw_indicators` match, or discount `< 10%`.

## Grader tier thresholds (grade_infra_local.py)

```python
if discount >= 40: tier = "Insane"
elif discount >= 25: tier = "Steal"
elif discount >= 20: tier = "Excellent Deal"
elif discount >= 10: tier = "Deal"
else: skip
```

Note these differ from the canonical marketplace thresholds (Insane ≥80 / Steal ≥50 / Good). The infra grader uses its own looser scale because it grades salvage-value-adjusted items (no RAM/no SSD/no OS bonuses in `calculate_salvage()`).

## Already-allocated hardware that must NOT be re-procured

The infra sourcing engine occasionally re-finds GPUs that are already deployed. Before recommending procurement of a GPU candidate, check `owned_hardware` — e.g. **RTX A2000 6GB is already active in Veriton SFF-2** (re-surfaced as a pending candidate at $435.56 on Aug 13, 2026). The grader does NOT de-dup against `owned_hardware`; that check is on the human/procurement side.
