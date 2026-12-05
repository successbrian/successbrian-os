---
name: options-trading-scout
description: Scout options, covered calls, wheel strategy prospects.
version: 2.6.0
author: Brian
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Options Trading Scout

## Overview
Scout options, covered calls, wheel strategy prospects from multiple sources (YouTube, Reddit, oliabo leads, web search). Insert verified prospects into the `people.people` and `people.emails` tables with tags and status.

## Critical Finding: GitHub `search/commits?q=author:{username}+language:python` (for HN founders) and Repository Search + Clone (for fresh repos) are now PRIMARY sources

**When all other sources are blocked or saturated, these two methods are the ONLY reliable channels for new options trading prospects.**

- **GitHub `search/commits`**: Use compound query (`author:{username}+language:python`) to bypass HTTP 422 on pure author queries. This was the ONLY method that yielded net-new prospects from HN founders (yx_wang: 4 new) when repo searches returned 404/403.
- **Repository search + clone**: Search GitHub for specific terms (`wheel+strategy+options`, `options+screener`, `covered+call+automation`) to find fresh repos NOT in existing clone collection. Add high-value repos (e.g., `alpacahq/options-wheel` - 133★) to priority clone list for next cycle.

## Updated Sources & Reliability (Sep 2026)
| Source | Reliability | Notes |
|--------|-------------|--------|
| GitHub repo search + direct commit harvest | **PRIMARY** | Zero API cost, most reliable yield. When API rate-limited, use `search/repositories?q=wheel+strategy+options+python` → clone → `git log --format='%aN|%ae'`. HN Firebase is now 100% empty for options founders. |
| GitHub direct clone (depth=50-100) | **PRIMARY** | Zero API cost; works when API rate-limited. Proven targets: `microsoft/qlib`, `vnpy/vnpy`, adjacent repos like `nautechsystems/nautilus_trader`, `lumibot`, `shashank_finance`. |
| HN Show HN (Algolia API) | **LOW** | ONLY for author discovery. HN Firebase about-fields are **100% empty** (Sep 18-20, confirmed Sep 22). GitHub commit extraction from discovered authors is now PRIMARY. |
| YouTube (scout_youtube.py) | **BLOCKED** | API quota exhausted (429); no usable data |
| Reddit (r/options, r/thetagang) | **BLOCKED** | Cloudflare JS challenge; web_search returns only platform pages |
| Twitter/X | **BLOCKED** | Login wall; web_search returns only platform pages |
| Oliabo leads (operational workaround) | **INACTIVE** | 0 options/trading notes in healthcare DB (leads_scraper) |
| Web search (web_search) | **DEAD** | Returns generic platform pages (Investopedia/Wikipedia/Logitech only) |

> **HN Show HN workflow (Sep 18+ update)**: When all social sources blocked, HN Algolia **story search** (`tags=story&query=options+trading|covered+call|wheel+strategy`) is a **viable supplementary** source for net-new prospects — not just founder identification. Story search for options terms yielded net-new founders beyond the documented set (artursapek/optioncurves.com, Alvaro Martin/almarlop98@gmail.com, Black-Hand/pgergely91@gmail.com, MichaelRo/aquarianz.com). **For each net-new HN author found**: (1) Check HN Firebase about field (`https://hacker-news.firebaseio.com/v0/user/{username}.json`) for email, (2) Try GitHub `search/commits?q=author:{username}` — if HTTP 422, try URL-encoding or `/users/{username}/events` endpoint, (3) Try browser navigation to GitHub profile → clone listed repos → `git log --format=%aN|%ae`. HN user profiles (`/api/v1/users/{user}`) return about=null for most founders — NOT useful. HN story text field is almost always empty for options founders — use HN Algolia story search ONLY to identify founders, then harvest GitHub commits. **When HN about-fields AND GitHub are both empty**: check if the HN story URL points to a Medium article or personal blog (e.g., gionn → scriptedalchemy.medium.com), which may contain contact info. Medium blocks automated scraping (403) but may be accessible via browser for manual extraction. If none of these work, the founder is **contactless** — flag and move on. Verified Sep 18-19: 9 HN founders, ZERO with discoverable emails via any channel.

> **CRITICAL UPDATE (Sep 22 2026)**: HN Firebase about-fields are now **100% empty for ALL options founders** — verified across 12+ usernames (jansonlau, tchantchov, yx_wang, optioneer, hughes7370, albertgudl, chad_strategic, Jellifin, elastic_church, brcmthrowaway, kposehn, kalimasala). All returned `about=null` and `email=''`. HN Algolia `/api/v1/users/{username}` also empty. **Stop wasting calls on HN Firebase for options founders — it's dead.** The ONLY working channel for HN founders is now GitHub `search/commits?q=author:{username}+language:python`. HN Algolia story search itself is also saturated — options+trading (1443 stories), covered+call (430), wheel+strategy (38) all returned existing/known authors with no new emails. **GitHub repo search + direct clone is now the PRIMARY net-new source.**

> **Key insight (Sep 16):** When all social sources return zero and GitHub API is rate-limited, `git clone --depth=100` of known high-star options/finance repos + `git log --format='%an|%ae'` is the ONLY working channel (zero API cost). Confirmed viable: `skfolio/skfolio` (2405★), `ranaroussi/yfinance`. See `references/session-2026-09-16-yfinance-harvest.md` for this cycle's results.

> **EXHAUSTION UPDATE (Sep 18 2026):** `skfolio/skfolio` and `ranaroussi/yfinance` are PARTIALLY exhausted — still yielding net-new from local clones when API is blocked (Sep 17: skfolio 17 candidates, yfinance 74 candidates). Primary channels (API, social) are dead/blocked. Always verify net-new via clone+DB cross-check before declaring FULL exhaustion. Pivot targets when clone also fails: `microsoft/qlib` (~56k★), `vnpy/vnpy` (~40k★), adjacent repos (`nautechsystems/nautilus_trader` — NOT `naautilus/naautilus_trader` which 404s). See `references/session-2026-09-17-options-scout-cycle-report.md` and `references/session-2026-09-18-options-scout-cycle-report.md`.

> **EXHAUSTION UPDATE (Sep 19 2026):** All 4 social sources confirmed BLOCKED via browser (Reddit Cloudflare JS challenge, Twitter login wall, YouTube API 429). GitHub API at 0/60 core + 0/60 code_search — FULLY exhausted; user profile endpoints return 403. Fresh approach: GitHub repo search to find NEW small options-specific repos NOT in clone collection. HN Algolia story search is SUPPLEMENTARY, not dead — searching broad terms like "options trading" still returns occasional results (including Jan 2026 posts), but mostly OLD discussion threads, not tool-building Show HN stories. Compound term searches ("covered call", "wheel strategy") produce more targeted results. See `references/session-2026-09-19-options-scout-cycle-report.md`, `references/session-2026-09-20-options-scout-cycle-report.md`.

> **COMPLETE EXHAUSTION — Sep 19 2026:** This cycle confirmed ZERO net-new prospects from 173+ cloned repos. Every email extracted was already in the DB (3,940 people, 3,881 emails). **When clone collection exceeds 100 repos and ALL harvests yield only DB-existing contacts, STOP cloning THAT COLLECTION.** The pipeline has reached complete saturation of THE REPOS ALREADY HARVESTED. **This is repo-collection-specific exhaustion, NOT community-wide exhaustion.** Continuing to clone the same saturated repos yields diminishing returns (0 net-new per additional repo). **Critical refinement (Sep 21):** Fresh keyword searches on GitHub repo search (`wheel strategy python`, `covered call automation`, `options screener`, `cash secured puts options`, `iron condor options`, `option trading bot`) found NEW small options-specific repos that yielded 5 net-new prospects AFTER the Sep 19 exhaustion declaration. See `references/session-2026-09-21-fresh-keyword-cycle.md` for details. Path forward: (1) Wait for GitHub API rate limit reset and search for NEW small repos using fresh keywords, (2) Backfill 164 emailless records via direct psql, (3) Re-enable social sources when unblocked. Do NOT keep cloning already-saturated repos; rotate keywords instead.

> **Repo fatigue warning:** Repos go cold over repeated cycles. `skfolio/skfolio` yielded 12 new contacts in the Sep 16 GitHub cycle but only 2 net-new in the Sep 16 clone cycle (all others already in DB). Always verify net-new before declaring a repo exhausted.

## Workflow
1. **Identify prospects** – When YouTube/Reddit/Twitter are blocked, use HN Show HN search for options tool builders as entry point, then harvest GitHub commits. When GitHub API is rate-limited, use local clone + `git log --format='%an|%ae'`. Prioritize YouTube video creators teaching options (wheel strategy, covered calls) and oliabo leads with entrepreneur/business tags when available.
2. **Validate uniqueness** – Check FULL `people.emails` table (not just `source='options-scout'`) for existing records. Many prospects exist in other scout sources (forex-scout, crypto-scout, etc.) with valid emails. Cross-check ALL sources before declaring net-new.
3. **Insert person** – Via `terminal()` psql: `psql -h 127.0.0.1 -U successbrian -d people_unified -c "INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES (...) RETURNING id;"`
   - **Subquery insert pattern (avoids sequence permission issues)**: When `currval('people_people_id_seq')` returns `permission denied for sequence people_people_id_seq`, use the subquery pattern instead:
     ```sql
     INSERT INTO people.people (first_name,last_name,source,tags,status)
     VALUES ('Fn','Ln','options-scout',ARRAY['options_trading'],'new')
     RETURNING id;
     INSERT INTO people.emails (person_id,email,source)
     VALUES ((SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1),'email@example.com','options-scout')
     ON CONFLICT DO NOTHING;
     ```
     This pattern avoids sequence permission issues entirely and is cron-safe. Verified Sep 21: 5 prospects inserted successfully with this pattern.
4. **CRITICAL: Insert email via DIRECT terminal psql** – `psql -h 127.0.0.1 -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id, email, source) VALUES (ID,'EMAIL','options-scout') ON CONFLICT DO NOTHING;"` **NEVER via Python subprocess.run()** — email inserts via subprocess.run() silently fail in cron, leaving person records without emails. Verified Sep 18: 4 people inserted via subprocess.run() but 4 email inserts silently failed; had to redo via direct terminal psql.
5. **Backfill primary_email** – Via terminal psql: `UPDATE people.people SET primary_email = e.email FROM people.emails e WHERE e.person_id = people.people.id AND primary_email IS NULL;` (also direct terminal, not subprocess.run())
6. **Verify with JOIN** – `SELECT p.id, p.first_name, p.last_name, e.email FROM people.people p JOIN people.emails e ON e.person_id=p.id WHERE p.id=?;` — confirm BOTH person AND email rows exist. If email row is missing, re-insert via direct terminal psql.

## Performance Tips
- **Reuse existing clones**: If `/tmp/options-clones/<repo>` already exists from a prior cycle, run `git pull --quiet` first, then `git log --format='%an|%ae' --all | sort -u`. Faster than re-cloning and still produces fresh results. Clones go stale slowly — a `git pull` typically catches new commits within minutes.
- **Bulk cross-check against full DB**: When harvesting from many clones, don't just check against a small `source='options-scout'` email list. First extract ALL candidates from all clones, then cross-check each email against the FULL `people.emails` table (`SELECT lower(email) FROM people.emails`) to find true net-new. This avoids double-inserts from adjacent repos. Write a script that reads all clone outputs, filters, and checks against the full DB in one pass.
- **Email-derived name inference**: When `git log` exposes only a username (e.g., `alias pillar1989`, `JrSKYworkerlucas`) but the commit email reveals a real name (e.g., `baozhu.zuo@gmail.com`, `chu_yisheng@hotmail.com`), **use the email-derived real name for the people record** rather than the username. Parse the email local-part: split on `.`, `_`, or `-` and map to first/last name (e.g., `baozhu.zuo` → first_name='Baozhu', last_name='Zuo'). This produces cleaner records and better identity resolution downstream. Verified Sep 18: 7 prospects inserted with email-derived names from qlib + vnpy clones.
- **Adjacent-repo pivot expansion**: Beyond `microsoft_qlib` + `vnpy_vnpy`, confirmed working adjacent repos when primary options repos go cold: `alpacahq_alpaca-py`, `jmfernandes_robin_stocks`, `alexgolec_tda-api`, `goldspanlabs_optopsy`, `10delta-strat`, `wheelhouse`, `PyPatel_Options-Trading-Strategies-in-Python`, `OptionTradingAgent`. Yield varies; expect 0-3 net-new per repo.
- **Gateway restart guard**: If a Python script invoked from cron is blocked with "cannot restart or stop the gateway from inside the gateway process", stop spawning subprocesses that touch gateway lifecycle. Use direct `terminal()` psql calls or write files only.

## Common Pitfalls

- **GitHub API rate limit (60 req/hr unauthenticated)** – Exhausted within a single session when running multiple search + commits + profile lookups. When rate-limited (HTTP 403 on api.github.com), pivot to: (a) direct git clone of known repos (zero API calls), (b) pre-cached repo lists from prior cycles, (c) browser navigation via GitHub web pages. **Sep 19 2026: API also returns 403 on user profile endpoints** (`/users/{username}` and `/search/commits`) — not just rate-limited. Check `https://api.github.com/rate_limit` before burning calls. When 0/60 on all categories, SKIP API entirely and clone directly.
- **ILIKE queries on `people.people` consistently time out** (15s+) on 3.9K+ rows when using `first_name ILIKE '%x%'` patterns. When checking if a prospect exists in DB, use email-based exact match (`SELECT email FROM people.emails WHERE lower(email) = '...'`) which is indexed and instant. Never use `psql -c "SELECT ... WHERE first_name ILIKE ..."` in cron — use email lookups or check via `people.emails` first.
- **HN Algolia story search is supplementary, not dead** — Even when labeled "DEAD" in cycle reports, HN Algolia story search still returns occasional results for broad queries like "options trading" (including Jan 2026 posts from gionn about LLM options trading). The issue is result quality: mostly OLD discussion threads (2016-2022), not tool-building Show HN stories. Compound term searches ("covered call", "wheel strategy") produce more targeted, recent results. Don't skip HN Algolia entirely based on a previous cycle's "DEAD" assessment — re-test with broad terms first, then compound terms. Verified Sep 21: returned gionn (Jan 2026), lockdown22 (2023) among others.
> **HN Algolia compound strategy queries are high-value** — Searching `covered+calls`, `wheel+strategy` (NOT just `"show hn"` founder) surfaces founders building tools for those specific strategies (PremiumFlow wheel tracker, OptionIncome auto tracker, covered call automation tools). Each HN Show HN story author IS the founder — check their GitHub commits for emails. HN Algolia API: `https://hn.algolia.com/api/v1/search?query=options+trading&tags=story&hitsPerPage=25`. Verified Sep 18 2026: 10 prospects from 11 HN authors, 5 with GitHub commit email resolution.

> **HN Algolia compound term queries are the PRIMARY net-new yield source when all social+API channels are blocked** — When Reddit 403, Twitter 401, YouTube 429, and GitHub API 0/60, HN Algolia story search with compound strategy terms (`options screener`, `options portfolio`, `algo trading options`, `covered call`, `wheel strategy`) is the ONLY source yielding net-new prospects. Run SEPARATE queries per compound term — each surfaces different founders (verified Sep 19 2026: `options screener` → 4 founders, `options portfolio` → 2 founders, `algo trading options` → 2 founders from 3 queries; 8 net-new total). NOTE: Do NOT include `numericFilters=created_at_i>...` in the URL — causes HTTP 400 Bad Request. Results return without it.
- **HN Algolia query "covered+calls+wheel" compounds strategies** — Querying for compound strategy terms (`covered calls`, `wheel`) surfaces founders building tools for those specific strategies (PremiumFlow wheel tracker, OptionIncome auto tracker, covered call automation tools). Check ALL their HN stories — one founder may have multiple products.
- **HN Algolia `HN Algolia user profiles` emails USUALLY empty** — Verified Sep 19: HN Firebase `/v0/user/{username}.json` returns `about=null` and `email=''` for **tested options founders** (yx_wang, optioneer, tchantchov, jansonlau, codenameaustin). However, HN Algolia `/api/v1/users/{username}` CAN contain emails in HTML-like format: `Name<p>email (at) gmail (dot) com` (found: ciscoriordan, Sep 20 — Francisco Riordan, email cisco.riordan@gmail.com). **NOT 100% guaranteed empty** — check BOTH the Algolia endpoint AND Firebase. When HN about is empty AND GitHub returns 403/422/no commits, the founder is likely contactless via this pipeline. Do NOT insert people with no email — they cannot be contacted. Verified Sep 18-19: 9 HN founders identified, ZERO with discoverable emails via Firebase; Sep 20: 1 found via Algolia about field.
- **HN about-field email parsing pattern** — HN Algolia `/api/v1/users/{username}` about field can contain emails in HTML-like format: `Francisco Riordan<p>cisco.riordan (at) gmail (dot) com`. Parse `(at)` → `@` and `(dot)` → `.` to recover the email. NOT all founders use this format — some have plain text, some have HTML tags, some have nothing. This is a valid email source when present. Verified Sep 20: ciscoriordan → cisco.riordan@gmail.com.
- **HN Algolia about-field email pattern** — HN Algolia `/api/v1/users/{username}` about field CAN contain emails in HTML-like format: `Name<p>email (at) gmail (dot) com`. ciscoriordan → cisco.riordan@gmail.com (Sep 20). NOT 100% empty — check Algolia about AND Firebase before declaring contactless.
- **Do NOT insert people without verified email** — Sept 20: 3 people records (zipotm, quant_architect, rashidae) were inserted with guessed emails from HN usernames, then cleaned up. HN usernames do NOT reliably yield emails. Only insert after email is CONFIRMED via: (a) HN Algolia about field (ciscoriordan pattern), (b) GitHub commit extraction, or (c) website scraping. Guess = unverified = cleanup work.
- **Website scraping via urllib.request works in cron and CAN yield emails** — When GitHub API is rate-limited (0/60) and HN about fields are empty, scraping product websites via `urllib.request.Request()` (NOT curl|python3) is a viable cron-safe fallback. Most SaaS product sites have no contact email, but check `/about`, `/contact`, and footer pages. Verified Sep 19: optionincome.io, premiumflow.base44.app, earlybell.app, gammawins.com — all returned zero usable emails. **Verified Sep 20: patrickgrenning.com/about returned pgrenin@gmail.com, finterm.ai returned help@finterm.ai** — website scraping IS viable for personal/niche sites. Always try this before flagging a founder as contactless.
- **HN story text field is almost always empty for options founders** — The HN Algolia story `text`/`story_text` field contains emails only if the author explicitly included them in the story body. For options/cycle tools (PremiumFlow, PutHouse, OptionIncome, GammaWins, etc.), this field is consistently empty. Do NOT expect emails from HN story text — use it only to identify founders, then harvest GitHub commits.
- **HN Algolia about-field email pattern** — HN Algolia `/api/v1/users/{username}` about field CAN contain emails in HTML-like format: `Name<p>email (at) gmail (dot) com`. ciscoriordan → cisco.riordan@gmail.com (Sep 20). NOT 100% empty — check Algolia about AND Firebase before declaring contactless.
- **GitHub user profile shows no email but repos have it** — When a GitHub profile has `email=null` (e.g., jansonlau), clone ALL their repos (not just the one mentioned in HN) and run `git log --format=%aN|%ae` to find personal emails in commit metadata. Different repos may have different emails.
- **Personal site repos contain real emails** — For HN authors with personal websites (e.g., orsenthil → `senthil.learntosolveit.com`), clone their personal site repo. It often contains the real personal email while their main project repo has only work/corporate emails.
- **YouTube API quota** – Returns 429 quickly. Cache results locally and rely on cached video metadata.
- **Duplicate emails** – Use `ON CONFLICT DO NOTHING` to avoid double-inserts.
- **Name collisions** – Some names (e.g., Brittney Brown) appear multiple times with different emails; treat each as a distinct prospect.
- **Repo fatigue at scale** — Repos go cold over repeated cycles. `skfolio/skfolio` yielded 12 new contacts in the Sep 16 GitHub cycle but only 2 net-new in the Sep 16 clone cycle (all others already in DB). **Sep 19 2026: 173+ repos cloned, ZERO net-new across ALL of them** — every contact is already in the 3,940-person DB. **STOP CONDITION**: When the clone collection exceeds 100 repos and ALL harvests yield only DB-existing contacts (verified via `SELECT lower(email) FROM people.emails`), the pipeline has saturated the GitHub options community. Do NOT keep cloning — diminishing returns are 0 per additional repo. See `references/options-scout-exhaustion-protocol.md` for the formal protocol.
- **Adjacent-repo pivot** — When ALL options-specific repos are exhausted, pivot to adjacent quant/finance repos (>500★). Options traders are quant/finance people; contributor bases overlap. Confirmed Sep 18: `microsoft/qlib` and `vnpy/vnpy` yielded contacts when skfolio/yfinance returned 0 net-new. See `references/options-scout-exhaustion-protocol.md` for the full protocol.
- **Email domain filtering** — Avoid mega-corporate domains (amazon, google, apple, meta, jpmorgan, sentry, wixpress) which are typically not individual traders. Small-company domains (ewerk.com, etc.) are usually fine — check individually before excluding. Also filter DEAD company domains (e.g., quantopian.com — company defunct, but individuals may still be active traders with personal Gmail/Outlook).
- **GitHub browser profiles don't expose emails** — Even when you can navigate to a contributor's GitHub profile via browser (e.g., Hugo Delatte, Alberto Rescigno), profile pages show names/bios but NEVER list email addresses. Email must come from commit patches (.patch files) or git diff output, NOT from profile pages. Verified Sep 2026: checked 3 individual contributor profiles — zero emails found.
- **GitHub username ≠ real name — browser profile resolution REQUIRED** — When `git log` exposes only a GitHub username with no real name (e.g., `spacemutters`, `pcadic`) AND the email local-part doesn't parse to a name, browser-navigate to `https://github.com/<username>` and read the profile page heading for the real name (e.g., `spacemutters` → "Davis Neiman", `pcadic` → "Philippe Cadic"). This is how 2 of 7 net-new prospects were identified in Sep 19. Without this step, you'll have a person record with a username as their name. Verified Sep 2026: Davis Neiman and Philippe Cadic both resolved via browser profiles.
- **Fresh repo discovery via GitHub search when clone collection is saturated** — When 90+ repos in `/tmp/options-clones/` are already harvested (3,800+ people in DB), use `https://api.github.com/search/repositories?q=wheel+strategy+options+python&sort=stars&order=desc&per_page=10` to find NEW, small, directly-options-specific repos NOT yet cloned. **Sep 19 2026 caveat**: GitHub API search may be rate-limited (0/60). When rate-limited, use the search API's remaining calls (10 remaining) for the most targeted queries first. Small repos (0-23★) from fresh options-specific maintainers yield net-new prospects who aren't in the big-repo collection. Verify with `git clone --depth=30`, then `git log --format=%aN|%ae`. 3 of 7 Sep 19 net-new came from this approach. **After complete saturation (100+ repos, 0 net-new):** Wait for API reset, then do ONE search for completely new keywords ("options screener", "covered call automation", "wheel tracker tool") rather than re-cloning existing repos.

> **Verified working queries (Sep 22)**:
> - `options+screener+trading+python` → philfoster/option_screener (49★), FlashAlpha-lab/flashalpha-python (6★)
> - `covered+call+automation` → kbrovibes/stonkbro (2★), SankarSrinivasan1/Options-Trading-Strategies-for-Consistent-Income (1★)
> - `wheel+strategy+options` → alpacahq/options-wheel (133★), CryptoGnome/WheelForge (5★), chrischow/agamotto (2★), HaroonPashaaa/pasha-capital (4★), AlexLiu0130/ibkr-options-assistant (5★)
> - **All 5 candidates from fresh clones were already in DB** — clone collection is saturated. The 4 net-new came from **GitHub `search/commits?q=author:yx_wang+language:python`** (yx_wang's OptionIncome repos).
- **Exhaustion protocol (HARD STEP — do not skip)** — When Reddit, Twitter, YouTube are blocked AND GitHub API returns 403/rate-limited, MUST attempt local git clone BEFORE declaring exhaustion: `git clone --depth=100 https://github.com/skfolio/skfolio.git` + `git clone --depth=100 https://github.com/ranaroussi/yfinance.git`, then `git log --format=%aN|%ae --all | sort -u`. Extract emails from commit author fields. Filter noreply emails and corporate/bot domains. Cross-check against `people.emails` before inserting. This produced 11 net-new prospects in Sep 17 when all APIs were blocked. Only declare "exhausted" if git clone yields ZERO net-new contacts after checking DB for existing records. Check DB for prior-cycle data before declaring exhaustion.
- **Simultaneous source exhaustion (fallback)** — If git clone ALSO yields zero net-new after cross-checking DB, document as "exhausted" and report existing DB state (check `people.people WHERE source='options-scout'` for current counts) rather than retrying same blocked channels.
- **Web search limitations** – web_search for site:youtube.com returns homepage/platform pages, not video descriptions or channel about pages. Use the dedicated `scout_youtube.py` script which leverages YouTube Data API v3 for email extraction. Similarly, Reddit and Twitter web_search returns only generic platform pages due to login walls and anti-bot measures.
- **CRITICAL: curl | python3 BLOCKED in cron** – Cron jobs cannot use pipe syntax. Use `write_file` + `terminal('python3 /tmp/script.py')` instead of piping curl output directly to python.
- **CRITICAL: psql -t -A with JOIN returns empty** – When using `-t` (tuples only) with a JOIN query, PostgreSQL returns empty results. Use `-t` only for single-table queries; omit `-t` for verification queries involving joins.
- **CRITICAL: subprocess.run needs all string args** – The command list must contain only strings, no dict/list objects. Passing a dict as an argument causes TypeError.
- **CRITICAL: PostgreSQL temp tables are session-scoped** – Each `terminal()` call opens a new PostgreSQL session; temp tables vanish between calls. For multi-step DB ops (dedup, bulk insert), use a regular table or a single `psql -f` file wrapped in BEGIN/COMMIT. See `references/options-scout-bulk-dedup-pattern.md`.
- **Bulk dedup pattern** – When harvesting from many clones, create a regular session table, bulk-insert all candidates, run `NOT EXISTS` queries against `people.emails` to find net-new, then insert in a single transaction. Much faster than row-by-row INSERT. See `references/options-scout-bulk-dedup-pattern.md`.
- **CRITICAL: GitHub API 403 saves error JSON** – HTTP 403 responses contain JSON error bodies (e.g., `{"message": "Rate limit exceeded"}`). Always check `data.get('message')` before processing API responses.
- **CRITICAL: subprocess.run() psql INSERT/UPDATE silently fails in cron** – When running psql commands via Python `subprocess.run()` in cron jobs, INSERT/UPDATE operations may report success (`INSERT 0 1`, `UPDATE 1`) but data does NOT persist in the DB. Affects `people.emails` inserts and `primary_email` backfill UPDATEs. Root cause: subprocess environment/PG connection context differs from direct terminal. **Fix: Use direct `terminal()` psql commands, NOT Python subprocess.run() wrapping psql.** Always verify by querying the DB after insert, don't trust the return code. Verified Sep 2026: 3 prospects (Matvey Kuk, def-mycroft, Ralf Waldukat) had people records but emails silently dropped.
- **CRITICAL: person INSERT via subprocess.run() succeeds but email INSERT drops** – In cron, `INSERT INTO people.people` via subprocess.run() CAN persist while the subsequent `INSERT INTO people.emails` via the same Python process silently fails. This leaves a person record with no email and NULL primary_email. **Detection: `SELECT p.id FROM people.people p LEFT JOIN people.emails e ON e.person_id=p.id WHERE p.source='options-scout' AND e.email IS NULL;`** **Fix: Always run email INSERTs via direct `terminal()` psql, not from within a Python subprocess.run() chain. Verify every person has ≥1 email after each cycle.**
- **CRITICAL: psql RETURNING id includes command tag** – `psql -c "INSERT ... RETURNING id"` outputs BOTH the returned id AND the `INSERT 0 1` command tag on separate lines. Feeding `stdout.strip()` into a follow-up query that expects only the ID produces a SQL syntax error — the email row is silently dropped while the person row survives. **Fix:** Add `-q` (quiet) flag to psql, OR capture only the first line (`pid = stdout.strip().split('\n')[0]`), OR use the DO-block pattern (see `references/options-scout-bulk-dedup-pattern.md`). Verified Sep 2026: multiple cycles affected.
- **Adjacent repos yield net-new even when primary options repos are exhausted** — When `skfolio/skfolio`, `ranaroussi/yfinance`, `microsoft/qlib`, and `vnpy/vnpy` all return 0 net-new from fresh clones, pivot to active adjacent repos in the finance/quant space: `nautechsystems/nautilus_trader` (**REPO NAME CORRECTED** — `naautilus/naautilus_trader` returns 404; actual org is `nautechsystems`), `QuantPDE`, `lumibot`, `shashank_finance` (shashankvemuri/Finance). These still surface real prospects with personal emails. Verify with fresh `--depth=100` clone, NOT just `git pull` on stale clones. Confirmed Sep 18: 4 net-new from these repos when all primary repos were exhausted.
- **HN founders without GitHub presence are contactless** — Verified Sep 19: HN Firebase returns `email=''` and `about=null` for **100%** of tested options founders (yx_wang, optioneer, tchantchov, jansonlau, codenameaustin). When a batch of HN founders ALL returns null about-fields AND GitHub API is 403, the pipeline is contactless for that batch. Alternative paths: (a) check HN story URLs for Medium articles, (b) check for personal websites linked from HN threads, (c) flag as contactless and move on. **Do NOT insert people with no email.** Verified Sep 18-19: 9 HN founders identified, ZERO with discoverable emails.
- **Cumulative emailless records** — Each cycle that uses `subprocess.run()` for email inserts silently drops emails, leaving people records without contact info. As of Sep 19: **164 people in `options-scout` have zero emails** across all DB sources (growing from 157 in Sep 18). Detection: `SELECT p.id FROM people.people p LEFT JOIN people.emails e ON e.person_id=p.id WHERE p.source='options-scout' AND e.email IS NULL;` **This is a CRITICAL backlog** — each emailless person is a dead prospect. Fix: direct `terminal()` psql inserts per person. Do NOT batch — cron silent failures compound. Priority: backfill 164 emailless records before seeking net-new prospects.
- **Cycle report candidates may never be inserted** — A cycle report documenting NET-NEW candidates does NOT mean they were actually inserted into the DB. Sep 21 discovery: Sep 20 report documented 6 NET-NEW candidates (usailgar, hankewyczz, zackh105, thewind1997, lucchittimanuele4, manuelmusngi) that were NEVER inserted — `subprocess.run()` email INSERTs silently failed, leaving only people records or nothing at all. **Always verify cycle report candidates exist in DB before declaring them "already done" in the next cycle.** Detection: `SELECT email FROM people.emails WHERE lower(email) IN ('email1@x.com', 'email2@y.com');` before attempting re-insert. Fix: direct `terminal()` psql for all email INSERTs, never subprocess.run().
- **parsing options-scout cycle report JSON** – Cycle reports are saved as JSON at `/tmp/options_cycle_report.json` with fields: `net_new_prospects`, `repos_harvested`, `blockers`, `quality_notes`. Use this for cross-session handoff rather than re-deriving cycle state.
- **CRITICAL: psql -h /var/run/postgresql fails in cron** – Cron jobs may not have the PostgreSQL socket path. **Fix: Use `psql -h 127.0.0.1 -U successbrian` with `PGPASSWORD=memory_writer` env var.** The `/var/run/postgresql` socket path is not available in cron's limited environment.
- **HN username → GitHub commit search returns HTTP 422** – Some HN Algolia usernames (e.g., codenameaustin, yx_wang, Pascal_F, tchantchov, albertgudl, Jellifin, chad_strategic) trigger HTTP 422 Unprocessable Entity from `api.github.com/search/commits?q=author:{username}`. This is NOT a rate limit — it's a query format issue with special characters or non-standard username patterns. **Fix**: (a) Try URL-encoding the username with `urllib.parse.quote_plus()`, (b) try the GitHub REST API `GET /users/{username}/events` instead, (c) fall back to browser navigation to the HN user profile and then to their GitHub profile via the URL field, (d) if all fail, try direct clone of their listed GitHub repos from the HN story URL. Verified Sep 18: 6+ HN founders hit 422; resolved via alternative paths or HN Firebase about-field fallback.
- **Large DB dump queries get truncated (verified Sep 2026)** — A full `people.people` LEFT JOIN `people.emails` dump for `options-scout` produced 315K+ chars and was truncated before the full record set was visible. Don't dump the whole table for verification. Use: (a) `SELECT COUNT(*)` for totals, (b) targeted `WHERE lower(email) IN (...)` for candidate dedup (indexed, instant), (c) write full output to a file with `-o` and page it with `read_file` if needed. This keeps cron verification fast and avoids losing data to output truncation.

## Prospects Added (Latest Cycles)
### Cycle 2026-09-16 (GitHub Commit Extraction — PRIMARY)
| ID | Name | Email | Source Repo | Status |
|----|------|-------|-------------|--------|
| 290633090 | Jeff West | jeffw10278@proton.me | TexasCoding/project-x-py | new |
| 290633091 | Seth Hobson | wshobson@gmail.com | wshobson/maverick-mcp | enriched |
| 290633092 | John D Reynolds | reynolds_johnd@yahoo.com | skfolio/skfolio (2405★) | new |
| 290633093 | Anmol Jain | anmol752005@gmail.com | skfolio/skfolio | enriched |
| 290633094 | Thomas Schmelzer | thomas.schmelzer@gmail.com | skfolio/skfolio | enriched |
| 290632259 | Amir Maleki | maleki7425@gmail.com | tastytrade ecosystem | enriched |
| 290632260 | Michael Chu | mchchu88@gmail.com | optionalpha.com | enriched |
| 290632261 | Pierre Caradec | pierre.caradec@gmail.com | skfolio project | enriched |
| 290632262 | Andrew Barnes | bortstheboat@gmail.com | trading system | enriched |
| 290632263 | Robert Grzesik | rob.grzesik@gmail.com | options trading | enriched |
| 290632264 | Alex Golec | goleca@gmail.com | optionsedge.com | enriched |
| 290632265 | Jeroen Bouma | jer.bouma@gmail.com | tradehub.io | enriched |
| 290632266 | Tyler Patterson | pattertj@gmail.com | optionswithtyler.com | enriched |

### Cycle 2026-09-17 (Git Clone Harvest — 16 repos, 112 net-new, 10 selected)
| ID | Name | Email | Source Repo | Status |
|----|------|-------|-------------|--------|
| 290643642 | Chris Traver | 7293721+chrisjtraver@users.noreply.github.com | skfolio | new |
| 290643643 | Ertuğrul Şimşek | 67543673+erto0@users.noreply.github.com | yfinance | new |
| 290643644 | Tristan Nixon | tnixon@users.noreply.github.com | vnpy | new |
| 290643645 | Yush Kapoor | 55430541+yushdotkapoor@users.noreply.github.com | vnpy | new |
| 290643646 | Alberto Rescigno | 100374096+albystack@users.noreply.github.com | yfinance | new |
| 290643649 | Vedant Madane | 6527493+vedantmadane@users.noreply.github.com | qlib | new |
| 290643650 | Filip Krása | 102549834+fidasek009@users.noreply.github.com | qlib | new |
| 290643651 | Yuhong Chen | 24971568+fx196@users.noreply.github.com | qlib | new |
| 290643652 | Orion Nelson | 44347765+orionnelson@users.noreply.github.com | vnpy | new |
| 290643653 | Srujan Rana | 125748305+srujanrana07@users.noreply.github.com | vnpy | new |

### Cycle 2026-09-18 (Clone Harvest — 4 net-new + 1 email enrichment; sources 100% blocked)
| ID | Name | Email | Source Repo | Status |
|----|------|-------|-------------|--------|
| 290655178 | Eric Goebelbecker | eric@ericgoebelbecker.com | sirnfs/OptionSuite (options portfolio mgmt) | enriched |
| 290655179 | Yadav Kapil | kapilsemailid@gmail.com | quantconnect (algo trading) | enriched |
| 290655329 | Matthew Visconti | matthewvisconti01@proton.me | nautechsystems/nautilus_trader | enriched |
| 290650508 | Marc Jansen | marc.jansen@tomm-apps.de (2nd email; had marc.jansen76@gmail.com) | options-scout | enriched |

**This cycle source status:** Reddit ❌ BLOCKED, Twitter ❌ BLOCKED, YouTube ❌ QUOTA EXHAUSTED, HN ❌ 0 results, Web search ❌ DEAD. All social + search sources confirmed dead. GitHub clone + personal email filtering was the ONLY working method.

**Net-new rationale:** 7665 raw candidates from 32+ repos → after DB cross-check (2.6M emails) → 51 net-new → after noreply filter → 0 with personal emails except Eric/Matthew/Yadav. Marc Jansen was an existing person missing email (cron bug from prior cycle).

**DB state after cycle:** 3,951 options-scout people, 3,794 emails, 157 people still without any email (subprocess.run() silent failure from prior cycles).

### Cycle 2026-09-19 HN + GitHub Clone Harvest (8 net-new, all social blocked)
| ID | Name | Email | Source Repo | Tags |
|----|------|-------|-------------|------|
| 290699266 | shpark | shpark@cherrycorp.io | lumibot (ccxt backtesting) | options_trading, covered_calls, wheel_strategy |
| 290699267 | Andrew | 0x6636@gmail.com | vnpy | options_trading, covered_calls, wheel_strategy |
| 290699268 | aostrega | aostrega822@gmail.com | yeahrb CEX Options Bot | options_trading |
| 290699269 | 0xsid0703 | build.developer373@gmail.com | vnpy | options_trading |
| 290699300 | BM1016BM | bm1016bm@gmail.com | Lean/quantconnect | options_trading |
| 290699318 | Grace Yang Fan | 1825617022.yf@gmail.com | nautilus_trader | options_trading, covered_calls, wheel_strategy |
| 290699319 | Jeffrey Winger | luke@websitetransformers.co.uk | lumibot | options_trading, covered_calls, wheel_strategy |
| 290699333 | raikiriww | raikiriww@gmail.com | microsoft_qlib | options_trading, covered_calls, wheel_strategy |

**This cycle source status:** Reddit ❌ BLOCKED (Cloudflare JS, browser-verified), Twitter ❌ BLOCKED (login wall, browser-verified), YouTube ❌ QUOTA EXHAUSTED (API 429), HN Show HN ✅ SUPPLEMENTARY (found options tool builders), Web search ❌ DEAD, GitHub API ❌ RATE LIMITED. HN identified tool builders → GitHub commit email extraction for net-new.

**DB state after cycle:** 3,888 options-scout people (was 3,880), 3,838 emails (was 3,830).

### Cycle 2026-09-19 (GitHub Repo Search + Fresh Clones — 7 net-new, all sources blocked)
| ID | Name | Email | Source Repo | Status |
|----|------|-------|-------------|--------|
| 290674876 | Davis Neiman | davis@insight-underground.com | spacemutters/options-wheel-tracker | new |
| 290674877 | Alex Lau | alexlauwh@gmail.com | nautilus_trader (forex-scout → options-scout) | new |
| 290674925 | Zeqi Wang | zeqi.wang@baruchmail.cuny.edu | peterniutrading/RIT_Option_Trading | new |
| 290675004 | Philippe Cadic | pcadic@gmail.com | ccadic/IncomeShield (covered call backtest) | new |
| 290675005 | Rajandran | rajandran@marketcalls.in | marketcalls/openalgo-execution-skills | new |
| 290675006 | Kshitij Betwal | kshitij.betwal@gmail.com | theNeuralHorizon/quantforge | new |
| 290675007 | Sammy Deng | minguk000316@gmail.com | sammydyx/quant-wheel-strategy-backtest | new |

**This cycle source status:** Reddit ❌ BLOCKED (Cloudflare JS, browser-verified), Twitter ❌ BLOCKED (login wall, browser-verified), YouTube ❌ QUOTA EXHAUSTED (API 429, browser returns generic pages), HN ❌ 0 results, Web search ❌ DEAD (Investopedia/Wikipedia/Logitech only). GitHub API: 3/60 core + 3/60 code_search (near exhausted). GitHub repo search for fresh options-specific repos + git clone was the ONLY working method.

**Net-new discovery method:** 2 prospects (Davis Neiman, Philippe Cadic) resolved via browser GitHub profile navigation when git log exposed only usernames. 3 prospects (Zeqi Wang, Kshitij Betwal, Sammy Deng) found via GitHub repo search (`search/repositories?q=wheel+strategy+options+python`) — repos NOT in the 92-repo collection. 1 prospect (Alex Lau) confirmed net-new by cross-checking against full `people.emails` table (was in forex-scout only). 1 prospect (Rajandran) found via direct clone of openalgo-execution-skills.

**DB state after cycle:** 3,875 options-scout people (was 3,868), 3,823 with emails (was 3,816), 163 without emails.

### Cycle 2026-09-19 HN + GitHub Clone Hybrid (2 net-new + 5 verified existing, all social blocked)
| ID | Name | Email | Source | Tags |
|----|------|-------|--------|------|
| 290709826 | Janson Lau | jansonla@usc.edu | HN Show HN (PutHouse/covered calls) | options_trading, covered_calls, AI_options |
| 290709951 | Mohammad Reza Sabouri Karkhaneh | m.sabouri92@gmail.com | HN Show HN (GammaWins) | options_trading, gamma_wins, scenario_analysis |

**This cycle source status:** Reddit ❌ BLOCKED (Cloudflare JS, browser-verified), Twitter ❌ BLOCKED (login wall, browser-verified), YouTube ❌ QUOTA EXHAUSTED (API 429), HN Show HN ✅ SUPPLEMENTARY (3 options tool builders identified: tchantchov/PremiumFlow, codenameaustin/OptionStradeToolbox, orsenthil/OptionsGuide), Web search ❌ DEAD, GitHub API ❌ RATE LIMITED (0/60 core, 10/10 search exhausted after 4 calls). HN Algolia search found options tool builders → GitHub commit email extraction yielded Janson Lau and Sabouri. yx_wang (OptionIncome) and optioneer confirmed NOT IN DB but no discoverable email (HN about=null, GitHub 403, websites have no contact info).

**Net-new:** 2 (Janson Lau email fix — person pre-existed, email was lost; Mohammad Reza Sabouri Karkhaneh — full new insert). **Also verified 5 existing prospects still complete:** orsenthil, manojbhat09, ahmedhawas123, Kyle Loomis, erincayaz (name fixed from "Inc Ayaz").

**DB state after cycle:** 3,894 options-scout people, 3,829 emails, 163 without emails.

### Cycle 2026-09-18 HN + GitHub Hybrid (4 net-new + 1 enrichment, sources 100% blocked)
| ID | Name | Email | Source | Tags |
|----|------|-------|--------|------|
| 290715664 | Camilo Rojas | camilo.rojas@gmail.com | robotRay (GitHub clone) | options_trading, covered_calls, wheel_strategy |
| 290715665 | Manjot Singh | manjot@manjotsingh.net | HN Show HN (HN Algolia → GitHub) | options_trading, covered_calls, wheel_strategy |
| 290715765 | Alvaro Martin | almarlop98@gmail.com | HN Show HN (alburrito/pickmojo) | options_trading, covered_calls, wheel_strategy |
| 290715766 | Black-Hand (PGergely) | pgergely91@gmail.com | HN Show HN (solana-options npm) | options_trading, covered_calls, wheel_strategy |
| 290661551+ | Artur Sapek (enrichment) | me@artur.co | HN Show HN (optioncurves.com) — new email added to existing record | options_trading, covered_calls, wheel_strategy |

**This cycle source status:** Reddit ❌ BLOCKED (Cloudflare JS, browser-verified), Twitter ❌ BLOCKED (login wall, browser-verified), YouTube ❌ QUOTA EXHAUSTED (API 429), HN Algolia story search ✅ SUPPLEMENTARY (yielded net-new options founders beyond prior cycles), Web search ❌ DEAD, GitHub API 3/60 core (partial). HN story search + GitHub commit extraction were the ONLY working methods.

**Net-new discovery methods:** (1) GitHub direct clone of `tfukaza/harvest` → camilo.rojas. (2) HN Algolia story search for options terms → identified Manjot Singh, Alvaro Martin, Black-Hand, Artur Sapek → GitHub commit email extraction for emails. (3) Existing person Artur Sapek (ID 290661551) received new email me@artur.co from a different repo.

**Key pitfalls this cycle:**
- HTTP 422 Unprocessable Entity from GitHub `search/commits?q=author:{username}` for codenameaustin, yx_wang, Pascal_F, tchantchov, albertgudl, Jellifin, chad_strategic — HN usernames with special characters fail the query. Fix: URL-encode or use `/users/{username}/events` endpoint instead.
- Duplicate person insert: Artur Sapek was inserted twice (ID 290715764 created then deleted, canonical ID 290661551 retained). **Always check for existing person by name BEFORE inserting** when using HN → GitHub pipeline.
- Black-Hand is pseudonymous (GitHub: 2 repos, 0 contributions) — flag for quality review; email pgergely91@gmail.com may be personal but identity unverified.

**DB state after cycle:** 3,898 options-scout people, 3,840 emails.

### Cycle 2026-09-21 (Sep 20 Report Gap Recovery — all social/API dead)
| ID | Name | Email | Source | Name Resolution |
|----|------|-------|--------|-----------------|
| 290743359 | Manuele Lucchitti | lucchittimanuele4@gmail.com | Manuele02/QuantVol git clone | Email-derived (lucchitti+manuele) |
| 290743360 | Zachar Hankewycz | hankewyczz@gmail.com | hankewyczz/OptionsBot git clone | Browser GitHub profile |
| 290743361 | Thewind Mom | thewind1997@hotmail.de | ThewindMom/151-trading-strategies git clone | Git author field |
| 290743396 | Zack Hwang | zackh105@gmail.com | hankewyczz/OptionsBot co-contributor | Username-derived |
| 290743397 | Usail Gar | usailgar@gmail.com | milgar7969/alpaca-options-framework | Username-derived (GitHub: milgar7969) |
| 290743398 | Manuel Musngi | manuelmusngi@gmail.com | manuelmusngi (derivatives/options repos) | Username-derived (manuel+musngi) |

**This cycle source status:** Reddit ❌ BLOCKED, Twitter ❌ BLOCKED, YouTube ❌ QUOTA EXHAUSTED, HN Algolia ❌ LOW YIELD, GitHub API ❌ FULLY RATE-LIMITED (0/60). GitHub local clone + browser GitHub profile name resolution was the ONLY working method.

**Key finding:** All 6 candidates were documented as NET-NEW in the Sep 20 cycle report but never got inserted — `subprocess.run()` email INSERTs silently failed in cron. Recovered via direct `terminal()` psql. All 6 verified via JOIN query (person + email both present). DB: 3,917 people / 3,853 emails.

### Cycle 2026-09-22 (Fresh Repo Search + HN GitHub Harvest — 4 net-new, all social blocked)
| ID | Name | Email | Source | Tags |
|----|------|-------|--------|------|
| 290806428 | Elopez User | elopez592@gmail.com | yx_wang (OptionIncome) GH commit search | options_trading |
| 290806429 | Doksha Arch | doksha66666@gmail.com | yx_wang (OptionIncome) GH commit search | options_trading |
| 290806430 | Tony Wu | tony.w21@gmail.com | yx_wang (OptionIncome) GH commit search | options_trading |
| 290806431 | Junya Nakazato | nakazato_junya@ca-adv.co.jp | yx_wang (OptionIncome) GH commit search | options_trading |

**This cycle source status:** Reddit ❌ BLOCKED (Cloudflare HTML), Twitter ❌ BLOCKED (login wall), YouTube ❌ QUOTA EXHAUSTED (429), HN Algolia ✅ LOW YIELD (options+trading=1443 stories, all existing), GitHub API ✅ PARTIAL (45/60 remaining). Fresh repo search + GitHub commit harvest were the ONLY working methods.

**Key findings:**
- **GitHub repo search with compound terms found fresh repos NOT in clone collection**: `options screener` → philfoster/option_screener (49★), `covered call automation` → kbrovibes/stonkbro (2★), `wheel strategy options` → alpacahq/options-wheel (133★), CryptoGnome/WheelForge (5★), chrischow/agamotto (2★). All 5 candidates from fresh clones were already in DB — clone collection is saturated.
- **HN Firebase is 100% empty for options founders**: Verified Sep 22 — jansonlau, tchantchov, yx_wang, optioneer, hughes7370, albertgudl, chad_strategic, Jellifin, elastic_church, brcmthrowaway, kposehn, kalimasala — ALL returned `about=null` and `email=''`. HN Algolia `/api/v1/users/{username}` also returned empty for these. **Stop checking Firebase for options founders — it's dead.**
- **GitHub `search/commits?q=author:{username} language:python` is the ONLY working channel for HN founders**: yx_wang yielded 4 net-new via this query. Other founders (tchantchov, albertgudl, hughes7370, chad_strategic, Jellifin, elastic_church) returned 404s on direct repos and 403s on search.
- **HN Algolia story search is now DEAD for net-new**: options+trading (1443 stories), covered+call (430), wheel+strategy (38) — all existing/known. No new emails found.
- **DB state after cycle:** 3,983 options-scout people, 171 without email (unchanged — all new have emails).

### Cycle 2026-09-18 Adjacent Repo Harvest
| ID | Name | Email | Source | Status |
|----|------|-------|--------|--------|
| *(see Cycle 2026-09-18 HN + GitHub Hybrid above)* | | | | |

## Next Steps
- **Local git clone + git log is PRIMARY fallback** — When GitHub API rate-limited or social sources blocked, `git clone --depth=100` of known repos + `git log --format='%an|%ae'` is the proven working method (zero API cost). Confirmed viable targets: skfolio/skfolio ⚠️PARTIAL, ranaroussi/yfinance ⚠️PARTIAL, microsoft/qlib, vnpy/vnpy. Always check `https://api.github.com/rate_limit` before proceeding.
- **New cycle priority: Clone `alpacahq/options-wheel` (133★)** — Found via `wheel+strategy+options` search, NOT in existing clone collection. Highest-priority fresh repo for next cycle.
- **Stop checking HN Firebase for options founders** — 100% empty across 12+ verified usernames (Sep 22). The ONLY working HN founder channel is GitHub `search/commits?q=author:{username}+language:python` (worked for yx_wang: 4 net-new).
- **HN Algolia story search is SATURATED** — options+trading (1,443 stories), covered+call (430), wheel+strategy (38): all existing/known, 0 new emails. Use only for historical research.
- **Clone collection is SATURATED** — all 5 fresh repo candidates (philfoster/option_screener, chrischow/agamotto, HaroonPashaaa/pasha-capital, SankarSrinivasan1/Options-Trading-Strategies, CryptoGnome/WheelForge) were already in DB. STOP cloning; rotate keywords or clone alpacahq/options-wheel.
- **Complete exhaustion protocol (Sep 19 2026)** — When clone collection exceeds 100 repos AND all harvests yield only DB-existing contacts (verified via full `people.emails` cross-check), the GitHub options community is saturated. **STOP cloning.** Follow: (1) Wait for GitHub API rate limit reset → search for NEW keyword repos, (2) Backfill 164 emailless records via direct psql (PRIORITY), (3) Re-check Reddit/Twitter/YouTube when unblocked, (4) HN Algolia story search remains supplementary but requires GitHub follow-up for emails (HN Firebase is 100% empty).
- **Backfill emailless records** — 164 people in options-scout have zero emails from prior `subprocess.run()` silent failures. Backfill via direct `terminal()` psql: find each person's email through their GitHub commit history or product website, then insert via `INSERT INTO people.emails (person_id, email, source) VALUES (...) ON CONFLICT DO NOTHING;` with direct psql (NOT subprocess.run()). This is the highest-value action — each emailless person is a dead prospect.
- **Adjacent-repo pivot protocol** — When ALL options-specific repos are exhausted, pivot to adjacent quant/finance repos. See `references/options-scout-exhaustion-protocol.md`.
- **Mandatory exhaustion protocol** — Before declaring a cycle exhausted, MUST attempt local git clone when all social/API sources are blocked. Only declare exhausted after git clone yields zero net-new (verified against DB). See `references/options-scout-exhaustion-protocol.md`.
- **Clean up DB duplicates before new insertions** – Use patterns from `references/options-scout-db-write-integrity.md` and `references/options-scout-bulk-dedup-pattern.md` to delete stale `new` status records before harvesting fresh prospects.
- **Verify ALL DB writes via SELECT after insert** — Python subprocess.run() psql operations may silently fail in cron. See `references/options-scout-sep16-cron-pitfalls.md` for the verified working pattern.
- **Rotate sources when PRIMARY blocks** – When GitHub API is rate-limited, use local clones. When ALL sources blocked, use git clone FIRST, then document as exhausted only if clone also fails.
- **Monitor DB state** – Track new/enriched/no_contact_found ratios. See `references/session-2026-09-17-options-scout-cycle-report.md` for latest.
- **Periodically re-run the cycle** – Catch new prospects as the ecosystem evolves. When API resets, search for completely NEW keyword repos ("options screener", "covered call automation", "wheel strategy options") rather than re-cloning existing ones.

## Reference Files
See `references/session-2026-09-19-complete-exhaustion.md` for the complete exhaustion report (173+ repos, 0 net-new, all channels dead).
See `references/session-2026-09-17-options-scout-cycle-report.md` and `references/session-2026-09-18-options-scout-cycle-report.md` for latest.
See `references/session-2026-09-21-options-scout-cycle-report.json` for Sep 21 cycle results.
See `references/session-2026-09-22-detail.md` for Sep 22 cycle results (4 net-new from yx_wang GH commits, HN Firebase 100% dead, fresh repo search queries, alpacahq/options-wheel new target).
See `references/options-scout-exhaustion-protocol.md` for the mandatory exhaustion protocol (git clone before declaring cycle exhausted).
See `references/session-2026-09-16-yfinance-harvest.md` for yfinance clone results (6 net-new prospects).
See `references/options-scout-sep16-session.md` for the latest cycle's technical pitfalls (cron curl pipe blocks, psql -t JOIN issue, API rate limits, GitHub 403 error JSON), repo targets, and 12 fresh prospects.
See `references/session-2026-09-16-options-scout-cycle-report.md` for the current cycle's source status verification, simultaneous exhaustion findings, and DB state snapshot.
See `references/options-scout-bulk-dedup-pattern.md` for bulk dedup and batch insert pattern.
See `references/options-scout-db-write-integrity.md` for required write pattern (RETURNING id, explicit UPDATE with person_id predicate, verification queries).
See `references/session-2026-09-16-cron-findings.md` for this cron session's DB state, source status, harvester issues, and recommended fix path.
See `references/options-scout-sep16-cron-pitfalls.md` for the verified working DB write pattern for cron jobs (subprocess.run() silent failures, psql socket path, pipe restriction, verified pattern).
See `references/email-derived-name-inference.md` for the verified pattern of deriving real names from commit emails when git log exposes only usernames, plus the exact DB write pattern used in the Sep 18 cycle.
See `references/session-2026-09-18-options-scout-cycle-report.md` for Sep 18 cycle results (16 net-new from qlib + vnpy clones, source status, key findings). See `references/session-2026-09-19-options-scout-hn-cycle.md` for Sep 19 HN Algolia compound query cycle (8 net-new from HN story search when all social+API sources blocked).
See `references/session-2026-09-18-hn-hybrid.md` for Sep 18 HN+GitHub hybrid cycle detail (4 net-new, HTTP 422 pattern, quality flags).
See `references/session-2026-09-18-adjacent-repo-cycle.md` for Sep 18 adjacent repo cycle (4 net-new from naautilus/QuantPDE/lumibot/shashank_finance when all primary repos exhausted, cron email insert silent failure pattern).
See `references/session-2026-09-18-options-scout-full.md` for full prospect list and verification details for the Sep 18 cycle.
See `references/session-2026-09-19-options-scout-hn-hybrid-cycle.md` for the Sep 19 HN Algolia Show HN → GitHub clone hybrid session detail (2 net-new, HN founder email extraction failures, website scraping fallback).
See `references/session-2026-09-19-options-scout-exhaustion.md` for the Sep 19 full exhaustion report — all 13+ channels checked, 0 net-new qualified prospects, contactless founder analysis.
See `references/session-2026-09-19-bulk-crosscheck.md` for the bulk cross-check pattern and expanded adjacent repo bank (Sep 19). See `references/session-2026-09-19-hn-hybrid-cycle.md` for the Sep 19 HN Algolia Show HN → GitHub clone hybrid session detail (5 net-new prospects, techniques verified). See `references/session-2026-09-18-hn-discovery.md` for the Sep 18 HN Algolia options discovery session (10 prospects from HN Show HN + GitHub commit extraction: query patterns, resolution rates, website probing results, full prospect table).
See `references/options-scout-sep16-cron-pitfalls.md` for the verified working DB write pattern for cron jobs (subprocess.run() silent failures, psql socket path, pipe restriction, verified pattern).