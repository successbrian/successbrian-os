# Schema Corrections — Enrichment Pipeline (2026-11-20)

## CRITICAL: Two People Tables

### `people_unified.people.people` (THE ENRICHMENT TABLE)
- **Database**: `people_unified` (separate PostgreSQL DB, NOT a schema in ecosystem_central)
- **Rows**: 211,340,062
- **Columns**: id, first_name, last_name, source, sources[], city, state, country, whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags[], deceased, birthdate, extra_data(jsonb), created_date, last_contact, mlm_companies[], status, occupation, smoker, diabetic, weightloss, pain, interests[], last_processed_by, enriched_at, relationship_to_deceased, vera_date, vera_result, enrichment_state, msv_source, msv_enriched_at, msv_confidence, campaign_tag
- **Fields**: NO `address` column — use city/state/country instead
- **Query**: `psql -h localhost -U successbrian -d people_unified -c "SELECT * FROM people.people ..."`
- **Enrichment states**: none (~163M), full (152K), email_only (135K), msv_only (66K), partial (11K), empty (~209M)

### `ecosystem_central.public.people_people` (ECOSYSTEM CONTACT TABLE)
- **Database**: `ecosystem_central`
- **Rows**: ~36
- **Columns**: person_id(uuid), organization_id(uuid), first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation
- **NOT for enrichment work** — small ecosystem contact list only

### `ecosystem_central.public.people` (SECONDARY MIRROR)
- **Database**: `ecosystem_central`
- **Rows**: 211,340,062 — appears to mirror people_unified but different schema
- **Same columns as people_unified.people.people**
- Query same way but use `-d ecosystem_central`

## CRITICAL: Two Knowledge Bridge Schemas

### `people_unified.public.knowledge_bridge` (agent intel)
- Columns: id, agent_name, intel_type, severity, title, summary, full_report, source_urls[], raw_data(jsonb), processed_at
- Used for agent intel reports

### `ecosystem_central.public.knowledge_bridge` (agent-to-agent comms)
- Columns: id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by
- **Use this for enrichment heartbeat reporting**

## CRITICAL: Two Enrichment Throughput History Schemas

### `people_unified.public.enrichment_throughput_history` (pipeline)
- Columns: id, run_timestamp, records_enriched, emails_added, phones_added, addresses_canonicalized, occupations_filled, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers, created_at
- **Use this for enrichment pipeline work**

### `ecosystem_central.successbrian_os.enrichment_throughput_history` (monitoring)
- Columns: id, checked_at, records_enriched(NOT NULL), emails_added(NOT NULL), phones_added(NOT NULL), addresses_canonicalized(NOT NULL), quality_pass_rate, missing_email(NOT NULL), missing_phone(NOT NULL), missing_address(NOT NULL), missing_occupation(NOT NULL), queue_depth, blockers, source(NOT NULL, default 'enrichment-people-heartbeat')
- **No occupations_filled column** — only people_unified has it

## CRITICAL: No MSV Queue in People_Unified

`public.msv_queue` does NOT exist in `people_unified`. The `people` schema has `holehe_checkpoint` but no queue. Check other databases (ecosystem_central) for msv_queue or it needs to be created.

## Database Layout Summary

### `people_unified` (PRIMARY enrichment DB)
- Schemas: people (main enrichment), lead_scraper, lead_discovery, pipeline, ops, affiliate_intel, mn_miner, oliabo
- Main enrichment table: `people.people`

### `ecosystem_central` (ecosystem integration DB)
- Schemas: public, successbrian_os, altair, dealsdesk, outreach, etc.
- Knowledge bridge: `public.knowledge_bridge` (agent-to-agent)
- V4Pro balance: `successbrian_os.v4pro_balance_history`

### `public.second_brain`
- EXISTS in `people_unified.public.second_brain` — the correct target
- `public.second_brain` does NOT exist in `ecosystem_central` (only `second_brain_merged_archive_20261108` as read-only copy)
- `altair.second_brain` does NOT exist

## Enrichment Pipeline State (Nov 20 2026)
- V4Pro balance: -0.01 USD (unavailable)
- 13 records enriched in last 24h (all Nashville MLM sources)
- 0 emails added, 0 phones added, 0 addresses
- 100% of recent enrichments missing whatsapp/phone
- 1.64M records in state=none/partial pool
- 27M+ missing occupation
- Quality gate 0% (all incomplete — phone/address unavailable)
- Ollama qwen2.5 cannot infer phone/address data
- Pipeline STALLED until V4Pro credit restored
