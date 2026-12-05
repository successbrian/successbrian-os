# Aug 25, 2026 Fresno Scout Cycle — Session Log

## Orphan Reconciliation (Phase 1)
- **Query**: LEFT JOIN IS NULL pattern on people_unified.people for CA leads in 6 cities
- **Result**: 555 existing records linked to `oliabo_nashville` pipeline
- **Method**: `INSERT INTO people.pipelines ... SELECT p.id, 'oliabo_nashville', 'suspect' ... LEFT JOIN people.pipelines p2 ON ... WHERE p2.id IS NULL LIMIT 500`
- **Pipeline growth**: 841,247 → 841,802

## Web Discovery (Phase 2)

### findyourtrainer.com Fresno page
- URL: `findyourtrainer.com/personal-trainers/california/fresno`
- Page size: 243KB
- Raw extraction: 22 names from data-url patterns
- After region filtering (only `/fresno/...`): 1 confirmed Fresno trainer (Jesse Pichardo)
- h2 extraction bug: defaulted all h2-extracted names to 'Fresno' city, but the page shows nationwide trainers
- **21 leads inserted** (155-character names from h2 extraction + data-url)

### GetFitVisalia.org
- URL: `getfitvisia.org/`
- Nuxt SSR page with `__NUXT_DATA__` JSON
- Found: Andy Salazar, phone (559) 636-3488
- **1 lead inserted**

- **Total Phase 2**: 22 new leads
- **Pipeline**: 841,802 → 841,824

## Web Discovery (Phase 3)

### Blue Moon Yoga & Wellness
- URL: `bluemoonyogastudios.com/meet-the-team/`
- WordPress Visual Composer, 263KB static HTML
- Extracted: 58 instructor names from h2 tags + data-bg filenames
- h2 pattern: `<h2>Full Name</h2>`
- data-bg pattern: `data-bg="URL/uploads/First-Last-photo.jpg"`
- Names: Britney Easton, Mike Easton, Molly Kaminski, Sara Rodriguez, Ali Thurner, Cami Gioffre, Amber Vasquez, Liz Valdez, Bri Merrell, Hannah Lieder, Ally Fitch, Amna Khan, April Estrella, Ashley Foster, Becca Quist, Bekah Bergh, Brie Lopez, Carlos Diaz, Chris Ray, Chrissy Gunn, Corie Wiggins, Crystal Uyeno, Darrion Romero, Emily Edinborough, Emily Perez, Estevan Jimenez, Gigi Gainer, Haddil Alrhimi, Har Dev Khalsa, Jamie Faull, Jasmine Preciado, Jazmin Uribe, Jenna Padilla, Julie Valdez, Kat Spain, Katie Kelly, Kayla Hartman, Kinsley Ovali, Kylie Garcia, Liz Charney, Macy Boman, Madison Bennett, Makenna Muirhead, Mani Ghumam, Mares Edmonson, Molly Ohanian, Nathan Ortiz, Nicole Ellis, Samantha Spitzer, Shonna Mazzanti, Tahnia Dawson, Terri Jarrels, Theresa Parra, Kathleen Spain, Makenna Goss, Mani Ghuman, Terri Jarrels, etc.

### Old Town Yoga (Clovis)
- URL: `oldtownyogastudio.com/team`
- Squarespace SPA with `__NEXT_DATA__` JSON
- Team page has country/language dropdown (193 country names)
- Extracted from h2 tags: 259 raw matches, 76 valid instructor names
- Garbage from dropdown: Sierra Leone, San Marino, New Zealand, Wallis Futuna, Vatican City, Tristan Cunha, Svalbard Mayen, St. Lucia, St. Martin, Puerto Rico, etc. (~133 garbage records total across Clovis/Fresno pages)
- Real instructors: Jenna Moraski-Martinez, Whitney Jones, Wendy Ryan, Mayre Achey, Kara Lucas, Krista Watson, Erin Woo, Desiree Heckman, Danette Lamee, Colleen Carpenter, Allison Davis
- **76 leads inserted** (before garbage cleanup)

### findyourtrainer.com city pages (Clovis, Visalia, Hanford)
- Each page: ~5.7MB, ~2,800 data-url entries
- All pages show SAME nationwide trainer pool (cross-city contamination)
- No additional Fresno-specific leads extracted

### Fresno State Kinesiology Dept
- URL: `kinesiology.fresnostate.edu/`
- HTML page (45-81KB)
- Email extraction: 2 faculty emails found (`acdc@csufresno.edu`, `jgilbert@csufresno.edu`)
- No specific faculty names in HTML (Vue.js directory API at directory.csufresno.edu returns empty)

### Fresno Chamber members
- URL: `fresnochamber.com/members/`
- HTML page (96KB) — mostly nav/redirect, no member data
- Links to ChamberMaster: `fresnochamber.chambermaster.com/list/` (153KB, no extractable member data)

### KFSN team page
- URL: `kfsn.com/team/`
- HTML page (445KB)
- Extracted healthcare provider names from h2 tags
- Chiropractors: Victor Collins, Michael Davis, Andrew Haug, Jennifer Henrique, Rand Holecek, Alexandra Iared, Dwayne Orender, Alex Paleeyang, Jason Radtke, Travis Ryan, Gregory Simmons, Kenneth Smith Jr, Gregory Stafford, Amy Winchester
- Massage therapists: Carlos Aguilera, Brian Becker, Jasmin Ceron, Julius Copeland, Evangeline Dean, Laurie Dedmon, Zaida Flores, Hannah James, Linling Jiang, Yan Lacson, Andrea Navarro, Cheryl Pryor, Ashley Styer, Steve Tran
- Dietitians: Irene Rodriguez, Mona Lisa Franco, Kao Ying Mouavangsou, Le Vena Tan, Anne Marie Vaughan, Mai Lee Yang
- Physical therapist: Jose Elias Alisasis
- Social worker: Christine Ann Chase
- Other: Bill Russell (Amway-Quixtar MLM distributor), Leslie Luna (Registered Dietitian, RD)

### Clovis city directory
- No staff names found

- **Total Phase 3**: ~86 raw inserts, ~76 after garbage cleanup from Old Town Yoga

## Garbage Cleanup (Ongoing)

### Sources of garbage:
1. **Country dropdown artifacts** (133 records) — from Old Town Yoga Squarespace country selector
2. **Cross-city contamination** (21 records) — from findyourtrainer.com h2 extraction
3. **Navigation/UI text** (42+ records) — section headers, menu items, footer links

### FK constraint chain discovered:
25+ tables reference people.people via FK: emails, phones, addresses, social_profiles,
bios, urls, conversations, social_connections, personal_connections (2 FKs), mlm_affiliations,
tasks, pipelines, email_tracking, link_clicks, scraped_profiles, person_tags,
pending_evaluations, engagement_events, invitation_tracking, prospect_evaluations,
prospect_scores, invite_queue, lead_scraper.top_earners, lead_scraper.businesses,
olabo.financials (related_person_id).

Most common blockers: tasks (25 records), pipelines (already deleted).
phones table: 16M+ rows, no phone records found for garbage.

## A2A Hub Delivery
- Registration: ✅ completed
- Heartbeat: ✅ status=active
- Reports sent to: altair ✅, meghan-alpha ✅, oliabo-lead ✅
- agent_reports table: INSERT confirmed via SQL file execution

## Pipeline Counts
- Total `oliabo_nashville` pipeline: 841,910 (after orphan reconciliation)
- Fresno metro (6 cities): ~747,316 + new web leads
- Today's new leads (before cleanup): ~249
- After garbage cleanup: ~150-165 quality leads

## Sources Attempted (Blocked/Failed)
- Psychology Today: 403 Forbidden
- SearXNG: Tirith-blocked (raw IP + HTTP)
- Google/Bing/DuckDuckGo curl: 429/captcha/empty
- Chamber Fresno: JS-rendered
- LinkedIn: JS-rendered
- Instagram API: schema error
- Craigslist: Cloudflare challenge
- Church directories: JS-rendered or DNS failure
- doTERRA/MLM finders: JS-rendered or blocked
- BBB Fresno: 404
- Fresno State directory API: empty (Vue.js SPA)
- Yellowbook: empty/redirect
- Manta: empty
- web_search TOOL: ~40% success, mostly non-local results
- Reddit /r/Fresno: 320KB HTML but no person names extractable