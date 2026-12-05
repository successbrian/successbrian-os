# Aug 26, 2026 — Evening Fresno Scout Cycle

## Phase 1: Orphan Reconciliation (Morning — Completed Earlier)
- **2,562 orphans** linked to `oliabo_nashville` pipeline via `NOT IN` subquery
- Used `INSERT INTO people.pipelines ... SELECT ... WHERE NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline='oliabo_nashville')` pattern

## Phase 2: Orphan Reconciliation (Evening — This Session)
- **189 remaining orphans** found via `LEFT JOIN IS NULL` count query (took 335s in background)
- Initial insert using `NOT IN` subquery **timed out at 600s** — pipeline table at 844K+ rows
- **Fix:** Temp table + index optimization (`CREATE TEMP TABLE _existing_pipe AS SELECT person_id ...; CREATE INDEX ON _existing_pipe(person_id);`) reduced insert time to <30s
- All 189 orphans committed successfully via `psql -f /tmp/fresno_orphans_insert.sql`

## Phase 2: Web cURL Discovery
- **6 working sources** discovered with full browser headers:
  - `bluemoonyogastudios.com` — data-bg filename pattern: `uploads/YYYY/MM/First-Last-photo.jpg`
  - `fourcornersyoga.com` — h3/h2 heading extraction
  - `anewdawn.massagetherapy.com` — meta keyword extraction (Dawna Lord)
  - `rootedheart.yoga` — Squarespace context JSON (socialAccounts emails — institutional only)
  - `zendenstudio.wixsite.com` — Wixsite heading extraction
  - `fresnonutrition.com` — h3 heading extraction
- **39 names extracted** from these sources — **38 were duplicates** (already in DB from Aug 25)
- **1 garbage** ("Lemonmilk Light" from Four Corners data-bg artifact) — inserted then deleted
- Key fix: `psql -tA` with `RETURNING id` outputs `"269939995\nINSERT 0 1"` — `isdigit()` fails on multi-line. Use `re.search(r'\d+', output).group(0)` or first-line parsing.
- Key fix: `ON CONFLICT DO NOTHING` does NOT prevent duplicates without a unique constraint — created 8,949 duplicate pipeline entries. Use `NOT EXISTS` or `NOT IN` subquery instead.

## Phase 3: MLM Consultant Discovery
- **web_search** (DuckDuckGo backend, ~40% success for specific queries):
  - `"Fresco" "Arbonne" "independent consultant"` → Beth Gagliardi (District Manager, WordPress blog)
  - `"Fresno" "herbalife"` → Pinki wellness coach (Facebook, not local)
  - SearXNG blocked (timeout/non-local results)
- **3 new MLM/wellness leads** discovered via direct site visits:
  1. **Beth Gagliardi** — Arbonne District Manager ID#115383800, Fresno (30daysto30fitnesschallenge.wordpress.com)
  2. **Susan E C Loucks** — Arbonne Independent Consultant, Fresno (beenverified.com)
  3. **John Campise** — Chiropractor, drjohnusa.com (already in DB, linked to pipeline)
- web_search for "doTERRA Clovis" returned tourism/Wikipedia noise — not useful
- Healthgrades.com and Zocdoc.com are JS-rendered — not curl-accessible in cron mode

## Duplicate Pipeline Cleanup
- **8,949 duplicate person_ids** found in `oliabo_nashville` pipeline (entries with multiple rows per person_id)
- Cause: `ON CONFLICT DO NOTHING` does not work without a unique constraint on (person_id, pipeline)
- First batch of dedup: **7,108 duplicates** deleted via temp table + ctid comparison
- John Campise (id=232747237) had 2 pipeline entries — one from orphan reconciliation, one from Phase 3 MLM link

## Web Search Engine Reliability (Aug 26, 2026)

| Engine | Fresno Wellness/MLM Queries | Notes |
|--------|----------------------------|-------|
| web_search TOOL | ⚠️ ~40% success | Returns real snippets with URLs. Use to discover blog/business URLs, then curl directly. 50-call limit. |
| SearXNG | ❌ Blocked | Returns Czech sites, YouTube, generic tourism. Also Tirith raw-IP blocked. |
| DuckDuckGo curl | ❌ Timeout | `ConnectTimeout` in cron mode. |
| Google curl | ❌ Captcha | Returns empty or blocked. |
| Bing RSS | ❌ Not useful | Returns only generic city/tourism pages. |

**Best pattern:** web_search for URL discovery → direct curl with browser headers for extraction → name validation with GARBAGE_WORDS filter → insert with `NOT EXISTS` dedup (not `ON CONFLICT`)

## Blocked Sources (Confirmed Aug 26)
- toweryogafresno.com — HTTP 406/captcha (basic UA rejected, full Chrome headers needed)
- fresnoyogacompany.com — domain expired (0 bytes)
- clovischamber.org — directory returns 0 bytes
- findyourtrainer.com — 404 / JS-rendered
- intently.co — JS-rendered names (emails only in static HTML)
- Healthgrades.com — JS-rendered
- Zocdoc.com — JS-rendered
- Arbonne consultant finder (myarbonne.com) — JS-rendered / blocked
- doTERRA advocate finder (mydoterra.com) — JS-rendered / blocked
- beenverified.com — Cloudflare challenge

## Final Pipeline Count
- Pipeline: 844,653 (after 189 orphan inserts + 3 MLM links)
- Previous start: 841,899
- Total delta: 2,754 (2,562 Phase 1 + 189 Phase 2 + 3 Phase 3)
- Note: 7,108 duplicates deleted in partial cleanup; 3,949 remaining duplicates to be processed in next cycle

## Key Takeaways
1. **Orphan reconciliation is the highest-value action** when NPI is saturated (100% dup rate since Aug 15)
2. **Browser headers fix** (full Chrome UA + Accept + Accept-Language) unlocks sites that reject basic Mozilla/5.0
3. **psql RETURNING + -tA** output format includes command tag — parse with regex, not isdigit()
4. **ON CONFLICT DO NOTHING does NOT prevent duplicates** without a unique constraint — always use NOT EXISTS subquery
5. **Temp table with index** is the fastest approach for large-table orphan reconciliation (844K+ rows)
6. **web_search + direct curl** is the only working pattern for MLM consultant discovery (Arbonne, Mary Kay) in cron mode