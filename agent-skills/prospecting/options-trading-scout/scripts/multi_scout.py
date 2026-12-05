#!/usr/bin/env python3
"""
multi_scout.py — Multi-source options trading prospect discovery.

Sources:
  1. YouTube Data API v3 — video description sweep with PAGINATION (deeper than cycle 97)
  2. Reddit — HTML scrape for self-promo websites in r/options, r/thetagang, r/WallStreetBets
  3. Twitter/X — web search for options traders with personal sites

Pipeline: search → extract emails → filter brands/blocked → website meta-tag name recovery
          → DB dedup (email IN() + name match) → INSERT INTO people.people + people.emails

Uses the working YouTube API key (AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4).
"""

import json
import os
import re
import sys
import time
import urllib.parse

import requests
import psycopg2

YOUTUBE_API_KEY = "AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4"

# ─── Search terms ───────────────────────────────────────────────────────────

YOUTUBE_TERMS = [
    # Standard strategies (deeper pagination should find niche creators)
    "options trading strategies",
    "covered call writing",
    "wheel strategy options trading",
    "theta gang strategy",
    "selling options premium",
    "monthly income options",
    "options trading for beginners",
    "wheel strategy tutorial",
    "covered call income",
    "cash secured put strategy",
    "selling options for income",
    # Niche / advanced (less brand saturation)
    "0dte options strategy",
    "iron condor backtest",
    "options gamma scalping",
    "delta hedging strategy",
    "options trading podcast",
    "options trading interview",
    "theta gang trading strategy",
    "options income strategies",
    # Regional / diverse
    "options trading canada",
    "eurotank options trading",
    "options trading uk",
    "asx options trading",
]

REDDIT_URLS = [
    "https://old.reddit.com/r/options/",
    "https://old.reddit.com/r/thetagang/",
    "https://old.reddit.com/r/Scottrade/",
    "https://old.reddit.com/r/investing/comments/",
]

TWITTER_URL = "https://nitter.net/search"

# ─── Regex constants ────────────────────────────────────────────────────────

EMAIL_REGEX = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')

BLOCKED_EMAIL_PATTERNS = [
    r".*@sentry\.",
    r".*@wixpress\.",
    r".*\.(png|jpg|jpeg|gif|svg)$",
    r"^user@domain\.com$",
    r"^info@",
    r"^support@",
    r"^contact@",
    r"^noreply@",
    r"^hello@",
    r"^team@",
    r".*flags@",
    r"^api-services-support@",
    r".*@amazon\.com$",
    r".*@google\.com$",
    r".*ingest\.us\.sentry\.io",
]

BRAND_KEYWORDS = [
    "the plain bagel", "social proof", "black girl stocks", "stock dads",
    "kelvin learns investing", "financial gk", "bwb consulting", "kamikaze cash",
    "trade with me", "the smart option seller", "income options trading", "lenidy",
    "iced coffee hour", "boss wallah", "prateek singh", "wendigoon",
    "investing simplified", "investment gains", "options pilot", "bwb - business",
    "financial education", "the trading channel", "the indicator",
    "biggerpockets", "graham stephen", "the financial diet", "two minute papers",
    "more money less problems", "the trading crew", "upswing",
    "project option", "simpler trading", "market rebellion",
    "tastylive", "tastytrade", "warrior trading", "the chart guys",
    "rayner teo", "humbled", "the art of manliness",
    "ben felix", "the motley fool", ""
]

SKIP_URL_DOMAINS = [
    "youtube.com", "twitter.com", "x.com", "instagram.com",
    "facebook.com", "linkedin.com", "tiktok.com", "discord.gg",
    "wixpress.com", "sentry.io", "youtu.be", "reddit.com",
    "redd.it", "substack.com", "medium.com", "linktr.ee",
    "beacons.ai", "campsite.to", "about.me", "buymeacoffee.com",
    "twitter.com", "x.com",
]

# ─── Email / brand filtering ────────────────────────────────────────────────

def is_blocked_email(email):
    el = email.lower()
    for pattern in BLOCKED_EMAIL_PATTERNS:
        if re.match(pattern, el):
            return True
    return False

def is_brand_channel(title):
    tl = title.lower().strip()
    for brand in BRAND_KEYWORDS:
        if brand and brand in tl:
            return True
    # Reject if title has no capitalization in first word (likely a brand)
    # Accept if it looks like "FirstName LastName" or "FirstName LastName Something"
    parts = tl.split()
    if len(parts) >= 2:
        # Must start with a capitalized person name (not all-lowercase brand token)
        pass  # We'll rely on BRAND_KEYWORDS + name validation
    return False

def looks_like_person_name(title):
    """Heuristic: channel title looks like a real person's name."""
    if not title:
        return False
    title = title.strip()
    # Must have 2-4 words
    parts = title.split()
    if len(parts) < 2 or len(parts) > 4:
        return False
    # Each part must start with uppercase (rejects "the", "options", etc.)
    for p in parts:
        if p and not p[0].isupper():
            return False
    # Reject if any part is a known brand token
    lower_parts = [p.lower() for p in parts]
    reject_tokens = {"options", "option", "trading", "trader", "invest", "stock",
                     "market", "finance", "money", "income", "channel", "tv",
                     "official", "the", "and", "crew", "gang", "tips", "hub",
                     "llc", "inc", "group", "media", "studio", "network"}
    for lp in lower_parts:
        if lp in reject_tokens:
            return False
    return True

def parse_name_from_email(email):
    local = email.split("@")[0]
    if re.match(r'^[a-f0-9]{32}$', local) or len(local) > 30:
        return None
    if re.match(r'^[a-z]+\d+$', local, re.IGNORECASE):
        return None
    if "." in local:
        parts = local.split(".")
        if len(parts) >= 2 and all(len(p) >= 1 and p.isalpha() for p in parts[:2]):
            return " ".join(p.capitalize() for p in parts[:2])
    if "_" in local:
        parts = local.split("_")
        if len(parts) >= 2 and all(len(p) >= 1 and p.isalpha() for p in parts[:2]):
            return " ".join(p.capitalize() for p in parts[:2])
    parts = re.findall(r'[A-Z][a-z]+', local)
    if len(parts) >= 2:
        return " ".join(parts[:2])
    return None

def extract_website(text):
    if not text:
        return None
    urls = re.findall(r"https?://[^\s]+", text)
    for url in urls:
        url = url.rstrip(".,;:!?\"')")
        url_lower = url.lower()
        if any(skip in url_lower for skip in SKIP_URL_DOMAINS):
            continue
        return url
    return None

def scrape_website_for_name(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return None
        html = resp.text
        for pattern in [
            r'<meta\s+name=["\']author["\']\s+content=["\']([^"\']+)["\']',
            r'<meta\s+property=["\']og:author["\']\s+content=["\']([^"\']+)["\']',
            r'\"@type\"\s*:\s*\"Person\"[^}]*\"name\"\s*:\s*\"([^\"]+)\"',
            r'\"author\"\s*:\s*\{[^}]*\"name\"\s*:\s*\"([^\"]+)\"',
        ]:
            m = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
            if m:
                name = m.group(1).strip()
                if looks_like_person_name(name) or 2 <= len(name.split()) <= 4:
                    return name
        return None
    except Exception:
        return None

def scrape_website_for_emails(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return []
        return extract_emails(resp.text)
    except Exception:
        return []

def extract_emails(text):
    if not text:
        return []
    return EMAIL_REGEX.findall(text)

# ─── YouTube API ────────────────────────────────────────────────────────────

def yt_search_videos(query, max_results=50, page_token=None):
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY,
    }
    if page_token:
        params["pageToken"] = page_token
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return [], None
    data = resp.json()
    return data.get("items", []), data.get("nextPageToken")

def yt_get_video_details(video_ids):
    if not video_ids:
        return {}
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {"part": "snippet", "id": ",".join(video_ids), "key": YOUTUBE_API_KEY}
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return {}
    return {item["id"]: item for item in resp.json().get("items", [])}

def yt_get_channel_details(channel_ids):
    if not channel_ids:
        return {}
    url = "https://www.googleapis.com/youtube/v3/channels"
    params = {
        "part": "snippet,brandingSettings",
        "id": ",".join(channel_ids),
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return {}
    return {item["id"]: item for item in resp.json().get("items", [])}

def youtube_sweep():
    """Run YouTube video-description sweep with pagination."""
    prospects = []
    seen_emails = set()

    for term in YOUTUBE_TERMS:
        print(f"\n🔍 YouTube: '{term}'")
        page_token = None
        for page in range(3):  # 3 pages × 50 = 150 videos per term
            videos, page_token = yt_search_videos(term, max_results=50, page_token=page_token)
            if not videos:
                break

            video_ids = [v["id"]["videoId"] for v in videos if "videoId" in v.get("id", {})]
            video_details = yt_get_video_details(video_ids)
            channel_ids = list({v["snippet"]["channelId"] for v in videos})
            channel_details = yt_get_channel_details(channel_ids)

            for video in videos:
                vid = video["id"]["videoId"]
                cid = video["snippet"]["channelId"]
                video_info = video_details.get(vid, {})
                description = video_info.get("snippet", {}).get("description", "")

                channel_info = channel_details.get(cid, {})
                channel_snippet = channel_info.get("snippet", {})
                channel_title = channel_snippet.get("title", "")
                channel_description = channel_snippet.get("description", "")
                branding = channel_info.get("brandingSettings", {})
                branding_email = branding.get("channel", {}).get("email", "")

                if is_brand_channel(channel_title) or not looks_like_person_name(channel_title):
                    continue

                all_emails = []
                if branding_email:
                    all_emails.append(branding_email)
                all_emails.extend(extract_emails(description))
                all_emails.extend(extract_emails(channel_description))

                filtered = []
                for email in all_emails:
                    el = email.lower()
                    if el in seen_emails or is_blocked_email(email):
                        continue
                    seen_emails.add(el)
                    filtered.append(email)

                if not filtered:
                    continue

                website = extract_website(description)
                name = None
                if website:
                    name = scrape_website_for_name(website)

                if not name:
                    name = parse_name_from_email(filtered[0])

                if name and len(name.split()) >= 2:
                    parts = name.split()
                    first, last = parts[0], " ".join(parts[1:])
                    if len(first) <= 1:
                        continue
                    for email in filtered:
                        prospects.append({
                            "first_name": first,
                            "last_name": last,
                            "email": email,
                            "source_type": "youtube",
                            "channel": channel_title,
                            "query": term,
                            "website": website or "",
                        })
                        print(f"   ✅ {first} {last} <{email}> (channel: {channel_title})")

            time.sleep(0.3)  # rate limit

    return prospects

# ─── Reddit HTML scrape ─────────────────────────────────────────────────────

def scrape_reddit():
    """Scrape Reddit HTML pages for self-promo website links from commenters."""
    prospects = []
    seen_emails = set()

    for url in REDDIT_URLS:
        print(f"\n🔍 Reddit: {url}")
        try:
            headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code != 200:
                print(f"  Reddit returned {resp.status_code}")
                continue
            html = resp.text

            # Find website/profile links in user flair / about section
            # Look for common patterns: "Website:", "Link:", etc.
            website_links = re.findall(r'href="(https?://[^"]+)"', html)
            for wl in website_links:
                wl_lower = wl.lower()
                if any(skip in wl_lower for skip in SKIP_URL_DOMAINS + ["reddit.com", "redd.it"]):
                    continue
                # Try scraping the website for name + email
                name = scrape_website_for_name(wl)
                emails = scrape_website_for_emails(wl)
                for email in emails:
                    el = email.lower()
                    if el in seen_emails or is_blocked_email(email):
                        continue
                    seen_emails.add(el)
                    if name and len(name.split()) >= 2:
                        parts = name.split()
                        first, last = parts[0], " ".join(parts[1:])
                        prospects.append({
                            "first_name": first,
                            "last_name": last,
                            "email": email,
                            "source_type": "reddit",
                            "channel": wl,
                            "query": "reddit-" + url.split("/")[-2],
                            "website": wl,
                        })
                        print(f"   ✅ Reddit: {first} {last} <{email}> (site: {wl})")
                    else:
                        print(f"   ⚠️ Reddit: {email} (no name from {wl})")

        except Exception as e:
            print(f"  Reddit error: {e}")

    return prospects

# ─── Twitter/X scrape ─────────────────────────────────────────────────────────

def scrape_twitter():
    """Scrape Twitter/X search results for options trading profiles with websites."""
    prospects = []
    seen_emails = set()

    search_terms = ["options trading", "covered call", "wheel strategy", "theta gang", "options income"]

    for term in search_terms:
        print(f"\n🔍 Twitter: '{term}'")
        # Try nitter instances
        nitter_instances = [
            "https://nitter.net",
            "https://nitter.lucide-web.info",
            "https://nitter.suumitsu.eu",
            "https://nitter.nicfab.dev",
            "https://nitter.fusme.space",
        ]
        for instance in nitter_instances:
            url = f"{instance}/search?f=users&q={urllib.parse.quote_plus(term)}"
            try:
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                resp = requests.get(url, headers=headers, timeout=10)
                if resp.status_code != 200:
                    continue
                html = resp.text
                # Extract profile links
                profile_links = re.findall(r'href="(/@[^"]+)"', html)
                for prof in profile_links[:10]:
                    prof_url = f"{instance}{prof}"
                    # Try to get profile page
                    p_resp = requests.get(prof_url, headers=headers, timeout=10)
                    if p_resp.status_code != 200:
                        continue
                    p_html = p_resp.text
                    # Look for website link
                    web_match = re.search(r'href="(https?://[^"]+)"', p_html)
                    if web_match:
                        wl = web_match.group(1)
                        if any(s in wl for s in ["nitter", "twitter", "x.com", "x.com"]):
                            continue
                        name = scrape_website_for_name(wl)
                        emails = scrape_website_for_emails(wl)
                        for email in emails:
                            el = email.lower()
                            if el in seen_emails or is_blocked_email(email):
                                continue
                            seen_emails.add(el)
                            if name and len(name.split()) >= 2:
                                parts = name.split()
                                first, last = parts[0], " ".join(parts[1:])
                                prospects.append({
                                    "first_name": first,
                                    "last_name": last,
                                    "email": email,
                                    "source_type": "twitter",
                                    "channel": prof,
                                    "query": term,
                                    "website": wl,
                                })
                                print(f"   ✅ Twitter: {first} {last} <{email}>")
                break  # if instance works, no need to try others
            except Exception:
                continue
        time.sleep(0.5)

    return prospects

# ─── DB operations ──────────────────────────────────────────────────────────

def db_dedup_emails(emails_list):
    if not emails_list:
        return set()
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    placeholders = ",".join(["%s"] * len(emails_list))
    cur.execute(f"SELECT LOWER(email) FROM people.emails WHERE LOWER(email) IN ({placeholders})", [e.lower() for e in emails_list])
    existing = set(row[0] for row in cur.fetchall())
    cur.close()
    conn.close()
    return existing

def db_insert_prospect(first_name, last_name, email):
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email) "
            "VALUES (%s, %s, 'options-scout', ARRAY['options_trading'], 'new', %s) RETURNING id",
            (first_name, last_name, email)
        )
        person_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'options-scout') "
            "ON CONFLICT (person_id, email) DO NOTHING",
            (person_id, email)
        )
        conn.commit()
        cur.close()
        conn.close()
        return person_id
    except psycopg2.IntegrityError as e:
        conn.rollback()
        cur.close()
        conn.close()
        return None
    except Exception as e:
        conn.rollback()
        cur.close()
        conn.close()
        print(f"  DB error: {e}")
        return None

# ─── Main ───────────────────────────────────────────────────────────────────

def main():
    all_prospects = []

    # Phase 1: YouTube
    print("=" * 60)
    print("📺 PHASE 1: YouTube Video Description Sweep")
    print("=" * 60)
    yt_prospects = youtube_sweep()
    all_prospects.extend(yt_prospects)

    # Phase 2: Reddit
    print("\n" + "=" * 60)
    print("🔴 PHASE 2: Reddit HTML Scrape")
    print("=" * 60)
    rd_prospects = scrape_reddit()
    all_prospects.extend(rd_prospects)

    # Phase 3: Twitter
    print("\n" + "=" * 60)
    print("🐦 PHASE 3: Twitter/X Scrape")
    print("=" * 60)
    tw_prospects = scrape_twitter()
    all_prospects.extend(tw_prospects)

    # Deduplicate by email within results
    seen = set()
    deduped = []
    for p in all_prospects:
        if p["email"].lower() not in seen:
            seen.add(p["email"].lower())
            deduped.append(p)

    print(f"\n{'=' * 60}")
    print(f"Total unique candidates: {len(deduped)}")

    # DB dedup
    all_emails = [p["email"] for p in deduped]
    existing = db_dedup_emails(all_emails)
    fresh = [p for p in deduped if p["email"].lower() not in existing]
    print(f"  DB dedup: {len(existing)} already in DB, {len(fresh)} fresh")

    inserted = 0
    inserted_ids = []
    for p in fresh:
        pid = db_insert_prospect(p["first_name"], p["last_name"], p["email"])
        if pid:
            inserted += 1
            inserted_ids.append(pid)
            print(f"  INSERTED: {p['first_name']} {p['last_name']} <{p['email']}> → id={pid} ({p['source_type']})")

    print(f"\n{'=' * 60}")
    print(f"SUMMARY: {len(deduped)} candidates, {len(fresh)} fresh, {inserted} inserted")
    if inserted_ids:
        print(f"IDs: {inserted_ids}")

    # Save all prospects
    with open("/tmp/multi_scout_prospects.json", "w") as f:
        json.dump(deduped, f, indent=2)
    print(f"Saved to /tmp/multi_scout_prospects.json")

    return deduped

if __name__ == "__main__":
    main()
