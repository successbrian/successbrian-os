# Cross-City Event Verification Pattern - Jul 20, 2026

## Pattern for Same-Date Event Detection

When checking for cross-promo viability, run this query to detect SAME-DATE conflicts:

```sql
-- Check for any events on Aug 15 across ALL cities
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE event_date = '2026-08-15';
```

### Verified Results (Jul 20, 2026)
| Event | Date | City | State | Impact |
|-------|------|------|-------|--------|
| Dream Big Fresno | 2026-08-15 | Fresno | CA | Primary event |
| Women's Wellness & Wealth Expo & Retreat | 2026-08-15 | Atlanta | GA | Competitor event |

## Cross-Promo Viability Checklist

Before initiating cross-promo to another city scout, verify:

1. **Same-Date Event Check**
   ```sql
   SELECT COUNT(*) FROM people.events WHERE event_date = '{same_date}' AND state = '{target_state}';
   ```

2. **Contamination Presence Check**
   ```sql
   SELECT COUNT(*) 
   FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id
   WHERE pl.pipeline = '{source_pipeline}' AND UPPER(p.state) = '{target_state}';
   ```

3. **Occupation Category Check (threshold ≥10)**
   ```sql
   SELECT COUNT(*)
   FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id
   WHERE pl.pipeline = '{source_pipeline}' 
     AND UPPER(p.state) = '{target_state}'
     AND (LOWER(p.occupation) LIKE '%wellness%' 
          OR LOWER(p.occupation) LIKE '%health%'
          OR LOWER(p.occupation) LIKE '%fitness%'
          OR MLM occupation patterns...);
   ```

4. **Target Scout Status Check**
   ```sql
   SELECT status FROM agents/list WHERE agent_id = '{target_scout}';
   ```

### Jul 20, 2026 Verification Outcomes

| Scout | Same-Date Event | Contamination Count | Occupation Match | Scout Status | Verdict |
|-------|-----------------|---------------------|------------------|--------------|---------|
| Nashville | None | 1879 (but CA contamination in reverse) | N/A | Offline | NOT VIABLE - Scout offline, no event |
| Atlanta | Women's Wellness & Wealth Expo | 1 | 0 wellness/MLM | Offline | NOT VIABLE - Only RN, not wellness/MLM |

**Key Lesson:** Contamination count alone is misleading. The Nashville pipeline contains 1879 leads but ALL are CA-contaminated (misrouted Fresno data). Atlanta has only 1 GA lead in Fresno pipeline and it's a Registered Nurse, not wellness/MLM.

See `references/variant-monitoring-and-nashville-update-jul20.md` for detailed contamination analysis.