---
name: business-credit-scout
description: "Business credit leads via HN API, GitHub cross-ref, and direct repo cloning (when API rate-limited)."
version: 1.3.4
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Business Credit Scout — HN API Lead Discovery

> **Sep 20 Metrics:** HN Algolia comment-phrase: FULLY SATURATED (0/19 query sets, 9,800+ DB hits). HN about-field: DEAD (garbage names, 0/40 Sep 19). HN Show HN → GitHub commit email extraction: 90%+ DB overlap (all HN sources exhausted as of Sep 20). GitHub repo cloning: PRIMARY SOURCE — fresh SMB repos yield 25-40% net-new (fluent_fluent Sep 20: 8 net-new from 11 emails; frappe_erpnext Sep 20: 4 net-new). HN pool: 99%+ in DB. GitHub commit email API: 10 req/min, 60 req/hr unauth (53/60 remaining at Sep 20 start). **Pitfall:** After 2 HN→GitHub 0-hit cycles, pivot to SMB repo cloning immediately. See `references/sep19-bc-scout-session.md`. See `references/sep20-2026-cycle.md` for latest cycle.

> **Note (Aug 29 - Sep 4, 2026):** HN `numericFilters` works for 1-year window. **Sep 4:** Shifted to fresh SMB repo mining after HN/GitHub saturation. See references/sep4-2026-fresh-smb-mining.md.SELECT 1 FROM people.emails WHERE lower(email)=...`
— never a pre-loaded set. See `references/sep3-phrase-calibration.md`.

> **GitHub cache harvest pivot (Aug 29):** When HN comment-phrase search saturates (yield declining 7→4 in 2hrs), switch to
> declining 7→4 in 2hrs), switch to `credit_scout_followup_harvest.py [MAX]` — reuses cached
> git clones in `/tmp/bizcredit_repos*` at zero cost. One run → 10 clean grade-3 founders.
> See `references/pivot-github-cache-harvest-aug29.md`.

> **Note (Sep 8, 2026):** HN Algolia saturation findings captured in `references/saturn-2026-09-08-hn-saturation.md` — this session (2026-09-08) tested 30+ phrase variations with 1 insert (Franco Zanolin <franco@traction.la>). Confirmed HN Algolia fully saturated; pivot to fresh SMB repo mining via clone scripts is the active path forward.
> **Note (Sep 5, 2026):** Clone scripts 22-30 for fresh SMB verticals; discover scripts for repo discovery. See references/sep5-2026-newer-clones.md.

## References

> **Full per-cycle/per-bank index moved to `references/bank-index.md`** (SKILL.md
> exceeded limit; split Aug 24 cron #3). Key references:
> - **`references/sep17-2026-session.md`** — Sep 17 2026 session: GitHub API 422 fix
>   (trailing query term `sort:committer-date` required), working HN queries,
>   quality gate criteria, cron-safe Python execution pattern, session results.
> - `references/sep7-2026-method-effectiveness.md` — Method effectiveness ranking (this session): GitHub commit search **6/6** (only fresh source), Show HN 0/0, HN API 0/0, fresh repo 0/0, cache harvest 0/83 (exhausted — all candidates already in DB).
> - `references/sep7-2026-cron-session.md` — Cron session: 6 prospects inserted via prospector, 4 duplicates skipped, 2 invalid discarded.
> **Execution strategy & cache optimization**: See `references/execution-strategy.md` for recommended workflow and cache directory best practices.

> - `references/filtering-improvements-aug27.md` — **Corporate/role email filtering, name validation fixes, GitHub author dedup** (from Aug 27 harvest: 36 raw → ~10 clean after filtering)
>
> - `references/query-patterns-aug11.md` — Query patterns & stats
> - `references/cycle-aug29-freshrun.md` — Fresh-run results (10:14 Aug 29): 7 prospects inserted via `hn_comment_scouter_v3.py`; comment-phrase saturation confirmed (15 phrases + 7 Show HN → 7 candidates; GitHub budget 45 → 0 clean fallback); reusable post-insert verification SQL included.
> - `references/cycle-aug29-cron2.md` — Second run (12:14 Aug 29): 4 prospects inserted; **comment-phrase yield declining 7→4 in 2hrs**; Show HN+GitHub fallback 1/45 clean; **pivot recommendation: GitHub repo-mining banks** (`credit_scout_github_bank*.py`) — highest-fit SMB verticals, 10 Grade-3 inserts from 9 repos per `cycle-aug28-2026.md`.
> - `references/saturation-pivot-guidance-aug29.md` — **Saturation evidence, pivot decision matrix, verification pattern** (condensed from both Aug 29 runs).
> - `references/email-phrase-search-aug12.md` — Top pattern: email offer phrases
> - `references/database-timeout-workaround-aug29.md` — **Workaround for PSQL timeout when pre-loading...uery patterns & stats
> - `references/cycle-aug29-freshrun.md` — Fresh-run results (10:14 Aug 29): 7 prospects inserted via `hn_comment_scouter_v3.py`; comment-phrase saturation confirmed (15 phrases + 7 Show HN → 7 candidates; GitHub budget 45 → 0 clean fallback); reusable post-insert verification SQL included.
- `references/email-phrase-search-aug12.md` — Top pattern: email offer phrases
- `references/github-repo-mining-sep2026.md` — GitHub repo mining workflow, prospects found, and quality guards confirmed (Sep 2026 business-credit session)
- `references/database-timeout-workaround-aug29.md` — **Workaround for PSQL timeout when pre-loading existing emails** (Aug 29 session: skipped pre-load, relied on ON CONFLICT DO NOTHING)
> - `scripts/hn_comment_scouter_v3.py` — **Verified working (Aug 29, 2026 — 12 prospects inserted).**
>   Dual-window numericFilters (1-year API / 90-day client), fixed GitHub 422, `founder email`
>   phrase expansion, relaxed business-keywords filter.
> - `references/aug29-hn-api-learnings.md` — **HN API numericFilters troubleshooting and client-side filtering approach** (learnings from Aug 29 session: avoiding 400 errors, reliable prospect insertion)
> - `references/email-extraction-and-verification-aug27.md` — **fixes the obfuscated-email regex** (bare "at"/"dot" matches inside words → `document@ion.series` garbage) + psql boolean `=ANY(tags)` cast gotcha + status auto-transition + name-resolution fallbacks + broader post-saturation phrase set
> - `references/repo-discovery-and-verification.md` — how to assemble a fresh BANK (dead/wrong owner names + keyword-ambiguity hijack; read before hand-curating a new bank)
> - `references/cycle-aug25-bank44.md` — most recent bank run (bank #44, ids 267538923–267539931; MSP/IT-service/self-host infra — zabbix/passbolt/icinga/coolify/meshcentral/etc.)
> - `references/cycle-aug27-bank50.md` — bank #50 mass follow-up (12 grade-3 leads, 161 cached clones, zero-cost)
> - `references/cycle-aug27-bank51.md` — bank #51 follow-up round 2 (7 grade-3 leads; +folder alias + `.bot.com` + `.lan` + single-letter-surname pitfalls)
> - `scripts/list_mined_repos.py` — ground-truth repo dedup (run before finalizing any new bank)

---

## Philosophy

Three working sources: **HN Algolia API**, **Dev.to API**, and **GitHub repo mining** (`git clone --filter=blob:none --no-checkout` + `git log --all --format='%an <%ae>'` against business-finance repos). GitHub API for name verification (rate-limited: 60/hr unauthenticated). Reddit, Twitter, LinkedIn, Google, ProductHunt, HN profile pages — all blocked. HN/Dev.to yield near-zero (~0.2%) after months of DB saturation; **GitHub repo mining remains the primary source** for fresh business credit prospects.

### Effective GitHub Search Patterns (Updated Aug 2026)
Based on session learnings, these search patterns yield high-quality business credit prospects with verifiable contact information:

1. **Commit-based searches** (highest yield for real emails):
   - `"building business credit"`
   - `"business credit score"`
   - `"company credit"`
   - `"corporate credit card"`
   - `"duns number business"`
   - `"EIN business credit"`
   - `"vendor tradeline setup"`
   - `"credit builder service"`
   - `"funding round"` or `"just raised funding"`
   - `"small business loan"`

2. **Code/searches** for technical implementations:
   - `"business credit score"`
   - `"duns number"`
   - `"credit monitoring"`
   - `"vendor tradeline"`

3. **Repository searches** for business-focused projects:
   - `"business credit building"`
   - `"small business finance"`
   - `"entrepreneur finance"`
   - `"startup funding"`

### HN API Tactics
While HN Algolia search for posts yields low direct email returns, **HN user profiles** often contain contact information:
- Search for Ask HN posts about: business credit, startup funding, small business loans
- Extract emails from user "about" fields (often obfuscated as `[at] [dot]`, ` AT ` ` DOT `, or `(at) (dot)`)
- Focus on users with business indicators in their profile: founder, CEO, owner, entrepreneur, startup, company

### Rate Limiting & Best Practices
- **GitHub API**: 7s sleep (10 req/min). Max 30 HN users/foreground run; background for larger
- **HN Algolia**: Generally allows more frequent requests, but still respectful pacing advised
- **Email verification**: Always verify emails contain a domain and are not noreply/GitHub-generated
- **Post-processing**: Deobfuscate common HN email patterns before storage

## Verification Workflow
1. Search GitHub commits/repos/code with target terms
2. Extract author emails from results (filter out noreply/*@users.noreply.github.com*)
3. For GitHub authors, fetch profile to get name, company, location, bio
4. For HN users, fetch profile and deobfuscate email from "about" field
5. Insert into people.people with source='credit-scout', tags=['business_credit'], status='new'
6. Verify insert with SELECT query before proceeding to email insertion

**Post-insert verification must JOIN `people.emails`** — never assert on `status='new'` because the concurrent enrichment pipeline flips status to `enriched` within seconds. Use `JOIN people.emails ON e.person_id=p.id WHERE p.source='credit-scout' AND p.tags @> ARRAY['business_credit']` instead.

**Full-history clone is the default (Aug 20 bank #17).** Use `git clone --quiet --filter=blob:none --no-checkout <url>` — NO `--depth` cap — then `git -C <dir> log --all --format='%an <%ae>' | sort -u`. This fetches the complete committer history (blobs never downloaded) and surfaces the long-tail committer base that depth-capped runs missed. Proof: bank #17's full-history run produced 2184 unique emails and **1137 net inserts** (previous record: bank #16's `--depth 300` run at 571). The old `--depth 40`/`--depth 300` guidance is superseded for established community repos — reserve `--depth` only as a fallback if a server rejects partial clone (`--filter=blob:none`). Cost is modest (OCA/l10n-brazil = 87K author lines still clones in ~60s).

**Discovering fresh repos for a new bank (Aug 19 bank #15):** Instead of hand-curating repo names from memory, use the GitHub `search/repositories` API (`https://api.github.com/search/repositories?q=<niche keyword>&sort=stars&order=desc&per_page=8`) to surface real repos in a fresh niche, then pick mid-size established ones. Caveats: unauthenticated search is ~10 req/min (hit HTTP 403 after ~16 rapid queries — space calls ~2s apart) and niche keyword results are dominated by college-final-year projects; filter to repos with meaningful star counts AND a real community (judge by stars + description, not presence alone). Then `git clone --filter=blob:none --no-checkout` as usual (full history — see Philosophy). **Ultra-niche verticals have ZERO established open-source community repos (Aug 24 bank #34):** funeral home, marina, brewery, towing, pest control, lawn care, salon/spa, auto-repair-shop, contractor-estimating, taxi-dispatch searches all return college-final-year projects or nothing. These verticals are proprietary-dominated — do NOT re-attempt. Established business-owner software lives in broad categories (PM, doc-mgmt, BI, CMS, groupware, firewall/MSP, BIM). Bank #43 (Aug 25) tapped a fresh vein in **video-conferencing/team-comms** (element-hq/element-web 72K author lines, bigbluebutton 51K, jitsi, matrix-org/synapse, openvidu), **wiki/docs** (requarks/wiki, hedgedoc, gollum), **backup-DR** (restic, borgbackup, uroni/urbackup_backend), **no-code** (lowdefy), and **feedback/roadmap** (getfider/fider) — all NEW and productive; see references/cycle-aug25-bank43.md.

**MSP/IT-service/self-hosted infra vein (Aug 25 bank #44):** Another rich founder-grade pool — MSP owners, IT consultants, and web agencies are literally business owners (strong founder-grade signal). 12 fresh repos → 2,268 emails → 410 founder-grade → 9 grade-3 leads: `zabbix/zabbix` (128K author lines, richest), `passbolt/passbolt_api` (34K), `Icinga/icinga2`, `coollabsio/coolify` (17.6K), `Ylianst/MeshCentral`, `Dokploy/dokploy`, `modoboa/modoboa`, `vrana/adminer`, `amidaware/tacticalrmm`, `dani-garcia/vaultwarden`, `caprover/caprover`, `rustdesk/rustdesk-server`. Follow-up veins still un-mined in this class: `netdata/netdata`, `checkmk/checkmk`, `sentry/self-hosted`. See references/cycle-aug25-bank44.md.

**#1 method (Aug 12):** Search HN comments for email-offering phrases ("my email is", "reach me at", "email me at") — see `references/email-phrase-search-aug12.md`. This outperforms intent-based queries by 5-10x.

**Target 5–10 leads per cycle.** Accept 1–2 when platforms are saturated.

**Follow-up harvest from cached clones (Aug 26 bank #45 follow-up):** Bank scripts cap
`MAX_INSERT` (~10) and leave hundreds of founder-grade candidates un-inserted. Harvest the
rest with a follow-up pass that re-runs the same pipeline against the cached clones in
`/tmp/bizcredit_reposNN` — `clone_one()` already reuses existing `.git` dirs, so there is
ZERO re-clone cost. **Cross-bank combined harvest (Aug 27 bank #49 follow-up):** one follow-up can span MULTIPLE banks' cached clones — map `owner/repo` directly to the existing clone dir and skip the clone step entirely (`mine_repo` = `git log` against the cached `.git`). Use `scripts/credit_scout_followup_harvest.py`, which auto-discovers every `/tmp/bizcredit_reposNN/<owner>__<repo>` dir (dir name uses `__` for `/`), runs the full bank46 filter chain + founder_grade gate, and breaks only on the net-new cap. Two gotchas: (a) **iterate the FULL sorted candidate list and `break`
after hitting the net-new cap — do NOT iterate `candidates[:MAX_INSERT]`**, which
re-processes the already-inserted top-N (email-dedup skips them) and yields ~0 net-new on
the follow-up; (b) keep the full filter chain (`valid_email` / `is_bot_email` /
`is_university_email` / `founder_grade`) — a stripped follow-up script inserts junk. Bank #45
follow-up got 18 grade-3 leads (ids 269041583–269041602) this way; ~356 candidates remained.

**Non-OCA pivot (Aug 21 bank #22):** OCA repos are now fully exhausted. The new yield source is **non-OCA business-owner-facing repos** — accounting/CRM/POS/ERP/SMB. Their committers are business owners, integrators, and SMB software operators (founder-grade signal, not just devs). Proven pools: `Dolibarr/dolibarr` (1438 authors), `SuiteCRM/SuiteCRM` (366), `opensourcepos/opensourcepos` (298), `ever-co/ever-gauzy` (179), `akaunting/akaunting` (150), `idurar/idurar-erp-crm` (116), `frappe/books` (112), `krayin/laravel-crm` (86), `ledgersmb/LedgerSMB` (72). ⚠️ The bank #22 note listing `invoiceninja`, `firefly-iii`, `kimai`, `grocy`, `mautic`, `twentyhq/twenty`, `calcom/cal.com`, `documenso/documenso` as "not-yet-mined" was STALE — all were already mined in banks #3/#5/#8/#9/#10/#13/#14. Cycle-reference "next candidates" notes are session scribbles, not ground truth: run `scripts/list_mined_repos.py` against the actual `BANK = [...]` clone lists before finalizing any new bank.

**Founder-grade gate (codified Aug 21 bank #23):** when the deduped new-lead pool is large, do NOT bulk-insert every valid name. `founder_grade()` in `credit_scout_github_bank23.py` ranks each lead — 3 = surname-in-personal-domain (`markus@welters.de` → Markus Welters, the strongest owner signal), 2 = `first.last` free-mail carrying the surname, 1/0 = company-domain or no personal signal → SKIP. Bank #23 applied a `grade>=2` gate and produced 15 clean owner-grade leads from 1,642 valid emails instead of hundreds of dev-gmail noise. Copy this gate into every new bank script.

## DB Schema Pitfall

The `people.people` table does **NOT** have a `notes` column. Use only: `(first_name, last_name, source, tags, status)`. Check schema with `\d people.people` before inserting if uncertain. The column that looks like notes (`maigret_result`, `searxng_result`, etc.) are structured enrichment fields — not free-text.

## Critical Environment Note

**SEARXNG_URL is NOT set in cron environments.** web_search and web_extract fail silently. Do NOT rely on them. The entire workflow below uses direct `urllib.request` calls — no SearXNG dependency.

**Source blocking confirmed** (Sep 18):
- Reddit: IP-level 403 — blocked
- Twitter v2: 401 — no bearer token
- HN Algolia comment-phrase: FULLY SATURATED (0/19 query sets)
- HN about-field: ~0% for business credit
- GitHub commit on HN founders: PRIMARY (18% fresh yield)

**Session: 2026-09-04 Business Credit Scout Run** — 7 new prospects inserted from HN comment phrase search with empirical duplicate rate of 38% (7 new / ~18 total attempted, matching Aug 29 calibration). Quality filter refined: most HN founders are tech/already-funded; business-credit fit targets first-time entrepreneurs, solopreneurs scaling to first employee, owner-operators of Main Street SMBs, and immigrant business owners shut out of personal credit. Name derivation patterns: `firstname.lastname@domain.com` → parse local part; generic handles → default "Tech"; HN handle + domain parts (e.g., `NTT_Prime@proton.me` → first="NTT", last="Prime"). Skip role-based/throwaway emails per existing SKIP_PATTERNS.

## Source Type 1: Hacker News Algolia API (PRIMARY)

**HN profile pages (news.ycombinator.com/user?id=) return HTTP 403 — do NOT attempt HTML scraping.** Only the Algolia search API at `hn.algolia.com/api/v1/search` works.

**Success rate: near-zero (0.0-0.2% as of Aug 11 eve).** Pool is fully saturated after months of scouting. Prioritize very recent posts (last 7 days), adjacent-topic queries, and Show HN / Ask HN over generic comment search.

### API endpoint

### Step 1: Search for Business Credit Posts

**Two distinct user pools exist — always query BOTH:**

**Pool A: Posts (ask_hn, story, show_hn)** — the original approach. Users who create posts about business credit/funding. Well-tapped by Aug 10 (37 known email-havers extracted). Best for fresh queries.

**Pool B: Comments** — a separate user pool with minimal overlap. Users who comment on business credit/funding discussions. Yielded 4 of 7 leads (57%) on Aug 10. Query with `tags=comment`:

```python
# Comment search (different user pool — ALWAYS include)
for tag in ['comment', 'ask_hn', 'story']:
    url = f"https://hn.algolia.com/api/v1/search?query={query}&tags={tag}&hitsPerPage=15"
    # ... same profile checking flow
```

**Query both pools every cycle.** Comments consistently surface users who never post but actively discuss business credit.

```python
import json, urllib.request, urllib.parse

query = urllib.parse.quote("business credit card")
url = f"https://hn.algolia.com/api/v1/search?query={query}&tags=ask_hn,story&hitsPerPage=15"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
data = json.loads(urllib.request.urlopen(req, timeout=15).read())

for hit in data['hits']:
    print(f"{hit['author']}: {hit['title'][:100]}")
```

**Effective query patterns** → see `references/query-patterns-aug11.md` for full list. Rotate across cycles. Key: prioritize recent posts (numericFilters: created_at_i>last_7_days_unix), Show HN, Ask HN over generic comments.
- `business financing` — broad financing intent (Aug 10)
- `EIN business credit` — EIN-based credit building (Aug 10)
- `need capital business` — direct capital need (Aug 10)
- `business credit score` — credit-building awareness (Aug 10)
- `get a business loan` — active loan-seeking (Aug 10)
- `business credit for startups` — startup-specific credit (Aug 12)
- `business funding options` — general funding exploration (Aug 12)
- `new business owner funding` — new entrepreneur focus (Aug 12)
- `business credit building tips` — credit-building awareness (Aug 12)
- `small business grants` — grant-seekers (Aug 12)
- `entrepreneur loan` — entrepreneur-specific loans (Aug 12)
- `business expansion funding` — growth-stage funding (Aug 12)
- `corporate credit card startup` — startup corporate cards (Aug 12)
- `new llc business credit` — LLC formation + credit (Aug 12)
- `startup business loan` — startup loan seekers (Aug 12)
- `equipment financing business` — equipment financing (Aug 12)
- `invoice factoring business` — factoring/AR financing (Aug 12)
- `business working capital` — working capital needs (Aug 12)
- `minority business funding` — minority-focused funding (Aug 12)
- `veteran business loan` — veteran-focused loans (Aug 12)
- `self employed funding` — self-employed financing (Aug 17)
- `entrepreneur financing` — broad entrepreneur finance (Aug 17)
- `business funding gap` — gap/bridge funding (Aug 17)
- `startup line of credit` — startup revolving credit (Aug 17)
- `working capital loan` — working capital needs (Aug 17)
- `business owner funding` — direct owner funding (Aug 17)
- `corporate credit building` — corporate credit establishment (Aug 17)
- `freelancer business credit` — freelancer-specific credit (Aug 17)
- `business credit for llc` — LLC formation + credit (Aug 7c)
- `startup credit card` — startup card products (Aug 7c)
- `how to build business credit` — credit-building how-to (Aug 7c)
- `entrepreneur business credit` — entrepreneur credit awareness (Aug 7c)
- `side hustle funding` — side-hustle financing (Aug 7c)
- `business grant application` — grant-seekers (Aug 7c)
- `startup business credit card` — startup-specific cards (Aug 7c)
- `small business owner funding` — owner-level funding (Aug 7c)
- `need business loan` — direct loan need (Aug 7c)
- `new LLC funding` — new LLC financing (Aug 7c)
- `small business credit building` — credit-building intent (Aug 7c)
- `freelance business funding` — freelance-specific (Aug 7c)
- `startup financing options` — financing exploration (Aug 7c)
- `business line of credit startup` — startup LOC (Aug 7c)
- `first business loan` — first-time borrowers (Aug 7c)
- `business credit builder` — credit-building tool seekers (Aug 8c)
- `small business startup funding` — startup-specific funding (Aug 8c)
- `entrepreneur seeking funding` — active fundraising intent (Aug 8c)
- `business funding needed` — direct need statements (Aug 8c)
- `startup capital raise` — capital raising (Aug 8c)
- `business credit repair` — credit repair/rebuilding (Aug 8c)
- `small business grant funding` — grant seekers (Aug 8c)
- `new business financing` — new venture financing (Aug 8c)
- `startup loan application` — loan application intent (Aug 8c)
- `business funding for entrepreneurs` — entrepreneur-specific (Aug 8c)
- `side business funding` — side-hustle funding (Aug 8c)
- `micro business loan` — micro/small loans (Aug 8c)
- `business financing options` — comparison shopping (Aug 8c)
- `startup capital funding` — startup capital (Aug 8c)
- `small business loan application` — loan application intent (Aug 8c)
- `business credit line` — credit line seekers (Aug 8c)
- `entrepreneur funding sources` — source exploration (Aug 8c)
- `fund my business idea` — idea-stage funding (Aug 8c)
- `looking for business loan` — active loan search (Aug 8c)
- `business credit building guide` — educational intent (Aug 8c)
- `bootstrapped business funding` — bootstrapper funding (Aug 8, session #7)
- `side project monetization` — side-project revenue (Aug 8, session #7)
- `independent consultant business credit` — consultant-specific credit (Aug 8, session #7)
- `small biz loan alternatives` — loan alternatives (Aug 8, session #7)
- `entrepreneur credit building` — entrepreneur credit (Aug 8, session #7)
- `freelance to agency funding` — scaling freelancers (Aug 8, session #7)
- `startup bootstrapping vs funding` — bootstrapping decisions (Aug 8, session #7)
- `one person business credit` — solopreneur credit (Aug 8, session #7)
- `founder business credit card` — founder credit cards (Aug 8, session #7)
- `revenue based financing` — revenue-based financing (Aug 8, session #7)
- `business grants for startups` — grant-seekers (Aug 8, session #7)
- `business credit for consultants` — consultant credit (Aug 8, session #7)
- `startup working capital` — working capital (Aug 8, session #7)

**Aug 19, 2026 fresh queries** — full list moved to `references/query-patterns-aug19.md` (50+ queries, rotated across cycles to avoid saturation).

**Check multiple queries per cycle.** Each query returns different users. Rotate fresh terms — avoid reusing the exact same set within 3-4 days to prevent pool saturation.

### Step 2: Check HN User Profiles for Emails

```python
import re, time

for hit in data['hits']:
    author = hit['author']
    url = f"https://hacker-news.firebaseio.com/v0/user/{author}.json"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    profile = json.loads(urllib.request.urlopen(req, timeout=10).read())
    if not profile:  # HN API returns null for some users
        continue
    about = profile.get('about', '') or ''
    
    # Plain emails
    emails = re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', about)
    # Obfuscated: user [at] domain [dot] tld
    obf = re.findall(r'(\w+)\s*\[at\]\s*([\w.-]+)\s*\[dot\]\s*(\w+)', about)
    
    if emails:
        print(f"FOUND: {author} -> {emails[0]}")
    elif obf:
        email = f"{obf[0][0]}@{obf[0][1]}.{obf[0][2]}"
        print(f"FOUND (obfuscated): {author} -> {email}")
    
    time.sleep(0.1)  # Be polite
```

**Known email-havers (already in DB, do NOT re-add):** see `references/known-email-havers.md` for the full list. Note: runtime dedup via `people.emails` (indexed, fast) supersedes this manual list — always prefer the email-dedup query.

## Source Type 2: Email-in-Comment Extraction (HIGH YIELD — use when pool A+B are dry)

Many founders post their email addresses directly in HN comments (job posts, "reach out to me", "email me at"). Search for these explicitly — they're missed by regular topic queries.

### Method

```python
import re
EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

queries = [
    "business credit email",
    "funding my startup contact",
    "seed funding email me",
    "small business help contact",
    "startup funding reach",
]

for query in queries:
    for tag in ['comment', 'ask_hn', 'story']:
        url = f"https://hn.algolia.com/api/v1/search?query={encoded}&tags={tag}&hitsPerPage=15&numericFilters=created_at_i>1672531200"
        # ... fetch, extract EMAIL_RE from comment_text/story_text
```

**Key insight**: Do NOT use `restrictSearchableAttributes=comment_text` — it degrades result quality by pulling loosely-related old comments. Default full-text search works better.

**Filter out**: `noreply.github.com`, `users.noreply.github.com`, `notifications@github.com`, and other system addresses.

### Step 3: Web Scrape Target Websites

After finding emails, visit the prospect's website for additional contact info. Many founder sites have `info@domain` or direct founder emails in page source. Use `urllib.request` with `User-Agent: Mozilla/5.0` header.

## Source Type 3: GitHub Cross-Reference for Real Names

**Rate limit**: GitHub API returns 403 after ~15-20 unauthenticated requests. Pace calls at 0.5-1s intervals. If rate-limited, wait 60s before retrying. Use the `/users/{username}` endpoint first (gives name/bio/blog) before `/users/{username}/events` (commits — more expensive).

**⚠️ As of Aug 14, direct HN→GitHub username matching hit 0%.** The pool is tapped. Try it first, but expect it to fail — immediately proceed to the broader derivations in [Domain-Based Name Extraction](#domain-based-name-extraction-primary--aug-14) when the direct match returns nothing.

```python
url = f"https://api.github.com/users/{username}"
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0',
    'Accept': 'application/vnd.github+json'
})
profile = json.loads(urllib.request.urlopen(req, timeout=8).read())
name = profile.get('name')  # "Pavel Karoukin", "Rytis Sileika", etc.
```

**If name is null or single-word:** Do NOT stop here. Proceed to domain-based extraction from the email address (see dedicated section below). This is now the primary path, not a fallback.

**Key rule:** Only insert leads with BOTH a confirmed real name (first + last, 2+ chars each) AND an email. If all methods fail, skip the lead.

### Step 4: Quality Filter

Skip leads that:
- Have only a first name (no last name confirmed)
- Use business/support emails (`support@`, `info@`, `contact@`)
- Are brand/channel accounts, not individuals
- Are already in the DB (query by first_name + last_name before insert)

## Blocked Platforms (Aug 2026 — Do NOT Retry)

These were all tested Aug 6 and confirmed inaccessible. Do not waste cycles:

| Platform | Blocker |
|----------|---------|
| Reddit (all) | Network policy block (code 019fd5f0) |
| Google Search | reCAPTCHA on every query |
| Twitter/X | Login wall |
| LinkedIn | Authwall redirect |
| ProductHunt | Cloudflare JS challenge |
| IndieHackers | JS-rendered Ember app |
| SCORE.org | Cloudflare JS challenge |
| DuckDuckGo Lite | Timeout (exit 28) |
| Bing | JS-rendered, unparseable |
| Meetup.com | Group names only, no emails |
| YouTube (business channels) | No emails on About pages |
| Business coach directories | JS-rendered, no emails |
| Craigslist | JS overlay blocks details |
| Techstars/YC portfolio | React, no emails in HTML |

- `references/devto-source-aug11eve.md` for full API docs and filtering rules.

---

## DB Insertion Pitfall: Name Escaping

ALWAYS use `.replace("'", "''")` for SQL escaping. `chr(39)` patterns silently fail. Use `LOWER()` on both sides of `person_exists()` pre-checks. 90%+ of candidates already exist — always pre-check before INSERT.

**Email-based dedup is the fast path:** `SELECT 1 FROM people.emails WHERE lower(email)=...` is indexed and returns in milliseconds. Name-based `SELECT BY LOWER(first_name) AND LOWER(last_name)` against `people.people` times out at 720s on large tables — use it only with `created_date > NOW() - INTERVAL '90 days'` if you must.

---

## DB Insertion Pattern

### The `currval()` Pitfall

`SELECT currval('people.people_id_seq')` only works in the **same psql session**. Across separate invocations, it fails. Use SELECT-by-name:

**Preferred: DO-block with explicit `created_date`** (avoids NULL created_date and RETURNING capture issues):

```python
q = f"""
DO $$
DECLARE
    pid INTEGER;
BEGIN
    INSERT INTO people.people (id, first_name, last_name, source, tags, status, created_date)
    VALUES (nextval('people.people_id_seq'), '{first}', '{last}', 'credit-scout', 
            ARRAY['business_credit','HN_user'], 'new', NOW())
    RETURNING id INTO pid;
    
    INSERT INTO people.emails (person_id, email, source)
    VALUES (pid, '{email}', 'credit-scout')
    ON CONFLICT DO NOTHING;
END;
$$;
"""
# Then retrieve the ID:
PERSON_ID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' AND source='credit-scout' ORDER BY id DESC LIMIT 1;")
```

**Alternative: Separate INSERTs** (simpler, but two psql calls):

```bash
# Step 1: Insert, get ID
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('First', 'Last', 'credit-scout', ARRAY['business_credit','entrepreneur','founder'], 'new') 
RETURNING id;"

# Step 2: Get ID if needed
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' AND source='credit-scout' ORDER BY id DESC LIMIT 1;"

# Step 3: Insert email
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "INSERT INTO people.emails (person_id, email, source) VALUES ($ID, 'email@domain.com', 'credit-scout') ON CONFLICT DO NOTHING;"
```

### Tags

Use specific tags: `business_credit` (always), plus:
- `HN_user` — discovered via Hacker News
- `startup` — startup founder
- `ecommerce` — e-commerce business
- `sysadmin` — sysadmin/technical business

## Session Productivity Benchmarks

Per-session yield logs have been moved to `references/session-benchmarks-archive.md`.
See the individual `references/cycle-*.md` / `references/*-session*.md` files for current-cycle detail.

## Pitfalls

See `references/pitfalls-lessons-learned.md` for detailed pitfalls.
- **psql -t -A RETURNING id**: stdout has both id and "INSERT 0 1". Parse first line only — `r.stdout.strip().split('\n')[0]` in Python, `| head -1` in shell. (Sep 16)
- **Heredoc Python blocked in cron mode**: Write to .py file, execute via `python3 script.py`. (Sep 16)
- **Cross-source dup check**: `check_db` must search ALL sources, not just `credit-scout`. Querying `WHERE source='credit-scout'` misses duplicates from `msv_relative`, `thatsthem_relative`, `migrated_clean`. Fix: query across ALL sources with no source filter + check `people.emails` for email matches. (Aug 19)
- **Reddit is confirmed blocked:** Even browser_navigate fails. The old reference (Reddit as "working platform") is obsolete.
- **HN user ≠ email owner:** Many HN users don't list emails. Yield is ~8%. Accept lower volume with higher quality.
- **GitHub API rate limits:** Public API has generous limits. No auth needed for ~50 profile reads.
- **Role-prefix check using startswith (Aug 10, 2026 — cron session #3):** The common pattern `if local.lower().startswith(f'{rp}@')` does NOT catch role-based emails where the local part IS the role word (e.g., `contact@menutail.com` → local="contact" never starts with "contact@"). **Fix: use direct equality — `if local.lower() in ROLE_PREFIXES: return False`.** The startswith approach only catches patterns like `contact@something@domain.com` (nested @-signs) which almost never occur. The equality check is correct for standard role emails where the local part IS the role word.
- **Mastodon/federation trap (Aug 14, expanded Aug 7c4, expanded Aug 8e, expanded Aug 19, expanded Aug 11c3):** Emails ending in `@mastodon.cloud`, `@mastodon.online`, `@mastodon.social`, `@infosec.exchange`, `@mstdn.social`, `@ioc.exchange`, `@fosstodon.org`, `@hachyderm.io`, `@mastodon.world`, `@mastodon.xyz`, `@techhub.social`, `@federate.social`, `@social.lol`, or `@pdx.social` are social-media federation addresses — content creators, not business prospects. Skip them UNLESS GitHub independently verifies a real human name (e.g., `jdeibele@pdx.social` → GitHub verified "Jim Deibele" — acceptable because the GitHub name confirmation overrides the fediverse-domain heuristic). Also add `exchange` and `social` to TLDS so domain extraction strips them instead of producing false surnames.
- **HN throwaway email pattern (Aug 14):** Emails matching `.on.hn@gmail.com` or starting with a leading dot (`.s.robbins@gmail.com`, `.on.hn@gmail.com`) are HN throwaway accounts. Skip them.
- **Placeholder email trap:** `username@gmail.com` is a literal placeholder in HN profiles — skip.
- **`user@user.com` placeholder trap (Aug 17 bank #9):** The v3 `valid_email()` junk list does not include `user`, so `user@user.com` (a literal placeholder git committer email → "Mads Mitchell") slipped through. Also joke/bot names from git mining: `whysoawesome0207@gmail.com` → "Why So", `code.commits@artfulrobot.uk`/`forums@artfulrobot.uk` → "Rich Robot". Applied fix: (a) `valid_email()` now blocks literal placeholders like `user@user.com` via a targeted `local in {user,test,user1,admin,foo} AND domain in {user.com,test.com,example.com,email.com}` check; (b) `robot`/`so`/`why`/`bespoke`/`bookin`/`issues` added to `JUNK_WORDS` (which `valid_person_name` checks against both first and last name). 8 records marked `status='rejected'` post-insert.
- **Disposable email trap:** `passinbox.com`, `mailinator.com`, `mailer.me`, `snkmail.com`, `sneakemail.com`, `slmail.me`, and similar disposable domains are not personal leads. Skip them (e.g., tomrod's `passinbox.com` email Aug 9, oftenwrong's `mailer.me` Aug 14, nooneelse's `snkmail.com` Aug 7, anonymous344's `slmail.me` Aug 10).
- **NOSPAM obfuscation pattern (Aug 7c):** Emails like `usernameNOSPAM@domain.com` have the literal string "NOSPAM" embedded in the local part. Strip `NOSPAM`/`nospam` (case-insensitive) before using. E.g., `interpreterslogNOSPAM@protonmail.ch` → `interpreterslog@protonmail.ch`. This is a common HN anti-spam technique.
- **KNOWN_EMAILS casing bug (Aug 8):** The `KNOWN_EMAILS` set is all-lowercase but HN usernames are case-sensitive. `DavidChouinard` ≠ `davidchouinard`, `nicomeemes` ≠ `nicomee`. Fix: lowercase the author before checking `KNOWN_EMAILS`. Also add mixed-case variants for known users who appear under multiple HN handles.
- **Double-dot email obfuscation (Aug 7c):** Emails with `..` in the local part (e.g., `x..@gmail.com`) are garbage — the user replaced the real address with dots. The regex matched a fragment of an obfuscated pattern. Discard immediately; there is no recovery.
- **`hacker-news@` role-based prefix (Aug 7c):** Some HN users set `hacker-news@theirdomain.com` as their profile email — it's a role alias, not their primary address. Do NOT auto-reject if GitHub confirms a real name behind it. Flag with a quality warning but insert if the name is verified.
- **Non-English role-word emails (Aug 8e):** Gmail addresses where the local part is a non-English role descriptor (e.g., `sikkerhetsansvarlig@gmail.com` — Norwegian for "security officer") are privacy-conscious role aliases, not personal addresses. Even on gmail.com (not a corporate domain), these function like role-based emails. Skip them — there's no name information to extract.
- **GitHub org-name trap (Aug 7c):** When GitHub derivation uses the email domain root as a username, it can match an ORGANIZATION account. E.g., `protonmail` returned "Proton Mail" (the company), not a person. Check: if the GitHub `type` is "Organization" or the returned name looks like a company/brand, skip — it's not an individual. The existing BRAND_WORDS check on the final name catches this too, but the GitHub `type` field is a more direct signal.
- **HN username ≠ GitHub username:** When HN username returns 404 on GitHub, try email-derived alternatives: strip the local part of the email, replace dots with hyphens (e.g., `r_singh` → `r-singh`, `notoriousarun` → `arun`). Found 4 extra leads this way Aug 8.
- **Email domain as GitHub hint:** When local-part derivation fails, try the email domain's root as a GitHub username (e.g., `hello@maxcountryman.com` → GitHub user `max` → "Max Schoening", Aug 9).
- **Single-name trap:** If GitHub returns a single word as a name (e.g., "Speke" for `speek`), skip it — no way to verify it's a real first+last name.
- **ARRAY syntax requires quoted string literals:** PostgreSQL ARRAY elements must be single-quoted: `ARRAY['business_credit','startup']`. Unquoted identifiers fail with "column does not exist".
- **GitHub bio search is a rate-limit trap:** Searching GitHub users by bio keywords (`business credit type:user`, etc.) finds real-named individuals but ZERO have public emails (23 found, 0 emails Aug 10). Burns ~50+ API calls for nothing. Do NOT use this approach — the GitHub API calls are better spent on cross-referencing confirmed HN emails.
- **GitHub API rate limit (60/hr unauthenticated):** Profile lookups consume calls fast. Prioritize: verified HN email leads first, then speculative searches. Bio/profile discovery searches come last (ideally skip entirely). If you hit the limit mid-cycle, do NOT abandon remaining profiles — wait ~15 min and run a second pass to retry the rate-limited GitHub lookups. Aug 11 recovered 4 leads this way after the first pass exhausted the quota.
- **Name-mismatch trap (Aug 11):** GitHub may return a name that does NOT match the email domain. E.g., `ChuckMcM` had email `chuck.mcmanis@gmail.com` (suggesting "Chuck McManis") but GitHub returned "Chuck Hagenbuch". Cross-check: if the GitHub name's surname doesn't appear anywhere in the email address or HN username, skip the lead — it's likely a different person using the same GitHub handle.
- **people.people uses `created_date` not `created_at`:** For ad-hoc queries, the timestamp column is `created_date`. Using `created_at` fails with "column does not exist".
- **`mail@` prefix on personal domains is NOT a brand email:** `mail@firstnamelastname.tld` is a common pattern among European technical users with personal domains (e.g., `mail@martinseebach.dk` → Martin Seebach). Do NOT filter `mail@` as a brand prefix — only filter `support@`, `info@`, `contact@`, `hello@`, `admin@`, `team@`, `sales@`, `help@`, `business@`, `marketing@`, `press@`, `media@`, `jobs@`, `careers@`. If the domain itself contains the person's name, `mail@` is a strong personal signal.
- **`account@` on a surname-domain is a founder-grade keeper, not a role address (Aug 25 bank #41):** `account@reyth.dev` → git name `Theo REY` (surname `Rey` in domain `reyth.dev`) = clean grade-3. `account` is NOT in ROLE_PREFIXES, so `valid_email` admits it, and the founder-grade surname-in-domain check scores it grade-3. This extends the `mail@`/`hello@` personal-domain exemption to `account@`. Do NOT blindly add `account` to ROLE_PREFIXES — it would drop founder-grade leads whose email sits on their own personal-name domain.
- **Domain-based verification fallback (Aug 7):** When GitHub returns nothing for an HN username, but the email domain IS the person's name (e.g., `martinseebach.dk` → "Martin Seebach"), the domain itself proves the name. Insert directly — the domain IS the verification. Only use this when the domain clearly contains a first+last name pattern.
- **First-letter+lastname GitHub derivation (Aug 7):** When `firstnamelastname` and `firstname-lastname` fail, try `f.lastname` or `flastname` — e.g., `chris@chrissterling.me` matched GitHub user `csterling` → "Corey Sterling".
- **Local-part TLD confusion (Aug 7):** Email local parts containing TLD-like segments confuse parsers. E.g., `abhilash.kantamneni.us@member.mensa.org` — the `.us` in the local part is a TLD, not a name separator. Always filter TLDs from local-part splits too, and prioritize clean domain parts over local parts with TLDs in them.
- **Brand-name detection on full names (Aug 7):** Domain-based extraction can produce brand names as full names. E.g., `bigiain@mightymedia.com.au` → "Mighty Media", `westwind.innovations@gmail.com` → "Westwind Innovations". Check the full extracted name against BRAND_WORDS — if the first or last name IS a brand word, skip. The original pitfall only covered domain-parts-as-brands, not the final full name.
- **`georgemcbay@mcbay.net` pattern (Aug 7):** When the HN username is `firstnamelastname` and the email matches, but the domain root is the surname alone (e.g., `mcbay` = "McBay"), domain extraction alone returns the surname. Combine: use the email local part (`george`) as first name and domain root (capitalized) as last name → "George McBay".
- **GitHub pseudonym/display-name trap (Aug 17):** GitHub display names can be pseudonyms or jokes, not real names. E.g., `billpatrianakos` → GitHub returns "Mild Bill" (a joke display name) but the real name is "Bill Patrianakos" from the HN username `billpatrianakos`. Detection: if the GitHub name contains words that are adjectives, jokes, or single unusual words that don't look like a real first+last name combination, distrust it. Fall back to HN-username-based extraction: try CamelCase-splitting the HN username itself (e.g., `billpatrianakos` → "Bill Patrianakos"). Only use the GitHub name if both parts look like plausible real names (check against COMMON_FIRST, or verify the surname appears in the email/domain).
- **Multi-pass quality filter regression (Aug 7c4 — CRITICAL):** When writing a quick inline pass-N script to supplement the primary pass, do NOT omit quality filters. Pass 3 inserted 5 bad records (ids 234971978–234971982) because the inline script was missing: Mastodon domain check, BRAND_WORDS full-name detection, garbage-name/pseudonym detection, and name-mismatch surname check. **Rule: always copy the complete `valid_personal()` function + BRAND_WORDS full-name check + all domain traps from the primary script.** A compact inline script saves 30 seconds of typing and costs 5 cleanup DELETEs.
- **DB contention blocks DELETEs (Aug 7c4):** When `people_unified` is under heavy concurrent load from Oliabo pipelines, MSV scrapers, and holehe enrichment agents, DELETE operations hang indefinitely waiting for table locks. Workaround: (a) mark bad records `status='rejected'` instead of deleting immediately, or (b) defer cleanup to low-contention periods (check `pg_stat_activity` first), or (c) use `SELECT pg_cancel_backend(pid)` to kill stuck queries. Never assume DELETE will complete quickly.
- **`run_psql()` tuple truthiness bug (Aug 7c4):** When wrapping psql in `subprocess.run()` and returning `(stdout, stderr)`, the tuple is always truthy even when stdout is empty. The check `if result:` on the tuple is useless — must use `if result[0].strip():` to test whether psql actually returned rows. This caused 4 leads to be falsely marked as "already in DB" in pass 2.
- **Number-in-name trap (Aug 7c5):** Domain extraction can produce names with digits in them — e.g., `phil21@phil21.net` → "Phil 21". Check: if either first or last name contains a digit, skip immediately. Also validates that `21` is not a real surname.
- **Garbage-email local-part trap (Aug 7c5):** Obfuscated anti-spam emails have extremely long hyphenated local parts (e.g., `remove-everything-up-through-last-dash-gumby@brachiate.org`). This produces garbage names like "Remove Gumby". Detection: reject emails where the local part has 4+ hyphens OR is longer than 40 characters OR matches known garbage patterns (`remove-`, `nospam-`, `spam-`, `delete-`). This is distinct from the existing NOSPAM check — the entire local part is a throwaway instruction.
- **TLD-abbreviation last-name trap (Aug 7c5):** Domains ending in lesser-known ccTLDs produce TLD fragments as "last names" — e.g., `marc@cartel.vc` → "Cartel Vc" (`.vc` = Saint Vincent). Fix: add comprehensive ccTLD list to TLDS set so domain extraction strips them before producing name candidates. Also check: if the last name is all-uppercase, <=3 chars, and matches a TLD, reject.
- **Garbage-word local-part trap (Aug 8c):** Some HN users set throwaway emails with obvious garbage words in the local part. E.g., `isawyourcommentonhackernewsand.dotdot@indiv.spillett.net` (contains `isawyourcomment` and `dotdot`). Detection: maintain a GARBAGE_LOCAL_WORDS set = `{'isawyourcomment','remove','deleteme','spam','nospam','donotemail','donotreply','fake','test','example','placeholder','hackernews','hnthrowaway','throwaway','disposable','temp','tmp','trash','junk','dotdot'}`. If any garbage word appears as a substring in the local part (after lowercasing), reject immediately. This catches patterns the existing checks miss — `..` check only catches literal double-dots, not `.dotdot`; the >40 char check catches the above example but shorter garbage phrases slip through.
- **Missing `.eu` TLD (Aug 8d, recurred Aug 26):** `.eu` (European Union) was NOT in the TLDS set, causing `thinklateral.eu` to extract as "Thinklateral Eu" and `brokkoli.eu` to extract as "Brokkoli Eu" — garbage. Added `eu` to TLDS immediately. Also missing: `technology` (gTLD — caused "Greg Technology" from `greg.technology`). Always verify ccTLDs and new gTLDs are in TLDS. The full ccTLD list from IANA should be cross-referenced periodically.
- **Long-local-no-dots trap (Aug 8c):** Email local parts longer than 30 characters that contain NO dot separator are almost always throwaway/garbage (e.g., `isawyourcommentonhackernewsand` = 31 chars, no dots). Real personal emails with long local parts always use dots as separators (`firstname.middlename.lastname`). Detection: `if len(local) > 30 and '.' not in local: return False`. This is separate from the 40-char hard cap — it catches the 30-40 char range where the garbage word check might miss.
- **HN profile null-return trap (Aug 8c):** The HN Firebase API occasionally returns literal `null` for some user profiles instead of a JSON object. Calling `.get()` on `None` crashes with `AttributeError`. Fix: add `if not profile: continue` immediately after `json.loads()` in the profile fetch block, before accessing `profile.get('about')`. This is distinct from the `try/except` which only catches HTTP/network errors.
- **Short common-word surname trap (Aug 26):** Provider-domain v4 extractions and hn_prefix splits can produce common English words as surnames (e.g., `mattman` → "Matt Man", `mrmattman09` → "Mr Matt Man"). Detection: maintain a `SHORT_NON_SURNAMES` set = `{'man','boy','guy','day','way','top','big','new','old','hot','red','one','two','ten','run','fun','sun','dot','net','com','org','web','app','pro','jay','ray'}`. Reject any extracted last name that appears in this set. Also tighten 3-character surname check: require at least 2 vowels for 3-char surnames unless the name is in a known-surnames list. (e.g., `cj`, `tom`, `sam`, `max`) are extremely generic — they can match ANY person with those initials, not necessarily the HN user. When the only GitHub match is from a 1-3 character username AND the email has zero connection to the returned name (no surname match, no domain match), skip the lead. Detection: if `len(gh_username) <= 3` and surname not in email/domain → reject. In the Aug 8 session, `cj` returned "CJ Lazell" but the email `leucine_eerie.07@icloud.com` had absolutely no connection — the match was random.
- **HN-suffix gmail throwaway (Aug 8e):** Gmail addresses where the local part ends in "HN" (e.g., `drakerHN@gmail.com`) are HN-specific throwaway aliases — the user created a dedicated email just for their HN profile. These are not their primary email and have no connection to their real identity. Skip immediately.
- **GitHub-email disconnection trap (Aug 8, 2026):** When `name_from_email_v3()` returns nothing (no domain-derived name) and GitHub returns a name, the `name_mismatch_check` never runs because there's no domain-derived name to compare against. This allows leads through where the GitHub name has no connection to the email. Fix: AFTER setting name from GitHub, ALWAYS run a reverse check — does the GitHub surname appear ANYWHERE in the email address (local part, domain, or subdomain)? If not, and the GitHub username is generic (<=3 chars or a common first name), skip. E.g., `michaelt` (HN) → GitHub returned "Hajo Noerenberg" but email `hn@mjt.me.uk` shows no trace of "Noerenberg" — the `mjt` domain root doesn't match. Flag these as `quality_warning` at minimum.

- **Name-mismatch check too strict when HN username = GitHub username (Aug 10, 2026):** The `surname_in_email()` check requires the surname in the email address, but legitimate leads exist where the surname is in the HN/GitHub username rather than the email. E.g., `tonyarkles` (HN) → GitHub "Tony Arkles" with email `tony@persea.ca` — surname "Arkles" in HN username but NOT in domain `persea.ca`. Similarly, `ghaff` → GitHub "Gordon Haff" with email `bitmason@gmail.com` — surname "Haff" in HN/GitHub username but NOT in email. Both were missed by the automated pipeline and required manual recovery. **Fix: expand the surname check to also include the HN username. If `surname.lower() in author.lower()`, the lead passes the name-mismatch check even when the surname doesn't appear in the email.** The HN username IS a verified identity signal when it matches the GitHub username exactly.

- **Proton Mail org trap v2 (Aug 8, 2026 — session #6):** Even when GitHub `type` is "User" (not "Organization"), the `proton` GitHub username matches Proton Mail employees/affiliates, NOT random `@proton.me` email users. `anonplusplus@proton.me` matched GitHub `proton` → "Petr Savichev" with zero connection. Detection: when the email domain is a generic email PROVIDER (proton.me, gmail.com, outlook.com, yahoo.com, fastmail.com, icloud.com, mailbox.org), the DOMAIN ROOT is NOT a valid GitHub derivation. Only use the HN username and email local part for GitHub lookups. The domain root of an email provider is NEVER the user's identity.

- **Salvage-function mismatch bypass (Aug 8, 2026 — session #6):** When a salvage function has the mismatch check gated on `hn_camel` being non-empty, and the HN author has no CamelCase (all lowercase like `fredamaral` or `dmoney`), the code falls through to a COMMON_FIRST prefix loop. If the prefix doesn't match (e.g., `fred` not in COMMON_FIRST), it SILENTLY ACCEPTS the GitHub name without ANY mismatch verification. Fix: ALWAYS run the surname-in-email check REGARDLESS of whether domain extraction or prefix succeeded. The check must be at the final gate before insertion, not nested inside the salvage path.

- **Pseudonym HN usernames — prefix extraction trap (Aug 8, 2026 — session #6):** HN usernames like `melostax`, `SlyShy`, `mrShiningWizard` are pseudonyms where prefix/CamelCase extraction produces garbage ("Mel Ostax", "Sly Shy", "Shining Wizard"). `plausible_name()` needs a COMMON_FIRST_NAME check: if the first name IS a word but NOT a common first name (e.g., "Sly", "Shy", "Mel" as standalone), AND no GitHub verification exists, reject. Added `mel`, `sly`, `shy`, `shining`, `wizard`, `mr` to extended stoplist. The `plausible_name()` function should check: `if first.lower() not in COMMON_FIRST and not github_verified: return False`.

- **`firstname@firstnamelastname.com` literal placeholder trap (Aug 8, 2026 — session #7):** Some HN users set their profile email to literal template strings like `firstname@firstnamelastname.com`. The email passes all format checks (valid domain, has @, not role-prefixed) but is pure garbage. Detection: reject emails where the local part OR domain CONTAINS any of `{'firstname','lastname','example','placeholder','template','testuser'}` as a whole-word substring (case-insensitive). In session #7, Carl Schmidt was inserted with this garbage email and had to be rejected post-insert (id=235002251).

- **`myHNusername` garbage-name placeholder trap (Aug 8, 2026 — session #7):** Some HN users set emails like `firstname.myHNusername@gmail.com` where "myHNusername" is literal placeholder text meaning "insert my actual HN username here". The domain extraction produces "Michael Myhnusername" — a garbage surname. Detection: check for `hnusername` or `myusername` substrings in the parsed name components. In session #7, Michael Myhnusername was inserted from `michael.myHNusername@gmail.com` and had to be rejected post-insert (id=235002256). Add `{'hnusername','myusername','myhnusername','hn_username'}` to GARBAGE_LOCAL_WORDS.

- **`hello@` role-prefix consistency (Aug 8, 2026 — session #7):** The skill explicitly lists `hello@` as a role prefix to filter, but the Pass 2 script's `role_prefixes` set was missing it. `hello@ryannevius.com` slipped through (Ryan Nevius, id=235002248). While defensible — `hello@` on a personal-name domain like `ryannevius.com` follows the same logic as the `mail@` exemption — the rule must be enforced consistently. **Rule:** include `hello@` in the role_prefixes set, BUT add the same personal-domain exemption as `mail@`: if the domain itself clearly contains the person's first+last name, `hello@` is acceptable.

- **Clone/log subprocess timeout crashes the ENTIRE bank run (Aug 25 bank #38 — CRITICAL):** `git clone --filter=blob:none --no-checkout` on a huge repo (ClickHouse) exceeds the subprocess `timeout=`. `subprocess.run(timeout=N)` raises `TimeoutExpired`, which was UNCAUGHT in `clone_one()` and propagated straight out of `main()` — killing the run before the insert phase and discarding all in-memory `seen` state from the repos that HAD already finished (13 repos' logs lost, full re-run required). **Fix (apply to every new bank script):** (a) wrap BOTH the clone AND the `git log` subprocess calls in `try/except subprocess.TimeoutExpired` → return `CLONE_TIMEOUT`/`LOG_TIMEOUT` tuples instead of raising; (b) reuse an already-cloned repo when `<dest>/.git` already exists (so a crash doesn't force a full re-clone); (c) do NOT `shutil.rmtree(workdir)` at the top of `main()` — keep cached clones across runs. Retire mega-repos that time out (ClickHouse) — they're corporate-heavy anyway (low grade-3 yield, same class as percona/cockroach). See `scripts/credit_scout_github_bank38.py` for the patched `clone_one()`.

- **DB name-based query timeout on large tables (Aug 27, 2026):** `SELECT by LOWER(first_name) AND LOWER(last_name)` against `people.people` (202M+ rows) times out at 720s — there is no functional index on `(LOWER(first_name), LOWER(last_name))`. The email-based lookup on `people.emails` is indexed and returns in milliseconds. **Always use email-based dedup** — query `people.emails WHERE email IN (...)` to check if a lead already exists. For name-based searches, limit to recently created records with `WHERE created_date > NOW() - INTERVAL '90 days'`.

- **PG pool exhaustion during concurrent scout runs → silent email-insert failures (Aug 27, 2026 — bank #45 follow-up #2):** When multiple scout crons run concurrently, `people_unified` hits `max_connections` and every `insert()` call fails with `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute` (rc != 0 → the run reports a big `err` count — those are NOT name-quality rejections, they're pool exhaustion). Worse, the `insert()` in `credit_scout_v3.py` does NOT check the email-INSERT return code, so under pool exhaustion the **person row lands but the email INSERT silently fails** — the lead shows up with `source='credit-scout'` but NO linked email. In bank #45 follow-up #2, 2 of 10 "inserted" leads (Ilia Ross, Ivan Vari) had no email row. **Recovery:** (a) `sudo -u postgres psql -d people_unified -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='successbrian' AND state='idle';"` to free ~39 idle conns, then (b) re-INSERT the missing emails by name. **Post-insert verification MUST `JOIN people.emails`** and re-check every reported lead has an email — a name-only row is a half-inserted lead. A durable fix would make `insert()` verify the email landed (check the email-INSERT rc and/or SELECT it back).

- **Post-insert verification: `status='new'` flips to `enriched` within seconds + id ranges are NON-contiguous (Aug 25 bank #43):** (a) After `insert()` runs, the concurrent enrichment pipeline (Vera/holehe/MSV) can flip a fresh person's `status` from `new` to `enriched` almost immediately. A post-insert verification query asserting `status='new'` FALSELY FAILS even though the insert succeeded. Verify on stable identity signals instead: `source='credit-scout'` + `tags @> ARRAY['business_credit']` + email linkage (`JOIN people.emails ON e.person_id=p.id`) — never on `status`. (b) Other scout crons (people_discovery_swarm/obituary, health, crypto) insert into the SAME `people_people_id_seq`, so the ids your bank wrote are NOT contiguous — a `WHERE id BETWEEN a AND b` verification sweeps in other scouts' rows and miscounts. Filter by `source='credit-scout'` (or pin the exact id list from the run output) to get an accurate count.

- **v4 domain-root split before local-part prefix (Aug 27, 2026 — cron session #3):** `name_from_email_v4()` processes domain-root hyphen/underscore splitting (Case 3) BEFORE trying local-part common-first prefix extraction. This causes `robinwhittleton@front-end.social` to return "Front End" (split on `front-end`) instead of "Robin Whittleton" (local-part prefix `robin` + `whittleton`). **Fix (v5): move local-part common-first prefix extraction BEFORE domain-root splitting.** The local part is a stronger name signal than the domain root for any non-provider-domain email. Only fall back to domain-root splitting when local-part extraction fails completely.
- **HN "email-phrase" search produces label-name junk post-insert (Aug 27 cron — `/tmp/bizcredit_aug27_cron.py`):** Re-validated the Aug 12 highest-yield method (search HN comments for "my email is" / "reach me at" / "email me at" / "contact me at") with business-context filter. 86 phrase candidates + 16 intent candidates → 81 unique authors → 2 inserts → 2 NAME-QUALITY REJECTIONS: "Work Please <ben@espresso.ai>" (id 271028388) and "Philosophical Galaxy <renshijian0258@proton.me>" (id 271028389). Both names came from HN profile `about` parsing, where phrases like "reach me at <email>" sit near label-word blocks that get misread as names. **Detection: any extracted first or last name that matches LABEL_PREFIXES (e.g. "Please", "Work", "Interested", "Looking", "Available") or BRAND_WORDS ("Galaxy", "Solution", "Studio") is a phrase-derived junk name and must be rejected post-insert** even if it slipped through `valid_person_name`. The v3 `name_from_about` already filters LABEL_PREFIXES from the *first token* of each line, but these slipped through because the junk name was on a different line. **Aug 27 fix: run a final `name_from_about_recheck(first, last)` pass before insert that re-applies LABEL_PREFIXES to the extracted name, and post-insert `UPDATE … SET status='rejected' WHERE id IN (…)` for any confirmed junk.**
- **HN intent search fully tapped for business-credit (Aug 27 cron):** `credit_scout_v3.py` ran with the full 38-query intent set across comment+ask_hn+story pools. Result: 663 unique authors to profile-check, **0 net new inserts** (all already in DB from prior cycles). Confirms the SKILL.md statement that HN Algolia yield is "near-zero (0.0-0.2%)" — the remaining authors either have no email in their `about` or are already in the DB from earlier scout cycles. **For new cycles, skip `credit_scout_v3.py` entirely and go straight to `credit_scout_followup_harvest.py 10` over the surviving `/tmp/bizcredit_repos*` caches. The cache-driven harvest is the ONLY reliable yield source as of Aug 27.**
- **Cache-driven followup harvest is the highest-yield, zero-cost cycle (Aug 27 cron — 4 consecutive runs):** `credit_scout_followup_harvest.py 10` re-ran four times in one cron session, each pass yielding 8-10 net-new grade-3 leads (ids 271028299-271028641 across four passes, 38 unique net-new total). The script reads the cached `.git` dirs from `/tmp/bizcredit_repos*` directly (no re-clone, no GitHub API calls, ~30s per pass), iterates the full 5,947 founder-grade candidate list (grade≥2), breaks only on net-new cap. **This is the standard cycle while caches survive.** Survivors from `/tmp` cleanup are the mega-repos (zabbix 128K / checkmk 148K / wazuh 67K / medusajs 29K / netdata 26K / webmin 26K / cockpit 25K / iTop 18K / fogproject 22K / hestiacp 14K / portainer 9.8K / openvas 8.3K / trytond 8.7K / ajenti 4K / adminer 5.9K / opencats 1.2K / sentrifugo 54 author lines). Re-clone banks #31-#37, #40, #42 if grade-3 tail is needed but caches are gone.
- **Background-process pattern for parallel scout runs in cron (Aug 27):** When `notify_on_complete` is unsupported in cron, the process IS still tracked via `session_id` returned by `terminal(background=True)`. Use `process(action='wait' or 'poll')` to retrieve results. This lets multiple scout passes run in parallel (e.g. one `credit_scout_followup_harvest.py 10` + one custom HN-phrase script simultaneously) without blocking. Each session_id is independent. **Pattern: launch N background processes, collect their session_ids, then `process(wait)` each in sequence. Saves ~50% wall time per cron pass when the two methods target different signal sources.**

- **3-char surname 2-vowel gate too strict (Aug 27, 2026):** The `plausible_name()` 2-vowel minimum for 3-char surnames rejects legitimate surnames like "Jen" (1 vowel — `tomjen@tomjen.net` → "Tom Jen"). Real 3-char surnames with 1 vowel are common: Jen, Fox, Lee, Kim, Ray, Day, Fay, May, Kay, Bay, Cox, Fry, Guy, etc. **Relax: 3-char surnames require 1+ vowel, and reject ONLY if the surname is in SHORT_NON_SURNAMES or PSEUDONYM_WORDS.** The 2-vowel gate remains for surnames of 4+ chars. Rule: if `len(last) == 3 and sum(1 for c in last.lower() if c in 'aeiouy') >= 1 and last.lower() not in SHORT_NON_SURNAMES and last.lower() not in PSEUDONYM_WORDS`, accept.

- **`INSERT...RETURNING id` bash capture contamination (Aug 27, 2026):** When using `PERSON_ID=$(psql -t -A -c "INSERT ... RETURNING id")`, the captured value includes the "INSERT 0 1" command tag prefix because `psql` prints the tag before RETURNING output. The subsequent `INSERT INTO people.emails VALUES ($PERSON_ID, ...)` then fails with syntax error because `$PERSON_ID` is not a clean integer. **Fix: use a single psql session with a DO block for atomic person+email insert, OR use two separate psql calls where a SELECT reads back the id by name.** The DO-block pattern (documented in github-commit-email-extraction Step 5) is the most reliable for cron environments.

DO-block `ON CONFLICT DO NOTHING ... RETURNING id INTO pid` silently skips email (Aug 11, 2026 — fourth cron session): When the DO block uses `INSERT ... ON CONFLICT DO NOTHING RETURNING id INTO pid`, the `RETURNING` clause returns NULL even when a row IS successfully inserted (no actual conflict occurred). The `IF pid IS NOT NULL THEN INSERT INTO emails` guard then silently skips the email insert. **Fix: use the 2-step approach — `INSERT INTO people ... RETURNING id` (without ON CONFLICT), capture the id, then separate `INSERT INTO emails ON CONFLICT DO NOTHING`.** Always verify both rows exist post-insert.

- **Multi-brand-word domain trap (Aug 26):** Domain extraction

- **`.works` gTLD trap (Aug 26):** `.works` is a valid gTLD (e.g., `crafted.works`). When the gTLD is missing from TLDS, the parser treats it as a name-bearing part → \"Crafted Works\". Added `works` to TLDS set so it gets stripped during domain cleanup, leaving only the actual name-bearing parts.

- **`.int.` internal-hostname segment (Aug 27 bank #46 follow-up):** `valid_email` blocked `.intra.` but NOT `.int.`, so `dave@srvgen03.int.hope.mx` (a "server gen 03" hostname using `.int.` as an internal subdomain segment) slipped through as a DUPLICATE of the real `dave@hope.mx` — same person, bogus second email. Block any `.int.` domain segment alongside `.intra.` (`if '.intra.' in domain_l or '.int.' in domain_l`). **Segment-vs-TLD over-block check:** `.int` is a real TLD (e.g. `user@who.int`); the trailing-dot check `'.int.' in domain_l` matches subdomain segments only and leaves the bare `.int` TLD untouched. Whenever you add a domain-segment block, run an ad-hoc `valid_email()` test confirming (a) the offending hostname now returns False, (b) the matching bare-TLD form still returns True, and (c) a clean grade-3 personal-domain email still returns True.

- **Hyphenated-compound-first-name mangling → false tussenvoegsel first name (Aug 27):** `split_name()` filters tokens with `w.isalpha()`, so a hyphenated given name like "Frans-Jan" is dropped, leaving `[van, Steenbeek]` → first="Van" (a Dutch tussenvoegsel, not a given name). Result: "Frans-Jan van Steenbeek" was inserted as "Van Steenbeek" — a name-only half-insert. Watch Dutch/Belgian/Flemish git names with `van`/`de`/`der`/`van der` prefixes + hyphenated given names. Recover the real name+email from the cached clone via `git -C <repo> log --all --format='%an <%ae>' | grep -i '<surname>'`, then correct first/last and backfill the email row.

- **Single-letter local-part trap (Aug 26):** Emails like `h@crafted.works` have single-character local parts — these are role/initial addresses, not personal emails. Detection: reject emails where the local part (after stripping NOSPAM) is 1 character long.

- **`hn@` role-based prefix trap (Aug 19):** `hn@ycombinator.com` or `hn@domain.com` are HN-specific role aliases — not personal addresses. Add `hn` to ROLE_PREFIXES. This is distinct from `hacker-news@` — `hn@` is a shorter variant. In the Aug 19 session, `tomhow` had `hn@ycombinator.com` and was inserted as "Tom How" before being caught and rejected.

- **`hn.` prefix throwaway trap (Aug 11, 2026 — third cron session):** Emails where the local part starts with `hn.` followed by a username (e.g., `hn.crdb@gmail.com`) are HN-specific throwaway aliases. The existing check catches `hn_` and `hn-` prefixes but NOT `hn.`. Detection: in `valid_personal()`, reject if `local.startswith('hn.')`. Combine with the existing `hn_`/`hn-` check: `if local.startswith(('hn_','hn-','hn.')): return False`. In this session, `crdb` had `hn.crdb@gmail.com` — the `hn.` prefix signals a throwaway alias with no name information.

- **Missing `ceo` in ROLE_PREFIXES (Aug 11, 2026 — third cron session):** `ceo@inDinero.com` (HN user `jlm382`) passed all filters because `ceo` was not in ROLE_PREFIXES. `ceo` is a job title, not a personal name — add it. Also add related executive titles: `cfo`, `cto`, `coo`, `founder`. These are always role-based, never personal.

- **`.exchange` fediverse instance trap (Aug 19):** The Mastodon/federation trap list was missing `.exchange` domains. `peterrenshaw@ioc.exchange` produced "Ioc Exchange" via domain extraction — a fediverse instance, not a person. Expand the fediverse domain list to include: `ioc.exchange`, `fosstodon.org`, `hachyderm.io`, `mastodon.world`, `mastodon.xyz`, `techhub.social`, `federate.social`, `social.lol`. Also add `exchange` and `social` to TLDS so domain extraction strips them.

- **`.edu` university email trap (Aug 19):** Emails with `.edu` domains (or other education TLDs like `.ac.uk`, `.edu.au`) are university/college addresses — not business prospects. `jb2956@georgetown.edu` produced "Georgetown Edu" via domain extraction. Detection: reject any email whose domain ends with `.edu` or matches known education TLD patterns. Add `edu`, `gov`, `mil` to TLDS to prevent them from being parsed as name-bearing domain parts.

- **Pseudonym HN username trap — PSEUDONYM_WORDS (Aug 19):** HN usernames with fantasy/RPG/role-playing words produce garbage names. `mrShiningWizard` → "Shining Wizard", `man_bear_pig` → pseudonym, `yieldcrv` → pseudonym. Detection: maintain a `PSEUDONYM_WORDS` set = `{'shining','wizard','mr','mrs','ms','dr','sir','lord','king','queen','dragon','ninja','pirate','zombie','ghost','demon','angel','devil','warlock','master','slayer','hunter','beast','monster','hero','legend','boss','chief','captain','colonel','general','sarge','professor','doctor'}`. Check: (a) if the HN username starts with a pseudonym prefix (`mr`, `dr`, etc.), reject immediately; (b) if CamelCase extraction produces a name where either part is in PSEUDONYM_WORDS, reject; (c) in `plausible_name()`, reject any first or last name matching PSEUDONYM_WORDS.

- **Garbage surname from local-part prefix extraction (Aug 19):** When `name_from_email_v4()` uses common-first prefix on a provider-domain local part with no separators, the remainder can be garbage. `tommyqh@gmail.com` → "Tom" + "Myqh" (not a real surname). `tedmiston@gmail.com` → "Ted" + "Miston" (plausible). Detection: after extracting a surname via local-part prefix, verify it meets minimum plausibility — has at least 2 vowels (or 'y'), doesn't look like a consonant cluster, and the first name IS in COMMON_FIRST (not just a string match). Also: extend COMMON_FIRST to include `jeffrey`, `duncan`, `alexander`, `lawrence`, `stephen`, `martin`, `nathaniel`, `sebastian`, `ted`, `ed`, `ken`, `neil`, `craig`, `rob`, `curt`, `guy`, `dean`, `ross`, `andy`, `shaun`.

- **"My"-prefix garbage surname trap (Aug 19 — second cron session):** Provider-domain v4 extractions can produce surnames starting with "my" — e.g., `jimmypappasusa@gmail.com` → prefix `jim` matched before `jimmy` (missing from COMMON_FIRST) → remainder `mypappasusa` → "Jim Mypappasusa" (garbage: "my pappas usa" is a sentence fragment, not a surname). Detection: after v4 Case 4 extraction, reject any extracted surname that STARTS WITH "my" (case-insensitive). Also add a **max surname length** gate: surnames over 12 characters from provider-domain extraction are suspicious — flag them. Combined with the existing `jimmy` missing-from-COMMON_FIRST issue (add `jimmy`, `scott`, `tommy` to COMMON_FIRST), this catches both the prefix-shortening and the garbage-remainder problems.

- **Domain-root-as-surname BRAND_WORDS trap (Aug 26, second session):** When `local + domain_root → surname` extraction is used as a fallback (e.g., `doug@gentrace.ai` → "Doug Gentrace", `chris@ceejayoz.io` → "Chris Ceejayoz", `gabe@kotsf.com` → "Gabe Kotsf"), company/product domain names become fake surnames. 9 of 17 batch-2/batch-4 candidates were this pattern. Detection: (a) the domain root for non-provider emails must pass a BRAND_WORDS check — if the domain root is in BRAND_WORDS, reject; (b) additionally maintain a BRAND_ADJACENT set for domain roots that aren't surnames but aren't classic brand words either (`aircada`, `breakrs`, `agfunder`, `aidscholar`, `tymar`, `kotsf`). When local-part is a common first name AND the domain root is in BRAND_ADJACENT, reject — the combination `firstname@companyname.tld` is always a corporate email, not a personal one. Added `gentrace`, `tinfoil`, `judicata`, `ceejayoz`, `aircada`, `breakrs`, `agfunder`, `aidscholar`, `kotsf`, `tymar` to BRAND_WORDS.

- **Single-initial local-part dot-split trap (Aug 26, second session):** When the email local part is `initial.surnameNN@provider` (e.g., `m.schuster91@googlemail.com`), the dot-split produces `['m', 'schuster91']` and `len(p) >= 2` filters the single-char initial, losing the surname entirely. The local part has a dot separator so v4 Case 4 never activates (it requires no dots), and Case 1 filters the single-char part. Salvage: when the local part splits on dots and produces exactly one multi-char alpha segment (≥3 chars) plus one rejected segment (single-char or numeric-only), try using the multi-char segment as the surname (strip trailing digits) and fall back to GitHub for the first name. In this session, `m.schuster91@gmail.com` → "Schuster" was salvageable but required GitHub for the first name (blocked by the "M" first-name length check).

- **Obfuscated/nonsensical domain trap (Aug 11, 2026 — second cron):** HN users occasionally set emails with completely random-character domains — e.g., `juannpura@yhptbzznaf.ay`. The domain `yhptbzznaf.ay` has no real TLD (`.ay` is not an IANA-assigned ccTLD) and the root `yhptbzznaf` is pure gibberish. Yet `name_from_email_v4()` Case 2 produces "Yhptbzznaf Ay" because both parts contain vowels. Detection: (a) maintain a BLACKLIST_TLDS set for fake/non-existent TLDs like `ay`; (b) for domain roots >6 chars, compute consonant-to-vowel ratio — if >3:1, reject; (c) if no common English bigrams (`th`,`er`,`in`,`an`,`on`,`es`) appear, reject as obfuscation. In this session, "Yhptbzznaf Ay" was inserted (id=235498142) and had to be rejected post-insert.

- **Company-domain TLD+root name trap (Aug 11, 2026):** Domains structured as `word1.word2` where `word2` is both a gTLD AND a word that completes a company name produce brand names via domain extraction. E.g., `gecko.security` → "Gecko Security" passed `plausible_name()` because neither "Gecko" nor "Security" was in BRAND_WORDS. Similarly, `company.safety`, `app.guard`, `data.protect` would all produce brand-like names. Detection: any domain root + TLD combination where the TLD is also a common English noun that forms a recognizable two-word company name. Added `security`, `gecko`, `safety`, `guard`, `protect` to BRAND_WORDS. Also: when the email comes from a YC Launch HN post or similar, the domain is almost certainly a company, not a person. Check the post title for "Launch HN" signals — if present, reject domain-extracted names that look like companies.

- **Name-mismatch check with first-name-only match (Aug 11, 2026 — variant of Aug 10 pitfall):** The Aug 10 fix checks `surname.lower() in author.lower()` when surname isn't in email. But when the surname appears in NEITHER the email NOR the HN/GitHub username (e.g., `jemmyw` → GitHub "Jeremy Wells", email `jeremy@kealabs.co` — "Wells" not in "jemmyw" or "kealabs.co"), the check fails. **Relaxation: when GitHub-HN username match is exact AND the GitHub first name matches the email local part, accept the lead.** The triple confirmation (GH=HN username, first name in email, GitHub returns a full two-part name) is strong enough even without surname-in-domain verification. In this session, Jeremy Wells was caught by this — the surname "Wells" appears nowhere but "Jeremy" in the email local part + exact username match confirms identity.

- **Single-brand-word name bypass (Aug 26, third session — CRITICAL):** The original `plausible_name()` check `first.lower() in BRAND_WORDS and last.lower() in BRAND_WORDS` only rejected when BOTH parts matched a brand word. `westwind.innovations@gmail.com` → "Westwind Innovations" passed because only "Innovations" (not "Westwind") was in BRAND_WORDS. **Fix: reject if EITHER part is in BRAND_WORDS — `if first.lower() in BRAND_WORDS or last.lower() in BRAND_WORDS: return False`.** Added `westwind`, `west`, `wind` to BRAND_WORDS for future coverage.

- **`hn_` prefix throwaway trap (Aug 26, third session):** Emails where the local part starts with `hn_` or `hn-` (e.g., `hn_serf@gmx.com`) are HN-specific throwaway aliases — the user created a dedicated email just for their HN profile. Detection: in `valid_personal()`, reject immediately if `local.startswith('hn_') or local.startswith('hn-')`. This is distinct from the `local.endswith('hn')` gmail check — `hn_` prefix catches emails on ANY domain, not just gmail. The `hn_serf@gmx.com` case was on gmx.com, which the gmail-only suffix check would have missed.

- **2-char non-common first name from underscore splits (Aug 26, third session):** When `name_from_email()` splits the local part on underscores and produces a 2-char first segment (e.g., `hn_serf` → "Hn" + "Serf"), the 2-char "Hn" is NOT a real first name but passes the basic `len(p) >= 2` check. Detection: in `plausible_name()`, reject any 2-character first name that is NOT in COMMON_FIRST — `if len(first) == 2 and first.lower() not in COMMON_FIRST: return False`. Common 2-char first names (`al`, `jo`, `ed`, `al`) should already be in COMMON_FIRST.

- **Company-brand-as-surname from email local part (Aug 14 cron #3):** In GitHub repo mining, committer emails like `yangbai.xero@gmail.com` split via `name_from_email_local` into "Yangbai Xero" — the company name becomes a fake surname. `xero` was missing from BRAND_WORDS. Added `xero`, `wave`, `quickbooks`, `automattic`, `thoughtworks`, `fintecheando`, `vendo`. Pattern to watch: `firstname.company@` = employee/job alias, not a surname.
- **`.ac.in` / foreign-academic student-email gap (Aug 14 cron #3, fix landed cron #6):** `valid_email` blocked `.edu`, `.gov`, `.mil`, `.ac.uk`, `.edu.au` but NOT `.ac.in`, `.ac.nz`, `.edu.mm`, or university HOST patterns with no `.edu`/`.ac` in the domain (e.g. `cs.ubc.ca`, `edu.physics.uoc.gr`). The cron #3 fix note never landed in `credit_scout_v3.py` — cron #6 finally applied it: block `.ac.in`/`.ac.nz`, any `.edu.`/`edu.` domain segment, and known no-`.edu` university hosts (`*.ubc.ca`). Recurring lesson: **when you write "extend the block" in a cycle report, verify the change actually landed in the script next cycle — report notes are not code.**
- **GitHub repo-mining name/email mismatch (Aug 14 cron #3):** `credit_scout_github_bank*.py` accept the git author name without cross-checking it against the email, so `Jose Hernandez <alberto@art3ch.solutions>` (name vs email local-part mismatch) passes as clean. The `%an <%ae>` pair is the committer's own config so it's usually the same person — but treat `firstname@othername.company` as low-confidence, not founder-grade.
- **Consonant-only 2-3 char surnames (Aug 14 cron #4):** Git author names like `Ajith Kv`, `Sujan Mv`, `Sama Svm` pass `valid_person_name` because the 2-char gate only applies to FIRST names and the 3-char gate only rejects TLD-like strings. `Kv`/`Mv`/`Svm` are initials/abbreviations, not surnames. Fix: reject 2-3 char last names that have zero vowels (consonant-only), unless in a known-surname allowlist.
- **Bank #26 junk classes (Aug 22 — see references/cycle-aug22-bank26.md):** three new surname traps. (a) **4-char consonant-only surnames** — the vowel gate only checks `len(l) in (2,3)`, so `blvk` (stylized "black") slipped as "Ameenahsan Blvk"; real surnames always carry a vowel/`y`. (b) **dev-handle + country-name surnames** — `arcanedev.maroc@gmail.com` → "Arcanedev Maroc" (handle + Morocco FR). (c) **`lastname.firstname` email-local order swap** — `beckmann.timo@icloud.com` → real name "Timo Beckmann" but `name_from_email_local` splits it reversed (German/Dutch convention); ambiguous, not auto-fixable — post-check grade-2/3 free-mail leads where the first segment looks like a common surname. `blvk`/`arcanedev`/`maroc` added to JUNK_WORDS.
- **Mega-repo `--depth` cap + consonant-only FIRST-name leak (Aug 18 bank #12):** Two bank #12 lessons. (a) `git log` on a `--depth 120` clone returns only ~120 commits — for top-100 mega-repos (n8n, TYPO3, wagtail, windmill, activepieces, LimeSurvey, kmymoney all returned exactly 120 author lines) that's a few days of history whose committers are mostly already in DB via email-dedup, so yield is thin. **Prefer mid-size niche repos over mega-repos for NEW leads.** (b) The consonant-only gate (Aug 14 cron #4) only checks surnames, so a consonant-only FIRST name like `Tky` (tky.saitama@gmail.com) still slips. Also KDE/automation bots use plausible git-author names (`Daemon Script` <scripty@kde.org>) that `BARE_EMAIL_LOCAL` won't catch — add `scripty`/`nightly`/`jenkins`/`buildbot`/`l10n` to JUNK_WORDS and consider a first-name vowel gate (`any(c in 'aeiou' for c in first)`) for 3+ char first names.
- **Bare `Auto` prefix = bot (Aug 14 cron #4):** `Auto Walle <auto@sinanmohd.com>` — `auto` is an automation/bot signal, not a first name. Add `auto` to the BOT/automation token set (alongside `bot`, `agent`, `cursor`, `copilot`).
- **Role-word surnames (Aug 14 cron #4):** `Batka Officials` (officials), `Freescout Helpdesk` (helpdesk) — role/org descriptors used as surnames. Add `officials`, `helpdesk` to BRAND_WORDS.
- **Foreign garbage-word surnames (Aug 14 cron #4):** `Simondoll Studium` — `Studium` is German for "study". Add `studium` to JUNK_WORDS.
- **COMPANY-FIRST git-author name trap (Aug 14 cron #6):** Some repos set the git author name to `CompanyName First Last` (e.g. `Eevolution Perez`, `Openup Bouissa` from `e-evolution.com` / `openup`). `valid_person_name` passes because the company word is a plausible alpha token. Detection in `credit_scout_github_bank6.py`: `company_first_guard()` — when the git name's first word equals the email domain root (≥4 chars, hyphen/underscore stripped), prefer `name_from_email_local(email)` over the raw git name. 3 records corrected this cycle (`Eevolution Perez`→Victor Perez, `Eevolution Gomez`→Oscar Gomez, `Openup Bouissa`→Sylvie Bouissa).
- **`company_first_guard` gap — short-initial / provider-domain emails (Aug 21 bank #21):** The guard above only fires when the git name's FIRST word equals the email domain root. It misses two patterns that then insert `CompanyName`-as-first-name junk: (a) short-initial local part on a company domain — `Lunextlabs Tobi <tp@lunextlabs.de>` (local `tp` yields no name → `name_from_email_local` returns None → falls back to the raw git name); (b) company-word first name on a PROVIDER domain — `Decindustrie Dsi <decindustrie.dsi@gmail.com>` (domain root `gmail` ≠ `decindustrie` → guard skips entirely). Band-aid: add the offending company word to `BRAND_WORDS` (done: `lunextlabs`, `decindustrie`). Durable fix for future banks: reject any git name whose first word (a) equals the email domain root, OR (b) is >8 chars AND the email sits on a known provider domain with no name-bearing local part. Both are `CompanyName`-as-first-name with zero human identity signal.
- **Private/renamed repos fail with an auth prompt, not a 404 (Aug 14 cron #6):** Cloning a repo that's been deleted/renamed/made-private returns `could not read Username for 'https://github.com'` (git prompts for credentials on a nonexistent repo) rather than a clean 404. Treat that error as "repo gone — retire from future banks", not a transient network failure. 6 of 21 repos in bank #6 died this way (loftorbital/opencorporates, docassemble/docassemble, openlawlibrary/openlaw-ca, gnukhata/gnukhata, odoo-community/manufacture, openacalendar/openacalendar). Bank #13 added 3 more: `easyappointments/easyappointments`, `civicrm/civicrm`, `monica-hq/monica`.

- **First-name vowel gate must count `aeiou` only, NOT `y` (Aug 18 bank #13 — CRITICAL):** When rejecting consonant-only 3+ char first names, `any(c in 'aeiouy' for c in first)` lets `y`-containing initialisms straight through (`Tky`, `Ytx`). The bank #12 lesson explicitly said "aeiou" but bank #13's first cut mistakenly used "aeiouy" — and only its own post-run ad-hoc verification caught it (manual review would have missed it, since `Tky` was simultaneously being rejected by v3's `JUNK_WORDS`, masking the gate bug). **Use `aeiou` only.** Tradeoff: rare pure-`y` names (`Lynn`/`Brynn`/`Gwyn`) now get rejected too — acceptable vs. admitting consonant-cluster garbage. Reuse `first_name_vowel_ok()` from `credit_scout_github_bank13.py`; do NOT re-derive it inline and silently re-add `y`.

- **Weblate / translation-alias emails (Aug 18 bank #13):** `pere-weblate@…`, `wablate@…` (=weblate), `hwlate@…` (=weblate), `sahtor.weblate@…`, `+weblate`, `weblate.` prefix, bare `weblate@`, `*.openstreetmap@`, and `localizer_*@` are translation-platform aliases, not primary contact emails — but the person's git-author name is real, so they sail past name checks. None of `weblate`/`wablate`/`hwlate`/`localizer` are in `BOT_LOCAL_SUFFIX` or `BARE_EMAIL_LOCAL`. Add them (and a substring check for `weblate`) to bot/role detection in future banks.

- **Foreign university domains keep slipping (Aug 18 bank #13):** The `.edu`/`.gov`/`.mil`/`.ac.uk`/`.edu.au`/`.ac.in`/`.ac.nz`/`.ubc.ca` blocks miss student addresses like `mail.utoronto.ca`, `uni-muenster.de`, `uudoon.in`. Watch for `uni-`/`u-` second-level domains, `.edu.`/`edu.` segments, and grow a known-host watchlist (`utoronto.ca`, `uni-muenster.de`, `uudoon.in`). These are students, not business owners.

- **Pseudonym git-author display names (Aug 18 bank #13):** `Bruce Wayne <konapala.pawan.kumar@gmail.com>` passes `valid_person_name` (both words are plausible) but the display name has zero connection to the email — the real person is "Pawan Kumar Konapala". When the git name's surname is absent from the email local-part AND domain, flag it as a name/email mismatch (reuse the mismatch-check idea) rather than trusting the display name blindly.

- **Name/email mismatch guard gap when `name_from_email_local` returns None (Aug 19 bank #15):** The pseudonym guard (bank #13 "Bruce Wayne" fix) only fires when `name_from_email_local` returns a *different* full name. When the email local-part surname segment is non-alpha (e.g. `anthony.kek21@gmail.com` → `kek21` has a digit, so the segment is filtered and the function returns None), the guard is skipped and the display name is trusted blindly — `Adam Cool` inserted with zero surname trace in the email. **Tighten: when the email local part carries a digit-bearing surname segment, distrust the git display name and prefer `name_from_email_local`/skip.**

- **Provider-domain `.` split fabricates role/English-noun surnames (Aug 19 bank #15):** `name_from_email_local` splits the local part on `.` and treats the second segment as a surname even when it's a common English noun not yet in JUNK_WORDS — `konstantin.photo@gmx.com` → "Konstantin Photo", `evangelinedrink@msn.com` (no dot) → "Evangeline Drink" via a prefix split. Same class as bank #14's "Charlie Root" and bank #13's "Localizer Russian". Keep growing JUNK_WORDS; the durable fix is a dedicated "surname must not be a common English noun" stoplist, not one-off word adds.

- **Single-maintainer repos yield thin (Aug 19 bank #15):** Main-Street niches returned many single-maintainer pet projects (laundry=4, Barber-Booking-App=9, GYM-One=72 author lines) whose net yield is near-zero. The bulk of bank #15's 103 leads came from just 3 established community repos (OtripleS 5906, qloapps 5726, wger 4097 author lines). **Sweet spot = established community repos (hundreds-to-few-thousand authors); avoid both top-100 mega-repos (junk flood, bank #12/#14) AND single-maintainer repos (thin yield).**

- **Engineer-title `Eng` prefix + shared-instance accounts (Aug 21 bank #20):** Two new junk classes in OCA vertical repos. (a) Egyptian/South-Asian integrators set git-author names like `Eng Eslam` (email `eng.eslam.a.y@gmail.com`) where `Eng` = the "Engineer" honorific, not a first name — `eng` added to JUNK_WORDS (note: `Eng` is also a legit Chinese/Malaysian surname; acceptable low-cost false-negative in the integrator pool). (b) `Vauxoo Server <instancia@vauxoo.com>` — `instancia` (ES/PT for "instance") is a shared/CI account whose human-looking git name fabricated a `Server` surname; `instancia`/`server` added to JUNK_WORDS and `vauxoo`/`gooderp` (GoodERP product-as-first-name) to BRAND_WORDS.
- **All-uppercase acronym first names (Aug 21 bank #22):** Git authors like `ESG Hendry <esg.hendry@gmail.com>` pass the first-name vowel gate because `ESG` contains `e`, but `ESG` is an initialism, not a name. Detection: reject a 3-letter all-uppercase first name that isn't in COMMON_FIRST — `if first.isupper() and len(first) == 3 and first.lower() not in COMMON_FIRST: return False`. Same class as `A.K.M.` and `Eng`.
- **Noun/pseudonym surnames slip past JUNK_WORDS (Aug 21 bank #22):** `Dark Assazi` (`dark` = pseudonym prefix), `dimon daemon` (`daemon`), `Ethan Horseshoe` (`horseshoe`), `Chiraq Bookstore` (`bookstore` = company word). These pass `valid_person_name` because the noun isn't yet in JUNK_WORDS/BRAND_WORDS. Add `dark`, `daemon`, `horseshoe`, `bookstore` to JUNK_WORDS (and `chiraq` to BRAND_WORDS). Recurring pattern: each non-OCA bank surfaces 2-3 new junk words — add them at cycle end, same as the OCA banks.

## Domain-Based Name Extraction (PRIMARY — Aug 14+)

**As of Aug 14, 2026, direct HN→GitHub username matching hit 0% (0/7 leads).** The pool of HN users whose usernames match GitHub accounts is thoroughly tapped. Domain-based extraction from email addresses is now the PRIMARY recovery method, not a fallback.

### The `name_from_email_v3()` Technique (Aug 7, 2026 — v3 replaces broken v1)

The original `name_from_email()` had three critical bugs: (1) only used the FIRST domain part (`domain_root = domain.split('.')[0]`), missing multi-part names in `jacques.chester.id.au`; (2) CamelCase regex `[A-Z][a-z]+` fails on all-lowercase strings like `chrissterling`; (3) no handling for TLDs embedded in local parts (`abhilash.kantamneni.us@...`). **Use v3 below — it fixes all three.**

```python
TLDS = {'com','net','org','io','co','me','us','uk','au','dk','de','ai','in',
        'id','ca','nz','fr','nl','se','no','fi','ch','at','be','es','it','pt',
        'ie','is','mx','br','jp','kr','sg','hk','tw','cn','ru','pl','ua','cz',
        'sk','hu','ro','bg','hr','si','ee','lv','lt','gr','tr','il','za',
        # gTLDs that commonly appear as domain parts — must strip to avoid
        # false surnames (e.g., erica.biz → "Erica Biz" when .biz is TLD)
        'biz','info','pro','name','mobi','tel','blog','shop','store','app',
        'dev','news','xyz','club','online','site','website','space','tech',
        'design','guru','today','work','life','world','run','city','company',
        'email','finance','fund','funding','capital','loan','credit','money',
        # Extended ccTLDs from Aug 7c5
        'vc','st','im','sh','to','tv','ly','fm','am','gg','je','gs','tc',
        'vg','cx','cc','ws','nu','tk','cf','ga','ml','gq',
        # Aug 19 expansions — education, government, fediverse, org TLDs
        'edu','gov','mil','exchange','social','cloud','page','academy',
        'network','digital','energy','global','international','institute',
        "systems","solutions","ventures","community","center","foundation",
        "partners","holdings","enterprises","services","crafted","works","fuel",
        "party","horse","ink"}

BRAND_WORDS = {"media","innovations","solutions","studios","group","labs",
    "digital","creative","design","studio","agency","company","technologies",
    "systems","services","ventures","capital","partners","consulting",
    "marketing","productions","software","inc","llc","corp","ltd","co",
    "exchange","cloud","network","international","institute","foundation",
    "holdings","enterprises","academy","center","community","energy","global","page",
    # Aug 26 2026 second session: domain-root-as-surname traps
    "gentrace","tinfoil","judicata","ceejayoz","aircada","breakrs",
    "agfunder","aidscholar","kotsf","tymar",
    "westwind","west","wind","block","crafted","works","fuel",
    # Aug 11, 2026: company-domain TLD+root name traps
    "security","gecko","safety","guard","protect","front","end","house"}

COMMON_FIRST = {"chris","mike","michael","john","david","james","robert","daniel",
    "paul","mark","steve","steven","andrew","kevin","brian","jason","matthew",
    "ryan","scott","eric","tom","thomas","peter","richard","william","joseph",
    "charles","george","edward","frank","harry","henry","sam","samuel","alex",
    "ben","benjamin","greg","gregory","nick","nicholas","jon","jonathan","josh",
    "joshua","adam","alan","patrick","jeff","jeffrey","tim","timothy","tony",
    "anthony","jim","bob","joe","jack","jacob","max","ian","iain","simon","phil","rick",
    # Aug 19 extended set — longer names and short names for local-part extraction
    "jeffrey","duncan","alexander","lawrence","stephen","martin","nathaniel",
    "sebastian","ted","ed","ken","neil","craig","rob","curt","guy","dean",
    "ross","andy","shaun","bill","fred","carl","doug","ray","larry","bruce",
    "dan","matt","nathan","aaron","kyle","justin","brandon","sean","ethan",
    "zach","cody","dustin","travis","gabe","jimmy","scott","tommy","jeremy","victor","eugene"}

def name_from_email_v3(email):
    local = email.split('@')[0].lower()
    domain = email.split('@')[1].lower()
    domain_parts = domain.split('.')
    # Strip TLDs to get clean name-bearing parts
    clean_parts = [p for p in domain_parts if p.lower() not in TLDS and len(p) >= 2]
    
    # Case 1 (PRIORITY): Email local part first.last or first_last
    # Always try this FIRST — it's the strongest signal.
    # Skip parts that look like TLDs (e.g., abhilash.kantamneni.us → skip 'us')
    for sep in ['.', '_', '-']:
        parts = local.split(sep)
        name_parts = [p for p in parts if p.isalpha() and len(p) >= 2 and p.lower() not in TLDS]
        if len(name_parts) >= 2:
            return name_parts[0].capitalize(), name_parts[-1].capitalize()
    
    # Case 2: Multiple clean domain parts → they ARE first.last
    # (e.g., jacques.chester.id.au → clean_parts = ['jacques','chester'])
    if len(clean_parts) >= 2:
        name_parts = [p for p in clean_parts if p.lower() not in BRAND_WORDS]
        if len(name_parts) >= 2:
            return name_parts[0].capitalize(), name_parts[-1].capitalize()
    
    # Case 3: Single clean part — try splitting
    if clean_parts:
        root = clean_parts[0]
        
        # Try hyphen/underscore split
        for sep in ['-', '_']:
            parts = root.split(sep)
            name_parts = [p for p in parts if p.isalpha() and len(p) >= 2]
            if len(name_parts) >= 2:
                return name_parts[0].capitalize(), name_parts[-1].capitalize()
        
        # Common first-name prefix matching (chrissterling → Chris Sterling)
        root_lower = root.lower()
        for fn in sorted(COMMON_FIRST, key=len, reverse=True):
            if root_lower.startswith(fn) and len(root_lower) > len(fn) + 1:
                remainder = root_lower[len(fn):]
                if len(remainder) >= 2:
                    return fn.capitalize(), remainder.capitalize()
        
        # CamelCase split (only works on mixed-case)
        camel_words = re.findall(r'[A-Z][a-z]+', root)
        if len(camel_words) >= 2:
            return camel_words[0], camel_words[-1]
        
        # Mc/Mac prefix → single surname, can't derive first name
        # Return None — caller must use GitHub or skip
    
    return None, None
```

**When to use domain-based extraction directly (skip GitHub):**
1. GitHub returns nothing for ALL derivations (author username, email local part, domain root, first-initial+lastname)
2. The email domain clearly contains a first+last name pattern (e.g., `jacques.chester.id.au` → "Jacques Chester", `chrissterling.me` → "Chris Sterling", `stevenshack.com` → "Steven Shack")
3. The email local part follows `firstname.lastname` or `firstname_lastname` (e.g., `paul.houle@ontology2.com` → "Paul Houle")

**Aug 7, 2026 proof (v3):** 9 of 12 leads recovered via domain extraction, 3 via GitHub. v3 correctly handled: `jacques.chester.id.au` (multi-part domain), `chrissterling.me` (lowercase prefix split), `bryan@larsen.st` (local-part + domain fix), `steven@stevenshack.com` (prefix split).

**Still apply name-mismatch check:** Even with domain-based names, verify the surname appears somewhere in the email or domain. If `max@maxkle.in` → GitHub says "Max Johnson" but domain says "klein", skip it — GitHub overrides domain extraction when they conflict.

### name_from_email_v4 (local-part prefix extraction)

v4 extends v3 with **Case 4**: common-first prefix extraction on KNOWN email-provider domains (gmail/outlook/proton/etc.) when the local part has no separators. Current implementation lives in `credit_scout_v3.py` (`name_from_email_local`). Durable rules: only attempt Case 4 on provider domains (never custom domains — the domain root is a stronger signal); strip trailing digits first (`jeffreyrogers27` → `jeffreyrogers`); require the remainder to carry ≥2 vowels/`y`, else you get garbage (`tommyqh@gmail.com` → "Tom Myqh" rejected).

## Second-Pass Recovery (Salvaging GH-404 Leads)

After the primary cross-reference pass, 5–8 leads often remain in GH-404 state. A second pass targeting these with alternative GitHub username derivations can recover 1–3 extra leads per session (Aug 7 recovered 2: Corey Sterling via `csterling`, Sam Smoot via `sam`).

### Derivations to try (in order):
1. **First-name-only**: `sam@mylaterbase.com` → GitHub user `sam`
2. **First-initial+lastname**: `chris@chrissterling.me` → GitHub user `csterling`
3. **Email local part**: `jon@licq.org` → GitHub user `jon`
4. **Domain root as username**: `doug@gentrace.ai` → GitHub user `gentrace`

### Second-pass flow:
```python
# For each GH-404 author with a valid email:
# 1. Try author username on GitHub (already failed in primary pass)
# 2. Try derivations from email local part and domain
# 3. Check DB before inserting (SELECT by first_name + last_name)
# 4. Apply name-mismatch check on any match
# 5. Insert if all checks pass
```

**Pitfall:** Some derivations match DIFFERENT people with the same first name. E.g., `simon` matched "Simon Lelievre" but the lead was from `simon_acca` with `hi@xplorh.com` — clearly not the same person. Always cross-check: does the GitHub name's domain, bio, or location hint at the same person? If the email domain and GitHub profile show no connection, skip it.
