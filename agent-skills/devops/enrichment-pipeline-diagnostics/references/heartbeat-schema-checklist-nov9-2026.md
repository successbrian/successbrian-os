# Heartbeat Schema Checklist — Nov 9 2026

## CRITICAL: People People columns that DO NOT EXIST
Any enrichment heartbeat that assumes these columns WILL fail:
- `address` — NO address column in public.people_people (ecosystem_centual). Querying `address IS NULL` raises "column does not exist".
- `updated_at` — NO updated_at column. Use `created_at` for time-based filters instead.
- `enrichment_state` — Does not exist. Use `email IS NULL OR phone IS NULL OR occupation IS NULL` to check completeness.

## Correct Heartbeat SQL (Nov 9 2026 verified)
```sql
-- Total records
SELECT COUNT(*) FROM public.people_people;

-- Per-field missing counts
SELECT 
  SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END) as missing_email,
  SUM(CASE WHEN phone IS NULL THEN 1 ELSE 0 END) as missing_phone,
  SUM(CASE WHEN occupation IS NULL THEN 1 ELSE 0 END) as missing_occupation
FROM public.people_people;

-- Quality pass rate
SELECT 
  SUM(CASE WHEN email IS NOT NULL AND phone IS NOT NULL AND occupation IS NOT NULL THEN 1 ELSE 0 END)::float / COUNT(*) * 100 as quality_pass_rate
FROM public.people_people;
```

## KB Schema Confirmed (Nov 9 2026)
`ecosystem_central.public.knowledge_bridge` columns: id, agent_name, intel_type, severity, title, summary, full_report, source_urls, raw_data, processed_at.
DO NOT use source_agent/target_agent/message/urgency on this table.

## Second Brain Write-Back Location
`altair.second_brain` in the `altair` database. NOT `ecosystem_central.public.second_brain`.
