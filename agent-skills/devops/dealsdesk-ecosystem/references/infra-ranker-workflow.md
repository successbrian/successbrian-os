# DealsDesk Infra Ranker (`rank_infra.py`)

Scores and prioritizes `infra_sourcing` eBay hardware listings into BUY/HOLD/SKIP tiers for the AI-inference fleet. Run as a cron; output is the deliverable — rank, then flag the opportunity pattern for Brian (DealsDesk verifies prices, Brian makes the fleet call).

## Location & Invocation

- Script: `/home/successbrian/.hermes/profiles/dealsdesk/scripts/rank_infra.py`
- Rank all pending infra listings, min score 30:
  ```bash
  cd /home/successbrian/.hermes/profiles/dealsdesk/scripts && python3 rank_infra.py --all-pending --min-score 30 2>&1
  ```
- Flags: `--all-pending` (rank every `scraped_via='infra_sourcing'` listing with `status='active'`) or `--listing-id <id>` (single).
- ⚠️ **Important**: The ranker only processes listings where `status = 'active'` (not all pending), and orders results by `deal_tier DESC, discount_pct DESC NULLS LAST`. Only listings scoring ≥ `--min-score` are saved to the database.

## Data Model (gotchas — this is where queries fail)

- **DB is `ecosystem_central`** (Postgres, localhost, user `successbrian` via psycopg2). It is NOT any of the sqlite files in the dealsdesk profile dir (`dealsdesk_inventory.db`, `state.db`, `verification_evidence.db`, `cron/executions.db` are unrelated).
- Source listings live in `public.marketplace_listings` filtered by **`scraped_via = 'infra_sourcing'`**.
  - ⚠️ There is **NO table named `infra_sourcing`** — it is a value in the `scraped_via` column. `SELECT ... FROM infra_sourcing` fails with `relation "infra_sourcing" does not exist`. Filter on `marketplace_listings` instead.
- Results write to `public.infra_rankings` (INSERT — re-runs append, don't assume idempotent overwrite).

## `marketplace_listings` columns (no `platform` column)

Key columns: `id`, `source` (e.g. 'ebay'), `source_id`, `title`, `price` (numeric), `price_text`, `url`, `condition`, `location`, `category`, `subcategory`, `scraped_via`, `status`, `market_value`, `discount_pct`, `deal_tier`, `deal_flags` (jsonb), `strategic_tags` (text[]), `parsed_specs` (jsonb), `flip_score`.

- ⚠️ There is **NO `platform` column** — use `source` for the marketplace name.

## Scoring Model (output columns)

| Column | Meaning |
|--------|---------|
| Workload | 0–30, weighted by workload type (P0 GPU Inference / vLLM scores highest) |
| Continuity | 8 = GPU drops into existing server; 0 = needs new host/PSU headroom |
| Complete | 0–8, listing completeness |
| Power | 0–15, power/thermal fit |
| Strategic | 0–15, strategic value to fleet |
| Risk | 0–10, seller risk (penalties subtracted from max) |
| Resale | 0–5, resale value |
| EstCost | estimated cost |

Recommendation thresholds (observed Aug 2026): score ≥ 83 → BUY; ~68 → HOLD; ≤ 50 → SKIP.

## Reading the top tier (Aug 22 2026 example)

- 13 BUY recommendations, all P0 GPU Inference (vLLM): RTX A2000 6/12GB + Tesla T4 16GB.
- A2000s (5× @ 91.0) outscore T4s (8× @ 83.0) purely on **Continuity** (8.0 vs 0.0) — A2000 drops into existing low-PSU/low-profile servers; T4 wins on VRAM-per-dollar (16GB @ ~$440).
- ⚠️ Before recommending a GPU buy, cross-check against the locked fleet GPU decision (memory) and `references/t4-vs-a2000-gpu-decision.md` in the `infrastructure-planning` skill. The ranker is a deterministic signal, not the fleet call.
