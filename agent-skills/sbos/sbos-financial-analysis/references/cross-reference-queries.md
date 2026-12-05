# Cross-Reference Queries for Financial Analysis

Standard DB queries used when cross-referencing financial reports with ecosystem state. Run in order, in parallel where independent.

## Knowledge Bridge (Active Blockers)

```sql
SELECT target, source, message, created_at
FROM public.knowledge_bridge
WHERE target IN ('altair','all') AND created_at > NOW() - INTERVAL '2 hour'
ORDER BY created_at DESC;
```

Returns: Vera Gemini 403s, pipeline stalls, agent issues. Highest-signal items first.

## A2A Alert Check (Pre-Flight)

```bash
cat ~/.a2a-alert 2>/dev/null && cat ~/A2A-INBOX.md 2>/dev/null
rm -f ~/.a2a-alert ~/A2A-INBOX.md
```

Contains: DeepSeek balance/alerts, Lyra cron status, gateway restarts. Clear after reading.

## Second Brain Schema Reference

public.second_brain columns: id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, created_at, access_count, last_accessed_at, last_reviewed_at

Write pattern: topic (short slug), category (infrastructure/revenue/etc), content (detail), confidence (high/medium/low), source (where verified), verification (verified/inference), tags (array for lookup).
