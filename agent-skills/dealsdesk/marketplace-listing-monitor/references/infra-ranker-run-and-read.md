# DealsDesk Infrastructure Ranker — run & read

`rank_infra.py` scores/prioritizes eBay infra-sourcing listings and writes to `infra_rankings`.

## Invoke
```bash
cd /home/successbrian/.hermes/profiles/dealsdesk/scripts
python3 rank_infra.py --all-pending --min-score 30
```
Flags:
- `--all-pending` — score every pending listing (not just new).
- `--min-score N` — report threshold (rows scoring below it are still written but not printed in stdout).

Stdout prints a table (`ID Score Rec Workload Continuity Complete Power Strategic Risk Resale EstCost Workload-Type`), then `Total ranked: N` and `Results saved to infra_rankings table.` Exit 0 = committed.

## Where results land — PostgreSQL, NOT SQLite
Writes PostgreSQL `ecosystem_central.infra_rankings` (DB_CONFIG in `rank_infra.py`: host `localhost`, user `successbrian`, db `ecosystem_central`). The SQLite `dealsdesk_inventory.db` is a DIFFERENT store (holds `system_library_*` model tables) — do not look for rankings there; its table list is empty of any ranking data.

## Reading fresh results — `ranked_at` accumulation gotcha
`infra_rankings` ACCUMULATES across runs (PK = `listing_id`, upserted each run). Stdout's `Total ranked: N` counts only THIS run's rows; the table still holds every earlier run's rows. A naive `WHERE recommendation='BUY'` mixes stale + fresh. Isolate the latest run by `ranked_at`:

```sql
SELECT * FROM infra_rankings WHERE ranked_at > now() - interval '10 minutes';
```

For actionable detail, join to listings for title/price/url:

```sql
SELECT r.listing_id, r.score, r.recommendation, r.est_total_cost, r.primary_workload,
       r.strategic_tags_matched, r.missing_components, r.risk_flags,
       m.title, m.price, m.url
FROM infra_rankings r
LEFT JOIN marketplace_listings m ON m.id = r.listing_id
WHERE r.recommendation = 'BUY'
ORDER BY r.score DESC, r.est_total_cost ASC;
```

## Schema & semantics (`infra_rankings`)
- `recommendation` enum: `BUY` / `HOLD` / `SKIP`.
- `score` (0–100) = sum of 7 components: `workload_fit_score`, `platform_continuity_score`, `completeness_score`, `power_efficiency_score`, `strategic_unblock_score`, `risk_adjustment_score`, `resale_option_score`.
- `strategic_tags_matched` text[] — the key prioritizer. Examples: `VLLM_GPU_DEPLOY` (Tesla T4 16GB, ~83.0), `VERITON_GPU_UPGRADE` (RTX A2000 12GB, ~91.0). Higher score ⇔ listing satisfies a current build need.
- `missing_components` text[] — informational, e.g. `"Compatible host server with PCIe x16 + power"` on a bare GPU. Not a blocker by itself.
- `risk_flags` text[] — empty on clean rows (any non-empty entry is worth reviewing).
- `est_total_cost` numeric — completeness-adjusted cost estimate; may differ from `marketplace_listings.price`.
- `ranked_at` timestamptz default `now()`.

## Interpretation rule of thumb
BUY at ≥80 with a strategic tag = strong pick (usually a GPU for a named workload). SKIP rows typically fail `--min-score` on workload fit (e.g. a full tower or a storage-only SSD has no strategic tag). Bare GPUs showing `"Compatible host server with PCIe x16 + power"` as missing-component are normal and expected — the host-allocation decision is the human step.
