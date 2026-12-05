# Blog Scout Session — 2026-09-07 Mastodon-Primary Run

## Context
Cron-run blog scout executed via Mastodon API v2 only. GitHub-based workflow not invoked (cron task asked for Reddit/Twitter/blogging forums; GitHub is a separate cron path). This run validates Mastodon as a **primary** source when GitHub is not in scope, not merely a fallback.

## Instances Used
| Instance | Status | Notes |
|----------|--------|-------|
| mastodon.online | ✅ Working | General instance, good volume |
| mastodon.social | ✅ Working | General instance, good volume |
| mastodon.au | ✅ Working | AU-focused, usable |
| fosstodon.org | ✅ Working | Tech-focused, usable |
| hachyderm.io | ✅ Working | Tech/LGBTQ+, usable |
| tech.lgbt | ✅ Working | Tech-focused, smaller volume |
| writing.horse | ❌ DNS failure | Skip |
| blogg.fediverse.social | ❌ DNS failure | Skip |
| sfwnightmare.com | ❌ DNS failure | Skip |

## Search Terms That Yielded Results
```
blogging beginner 2026
new blogger looking for tips
grow my blog audience
monetize my content
blogger for hire
freelance blogger
content writer blogger
personal blog growth tips
```

Lower-yield terms (avoid in cron): "how to start a blog", "start a blog", "blogging for beginners" (returned non-blogger results).

## New Prospects Inserted (7)
| Name | Email | Person ID |
|------|-------|-----------|
| Samantha Scriven | iscentyouaday@gmail.com | 288761361 |
| Mayra | mayracontentcreator@outlook.com | 288761362 |
| Trevon Dyson | hello@trevondyson.com | 288761363 |
| Stephanie | socialitesteph@gmail.com | 288761364 |
| Sincerely Denyze | sincerelydenyze01@gmail.com | 288761365 |
| Gendou | soygendou@gmail.com | 288761366 |
| Eva | punktowntv@gmail.com | 288761367 |

## Pre-Search DB Dedup Pattern
Before running searches, pull existing `blog-scout` emails into a set and skip any prospect already present. This avoids wasted API calls and duplicate person records.

```python
cur.execute("""
    SELECT DISTINCT LOWER(e.email)
    FROM people.emails e
    JOIN people.people p ON e.person_id = p.id
    WHERE p.source = 'blog-scout'
""")
existing_emails = set(row[0] for row in cur.fetchall())
```

## Name Cleaning Edge Cases
- "Gendou el Neoretrogamer" → cleaned to "Gendou" (removed "el" as separator/title). No last name; `last_name` is nullable in schema, acceptable.
- Display names with `|` separator: take first part only.
- Reject org-like display names: "Writing Prompts", "eBildungslabor-Blog", "Freelance Journalists Union".

## Validation Filters Applied
- Skip generic role emails: contact@, admin@, info@, support@, noreply@
- Skip fake/group domains: a.gup.pe, bsky.brid.gy, ovo.st, union, iww, fountain.fm, lemmy.world, twitter.com
- Skip local/residential domains: .fritz.box, .local, .invalid, .localhost, .lan, .internal, .test, .myfip.net
- Reject display names containing: union, group, community, official, press, magazine, journal, times, bot, help, support, admin

## DB Baseline
- 12,164 existing `blog-scout` emails in `people_unified` at start of run
- 25 raw Mastodon accounts found → 11 unique after dedup → 7 net-new after DB existence check

## Cron Constraints
- `execute_code` subprocess block: use `write_file` + `terminal()` for any script invocation
- Foreground timeout: 600s hard limit; Mastodon-only runs completed in ~88s, well within limit
