# Ecosystem Scan Template — Sep 14 2026

Pre-flight scan run at 04:47 CDT on K11-Alpha. Reference for future scans.

## Pre-Flight Sequence
1. `bash /home/agents/workspace/scripts/check_brian_schedule.sh now` — time + calendar
2. A2A hub `agents/list` — registered agents + heartbeats
3. `altair.knowledge_bridge` — pending messages (last 1hr)
4. A2A inbox + `~/.a2a-alert` — incoming agent messages
5. `altair.agent_dreams` — last 24h agent activity
6. `altair.question_engine` — unanswered Brian questions
7. `ref_tags.py surface --important` — critical ref tag backlog
8. DB queries on `ecosystem_central` (see below)

## Key Queries (ecosystem_central)

### System Health (most recent)
```sql
SELECT * FROM monitoring_system_health ORDER BY checked_at DESC LIMIT 10;
```

### Production Hourly
```sql
SELECT * FROM production_hourly ORDER BY hour DESC LIMIT 10;
```

### Production Daily
```sql
SELECT * FROM production_daily ORDER BY day DESC LIMIT 10;
```

### Knowledge Bridge (recent alerts)
```sql
SELECT * FROM altair.knowledge_bridge ORDER BY created_at DESC LIMIT 5;
```

### Agent Dreams
```sql
SELECT * FROM altair.agent_dreams ORDER BY created_at DESC LIMIT 5;
```

### Second Brain (recent entries)
```sql
SELECT * FROM altair.second_brain ORDER BY created_at DESC LIMIT 5;
```

## Findings Summary (Sep 14 04:47 CDT)

| Category | Finding | Severity |
|----------|---------|----------|
| Revenue | Pipeline dead since Sep 11 (72h+), revenue_hour=0, revenue_day=0 | CRITICAL |
| Enrichment | vera_throughput=0, msv_backlog 1.7M+, TT_scraper zero output, email 2510/0 sends | CRITICAL |
| Monitoring | Data 3+ days stale, monitoring_system_health last written Sep 11 | CRITICAL |
| Ref Tags | 51 critical unanswered, all >24h old across 4 sessions | CRITICAL |
| N8N | Process running (PID 41174) but outside systemd — no crash recovery | WARNING |
| sbos-autonomous-monitor | Systemd unit missing (may be deprecated) | WARNING |
| A2A Hub | 17 agents registered, all active, heartbeats recent | OK |
| SearXNG | Live on 100.118.196.66:8888, search functional | OK |
| Mavity | Active on Node Zero, recovered from cron freeze | OK |

## Decisions Needed (by Brian)
1. Revenue pipeline blocker: DeepSeek balance negative (-$0.35), eBay Browse API 429 since Sep 5
2. Recheck cron status: 51 ref tags with zero responses across 4 sessions suggests cron not firing
3. Monitoring restoration: sbos-autonomous-monitor unit may need recreation or the service moved elsewhere
