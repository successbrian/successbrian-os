# Infrastructure Ranker — Dual-Threshold Distinction

> Session-verified: running `rank_infra.py --all-pending --min-score 30` on 2026-08-25 and 2026-08-27.

## Two independent score thresholds (commonly confused)

| # | Name | Source | Layer | Semantically |
|---|------|--------|-------|--------------|
| 1 | `--min-score N` (default 30) | CLI flag | reporting/filtering | Which rows print to stdout AND get written to `infra_rankings`. Below it → invisible, never saved. |
| 2 | `gates.min_total_score` (= 50) | `weights.yaml` | decision | A row that cleared CLI #1 but scored below this is forced to `recommendation='SKIP'`. |

## Why this matters

- A listing scoring **40** is *written and printed* (clears CLI 30) but receives **SKIP**
  (fails the 50-point decision gate). It still appears in `infra_rankings` with all
  sub-scores, so downstream auditors see *why* it was rejected, not just that it vanished.
- A listing scoring **83+** with a clean gate passes to **BUY**.
- A listing scoring **12** is *never written at all* — it never existed in the table.

## Action implication

When prioritizing procurement work from `infra_rankings`, filter on
`recommendation` (BUY/HOLD/SKIP), **not** raw `score`. A 40-SKIP and an 83-BUY both
show up at `--min-score 30`; only `recommendation` separates them.

## Empirically observed runs

### 2026-08-25 18:17:40
23 listings scanned → 9 written at `--min-score 30`:
- 7 × BUY (scores 83, 91) — Tesla T4 / RTX A2000 for P0 GPU Inference (vLLM).
- 2 × SKIP (scores 40) — NVMe/Vector-DB-archive candidates below the 50-point gate.

Listing 794420 (Quadro RTX A2000) scored 91 **and** was flagged `mv_inflated` —
its market-value estimate is inflated, so the *real* discount vs. fair market is weaker
than the raw price suggests. Still a BUY by the gate, but the one candidate to sanity-
check against eBay sold-comps before committing.

### 2026-08-27 19:16:22
148 listings scanned → 40 written at `--min-score 30`:
- 9 × BUY (scores 83–91) — 8 × Tesla T4 + 1 × Quadro RTX A2000.
- 12 × HOLD (score 68) — X79 boards tagged `X79_FLEET_COMPLETION`.
- 19 × SKIP (score 30–58) — Vector DB / Archive or low-power General Compute.

### 2026-08-28 19:46
153 listings scanned → 41 written at `--min-score 30` → 45 rows in `infra_rankings` (45 distinct):
- 13 × BUY (scores 83–91) — **all** GPU cards: Quadro RTX A2000 6/12GB ($320–$450) +
  Tesla T4 16GB ($399.95–$449.99). Every one tagged `VERITON_GPU_UPGRADE` or `VLLM_GPU_DEPLOY`
  for the **P0 GPU Inference (vLLM)** workload. All missing the same blocker
  ("Compatible host server with PCIe x16 + power"). Avg BUY est_total_cost $422.62.
- 14 × HOLD (score 50–68) — General Compute, platform-matched but no strategic tag.
- 18 × SKIP (score 30–40) — below the 50-point gate (Vector DB / Archive / low-power).

BUY cohort is 100% GPU cards this cycle — the single densest procurement opportunity. Cheapest
BUY: listing 800516 (PNY RTX A2000 6GB) at $320, no risk flags. Tie-break rule from the
2026-08-27 section applies: sort the 10 identical-score (83.0) T4s by `est_total_cost ASC` +
empty `risk_flags`.

## T4 Cluster De-Duplication Pitfall (verified 2026-08-27)

When 5–10 listings all score identically (e.g., 8 Tesla T4s all at 83.0), the **score is
not differentiating** — it's the same workload/platform/strategic fit pattern. Real
differentiation is in `est_total_cost`, `condition`, and seller-specific risk flags.

**Action:** When you see 3+ identical scores, sort by `est_total_cost ASC` and filter
on `risk_flags` being empty. Don't treat raw `score DESC` as a total order when ties
are common — break ties on price, then condition, then freshness.

**Observed 2026-08-27:** 8 × Tesla T4 16GB all scoring 83.0, prices $400–$450 ($50 band).
All flagged `VLLM_GPU_DEPLOY` strategic tag. All missing the same blocker
(PCIe x16 host + power). Pick the cheapest + lowest-risk, not the highest-scored (they're
tied).

## VERITON_GPU_UPGRADE Strategic Tag (2026-08-27)

A new strategic tag in `weights.yaml` matched the Quadro RTX A2000 12GB (listing 798225)
to a **91.0 score** — the only listing this cycle that beat the 83-point T4 cluster. The
tag pre-vets the card for the Veriton small-form-factor deployment path.

**Caveat:** A high score from a strategic-tag match is conditional on the matching
deployment being real. If the Veriton is not actually queued for GPU upgrade, the 91 is
inflated by a strategic tag that has no target. Cross-reference the strategic tag with
the actual build queue in `dealsdesk.builds` before treating it as a true BUY.

**Quick check:**
```sql
SELECT b.id, b.name, b.status, b.estimated_cost, b.motherboard
FROM dealsdesk.builds b
WHERE b.name ILIKE '%veriton%' OR b.motherboard ILIKE '%veriton%';
```

## Source Table & weights.yaml (verified 2026-08-28)

The ranker does NOT read a table named `infra_sourcing`. It reads
`marketplace_listings WHERE scraped_via = 'infra_sourcing'` — `infra_sourcing` is the
`scraped_via` *value*, and `marketplace_listings` is the real table. Likewise,
`marketplace_listings` columns are `location` / `seller` / `condition` / `url` / `parsed_specs`
(jsonb), NOT `seller_location` / `seller_feedback`. Guessing these wasted one round of psql
calls (JOIN failed — no such column).

`weights.yaml` lives at `/home/successbrian/.hermes/profiles/dealsdesk/scripts/weights.yaml`
and is the single source of truth for gates and scoring factors:

| Section | Key | Value (Aug 2026) |
|---|---|---|
| gates | min_workload_fit | 10 (of 30) |
| gates | min_total_score | 50 (of 100) — below → forced SKIP |
| weights | workload_fit | 30 |
| weights | platform_continuity | 15 |
| weights | completeness | 10 |
| weights | power_efficiency | 15 |
| weights | strategic_unblock | 15 |
| weights | risk_adjustment | 10 |
| weights | resale_option_value | 5 |
| strategic_tags | P0_INFERENCE_READY | +15 bonus |
| strategic_tags | X79_FLEET_COMPLETION | +15 bonus |

## Debug flag: `--explain` (2026-08-28)

`python3 rank_infra.py --all-pending --min-score 30 --explain` prints a full per-factor
breakdown to stderr for every ranked listing: workload / continuity / complete / power /
strategic / risk / resale scores, missing-components list, est_total_cost, primary_workload,
strategic_tags_matched, and risk_flags. Use it when you need to audit WHY a listing earned
its score, not just what it scored.

## Always Verify Schema Before SELECT (2026-08-27)

A column name guess (e.g. `strategic_tags`) wasted one psql call. The actual column is
`strategic_tags_matched`. **Always `\\d infra_rankings` or query `information_schema.columns`**
before guessing column names** — schema names have evolved over multiple sessions and
docs can lag.

```sql
-- Safe schema query
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'infra_rankings'
ORDER BY ordinal_position;
```

## Reporting Template (cron-friendly)

When a cron-driven ranker run needs to be reported, structure the report as:
1. **Run metadata** — timestamp, listings scanned, threshold, count saved.
2. **BUY tier** — table with ID, score, item name, price, strategic tag, missing blockers.
3. **HOLD tier** — count + strategic tags + common missing-components pattern.
4. **SKIP tier** — count + reason clusters (vector-DB, low-power, etc.).
5. **Brian's call needed** — top 1–3 decision points (host purchase, strategic-tag validation, bulk unblock).

Keep the actionable signal concentrated in tier #1 and #5. HOLD/SKIP are for completeness, not action.

## Related
- `rank_infra.py` (weights.yaml `gates:` block) — defines `min_total_score`.
- `infra_rankings` table schema — see `dealsdesk-build-system` Infra Ranking Subsystem
  section (column `risk_flags` carries flags like `mv_inflated`, `used_pull`).
