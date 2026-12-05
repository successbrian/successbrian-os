# Infrastructure Ranker (`rank_infra.py`) — Persistence & Schema

## Quick Reference

```
cd ~/.hermes/profiles/dealsdesk/scripts
python3 rank_infra.py --all-pending --min-score 30
```

## Data Flow

| Layer | Component | Location |
|---|---|---|
| Source | `marketplace_listings` (filtered by `scraped_via='infra_sourcing'` AND status='pending') | PostgreSQL `ecosystem_central` |
| Scoring | `rank_infra.py` — 8 criteria, weighted | Local script |
| Persistence | `infra_rankings` table | PostgreSQL `ecosystem_central` (NOT `dealsdesk_inventory.db`) |

## Critical: DB split

- **`dealsdesk_inventory.db` (SQLite)** — holds `system_library_models`, `system_library_configs`,
  `system_library_deployments`. It is the SBOS model library / build tracker. It does NOT hold infra rankings.
- **`ecosystem_central` (PostgreSQL)** — holds `marketplace_listings`, `inv_builds`, and `infra_rankings`.
  This is where the ranker writes its output.

### Host location — `ecosystem_central` is on `localhost`, NOT the remote Tailscale IP

`rank_infra.py` hardcodes `DB_CONFIG = {host: 'localhost', database: 'ecosystem_central'}`.
Do NOT connect to the remote Tailscale box (`100.118.53.47`) to verify DealsDesk ranker
writes — that host serves `people_unified` (and a different set of DBs), and querying
`infra_rankings` there returns `relation "infra_rankings" does not exist`. The correct
verify command is:

```bash
unset PGPASSWORD
psql -h localhost -U successbrian -d ecosystem_central \
  -c "SELECT MAX(ranked_at) FROM infra_rankings;"
```

The `100.118.53.47` host is only for `people_unified` / enrichment work — keep the two
hosts straight when verifying.

## `infra_rankings` schema

```sql
CREATE TABLE infra_rankings (
    listing_id                integer   PRIMARY KEY REFERENCES marketplace_listings(id),
    score                     numeric(6,2),
    recommendation            varchar(10),   -- BUY | HOLD | SKIP
    rationale                 text,
    workload_fit_score        numeric(5,2),
    platform_continuity_score numeric(5,2),
    completeness_score        numeric(5,2),
    power_efficiency_score    numeric(5,2),
    strategic_unblock_score   numeric(5,2),
    risk_adjustment_score     numeric(5,2),
    resale_option_score       numeric(5,2),
    missing_components        text[],
    est_total_cost            numeric(10,2),
    primary_workload          varchar(50),
    strategic_tags_matched    text[],
    risk_flags                text[],
    ranked_at                 timestamptz DEFAULT now()
);
```

## CLI ↔ DB column mapping (common trip-up)

The CLI table header abbreviates column names differently from the DB.

| CLI header | DB column |
|---|---|
| `Rec`         | `recommendation`   |
| `EstCost`     | `est_total_cost`   |
| `Workload Type` | `primary_workload` |
| `Score`       | `score`            |
| `ID`          | `listing_id`       |

## Verification queries

```sql
-- Action breakdown
SELECT recommendation, COUNT(*) FROM infra_rankings GROUP BY recommendation;

-- Top BUY recs with cost + tags
SELECT listing_id, score, est_total_cost, primary_workload, strategic_tags_matched
FROM infra_rankings
WHERE recommendation = 'BUY'
ORDER BY score DESC;
```

### CRITICAL: `infra_rankings` accumulates across runs — do NOT use `COUNT(*)` for parity

`rank_infra.py` upserts by `listing_id` (`ON CONFLICT (listing_id) DO UPDATE`) and never
truncates. So `SELECT COUNT(*) FROM infra_rankings` returns the TOTAL rows across ALL runs,
not "Total ranked: N" from the current run's CLI output. On the Aug 31 run, the CLI said
`Total ranked: 36` but `infra_rankings` held 45 rows (13 BUY / 18 HOLD / 14 SKIP) — the
extra 9 were prior-run listings that scored below this run's `min_score=30` threshold but
were never deleted. To verify the CURRENT run landed, check freshness via `ranked_at`, not
row count:

```sql
-- Freshness check (NOT parity): latest write timestamp + how many rows were touched just now
SELECT MAX(ranked_at) AS last_ranked, COUNT(*) FILTER (WHERE ranked_at > now() - interval '5 minutes') AS touched_recently
FROM infra_rankings;
```

### Resolving top BUY items to physical hardware (verified pattern)

The ranker CLI prints only IDs + scores, not the hardware. Join back to the source table
(the source is `marketplace_listings`, NOT a separate `infra_sourcing` table — that relation
does not exist and a naive JOIN errors):

```sql
SELECT r.listing_id, r.score, r.est_total_cost, LEFT(m.title, 65) AS title
FROM infra_rankings r
LEFT JOIN marketplace_listings m ON m.id = r.listing_id
WHERE r.recommendation = 'BUY'
ORDER BY r.score DESC, r.est_total_cost ASC;
```

## Reading the two most decision-relevant score columns

**`platform_continuity_score` = stock depth, not quality.** It is the single most
important number for separating "fleet-buildable" from "one-off" BUYs:

- `8.0` → stock depth exists (multiple units available) → BUY is fleet-relevant.
- `0.0` → single-unit / last-item listing → BUY is a one-off. A BUY with continuity 0
  is still a legit single purchase, but it does NOT seed a fleet. When a run produces a
  cluster of BUYs, prioritize the continuity-8.0 subset for fleet planning and treat the
  continuity-0.0 BUYs as opportunistic singles.

Real Aug 31 2026 pattern: 13 BUYs, only 3 had continuity 8.0 (RTX A2000 12GB / T4 16GB
at $320–450); the other 10 were continuity 0.0. The 3 continuity-rich cards are the fleet
seeds.

**`primary_workload` label vs `recommendation` can disagree — trust the recommendation.**
The workload label is a rough classifier; the recommendation gate is the actual decision.
Aug 31 example: Tesla M40 (12GB GDDR5, Maxwell) listings were labeled `P0 GPU Inference
(Budget)` yet correctly HOLD'd at 68.0 because Maxwell lacks modern CUDA/vLLM support.
The label made them LOOK like priority buys at $50–106; the recommendation field stopped
them. When the two diverge, verify the GPU architecture manually before acting:

- **vLLM-capable at low cost**: RTX A2000 (Ampere), Tesla T4 (Turing) — real inference cards.
- **NOT vLLM-capable (Maxwell/Kepler, e.g. Tesla M40/M60/K80, GTX 900/700 series)**:
  no modern CUDA, useless for inference fleets regardless of a tempting price tag.

## Identifying what top listings actually ARE

The ranker CLI prints IDs + scores + workload tags, NOT the physical hardware. To
see what a BUY item is, query the SOURCE table — but its schema differs from
`infra_rankings`, and this is a common trip-up:

- `marketplace_listings` has **no** `gpu_model` / `gpu_vram_gb` / `cpu_model`
  columns (a `SELECT gpu_model ...` will error). Specs are parsed into
  `parsed_specs` (text), which is frequently EMPTY for GPU cards.
- The `title` is the reliable carrier of the model (e.g. "Tesla T4 16GB",
  "RTX A2000 12GB", "RTX A2000 6GB").
- A `completeness_score` of 0 in the ranker output usually means `parsed_specs`
  (and the spec metadata) is unpopulated — verify VRAM/model manually before
  bulk-buying anything with completeness 0.

```sql
SELECT id, title, price, deal_tier, parsed_specs
FROM marketplace_listings
WHERE id IN (<top BUY ids>)
ORDER BY price;
```

(`marketplace_listings` has 51 columns; the full list is available via
`information_schema.columns`.)

## Typical Runs (recent)\n\n- **Sep 5 2026**: 129 pending `infra_sourcing` rows → 37 ranked (min_score ≥ 30):\n  17 BUY / 13 HOLD / 7 SKIP. All top BUYs: P0 GPU Inference (vLLM) workloads\n  (RTX A2000/Tesla T4 cluster at $320–450 range). Continuity scores varied.\n- **Sep 1 2026**: 131 pending `infra_sourcing` rows → 35 ranked (min_score ≥ 30):\n  13 BUY / 12 HOLD / 10 SKIP. Top BUYs: HP Quadro RTX A2000 12GB ($435, 91.0),\n  PNY RTX A2000 6GB ($320, 91.0), Used RTX A2000 12GB ($450, 90.0), then Tesla T4 16GB\n  cluster at 83.0 (all `continuity=0.0`). Same BUY cluster as Aug 31 — A2000 + T4.\n- **Aug 31 2026**: 131 pending `infra_sourcing` rows scanned → 35 ranked (min_score ≥ 30):\n  13 BUY / 13 HOLD / 13 SKIP. BUY cluster = RTX A2000 (12GB/6GB) + Tesla T4 16GB, $320–450.\n  Only 3 of 13 BUYs had `continuity=8.0` (fleet seeds); rest continuity 0.0 (singles).\n- **Aug 29 2026**: 143 pending → 35 ranked: 13 BUY (83.0–91.0) / 8 HOLD / 14 SKIP.\n