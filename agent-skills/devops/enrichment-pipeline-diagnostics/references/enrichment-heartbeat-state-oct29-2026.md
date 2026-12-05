# Enrichment Heartbeat State — Oct 29 2026 07:12 CDT

## people_people Audit
Table: `ecosystem_central.public.people_people` (UUID PK, direct columns for email/phone/occupation)

| Metric | Value |
|--------|-------|
| Total records | 36 |
| Fully complete (email+phone+occupation) | 8 (22.2%) |
| Missing email | 24 |
| Missing phone | 28 |
| Missing occupation | 0 |
| Quality pass rate | 22.2% (8/36) |

### Records needing phone only (4)
- Darius Balaoing (darius.balaoing@zilara.com)
- Bobbie (bobbie@brianmar.substack.com)
- Gina Acosta (acostagina@zilara.com)
- Kenneth Wasiewicz (wasiewiczkenneth@emilyone.com)

### Records with NOT FOUND phone (3)
- Tammy Gingras (tammy@gingrasglobal.com)
- Christian Gingras (christian@gotbackup.com)
- Geno (genostoolbox@gmail.com)

### Records needing email+phone (24)
Brian Lathe, David, Lidy, Meghan, Michael (Locus AI), Pallab Ghosal, Lewis Karlan, Jessica Shepherd, Larisa Rosenberg, Laurie Aluskewicz, Dorothy Marshall, Cheryl Gelatt, Yvonne Nanos, Analy Navarro, Rene White, Janet Fraley, Freda Witherspoon, Dona Broock, Beth Faber, Sheena Harwell, Betty M, Teresa Gibson, Jessica Bahr — all from Aug 2 or Oct 20 batches.

## Pipeline Status — DEAD
- `public.msv_queue` — does not exist
- `msv` schema — exists but empty (0 tables)
- `public.people_emails` — does not exist
- `public.msv_results` — does not exist
- `public.raw_dump_enrichment_queue` — 64+ items, all `fetch_meta`/`github_readme`/`reddit_thread`, ZERO people enrichment items
- `people_unified.public.msv_queue` — permission denied for successbrian user
- `people_unified.public.msv_task_queue` — permission denied

## Enrichment Sources
- **V4Pro**: Available ($2.30, ecosystem_central.successbrian_os.v4pro_balance_history) but refuses named-person enrichment
- **Ollama qwen2.5:7b**: Hallucinates fake placeholder emails (word@email.com pattern)
- **Holehe**: Discovers platform accounts only, ZERO phone numbers found
- **Thatsthem**: No data for these contacts (Edina directory leads)
- **MSV scraper**: No enriched data returned for people_records

## Unlinked Candidates
- `successbrian_os.email_people_candidates` — 328 total, 0 processed, status all 'proposed'
- Not linked to `public.people_people` — no integration mechanism exists

## Heartbeat Record
Inserted into `successbrian_os.enrichment_throughput_history`: 0 enriched, 0 emails, 0 phones, 0 addresses, 22.22% pass rate, missing_email=24, missing_phone=28, missing_address=0, missing_occupation=0, queue_depth=NULL, blockers="No enrichment pipeline exists..."

## Knowledge Bridge
Broadcast to altair via `public.knowledge_bridge` (source_agent='enrichment-people', target_agent='altair', urgency='normal')
