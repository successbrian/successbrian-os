# Session 2026-09-17 Lessons Learned
## Key Findings from :30 Past the Hour Ecosystem Analysis (Sep 17 2026)

### Database Schema Corrections
- **second_brain table**: Lives in `public.second_brain` in `ecosystem_central` database (NOT `altair.second_brain`)
- **Cross-DB Querying**: PostgreSQL does NOT support cross-database references. Must connect directly to target DB
- **Outbox Table**: `successbrian_outbox` is in `ecosystem_central.public`, NOT `altair.public`
- **Write Requirements**: `confidence` field is TEXT ('high'/'medium'/'low'), NOT FLOAT
- **Write Requirements**: `expires_at` is REQUIRED (no default value)

### Redis Queue Operations
- **Character Filter Pitfall**: Emoji and Unicode variation selectors (⚡✅⚠️) cause cron-mode `redis-cli` LPUSH to hang with `pending_approval: true`
- **Fix**: Use ASCII-only text in Redis queue messages
- **Verification**: `LLEN successbrian:outbox` dropping to 0 is NORMAL — indicates active consumer, not failed delivery
- **Push Format**: Must use `decode_responses=True` in redis-py for proper JSON handling

### Service Health Checks
- **AnythingLLM Health**: Responds on port 3000 (not 3001), returns 200 with HTML body
- **DealsDesk Diagnosis**: Check `journalctl -u dealsdesk-agent.service` for current activity when outbox appears stale
- **Dual-Agent Pattern**: When legacy and new variants both show in `ps aux`, only the active variant (by latest outbox timestamp) matters

### Confirmation Queries
- **Delivery Rate**: 
```sql
SELECT 
  COUNT(*) FILTER (WHERE telegram_message_id > 0) AS delivered,
  COUNT(*) FILTER (WHERE telegram_message_id = -1) AS stuck_queued,
  COUNT(*) FILTER (WHERE telegram_message_id IS NULL) AS never_picked,
  COUNT(*) AS total
FROM ecosystem_central.public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours';
```

- **Outbox Count by Agent**:
```sql
SELECT agent, COUNT(*) as cnt, MAX(created_at) as last_activity
FROM ecosystem_central.public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '6 hours'
GROUP BY agent
ORDER BY cnt DESC;
```