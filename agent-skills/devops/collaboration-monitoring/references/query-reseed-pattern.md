# Search Queue Reseeding Pattern

When the searxng_search_queue runs dry but searxng_raw has backlog, reseed the queue with variations of queries that generated high-value results.

## Detection

Query the effectiveness table to find successful queries:

```sql
SELECT query_text, people_found, businesses_found, resources_discovered
FROM pipeline.query_effectiveness 
WHERE people_found > 0 OR resources_discovered > 0
ORDER BY people_found DESC, resources_discovered DESC
LIMIT 20;
```

## Reseed Script

```python
# Re-seed query queue from successful patterns
import psycopg2
conn = psycopg2.connect(host="/var/run/postgresql", dbname="ecosystem_central", user="successbrian")
cur = conn.cursor()

# Get top performing queries
cur.execute("""
    SELECT DISTINCT query_text FROM pipeline.query_effectiveness
    WHERE people_found > 0 OR businesses_found > 0 OR resources_discovered > 0
    ORDER BY (people_found + businesses_found + resources_discovered) DESC
    LIMIT 50
""")

for row in cur.fetchall():
    query = row[0] + " directory"  # Add suffix for variation
    cur.execute("""
        INSERT INTO pipeline.searxng_query_queue (query, agent_id, campaign_id, priority)
        VALUES (%s, 'reseed', 'high_value_retry', 7)
        ON CONFLICT DO NOTHING
    """, (query,))

conn.commit()
cur.close()
conn.close()
```

## Session Finding (2026-06-27)

Query queue had 0 pending items while raw backlog was 20k+. Reseeding with variations of successful queries (especially Edina/Minnesota real estate related) would help keep the collector daemon productive.