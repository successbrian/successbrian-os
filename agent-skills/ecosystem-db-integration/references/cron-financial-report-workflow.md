# Cron Financial Report Processing

Workflow for processing SBOS unified financial reports in cron jobs.

## PostgreSQL Connection (CRITICAL — will fail otherwise)

**Always use TCP connection — the socket path documented in SOUL.md fails from cron:**
```bash
# FAILS from cron:
psql -h /var/run/postgresql -U successbrian -d altair

# WORKS from cron:
PGPASSWORD=your-password-here psql -h localhost -p 5432 -U successbrian -d altair
```

The local Postgres cluster (16/main, port 5432) accepts TCP but not Unix socket connections from cron contexts. The .pgpass file at `/home/successbrian/.pgpass` has all needed credentials for localhost:5432 databases.

## 7-Step Write Path

1. **SBOS Intake**: `/home/agents/workspace/scripts/altair_intake.py all --title "..." --note "..." --priority X --initiative N --worker altair` → creates goal + task + daily note entry
2. **Second Brain**: INSERT into `public.second_brain` using columns `topic`, `category`, `content`, `confidence`, `source`, `verification`, `tags`, `session_id`, `expires_at`. Use `topic` (NOT `title`), `content` (NOT `note`). Confidence 'medium', verification 'inference', expires NOW()+7d.
3. **Knowledge Bridge**: When critical flags found, INSERT into `public.knowledge_bridge` (target='all', source='altair') to broadcast fleet-wide.
4. **Daily Note**: Append findings to `/home/successbrian/memory/YYYY-MM-DD.md`.
5. **Agent Dreams**: INSERT into `public.agent_dreams` for session tracking.
6. **A2A Alert Check**: `ls -la ~/.a2a-alert` — if exists, read `~/A2A-INBOX.md`, then clear both.
7. **Schedule Check**: `bash /home/agents/workspace/scripts/check_brian_schedule.sh now`

## Key Tables
- `public.second_brain` — verified facts (topic, content, tags, confidence, expires_at)
- `public.knowledge_bridge` — cross-agent messages (target, source, message)
- `public.agent_dreams` — session records (content)
- `public.memory/YYYY-MM-DD.md` — raw daily log (append-only)

## Data Sources
- Unified report: `/home/successbrian/here-now/financial/unified-financial-report-YYYY-MM-DD.md`
- Market markers DB: `ecosystem_central:5432/market_markers`
