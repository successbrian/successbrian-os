---
name: youtube-lead-scraping
description: "Multi-channel YouTube comment scraping for lead generation. Uses youtube_comment_downloader library, manages 150+ channels, rate-limited, inserts to unified leads table with proper pipeline routing (pending_maigret)."
version: 1.1.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# YouTube Lead Scraping — Multi-Channel Commenter Extraction

## Overview

Extract commenter usernames from YouTube channels as leads. These are handles (not real names), so they route through maigret enrichment rather than MSV.

**Pipeline:** YouTube Daemon → `oliabo_leads [status=pending_maigret, msv_status=skip]` → Maigret Enricher → `[enriched/no_contact_found]`

**Lead quality reality:** YouTube display names are self-chosen nicknames, not verified identities. Testing on 1,094 comments across 8 channels produced 0% full real names. This is a **supplementary source** — handle-based enrichment hits <1% yield — but scales well at ~1,500 new handles/day from 150+ channels.

### Merged: Channel Discovery (from youtube-comment-scraping)

To find a channel's ID and verify it:
```bash
yt-dlp --flat-playlist --print "%(channel_id)s|%(channel)s" --playlist-end 1 "ytsearch:<channel name> official channel"
```

To get recent videos from a channel:
```bash
yt-dlp --flat-playlist --print "%(channel_id)s|%(id)s|%(title)s" --playlist-end 10 "ytsearch10:<channel name>"
```

Filter results by `channel_id` to ensure only videos from the target channel are used.

## Dependencies

```bash
# youtube_comment_downloader library (install in the project venv)
/home/successbrian/.openclaw/workspace/people-discovery/.venv/bin/pip install youtube-comment-downloader

# yt-dlp for channel/video discovery
# Already installed at ~/.local/bin/yt-dlp
```

## Channel Configuration

Channels are defined as a list of dicts with `id`, `name`, and optionally `search`:

```python
CHANNELS = [
    {"id": "UC4ODXZL2r3XepieV0uoRjNA", "name": "Gundry MD"},
    {"id": "UCLdP3jmBYe9lAZQbY6OSYjw", "name": "Benny Johnson"},
    # ... 150+ channels
]
```

**To find a channel ID:**
```bash
yt-dlp --flat-playlist --print "%(channel_id)s|%(channel)s" --playlist-end 1 "ytsearch:Channel Name official channel"
```

The search-based approach (`ytsearch`) is more reliable than hitting channel URLs directly which often 404.

## Comment Extraction

Uses `youtube_comment_downloader` library (NOT yt-dlp's broken comment extraction):

```python
from youtube_comment_downloader import YoutubeCommentDownloader

downloader = YoutubeCommentDownloader()
downloader.session.headers.update({"User-Agent": random.choice(USER_AGENTS)})
for comment in downloader.get_comments_from_url(url, sort_by=0, language='en', sleep=0):
    author = comment.get("author", "").strip()
    text = str(comment.get("text", ""))[:200]
```

Notes:
- `sleep=0` — the library's internal sleep is disabled; rate limiting is handled externally
- Sort by 0 = most recent (catches new comments)
- The library returns commenter display names (self-chosen handles, NOT real names)

### Merged: Name Filtering (from youtube-comment-scraping)

Not every YouTube commenter has a meaningful handle. Filter aggressively:

```python
def is_meaningful(author):
    if not author or len(author) < 3:
        return False
    a = author.lower().strip()
    skip = {"subscribe", "youtube", "channel", "user", "admin", "guest",
            "unknown", "deleted user", "[deleted]", "none", "n/a"}
    if a in skip or a.strip().isdigit():
        return False
    return True
```

## Rate Limiting & Politeness

Mandatory for 24/7 scraping. Enforce globally across all requests:

```python
_last_req = 0.0
def rate_limit():
    global _last_req
    now = time.time()
    since = now - _last_req
    if since < 1.0:
        time.sleep(1.0 - since + random.uniform(0, 0.3))
    _last_req = time.time()
```

**Rate:** 1-2 requests per second max. YouTube is aggressive about rate limiting.

**User-Agent rotation:** Use 6-8 different UA strings (Chrome Win/Mac/Linux, Firefox Win/Mac/Linux, Android, iOS). Rotate before each video.

## Dedup Strategy

Maintain an in-memory set of already-seen handles. Load from DB on startup, add new ones as they're collected. The DB `ON CONFLICT DO NOTHING` handles the database-level dedup.

```python
def build_seen_cache():
    rows = sql("SELECT source_url FROM lead_scraper.oliabo_leads WHERE source LIKE 'youtube_%';")
    for line in rows:
        SEEN_CACHE.add(line.strip() + "|seen")

def is_seen(username):
    return f"youtube_{username}|seen" in SEEN_CACHE
```

## DB Insertion

Leads go into `oliabo_leads` with specific routing flags so MSV ignores them:

```sql
INSERT INTO lead_scraper.oliabo_leads
  (city, full_name, source, source_url, notes, quality_score,
   status, social_status, discovered_at, person_uuid, msv_status)
VALUES
  ('national', '@handle', 'youtube_channel_name',
   'youtube_@handle', 'YouTube commenter on "video title"',
   25, 'pending_maigret', 'pending', NOW(), NULL, 'skip');
```

**Critical fields:**
- `status = 'pending_maigret'` — MSV scraper ignores this (looks for 'new')
- `msv_status = 'skip'` — Extra guard against wasting MSV API calls
- `person_uuid = NULL` — Must be explicit NULL, not gen_random_uuid()
- `social_status = 'pending'` — Ready for maigret enrichment

## Daemon Pattern

Run as a 24/7 background daemon (not cron). Full cycle sleeps 30 min between scans:

```python
CYCLE_SLEEP = 1800  # 30 min
while True:
    try:
        for channel in CHANNELS:
            videos = get_videos(channel)
            for video in videos:
                leads = scrape_video(...)
                if leads: insert_batch(leads)
                time.sleep(random.uniform(1.5, 3))
        time.sleep(CYCLE_SLEEP)
    except Exception as e:
        log(f"ERROR: {e}")
        time.sleep(60)
```

## Shepherd for Live Testing

The script has a shebang pointing to the venv with the library installed:
```python
#!/home/successbrian/.openclaw/workspace/people-discovery/.venv/bin/python3
```

Start via terminal background:
```bash
terminal(background=true, workdir="/path/to/scripts", command="python3 youtube_daemon.py")
```

## Associated Daemons

These run alongside the YouTube scraper 24/7:

### Maigret Enricher Daemon
Picks up leads with status='pending_maigret' from oliabo_leads and runs maigret on each handle. Script: /home/successbrian/.hermes/profiles/altair/scripts/maigret_enricher.py.
Performance: ~20s/handle, 2-3/min. Uses --top-sites 40, rate-limited 1.5 req/sec.

### Combined Gateway Watchdog
System cron script checking all gateways every 60s. Restarts via HERMES_HOME + --replace.
Script: /home/successbrian/.hermes/profiles/altair/scripts/watchdog.sh
Installed via system crontab: * * * * * /path/to/watchdog.sh

## Architecture — Where the Data Lives

**YouTube data is NOT on Node Zero.** The pipeline spans two databases on K11-Alpha:

| Component | Database | Table(s) | Purpose |
|-----------|----------|----------|---------|
| Channel tracking | `ecosystem_central` | `youtube_channels`, `youtube_videos` | 4 tracked channels, 4 videos with metadata/transcripts |
| Content intelligence | `ecosystem_central` | `content_intelligence` | 10 actionable insights extracted from videos |
| Comment leads | `people_unified` | `people.people` (source=`youtube_%`) | **68,051 leads** from 150+ channels via daemon |
| Maigret enrichment | `lead_scraper` | `oliabo_leads` | Pipeline routing for handle-based social discovery |

**Node Zero** (`100.118.196.66:18087`) is the VPS orchestrator running A2A hub + n8n + SearXNG — it does **not** store YouTube data.

## Pitfalls

- **yt-dlp's `--write-comments` flag is broken** — use youtube_comment_downloader instead
- **youtube_comment_downloader must be in the project venv** — system pip is PEP 668 blocked
- **YouTube handles are NOT real names** — route through maigret, not MSV
- **Maigret yield on random YouTube handles: <1%** — most match only their own YouTube channel
- **Rate limiting is critical** — 1 req/sec max with UA rotation
- **24/7 daemon over cron** — must be continuous loop, not scheduled
- **Do not assume YouTube data lives on Node Zero** — it's on K11-Alpha (ecosystem_central + people_unified)

### Merged: Cross-Reference YouTube→Instagram Strategy

YouTube usernames can be checked against Instagram via free curl:
```python
r = requests.get(f"https://www.instagram.com/{username}/",
    headers={"User-Agent": "Mozilla/5.0..."})
if r.status_code == 200:
    # Username exists on IG — can get bio, follower count, etc.
```

### Support Files

| File | Purpose |
|------|---------|
| `references/24-7-daemon-setup.md` | Merged from youtube-comment-scraping — detailed 24/7 daemon setup instructions |
| `references/channel-targets.md` | Merged from youtube-comment-scraping — sample channel list with IDs |
| `templates/multi_channel_scraper.py` | Merged from youtube-comment-scraping — reusable multi-channel scraper template |
| `references/architecture-data-location.md` | Documents the actual DB locations (ecosystem_central, people_unified, lead_scraper) and clarifies Node Zero's role |
