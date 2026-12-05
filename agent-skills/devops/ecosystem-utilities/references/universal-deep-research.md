# Universal Deep Research Engine — Patterns & Reference

## Overview

The universal deep research engine (`deep_research_engine.py`) replaces the old Oliabo-specific research module. It is configurable per ecosystem and can be used by any income stream in the SuccessBrian OS ecosystem.

## Per-Ecosystem Configuration

The `ECOSYSTEM_CONFIGS` dict in `deep_research_engine.py` defines research targets per ecosystem. Three ecosystems are configured out of the box: `oliabo`, `dealsdesk`, and `content_factory`.

Adding a new ecosystem:
1. Add entry to `ECOSYSTEM_CONFIGS`
2. Run `python3 deep_research_engine.py init` to create tables
3. Run `python3 research_integration.py full-cycle --ecosystem <name>` to start research

## Connection Pool Management

**PITFALL:** Using `conn.close()` instead of `db_close(conn)` exhausts the connection pool. The `psycopg2.pool` requires `pool.putconn(conn)` to return connections, which `db_close()` does. Always use `db_close(conn)` from the shared function library.

```python
# WRONG — exhausts pool
conn = db_connect()
cur = conn.cursor()
cur.execute(...)
conn.commit()
cur.close()
conn.close()  # Does NOT return to pool properly

# CORRECT — returns to pool
conn = db_connect()
cur = conn.cursor()
cur.execute(...)
conn.commit()
cur.close()
db_close(conn)  # Properly returns connection to pool
```

## Schema Access Pattern

Research tables are in the `public` schema so any OS user can query them. The `init_research_tables()` function sets `search_path TO public, altair` to ensure tables are created in the right schema.

**PITFALL:** If tables end up in the `altair` schema instead of `public`, the `successbrian` OS user (which runs systemd services) won't be able to query them without schema prefix. Always verify table schema after `init_research_tables()`.

## Resilience Patterns

**A2A Broker Unavailable:** The A2A hub may return 404 or be unreachable. Wrap `a2a_send()` calls in try/except so the pipeline doesn't crash.

**Knowledge Bridge Exhaustion:** The `AutoKnowledgeBridge` class opens multiple DB connections. If the pool is exhausted, wrap the call in try/except.

## Batch File Routing

The research integration writes ecosystem-specific batch JSON files:
- `/home/dealsdesk/scrapers/research_batches/{ecosystem}_latest_opportunities.json`
- `/home/dealsdesk/scrapers/research_batches/{ecosystem}_latest_keyword_gaps.json`

## Cron Schedule

```bash
0 0,6,12,18 * * * /home/dealsdesk/scripts/deep_research_cron.sh >> /home/dealsdesk/scrapers/logs/deep_research.log 2>&1
```

## Database Tables (public schema)

| Table | Purpose |
|-------|---------|
| `research_sessions` | Research cycle tracking |
| `research_competitor_content` | Competitor content analysis results |
| `research_content_opportunities` | Trending content opportunities |
| `research_market_signals` | Emerging market signals |
| `research_keyword_gaps` | Keyword gap opportunities |
| `research_integration_log` | Integration action log |