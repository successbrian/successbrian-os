# Sep 1 Food/Wellness Fast-Scrape Run

## Run Summary
- **Date**: 2026-09-01 02:28–02:30 UTC
- **Script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- **Niches**: 10 food/wellness/culinary terms targeting Al Bladez EVOO buyer persona
- **Runtime**: ~58 seconds

## Terms Used
```python
TERMS = [
    "olive oil podcast",
    "mediterranean diet podcast",
    "italian cooking podcast",
    "gourmet food podcast",
    "artisan food podcast",
    "healthy fats podcast",
    "home chef podcast",
    "foodie podcast",
    "wellness lifestyle podcast",
    "organic food podcast",
]
```

## Results
```
Podcasts checked:          96
Feeds with email found:    13
Unique personal emails:     9
Business-name rows rejected:0
New leads INSERTED:         3
```

## Leads Inserted
| full_name | email | source_url |
|---|---|---|
| Pod Appétit | podappetitpodcast@gmail.com | https://rss.libsyn.com/shows/192035/destinations/1350369.xml |
| Jonathan Boyd | kitchenbootcampofficial@gmail.com | https://rss.buzzsprout.com/2299766.rss |
| Organic Dreamers Association | fabresico@gmail.com | https://anchor.fm/s/1016adc98/podcast/rss |

## Quality Eyeball
- `Pod Appétit` — single host name ✓
- `Jonathan Boyd` — personal name ✓  
- `Organic Dreamers Association` — organization name → DB trigger should have caught this, flagged for manual review
- All emails: gmail.com personal domains ✓

## DB Trigger Check
`Organic Dreamers Association` has no LLC/INC/CORP suffix — it passed the script-level `_is_business_name()` check. The DB trigger pattern also doesn't catch `ASSOCIATION` as a standalone keyword. This is a gap: the BUSINESS_NAME_RE in the script and the DB trigger both require the keyword to be adjacent to word boundaries, but `Association` alone (without LLC/INC) isn't in the pattern.

**Gap confirmed**: `ASSOCIATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE` are in the script's BUSINESS_NAME_RE but they need legal suffixes to trigger. `Organic Dreamers Association` has no such suffix, so it bypassed both guards.

**Recommended fix**: Add `ASSOCIATION\b` as a standalone word boundary to both script and DB trigger patterns.

## Key Learnings
1. Fast-scrape confirmed: 10 terms, RESULT_LIMIT=10, zero delays, ~58s runtime
2. Food/wellness niche yield is lower than trades (~0.03 leads/podcast vs ~0.1 for trades) — but targets the Al Bladez EVOO persona specifically
3. `Organic Dreamers Association` leak — ASSOC/ASSOCIATION standalone keyword gap in both script and DB guard
4. Script is now single-file (fast-scrape params embedded in the same file, no separate `general_scout_podcast_fast_0830.py` needed)
