# Podcast RSS Script Timeout Prevention

## Problem
The general_scout_podcast_scrape_0821.py script can exceed cron job runtime limits when:
- Processing too many niches (TERMS list too long)
- Requesting too many results per iTunes search (RESULT_LIMIT too high)
- Encountering slow network responses from iTunes API or RSS feeds

## Solution
Adjust script parameters for reliable execution within time-limited environments:

### Recommended Production Settings
```python
# In general_scout_podcast_scrape_0821.py:
RESULT_LIMIT = 10  # Reduced from default 25
# Rotate TERMS to 10-15 niches instead of full list
SEARCH_DELAY = 0.5  # Keep or slightly increase if rate-limited
FEED_DELAY = 0.3    # Keep or slightly increase if rate-limited
```

### Verification Pattern
A healthy run shows progressive terminal output:
```
=== General Scout: Podcast RSS Lead Gen ===
Started: 2026-08-28T09:03:43.030839
--- Searching iTunes for: film photography ---
  Found 5 podcasts
--- Searching iTunes for: darkroom printing ---
  Found 2 podcasts
...
=== Summary ===
Podcasts checked: 18
Feeds with email: 5
Unique emails: 5
Inserted: 0
Completed: 2026-08-28T09:03:54.594855
```

### Key Indicators
- **Podcasts checked:** Should match (number of terms × RESULT_LIMIT)
- **Feeds with email:** Percentage varies by niche (typically 10-30%)
- **Unique emails:** Should be close to feeds with email (minus duplicates)
- **Inserted:** 0 is normal when source is exhausted; rotate TERMS to refresh
- **Business-name rows rejected:** Shows poison guard is working

### When to Rotate TERMS
- Inserted = 0 for 2+ consecutive runs with Unique emails > 0
- Unique emails found << Feeds with email (indicates poor niche selection)
- Script completes consistently in < 50% of allocated time (opportunity to expand)

### Emergency Fallback
If podcast RSS consistently times out:
1. Switch to licensing board method (more reliable for large batches)
2. Use health-scout or other general-scout methods
3. Return to podcast RSS after database refresh via enrichment paths