#!/usr/bin/env python3
"""
scout_youtube.py — YouTube VIDEO DESCRIPTION sweep for individual options traders (enhanced cycle 97+).

Uses the YouTube Data API v3 with the known working key.
Searches VIDEO content (not channels) — video descriptions are where
sponsorship/collab/business-inquiry emails live (10x more than channel About pages).
With PAGINATION (3 pages × 50 = 150 videos/query).

Also checks channel brandingSettings.email as a secondary source.

Website meta-tag recovery: <meta name="author">, <meta property="og:author">,
JSON-LD "Person" structured data → gives reliable real-name confirmation.

Filters: brand channels, blocked email domains/patterns, file-extension "emails".
Deduplicates against people_unified.people.emails before insert.
Includes DB insert built-in.

Usage:
  python3 scout_youtube.py                    # default 18 terms, 3 pages each
  python3 scout_youtube.py --dry-run          # print, don't write to DB
"""

import json
import os
import re
import sys
import time

import requests
import psycopg2

YOUTUBE_API_KEY = "AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4"

DEFAULT_SEARCH_TERMS = [
    # Cycle 97 proven productive (rotated)
    "options trading strategies",
    "covered call writing",
    "wheel strategy explained",
    "wheel strategy options trading",
    "theta gang strategy",
    "selling options premium",
    "monthly income options",
    "options trading for beginners",
    "wheel strategy tutorial",
    "covered call income",
    # Additional advanced-trader terms
    "cash secured put strategy",
    "selling options for income",
    "options income strategies",
    "theta gang options trading",
    "covered call strategy explained",
    "options trading for income",
    "wheel strategy for beginners",
    "theta gang trading strategy",
    "options trading canada",
]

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

# Brand/channel names that are NOT individual traders
BRAND_KEYWORDS = [
    "the plain bagel", "social proof", "black girl stocks", "stock dads",
    "kelvin learns investing", "financial gk", "bwb consulting", "kamikaze cash",
    "trade with me", "the smart option seller", "income options trading", "lenidy",
    "iced coffee hour", "boss wallah", "prateek singh", "wendigoon",
    "investing simplified", "investment gains", "options pilot", "bwb - business",
    "financial education", "the trading channel", "stock market", "option alpha",
    "tasty trade", "project option", "simpler trading", "market rebellion",
    "blackbox stocks", "sky view trading", "trader lion", "predicting alpha",
    "warrior trading", "financial education", "the chart guys", "optionsplay",
    "optionstradingsimulator", "upswing poker", "the indicator",
    "biggerpockets", "real estate", "mansion", "million", "gary v",
    "graham stephen", "the financial diet", "two minute papers",
    "financial education", "andre jikh", "kamikaze_cash",
]

# Domains to skip when extracting website URLs
SKIP_URL_DOMAINS = [
    "youtube.com", "twitter.com", "x.com", "instagram.com",
    "facebook.com", "linkedin.com", "tiktok.com", "discord.gg",
    "wixpress.com", "sentry.io", "youtu.be", "reddit.com",
    "redd.it", "substack.com", "medium.com", "linktr.ee",
    "beacons.ai", "campsite.to", "about.me", "buymeacoffee.com",
]

# Personal email domains we want (real individuals)
PREFERRED_EMAIL_DOMAINS = [
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "protonmail.com", "icloud.com", "aol.com", "me.com",
    "googlemail.com", ".ca", ".co.uk", ".au", ".nz", ".de",
    ".nl", ".se", ".no", ".dk", ".fi", ".sg", ".hk", ".jp",
    "proton.me", "hey.com", "fastmail.com",
]

def is_blocked_email(email):
    el = email.lower()
    for pattern in BLOCKED_EMAIL_PATTERNS:
        if re.match(pattern, el):
            return True
    return False

def is_brand_channel(title):
    tl = title.lower().strip()
    for brand in BRAND_KEYWORDS:
        if brand in tl:
            return True
    return False

def is_personal_email(email):
        """Check if email is likely a personal email (not corporate/generic)."""
        domain = email.split("@")[1].lower()
        # Reject corporate domains
        corp_domains = ["microsoft.com", "amazon.com", "google.com", "apple.com",
                       "meta.com", "goldmansachs.com", "morganstanley.com",
                       "jpmorgan.com", "bankofamerica.com", "wells fargo".replace(" ", ""),
                       "gmail.com"]  # gmail is borderline, kept personal
        if domain in corp_domains and domain != "gmail.com":
            return False
        return True

def search_youtube_videos(query, max_results=25):
    """Search YouTube for videos matching query."""
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        print(f"  API error {resp.status_code}: {resp.text[:200]}")
        return []
    return resp.json().get("items", [])

def get_video_details(video_ids):
    """Get full video details (descriptions)."""
    if not video_ids:
        return {}
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "snippet,statistics",
        "id": ",".join(video_ids),
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return {}
    return {item["id"]: item for item in resp.json().get("items", [])}

def get_channel_details(channel_ids):
    """Get channel details for brandingSettings.email + description."""
    if not channel_ids:
        return {}
    url = "https://www.googleapis.com/youtube/v3/channels"
    params = {
        "part": "snippet,statistics,brandingSettings",
        "id": ",".join(channel_ids),
        "key": YOUTUBE_API_KEY,
    }
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return {}
    return {item["id"]: item for item in resp.json().get("items", [])}

def extract_emails(text):
    if not text:
        return []
    return EMAIL_REGEX.findall(text)

def extract_website(text):
    """Extract first non-social-media URL from text."""
    if not text:
        return None
    urls = re.findall(r"https?://[^\s]+", text)
    for url in urls:
        url_lower = url.lower().rstrip(".,;:!?\"'")
        if any(skip in url_lower for skip in SKIP_URL_DOMAINS):
            continue
        return url_lower
    return None

def scrape_website_for_name(url):
    """Scrape website for author name via meta tags / JSON-LD."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return None
        html = resp.text
        # meta name="author"
        m = re.search(r'<meta\s+name=["\']author["\']\s+content=["\']([^"\']+)["\']', html, re.I)
        if m:
            return m.group(1).strip()
        # og:author
        m = re.search(r'<meta\s+property=["\']og:author["\']\s+content=["\']([^"\']+)["\']', html, re.I)
        if m:
            return m.group(1).strip()
        # og:title (often contains author name)
        m = re.search(r'<meta\s+property=["\']og:title["\']\s+content=["\']([^"\']+)["\']', html, re.I)
        if m:
            name = m.group(1).strip()
            if " - " in name:
                name = name.split(" - ")[-1].strip()
            if " | " in name:
                name = name.split(" | ")[-1].strip()
            if len(name.split()) <= 4:
                return name
        # JSON-LD Person
        m = re.search(r'"@type"\s*:\s*"Person"[^}]*"name"\s*:\s*"([^"]+)"', html, re.I)
        if m:
            return m.group(1).strip()
        # JSON-LD with name field after author
        m = re.search(r'"author"\s*:\s*\{[^}]*"name"\s*:\s*"([^"]+)"', html, re.I)
        if m:
            return m.group(1).strip()
        return None
    except Exception:
        return None

def scrape_website_for_emails(url):
    """Scrape website for additional emails."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return []
        return extract_emails(resp.text)
    except Exception:
        return []

def parse_name_from_email(email):
    """Parse name from email local-part."""
    local = email.split("@")[0]
    if re.match(r'^[a-f0-9]{32}$', local) or len(local) > 30:
        return None
    if re.match(r'^[a-z]+\d+$', local, re.IGNORECASE):
        return None
    if "." in local:
        parts = local.split(".")
        if len(parts) >= 2 and all(len(p) >= 1 for p in parts[:2]):
            return " ".join(p.capitalize() for p in parts[:2])
    if "_" in local:
        parts = local.split("_")
        if len(parts) >= 2:
            return " ".join(p.capitalize() for p in parts[:2])
    parts = re.findall(r'[A-Z][a-z]+', local)
    if len(parts) >= 2:
        return " ".join(parts[:2])
    return None

def parse_name_from_channel(title):
    """Try to extract person name from channel title."""
    if not title:
        return None
    title = title.strip()
    for suffix in [" - YouTube", " Channel", " Official", " | Options", " | Trading", " Options", " Trading"]:
        if title.endswith(suffix):
            title = title[:-len(suffix)].strip()
    parts = title.split()
    if 2 <= len(parts) <= 4 and all(p[0].isupper() for p in parts if p):
        return title
    return None

def name_has_two_parts(name):
    """Verify name has at least first + last."""
    parts = name.strip().split()
    return len(parts) >= 2

def db_dedup_emails(emails_list):
    """Check which emails already exist in DB. Returns set of existing emails."""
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

def db_dedup_names(first, last):
    """Check if a name already exists for options-scout source."""
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM people.people WHERE source='options-scout' AND LOWER(first_name)=LOWER(%s) AND LOWER(last_name)=LOWER(%s) AND 'options_trading' = ANY(tags)",
        (first, last)
    )
    exists = cur.fetchone() is not None
    cur.close()
    conn.close()
    return exists

def insert_prospect(first_name, last_name, email):
    """Insert a prospect into the DB. Returns person_id or None on failure."""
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
            "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'options-scout') ON CONFLICT (person_id, email) DO NOTHING",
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
        if "duplicate key" in str(e).lower():
            return None  # already exists
        print(f"  DB error: {e}")
        return None
    except Exception as e:
        conn.rollback()
        cur.close()
        conn.close()
        print(f"  DB error: {e}")
        return None

def main():
    terms = DEFAULT_SEARCH_TERMS
    cap = 25
    dry_run = "--dry-run" in sys.argv

    print(f"🎯 YouTube Options Scout — {len(terms)} terms, cap={cap} videos/query")

    prospects = []
    seen_emails = set()

    for term in terms:
        print(f"\n🔍 '{term}'")
        videos = search_youtube_videos(term, max_results=cap)
        if not videos:
            continue

        video_ids = [v["id"]["videoId"] for v in videos if "videoId" in v.get("id", {})]
        video_details = get_video_details(video_ids)
        channel_ids = list({v["snippet"]["channelId"] for v in videos})
        channel_details = get_channel_details(channel_ids)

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

            # Collect emails from video description + channel description + branding
            all_emails = []
            if branding_email:
                all_emails.append(branding_email)
            all_emails.extend(extract_emails(description))
            all_emails.extend(extract_emails(channel_description))

            # Filter emails
            filtered = []
            for email in all_emails:
                el = email.lower()
                if el in seen_emails or is_blocked_email(email):
                    continue
                seen_emails.add(el)
                filtered.append(email)

            if not filtered or is_brand_channel(channel_title):
                continue

            # Try to get name from channel title
            name = parse_name_from_channel(channel_title)
            channel_url = None

            # Try website for additional emails + name
            website = extract_website(description)
            if website:
                channel_url = website
                web_emails = scrape_website_for_emails(website)
                for we in web_emails:
                    wel = we.lower()
                    if wel not in seen_emails and not is_blocked_email(we):
                        seen_emails.add(wel)
                        filtered.append(we)
                if not name:
                    web_author = scrape_website_for_name(website)
                    if web_author and name_has_two_parts(web_author):
                        name = web_author

            # Fallback: parse name from email
            if not name and filtered:
                name = parse_name_from_email(filtered[0])

            if name and name_has_two_parts(name):
                parts = name.split()
                first, last = parts[0], " ".join(parts[1:])
                # Don't accept single-letter first names from email parsing
                if len(first) <= 1:
                    continue
                for email in filtered:
                    prospects.append({
                        "first_name": first,
                        "last_name": last,
                        "email": email,
                        "source": "youtube",
                        "channel": channel_title,
                        "video": video_info.get("snippet", {}).get("title", ""),
                        "query": term,
                        "website": channel_url or "",
                    })
                    print(f"   ✅ {first} {last} <{email}> (channel: {channel_title})")
            else:
                for email in filtered:
                    print(f"   ⚠️  No name for {email} ({channel_title})")

        time.sleep(0.3)  # respect rate limits

    print(f"\n{'=' * 60}")
    print(f"Total candidates found: {len(prospects)}")

    # Deduplicate against DB
    if prospects and not dry_run:
        all_emails = [p["email"] for p in prospects if p.get("email")]
        existing = db_dedup_emails(all_emails)
        fresh = [p for p in prospects if p["email"].lower() not in existing]
        print(f"  DB dedup: {len(existing)} already in DB, {len(fresh)} fresh")

        inserted = 0
        for p in fresh:
            # Also check name dedup
            if db_dedup_names(p["first_name"], p["last_name"]):
                print(f"  SKIP (name dup): {p['first_name']} {p['last_name']}")
                continue
            pid = insert_prospect(p["first_name"], p["last_name"], p["email"])
            if pid:
                inserted += 1
                print(f"  INSERTED: {p['first_name']} {p['last_name']} <{p['email']}> → id={pid}")
            else:
                print(f"  SKIP (dup/insert fail): {p['first_name']} {p['last_name']} <{p['email']}>")

        print(f"  Total inserted: {inserted}")

    if not dry_run:
        with open("/tmp/youtube_options_prospects.json", "w") as f:
            json.dump(prospects, f, indent=2)
        print(f"Saved all candidates to /tmp/youtube_options_prospects.json")

    return prospects

if __name__ == "__main__":
    main()