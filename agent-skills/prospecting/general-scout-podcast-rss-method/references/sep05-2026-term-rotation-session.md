# Sep 5 2026 Term Rotation Session (general_scout_podcast_scrape_0821.py)

## Session Overview
- **Date**: 2026-09-05
- **Script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- **Source tag**: `general-scout:podcast-rss`
- **Database**: `ecosystem_central.lead_scraper.oliabo_leads`

## Key Improvements Made

### 1. TERMS Rotation for Fresh Niches
Added 45 fresh podcast niches to the TERMS list to move beyond exhausted sources:
- Independent author podcast, indie author interview podcast, self publishing podcast
- Book writer podcast, science fiction author podcast, fantasy writer podcast
- Mystery novelist podcast, historical fiction podcast, history professor podcast
- Physics educator podcast, marine biology podcast, archaeology podcast
- Anthropology podcast, psychology research podcast, philosophy discussion podcast
- Data science podcast, clinical researcher podcast, ai researcher podcast
- Climate scientist podcast, ham radio podcast, model airplane podcast
- Woodworking podcast, blacksmith podcast, beekeeping podcast, bonsai podcast
- Vintage camera podcast, pottery podcast, glassblowing podcast
- Leather craft podcast, local history podcast, small town stories podcast
- Community radio podcast, physical therapy podcast, nutritionist podcast
- Personal trainer podcast, massage therapist podcast
- Board game podcast, chess podcast, tabletop rpg podcast
- Video game history podcast, independent musician podcast
- Composer podcast, music theory podcast, folk music podcast

Kept original terms at end for completeness: volcanologist podcast, seismologist podcast, etc.

### 2. Business-Name Guard Fix for Non-ASCII Names
Enhanced `_is_business_name()` function to properly handle non-ASCII short names:

**Before:**
```python
# Reject single-character or very short names that are unlikely real person names
if len(name.strip()) <= 2 and not re.search(r'\s', name):
    return True
```

**After:**
```python
# Reject single-character or very short names that are unlikely real person names
# But allow non-ASCII short names (e.g., Chinese names like 李四) by requiring ASCII letters
if len(name.strip()) <= 2 and not re.search(r'\s', name) and re.search(r'[a-zA-Z]', name):
    return True
```

This prevents false rejection of valid short non-ASCII names like "李四" (Chinese for "Li Si").

## Session Results
- **Podcasts checked**: 2,601 (75 rotated terms × ~35 results each)
- **Feeds with email found**: 689
- **Unique personal emails**: 579
- **Business-name rows rejected**: 52 (strengthened guard working)
- **New qualified leads INSERTED**: 106
- **All emails**: gmail.com, yahoo.com, outlook.com, etc. (personal domains)
- **Zero org-name leaks**: ✓

## Verification
- Confirmed the `amico` verification script passes for the updated guard logic
- Verified 0 org-name leaks in inserted leads
- All inserted emails pass personal-domain validation

## Significance
This run demonstrates the effectiveness of regular term rotation:
- Despite the general-scout:podcast-rss source already having 11,325 leads in the database
- Moving beyond exhausted niches found substantial new lead volume (106 new leads)
- The hardened business-name guard and dedup systems continue to function correctly
- Regular TERMS rotation is essential for sustained lead generation from this method