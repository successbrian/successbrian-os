# Schema Verification Notes — Nov 1 2026

## people.people (people_unified database)
- **Location**: `people_unified.people.people` (schema `people`, NOT `public`)
- **PK**: `id` (integer)
- **Size**: 211M records total
- **Key columns for enrichment**: `primary_email`, `whatsapp`, `city`, `state`, `occupation`, `enrichment_state`, `msv_date`, `maigret_result`, `searxng_result`
- **Enrichment states**: `none` (1.6M), `full` (152K), `email_only` (135K), `msv_only` (66K), `partial` (11K), NULL (209M)
- **24h inbound**: ~1 new record (very low throughput)

## Counting pitfall — COUNT(*) with aggregation TIMED OUT
- `SELECT COUNT(*) FROM people.people WHERE enrichment_state='none'` + `SUM(CASE WHEN ...)` timed out at 300s on 211M records
- **Workaround**: Use `pg_stats` for approximate counts, or filter by date range before aggregation
- For enrichment pipeline diagnostics, approximate counts from pg_stats are acceptable

## knowledge_bridge — TWO different schemas
- **ecosystem_central.public.knowledge_bridge**: columns `source_agent, target_agent, message, urgency, created_at`
- **people_unified.public.knowledge_bridge**: columns `agent_name, intel_type, severity, title, summary, full_report`
- Always verify with `information_schema.columns` in target database before inserting

## enrichment_throughput_history (successbrian_os)
- Column is `checked_at` (NOT `inserted_at`)
- Verify schema before inserting: `SELECT column_name FROM information_schema.columns WHERE table_schema='successbrian_os' AND table_name='enrichment_throughput_history'`

## agent_dreams (public, ecosystem_central)
- Uses `agent` (NOT `agent_name`), `training_topic`, `title`, `content`, `key_findings`, `metadata`

## people_vendor_enrichment (public schema)
- Location: `public.people_vendor_enrichment` (NOT `ecosystem_central.people_vendor_enrichment`)
- Column: `created_at` (NOT `checked_at`)
