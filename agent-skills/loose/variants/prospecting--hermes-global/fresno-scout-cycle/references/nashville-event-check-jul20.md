## Nashville Event Check (Jul 20, 2026)

### Execution Pattern

To verify Nashville scout status and August 15 event viability:

```python
# Check Nashville scout on hub
agents_list = rpc("agents/list")
agents = agents_list.get("result", {}).get("agents", {})
nashville_info = agents.get("oliabo-nashville", {})

# Nashville pipeline counts
nashville_total = pg_unix("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville';")

# Nashville wellness/MLM leads
nashville_wellness = pg_unix("""
    SELECT COUNT(*) FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    WHERE pl.pipeline = 'oliabo_nashville' 
    AND (LOWER(p.occupation) LIKE '%wellness%' 
         OR LOWER(p.occupation) LIKE '%health%'
         OR LOWER(p.occupation) LIKE '%fitness%'
         OR LOWER(p.occupation) LIKE '%nutrition%'
         OR LOWER(p.occupation) LIKE '%mlm%'
         OR LOWER(p.occupation) LIKE '%network%');
""")

# GA contamination in Fresno pipeline (for cross-promo)
ga_contam = pg_unix("SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state = 'GA';")
```

### Key Findings (Jul 20, 2026)

- **Nashville scout:** OFFLINE (expired heartbeat)
- **Nashville pipeline:** 735 leads (all CA, legacy data misrouted) - verified via state breakdown query
- **Nashville wellness/MLM:** All CA leads, no TN/GA presence in oliabo_nashville pipeline
- **GA contamination in Fresno:** 0 wellness/MLM leads (verified via occupation + state filter)
- **August 15 Nashville event:** **NOT VIABLE** - No event registered for Nashville/TN on Aug 15
- **Cross-promo viability:** NOT MET - GA has 0 wellness/MLM leads (threshold ≥10 required)

### Working SQL Patterns (Verified Jul 20, 2026)

**State breakdown query (avoids ambiguous column error):**
```sql
SELECT p.state, COUNT(*) as cnt FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_nashville'
GROUP BY p.state ORDER BY cnt DESC;
-- Result: CA,735 (all CA, no TN/GA)
```

**Aug 15 events scan:**
```sql
SELECT event_name, city, state FROM people.events 
WHERE event_date >= '2026-08-01' AND event_date <= '2026-08-31' 
ORDER BY event_date;
-- Shows only Atlanta GA and Fresno CA events on Aug 15
```

**GA wellness/MLM contamination check:**
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'GA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%mlm%');
-- Result: 0 (no GA wellness/MLM leads for cross-promo)
```

### Pitfall

The `people.people` table has NO `notes` column - using it in queries causes errors. Use status-based filtering or other available columns instead.