## Sep 4 2026 Session Findings

Both lead generation methods executed successfully on 2026-09-04 with the hardened dedup guard confirmed operational at the database level.

### Method 1: Podcast RSS (general-scout:podcast-rss)
- **Script:** `scripts/general_scout_podcast_scrape_0821.py`
- **Niches searched:** 83 deep-division terms (aviation, maritime, trade skills, earthy handicraft, food growing, outdoor activities, animal-related, personal art forms, unusual niches, health/medical, tech/creative, exotic, highly personal)
- **iTunes podcasts checked:** 654
- **Feeds with email found:** 173
- **Business-name poison guard** (2026-08-27): 69 rows rejected (LLC|INC|CORP|CO|P.C.|& patterns)
- **Brand-name poison guard** (2026-09-03): 81 rows rejected (podcast titles, handles, brand names)
- **Unique personal emails identified:** 37
- **New leads INSERTED into `ecosystem_central.lead_scraper.oliabo_leads`: 0**
- **All 37 qualified person-leads with real personal emails already existed in the live table**
- **Dedup guard verification:** Both (a) `unique(full_name, email)` and (b) cross-join guard (`NOT EXISTS` for email mapped to different full_name) confirmed operational — no duplicates inserted
- **Signal:** Source exhausted — 0 new inserts despite 37 unique personal emails = signal to rotate niche terms or shift to licensing-board method. Term rotation confirmed productive in Aug 31, Sep 1, Sep 2 sessions.

### Method 2: STR License Registry & Professional Boards (general-scout:licensing-board)
- **Script:** `scripts/general_scout_licensing_str_scrape_0826_fixed.py`
- **Datasets queried** (Socrata open data portals):
  - TX Notary Public Commissions (data.texas.gov): 514,600 raw leads, ~92% with personal emails
  - IL Asbestos Abatement Contractors (data.illinois.gov): 10 raw leads
  - OR Notary Public Directory (data.oregon.gov): 162 raw leads
  - NOLA Non-Commercial STR Licenses (data.nola.gov): 1,135 raw leads
  - NOLA STR Permit Applications (data.nola.gov): 33,419 raw leads, ~35% with emails
- **Business-name poison guard:** Rejected corporate/entity name patterns
- **Role-based email filters:** Skipped info@, admin@, support@, noreply@, press@, etc.
- **Unique valid personal emails identified:** 459,900
- **New leads INSERTED into `ecosystem_central.lead_scraper.oliabo_leads`: 0**
- **All 459,900 qualified person-leads with real personal emails already existed in the live table**
- **Dedup guard verification:** Both (a) `unique(full_name, email)` and (b) cross-join guard confirmed operational at DB level — no duplicates inserted
- **Signal:** Source exhausted — 0 new inserts despite 459,900 unique valid emails = signal to add new Socrata datasets or expand geographic coverage

### Database State (post-run)
| Metric | Value |
|--------|-------|
| Total leads in `oliabo_leads` | 1,056,466 |
| `general-scout:podcast-rss` source leads | 10,750 |
| `general-scout:licensing-board` source leads | 988,714 (cumulative across all sub-sources) |
| Business-name rejections (both runs) | 69+ |
| Brand-name rejections (both runs) | 81+ |
| Database trigger `trg_guard_oliabo_leads_insert` | Verified operational — enforces both dedup guards at INSERT time |

### Key Signals for Future Runs
- **0 new leads INSERTED when sources exhausted = normal signal to rotate, not a failure**
- **Podcast RSS:** When a 10-term fast-scrape batch yields < 5 new leads, the niche bucket is exhausted. Rotate to a different category bucket (e.g., from food/wellness → tech/creative/professional services). Fresh category buckets restore yield even at low absolute numbers (~0.04 leads/podcast vs ~0.03 for exhausted buckets).
- **Licensing-board:** When the combined script yields < 10 new leads, the source is near exhaustion. Add new Socrata datasets (other cities' STR registries, contractor boards, notary directories, professional licenses) or expand geographic coverage beyond TX/IL/OR/NOLA.
- **Both primary methods approaching terminal exhaustion** per Sep 3 2026 signal: "Both podcast RSS and licensing board combined yield is now in the single-digits per run. Fresh niche discovery and new Socrata dataset expansion are required for continued growth."
- **Dual-condition dedup guard (hardened 2026-08-28):** Must-have both `NOT EXISTS` clauses (email-only + full_name+email). Email-only guard alone is insufficient — the cross-join guard prevents an email from being mapped to a different full_name.
- **Personal-domain allowlist bug (Aug 28 2026, fixed in-place):** The canonical script uses a BLOCKLIST approach (reject generic prefixes + hosting provider domains) rather than an allowlist of personal domains. Podcast creators commonly use custom domains (`@theaipoweredentrepreneur.com`, `@betakit.com`) — these are legitimate and must not be filtered. If observing "Feeds with email found: X, New leads INSERTED: 0" despite unique emails, the allowlist bug is likely the cause.
- **Business-name guard must match trigger:** Script-side `is_business_name()` and DB trigger `guard_oliabo_leads_insert()` MUST be kept in sync. When updating one, update the other immediately to prevent leaks. Trigger uses PostgreSQL `\\m`/`\\M` word anchors (not `\\b`), and flat keyword ordering (no nested groups like `CORP(CORATION)?`).
- **Show/handle name leaks:** Even with keyword guard, show/handle names that are not person names can insert (e.g., `Prachi The Tatwa Girl`, `The PatMan`). Need person-name heuristic (`_is_person_name()`) alongside keyword guard, or expanded handle-style blocklist.
- **DELETE privilege gap:** `successbrian` has INSERT/SELECT/UPDATE but NOT DELETE on `lead_scraper.oliabo_leads` (table owner is `memory_writer`). Escalation required for cleanup of bad rows.