# Nashville Scout Status Check Pattern (Jul 19, 2026)

## When to Use
After the Fresno scout was renamed from `oliabo-nashville`, every cycle should verify:
1. No active Nashville event exists for Aug 15, 2026
2. No active Nashville scout pipeline data

This prevents confusion about "missing directives" and confirms focus remains on Fresno.

## Query Patterns

### Check Nashville Pipeline
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville';
-- Returns 0 — scout offline, no active data
```

### Check Nashville Events on Target Date
```sql
SELECT event_name, city, state, event_date 
FROM people.events 
WHERE event_date = '2026-08-15' 
AND (city ILIKE '%nashville%' OR event_name ILIKE '%nashville%');
-- Returns nothing — only BBQ enrichment entries exist (Jul 9, not an event)
```

### Check Former Scout Status on Hub
```sql
-- Check if oliabo-nashville is registered
SELECT host, role, status FROM agents.list WHERE agent_id = 'oliabo-nashville';
-- Returns: host=k11-alpha, role=city-scout, status=offline
```

## Findings (Jul 19, 2026)
- `oliabo-nashville` pipeline: **0 leads** (scout offline)
- Nashville events on Aug 15: **NONE**
- Nashville-related records: BBQ enrichment entries from Jul 9 (research only, not events)
- **Conclusion**: No directives expected from Nashville. Focus remains Fresno.

## Reporting Pattern
Include in cycle output:
```
Nashville scout status: offline (0 leads)
Nashville events on Aug 15: none
Focus: Fresno pipeline (111,225 leads)
```

## Related
- See `references/rebranded-city-scout-pattern.md` for more on scout renaming
- See `references/out-of-state-contamination-jul19.md` for GA wellness cross-promotion opportunity