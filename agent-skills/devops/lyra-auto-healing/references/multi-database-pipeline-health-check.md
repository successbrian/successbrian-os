# Multi-Database Pipeline Health Check Pattern

**Created:** Jul 19, 2026  
**Case Study:** Fresno, CA real estate lead pipeline across leads_db, ecosystem_central, and AnythingLLM

---

## The Problem

Lead data lives in **three separate databases** with different schemas, table structures, and freshness. No single source of truth. To answer "Is Fresno growing per hour?" you must query all three and correlate.

---

## Database Inventory

| Database | Purpose | Key Tables for Geo Pipeline |
|----------|---------|-----------------------------|
| **leads_db** | Primary lead storage (PostgreSQL) | `people_pool`, `leads_raw`, `enrichment_queue`, `unified_agents` |
| **ecosystem_central** | Pipeline & marketplace (PostgreSQL) | `marketplace_listings`, `lead_scraper.oliabo_leads`, `lead_scraper.oliabo_edina_leads`, `lead_scraper.opportunity_mine`, `pipeline.searxng_results`, `pipeline.searxng_query_queue` |
| **AnythingLLM** | Document/workspace storage (SQLite) | `workspace_documents` (workspace_id=3 "Real Estate") |

---

## Fresno Query Pattern — Systematic Cross-DB Check

### 1. leads_db

```sql
-- people_pool (has location_city column)
SELECT COUNT(*) as total, MIN(created_at) as first, MAX(created_at) as last,
       COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '1 hour') as last_1h,
       COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as last_24h
FROM people_pool WHERE location_city ILIKE '%fresno%';

-- leads_raw (JSONB data column with city/location/address)
SELECT COUNT(*) as total,
       MIN((data->>'created_at')::timestamp) as first,
       MAX((data->>'created_at')::timestamp) as last
FROM leads_raw 
WHERE data->>'city' ILIKE '%fresno%' 
   OR data->>'location' ILIKE '%fresno%' 
   OR data->>'address' ILIKE '%fresno%';

-- enrichment_queue (JSONB profile_data)
SELECT COUNT(*) FROM enrichment_queue 
WHERE profile_data->>'city' ILIKE '%fresno%' OR profile_data->>'location' ILIKE '%fresno%';

-- unified_agents (city column, stale data)
SELECT COUNT(*) as total, MAX(created_at) as last FROM unified_agents WHERE city ILIKE '%fresno%';
```

### 2. ecosystem_central

```sql
-- marketplace_listings (city column)
SELECT COUNT(*) as total, MIN(created_at) as first, MAX(created_at) as last,
       COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '1 hour') as last_1h
FROM marketplace_listings WHERE city ILIKE '%fresno%';

-- lead_scraper.oliabo_leads (location_city, tags array, created_at)
SELECT COUNT(*) as total, MIN(created_at) as first, MAX(created_at) as last
FROM lead_scraper.oliabo_leads WHERE location_city ILIKE '%fresno%';

-- lead_scraper.oliabo_edina_leads (location_city)
SELECT COUNT(*) FROM lead_scraper.oliabo_edina_leads WHERE location_city ILIKE '%fresno%';

-- lead_scraper.opportunity_mine (location_city)
SELECT COUNT(*) FROM lead_scraper.opportunity_mine WHERE location_city ILIKE '%fresno%';

-- pipeline.searxng_results (query text search, created_at)
SELECT DATE_TRUNC('hour', created_at) as hour, COUNT(*) as count
FROM pipeline.searxng_results 
WHERE query ILIKE '%fresno%' 
  AND created_at > NOW() - INTERVAL '7 days'
GROUP BY 1 ORDER BY 1 DESC;

-- pipeline.searxng_query_queue (query, created_at, status)
SELECT DATE_TRUNC('hour', created_at) as hour, COUNT(*) as count
FROM pipeline.searxng_query_queue 
WHERE query ILIKE '%fresno%' 
  AND created_at > NOW() - INTERVAL '7 days'
GROUP BY 1 ORDER BY 1 DESC;
```

### 3. AnythingLLM (SQLite)

```python
import sqlite3
conn = sqlite3.connect("/home/successbrian/anything-llm/server/storage/anythingllm.db")
cursor = conn.cursor()

# Find Real Estate workspace
cursor.execute("SELECT id, slug FROM workspaces WHERE name LIKE '%real estate%' OR slug LIKE '%real-estate%'")
ws = cursor.fetchone()  # (3, 'real-estate')

# Check documents
cursor.execute("""
    SELECT COUNT(*), MIN(createdAt), MAX(createdAt) 
    FROM workspace_documents 
    WHERE workspaceId = 3
""")
```

---

## Fresno Results (Jul 19, 2026)

| Source | Total | Date Range | Growth Rate | Status |
|--------|-------|------------|-------------|--------|
| people_pool | 43,262 tagged + 215,076 untagged | 2025-2026 | **0/hr (stalled)** | Reservoir only |
| leads_raw | ~500 | 2025-2026 | 0/hr | Stalled |
| unified_agents | 4,006 | Up to May 15, 2026 | 0/hr | **Stale (May 15)** |
| enrichment_queue | 0 | N/A | 0/hr | Empty |
| marketplace_listings | 1 | Jul 2026 | 0/hr | Minimal |
| oliabo_leads | 500 | Up to Jul 13 20:00 | **~530/hr (when active)** | **STOPPED Jul 13** |
| oliabo_edina_leads | 0 | N/A | 0/hr | Empty |
| opportunity_mine | 0 | N/A | 0/hr | Empty |
| searxng_results | 11,054 | Jul 13-17 | **50-827/hr** | **ACTIVE** |
| searxng_query_queue | 3,108 queries | Jul 13-17 | **17-342/hr (active windows)** | **ACTIVE** |
| AnythingLLM (Real Estate) | ~50 docs | 2026 | N/A | Document store |

**Key Finding:** Two active growth sources (searxng_results, searxng_query_queue) but the **tagged lead pipeline (oliabo_leads) stopped Jul 13** when 3 scout gateways went offline. The 215,076 untagged Fresno people in people_pool are a reservoir waiting for scout restart.

---

## Reusable Health Check Script Pattern

```python
#!/usr/bin/env python3
"""
Multi-database pipeline health check for any geo market.
Run with: python3 health_check.py --geo fresno
"""
import psycopg2
import sqlite3
import sys
import argparse

DB_CONFIG = {"host": "localhost", "user": "successbrian"}
ANYTHINGLLM_DB = "/home/successbrian/anything-llm/server/storage/anythingllm.db"

LOCATION_COLUMNS = {
    "leads_db": {
        "people_pool": "location_city",
        "leads_raw": "data->>'city'",  # JSONB
        "enrichment_queue": "profile_data->>'city'",  # JSONB
        "unified_agents": "city"
    },
    "ecosystem_central": {
        "marketplace_listings": "city",
        "lead_scraper.oliabo_leads": "location_city",
        "lead_scraper.oliabo_edina_leads": "location_city",
        "lead_scraper.opportunity_mine": "location_city",
        "pipeline.searxng_results": "query",  # text search
        "pipeline.searxng_query_queue": "query"  # text search
    }
}

def check_postgres(db_name, table, column, geo):
    conn = psycopg2.connect(database=db_name, **DB_CONFIG)
    cur = conn.cursor()
    
    if column.startswith("data->>") or column.startswith("profile_data->>"):
        # JSONB field
        jsonb_col, key = column.split("->>")
        key = key.strip("'")
        sql = f"""
            SELECT COUNT(*), MIN({jsonb_col}->>'created_at')::timestamp, MAX({jsonb_col}->>'created_at')::timestamp
            FROM {table} 
            WHERE {jsonb_col}->>'{key}' ILIKE %s
        """
        cur.execute(sql, (f'%{geo}%',))
    elif column == "query":
        # Text search in query field
        sql = f"""
            SELECT DATE_TRUNC('hour', created_at) as hour, COUNT(*) 
            FROM {table} 
            WHERE {column} ILIKE %s AND created_at > NOW() - INTERVAL '7 days'
            GROUP BY 1 ORDER BY 1 DESC LIMIT 24
        """
        cur.execute(sql, (f'%{geo}%',))
        results = cur.fetchall()
        conn.close()
        return {"type": "hourly", "data": results}
    else:
        sql = f"SELECT COUNT(*), MIN(created_at), MAX(created_at) FROM {table} WHERE {column} ILIKE %s"
        cur.execute(sql, (f'%{geo}%',))
    
    result = cur.fetchone()
    conn.close()
    return {"type": "summary", "total": result[0], "first": result[1], "last": result[2]}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--geo", required=True, help="Geographic market (e.g., fresno)")
    args = parser.parse_args()
    
    print(f"=" * 60)
    print(f"PIPELINE HEALTH CHECK: {args.geo.upper()}")
    print(f"=" * 60)
    
    for db_name, tables in LOCATION_COLUMNS.items():
        print(f"\n{db_name.upper()}:")
        for table, column in tables.items():
            try:
                result = check_postgres(db_name, table, column, args.geo)
                if result["type"] == "summary":
                    print(f"  {table}: {result['total']} total | {result['first']} → {result['last']}")
                else:
                    print(f"  {table}: hourly counts (last 24h)")
                    for hour, count in result["data"][:5]:
                        print(f"    {hour}: {count}")
            except Exception as e:
                print(f"  {table}: ERROR - {e}")
    
    # AnythingLLM
    try:
        conn = sqlite3.connect(ANYTHINGLLM_DB)
        cur = conn.cursor()
        cur.execute("SELECT id, slug FROM workspaces WHERE name LIKE '%real estate%' OR slug LIKE '%real-estate%'")
        ws = cur.fetchone()
        if ws:
            cur.execute("SELECT COUNT(*), MIN(createdAt), MAX(createdAt) FROM workspace_documents WHERE workspaceId = ?", (ws[0],))
            result = cur.fetchone()
            print(f"\nANYTHINGLLM (workspace {ws[1]}): {result[0]} docs | {result[1]} → {result[2]}")
        conn.close()
    except Exception as e:
        print(f"\nANYTHINGLLM: ERROR - {e}")

if __name__ == "__main__":
    main()
```

---

## Saturday Deep-Dive Integration

This pattern is now part of the Saturday 7am/8am deep-dive cron jobs. The check runs automatically for:
- Fresno, CA (primary)
- Edina, MN (secondary)
- Any new market added to pipeline

**Trigger for manual run:** `python3 health_check.py --geo fresno`

---

## Key Lessons

1. **JSONB fields need explicit path queries** — `data->>'city'` not just `city`
2. **Multiple location fields per table** — check all (city, location, address)
3. **Schema drift is real** — `leads_raw` has no `location` column; data is in JSONB
4. **Cross-DB correlation is mandatory** — no single table tells the full story
5. **Stalled vs Active sources** — distinguish reservoir (untagged, stale) from flow (active queries)
6. **Scout dependency** — oliabo_leads growth = direct function of scout gateway uptime