# Daily Ecosystem Metrics Dashboard

Auto-compiled by Librarian or Altair. Designed for Brian's morning report — not pipeline health, but actual business metrics.

## The One Metric (per Gemini Round 4)

**Net Verified Revenue Events per 24h.** If pipelines are green but zero revenue events occurred, the system is just burning electricity.

## Dashboard Sections

### 1. Lead Pipeline Health
- Total leads in people.people
- Fresno lead count + daily growth
- New leads added (24h)

### 2. Enrichment Performance
- MSV verified emails (24h)
- Total emails in DB
- Total phones in DB

### 3. Pipeline Throughput
- SearXNG done/pending/failed
- Qwen tasks done/pending/in_progress/failed
- Gamma tasks done/pending

### 4. Agent Activity (Last 24h)
- Messages per agent in successbrian_os.outbox
- Log volume per level (info/warn/error/critical)

### 5. System Health
- Lyra status
- Logbeagle status
- SearXNG worker status
- Qwen daemon status
- Vera enricher status
- Financial System status
- Librarian status

## Query Sources

All from `ecosystem_central` and `people_unified` on K11-Alpha. See `successbrian_os.logs` for agent activity, `people.people` for lead counts, `pipeline.searxng_query_queue` for pipeline throughput.

## Snapshot Table (Planned)

`successbrian_os.daily_metrics` — captures key counts at same time daily for trend tracking. Not yet built.
