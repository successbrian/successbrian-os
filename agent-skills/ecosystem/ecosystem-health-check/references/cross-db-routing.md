# Cross-DB Routing Reference

## Database map

| Data Type | Database | Schema |
|-----------|----------|--------|
| monitoring_system_health (altair.public + ecosystem_central.public), knowledge_bridge, second_brain, action_items, agent_dreams | `altair` + `ecosystem_central` | `public` |
| production_hourly, pipeline_throughput, pipeline_health, velocity_events | `ecosystem_central` | `public` |
| Revenue, spend, tasks, agents, income_streams | `ecosystem_central` | `ecosystem` |

## When a table is not found

If a table query returns "relation does not exist":
1. Check this routing table BEFORE reporting it missing.
2. If listed under `ecosystem_central`, query: `SELECT * FROM ecosystem_central.public.tablename`.
3. Only report "missing" if it doesn't exist in EITHER database.

**CRITICAL**: The routing table is a GUIDE, not proof. You MUST query the routed database to confirm. Simply having the table in the routing map is insufficient — the cross-check query must execute. This session confirmed: 4 tables reported missing in altair were ALSO absent from ecosystem_central (structural crisis, not a routing miss).

**Common mistake**: Querying `altair.public.production_hourly` returns "does not exist" — the table lives in `ecosystem_central.public`.

## Column name pitfalls

These tables have column names that differ from what you'd naturally guess — ALWAYS check `\d tablename` before querying:

| Table | Don't Use | Use Instead |
|-------|-----------|-------------|
| knowledge_bridge | subject | message |
| knowledge_bridge | body | message |
| second_brain | title | topic |
| second_brain | facts | content |
| velocity_events | event_time | timestamp |
| production_hourly | hour | hour_bucket |
| pipeline_throughput | checked_at | snapshot_at |
| pipeline_health | checked_at | check_time |
| monitoring_system_health | created_at | checked_at |
| content_ideas | domain | (no domain column; use source, notes, opportunity_value) |
| content_queue | domain | (no domain column; use content_type, target_keyword) |

## Key table schemas (quick reference)

### monitoring_system_health — DUAL DATABASE, DUAL SCHEMA

**ecosystem_central.public**: (id, system_name, check_name, status, value, threshold, message, checked_at) — flat columns for operational health entries. INSERT with flat values.

**altair.public**: (id, check_name, status, details JSONB, checked_at) — JSONB details for cron-initiated checks. INSERT with JSONB details.

Both must be updated during health checks. Different INSERT syntax — check which DB you're targeting.

### velocity_events (ecosystem_central.public)
- Columns: id, stream, event_type, entity_id, entity_type, timestamp, metadata, revenue_usd, cost_usd, agent_source, created_at
- Staleness threshold: 30 days
- Query: `SELECT COUNT(*), MIN(timestamp), MAX(timestamp) FROM ecosystem_central.public.velocity_events`

### production_hourly (ecosystem_central.public)
- Columns: id, hour_bucket, msv_enrich_count, msv_enrich_completed, msv_enrich_failed, msv_lookup_count, msv_lookup_hourly, vera_count, vera_hourly, revenue_hour, revenue_day, emails_sent_hour, email_engagement_hour, deals_sold_24h, oliabo_leads_hour, oliabo_signups_hour, recorded_at
- Key alerts: msv_enrich_throughput, vera_throughput, revenue_hour, emails_sent_hour

### pipeline_throughput (ecosystem_central.public)
- Columns: id, snapshot_at, pipeline_name, pending_count, in_progress_count, daily_target, hourly_actual_last1h, on_track, notes, completed_today, cf_blocks_today, failed_today
- Key pipelines: msv_enrich, msv_lookup

### pipeline_health (ecosystem_central.public)
- Columns: check_time, period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason
- Staleness: hourly cron; stalled if >24h without entry

### knowledge_bridge (altair.public)
- Columns: id, target, source, message, created_at, resolved_at, resolved_by
- Note: message column holds the full text (not subject/body)

### second_brain (altair.public)
- Columns: id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, created_at, access_count, last_accessed_at, last_reviewed_at
- Note: use topic (not title), content (not facts)

### content_ideas (altair.public)
- Columns: id, title, content_type, status, target_keyword, priority, opportunity_value, revenue_tier, source, notes, seo_score, blog_lead_score, created_at, updated_at
- Note: no domain or score columns; use source/notes/opportunity_value

### content_queue (altair.public)
- Columns: id, title, content_type, status, priority, target_keyword, landing_page_file, systemeio_funnel, systemeio_tags, module_delivered, body_text, notes, created_at, updated_at, reviewed_by, published_at
- Note: no domain column; use content_type/status

## Health check query template

```sql
-- Velocity events staleness
SELECT COUNT(*) AS rows, MIN(timestamp) AS oldest, MAX(timestamp) AS newest
FROM ecosystem_central.public.velocity_events;

-- Monitoring staleness (altair)
SELECT id, check_name, status, checked_at
FROM altair.public.monitoring_system_health
ORDER BY checked_at DESC LIMIT 5;

-- Monitoring staleness (ecosystem_central)
SELECT id, system_name, check_name, status, checked_at
FROM ecosystem_central.public.monitoring_system_health
ORDER BY checked_at DESC LIMIT 5;

-- Pipeline health latest
SELECT * FROM ecosystem_central.public.pipeline_health
ORDER BY check_time DESC LIMIT 3;

-- Pipeline throughput latest
SELECT * FROM ecosystem_central.public.pipeline_throughput
ORDER BY snapshot_at DESC LIMIT 3;

-- Production hourly recent
SELECT * FROM ecosystem_central.public.production_hourly
ORDER BY hour_bucket DESC LIMIT 5;
```

## Table Existence Pre-Flight

Before reporting any monitoring table as "missing," confirm it doesn't exist in EITHER database:

```sql
-- Check altair
SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('production_hourly','pipeline_throughput','pipeline_health','velocity_events');

-- Check ecosystem_central (connect directly: psql -h /var/run/postgresql -U successbrian -d ecosystem_central)
SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('production_hourly','pipeline_throughput','pipeline_health','velocity_events');
```

If a table returns 0 rows from BOTH queries → genuinely missing. If it exists in one → use the correct connection. **Critical**: Do NOT report a table as missing based on a single-DB error without checking the other. This session (Sep 19 2026) confirmed 4 tables missing from BOTH DBs — a structural crisis, not a routing miss.