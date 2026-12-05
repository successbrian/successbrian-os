# Duplicate Archive Pattern for second_brain

When cron runs detect duplicate-topic accumulation in `public.second_brain`, batch-archive to reduce noise.

## Trigger Threshold

If any single topic appears **>5 copies** in second_brain, flag for bulk archival. This is lower than the old 20-copy threshold because cron runs generate near-identical entries rapidly (lyra-issue topics hit 25 copies in one cycle).

## Detection Query

```sql
SELECT topic, COUNT(*)
FROM public.second_brain
GROUP BY topic
HAVING COUNT(*) > 5
ORDER BY COUNT(*) DESC;
```

## Archive Procedure

Keep MIN(id) per topic, delete the rest:

```sql
-- For each duplicate topic, keep MIN(id):
DELETE FROM public.second_brain
WHERE topic = '<exact-topic>'
AND id != (SELECT MIN(id) FROM public.second_brain WHERE topic = '<exact-topic>');
```

## Archive Entry

After archiving, write a consolidated entry:

```sql
INSERT INTO public.second_brain
(topic, category, content, confidence, source, verification, expires_at, tags, session_id)
VALUES (
    '<topic>-duplicate-cleanup',
    'system/audit',
    'Bulk archived N duplicate entries across M topics. Kept MIN(id) per topic. Original: N. After: M.',
    'confirmed',
    'cron:reverification:YYYY-MM-DD-HH',
    'direct_query',
    'EXPIRE-DATE',
    '{audit,duplicate-cleanup,<topic>,system}',
    'cron-reverification-YYYY-MM-DD-HH'
);
```

## Common Duplicate Patterns

| Topic Pattern | Typical Count | Notes |
|---|---|---|
| `lyra-issue-*` | 10-108 | Near-identical system alerts across cron runs |
| `Vera Gemini Worker` | 10-15 | Same worker run logged repeatedly |
| `Enrichment Service Monitor` | 5-10 | Heartbeat noise |

## Notes

- Archive to `altair.lyra_issue_archive` table if it exists, but primary cleanup is DELETE from main table + audit entry.
- Do NOT batch-delete across all duplicate topics in one statement — use per-topic DELETE to avoid accidental over-delete if topic names have subtle whitespace differences.
- After archiving, count remaining entries to verify: `SELECT COUNT(*) FROM public.second_brain WHERE topic LIKE '<pattern>';`
