# Second Brain Schema Verification

Session-specific notes on `public.second_brain` schema and common query pitfalls.

## Table Location

- **Database**: `ecosystem_central` (connect via `psql -h 100.118.53.47 -U successbrian -d ecosystem_central`)
- **Schema**: `public` — NOT `altair` (the `altair` schema does not exist in this DB)
- **Table**: `public.second_brain`

## Column Names (verified Sep 17 2026)

```
id, topic, category, content, confidence, source, verification, expires_at, tags, session_id, created_at
```

**Common mistake**: Using `confirmed_at` instead of `created_at`. The column is `created_at`. The `confirmed_at` column does NOT exist — queries will fail with `ERROR: column "confirmed_at" does not exist`.

## DeepSeek Balance Data Locations (Sep 17 2026)

Not in `ecosystem_central`. See enrichment-pipeline-diagnostics skill for full table.

| Data | Database.Table | Notes |
|------|---------------|-------|
| Balance history | `llm_trainer.altair.deepseek_balance_history` | checked_at, is_available, total_balance, status |
| Agent model prefs | `llm_trainer.altair.agent_fallback_providers` | Static, from Jul 6 — may not match live YAML |
| Live API | `https://api.deepseek.com/user/balance` | 401 when key is dead |
