# Reverification SQL Cron Patterns

Session-derived patterns for running reverification cycles in cron (no user present). Verified 2026-09-18.

## Core Principle: File-Based SQL for Anything >200 Chars

Shell quoting fails on multi-line INSERTs/UPDATEs with special characters in cron context. ALWAYS write SQL to a temp file first, then execute with `psql -f`.

```bash
cat > /tmp/reverification_update.sql << 'SQLEOF'
UPDATE public.second_brain SET content = '...', expires_at = now() + interval '14 days', ... WHERE id = 131;
SQLEOF
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -f /tmp/reverification_update.sql
```

**Key**: Use single-quoted heredoc delimiter (`'SQLEOF'`) to prevent shell variable expansion. Double quotes or unquoted delimiters will fail on parentheses, dollar signs, and single quotes inside SQL.

## Verification Queries

Always use `-t -A` (tuples-only, unaligned) to avoid psql table-format truncation at ~2000 chars.

```bash
# Check existence of a table before querying it
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -t -A \
  -c "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema='public' AND table_name='recheck_registry');"

# Verify content after write — use INNER containment, not LEFT/STARTS WITH
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -t -A \
  -c "SELECT content ILIKE '%substring%' as match, LENGTH(content) as len FROM public.second_brain WHERE id=N;"

# Check multiple verification flags at once
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -t -A \
  -c "SELECT content ILIKE '%flag1%' as f1, content ILIKE '%flag2%' as f2 FROM public.second_brain WHERE topic='reverification-YYYY-MM-DD-HH';"

# Raw content check (full text, no truncation)
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -t -A \
  -c "SELECT RIGHT(content, 100) FROM public.second_brain WHERE id=N;"
```

## DeepSeek Balance Cross-Reference Procedure

When a second_brain entry mentions DeepSeek balance, check ALL THREE sources before accepting:

1. `~/.hermes/shared/llm_fallback_catalog.json` — current `deepseek.available` + `deepseek.balance` (filed under "updated_at")
2. SOUL.md — Brian's most recent statement (search for "DeepSeek" + "balance")
3. Live API — `curl https://api.deepseek.com/user/balance` with Bearer token (may fail — auth format issues common)

If sources disagree, DO NOT hardcode any figure. Mark entries as CONFLICTING, flag for Brian, and note which source is most recent.

## Column Name Verification

Before writing UPDATE statements against `public.second_brain`, verify column names. As of 2026-09-18, `verified_by` does NOT exist on this table. Valid columns: id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, created_at.
