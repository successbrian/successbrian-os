# Universal Tools Build Pattern

## Tier 1/2/3 Prioritization

When building universal ecosystem utilities, follow this prioritization:

### Tier 1 — Foundation (everything depends on these)
1. **Shared Function Library** (`/home/dealsdesk/scripts/lib/`) — reusable functions any agent can import
2. **File Lock Manager** — advisory file locking for shared skill files
3. **Webhook Router** — unified incoming data flows into one entry point

### Tier 2 — Coordination (makes the multi-agent system actually work)
4. **Cross-Agent Pub/Sub** — built on existing a2a_broker PostgreSQL LISTEN/NOTIFY bus (do NOT build a second messaging queue)
5. **Auto-Knowledge Bridge** — wired to `db_connect` and `a2a_send` from shared function library, with AnythingLLM sync
6. **Unified CLI** — single entry-point script for monitoring and control

### Tier 3 — Intelligence (makes all agents smarter)
7. Auto-Knowledge Bridge enhancements
8. Universal Data Validator
9. Cross-Ecosystem Health Dashboard

## Structural Constraints

When building Tier 2 components:
- **Pub/Sub**: Build directly on top of the existing `a2a_broker.py` PostgreSQL LISTEN/NOTIFY bus. Do not create a second messaging queue.
- **Auto-Knowledge Bridge**: Wire to `db_connect` and `a2a_send` modules from the shared function library. Do not create new DB connections.
- **Unified CLI**: Single entry-point script. All commands use the shared function library.

## Deep Research Module Architecture

The Oliabo Deep Research Module has 4 pillars:
1. **Competitor Video Analysis** — extract messaging themes, claims, gaps, sentiment, engagement score
2. **Content Opportunity Discovery** — trending health/wellness topics with low competition
3. **Market Signal Extraction** — emerging health trends before they peak
4. **Keyword Gap Research** — competitor keywords we don't rank for

### Pipeline Flow
Deep Research → A2A Broker → Content Factory → Knowledge Bridge

### Database Tables (altair schema)
- `research_competitor_videos` — competitor video analysis results
- `research_content_opportunities` — trending content opportunities
- `research_market_signals` — emerging market signals
- `research_keyword_gaps` — keyword gap opportunities
- `research_sessions` — tracks each research cycle
- `research_integration_log` — integration action log

### Schema Access Pattern
When OS daemon (successbrian user) needs to query altair schema tables:
```sql
GRANT USAGE ON SCHEMA altair TO successbrian;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA altair TO successbrian;
ALTER DEFAULT PRIVILEGES IN SCHEMA altair GRANT ALL PRIVILEGES ON TABLES TO successbrian;
ALTER ROLE successbrian SET search_path TO "$user", public, altair;
```

## Cron Job Pattern
When the `cronjob` tool fails or the job doesn't persist, add directly to crontab:
```bash
(crontab -l 2>/dev/null; echo "0 0,6,12,18 * * * /path/to/script.sh >> /path/to/log.log 2>&1") | crontab -
```

## Integration Logging
Every integration cycle should log to `research_integration_log`:
- research_type, source_id, target_agent, action, status, result
- Log at each step: research_cycle, route_opportunities, route_keyword_gaps, route_signals, full_cycle