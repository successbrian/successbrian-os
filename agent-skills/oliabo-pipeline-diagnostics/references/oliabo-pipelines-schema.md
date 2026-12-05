# Oliabo Pipelines Table

## Schema (verified 2026-11-23)
- Table: `ecosystem_central.oliabo_pipelines`
- NOT the same as `people_unified.oliabo_leads` or `ecosystem_central.public.leads`
- Columns: id (integer PK), lead_id, sponsor_account_id, enrolled_by_user_id, relationship_type, product_sku, monthly_price, autoship_status, enrolled_at, pipeline_stage, notes, created_at, updated_at
- Pipeline stage column: `pipeline_stage` (NOT `stage`, NOT `status`)
- Stage values include: `closed_won`

## Status (2026-11-23)
- 10 total records, ALL 10 in `closed_won`
- All entries created Sep 1 2026 (83 days stale as of Nov 23)
- No active leads, no pipeline movement since Sep 1
- `public.lead_stages` and `public.lead_stage_history` exist but EMPTY

## Query Pattern
```sql
SELECT pipeline_stage, COUNT(*) FROM ecosystem_central.oliabo_pipelines GROUP BY pipeline_stage ORDER BY COUNT(*) DESC;
```
