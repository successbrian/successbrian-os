# MSV Write-Path Partial Failure — Sep 6, 2026

## The Observation

On Sep 6 2026, MSV monitoring showed a split failure state:
- **Processes healthy**: 8/8 verified-msv-scraper instances active, 4/4 msv-firefox instances running
- **Email write-path WORKING**: 21 emails/hr, 291 emails/day (source='msv')
- **Relative write-path FAILED**: 0 relatives/hr, 0 relatives/day (source='msv_verified')  
- **New people write-path FAILED**: 0 new_people/hr, 0 new_people/day (people.verified_profile_map)

## Root Cause Analysis

This pattern indicates a **partial write-path failure** where:
1. The scraping and initial data extraction is working (emails being found)
2. The data transformation or routing for specific fields is failing
3. The task completion monitoring may still show "healthy" if it only checks task status, not actual writes

### Likely Causes

**Cause A: Field-specific transformation failure**
- Email extraction/parsing works
- Relative/name extraction or transformation fails (e.g., XPath changes, site structure updates)
- Data reaches enrichment pipeline but gets filtered out during validation

**Cause B: Routing/configuration issue**  
- Email writes route to correct table/queue
- Relative/new_people writes misrouted to dead queue or incorrect table
- Recent configuration change affected specific writers but not email writer

**Cause C: Selective rate limiting or blocking**
- Target sites blocking requests for relative data but allowing email harvesting
- Different endpoints or APIs used for different data types

## Diagnostic Procedure

To distinguish between these causes:

### 1. Verify extraction vs write separation
```sql
-- Check if raw scraped data contains relatives
SELECT COUNT(*) FROM ecosystem_central.pipeline.msv_raw_data 
WHERE scraped_data LIKE '%relative%' 
  AND created_at > NOW() - INTERVAL '1 hour';

-- Check task table for completion status  
SELECT task_type, status, COUNT(*) 
FROM people.tasks 
WHERE source_group = 'msv_task_generator' 
  AND created_at > NOW() - INTERVAL '1 hour'
GROUP BY task_type, status;
```

### 2. Check write-path specificity
```sql
-- Verify email writes working
SELECT COUNT(*) FROM people.emails 
WHERE source = 'msv' 
  AND created_at > NOW() - INTERVAL '1 hour';

-- Check if relatives table accepts writes generally  
INSERT INTO people.personal_connections (person_id, relative_name, source, created_at)
VALUES (999999999, 'TEST_RELATIVE', 'msv_verified', NOW())
ON CONFLICT DO NOTHING;
-- If this succeeds, the table is writable; if fails, check permissions

-- Check verified_profile_map for new person attempts
SELECT COUNT(*) FROM people.verified_profile_map 
WHERE created_at > NOW() - INTERVAL '1 hour';
```

### 3. Monitor pipeline queues
```bash
# Check if MSV enrichment tasks are backing up
redis-cli -h 127.0.0.1 -a 'RedisA2A2026SecurePass' llen msv:enrich:queue

# Check if holehe is consuming relatives (indirectly)
redis-cli -h 127.0.0.1 -a 'RedisA2A2026SecurePass' llen holehe:enrich:queue
```

## Resolution Pattern

Based on Aug 26 2026 incident (references/msv-write-path-aug26.md), the fix likely involves:

1. **Immediate**: Verify writer service configuration and restart affected writers
2. **Short-term**: Add field-specific write-path monitoring to msv_spotcheck.py
3. **Long-term**: Implement per-field write validation guards similar to the Aug 26 invariant check

### Suggested Monitoring Enhancement

Add to msv_spotcheck.py:
```python
# Field-specific write-path checks
def check_field_write_path(table, source_filter, field_name, threshold_per_3h=1):
    count = db.query(f"""
        SELECT COUNT(*) FROM {table} 
        WHERE {source_filter} 
          AND created_at > NOW() - INTERVAL '3 hours'
    """)
    if count < threshold_per_3h:
        alert(f"MSV {field_name} write-path failed: {count}/3h")
        return False
    return True

# Check each path independently
email_ok = check_field_write_path(
    "people.emails", 
    "source = 'msv'", 
    "email"
)
relative_ok = check_field_write_path(
    "people.personal_connections", 
    "source = 'msv_verified'", 
    "relative"
)
new_person_ok = check_field_write_path(
    "people.verified_profile_map", 
    "1=1",  -- proxy table
    "new_person"
)

# Alert if ANY critical path fails (email may be less critical for core enrichment)
if not (relative_ok and new_person_ok):
    trigger_critical_alert("MSV partial write-path failure")
```

## Verification

After fix, confirm:
- relatives/hr > 0 and new_people/hr > 0 
- MSV enrichment tasks completing and writing to correct tables
- No regression in email write-path (should remain >0/hr)
- Pipeline health checks show GREEN for all MSV-related metrics

## Connection to Broader Patterns

This incident illustrates the **write-path observability gap**:
- Traditional monitoring tracks task transitions (healthy)
- Actual data writes may be silently failing (unhealthy)
- Solution: Monitor at the INSERT level, not just task completion level

See also: references/msv-write-path-aug2026-08-26.md (total silent drop) and references/pipeline-stall-patterns-aug31.md (multi-system stall diagnosis)