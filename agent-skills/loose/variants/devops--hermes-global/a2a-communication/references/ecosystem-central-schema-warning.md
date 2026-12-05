# Ecosystem Central Column Schema Discovery

When querying lead_scraper.oliabo_leads in ecosystem_central database, the columns are:
- `location_city` (NOT `city`)
- `location_state` (NOT `state`)

This differs from people_unified where `city` and `state` columns exist.

### Query Pattern
```python
# ecosystem_central uses location_city/location_state
cmd = ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-F", ",", "-c", sql]

# Query with correct column names
sql = "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE location_city IN ('Fresno','Clovis','Madera','Visalia','Tulare','Hanford')"
```

### Symptoms of Wrong Columns
Queries using `city` or `state` return 0 rows. Always use `location_city` and `location_state`.