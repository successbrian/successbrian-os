# Sep 2 2026 Podcast RSS Session — Trigger Gap + Show-Name Leaks

## Run Summary
- **Script:** `general_scout_podcast_scrape_0821.py` with TERMS rotated to food/health/EVOO adjacent niches
- **Terms:** wine, homesteading, sustainable living, small business, real estate investing, local food, farm to table, artisan food, gourmet cooking, wellness
- **Podcasts checked:** 97
- **Feeds with email found:** 16
- **Unique personal emails:** 14
- **Business-name rows rejected (script guard):** 1
- **New leads INSERTED:** 7
- **Total podcast-rss leads in table:** 10,446

## Leads Inserted
| full_name | email |
|-----------|-------|
| James Scarcebrook | james.scarcebrook@gmail.com |
| starleanaholley | starleanaholley@hotmail.com |
| Prachi The Tatwa Girl | praguntatwa@gmail.com |
| shani | costcofoods1@gmail.com |
| Wambui Mbichi | farmtotablepod@gmail.com |
| Kimberly McLemore-Pesce | kimberlywsbillc@gmail.com |
| The PatMan | ihvpnetwork@gmail.com |

## Findings

### 1. DB Trigger Keyword Gap
The SKILL.md documents expanded keywords (`STUDIO|PODCAST|SHOW|BROADCAST|BAR|SURGERY|FITNESS|ENTERTAINMENT|COSMETIC|COACHING|WORKER|UNFILTERED|BARBERSHOP|CLINIC|ACADEMY|CENTER|CENTRE|SPA|SALON|STUDIO`) but the live `lead_scraper.guard_oliabo_leads_insert()` trigger **does not include them**. Verified by querying `pg_get_triggerdef()` and `pg_get_functiondef()` on the trigger function. The trigger only has the original legal-suffix list.

**Impact:** If the script guard were bypassed (e.g., direct SQL insert, another script), business names like `Face It Botox Bar` or `Kropotkin's Barbershop` would NOT be blocked by the trigger.

**Fix needed:** Patch the trigger function to add the missing keywords, keeping script and trigger in sync.

### 2. Show/Handle Name Leaks
Two inserted rows are show/handle names, not person names:
- `Prachi The Tatwa Girl` → brand/show name
- `The PatMan` → handle/network name

These patterns are not caught by the business-name keyword guard because they don't contain legal suffixes or org keywords. A positive person-name heuristic (`_is_person_name()` checking first+last name pattern) or expanded `THE\s+\S+` / handle-style blocklist is needed.

### 3. DELETE Privilege Gap
`successbrian` has INSERT/SELECT/UPDATE but **NOT DELETE** on `lead_scraper.oliabo_leads` (table owner is `memory_writer`). When bad rows slip through, escalation to a superuser or `memory_writer` is required for cleanup.

## Verification
- Confirmed 7 rows inserted with source=`general-scout:podcast-rss` and `created_at >= '2026-09-02 02:47'`
- Confirmed DB trigger exists: `trg_guard_oliabo_leads_insert` BEFORE INSERT on `lead_scraper.oliabo_leads`
- Confirmed trigger function `guard_oliabo_leads_insert()` missing expanded keywords
- Confirmed `successbrian` lacks DELETE privilege (tested `DELETE` → permission denied)
