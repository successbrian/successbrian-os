# Event-Specific Pipeline Linking from Known Source

## Use Case
When you need to link leads from a specific known source pipeline (e.g., `oliabo_atlanta`) to a target pipeline for a specific event and geographic area (e.g., Dream Big Fresno in Fresno metro), rather than performing general orphan reconciliation.

## Advantages Over General Orphan Reconciliation
- Significantly reduces search space by starting from known source pipeline
- Enables precise tracking of lead provenance via `entry_method` field
- Allows addition of event-specific metadata in `notes` field
- Typically much faster as source pipeline is often orders of magnitude smaller than full `people.people` table

## Pattern
```sql
INSERT INTO people.pipelines
  (person_id, pipeline, status, lead_score, city, state, country, entry_method, notes, date_entered, created_at, updated_at)
SELECT 
    p_source.person_id,
    'oliabo_fresno',                           -- target pipeline
    'suspect',                                 -- status for new prospects
    55,                                        -- standard lead score for cycle leads
    p_target.city,                             -- geographic data from people table
    'CA',                                      -- state
    'US',                                      -- country
    'atlanta_search_fresno_link',              -- descriptive entry method
    '{"source_pipeline": "oliabo_atlanta", "link_reason": "Dream Big Fresno event prospecting"}',  -- JSON metadata
    CURRENT_DATE,
    NOW(),
    NOW()
FROM people.pipelines p_source
JOIN people.people p_target ON p_source.person_id = p_target.person_id
WHERE p_target.state = 'CA'
  AND LOWER(p_target.city) IN ('fresno','visalia','clovis','madera','hanford','tulare','porterville','sanger','reedley','exeter','kingsburg','lemoore','selma','dinuba','chowchilla','coalinga','kerman','corcoran','fowler','lindsay','woodlake','orange cove','parlier','farmersville','cutler')
  AND p_source.pipeline = 'oliabo_atlanta'     -- specify source pipeline
  AND p_source.person_id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_fresno')  -- avoid duplicates
LIMIT 1000;                                    -- process in batches to prevent transaction bloat
```

## Key Techniques
1. **Start from source pipeline**: Begin with `people.pipelines p_source` where `p_source.pipeline = 'oliabo_atlanta'`
2. **Join to people table**: Get geographic data via `JOIN people.people p_target ON p_source.person_id = p_target.person_id`
3. **Geographic filtering**: Apply city/state filters on `people` table (indexed on `lower(city)` and `state`)
4. **Source pipeline constraint**: Ensure only taking leads from specific source pipeline
5. **Duplicate prevention**: Use `NOT IN` subquery against target pipeline
6. **Batch processing**: Use `LIMIT` to process in manageable batches
7. **Rich metadata**: Store provenance in `notes` field as JSON
8. **Standardized lead score**: Use consistent lead score for cycle-specific leads

## Performance Characteristics
- Dramatically faster than general orphan reconciliation when source pipeline is small relative to target geography
- Efficient `JOIN` operation (indexes on `person_id` in both tables)
- Geographic filtering uses existing indexes on `people.people`
- `NOT IN` subquery against `people.pipelines` efficient due to index on `person_id`
- Processing in batches prevents transaction bloat and allows progress monitoring

## Results Example (Dream Big Fresno linking, Aug 28, 2026)
- Linked approximately 94,000 leads from `oliabo_atlanta` pipeline in Fresno metro area
- Processed in batches of 1,000 with periodic commits
- Increased `oliabo_fresno` pipeline from ~95,300 to ~189,300 leads
- Each batch completed in under 2 seconds
- Preserved clear provenance tracking via `entry_method` and `notes` fields