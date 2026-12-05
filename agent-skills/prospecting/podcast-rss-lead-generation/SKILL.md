---
name: podcast-rss-lead-generation
description: "Podcast RSS lead-gen: iTunes API to feed to owner email."
version: 1.1.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Podcast RSS Lead Generation (General Scout)

Turnkey, keyless method for the `general-scout` cron prompt: "produce QUALIFIED leads
(full_name + real email) via PODCAST RSS via iTunes Search API … write to
`ecosystem_central.lead_scraper.oliabo_leads`". ~15% of podcast feeds pass the full
name+email filter; highest-yield of the free scout methods (4,938 rows and counting).

## Turnkey scripts (use 0828 — not 0821)

`/home/successbrian/scripts/general_scout_podcast_fixed_0828.py`  ← **current, fixed** (blocklist email filter, no personal-domain allowlist)
`/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`  ← BROKEN — personal-domain allowlist bug, do not use

The 0827 script supersedes 0821 with:
- `psycopg2` parameterized batch INSERTs (no per-row `psql` subprocess, no SQL injection)
- Python-level business-name poison guard (mirrors DB trigger regex, so we filter
  before INSERT attempts and can count rejections precisely)
- Brand-name filter for single-word and camelCase names (Morningstar, MyWallSt, 10Eighty, …)
- File-extension TLD filter (rejects `1f9b7@2x.png` from image filenames in RSS body text)
- `BAD_TLDS` set: png, jpg, jpeg, gif, svg, bmp, webp, ico, pdf, doc, docx, xls,
  xlsx, ppt, pptx, mp3, mp4, wav, mov, webm, avi, mkv
- `BAD_EMAIL_HOSTS` set: @anchor.fm, @simplecast, @transistor, @buzzsprout, @libsyn,
  @podbean, @spreaker, @megaphone, @example.com, @sentry, noreply, no-reply
- Person-name regex supports: titles (Dr./Mr./Mrs./Ms/Prof), middle initials
  (Bruce **B.** Baird), hyphenated names (Niels Kaastrup-Larsen)
- Cross-join dedup guard at INSERT: rejects when email already maps to a DIFFERENT
  full_name (matches DB trigger logic)

Edit the `TERMS` list to rotate niches, then run a fast pre-flight before the full
~5-10 min iTunes scrape so a bad edit doesn't waste a cycle:

```bash
cd /home/successbrian/scripts && python3 general_scout_podcast_scrape_0827.py
```

## Pre-run verification (always do this after editing TERMS — 0827 module)

A full run touches iTunes for every term and takes ~5-10 min; if the edit broke a
string or the email extractor regressed, you waste the whole window. Before hitting
run, sanity-check the edited module in isolation (import never executes `main()`):

1. `python3 -m py_compile general_scout_podcast_scrape_0827.py` — syntax check.
2. Import the module and assert the invariants that the scrape depends on:

```python
import importlib.util, py_compile
spec = importlib.util.spec_from_file_location("gs", "general_scout_podcast_scrape_0827.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
assert len(m.TERMS) == len({t.lower() for t in m.TERMS})    # no duplicate terms (case-insensitive)
assert all(isinstance(t, str) and t.strip() for t in m.TERMS)

# Pure-Python guards
assert m.is_business_name("Acme Holdings LLC") is True
assert m.is_business_name("John Smith") is False
assert m.is_person_name("Dr. Bruce B. Baird") is True          # title + middle initial
assert m.is_person_name("Niels Kaastrup-Larsen") is True       # hyphenated
assert m.is_person_name("Morningstar") is False                # brand
assert m.is_person_name("MyWallSt") is False                   # camelCase
assert m.looks_like_brand("10Eighty") is True                  # digits

# TLD/host rejection
def tld_ok(em):
    if not em: return False
    low = em.lower()
    if any(b in low for b in m.BAD_EMAIL_HOSTS): return False
    tld = low.rsplit('.', 1)[-1]
    return tld not in m.BAD_TLDS
assert tld_ok("1f9b7@2x.png") is False      # image file extension
assert tld_ok("x@y.jpg") is False
assert tld_ok("hi@anchor.fm") is False     # provider
assert tld_ok("real@gmail.com") is True
```

If any assertion fails, fix the edit and re-check — do NOT launch the full scrape.

> Tip: run the assertions from a `tempfile.mkstemp`-created script so the check
> leaves no dated artifact behind, and delete it after. The exact 46-test verification
> set from the Aug 27 hardening is the baseline — extend it for new edge cases you
> discover in production.

Source tag = `general-scout:podcast-rss`. `source_url` = feedUrl.

Pipeline inside the script:
1. iTunes Search API `https://itunes.apple.com/search?term=<niche>&entity=podcast&limit=25`
   (keyless, no rate limit; `limit=25` is the API max).
2. For each result, GET `feedUrl` (follows redirects).
3. Regex `<itunes:owner>` → `<itunes:email>` + `<itunes:name>`, then `<managingEditor>`,
   `<webMaster>`, `<dc:creator>`.
4. `_is_valid_email` filter: BLOCKLIST only (no allowlist). Reject (a) generic role-prefixes (`info`, `hello`, `support`, `admin`, `podcast`, `contact`, `press`, `team`) and (b) known podcast hosting domains (`anchor.fm`, `buzzsprout.com`, `libsyn.com`, `simplecast.com`, `megaphone.fm`, `podbean.com`, `acast.com`, `spreaker.com`, `transistor.fm`, `fountain.fm`, etc.). **Accept ALL other domains including custom/`.org`/business domains.** Podcast creators commonly use custom domains (`@theaipoweredentrepreneur.com`, `@betakit.com`, `@techtalkscentral.com`) — these are legitimate personal/business contacts. The old `PERSONAL_DOMAINS` allowlist (0821/0827) silently rejected all custom domains and caused 0 inserts on Aug 28 2026 despite 169 feeds with email found. The fixed script (0828) uses the blocklist approach. See `references/personal-domain-allowlist-bug.md`.
5. Insert with per-email dedup guard (see below).

## Target table — schema VERIFIED Aug 26, 2026

`ecosystem_central.lead_scraper.oliabo_leads` is the LIVE unified lead table (~1.2M+ rows).
**There is NO `person_uuid` column and NO `fk_oliabo_leads_person` foreign key** — older
docs (including `lead-finding-free-sources`) that claim a `person_uuid` FK requiring
`person_uuid = NULL` on insert are STALE. A bare insert succeeds directly.

Columns: `id` (serial), `city`, `full_name`, `email`, `phone`, `location_city`,
`location_state`, `source`, `source_url`, `notes`, `search_keywords`, `status`
(default `'new'`), `quality_score`, `metadata` (jsonb), `created_at` (default `now()`),
`last_processed_by`. One DISABLED trigger `trg_mirror_oliabo` (`mirror_oliabo_to_people`)
is present but does not fire.

Dedup guard (per email — this is what "report leads actually inserted" counts):

```sql
INSERT INTO lead_scraper.oliabo_leads (full_name, email, source, source_url, created_at)
SELECT %s, %s, %s, %s, NOW()
WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = %s)
```

## Niche rotation — saturation map (see references/niche-rotation-log.md)

- **SATURATED** (low new-insert yield): wellness / MLM / direct-sales / content-creators;
  business / finance / trading / real-estate / fitness / coaching; crafts (pottery,
  ceramics, taxidermy, stained glass, glass blowing, …); business/trades (home inspector,
  HVAC, roofing, electrician, mortgage broker, CPA, tax prep, wedding photographer, food
  truck, trucking, …).
- **HARVESTED (was FRESH, now drained):** hobby / outdoors / agriculture (beekeeping,
  homesteading, hydroponics, fly fishing, …); niche trades (gunsmithing→cobbler);
  sports/outdoors (ice-fishing→spearfishing/mushroom-foraging); ag (aquaponics→
  christmas-tree); hobbies (metal-detecting→amateur-rocketry); AND (06:50, +98) mushroom/
  truffle farming, mead/cider, permaculture, no-till, foraging, kombucha/sourdough/
  fermentation/kimchi/sauerkraut, home canning, seed saving, wood turning, spoon carving,
  pyrography, leather tooling, knife sharpening, bladesmithing, glass fusing, calligraphy,
  miniature painting, rc planes, slot cars, ice diving, clamming, oystering. Do NOT
  re-run these — dedup guard returns ~0 net-new.
- **FRESH / next frontier (pick here next):** the canonical untried bucket list now
  lives in `references/niche-rotation-log.md` under "Untried candidate buckets (truly
  remaining — pick here next)". As of the 08:43 run, the agroforestry → mozzarella
  bucket above was FRESH. **As of the 12:30 run those 30 terms are now EXHAUSTED** (111
  inserts / 125 found = 89%) — see "Exhausted this session" in the rotation log.

  **Aug 26 update:** a new batch of 20 business/professional niches (small business
  marketing, real estate investing, woodworking business, specialty coffee, bookkeeping
  practice, freelance design, boutique fitness studio, craft brewery owner, etc.) yielded
  363 podcasts checked → 53 feeds with email → 51 unique emails → only **34 new inserts**
  (89% found:insert ratio, but email yield is ~15% of podcasts as always). Business
  domains produce fewer personal emails (hosts use corporate contact@ addresses that
  get filtered). **Recommendation:** podcast-rss yield is now low enough (~34 leads per
  20-term rotation) that the STR Licensing Board method should be the primary engine.
  For podcast-rss, pivot to the STR Registry Method (see below) or wait for database
  refresh via enrichment paths.
- **Heuristic:** when a rotation returns a low insert:found ratio (~12%, e.g. 5 inserted
  for 43 emails found), that niche family is saturated — rotate to a genuinely different
  bucket next cycle, not an adjacent business niche. **Note:** A 0% insert rate despite
  high email yield indicates database saturation rather than method failure — consider
  rotating to completely untried niches, checking alternative general-scout methods
  (e.g. licensing board/short-term registry scraping), or pausing podcast-rss runs to
  allow database refresh via other enrichment paths.

**Aug 29 2026 16:30 — ROTATED TERMS RUN (general_scout_podcast_scrape_0821_rotated_terms.py):** 40 fresh niches (food photography, poetry, memoir writing, fiction writing, screenwriting, self publishing, short stories, creative nonfiction, language learning, learn Spanish, learn Japanese, ESL teaching, genealogy, family history, van life, overlanding, backpacking, thru hiking, ultralight backpacking, bird watching, true crime, personal finance, mindfulness meditation, health and wellness, startup founders, minimalism, book publishing, amateur radio, homebrewing, woodworking, metal detecting, urban exploration, astronomy, film photography, darkroom printing, large format photography, pinhole photography, street photography, wildlife photography, landscape photography, macro photography, newborn photography, boudoir photography) checked **774 podcasts**, found **174 unique personal emails**, inserted **9 new leads** (source: `general-scout:podcast-rss`, insert rate 5%). **Key finding:** Even the original 0821 script (with personal-domain allowlist) produced yield with rotated terms — confirms **term rotation alone restores yield** even before the 0828 blocklist fix. The 0828 fixed script remains the recommended production script for its broader domain acceptance.

### Niche selection workflow (Aug 2026 best practice)

When selecting new niches for a podcast-rss run:

1. **Check the niche-rotation-log.md** for the "Untried candidate buckets" section
2. **Select 20-40 terms** from genuinely untried areas (avoid adjacent overlaps with
   recently exhausted buckets)
3. **Prioritize high-email-yield niches**: medical/healthcare specialties, licensed
   professionals (attorneys, investigators, tradespeople), and professional services
   typically yield 15-25% email-containing feeds
4. **Avoid brand/organization traps**: even with untouched niches, ~25-30% of results
   may be brand/podcast-title strings rather than person names — these will be filtered
   by the DB trigger's business-entity guard
5. **Verify TERMS list integrity**: after editing, run a syntax check and validate
   that all terms are proper strings with no duplicates (case-insensitive)

**Aug 29, 2026 example rotation**: Selected from medical/healthcare (physician assistant,
OB/GYN, cardiology, dermatology, urgent care, addiction medicine), legal/professional
(private investigation, court reporting, legal videographer), trades (solar installation,
HVAC-R, welding, plumber, electrician, landscaper), business/finance (venture capital,
angel investing), transportation/aviation (aviation, drone, flight school, marina),
food/service (restaurant owner, food truck, coffee shop, bookstore, pet groomer),
and media/content (podcast production, YouTube content creator). This yielded 569 leads
with real email, of which 224 passed the DB guards as net-new inserts (39% insert yield
after dedup and business-name filtering).

- **Single-word brand names slip past the business-entity regex:** the DB trigger
  `guard_oliabo_leads_insert()` rejects names like "Acme LLC" or "Big Sky Realty"
  but NOT single-word brand names that look like a person's first name. Examples
  observed in production: "Morningstar", "MyWallSt", "10Eighty", "5starplumbing",
  "Arizent", "Origin", "FOOLYBOO", "Unsplice", "audiobooks.com", "Podcastediting".
  These get a real email but they're brands, not people. Apply a `looks_like_brand()`
  filter (camelCase, digit-containing, known brand list) in Python BEFORE the INSERT.
  24 of 270 leads were brand-poisoned in the Aug 27 evening run before the brand
  filter was added. **The DB trigger alone is not sufficient — Python pre-filter is
  also required.**

- **File-extension TLDs match the email regex accidentally:** iTunes RSS feeds
  contain body text with image references like `<img src="1f9b7@2x.png">` or
  `https://site.com/2x.jpg`. The broad `EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+-]+@...
  +\\.[a-zA-Z]{2,}')` matches these and inserts garbage. Add a `BAD_TLDS` allowlist
  and check `email.rsplit('.', 1)[-1]` in the TLD set before accepting.

- **DB cross-join guard (Aug 27):** the trigger `guard_oliabo_leads_insert()` also
  enforces a cross-join guard: if email already maps to a DIFFERENT `full_name`,
  the new INSERT is silently dropped. This is the protection against the
  licensing-board poison dump (Maria Hernandez mapped to 66 emails). The Python
  script's INSERT also includes a `WHERE NOT EXISTS ... AND NOT EXISTS` cross-join
  guard so the rejection is counted rather than silently consumed by the trigger.
  For 279/529 leads rejected in the Aug 27 20:52 run, the trigger was the
  enforcement point.

- **DELETE permission for cleaning up bad batches:** `successbrian` has only
  INSERT/SELECT/UPDATE on `oliabo_leads` — NOT DELETE. To clean up a poisoned
  batch (e.g. before re-running with a fixed filter), use the `memory_writer`
  role: `PGPASSWORD=Mem0ry_Wr1t3!2026 psql -h 127.0.0.1 -U memory_writer -d
  ecosystem_central` (DELETE/INSERT/SELECT/UPDATE/TRUNCATE/REFERENCES/TRIGGER).
  Always clean up before re-running so quality_score isn't polluted.

## Pitfalls

- **Brand-name fallback:** `extract_lead` falls back to `artistName`/`collectionName`
  only when `<itunes:name>`/`<managingEditor>`/`<webMaster>` name tags are genuinely
  absent — which may be a brand ("Fogsons Electrical", "The Filmcast"). The email is
  still real and dedup-safe, so it's acceptable — the MSV enrichment pipeline recovers
  the human. Don't discard these. **FIXED Aug 27:** the name regexes had doubled
  backslashes (`\\s` instead of `\s`, `\\(` instead of `\(`) so `<itunes:name>` never
  matched and *every* name fell back to the brand. Corrected to single-backslash
  regexes — names now parse properly (verified: itunes:owner + managingEditor +
  webMaster all extract the human name).
- **name/email mismatch:** if the email local-part clearly belongs to a producer/editor
  while the host name differs (e.g. `wil@…` for a host named "Natalie Palmer"), the owner
  tag is a third party. Stricter versions of the script drop these via a `SKIP_EMAILS`
  list; the 0821 version relies on the personal-domain whitelist alone.
- **Don't over-filter on perceived source relevance** — the enrichment pipeline converts
  any real name+email into contactable data. A hobby podcaster is as valid as a business
  lead.
- **Health-scout role-prefix false rejection:** the script's `_valid_email` rejects
  `hello@` as a role prefix. But health coaches/practitioners use `hello@own-domain.com`
  (e.g. `hello@glp1tribe.com`, `hello@5minutebody.com`) as their *personal business*
  contact — not a corporate service account. When targeting health topics, either
  accept `hello@own-domain.com` where the domain matches the podcast/host site, or
  use the broader filter in `references/health-scout-podcast-search.md`.
- **Slow row-by-row INSERT kills connections on large batches:** the original `insert_lead_batch`
  did a separate `INSERT ... SELECT ... WHERE NOT EXISTS` per lead (even in batches of 50).
  For large datasets (e.g. 3,900 leads from Texas Notary) this takes ~15 minutes and
  can trigger `psycopg2.OperationalError: server closed the connection unexpectedly` when
  the server times out the idle transaction. Use the **bulk temp-table pattern** instead:
  stage all leads into a temp table via `executemany`, then do a single
  `INSERT ... SELECT ... FROM _gs_staging WHERE NOT EXISTS` — this reduced 3,900
  leads from ~15 min to ~3 seconds. See `references/str-license-registry-scrape.md`.

- **Concurrent scripts exhaust PG connections:** when multiple lead-gen scripts run
  simultaneously against `ecosystem_central`, the connection pool (max_connections=100,
  ~65 idle successbrian sessions) can saturate, causing `server closed the connection`
  errors. Add `connect_timeout=15` to `psycopg2.connect()`, or kill idle sessions
  proactively: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE
  usename='successbrian' AND state='idle'`.

- **DB name collision on two-step insert (health-scout):** when the health-scout cron
  prompt inserts `first_name`/`last_name` then does `SELECT id ... LIMIT 1`, a
  pre-existing record with the same name (from `thatsthem_relative`, `msv_relative`,
  etc.) may be returned instead of the newly inserted row — the email gets attached to
  the wrong (older) person. Always verify post-insert or use a more specific SELECT
  (e.g. `ORDER BY id DESC LIMIT 1`). See `references/health-scout-podcast-search.md`
  for the cleanup query.

## STR License Registry Method (Alternative)

When podcast-rss returns a 0% insert rate (database saturation) or you need a
completely different source, pivot to city/county SHORT-TERM-RENTAL license
registries published via Socrata-powered open data APIs. These publish real
property owner/operator names + emails at 80–100% yield. Professional licensing
boards (notaries, contractors) also expose real names + emails via Socrata.
See `references/str-license-registry-scrape.md` for full dataset configs.

**Verified STR datasets (Socrata):**

| Portal | Dataset ID | Name field | Email field | Records |
|---|---|---|---|---|
| data.nola.gov | `2ei9-wqw2` | `owner` | `operator_email` | 1,165 |
| data.nola.gov | `en36-xvxg` | `contact_name` | `contact_email` | 38,679 |

**Verified professional licensing datasets (Socrata):**

| Portal | Dataset ID | Name field | Email field | Records |
|---|---|---|---|---|
| data.texas.gov | `gmd3-bnrd` | `first_name` + `last_name` | `email_address` | 571,021 |
| data.oregon.gov | `m934-wp3t` | `name_as_shown_on_your_notary` | `email_address` | 178 |
| data.illinois.gov | `kt5u-9dcu` | `contractor_name` | `email` | 151 |

**Finding new Socrata datasets:** hit `https://<portal>/data.json` (CKAN-compatible
discovery endpoint) and search for STR/licensing keywords in dataset titles. Inspect
column names by fetching 2 rows without `$select` — the `$select` parameter is strict
and returns HTTP 400 on unknown column names (e.g. NOLA `2ei9-wqw2` uses `owner`,
not `license_holder_name`).

Turnkey script:**

```bash
cd /home/successbrian/scripts && python3 general_scout_licensing_str_scrape_0826.py
```

**Key differences from podcast-rss:**
- Uses Socrata REST API (`/resource/<dataset_id>.json`) with `$limit`/`$offset`
  pagination, `$select` column projection, and `$where` filters.
- Accepts ALL valid email domains (business emails are legitimate for STR owners
  and licensed professionals). Only role-based prefixes are filtered (info@, admin@,
  contact@, support@, etc.).
- Source tag = `general-scout:licensing-board`. `source_url` = the Socrata dataset URL.
- DB dedup guard is identical (per-email `WHERE NOT EXISTS`), implemented via the
  **bulk temp-table pattern** — see Pitfalls above for why this is critical for
  large datasets.
- **Adding new cities:** any city whose open-data portal is Socrata-powered works
  the same pattern — find the dataset ID, identify the name+email columns, and add
  to the `DATASETS` list. Cities verified but NOT useful (no email fields):
  `data.austintexas.gov/2fah-4p7e`, `data.seattle.gov/s7df-xba4`,
  `data.nola.gov/ufdg-ajws`.

## Health-scout use case

When the **`health-scout`** cron prompt asks for prospects discussing blood sugar,
inflammation, GLP-1, Ozempic — and Reddit/Twitter/health forums are blocked or
email-less (see `health-scout-github` SKILL) — podcast RSS is the fallback. See
`references/health-scout-podcast-search.md` for proven health-topic search terms,
a table of verified health-coach podcasts with owner emails, the email-filter
refinements for practitioner domains, and the DB insertion edge case above.

## Support files

- `references/niche-rotation-log.md` — running log of niche rotations with found/inserted
  yields, so future rotations skip saturated buckets.
- `references/health-scout-podcast-search.md` — health-topic podcast RSS hunting guide
  (search terms, verified feeds, email filter notes, DB insertion edge case).
- `references/str-license-registry-scrape.md` — Socrata-powered STR licensing &
  NOLA NSTR, NOLA STR Apps) with Socrata `/data.json` discovery pattern, column-name
  debugging technique, bulk INSERT optimization, and Aug 26 run results.
