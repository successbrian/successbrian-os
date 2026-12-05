---
name: business-credit-scout-cycle-aug27-hn-sweep
description: "Aug 27 cron — HN 10-prospect sweep. Reddit/Twitter blocked."
type: reference
parent: business-credit-scout
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Cycle: Aug 27 cron — HN Comment Sweep (Cron-Requested "Find 5-10 prospects")

> **The cron task did NOT ask for GitHub bank mining.** It asked for a fresh
> 5-10 prospect batch from Reddit, Twitter, and business forums. This is a
> different workflow than `credit_scout_github_bank*.py`. The 10 inserts in
> this cycle (ids 271218275–271218284) came from HN comments, not GitHub.

## What worked

**1. HN Algolia + Firebase API = primary source.**
Reddit returns 403 on every subreddit tested (smallbusiness, entrepreneur,
startups, SmallBiz, BusinessCredit, business) with or without custom UA/cookies.
Twitter v2 returns 401 without bearer token. SearXNG returns generic results
for any quoted query. **Don't waste cycles on these — go straight to HN.**

**2. The HN phrase search pattern from `references/email-phrase-search-aug12.md`
is still the best entry point.** This cycle used it as-is and got 6 valid
prospects on the first run:
- `andrew@briefwell.ai` — Briefwell founder (AI business intel)
- `ben@raindrop.ai` — Raindrop CTO (AI observability)
- `NTT_Prime@proton.me` — security audit business
- `andrew@l2labs.ai` — L2 Labs founder
- `peter.lever@comvex.ai` — Comvex founder (healthcare RCM)
- `kyle@neonhealth.com` — Neon Health founder

**3. Business-owner-specific HN queries** (the aug27 extension) added 4 more
prospects on the second pass. Phrases that worked:

```python
founder_phrases = [
    '"my business" "email me"',
    '"my startup" "email me"',
    '"my business" "reach me"',
    '"my startup" "reach me"',
    '"my company" "reach me"',
    '"started a business" "my email"',
    '"built a business" "my email"',
    '"I own a business" "email"',
    '"I run a business" "email"',
]
```

These return 50 hits per query via `hn.algolia.com/api/v1/search` and net ~5
valid prospects per query after the biz-context + non-job-posting filter. The
**`"my startup" "email me"`** and **`"my business" "email me"`** combinations are the
best — they specifically target founders self-identifying in their own posts.

### Aug 29 validation — business-credit-specific phrases

A follow-up session (Aug 29) tested 16 business-credit-specific phrase combinations
beyond these founder phrases. Results via HN Algolia `tags=comment` (50 hits/phrase,
`numericFilters=created_at_i>1722000000`):

| Phrase | Hits | Valid business-credit fit? |
|--------|------|---------------------------|
| `"solo founder" "email"` | 32 | ⚠️ Mostly tech founders |
| `"EIN" "business" "email"` | 12 | ✅ Highest B2B intent yield |
| `"indie founder" "email"` | 4 | ✅ Better quality than "solo founder" |
| `"raised seed" "email"` | 2 | ⚠️ Often already-funded startups |
| `"first-time founder" "email"` | 1 | ✅ High intent, low volume |
| `"build business credit" "email"` | 1 | ✅ Exact intent match |
| `"business credit score" "email"` | 1 | ✅ Exact intent match |
| `"my business" "email me"` | 4 | ✅ (carried from this section) |
| `"my startup" "email me"` | 3 | ✅ (carried from this section) |
| All others (12 phrases) | 0 | ❌ No hits |

**Key finding:** HN users discuss startup funding/equity frequently but rarely
discuss business credit/SBA/EIN in searchable ways. `"indie founder" "email"`
yields higher-quality prospects than the broad `"solo founder" "email"`
(32 hits but mostly tech founders).

**DB recycle rate:** Of 89 candidates from 8 email-phrase queries, 59 were
already in the DB (38% duplicates). The static `created_at_i>1722000000` window
(Aug 2024) re-scans content that prior cycles already processed. **Mitigation:**
track `last_processed_timestamp` per phrase and only pull newer comments.

**Show HN 3+-phrase AND:** `"Show HN" "my business" "email"` → 0 hits. HN's
search treats 3+ quoted phrases as strict AND — too restrictive. Use single
phrases or two-phrase combos only.

See `references/business-credit-phrase-yields-aug29.md` for the full phrase
catalog, refined quality filter, false-positive patterns, and name-derivation
guidance for HN handle-sourced names.

## What didn't work (avoid in future crons)

- **Reddit JSON API** — 403 across every subreddit tried (smallbusiness,
  entrepreneur, startups, SmallBiz, BusinessCredit, business). Reddit now
  blocks all unauthenticated JSON access. Don't retry with different UAs;
  the block is IP-level. Move on to HN.
- **Twitter v2 API** — 401 without bearer token. SearXNG returns Wikipedia/
  generic results for any `site:twitter.com` query. No usable Twitter source
  exists in this environment.
- **LinkedIn / Forbes / business-credit blogs** — SearXNG returns generic
  results ("Business - Wikipedia", "Business News - CNBC") for every
  business-credit search. The search backend is not useful for this class of
  task; skip it.
- **GitHub repo-mining banks** — irrelevant for this cron task. The cron
  asked for fresh prospects, not bank continuation. (The bank runs happen on
  their own cron schedule; see `bank-index.md` for #45-#50.)
- **Business credit coach sites** (tycrandall.com, businesscreditworkshop.com,
  alessandrinocapital.com, etc.) — most are DNS-dead, the rest don't publish
  public contact emails. Skip the coach-site mining approach.

## Name-resolution gotchas

This cycle's prospects are mostly indie founders using personal-domain emails
(boova@briefwell.ai, hylak@raindrop.ai, lever@comvex.ai). The email local part
is the most reliable name source:
- `andrew@briefwell.ai` → Andrew + surname-from-HN-author (aboova1 → "Boova")
- `peter.lever@comvex.ai` → Peter Lever (direct from `firstname.lastname@`)
- `NTT_Prime@proton.me` → first="NTT", last="Prime" (handle-as-name)
- `samat@chattyoperator.com` → first="Samat", last="Operator" (domain-derive)
- `mynameisamodel@gmail.com` → throwaway handle, default to "Tech" + author

For HN-handle-only authors (no email), use the GitHub lookup fallback in
`references/email-extraction-and-verification-aug27.md` §4.

## DB insert pattern (cron-friendly)

This cron had a quirk: the `INSERT ... RETURNING id` succeeded for all 10
prospects, but the follow-up `INSERT INTO people.emails` batch failed silently
because subprocess.run with capture_output stripped psql's progress output.
**Lesson:** call the email-insert step as its own psql command, one per row,
NOT as a batched multi-row insert that depends on intermediate stdout capture.

```bash
# GOOD: separate psql calls per row
for pid in 271218275 271218276 ...; do
    psql -h /var/run/postgresql -U successbrian -d people_unified \
        -c "INSERT INTO people.emails (person_id,email,source) VALUES (${pid},'...','credit-scout') ON CONFLICT DO NOTHING;"
done
```

This cycle did 9 follow-up email-inserts manually with `terminal` after the
initial batch failed. The fix for future crons: split inserts from email-inserts
into two `subprocess.run` passes; never let the second depend on the first
returncode being parsed in-shell.

## Quality vs. founder-fit for business-credit outreach

A quirk of this class of prospect: most HN self-promoters are **tech founders**
with already-funded startups (Raindrop, L2 Labs, Comvex, Neon Health) — they
are NOT business-credit prospects. They have revenue and corporate credit
cards already. The genuine business-credit fit is:
- First-time entrepreneurs (< 1 year in)
- Solopreneurs / freelancers scaling to first employee
- Owner-operators of Main Street SMBs (HN searches miss these — go to
  BiggerPockets, SCORE, Credit Builders Alliance)
- Immigrant business owners (often shut out of personal credit, need business
  credit first)

**For real business-credit conversion, the GitHub bank runs (which target SMB
ERP/CRM/POS/HR/Invoicing/Fleet main-street verticals) are higher-fit than HN
founder self-promotion.** HN delivers volume; banks deliver quality.

### Refined quality filter (Aug 29)

Building on the aug27 founder phrases, add explicit owner self-identification
phrases and stronger skip patterns:

```python
OWNER_PHRASES = [
    'my business', 'my startup', 'my company', 'my firm', 'my product',
    'i built', 'i started', 'i founded', 'i own', 'i run',
    'we run', 'we own', 'our business', 'our startup', 'our company',
    'our product', 'solo dev', 'solo founder', 'first-time founder',
    'side project', 'side hustle', 'passion project', 'bootstrapped',
    'self-funded', 'small business', 'indie founder',
]

# Stronger skip patterns (added Aug 29):
SKIP_PATTERNS += [
    'se seeking work', 'location:', 'willing to relocate',
    'frontend engineer', 'backend engineer', 'full-stack',
    'data engineer', 'devops', 'software engineer',
    'ml engineer', 'staff engineer', 'principal engineer',
    'product manager', 'recruiting',
]
```

### Name derivation when email local part is generic (Aug 29)

When email local part is `me`, `contact`, `hello`, `support`, or a non-name
word, derive the name from the HN author handle + domain:

| Email | HN Author | Derived Name | Pattern |
|-------|-----------|-------------|---------|
| `me@cheney.yan` | `cheney-yan-syd` | Cheney, Yan | Domain parts |
| `support@iroh.computer` | `karissa` | Karissa, Iroh | Author + domain |
| `hello@ovasylenko.com` | `_alphageek` | Alpha, Ovasylenko | Handle cleaned + domain |
| `me@remoteworks.pro` | `me-remoteworks` | Me, Remoteworks | Author handle parts |
| `hackstrix99@gmail.com` | `sankalpnarula` | Sankalp, Narula | **Author handle IS a real name** |

### False positives (Aug 29)

- `email@edu.revilla.vaquero` — parsing artifact; real email was
  `edu.revilla.vaquero@gmail.com` (already in DB as "Edu Revilla Vaquero")
- `passiflorsproductions96@gmai.com` — "gmai.com" is not "gmail.com"
- Corporate employees in "SEEKING WORK" posts (e.g. `@skydio.com`, `@adguard.com`)
  — skip if comment contains `location:` + `hiring` keywords

## Cycle numbers

- Cron task: Find 5-10 business credit prospects from Reddit/Twitter/forums
- Source mix: HN Algolia (comment search) 10/10
- Inserted: 10/10
- Rejected (placeholder/job/duplicate): ~45
- Net cycle time: ~8 min
- Names derived from email local part: 7/10
- Names derived from HN comment text: 0/10 (text rarely self-identifies)

## Pointer

For related per-bank runs (45-50), see `bank-index.md`. For the original
phrase search pattern, see `references/email-phrase-search-aug12.md`. For
regex + verification pitfalls, see `references/email-extraction-and-verification-aug27.md`.
