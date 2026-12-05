# Infra Rankings DB Mapping (Aug 27, 2026)

## Script

```bash
cd /home/successbrian/.hermes/profiles/dealsdesk/scripts
python3 rank_infra.py --all-pending --min-score 30
```

## Database Configuration

The script's `DB_CONFIG` (hardcoded in `rank_infra.py`):

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'successbrian',
    'database': 'ecosystem_central'
}
```

**Critical:** The table is in `ecosystem_central.public.infra_rankings` —
NOT in `leads_db`. Querying `leads_db` returns "relation does not exist."

## Table Schema

```sql
\d public.infra_rankings
```

| Column | Type | Notes |
|--------|------|-------|
| `listing_id` | integer (PK) | -> `marketplace_listings.id` (FK) |
| `score` | numeric(6,2) | Final weighted score |
| `recommendation` | varchar(10) | BUY / HOLD / SKIP |
| `rationale` | text | Human-readable explanation |
| `workload_fit_score` | numeric(5,2) | |
| `platform_continuity_score` | numeric(5,2) | |
| `completeness_score` | numeric(5,2) | |
| `power_efficiency_score` | numeric(5,2) | |
| `strategic_unblock_score` | numeric(5,2) | |
| `risk_adjustment_score` | numeric(5,2) | |
| `resale_option_score` | numeric(5,2) | |
| `missing_components` | text[] | |
| `est_total_cost` | numeric(10,2) | |
| `primary_workload` | varchar(50) | P0 GPU Inference (vLLM) / General Compute / P1 Vector DB |
| `strategic_tags_matched` | text[] | |
| `risk_flags` | text[] | |
| `ranked_at` | timestamptz | Defaults to `now()` |

## CLI Output vs DB Column Name Mismatches

| CLI Header (rank_infra.py stdout) | DB Column |
|-----------------------------------|-----------|
| `ID` | `listing_id` |
| `Workload Type` | `primary_workload` |
| `EstCost` | `est_total_cost` |
| `Complete Power` | `completeness_score` + `power_efficiency_score` (combined in CLI) |
| `Strategic Risk` | `strategic_unblock_score` + `risk_adjustment_score` (combined in CLI) |
| `Resale` | `resale_option_score` |
| `Workload Continuity` | `platform_continuity_score` |
| `Rec` | `recommendation` |

## Common Queries

```sql
-- Top BUY recommendations
SELECT listing_id, score, recommendation, primary_workload, est_total_cost
FROM public.infra_rankings
WHERE recommendation='BUY'
ORDER BY score DESC;

-- Summary by workload
SELECT primary_workload,
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE recommendation='BUY') as buy,
  COUNT(*) FILTER (WHERE recommendation='HOLD') as hold,
  COUNT(*) FILTER (WHERE recommendation='SKIP') as skip,
  ROUND(AVG(score),1) as avg_score,
  SUM(est_total_cost) as total_est_cost
FROM public.infra_rankings
GROUP BY primary_workload
ORDER BY total DESC;

-- Join with marketplace_listings for titles/prices
SELECT r.listing_id, m.title, m.price, r.score, r.est_total_cost
FROM public.infra_rankings r
JOIN public.marketplace_listings m ON m.id = r.listing_id
WHERE r.recommendation='BUY'
ORDER BY r.score DESC;
```

## Aug 27 Run Results

- 148 listings processed, 40 ranked (min_score >= 30)
- 15 BUY, 16 HOLD, 27 SKIP
- All 15 BUY are P0 GPU Inference (vLLM) -- RTX A2000 / Tesla T4 cards
- All sources confirmed as `ebay`
- Top score: 91.00 (HP NVIDIA Quadro RTX A2000 12GB, $435)

## Gotchas

- `marketplace_listings` uses `id` (not `listing_id`) as PK
- The A2A agent status table `os_agent_status` is in the `altair` schema, not `public`
- The MSV spotchecks table `msv_spotchecks` is in the `altair` schema, not `public`
- Always `\d schema.table` before querying -- schemas matter
