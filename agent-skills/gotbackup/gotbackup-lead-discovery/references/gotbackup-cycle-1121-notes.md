# Got Backup Lead Discovery - Cycle #1121 Notes

## Issues Encountered

### 1. Database Connection Problems
- Initial error: `FATAL:  database "successbrian" does not exist`
- Root cause: Defaulting to wrong database name
- Solution: Explicitly specify database with `-d people_unified`

### 2. Schema and Table Reference Issues
- Initial query used `people.people` and `people.lead` 
- Error: `ERROR:  column "lead_id" does not exist`
- Root cause: 
  - Tables are in `people_unified` database
  - Lead table column is `id`, not `lead_id`
  - Lead table is in `public` schema
- Solution: 
  - Use `people_unified.people.people` for main table
  - Use `people_unified.public.lead` for lead table
  - Reference `id` column in subquery

### 3. Data Format Issues
- Output contained unexpected dollar signs (`$`) in fields
- Example: `559-222-6500$` instead of `559-222-6500`
- Root cause: Unknown - possibly data export artifact or encoding issue
- Solution: 
  - Strip trailing dollar signs with `s.rstrip('$').strip()`
  - General whitespace trimming with `.strip()`

### 4. ID Parsing Robustness
- Some ID values contained non-digit characters
- Solution: 
  - Extract digits only: `re.sub(r'\D', '', id_str)`
  - Validate before int conversion

### 5. Summary Line Parsing
- Format variations in generation lines caused parsing failures
- Solution: More flexible regex patterns and fallback handling

## Key Takeaways
1. Always verify database connection parameters explicitly
2. Double-check schema qualifications when working with multiple databases
3. Validate column names against actual table structure
4. Sanitize all data outputs before formatting
5. Build defensive parsing for ID fields and summary lines
6. Test queries directly in psql before scripting

## Commands That Worked
```bash
# Test query
psql -t -A -F$'\t' -d people_unified -c "
SELECT 
    p.id,
    p.first_name || ' ' || p.last_name as full_name,
    p.primary_email as email,
    p.city,
    p.state,
    p.country,
    p.occupation,
    p.source,
    p.created_date
FROM people_unified.people.people p
WHERE p.occupation ILIKE ANY(ARRAY['%real estate%', '%nurse%', '%teacher%', '%pastor%', '%small business%', '%entrepreneur%'])
AND p.primary_email IS NOT NULL
AND p.primary_email != ''
AND p.id NOT IN (
    SELECT DISTINCT id 
    FROM people_unified.public.lead 
    WHERE source LIKE '%gotbackup%' OR source LIKE '%Got Backup%'
)
ORDER BY p.created_date DESC
LIMIT 5;
```