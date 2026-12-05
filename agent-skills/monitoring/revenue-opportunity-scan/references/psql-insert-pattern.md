# psql INSERT Pattern for Cron Sessions

**Problem**: `psql -c` via terminal tool (cron/background, no user present) silently misparses INSERT statements where content text contains commas or TEXT[] array literals contain commas. Error: `more target columns than expressions` — misleading because the column/value count is actually correct.

**Root cause**: Shell interpolation splits on commas before psql sees them, so `('a', 'b,c', 'd')` appears to psql as 4 values for 3 columns.

**Solution**: Always use dollar-quoted strings + file-based execution.

### Template

```sql
INSERT INTO public.second_brain (topic, category, content, confidence, source, verification, expires_at, tags, session_id)
VALUES ('scan-label', 'scan', $BODY$<content with any characters>$BODY$, 'high', 'direct_query', '2026-09-24T00:00:00-05:00', ARRAY['tag1','tag2'], 'session-id');
```

### One-command sequence

```bash
# 1. Write SQL to file (dollar-quoted content avoids all escaping issues)
write_file /tmp/push.sql

# 2. Execute (psql -f passes content verbatim)
psql -h 127.0.0.1 -p 5432 -U successbrian -d altair -f /tmp/push.sql

# 3. Cleanup
rm -f /tmp/push.sql

# 4. Verify (don't trust INSERT 0 1 alone)
psql -h 127.0.0.1 -p 5432 -U successbrian -d altair -tA -c "SELECT COUNT(*) FROM public.second_brain WHERE topic = 'scan-label';"
```

### Tags as ARRAY syntax (not string literal)

Use `ARRAY['tag1','tag2']` not `'{"tag1","tag2"}'` — the latter works in psql but risks shell breakage via curly braces.

### Historical failure log

- Sep 17 00:10 CT: 4 failed attempts with psql -c on second_brain INSERT, all "more target columns than expressions". Fixed with $BODY$ + psql -f on 5th attempt. KB ids 1204-1207 confirmed after fix.
