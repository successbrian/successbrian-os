# Blog Scout — Round 5 (Aug 31, 2026): Micro-Niche Term Rotation + Verification

## Yield result
113 net-new people+emails inserted (source='blog-scout', tags=['blogger'], status='new'), 3 non-person rows cleaned to status='bad' post-insert ("SKT Themes", "NixOS Wiki", "MAZIGHO Dev"). Method: same personal-blog GitHub search + depth-50 clone + `git log %an|%ae` extract, with 19 fresh micro-niche terms rotated in after core terms saturated.

## What restored yield (Round 5 fresh terms)
The core blog-platform repos (Ghost/WordPress/hugo/astro/next.js/etc.) and earlier personal-blog terms were saturated. Rotating in **micro-niche personal-blog terms** surfaced single-author repos whose owner is the blogger:

    "mom blog", "mommy blog", "food blogger", "recipe blog", "fitness blog",
    "tech blog", "coding blog", "dev blog", "photography blog", "fashion blog",
    "book blog", "parenting blog", "diy blog", "home decor blog", "review blog",
    "niche site", "affiliate blog", "travel blogger", "lifestyle blogger"

These are appended to `scripts/blog_scout_personal_blogs.py` SEARCH_QUERIES.

## Verification workflow
After modifying scout scripts, run the verification script before executing the full harvest:
```
python3 scripts/verify_blog_scout_rotation.py
```
It checks:
1. Python syntax (`ast.parse`)
2. Required term presence in source
3. DB insert pattern (`created_date` + `now()` + `RETURNING id`)
4. Runtime `SEARCH_QUERIES` list contains all required terms

If verification passes, proceed with the full harvest. If it fails, fix the script before running.

## Post-insert cleanup
3 non-person rows slipped through filters and were marked `status='bad'`:
- "SKT Themes" / sonnalssinha@gmail.com (brand/shop name)
- "NixOS Wiki" / mail@nix.wiki (project wiki identity)
- "MAZIGHO Dev" / dev@mazigho.ch (role/brand handle)

Pattern: names ending in "Themes"/"Wiki"/"Dev" with project/brand emails are non-persons. Add these suffixes to `NON_PERSON_SUFFIXES` in the next filter iteration.

## Runtime notes
- Total repos processed: 863
- GitHub API rate limit hit 2x (65s wait each)
- Longest clone phase: ~45 min for full term set
- DB connection survived full run without drop (previous Round 4 required reconnect pattern)
- 116 inserted raw → 113 valid after cleanup
