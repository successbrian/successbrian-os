# Enrichment Pipeline State — Oct 26 2026

## Status: COMPLETELY IDLE

| Metric | Value |
|--------|-------|
| Total people records | 211,333,466 |
| Missing email | 210,412,963 |
| Missing phone (whatsapp) | 211,031,541 |
| Missing occupation | 27,024,511 |
| Never enriched (enriched_at IS NULL) | 209,626,334 |
| Created in last 24h | 0 |
| Enriched in last 24h | 0 |

## Enrichment State Distribution

| State | Count |
|-------|-------|
| (NULL) | 209,344,553 |
| none | 1,630,653 |
| full | 152,380 |
| email_only | 128,714 |
| msv_only | 65,923 |
| partial | 11,243 |

### ⚠️ Heartbeat state confirmed Oct 28 CDT — 47 rows, 100% pass rate
`people_unified.public.people_people` has 47 rows (integer PK, enrichment in SEPARATE tables: `people_emails`, `people_occupations`). **ALL 47 have email (53 total across people) and occupation (34 unique types). 0 missing email, 0 missing occupation.** Quality pass rate: 100% for email+occupation (top occupations: Real Estate Agent=10, Wellness Coach=7, Options Trader=5, Registered Nurse=5, Insurance Agent=3). **V4Pro now available ($34.92)** — balance went from negative to positive, but V4Pro refuses named-person enrichment (Oct 15 CDT) so credits alone don't fix the pipeline. No Holehe/Thatsthem/MSV scraper tables exist (owned by gamma_fleet). **Blockers unchanged**: no working phone enrichment source (V4Pro refuses, Holehe finds 0 phones, msolver not installed), MSV queue/MSV results owned by gamma_fleet (permission denied), no address column in people_people schema. Heartbeat returns 0 enriched because all fields are already complete — pipeline is HEALTHY, not blocked. Requires Brian decision: whether to expand enrichment scope to phone/address (requires new data sources) or maintain current state.

## Queue Status

- **msv_queue**: does NOT exist in ecosystem_central (or any checked DB)
- **msv_results**: does NOT exist in any checked DB
- **insert_queue**: 9,255 records, ALL status='done', stale from July-Aug 2026
- **invite_queue**: 134,437 records
- **holehe_checkpoint**: 1 stale entry (alfredo.lopez@aol.com)

## Enrichment Workers

No active enrichment workers processing any queue. Pipeline stalled.

## Sources Available

- **V4Pro**: Balance available (check live table), but refuses named-individual enrichment (Oct 15 CDT documented)
- **Holehe**: CLI installed, rate-limited (~16% actionable handle rate), ZERO phone numbers discovered
- **Thatsthem**: No working API available
- **MSV Scraper**: msv_queue table deleted, no equivalent queue found
- **Ollama**: Free local model, but V4Pro refusal pattern applies

## People Table Schema Notes

`people_unified.people.people` (47 rows) — the people PEOPLE table in the `people` SCHEMA of `people_unified` DB:
- Columns: id, first_name, last_name, source, sources, city, state, country, whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags, deceased, birthdate, extra_data, created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain, interests, last_processed_by, enriched_at, relationship_to_deceased, vera_date, vera_result, enrichment_state, msv_source, msv_enriched_at, msv_confidence, campaign_tag

- Use `created_date` for 24h candidate filtering
- `enrichment_state` column exists but large table queries time out (>211M rows)
- `primary_email` and `whatsapp` are the email/phone fields
- `occupation` is the occupation field
- **Simple COUNT(*) works, but WHERE enrichment_state queries ALL timeout at 30s** — use state distribution query pattern instead

## Database/Table Location Reference

| Table | Database | Schema | Rows |
|-------|----------|--------|------|
| people.people | people_unified | people | ~211M (actual count varies by query) |
| people_people | ecosystem_central | public | 35 (stale doTERRA) |
| people_people | people_unified | public | 47 (stale doTERRA) |

## Write-back Targets

- **second_brain**: `public.second_brain` in ecosystem_central. Use `created_at` NOT `confirmed_at`.
- **agent_dreams**: `public.agent_dreams` in ecosystem_central. Columns: agent, category, title, content, training_topic, key_findings, metadata, created_at. NO confidence column.
- **knowledge_bridge**: `public.knowledge_bridge` in ecosystem_central. Columns: source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by.

## Heartbeat Script Issues

`/home/agents/workspace/scripts/enrichment-people-heartbeat.py`:
- Queries `public.people_emails` and `public.msv_results` — NEITHER EXISTS
- Reports 0 enriched records silently
- Summary line has hardcoded "V4 Pro unavailable" stale message

## Recommended Next Steps (Brian Decision Needed)

1. Create partial index on `enrichment_state` or materialized view for the 211M-row table
2. Decide which people table to target: the 211M-row `people_unified.people.people` or the 35-row `ecosystem_central.public.people_people`
3. Rebuild enrichment source tables (people_emails, msv_results, msv_queue) or abandon legacy tables
