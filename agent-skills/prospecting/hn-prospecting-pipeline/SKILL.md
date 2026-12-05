---
name: hn-prospecting-pipeline
description: HN Algolia + GitHub commit email extraction for prospecting.
tags: ["prospecting", "hacker-news", "github", "credit-scout"]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# HN Prospecting Pipeline — Show HN → GitHub Commit Email Extraction

## Core Principle

When social platforms are dead (Reddit 403, Twitter 401) and HN Algolia comment-phrase search is saturated, the primary prospecting method is:

1. **Discover founder authors** via HN Algolia REST API (Show HN stories)
2. **Extract contact info** via GitHub commit email (PRIMARY, rate-limited) and HN Firebase about-field (SECONDARY, free)
3. **Validate, dedup, and insert** into people_unified

> **Workflow order (Sep 18, 2026):** HN about-field FIRST (fast, free, no rate limit) → GitHub commit email SECONDARY (rate-limited, higher yield on established founders). Try both. If HN about-field returns nothing after ~30 profiles, pivot fully to GitHub.

## Anti-Duplicate Date Window Strategy (CRITICAL)

**The single most important tactic**: Always use a TIGHT date window on HN Algolia queries. A broad filter (`created_at_i>1700000000`, Sep 2023+) rediscovers the same 47-100% of authors every cycle, wasting API budget on duplicates.

**Rule**: Set `numericFilters` to `created_at_i>{90_days_before_today}`. Recalculate each cycle.

**Empirical proof (Sep 18, 2026)**:
- Broad filter → 100% duplicate rate (0 net-new from 14 candidates)
- 90-day filter (`created_at_i>1759305600`) → 0% duplicate rate (11/11 net-new)

## Source Hierarchy

| Priority | Source | Yield | Notes |
|----------|--------|-------|-------|
| **1** | **GitHub commit search** | **4-7% on HN founders (Sep 18)** | Rate-limited: 10 req/min, 60 req/hr total. PRIMARY on established HN founders. Yield fluctuates wildly (0.1%–56% across sessions — see `references/sep17-clean-email-bug.md`). |
| 2 | HN about-field (Firebase API) | 0.3% (Sep 17-18), **0% net-new at mature scale (Sep 19 confirmed — 0 emails from 48 HN options authors)** | Free, fast. Fails on authors <60 days old. Declining — saturated at 15,600+ forex-scout records. For mature niches, do NOT gate pipeline on about-field. |
   | **KEYBASE PGP (NEW — Sep 19):** When HN about-field contains a `https://keybase.io/{handle}` URL, scrape the PGP key at `https://keybase.io/{handle}/key.asc` for real name + email. High yield — yielded Max Krieger (themaxtis@gmail.com) on Sep 19. See `ai-lead-scout-github` skill Step 6 for full method. | Free, fast. Check after about-field returns URLs but no emails. |
| 3 | HN Algolia REST API for author discovery | N/A (author discovery only) | Use tight date window |
| ❌ | Reddit | 403 IP-blocked | Dead — do not retry |
| ❌ | Twitter v2 | 401 no bearer token | Dead — do not retry |
| ❌ | HN comment-phrase search | 0 results (15+ query sets) | FULLY SATURATED (Sep 17-18 confirmed) |

> **Source role flip (Sep 18, 2026):** GitHub commit email is now PRIMARY (4-7% yield on HN founders). HN about-field dropped to 0.3% across Sep 17-18. Both must be checked each cycle — GitHub yield fluctuates wildly and may drop in future sessions.

> **Platform status (Sep 18, 2026):** Reddit (403 IP-blocked), Twitter v2 (401 no bearer token), YouTube, Quora: all DEAD for individual prospecting. HN Algolia is the only working platform for author discovery. Do not waste time on dead platforms for email extraction — HN + GitHub is the sole viable pipeline.

> **HN Algolia `story_text` (Sep 15+):** Often empty for AI posts. Use HN Algolia ONLY for author username discovery, then resolve via GitHub. Do not expect to extract emails from story_text field.

## HN About-Field Reality Check

- **Established HN authors** (karma >500, 6+ months old): about-field often has email + real name. Yield 2-7% in early cycles, now ~0.5% at mature scale (Sep 18-19: still 1+ net-new per 164 checks). NEVER skip — it's free and takes 10 min. Saturated at 15,600+ records.
- **Fresh HN authors** (<90 days): about-field almost always empty. Yield ~0%. Skip directly to GitHub commit extraction.
- **⚠️ HN API EMPTY NAMES PERSISTENT** (Sep 16-20+, 5+ sessions): The HN Algolia user API always returns `"name": ""`. Do NOT expect names from HN profiles. Resolve via GitHub User API or email local-part derivation instead.

## GitHub Commit Extraction for HN Founders

When HN about-field fails (fresh authors), pivot to `https://api.github.com/search/commits?q=author:{hn_handle}&per_page=5`.

Key gotchas:
- GitHub rate limit: 10 req/min for search/commits, 60 req/hr total. 7-second sleep between calls.
- Use `Accept: application/vnd.github.cloak-preview` header.
- Parse name from email local-part (firstname.lastname@ → Firstname Lastname).
- If git author name is a single word, derive last name from email local part.

### GitHub search/commits API BREAKING CHANGE (Sep 18+): 422 on pure qualifiers
The `search/commits` endpoint now rejects pure qualifier queries like `q=author:HANDLE` or `q=user:HANDLE` with HTTP 422:
```
{"message":"Validation Failed","errors":[{"message":"Search text is required when searching commits. Searches that use qualifiers only are not allowed."}]}
```
**This affects ALL HN handles, not just the ones listed above.** The old `q=author:HANDLE` pattern that worked Sep 17 and earlier no longer works.
**Fixes (use any):**
1. Compound query: `q=user:HANDLE+language:python` (adds required search text)
2. Direct repo path: `/repos/:owner/:repo/commits` (no auth needed, 5 req/min, most reliable)
3. User profile → repos → commits: `GET /users/{handle}` then `GET /users/{handle}/repos` then `GET /repos/{owner}/{repo}/commits`

### HN Handles Returning HTTP 422 (SKIP — Do NOT Retry)
Some HN usernames also return 422 on `search/commits` even with compound queries (underscores, unusual capitalization). Confirmed failures (Sep 18): `Rafael_Mauricio`, `bschwartz9`, `mdjanic`, `Skiaplich`, `Mert_Predicts`, `Ivan_Zhbanov`. Skip these for commit extraction; try `/users/{handle}` directly.

### HN Handles Returning HTTP 404 on GitHub User API = NO GitHub Account (Sep 19 2026)
When `/users/{handle}` returns 404, the HN author **has no GitHub profile**. This is NOT a rate limit — it means the username simply doesn't exist on GitHub. These founders are contactless unless their HN story URL points to a website with discoverable contact info. **Confirmed for options niche (Sep 19):** `bern4444`, `codenameaustin`, `sexy_year`, `westonplatter0`, `spartanJ`, `jaysonramirez`, `nileshkumar`, `shubham0501`, `hustleandkill`, `pierrecdn`, `khang` — all HN Show HN authors with NO GitHub presence. Do NOT retry 404s. Pivot to website scraping via `urllib.request.Request()` (cron-safe) at `/about`, `/contact`, or footer pages, or flag as contactless. If 2+ consecutive HN founders in a batch return 404, the niche HN-to-GitHub mapping is broken — skip GitHub and try HN Algolia comment search for email phrases or pivot to a different source entirely. See `options-trading-scout` skill for the full contactless protocol.

### HN About-Field HTML Entities
HN Firebase about-fields may contain HTML-encoded URLs: `https://` appears as `https:&#x2F;&#x2F;`. Email regex still works (emails are plain text in the JSON), but URL extraction from about-fields needs HTML entity decoding.

### Batch Size Limit (CRITICAL for Cron)

Each GitHub search/commits call sleeps 7s. At 30 usernames, that's 3.5 minutes — the foreground cron timeout is 600s (10 min). **Max 30 HN usernames per foreground run.** For larger batches (187 usernames in the Sep 17 session), use `terminal(background=True)` and collect results via `process(action='wait')`.

### HN Algolia REST API — Direct Access

The HN Algolia REST API (`https://hn.algolia.com/api/v1/search`) works when called directly via `curl` or `urllib`. **Do NOT use `web_search` for HN** — it returns stale or empty results. The API endpoint itself is live and returns fresh Show HN stories. When `web_search` for HN fails (confirmed Sep 16 2026), always fall back to direct API calls.

### HN Algolia User Profile Endpoint (BROKEN — HTML Form, Not JSON)

`https://hn.algolia.com/api/v1/users/{username}` returns an **HTML form** (not JSON) for many usernames — NOT a 404, NOT JSON data. Browser navigation also fails to extract data. **Treat this endpoint as broken for email/name extraction.**

**Verified Sep 19 2026:** `tchantchov`, `yx_wang`, `sexy_year` all return HTML login/redirect pages from this endpoint. Also `optioneer`, `albertgudl`, `chad_strategic`.

For HN founder email lookups, use these alternatives instead:
1. **Firebase API** (returns about=null, email='' for 100% of tested options founders): `https://hacker-news.firebaseio.com/v0/user/{username}.json` — useful for karma triage only, NOT email extraction
2. **GitHub commit email extraction** from their listed repos (primary method)
3. **Browser navigation** to their HN story → check for Medium/personal blog links with contact info

### HN Algolia API 400 Errors

If HN Algolia returns "400 Bad Request", the `numericFilters` parameter may have URL-encoding issues. Simplify: drop `numericFilters` and filter results client-side by date, or use basic queries like `query=show hn founder&tags=story&hitsPerPage=25` without date filters. Apply date window filtering in Python after fetching.

## Execution Pattern (Cron-Safe)

1. Write Python script to `/tmp/` using write_file
2. Run via `terminal('python3 /tmp/script.py')` — NOT execute_code, NOT python3 -c, NOT heredocs
3. Check `people.emails` for dedup (email-based only, NOT name-based — name lookups time out on 200M+ rows)
4. Insert via subprocess psql (not psycopg2 in cron)
5. Verify both people.people AND people.emails after insert

## psql INSERT RETURNING — Command Tag Pitfall (Sep 17, 2026 — CRITICAL)

**When using subprocess psql with `-t -A` (tuples-only, unaligned) and `INSERT ... RETURNING id;`, the output includes the PostgreSQL command tag on a second line.**

Example: `psql -h host -t -A -c "INSERT INTO people.people (...) VALUES (...) RETURNING id;"` may produce:
```
290658085
INSERT 0 1
```

`.strip()` on the result does NOT fix this — it removes leading/trailing whitespace but the newline between the ID and command tag remains, yielding `"290658085\nINSERT 0 1"`. Using this as a person_id in subsequent INSERT statements causes SQL syntax errors and silent email insert failures.

**Fixes (use any):**
1. **Skip RETURNING entirely**: Run `INSERT` without `RETURNING`, then run a separate `SELECT id FROM table WHERE <unique_key> LIMIT 1` to get the PID. Most reliable.
2. **Take first line only**: `pid = pid_out.strip().split('\n')[0]` — extracts just the ID from the first line.
3. **Use `psql -t -A -q` (quiet mode)**: Suppresses command tags. Test in your environment.
4. **Use a CTE `INSERT ... WHERE NOT EXISTS ... RETURNING id`** in a single transaction — but verify output format matches expectations.

**Lesson learned (Sep 17, 2026)**: 37 person records were inserted without emails because the PID variable contained `290658085\nINSERT 0 1` instead of just the ID. All 35 missing emails were recovered via a separate fix script. Always verify person+email JOINs after bulk inserts.

## Cycle Cadence

Run weekly. Each cycle should find 5-15 net-new prospects with 0% duplicate rate (if date window is tight). If duplicates exceed 50%, the date window is too broad or HN source is saturated — pivot keywords.

## Key References
- `references/blog-scouting-workflow.md` — Blog scouting workflow
- `references/bc-scout-sep18-session.md` — Sep 18 Business Credit Scout empirical data and session notes
- `references/forex-scout-sep17-cycle.md` — Sep 17 Forex Scout cycle: HN broad search + GitHub topic mining results (117 HN authors, 50 repos, 37 net-new prospects)
- `references/session-2026-09-19-forex-scout.md` — Sep 19 Forex Scout: mature niche yield benchmark (322 raw → 6 inserts), HN API empty names persistent across 5+ sessions
- `references/session-2026-09-19-options-scout-hn-github.md` — Sep 19 Options Scout: HN+GitHub hybrid, all platforms dead, 2 net-new from 31 repos
- `references/session-2026-09-19-options-scout-cycle.md` — Sep 19 Options Scout: source status, net-new prospects, key findings
- `business-credit-scout-showhn-github` — Detailed Show HN + GitHub workflow (user-owned)
- `github-commit-email-extraction` — GitHub commit extraction techniques (user-owned)
"""