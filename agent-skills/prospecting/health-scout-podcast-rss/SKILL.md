---
name: health-scout-podcast-rss
title: Health Scout — Multi-Source Prospecting
description: Use when searching Apple Podcasts RSS for health prospects.
version: 2.4.1
author: Brian
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Health Scout — Multi‑Source Prospecting

## When to use
Use this skill to find fresh health‑interested prospects (people discussing blood sugar, GLP‑1, Ozempic, inflammation, metabolic health) across **all available free sources**. The skill covers Apple Podcasts RSS (primary), GitHub commit emails, and YouTube comment scraping. Reddit, Twitter/X, and health forums are **blocked in cron mode** — do not attempt them; see `health-forum-access-techniques` for the documented block list.

## Why this works
Podcast hosts often include a verification email in their RSS (Apple Podcasts Connect requires a verification email). That email is usually a personal or professional address, making it a high‑quality lead. Combining a topical search with RSS extraction yields recent, active voices in the health niche. GitHub and YouTube provide complementary channels for names + emails.

## Source availability (cron mode)
| Source | Status | Skill |
|--------|--------|-------|
| Apple Podcasts RSS | ✅ Working | This skill (primary) |
| GitHub commits | ✅ Working | `health-scout-github` |
| YouTube comments | ✅ Working | `health-scout-youtube` |
| Reddit | ❌ Login wall | — |
| Twitter/X | ❌ Rate‑limited | — |
| Health forums | ❌ Cloudflare bot detection | — |
| Web search | ⚠️ Poor quality | — |

## Step‑by‑step workflow

### 1. Search Apple Podcasts (primary source)
Call the iTunes Search API:  
`https://itunes.apple.com/search?term=<URL-encoded query>&media=podcast&limit=5`

**Recommended queries:**
- `"Ozempic weight loss doctor podcast"`
- `"semaglutide type 2 diabetes podcast"`
- `"GLP-1 inflammation connection podcast"`
- `"blood sugar management podcast"`

### 2. Parse results
For each result, collect:
- `artistName` (possible host name)
- `feedUrl` (the RSS URL)

### 3. Fetch and parse the RSS feed
- GET the `feedUrl` (timeout 15 s, UA HealthScout/3.0)
- Extract all email addresses via regex: `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}`
- Also capture `<podcast:txt purpose="verify">` tags – these are verification emails supplied by the podcaster

### 4. Extract a clean name
- Strip credentials (Dr., MD, PhD, RN, etc.) and honorifics
- Keep only the first two alphabetic tokens that match `^[A-Z][a-zA-Z-]+$`
- Reject tokens that are stop‑words (e.g., "Podcast", "Show", "Media", "Health", "Club", "Inc", "LLC", "Production")

### 5. Validate emails
- Must match the same regex and have a valid TLD
- Reject known noise patterns: `.png`, `.jpg`, `@image`, `noreply`, `no-reply`, `sentry`, `wixpress`, `example`, `wordpress`, `mailgun`, `git`, `bot`, `user`, `image`, `file`, `asset`, `logo`, `admin`, `support`, `contact`, `info`, `press`, `careers`, `sales`, `marketing`, `editor`, `podcast`, `feedback`, `hello`, `booking`, `webmaster`, `media`, `customercare`, `questions`, `office`, `assistance`, `customerservice`, `show`, `reply`
- Reject emails from known podcast‑hosting verification domains: `acast.com`, `anchor.fm`, `megaphone.fm`, `schedulr.co`, `blubrry.com`, `libsyn.com`
- Reject if the local‑part (before `@`) is in a block list (`noreply`, `sentry`, `wixpress`, `stagheaddesigns`, `asset-`, `googleapis`, `cloudflare`, etc.)

### 6. Validate names
- First and last must each be ≥ 2 letters, start with a capital, contain only letters, hyphen, or apostrophe
- Reject if either matches a known false name list (time zones, countries, asset names, "Contact Us", "Right Arrow", etc.)
- Reject if the lower‑cased first or last appears in a stop‑word set (see Pitfalls section)

### 7. De‑duplicate
- Check `people.emails` for an existing exact‑match email (case‑insensitive)
- Check `people.people` for an exact‑match on `first_name` and `last_name` (case‑insensitive)
- Skip if either exists

### 8. Insert into the ecosystem (Brian's pattern)
```sql
INSERT INTO people.people (first_name,last_name,source,tags,status,primary_email,extra_data)
VALUES ('<First>','<Last>','health-scout',
        ARRAY['health','glp1','metabolic','blood_sugar','inflammation'],
        'new','<email>',
        '{"source_url":"<feedUrl>","topic":"GLP-1/metabolic health","scraped_at":"<ISO-8601>","method":"apple-podcasts-rss","search_term":"<query>"}'::jsonb)
RETURNING id;
```
```sql
INSERT INTO people.emails (person_id,email,source)
VALUES (<id>,'<email>','health-scout')
ON CONFLICT DO NOTHING;
```
Commit.

### 9. Rate‑limit & courtesy
- Sleep 0.3 s between API calls
- Sleep 0.2 s between email extractions for the same feed
- Respect Apple's usage limits

## Pitfalls & failure modes
- **Junk names**: Many feeds return "Podcast", "Show", "Network", "Media", "Health", "Club", "Inc", "LLC" as the artistName. The name-validation step must reject these.
- **Noise emails**: Verification emails often come from `noreply@acast.com` or similar; these must be filtered out.
- **Missing verification tag**: Not all RSS feeds include `<podcast:txt purpose="verify">`; fallback to scanning the whole feed for emails.
- **Duplicate leads**: The same host may appear in multiple searches; dedupe on email and name before insert.
- **Non-personal emails**: Addresses like `info@`, `hello@`, `support@` are often generic; prefer addresses that look like a person (first.last@..., firstinitiallastname@...).
- **Same-day saturation (CRITICAL — Sep 20 2026)**: Apple Podcasts niche terms can saturate WITHIN A SINGLE DAY. On Sep 20, early cron found 10 verified leads from 10 fresh niche terms. Late cron (same day, same terms) found **0 quality leads** — all garbage (single-word names, corporate entities, RSS artifacts). **Do not assume terms that worked earlier in the day will still work later. After each cron run, the fresh-term pool shrinks. If a run produces 0 quality from 10 fresh terms, the terms are exhausted for the day — do NOT retry with permutations.**
- **HN→GitHub DEAD for health queries (confirmed Sep 17-18-20)**: HN Show HN → GitHub commit email extraction yields 0% for ALL health/wellness/GLP-1 queries. HTTP 422 universal. Do not allocate time to this channel without Brian's approval. See `health-forum-access-techniques` Saturation Exit Protocol.
- **YouTube Data API unavailable without API key**: In cron mode, YouTube API returns 403 without a valid key. Do not allocate time to YouTube prospecting without an API key.

## Same-Day Saturation Pattern (Sep 20 2026)

```
Early cron session: 10 fresh niche terms → 49 raw → 10 verified leads (~80% garbage rate)
Late cron session:  10 same niche terms → 0 quality leads (all garbage)
Next day: different 10 niche terms → fresh leads possible
```

**Implication**: Fresh niche term results are NOT durable across the same day. Each cron run must assume the term pool may have shrunk. After 2+ consecutive sessions of 0 quality from fresh terms, trigger Exit Protocol (see `health-forum-access-techniques`).

## Example output (verified)
Running the skill with the four queries above produced the following high-quality leads (IDs from the people_unified DB on 2026-09-16):
- 290551379 | Ana McKenna | ana@ana-mckenna.com
- 290551374 | Dr LifeWellMD | drkumar@lifewellmd.com
- 290551373 | Elizabeth McGann | e@elizabethmcgann.com
- 290551363 | TaShawn Davis | tashawndavisrn@gmail.com
- 290549609 | Louise Adams | louise@untrapped.com.au
- 288816308 | April King | aprilkingbodyhacks@gmail.com
- 288812771 | Esther Yunkin | yunkin@mac.com
- 288812769 | Elizabeth McGann | e@elizabethmcgann.com
- 288812689 | Taylor McD | taylormaemcdd@gmail.com
- 288766509 | Campbell Clinic | kyle@podcircle.com

## References
- Apple Podcasts Search API: https://affiliate.itunes.apple.com/resources/documentation/itunes-store-web-service-search-api/
- Podcast RSS namespace: https://help.apple.com/itc/podcasts_connect/#/itcb54353396
- Example verification tag: `<podcast:txt purpose="verify">verification@example.com</podcast:txt>`

## Related skills
- `health-scout-github` – prospecting via GitHub commit emails.
- `health-scout-youtube` – prospecting via YouTube comment scraping.
- `health-forum-access-techniques` – forum‑based prospecting (Reddit/Twitter/forums are blocked in cron mode).

## Scripts (reference implementations)
- `scripts/health_scout_final_targeted.py` – final, quality-focused version used for the run above
- `scripts/health_scout_batch3.py` – Apple Podcasts prototype

## Session reference
- `references/session-2026-09-16-health-scout.md` — Session-specific detail: source availability, verified leads, junk patterns, DB verification query, and lessons learned.
- `references/health-scout-session-sep16-fresh-run.md` — Sep 16 extended 20-term run under `health-scout-youtube` skill: 5 new leads via Apple Podcasts + psql-direct. Documents psycopg2-timeout pitfall in cron mode (use psql -h 127.0.0.1 with PGPASSWORD instead) and extended term list.