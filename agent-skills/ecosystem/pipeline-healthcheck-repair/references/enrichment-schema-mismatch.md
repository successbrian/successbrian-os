# Enrichment-People Schema Mismatch — Silent Stall Case Study

## The Bug

`heartbeat_enrichment_people.py` queries `WHERE enrichment_state = 'none'` — but the `people.people` table (in `people_unified` database) does NOT have an `enrichment_state` column. The actual schema uses:
- `occupation` (text) — the field to enrich
- `enriched_at` (timestamp with time zone) — when enrichment was last attempted

## Impact

- **678 heartbeat cycles** executed with 0 records enriched (all show records_enriched=0)
- Throughput table filled with empty entries masking a broken pipeline
- 10.7M+ clean individual records sitting unenriched (occupation NULL)
- Total people table: 211M+ records, only ~50K have occupation set (sampled)

## Schema Mismatch Details

### Heartbeat Script Expects:
```python
SELECT id, first_name, last_name, primary_email, occupation, city, state
FROM people.people
WHERE enrichment_state = 'none'  # DOES NOT EXIST
  AND occupation IS NULL
  ...
```

### Actual Schema:
```sql
CREATE TABLE people.people (
    id integer NOT NULL,
    first_name text,
    last_name text,
    primary_email text,
    occupation text,
    enriched_at timestamp with time zone,  -- NOT enrichment_state
    city text,
    state text,
    ...
);
```

### Fix:
Replace `WHERE enrichment_state = 'none'` with `WHERE occupation IS NULL AND enriched_at IS NULL`.

## LLM Latency Findings

- **Penny** (7.6GB, Q6_K on :11438): Times out at 120s for batch prompts
- **qwen2.5:3b** (:11434): 14.6s per single-name inference — too slow for real-time batching
- **qwen2.5:7b** (:11434): Not loaded/available during this session

## Secondary Findings

1. **Data quality**: Many garbage records passing basic name filters ("Edina Realty", "Business Directory", "Cremation Services")
2. **Family clusters**: 20+ records with same last name (e.g., "Peters") — likely duplicate/over-collected
3. **No MSV queue**: `public.msv_queue` does not exist in `people_unified`
4. **Name pattern**: Use `~ '^[A-Z][a-z]+$'` to filter out all-caps org names, but also exclude known garbage patterns

## Detection Pattern

When enrichment throughput entries show 0 records for N+ consecutive cycles:
1. Check the script's WHERE clause against actual schema (`\d people.people`)
2. Verify column existence before trusting the query
3. Cross-check with `SELECT COUNT(*) FROM people.people WHERE [fixed_conditions]`
4. Don't assume 0 enriched = 0 work; assume the query is broken

## Timestamps

- Session: 2026-12-04
- Last prior throughput entry: 2026-12-04 17:41:22 (0 records)
- Schema mismatch discovered during this heartbeat
