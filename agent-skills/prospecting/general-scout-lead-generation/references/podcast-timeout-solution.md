# Podcast Script Timeout Solution (Aug 28 2026)

## Problem
Running general_scout_podcast_scrape_0827.py with full TERMS list (56 niches) causes timeout in cron environment due to:
- iTunes Search API calls (25 results per term × 56 terms = 1,400 API calls)
- RSS feed fetching for each unique feed (typically 20-25 feeds per term)
- Network latency and XML parsing overhead

## Verified Working Configurations

### Ultra-Fast Check (10 seconds)
```bash
cd /home/successbrian/scripts && python3 general_scout_podcast_scrape_0827.py 5
# Uses first 5 TERMS with RESULT_LIMIT=5 (default)
```

### Production Run (2-3 minutes)
```bash
cd /home/successbrian/scripts && python3 general_scout_podcast_scrape_0827.py 15
# Uses first 15 TERMS with RESULT_LIMIT=10
```

### Custom Configuration
To modify the script directly:
```python
# In general_scout_podcast_scrape_0827.py, adjust:
TERMS = [  # Your selected niches (10-15 recommended)
    'chiropractor', 'dentist', 'physical therapist', 
    'optometrist', 'veterinarian', 'business coach',
    'marketing consultant', 'financial advisor', 
    'real estate investing', 'mortgage broker'
]

# Or adjust RESULT_LIMIT (lower = faster but fewer results per term)
# DEFAULT is 25, try 5-10 for faster execution
```

## Why This Works
- Reduces total API calls from ~1,400 to ~150-250
- Limits RSS feed fetching to manageable numbers
- Maintains politeness delays (SEARCH_DELAY=0.5s, FEED_DELAY=0.3s)
- Still captures high-quality leads from targeted niches

## Monitoring Progress
Healthy output pattern:
```
[search] 'chiropractor': 25 results, 24 unique feeds
[search] 'dentist': 25 results, 49 unique feeds
...
Total unique feeds to fetch: X
Leads with real email: Y
Business-name rejected (Python guard): Z
Qualified person-name leads: W
...
Inserted: N
```
If you see steady progression in "Leads with real email" and "Qualified person-name leads", the script is working correctly.

## When to Switch Methods
If after 2-3 minutes you see:
- "Leads with real email" stagnating at low numbers (<10)
- Or "Business-name rejected" approaching "Leads with real email"
Consider switching to licensing board method for better yield/time ratio.