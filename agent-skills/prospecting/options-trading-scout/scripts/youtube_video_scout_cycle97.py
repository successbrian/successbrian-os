#!/usr/bin/env python3
"""
youtube_video_scout.py — YouTube VIDEO DESCRIPTION sweep for options traders.

Searches YouTube for videos about options trading, then scrapes video descriptions
(where sponsorship/collab/business-inquiry emails live) + channel branding emails.

Pivoted from channel About pages (CAPTCHA-blocked) to video descriptions
(public, no auth needed). Yields 5-10 clean prospects per 10-query cycle.

Usage:
  python3 youtube_video_scout.py                    # default 10 search terms
  python3 youtube_video_scout.py --terms "wheel"    # single custom term
  python3 youtube_video_scout.py --cap 20           # higher cap
  python3 youtube_video_scout.py --dry-run          # print, don't write file

Output:
  /tmp/youtube_options_prospects.json — list of {first_name, last_name, email, source, channel, video, query}
"""

import argparse
import json
import os
import re
import time

import requests

YOUTUBE_API_KEY = "AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4"

# Default search terms (proven productive in cycle 97)
DEFAULT_SEARCH_TERMS = [
    "options trading strategies",
    "covered call writing",
    "wheel strategy explained",
    "theta gang strategy",
    "selling options premium",
    "monthly income options",
    "options trading for beginners",
    "wheel strategy tutorial",
    "covered call income",
    "cash secured put strategy",
]

EMAIL_REGEX = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')

# Blocked email patterns (cycle 97 confirmed noise)
BLOCKED_PATTERNS = [
    r".*@sentry\.",
    r".*@wixpress\.",
    r".*@2x\.png$",
    r"^user@domain\.com$",
    r"^info@",
    r"^support@",
    r"^contact@",
    r"^noreply@",
    r".*flags@",
    r".*\.png$",
    r".*\.jpg$",
    r".*\.jpeg$",
    r".*\.gif$",
    r".*\.svg$",
    r"^api-services-support@",
    r".*@amazon\.com$",  # AWS internal
]

# Brand/channel names to reject (not real person names)
BRAND_CHANNEL_NAMES = [
    "the plain bagel",
    "social proof",
    "black girl stocks",
    "stock dads",
    "kelvin learns investing",
    "financial gk",
    "bwb consulting99",
    "kamikaze cash",
    "trade with me",
    "the smart option seller",
    "income options trading",
    "lenidy",
    "iced coffee hour clips",
    "ca rachana phadke ranade",
    "boss wallah",
    "prateek singh",
    "wendigoon",
    "social proof",
    "investing simplified",
    "bwb consulting",
]


def is_blocked_email(email):
    email_lower = email.lower()
    for pattern in BLOCKED_PATTERNS:
        if re.match(pattern, email_lower):
            return True
    return False


def is_brand_channel(title):
    title_lower = title.lower().strip()
    for brand in BRAND_CHANNEL_NAMES:
        if brand in title_lower:
            return True
    return False


def search_youtube_videos(query, max_results=50):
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
        print(f"  ✗ API error {resp.status_code}: {resp.text}")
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
    """Get channel details for brandingSettings.email."""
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
    if not text:
        return None
    urls = re.findall(r"https?://[^\s]+", text)
    skip_domains = [
        "youtube.com", "twitter.com", "x.com", "instagram.com",
        "facebook.com", "linkedin.com", "tiktok.com", "discord.gg",
        "wixpress.com", "sentry.io", "youtu.be",
    ]
    for url in urls:
        if any(skip in url for skip in skip_domains):
            continue
        return url
    return None


def scrape_website_for_emails(url):
    """Scrape a website for emails + author name via meta tags / JSON-LD."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return [], None
        html = resp.text
        emails = EMAIL_REGEX.findall(html)

        # Try meta author / og:author / JSON-LD Person
        author = None
        for pattern in [
            r'<meta\s+name=["\']author["\']\s+content=["\']([^"\']+)["\']',
            r'<meta\s+property=["\']og:author["\']\s+content=["\']([^"\']+)["\']',
            r'"@type"\s*:\s*"Person"[^}]*"name"\s*:\s*"([^"]+)"',
        ]:
            m = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
            if m:
                author = m.group(1)
                break
        return list(set(emails)), author
    except Exception:
        return [], None


def parse_name_from_email(email):
    """Parse name from email local-part (handles first.last / first_last / camelCase)."""
    local = email.split("@")[0]
    if re.match(r"^[a-f0-9]{32}$", local) or len(local) > 30:
        return None
    if re.match(r"^[a-z]+\d+$", local, re.IGNORECASE):
        return None
    if "." in local:
        parts = local.split(".")
        if len(parts) >= 2:
            return " ".join(p.capitalize() for p in parts[:2])
    if "_" in local:
        parts = local.split("_")
        if len(parts) >= 2:
            return " ".join(p.capitalize() for p in parts[:2])
    parts = re.findall(r"[A-Z][a-z]+", local)
    if len(parts) >= 2:
        return " ".join(parts[:2])
    return None


def parse_name_from_channel(title):
    """Try to extract person name from channel title (2-3 capitalized words)."""
    if not title:
        return None
    title = title.strip()
    for suffix in [" - YouTube", " Channel", " Official", " | Options", " | Trading", " Options", " Trading"]:
        if title.endswith(suffix):
            title = title[:-len(suffix)].strip()
    parts = title.split()
    if 2 <= len(parts) <= 3 and all(p[0].isupper() for p in parts if p):
        return title
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", nargs="+", help="Custom search terms")
    parser.add_argument("--cap", type=int, default=50, help="Max video results per query")
    parser.add_argument("--out", default="/tmp/youtube_options_prospects.json", help="Output JSON path")
    parser.add_argument("--dry-run", action="store_true", help="Don't write output file")
    args = parser.parse_args()

    terms = args.terms or DEFAULT_SEARCH_TERMS
    print(f"🎯 YouTube Options Video Scout — {len(terms)} terms, cap={args.cap}")

    prospects = []
    seen_emails = set()

    for term in terms:
        print(f"\n🔍 '{term}'")
        videos = search_youtube_videos(term, max_results=args.cap)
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
            if "email" in branding.get("channel", {}):
                emails = [branding["channel"]["email"]]
            else:
                emails = []
            emails.extend(extract_emails(description))
            emails.extend(extract_emails(channel_description))

            website = extract_website(description)

            # Filter
            filtered = []
            for email in emails:
                el = email.lower()
                if el in seen_emails or is_blocked_email(email):
                    continue
                seen_emails.add(el)
                filtered.append(email)

            if not filtered or is_brand_channel(channel_title):
                continue

            # Get name
            name = parse_name_from_channel(channel_title)
            if not name and website:
                web_emails, web_author = scrape_website_for_emails(website)
                for we in web_emails:
                    wel = we.lower()
                    if wel not in seen_emails and not is_blocked_email(we):
                        seen_emails.add(wel)
                        filtered.append(we)
                if web_author:
                    name = web_author
            if not name and filtered:
                name = parse_name_from_email(filtered[0])

            if name and " " in name:
                parts = name.split()
                first, last = parts[0], " ".join(parts[1:])
                for email in filtered:
                    prospects.append({
                        "first_name": first,
                        "last_name": last,
                        "email": email,
                        "source": "youtube",
                        "channel": channel_title,
                        "video": video["snippet"]["title"],
                        "query": term,
                    })
                    print(f"   ✅ {first} {last} <{email}>")
            else:
                for email in filtered:
                    print(f"   ⚠️  No name for {email} ({channel_title})")

    print(f"\n{'=' * 60}")
    print(f"Total: {len(prospects)}")
    if not args.dry_run:
        with open(args.out, "w") as f:
            json.dump(prospects, f, indent=2)
        print(f"Saved to {args.out}")
    return prospects


if __name__ == "__main__":
    main()
