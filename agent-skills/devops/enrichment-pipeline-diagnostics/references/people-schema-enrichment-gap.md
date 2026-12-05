# people_people Schema Enrichment Gap — Oct 7–8 2026 (SUPERSeded by Oct 8 17:38 discovery)

## CRITICAL DISCOVERY — Oct 8 17:38 CDT
The old "enrichment impossible" conclusion was based on querying the WRONG table.

### Correct Table
- **Database**: `people_unified` (NOT `ecosystem_central`)
- **Schema**: `people` (NOT `public`)
- **Table**: `people.people` (NOT `people_people`)
- **Total records**: 211,323,793 (as of Oct 8 heartbeat)
- **Columns include**: id, first_name, last_name, source, sources[], city, state, country, whatsapp (phone), primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags[], deceased, birthdate, extra_data (jsonb), created_date, last_contact, mlm_companies[], status, occupation, smoker, diabetic, weightloss, pain, interests[], last_processed_by, enriched_at, relationship_to_deceased, vera_date, vera_result, enrichment_state, msv_source, msv_enriched_at, msv_confidence

### Heartbeat Results (Oct 8)
- 816 records in last 24h with missing fields (788 missing email, 816 missing phone, 706 missing occupation)
- 329,717 holehe tasks pending, 0 vera/maigret pending
- DeepSeek V4 Pro available ($23.83 at time of run)

### Known Blockers (Updated Oct 8 17:38)
- msv_queue in people_unified: permission denied for successbrian user (need to verify if accessible via postgres user)
- execute_code sandbox: no psycopg2 — use terminal psql for DB writes
- Recent batch: Latin American names (Perez/Batista) with no location data (city/state NULL)

### Queue Status (Oct 8)
- `msv_queue` in people_unified: EXISTS but permission denied for successbrian
- `public.msv_queue` in ecosystem_central: does NOT exist
- `public.raw_dump_enrichment_queue` in ecosystem_central: exists for CONTENT enrichment only
- `people_preferred_queue` in ecosystem_central: auto-buy settings (NOT enrichment)
- `people_vendor_enrichment` in ecosystem_central: vendor profile enrichment (NOT people contact enrichment)
- **No accessible people contact enrichment queue** (msv_queue permission blocks it)

### Required Fix (Brian decision needed)
Grant successbrian SELECT access to `msv_queue` in `people_unified`, or route enrichment via postgres user.

### DB Routing Reference (CRITICAL)
| Task | Database | Schema.Table |
|------|----------|--------------|
| People enrichment | people_unified | people.people |
| Enrichment throughput history | ecosystem_central | successbrian_os.enrichment_throughput_history |
| Second brain | ecosystem_central | public.second_brain |
| Knowledge bridge | ecosystem_central | public.knowledge_bridge |
| msv_queue | people_unified | msv_queue (permission denied for successbrian) |
| msv_queue | ecosystem_central | does not exist |

**NEVER use ecosystem_central for people enrichment queries** — wrong DB, wrong schema.
**ALWAYS use `\dt schema.table` first** before writing SQL against an unfamiliar DB.

## Old Entries (Oct 7–8 early — SUPERSeded)
The entries below are historical and were based on querying `people_unified.public.people_people` (wrong table). Keep for record but trust the Oct 8 17:38 discovery above.