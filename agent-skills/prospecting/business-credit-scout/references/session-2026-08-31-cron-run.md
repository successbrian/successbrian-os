# Aug 31 cron run — Show HN + GitHub commit extraction

> **Date:** 2026-08-31 05:22 UTC
> **Cron task:** "Find 5-10 business credit prospects from Reddit, Twitter, business forums"
> **Script:** `/home/successbrian/.hermes/profiles/altair/cron/scout_credit_showhn.py`
> **Runtime:** ~10 minutes (foreground 600s timeout WILL clip — must background)
> **Result:** 10/10 inserted, target hit

## Why this script (not `scout_credit_fast.py`)

The cron prompt asked for "Reddit, Twitter, business forums" — all blocked:
- Reddit JSON API → 403 across every subreddit
- Twitter v2 → 401 (no bearer token)
- SearXNG → returns generic results for any business-credit query
- `scout_credit_fast.py` (HN comment email-phrase search) → saturated at 8,379+ existing `credit-scout` records

`scout_credit_showhn.py` is the current primary path: Show HN story authors ARE founders, and `search/commits?q=author:USER` returns real name + public email from GitHub commit history.

## Run transcript (excerpt)

```
=== Business Credit Scout — Show HN + GitHub — 2026-08-31T05:22:40Z ===
Target: 10 new prospects

  ["show hn" founder]       50 stories found
  ["show hn" bootstrapped]  50 stories found
  ["show hn" solo]          50 stories found
  ["show hn" business]      50 stories found
  ["show hn" startup]       50 stories found
    ✓ #281670294: Drew Gallagher    <drew.gallagher@powerdigitalmarketing.com> (gh: drewgallagher)
  ["show hn" saas]          50 stories found
    ✓ #281670307: William Schneider <willschneider15@gmail.com>            (gh: willschneider15)
    ✓ #281670330: Rennie Haylock    <renniehaylock@gmail.com>              (gh: renniehaylock)
    ✓ #281670347: Sergi Ullastre    <workwithseergiue@gmail.com>           (gh: seergiue)
  ["show hn" funding]       50 stories found
    ✓ #281670352: Alvyn Mcquitty    <alvynmcq@gmail.com>                   (gh: alvynmcq)
    ✓ #281670356: Andrew Grumet     <aegrumet@alum.mit.edu>                (gh: aegrumet)
    ✓ #281670357: Jared Wright      <jawerty210@gmail.com>                 (gh: jawerty)
    ✓ #281670363: Will Munn         <willmunn@hotmail.com>                 (gh: willm)
  ["show hn" indie]         50 stories found
    ✓ #281670386: Paul Xue          <xuepaul.xp@gmail.com>                 (gh: pxue)
    ✓ #281670387: Andrey Fadeev     <andfadeev@gmail.com>                  (gh: andfadeev)

=== DONE: 10 inserted ===
stories=400 github_found=73 inserted=10 dup=42 corp=0 bad_names=21 rate_limited=111
```

## Stats summary

| Metric | Value | Note |
|--------|-------|------|
| Stories scanned | 400 | 50 each across 8 founder/startup/saas/funding/indie queries |
| GitHub emails found | 73 | `search/commits?q=author:USER` returns commit author email |
| Inserted | 10 | All target hit |
| Duplicates | 42 | Already in `people.emails` |
| Bad names | 21 | HN author → commit name didn't yield valid first+last |
| Rate-limited | 111 | 28% rate-limit hit rate — GitHub `search/commits` allows 10/min unauthenticated |
| Runtime | ~10 min | `time.sleep(7)` × 73 effective calls = ~511s of sleep alone |

## Prospect list (verified in DB)

```sql
SELECT p.id, p.first_name, p.last_name, e.email, p.tags, p.status
FROM people.people p JOIN people.emails e ON p.id = e.person_id
WHERE p.source = 'credit-scout' AND p.id >= 281670294
ORDER BY p.id DESC;
```

| ID | Name | Email | Show HN Query | Status |
|----|------|-------|---------------|--------|
| 281670294 | Drew Gallagher | drew.gallagher@powerdigitalmarketing.com | startup | enriched |
| 281670307 | William Schneider | willschneider15@gmail.com | saas | enriched |
| 281670330 | Rennie Haylock | renniehaylock@gmail.com | saas | enriched |
| 281670347 | Sergi Ullastre | workwithseergiue@gmail.com | saas | enriched |
| 281670352 | Alvyn Mcquitty | alvynmcq@gmail.com | funding | enriched |
| 281670356 | Andrew Grumet | aegrumet@alum.mit.edu | funding | enriched |
| 281670357 | Jared Wright | jawerty210@gmail.com | funding | enriched |
| 281670363 | Will Munn | willmunn@hotmail.com | funding | new |
| 281670386 | Paul Xue | xuepaul.xp@gmail.com | indie | new |
| 281670387 | Andrey Fadeev | andfadeev@gmail.com | indie | new |

5 of 10 picked up by Vera enrichment pipeline within minutes.

## Pitfalls observed

### 1. Must background the run
Full 10-prospect run takes ~10 minutes due to 7s sleeps between GitHub commit lookups.
The 600s foreground terminal timeout WILL clip the run. Use:

```python
terminal(command="cd /home/successbrian/.hermes/profiles/altair/cron && python3 scout_credit_showhn.py",
         background=True, notify_on_complete=True)
# poll with process(action='wait', timeout=180)
```

### 2. Rate-limit hit rate is meaningful
111/400 = 28% of stories triggered 429 from GitHub. The 7s sleep × 73 effective
calls + Algolia bursts exceeds budget. If rate-limit count > 50% of stories
scanned, consider lowering per-query hit count to 25 or splitting across multiple
cron runs.

### 3. `tags` array contains embedded double-quotes
The script constructs `f'show_hn:{query[:20]}'` where query is `'"show hn" indie'`.
The resulting array entry is the literal string `show_hn:"show hn" indie` with
embedded double-quotes. Postgres stores it fine but reads oddly. Cosmetic only.

### 4. Personal-work domain exception
Drew Gallagher's `drew.gallagher@powerdigitalmarketing.com` passed the
`corp_domain()` filter because `.com` is not a startup TLD and
`powerdigitalmarketing` is not in CORP_KW. He founded that agency — personal-work
domain is acceptable for founder-context prospects, but the script does NOT
distinguish personal-work from corporate. Document as known-false-negative.

## Quality notes

- All 10 names parsed from real GitHub commit author fields, not synthesized
- 9/10 are personal email domains (gmail/hotmail/alum.mit.edu); Drew Gallagher is personal-work
- All tagged: `business_credit, entrepreneur, show_hn_scout, show_hn:<query>`
- 5/10 enriched within minutes of insert (Vera pipeline auto-picks up `status='new'` rows)

## Cron-friendly changes for next run

1. **Reduce per-query hit count from 50 → 25** if rate-limit count > 50% of stories scanned
2. **Add fallback to HN Firebase user profile** for HN authors whose GitHub commits don't yield a name
3. **Strip `"show hn"` prefix from query before using as tag value** to clean up the `tags` array
4. **Consider batching the 7s sleep** — if GitHub rate limit budget allows, lower to 6s
5. **Add `os.environ.get('GITHUB_TOKEN')` check** — authenticated calls get 30 req/min instead of 10
