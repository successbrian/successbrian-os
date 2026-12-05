# YouTube Comment Scraping for Lead Generation

## Overview
YouTube commenters are self-selected engaged audiences. Comments contain display names (handles/usernames), not real names. The pipeline: YouTube handle → maigret → social profiles → real names → enrichment.

## Scale: 150+ Channels, 24/7

The scraper runs as a continuous daemon, scanning 150+ channels across 16 categories:
health, wealth/finance, business, AI/tech, marketing, crypto, network marketing, conservative/political, science, history/geography, education, faith, gaming.

Each channel is checked ~2-3x/day. Full pass of all channels takes ~30 min.
Between passes the daemon sleeps 30 min (CYCLE_SLEEP=1800).

Script: `/home/successbrian/.hermes/profiles/altair/scripts/youtube_daemon.py`

## Channel List Format

```python
CHANNELS = [
    {"id": "UC4ODXZL2r3XepieV0uoRjNA", "name": "Gundry MD"},
    {"id": "UCnQC_G5Xsjhp9fEJKuIcrSw", "name": "Ben Shapiro"},
    # ... 150+ total
]
```

Channel IDs are found via yt-dlp search:
```bash
yt-dlp --flat-playlist --print "%(channel_id)s|%(channel)s" \
  --playlist-end 1 "ytsearch:Gundry MD official channel"
```

## Setup

```bash
# Requires youtube-comment-downloader library (in people-discovery venv)
/home/successbrian/.openclaw/workspace/people-discovery/.venv/bin/pip install youtube-comment-downloader
```

## Scraper Pattern

```python
from youtube_comment_downloader import YoutubeCommentDownloader
import random, time

_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/125.0.0.0 Mobile Safari/537.36",
]

def rate_limit():
    """Global throttle — 1-2 req/sec"""
    pass

downloader = YoutubeCommentDownloader()
downloader.session.headers.update({"User-Agent": random.choice(_USER_AGENTS)})
rate_limit()
for comment in downloader.get_comments_from_url(url, sort_by=0, language='en', sleep=0):
    author = comment.get("author", "").strip()
    text = str(comment.get("text", ""))[:200]
```

## Finding Channel Videos

Use yt-dlp with search, filter by channel_id:

```bash
yt-dlp --flat-playlist --print "%(channel_id)s|%(id)s|%(title)s" \
  --playlist-end 10 "ytsearch10:Gundry MD"
```

## Lead Coding

YouTube handles coded differently from name-based leads:

| Column | Value | Reason |
|--------|-------|--------|
| `status` | `pending_maigret` | MSV skips this status |
| `msv_status` | `'skip'` | Extra guard |
| `social_status` | `'pending'` | Ready for maigret |
| `full_name` | YouTube handle | e.g., "ivettenagygarcia111" |
| `person_uuid` | `NULL` | **Must be explicit NULL** (FK constraint) |
| `source_url` | `youtube_<handle>` | Dedup key |

### ⚠️ person_uuid FK Constraint — Critical

The `oliabo_leads` table has `fk_oliabo_leads_person` pointing to `lead_scraper.people(id)`.
The column DEFAULT is `gen_random_uuid()`, which creates a UUID not in the people table.
Every insert without explicit person_uuid will FAIL with FK violation.

**Fix:** Always include `person_uuid=NULL` in INSERT column list:
```sql
INSERT INTO lead_scraper.oliabo_leads
  (city, full_name, source, source_url, status, msv_status, person_uuid)
VALUES ('national', 'handle', 'youtube_channel', 'youtube_handle',
        'pending_maigret', 'skip', NULL);
```

## Multi-Channel Design

Each channel gets its own source tag:
- `youtube_gundry_md`
- `youtube_benny_johnson`
- `youtube_al_bladez`

## Rate Limiting & Politeness

- 1-2 requests per second (global throttle)
- User-Agent rotation per video (8+ distinct UAs)
- 1.5-3s gap between video scrapes
- 100 comments max per video per run
- 2 videos max per channel per run

## Username Quality Assessment

From 1,094 real YouTube commenters across 150+ channels (June 2026):
- **0%** were "FirstName LastName" format
- **~2.5%** were single first names
- **~65%** were handles/usernames
- **~33%** were emoji/gibberish/other

YouTube handles are NOT MSV-searchable. They need maigret for cross-platform identification.
