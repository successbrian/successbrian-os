# Database Landscape — ecosystem_central (Cycle #316 Reality Check)

**Verified:** 2026-08-11, Heartbeat #316
**Database:** `ecosystem_central` (PostgreSQL, localhost:5432)
**Connection:** Peer auth as `successbrian` for owned tables. TCP `PGPASSWORD='' psql -h 127.0.0.1 -U postgres` for memory_writer-owned tables.

## Active Tables (sorted by deployability)

| Table | Rows | Content | Got Backup Status |
|-------|------|---------|-------------------|
| `lead_scraper.oliabo_leads` | 388,631 | Wellness/fitness/health pros + pastors + nurses + teachers. Notes and search_keywords with profession data. ~5,500 verified emails. | ✅ **PRIMARY source.** 46-cycle streak sourcing from here. |
| `lead_scraper.people_discovery` | 1,697,125 | Raw scraped names. Context: obituary (731K), news (500K), directory (444K). All status='raw'. NO tags, NO emails, NO profession data. | ❌ Not deployable without enrichment pipeline. |
| `lead_scraper.oliabo_edina_leads` | 2,318 | Wellness pros with roles/grades. NO email column. | ⚠️ Mostly depleted. Cross-reference with oliabo_leads for contact info. |
| `public.people_people` | 21 | doTERRA Atlanta prospects only. Has emails for some. | ❌ Fully harvested. |
| `public.lead` | ~5,000 | FL real estate agents (names only, no contact info). | ⚠️ Needs enrichment before usable. |

## Key Gaps

- **Nurses**: Sparse — found 1 FNP-BC in Cycle #316. Dedicated pipeline needed.
- **Teachers**: Very sparse — found 1 in Cycle #316. Private/parochial teachers under-tapped.
- **Real Estate**: FL agents exist in `lead` table but lack emails. Personal email RE agents nearly absent from oliabo_leads.
- **Pastors**: CLC Lutheran denomination fully deployed (5 pastors, deployed in both #275 and #313 — duplicates). Other denominations untapped.

## Critical Filters

```sql
-- Personal email filter (MANDATORY for quality):
email ~ '@(gmail|yahoo|hotmail|outlook|live|aol|icloud|protonmail|pm\\.me)\\.'

-- Exclude deployed:
status != 'deployed'

-- Profession targeting (example — pastor):
notes ~* '(pastor|church|minister|clergy)'
OR search_keywords ~* '(pastor|church|minister|clergy)'
```
