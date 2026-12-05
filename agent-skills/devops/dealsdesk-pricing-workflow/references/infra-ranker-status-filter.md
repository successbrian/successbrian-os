# Infrastructure Ranker — status filter & stale-row cleanup (Aug 2026)

## What
`rank_infra.py --all-pending` is the DealsDesk threshold-gated hardware procurement ranker (BUY/HOLD/SKIP). It scores `marketplace_listings WHERE scraped_via='infra_sourcing'` and writes `infra_rankings` (public schema, DB `ecosystem_central`). Script path: `/home/successbrian/.hermes/profiles/dealsdesk/scripts/rank_infra.py`.

Run: `python3 rank_infra.py --all-pending --min-score 30`

## The bug (fixed Aug 2026)
The `--all-pending` query had no `status` filter, so it ranked ALL `infra_sourcing` rows: 207 total = 130 active + 51 deleted + 24 ended + 2 dropped. Result: 68 ranked (min-score 30), of which 26 were dead — including 5 `deleted` listings and 3 "TEST" fixtures with empty URLs inside the top-12 BUY picks.

Fix (one line in the `elif args.all_pending:` branch):
```python
SELECT * FROM marketplace_listings
WHERE scraped_via = 'infra_sourcing'
  AND status = 'active'
ORDER BY deal_tier DESC, discount_pct DESC NULLS LAST
```

## `marketplace_listings.status` values
- `active`  — live, rankable
- `deleted` — seller removed; NEVER rank
- `ended`   — auction/BIN over; NEVER rank
- `dropped` — scraper dropped it; NEVER rank

## Stale-row cleanup (post-run, always)
The ranker UPSERTs only rows with `score >= min_score`, so listings that later drop below threshold leave stale rows in `infra_rankings` (old `ranked_at`). After every run, purge both:
```sql
-- dead listings
DELETE FROM infra_rankings r USING marketplace_listings l
WHERE r.listing_id = l.id AND l.scraped_via='infra_sourcing' AND l.status <> 'active';

-- stale rows from prior runs (ranked_at older than this run)
DELETE FROM infra_rankings r USING marketplace_listings l
WHERE r.listing_id = l.id AND l.scraped_via='infra_sourcing' AND r.ranked_at < NOW() - interval '1 hour';
```

## Test-fixture signal
Rows with empty `url` and/or "TEST"/"Test Trigger" in `title` are scraper test fixtures, not real listings. Their `market_value` is often a round number (e.g. exactly 420.00 with 16.67% discount). Exclude before trusting a BUY call.

## Known scoring limitations (observed Aug 14, 2026 — still open)
1. **VRAM capacity is invisible to workload-fit.** A 6GB RTX A2000 and a 12GB RTX A2000 both score 30.0 and map to "P0 GPU Inference (vLLM)". The ranker keys on GPU model name, not VRAM size — but for vLLM the VRAM delta is material (6GB barely fits a 3B model). A2000 6GB cards surfaced in the top-7 BUY tier at the same 91.0 score as the 12GB. Escalate to DealsDesk before trusting any BUY that hinges on VRAM.
2. **"Untested" condition is not risk-adjusted.** A Tesla T4 16GB listed "Untested" still scored 83 BUY (listing 790196, $400). The risk-adjustment axis doesn't read the condition/untested signal. Manual flag on any BUY whose `condition` contains "untested"/"as-is".

## Row-count gotcha (naive JOIN returns more than the run reported)
`infra_rankings` is a **persistent, UPSERT-only** table — the ranker never deletes sub-threshold rows, so it accumulates history across runs. The "Total ranked: 45" line reflects ONLY this run's `--all-pending --min-score` output. A direct `SELECT ... JOIN infra_rankings WHERE score >= 30` returned 50 rows (5 stale rows from prior runs mixed in). When reporting or auditing, always scope by the current run's `ranked_at`, or join against `status='active'` listings and treat the table as historical — do not equate row count with "ranked this run". See cleanup SQL above; if counts still diverge, the stale-row purge was skipped.

## Reporting query — correct column names (verified Aug 26, 2026)

`infra_rankings` uses `est_total_cost` and `primary_workload` — NOT `est_cost`/`workload_type`. Guessing the old names throws `column r.workload_type does not exist`. Ready-to-paste reporting query (joins titles/URLs for the report):

```sql
SELECT r.listing_id, r.score, r.recommendation, r.primary_workload, r.est_total_cost,
       r.strategic_tags_matched, m.title, m.url
FROM infra_rankings r
LEFT JOIN marketplace_listings m ON m.id = r.listing_id
WHERE r.score >= 30 AND r.ranked_at >= NOW() - interval '1 hour'
ORDER BY r.score DESC, r.listing_id DESC;
```

Scope by `ranked_at >= NOW() - interval '1 hour'` so you report ONLY this run's rows, not accumulated history (see row-count gotcha below).

## `mv_inflated` tag is not a disqualifier

A BUY can carry `{mv_inflated}` in `strategic_tags_matched` while still being a legit Steal. Observed Aug 26: listing 794420 (Dell RTX A2000 12GB) scored 91.0 BUY with `{mv_inflated, VERITON_GPU_UPGRADE}` and a 31% "Steal" discount (mv $710.99 vs ask $489.99). The tag flags an elevated market_value, not a bad buy. When it appears, spot-check the comp (market_value vs price + condition) before firing — don't auto-demote.

## Duplicate-listing dedup in BUY reports (observed Aug 26, 2026)

A run returning 14 BUY recommendations contained only **6 unique eBay listings** — the same physical eBay listing is often re-scraped and re-keyed under multiple `marketplace_listings.id` values. Observed pairs in the Aug 26 run:

- `799308` ↔ `792833` (same URL, HP Tesla T4 P09571-001, $435)
- `799306` ↔ `782525` (same URL, Tesla T4 100H high-profile, $449.99)
- `799312` ↔ `794416` (same URL, Tesla T4 PG183, $439.20)
- `799311` ↔ `799310` (same URL pattern, Tesla T4 PCIe x16, $429.99)

**Why this happens:** the scraper emits a new `marketplace_listings.id` for each re-scrape pass without checking prior IDs. There is no `UNIQUE(source, source_id)` constraint and no pre-INSERT `ON CONFLICT` on the ingest path.

**Operational rule:** when reporting or acting on BUY tiers, dedupe by `marketplace_listings.url` first. The unique-URL count is the real "deals to action" number, not the raw BUY row count. Quick audit query:

```sql
SELECT url, COUNT(*) AS dupes, MIN(r.score) AS best_score, MIN(r.est_total_cost) AS lowest_cost,
       array_agg(r.listing_id ORDER BY r.score DESC) AS ids
FROM infra_rankings r
JOIN marketplace_listings m ON m.id = r.listing_id
WHERE r.recommendation = 'BUY' AND r.ranked_at >= NOW() - interval '1 hour'
GROUP BY url HAVING COUNT(*) > 1;
```

**Fix to schedule** (dealsdesk/ingest owner): add `UNIQUE(source, source_id)` to `marketplace_listings` and convert the scraper's INSERT to `ON CONFLICT (source, source_id) DO UPDATE SET price=EXCLUDED.price, last_seen=NOW()`. Until that lands, expect every BUY report to be inflated ~2x by duplicates.

## Verification pattern
Ad-hoc verify script (tempfile under /tmp, `hermes-verify-` prefix) that:
1. greps source for the `status = 'active'` filter,
2. re-runs the exact query asserting all rows `status='active'` AND count == active count,
3. asserts `infra_rankings` has zero non-active rows.

Exit 0 on all-pass; remove the temp file after.
