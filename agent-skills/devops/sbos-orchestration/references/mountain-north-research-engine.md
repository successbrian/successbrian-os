# Mountain North Research Engine — Aug 30 2026

Built in one session: autonomous orchestration loop for Mountain North (MT/ID/WY) build-out.

## What It Does

Runs 4x/day via cron (6am, 12pm, 6pm, 11pm CT):
- Gate monitoring (Oliabo $5k/mo via money_flow, Le-Vel compliance manual)
- Project health checks (goals 1596/1598/1599 + child projects)
- Idea generation based on gaps + gate status
- Research task creation with 24h dedup
- Plan document append (RURAL-SERVICE-NETWORK.md)
- AnythingLLM workspace 14 push
- Orphan project detection

## Key Design Decisions

- **No web research in-cron**: SearXNG (port 8891) returns empty results (DuckDuckGo CAPTCHA). Web research delegated to worker agents via tasks.
- **24h dedup**: checks existing task titles before inserting; prevents task explosion on repeated runs.
- **Second-level timestamps**: AnythingLLM docId uses `%H:%M:%S` to avoid UNIQUE collisions within same hour.
- **Gate fallback**: if primary ILIKE match returns nothing, tries broader query with `OR` clause rather than showing "unknown".

## Files

- `/home/successbrian/scripts/mountain_north/research_engine.py` — the engine
- Symlink: `~/.hermes/scripts/mountain_north` → `/home/successbrian/scripts/mountain_north`
- Cron: `58bda4faba01` (0 6,12,18,23 * * *)

## DB Connections

Uses `psycopg2.connect()` directly (not `lib.db_connect` pool):
```python
ECOSYSTEM_DB = {'host': '127.0.0.1', 'port': 5432, 'dbname': 'ecosystem_central', 'user': 'successbrian'}
conn = psycopg2.connect(**ECOSYSTEM_DB)
conn.autocommit = True
```

AnythingLLM: `sqlite3.connect('/home/successbrian/anything-llm/storage/anythingllm.db')`

## Goals/Projects Covered

- Goal 1596: Rural Mountain West
- Goal 1598: Rural Service Network — Phase 2  
- Goal 1599: Le-Vel / GLP-1 / My Fresh Meals

## Output Artifacts

Each run creates:
1. Tasks in `public.tasks` (deduped, 24h window)
2. Status append to `/home/agents/workspace/RURAL-SERVICE-NETWORK.md`
3. JSON doc in AnythingLLM workspace 14 (`mountain-north-status-YYYYMMDD-HHMMSS.json`)
