# Session 2026-08-29: Fresh Niche Podcast RSS + zeit/next.js GitHub Harvest

## Summary

**11 net-new prospects inserted** from a hybrid of podcast RSS (fresh niche terms) and GitHub contributor extraction.

## Sources

### Podcast RSS — Fresh Niche Terms

Ran 34 fresh niche terms against Apple Podcasts Search API. Most returned only duplicates from the saturated core pool.

**Terms that yielded new prospects** (1-2 per term max):
- `book+review+blog`, `food+blog+uk`, `comic+book+blog`, `parenting+blog`, `novelist+blog`, `newsletter+writer`, `copywriter+blog`, `blog+coach`

**Rejected brands from this session** (7 inserts marked `status='bad'` post-insert):
- Barstool Sports (`podcasting@barstoolsports.com`) — company, not a person
- Peak Performance (`peakperformancegreens@gmail.com`) — brand
- Environment+Energy Leader (`jess@environmentenergyleader.com`) — company
- Bleav + Rachel Selig & Jason Doyle (`admin@bleav.com`) — brand/show name
- Slate Audio (`ben.richmond@slate.com`) — media company
- Clemson Road Consulting (`kasie@clemsonroad.com`) — company
- Colorado Press Association (`timreganporter@gmail.com`) — organization

**Valid podcast RSS inserts** (2):
- **Oscar Feito** `<oscar.feito@gmail.com>` — from `copywriter+blog`
- **Tim Ferriss** `<tim@fourhourbody.com>` — from `blog+coach`

### GitHub Contributor Harvest

#### zeit/next.js (depth 50 → 18 authors → 5 net-new)

Top contributors extracted:
```
Andrew Clark | git@andrewclark.io           ← NEW
David Gray  | dacgray@gmail.com             ← NEW
Jiwon Choi  | devjiwonchoi@gmail.com        ← NEW
Sebastian "Sebbie" Silbermann | sebastian.silbermann@vercel.com ← NEW
Joseph Chamochumbi | joseph.chamochumbi@vercel.com ← NEW
Josh Story  | gnoff@storyposted.com         ← NEW
```

#### mojombo/mojombo.github.io (depth 50)

Tom Preston-Werner (GitHub co-founder) already in DB. **New from this session:**
- **Matthew Pang** `<matthew.pang@gmail.com>` — 2nd contributor on mojombo blog

#### 30-seconds/30-seconds-of-code (depth 2000)

Only 7 authors total (squash-merge PR pattern). Already mostly duplicates. **New:**
- **Mohanad Fteha** `<mohanadfteha@gmail.com>`

#### gatsbyjs/gatsby (partial re-sweep)

Still yielding new contributors:
- **Roman** `<dev@rman.dev>`

## Key Findings

1. **Podcast RSS fresh niche pool is nearly exhausted.** 34 terms checked, only 2 real people inserted. The market is saturated — most blogger podcasters with email addresses are already in the DB.

2. **zeit/next.js is a solid new source.** 5 net-new from 18 authors at depth 50. Worth re-sweeping at depth 2000 for long-tail contributors.

3. **Brand name filtering remains critical.** 7 of 9 podcast prospects had company/organization names that passed basic name validation but failed manual review. The `NON_PERSON_FIRST_WORDS` and `NON_PERSON_SUFFIXES` filters need continuous expansion.

4. **GitHub personal blog repos still viable** but only for well-known developers who have their own `.github.io` blogs. The yield per repo is low (1-2 new contributors) but the quality is high.

## Cleanup Actions

Post-insert cleanup via `UPDATE status='bad'` (not DELETE, to avoid FK cascade timeout):
```sql
UPDATE people.people SET status='bad', primary_email=NULL WHERE id IN (276190779, 276191780, 276191787, 276192821, 276193842, 276197959, 276198996);
```

## Inserted IDs (Aug 29, 2026)

| ID | Name | Email |
|----|------|-------|
| 276202057 | Oscar Feito | oscar.feito@gmail.com |
| 276203101 | Tim Ferriss | tim@fourhourbody.com |
| 276215343 | Matthew Pang | matthew.pang@gmail.com |
| 276215360 | Mohanad Fteha | mohanadfteha@gmail.com |
| 276217414 | Roman | dev@rman.dev |
| 276220474 | Andrew Clark | andrewclark.io |
| 276220475 | David Gray | dacgray@gmail.com |
| 276220476 | Jiwon Choi | devjiwonchoi@gmail.com |
| 276220477 | Sebastian Silbermann | sebastian.silbermann@vercel.com |
| 276220478 | Joseph Chamochumbi | joseph.chamochumbi@vercel.com |
| 276220479 | Josh Story | gnoff@storyposted.com |

**DB state after session:** 7,826 total blog-scout prospects. 2,022 with `status='new'`.
