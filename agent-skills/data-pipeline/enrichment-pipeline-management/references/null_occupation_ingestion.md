# NULL Occupation Field at Ingestion (2026-09)

**Signal**: 115 people records from scout sources in the last 24h have NULL occupation — prevents targeted enrichment routing.

**Root Cause**: The `occupation` column in scout source ingestion datasets lacks a NOT NULL constraint with a default 'unknown' value. When occupation is NULL, the enrichment routing pipeline cannot categorize or prioritize records, causing them to be dropped or misrouted.

**Fix**: Add a NOT NULL constraint with default 'unknown' at the ingestion layer, before records are inserted into `people_unified` or the enrichment pipeline tables.

**SQL Guard Pattern**:
```sql
-- When creating/updating the occupation column ensure:
ALTER TABLE people_unified ALTER COLUMN occupation SET DEFAULT 'unknown';
ALTER TABLE people_unified ALTER COLUMN occupation SET NOT NULL;
```

**Or at ingestion time** (in the scout/ingest script):
```python
# Ensure occupation always has a value before insertion
if not record.occupation:
    record.occupation = 'unknown'
```

**Impact**: Without this guard, 115+ records per 24h scout cycle lose routing eligibility, creating a backlog in the Vera/enrichment pipeline and preventing targeted outreach by occupation category.

**Related**: This complements the existing "Database Cleanup (garbage name removal)" section in the enrichment-pipeline-management skill, which handles NULL/blank first_name/last_name. The occupation field is a separate routing category that requires the same NOT NULL + default treatment at ingestion.

**Session**: Sep 7 2026 General Scout lead generation session. Confirmed 115 NULL occupation records across fresh scout sources prevent targeted enrichment routing.