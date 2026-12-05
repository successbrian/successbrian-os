# Hybrid Database Query Pattern (Jul 26, 2026)

## Query Functions for Multiple Databases

When running autonomous cycles that need data from both `people_unified` and `ecosystem_central`:

```python
def query_db(sql):
    """Query PostgreSQL using psql with Unix socket connection."""
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return result.stdout.strip() if result.returncode == 0 else None

def query_ecosystem(sql):
    """Query ecosystem_central database."""
    cmd = ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-F", ",", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return result.stdout.strip() if result.returncode == 0 else None
```

## Cross-City Contamination Check (people_unified)
```sql
SELECT pl.pipeline, p.state, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline IN ('oliabo_nashville', 'oliabo_atlanta', 'oliabo_chicago') 
GROUP BY pl.pipeline, p.state;
```

## Wellness/MLM Leads in Ecosystem Central
```sql
-- GA wellness/MLM
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE location_state = 'GA' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
-- Result: 1,610

-- TN wellness/MLM  
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE location_state = 'TN' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
-- Result: 563
```

## Key Distinction
- **people_unified**: Primary pipeline database with occupation data
- **ecosystem_central**: Source contamination leads without occupation column (use notes ILIKE instead)