# DealsDesk Infrastructure Ranking Details

## Script Location
/home/successbrian/.hermes/profiles/dealsdesk/scripts/rank_infra.py

## Usage
python3 rank_infra.py --all-pending --min-score 30

## Results Database
- Database: ecosystem_central
- Table: infra_rankings
- Foreign key: listing_id → marketplace_listings(id)

## Key Table Columns
- listing_id: integer (FK to marketplace_listings)
- score: numeric(6,2)
- recommendation: character varying(10) (BUY/HOLD/SKIP)
- rationale: text
- workload_fit_score: numeric(5,2)
- platform_continuity_score: numeric(5,2)
- completeness_score: numeric(5,2)
- power_efficiency_score: numeric(5,2)
- strategic_unblock_score: numeric(5,2)
- risk_adjustment_score: numeric(5,2)
- resale_option_score: numeric(5,2)
- missing_components: text[]
- est_total_cost: numeric(10,2)
- primary_workload: character varying(50)
- strategic_tags_matched: text[]
- risk_flags: text[]
- ranked_at: timestamp with time zone DEFAULT now()

## Scoring Components (Max 100 Points)
1. Workload Fit: 30 pts - Match to target workload (P0 GPU Inference vLLM, General Compute)
2. Platform Continuity: 8 pts - Compatibility with existing hardware ecosystem
3. Completeness: 8 pts - All required components included
4. Power Efficiency: 15 pts - Performance-per-watt optimization
5. Strategic Unblock: 15 pts - Enables strategic initiatives (VERITON_GPU_UPGRADE, VLLM_GPU_DEPLOY, X79 fleet)
6. Risk Adjustment: 10 pts - Mitigation of procurement/integration risks
7. Resale Option: 5 pts - Liquidation value if strategy changes

## Query Examples

### Basic Results Above Threshold
```sql
SELECT r.listing_id, r.score, r.recommendation, r.primary_workload,
       l.title, l.price
FROM infra_rankings r
JOIN marketplace_listings l ON r.listing_id = l.id
WHERE r.score >= 30
ORDER BY r.score DESC
```

### Top Recommendations (BUY)
```sql
SELECT r.listing_id, r.score, r.title, l.price, r.primary_workload
FROM infra_rankings r
JOIN marketplace_listings l ON r.listing_id = l.id
WHERE r.recommendation = 'BUY'
ORDER BY r.score DESC
```

### Hold Recommendations Needing Review
```sql
SELECT r.listing_id, r.score, r.missing_components, r.title, l.price
FROM infra_rankings r
JOIN marketplace_listings l ON r.listing_id = l.id
WHERE r.recommendation = 'HOLD'
ORDER BY r.score DESC
```