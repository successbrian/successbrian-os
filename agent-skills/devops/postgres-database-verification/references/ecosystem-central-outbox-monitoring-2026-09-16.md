# Ecosystem Central Outbox Monitoring — Quick Reference

**Use when:** Running the :30 past-the-hour ecosystem analysis (Altair cron job).

**Critical:** All queries require `psql -d ecosystem_central`, NOT three-part naming.

## Connectivity
```bash
psql -d ecosystem_central -U successbrian -h 127.0.0.1 -p 5432
```

## DealsDesk Health Check
```bash
# New outbox messages (24h)
psql -d ecosystem_central -tAc "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW()-INTERVAL '24 hours';"

# Any unsent messages (telegram_message_id IS NULL = not delivered)
psql -d ecosystem_central -tAc "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='dealsdesk' AND telegram_message_id IS NULL AND created_at >= NOW()-INTERVAL '24 hours';"

# Last DB write timestamp
psql -d ecosystem_central -tAc "SELECT MAX(created_at) FROM public.successbrian_outbox WHERE agent='dealsdesk';"

# Recent records (telegram_message_id confirms delivery)
psql -d ecosystem_central -tAc "SELECT id, telegram_message_id, created_at FROM public.successbrian_outbox WHERE agent='dealsdesk' ORDER BY created_at DESC LIMIT 5;"
```

## Agent Activity
```bash
# All agents active in last 6h
psql -d ecosystem_central -tAc "SELECT agent, COUNT(*) FROM public.successbrian_outbox WHERE created_at >= NOW()-INTERVAL '6 hours' GROUP BY agent ORDER BY agent;"

# Specific agent last activity
psql -d ecosystem_central -tAc "SELECT MAX(created_at) FROM public.successbrian_outbox WHERE agent='meghan';"
psql -d ecosystem_central -tAc "SELECT MAX(created_at) FROM public.successbrian_outbox WHERE agent='meghan-alpha';"

# Agent message count (24h)
psql -d ecosystem_central -tAc "SELECT agent, COUNT(*) FROM public.successbrian_outbox WHERE created_at >= NOW()-INTERVAL '24 hours' GROUP BY agent;"
```

## Redis Outbox Queue
```bash
redis-cli -a 'RedisA2A2026SecurePass' LLEN "successbrian:outbox"
redis-cli -a 'RedisA2A2026SecurePass' LRANGE "successbrian:outbox" 0 -1
```

## Daemon Health
```bash
# successbrian-svc (message delivery daemon)
systemctl is-active successbrian-svc
ps aux | grep '[s]uccessbrian-svc'
# If inactive, restart:
sudo systemctl restart successbrian-svc
```

## Resource Checks
```bash
df -h / /home /var /tmp
free -h
uptime
ss -tlnp | grep -E ':(3000|3001|3002|5678|8891|5432)'
```

## Schema Discovery
```bash
\d public.successbrian_outbox
SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='successbrian_outbox' ORDER BY ordinal_position;
```

## Key Facts
- `successbrian_outbox` lives in `ecosystem_central.public` (not `leads_db`)
- Columns: `agent`, `message_text`, `urls`, `priority`, `telegram_message_id`, `telegram_chat_id`, `created_at` (NO `status` column, NO `updated_at` column)
- `telegram_message_id IS NULL` = unsent; set = delivered
- Agent names: `dealsdesk`, `meghan`, `meghan-alpha`, `altair`, etc.
- AnythingLLM runs on port 3000 (NOT 3001); port 3002 is Umami (docker)
- `meghan` (agent field) is the legacy agent; last active 06:30 on Sep 16 — **expected**: `meghan-alpha` (521 msgs in 24h) has fully superseded it. Only flag if `meghan-alpha` also goes silent.
- `successbrian-svc` must be active for outbox delivery — check with `systemctl is-active successbrian-svc`
