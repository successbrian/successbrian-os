# Duplicate Column Name Traps (Oct 29)

Tables where `information_schema.columns` returns multiple rows with the same `column_name` — querying with the "wrong" variant fails silently or with errors.

## knowledge_bridge
```sql
SELECT DISTINCT column_name FROM information_schema.columns WHERE table_name = 'knowledge_bridge';
```
Returns: `body`, `created_at`, `id`, `last_read_by`, `message`, `read_at`, `read_count`, `sender`, `source_agent`, `subject`, `target`, `target_agent`, `urgency`

- **Old format**: `sender`, `subject`, `message`, `urgency`
- **New format**: `source_agent`, `target_agent`, `message`, `body`, `urgency`
- Both coexist in the same table — querying with old column names fails, new format works
- **Fix**: Always use `source_agent`/`target_agent`/`message`/`body`, NOT `sender`/`subject`

## enrichment_throughput_history
```sql
SELECT DISTINCT column_name FROM information_schema.columns WHERE table_name = 'enrichment_throughput_history';
```
Returns: `addresses_canonicalized`, `blockers`, `checked_at`, `emails_added`, `id`, `missing_address`, `missing_email`, `missing_occupation`, `missing_phone`, `phones_added`, `quality_pass_rate`, `queue_depth`, `records_enriched`, `source`

- Uses `checked_at` NOT `created_at` — common trap
- **Fix**: Always use `checked_at` for timestamps

## second_brain
```sql
SELECT DISTINCT column_name FROM information_schema.columns WHERE table_name = 'second_brain';
```
Returns: `allm_last_checked_at`, `allm_pointer`, `allm_pointer_status`, `category`, `confidence`, `confirmed_at`, `content`, `created_at`, `expires_at`, `id`, `session_id`, `source`, `tags`, `topic`, `updated_at`, `verification`

- `confirmed_at` exists (unlike `altair.second_brain`)
- Has dual timestamp: `created_at` AND `updated_at` AND `allm_last_checked_at`
- **Fix**: Use `confirmed_at` for confirmation timestamp, `created_at` for insertion time

## General Rule
For EVERY table you haven't queried directly this session:
```sql
SELECT DISTINCT column_name FROM information_schema.columns WHERE table_name = 'your_table' ORDER BY column_name;
```
Costs 0.01s, prevents 90% of SQL errors. Never assume column names from documentation, training, or other schemas.
