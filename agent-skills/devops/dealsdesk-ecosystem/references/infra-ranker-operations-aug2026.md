# Infrastructure Ranker Operations — Aug 2026

## rank_infra.py Execution

**Command:** `cd /home/successbrian/.hermes/profiles/dealsdesk/scripts && python3 rank_infra.py --all-pending --min-score 30 2>&1`

**Pattern:** 21 infra_sourcing listings evaluated → 10 ranked (score >= 30.0): 8 BUY (P0 GPU Inference vLLM, scores 83–91, est $320–$500) + 2 HOLD (General Compute, scores 68, est $430–$474)

### `--all-pending` Flag

- Selects `status = 'active'` listings with `scraped_via = 'infra_sourcing'`
- No `status = 'pending'` rows exist in `marketplace_listings`
- Flag name is legacy artifact from "awaiting ranking" concept

### `--min-score N` vs `gates.min_total_score`

- **CLI `--min-score N`** (default 30): *reporting* filter. Rows printed to stdout / written to `infra_rankings`. Below this → invisible, not saved.
- **`gates.min_total_score`** (in `weights.yaml`, currently 50): *decision* gate. Listing clears CLI filter but scores below 50 → forced `SKIP` recommendation regardless of component scores.
- **Heuristic:** Always check `recommendation`, not raw `score`, when deciding action priority.

### Post-Run Cleanup (per `infra-ranker-post-run-audit.md`)

1. **Purge dead listings**: `DELETE FROM infra_rankings r USING marketplace_listings l WHERE r.listing_id = l.id AND l.status <> 'active'`
2. **Purge stale rows**: `DELETE FROM infra_rankings r USING marketplace_listings l WHERE r.listing_id = l.id AND l.scraped_via = 'infra_sourcing' AND r.ranked_at < NOW() - interval '1 hour'`

**Verified:** Sep 4 2026 session pattern *"21 listings evaluated, 10 ranked (score >= 30.0): 8 BUY + 2 HOLD"* confirmed match.