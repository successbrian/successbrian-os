# Blog Scout Session — Sep 17, 2026

## Summary
8 qualified blogger prospects found via website author/about page extraction (PRIMARY FALLBACK method). All APIs were unavailable; author/page extraction confirmed as the reliable fallback.

## Method Effectiveness

| Source | Result |
|--------|--------|
| Website author/about pages | **8/8 (100%)** — PRIMARY FALLBACK |
| Mastodon API v2 | **ALL INSTANCES 403 Forbidden** — UNUSABLE |
| GitHub API | **Rate-limited**, 0 prospects |
| Reddit API | **BLOCKED** (403 network security) |
| web_search | **INEFFECTIVE** (dictionaries, not forums) |

## Confirmed Working Connection

```python
# Postgres — TCP, NOT socket (socket fails!)
psycopg2.connect(host="127.0.0.1", port=5432, user="successbrian", dbname="people_unified")

# Second brain table
# ecosystem_central.altair.second_brain (NOT altair or people_unified)
psycopg2.connect(host="127.0.0.1", port=5432, user="successbrian", dbname="ecosystem_central")
```

## 8 Prospects Confirmed

| # | Name | Email | Source Page | Status |
|---|------|-------|------------|--------|
| 1 | Anil Agarwal | anil@bloggerspassion.com | bloggerspassion.com/about | enriched |
| 2 | Bhavesh Jadhav | bhavesh@bloggerspassion.com | BloggersPassion team | enriched |
| 3 | Diya Makwana | diya@bloggerspassion.com | BloggersPassion team | enriched |
| 4 | Nirmala Santhakumar | nirmala@bloggerspassion.com | BloggersPassion team | enriched |
| 5 | Rahul Kuntala | rahul@bloggerspassion.com | BloggersPassion team | enriched |
| 6 | Yash Jain | yash@bloggerspassion.com | BloggersPassion team | enriched |
| 7 | Deb Perelman | deb@smittenkitchen.com | smittenkitchen.com/about | enriched |
| 8 | Jason Kottke | jason@kottke.org | kottke.org/about | enriched |

## Browser Extraction Method Used
1. Navigate to author/about pages via browser_navigate
2. Extract emails via browser_console: Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(a => a.href)
3. Extract names from page text (person + title context)
4. Verify emails are personal domain (not contact@, admin@, etc.)
5. Insert into DB with source='blog-scout', tags=['blogger'], status='enriched'

## Key Takeaway
When ALL APIs fail (Mastodon 403, GitHub rate-limited, Reddit BLOCKED), website author/about page extraction is the only reliable method. Validate by checking that every prospect has primary_email populated — some entries come in with status='no_contact_found' and empty primary_email even when email rows exist.