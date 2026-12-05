# Agent Dreams Table Schema Reference

## Discovered 2026-09-07

When querying the `altair.agent_dreams` table, the expected columns like 'content' or 'dream' may not exist as anticipated.

**Actual observed columns (verify with DESCRIBE):**
- `id` - primary key
- `dream` - the dream/text content column (exists despite initial query errors)
- `created_at` - timestamp

**Important Notes:**
1. Always run `\d altair.agent_dreams` or `DESCRIBE altair.agent_dreams` before writing queries to confirm current schema
2. Initial query failures may be due to:
   - Schema changes
   - Permission issues
   - Case sensitivity
   - Column name variations

**Safe Query Pattern:**
```sql
-- Always verify schema first
\d altair.agent_dreams

-- Then query with confirmed column names
SELECT id, dream, created_at 
FROM altair.agent_dreams 
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```

**Troubleshooting:**
If you get "column does not exist" errors:
1. Check for schema migrations or permission changes
2. Verify you're connected to the correct database (ecosystem_central)
3. Check if the table is in a different schema
4. Consider that the column may have been renamed or removed