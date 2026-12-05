# YouTube Multi-Channel Comment Scraper — 24/7 Daemon

## Overview
A 24/7 continuous daemon that scrapes commenter usernames from **150+ YouTube channels** across 16 categories and inserts them into `lead_scraper.oliabo_leads` with `status='pending_maigret'`.

Script: `/home/successbrian/.hermes/profiles/altair/scripts/youtube_daemon.py`
Start: `terminal(background=true, workdir=scripts)`
Persistence: `@reboot` crontab entry or systemd service

## Architecture

### Daemon vs Cron
- **Old approach (v1):** Cron job every 2 hours — missed new content between cycles
- **Current (v2):** 24/7 background daemon — continuous `while True` loop, 30-min sleep between full passes
- **Pattern:** Same as the MSV daemons — pick up work, process, sleep, repeat

### Per-Cycle Pipeline
1. **BUILD SEEN CACHE** — Load all existing `youtube_*` source URLs from DB into memory (set, ~50K entries)
2. **SEARCH** — For each channel, yt-dlp searches for channel-name videos, filters by channel ID
3. **COMMENT EXTRACTION** — `youtube_comment_downloader` library (in people-discovery venv, NOT system python)
4. **DEDUP** — Check in-memory seen cache, skip duplicates
5. **DB INSERT** — Batch inserts (50 per batch), `ON CONFLICT DO NOTHING`

### Rate Limiting & Politeness
- **1-2 req/sec max** — global rate limiter before every YouTube API call
- **1.5-3s random delay** between video operations
- **6+ rotating User-Agents** — Chrome/Mac/Linux/Win, Firefox, Android, iOS
- Library `sleep=0` (we handle rate limiting externally)

## 150+ Channels by Category
All channel IDs in the daemon script. Categories:
Health, Wealth/Finance, Business, AI/Tech, Marketing, Crypto, Network Marketing, Conservative/Political, Science, History/Geography, Education, Faith, Gaming, plus the original 8.

### Finding a Channel ID
```bash
yt-dlp --flat-playlist --print "%(channel_id)s|%(channel)s" --playlist-end 1 "ytsearch:[channel name] official channel"
```

### Adding a New Channel
Add to the CHANNELS list in the daemon. Restart the daemon to pick it up.

## DB Insertion
- Target: `ecosystem_central.lead_scraper.oliabo_leads`
- `city='national'`
- `source='youtube_[channel]'` (e.g. `youtube_gundry_md`)
- `source_url='youtube_[username]'` (dedup key)
- `status='pending_maigret'` — NOT 'new' (MSV scraper won't touch it)
- `msv_status='skip'` — extra guard against MSV API waste
- `social_status='pending'`
- **person_uuid=NULL** — MUST be explicit. Default `gen_random_uuid()` violates FK.

## Maigret Pipeline Integration
```
YouTube Daemon (24/7) -> oliabo_leads [pending_maigret] -> Maigret Daemon (24/7) -> enriched / no_contact_found
```

The maigret enricher runs as a separate daemon consuming `pending_maigret` leads. See `references/maigret-username-enrichment.md`.

## Lead Quality Reality (June 2026)
1,094 handles tested from 150+ channels: **0% real names** (all handles/usernames). 64 processed through maigret: **0 cross-platform matches beyond YouTube**. This is primarily a volume play — let it run 24/7, accumulate thousands of handles, occasionally one matches to Instagram/Twitter and reveals a real identity.

## Dependencies
- `yt-dlp` (system) — video search
- `youtube_comment_downloader` (pip in people-discovery venv) — comment extraction
- `psql` — DB insertion
- Python 3.11+ (script uses people-discovery venv's python3)
