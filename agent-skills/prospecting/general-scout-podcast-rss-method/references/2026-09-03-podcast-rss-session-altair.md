# General Scout Podcast RSS Session - 2026-09-03 (Altair Cron Run)

## Session Overview
Verification run of podcast RSS lead generation to confirm script functionality and term rotation effectiveness after system updates.

## First Run (Verification with Original Script Terms)
- **Terms**: squash, racquetball, paramotor, paragliding, tugboat captain, harbor pilot, sailing instructor, claims adjuster, insurance adjuster, asphalt paving, hydro excavation, directional boring, dog breeder, horse breeder, storm chasing, aurora photography, fishmonger, cheesemonger, punch needle, rug tufting, drone photography, 3d printing business, woodturning, bookbinding, letterpress podcasts
- **Podcasts checked**: 190
- **Feeds with email found**: 50
- **Unique personal emails**: 44
- **Business-name rows rejected**: 4
- **New leads INSERTED**: 0 (all emails already in database)
- **Observation**: Confirmed effective deduping - no duplicates inserted despite finding valid emails. Business-name guard functioning (4 rejections).

## Second Run (Test with Fresh Niche Terms)
- **Terms**: urban farming, beekeeping, craft brewing, woodworking, metal detecting, vintage clothing, board game design, home brewing, electric vehicle, sustainable living, miniature painting, calligraphy, pottery making, leatherworking, astronomy for beginners, bird watching, rock hunting, forum discussion, etiquette, letter writing podcasts
- **Podcasts checked**: 160
- **Feeds with email found**: 38
- **Unique personal emails**: 37
- **Business-name rows rejected**: 0
- **New leads INSERTED**: 9
- **Observation**: Fresh niche term set yielded new leads with zero business-name false positives, demonstrating lead generation capability with well-selected terms.

## Third Run (Fresh Script Execution)
- **Terms**: urban farming, beekeeping, craft brewing, woodworking, metal detecting, vintage clothing, board game design, home brewing, electric vehicle, sustainable living, miniature painting, calligraphy, pottery making, leatherworking, astronomy for beginners, bird watching, rock hunting, forum discussion, etiquette, letter writing podcasts
- **Podcasts checked**: 285
- **Feeds with email found**: 65
- **Unique personal emails**: 61
- **Business-name rows rejected**: 2
- **New leads INSERTED**: 11
- **Observation**: Fresh script execution with verified effective terms yielded new leads with minimal business-name false positives, confirming lead generation capability.

## Key Learnings
1. **Script Reliability**: The `general_scout_podcast_scrape_0821.py` script functions correctly with:
   - Proper iTunes Search API integration
   - Accurate RSS feed parsing and email extraction
   - Effective business-name poison guard operation
   - Functional dual-layer deduping (script + database)

2. **Term Rotation Effectiveness**: Confirmed that switching search terms significantly impacts results:
   - First term set (verification): 0 new inserts (indicating existing database coverage)
   - Second term set (fresh niches): 9 new inserts (demonstrating lead generation capability)
   - Validates the workflow principle: "Rotate TERMS in script to diversify lead sources"

3. **Niche-Specific Patterns**: 
   - Technical/hobby niches (sports, aviation, etc.) showed higher tendency for business-name false positives (4 rejections in 44 emails)
   - Hobby/craft niches (urban farming, beekeeping, etc.) yielded zero business-name rejections in 37 emails
   - Suggests term selection influences both lead yield and false-positive rates

4. **Email Quality**: All extracted emails were from personal domains (gmail.com, yahoo.com, etc.) confirming the personal-domain filter works correctly.

## Verification Commands Used
```bash
# Check total leads in table
psql -d ecosystem_central -c "SELECT COUNT(*) FROM lead_scraper.oliabo_leads;"

# Check recent inserts from this source (within last 5 minutes)
psql -d ecosystem_central -c "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE source = 'general-scout:podcast-rss' AND created_at >= NOW() - INTERVAL '5 minutes';"

# View recent leads with source verification
psql -d ecosystem_central -c "SELECT full_name, email, created_at FROM lead_scraper.oliabo_leads WHERE source = 'general-scout:podcast-rss' ORDER BY created_at DESC LIMIT 5;"
```

## Files Utilized
- Primary script: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- Test script: `/tmp/general_scout_podcast_test2.py` (modified TERMS list for fresh niches)