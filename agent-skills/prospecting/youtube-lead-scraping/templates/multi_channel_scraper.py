#!/usr/bin/env python3
"""
Multi-Channel YouTube Comment Scraper — Template
Copy this, modify the CHANNELS list, and run.

Scrapes YouTube commenter usernames from target channels for lead gen.
YouTube comments = handles/usernames (rarely real names). Feed handles
to holehe/Instagram for cross-reference enrichment.

MANDATORY: Rate limiting (1.5 req/sec) + User-Agent rotation are built in.
"""

import json, re, subprocess, sys, time, os, random
from datetime import datetime
from pathlib import Path
from youtube_comment_downloader import YoutubeCommentDownloader

# === RATE LIMIT (MANDATORY — 1-2 req/sec max) ===
REQ_PER_SEC = 1.5
_last_req = 0.0

def rate_limit():
    global _last_req
    now = time.time()
    since = now - _last_req
    if since < 1.0 / REQ_PER_SEC:
        time.sleep(1.0 / REQ_PER_SEC - since + random.uniform(0, 0.3))
    _last_req = time.time()

_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/125.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1",
]

# === EDIT THESE ===
CHANNELS = [
    # {"id": "UC...", "name": "Channel Name", "search": "channel search term"},
]
MAX_VIDEOS = 3
COMMENTS_PER_VIDEO = 100
OUTPUT_FILE = str(Path.home() / "youtube_leads.json")

def log(msg): print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

def run(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except:
        return ""

def get_channel_videos(channel):
    results = run([
        "yt-dlp", "--flat-playlist",
        "--print", "%(channel_id)s|%(id)s|%(title)s",
        "--playlist-end", str(MAX_VIDEOS * 3),
        f"ytsearch{MAX_VIDEOS * 3}:{channel['search']}"
    ])
    videos = []
    for line in results.split("\n"):
        if "|" not in line:
            continue
        parts = line.split("|")
        if len(parts) >= 3 and parts[0] == channel["id"]:
            videos.append({"id": parts[1], "title": parts[2]})
    return videos[:MAX_VIDEOS]

def is_meaningful(author):
    if not author or len(author) < 3:
        return False
    a = author.lower().strip()
    skip = {"subscribe", "youtube", "channel", "user", "admin", "guest",
            "unknown", "deleted user", "[deleted]", "none", "n/a"}
    if a in skip or a.strip().isdigit():
        return False
    return True

def load_existing():
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE) as f:
            try: return json.load(f)
            except: pass
    return []

def save_leads(new_leads):
    existing = load_existing()
    seen = set()
    for l in existing:
        seen.add(f"{l.get('username','').lower().strip('@')}|{l.get('video_id','')}")
    really_new = []
    for l in new_leads:
        key = f"{l.get('username','').lower().strip('@')}|{l.get('video_id','')}"
        if key not in seen:
            seen.add(key)
            really_new.append(l)
    existing.extend(really_new)
    with open(OUTPUT_FILE, "w") as f:
        json.dump(existing, f, indent=2)
    return len(really_new)

def main():
    log(f"=== YouTube Comment Scraper ===")
    log(f"Channels: {len(CHANNELS)}")
    downloader = YoutubeCommentDownloader()
    all_leads = []

    for ci, channel in enumerate(CHANNELS):
        log(f"\n--- {channel['name']} ---")
        videos = get_channel_videos(channel)
        if not videos:
            log(f"  No videos found")
            continue
        log(f"  {len(videos)} videos")

        for vi, video in enumerate(videos):
            log(f"  [{vi+1}/{len(videos)}] {video['title'][:55]}")

            # Rotate UA + rate limit before each API call
            downloader.session.headers.update({"User-Agent": random.choice(_USER_AGENTS)})
            rate_limit()

            url = f"https://www.youtube.com/watch?v={video['id']}"
            try:
                count = 0
                for comment in downloader.get_comments_from_url(url, sort_by=0, language='en', sleep=0):
                    author = comment.get("author", "").strip()
                    text = str(comment.get("text", ""))[:200]
                    if not is_meaningful(author):
                        continue
                    all_leads.append({
                        "name": author.lstrip("@").strip(),
                        "username": author.lstrip("@").strip(),
                        "channel": channel["name"],
                        "video_id": video["id"],
                        "video_title": video["title"],
                        "comment": text,
                        "source": f"youtube_{channel['name'].lower().replace(' ','_')}",
                        "scraped_at": datetime.now().isoformat(),
                    })
                    count += 1
                    if count >= COMMENTS_PER_VIDEO:
                        break
                log(f"    {count} commenters")
            except Exception as e:
                log(f"    ERROR: {e}")

            if ci < len(CHANNELS) - 1 or vi < len(videos) - 1:
                time.sleep(2.0)  # Between videos

    log(f"\n=== RESULTS ===")
    log(f"Total: {len(all_leads)}")
    if all_leads:
        new = save_leads(all_leads)
        log(f"New unique: {new}")
        for l in all_leads[:3]:
            log(f"  {l['name']}")
    log("Done.")

if __name__ == "__main__":
    main()
