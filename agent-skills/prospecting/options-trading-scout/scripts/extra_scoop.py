#!/usr/bin/env python3
"""
extra_scoop.py — Second-pass YouTube + Reddit + Twitter scout with STRICTER filtering.

Focuses on niche search terms that surface individual traders, not brand channels.
Uses YouTube API with pagination. Also scrapes Reddit old.reddit.com HTML for
user website links, and Twitter via nitter.
"""

import json
import re
import time
import urllib.parse

import requests
import psycopg2

YOUTUBE_API_KEY = "AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4"

EMAIL_REGEX = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')

# Stricter blocklist — reject emails where local-part or domain looks like a brand
BLOCKED_EMAIL_PATTERNS = [
    r".*@sentry\.",
    r".*@wixpress\.",
    r".*\.(png|jpg|jpeg|gif|svg)$",
    r"^user@domain\.com$",
    r"^info@", r"^support@", r"^contact@", r"^noreply@",
    r"^hello@", r"^team@", r".*flags@",
    r"^api-services-support@",
    r".*@amazon\.com$",
    r".*@google\.com$",
    r".*ingest\.us\.sentry\.io",
    # Brand/local-part patterns
    r"^commercial@", r"^business@", r"^invest@", r"^investor@",
    r"^trading@", r"^trade@", r"^portfolio@", r"^crypto\.portfolio",
    r"^collab", r"^partner", r"^sponsor",
    r"^entrepreneur", r"^education", r"^podcast",
]

# Brand keywords — reject if channel title contains these
BRAND_KEYWORDS = {
    "the plain bagel", "social proof", "black girl stocks", "stock dads",
    "kelvin learns investing", "financial gk", "bwb", "kamikaze cash",
    "trade with me", "the smart option seller", "income options trading", "lenidy",
    "iced coffee hour", "boss wallah", "prateek singh", "wendigoon",
    "investing simplified", "investment gains", "options pilot",
    "financial education", "the trading channel", "the indicator",
    "biggerpockets", "graham stephen", "the financial diet", "two minute papers",
    "more money less problems", "the trading crew", "upswing",
    "project option", "simpler trading", "market rebellion",
    "tastylive", "tastytrade", "warrior trading", "the chart guys",
    "rayner teo", "humbled", "ben felix", "the motley fool",
    "diamond nestegg", "mitchell financial", "podcast with",
    "education jack", "entrepreneur investor", "crypto portfolio",
    "pushkarraj", "taxalchemy", "saheli", "marcos milla",
    "darius jamal", "sagar sinha",  # already in DB from earlier run
    "andrei jikh", "mark tilbury", "chris sain", "ryan scribner",
    "dontez akram", "lander schlessinger", "karson gaule",
    "brad finn",
}

# Search terms designed to find INDIVIDUAL traders (not brands)
# Focus on personal/folio style channels
NARROW_TERMS = [
    "my options trading journey",
    "how i make money options",
    "options trading diary",
    "my wheel strategy",
    "covered calls my portfolio",
    "personal investing options",
    "my options trading strategy",
    "options trading weekly update",
    "building wealth options trading",
    "from zero to hero options",
    "my trading journey options",
    "options trading full time",
    "early retirement options trading",
    "options trading income diary",
    "learning options trading journey",
]

NARROW_SKIP_DOMAINS = [
    "youtube.com", "twitter.com", "x.com", "instagram.com",
    "facebook.com", "linkedin.com", "tiktok.com", "discord.gg",
    "wixpress.com", "sentry.io", "youtu.be", "reddit.com",
    "redd.it", "substack.com", "medium.com", "linktr.ee",
    "beacons.ai", "campsite.to", "about.me", "buymeacoffee.com",
]

def is_blocked_email(email):
    el = email.lower()
    for pattern in BLOCKED_EMAIL_PATTERNS:
        if re.match(pattern, el):
            return True
    return False

def is_brand(title):
    tl = title.lower().strip()
    for brand in BRAND_KEYWORDS:
        if brand and brand in tl:
            return True
    return False

def looks_like_name(title):
    """Strict check: must be exactly 2-3 capitalized words, no brand tokens."""
    if not title:
        return False
    title = title.strip()
    # Remove common suffixes
    for suffix in [" - YouTube", " Channel", " Official", " 🎙️", "️"]:
        if suffix in title:
            title = title.replace(suffix, "").strip()
    parts = title.split()
    if len(parts) < 2 or len(parts) > 3:
        return False
    for p in parts:
        if not p or not p[0].isupper():
            return False
    # Reject tokens that are clearly not names
    reject = {"options", "option", "trading", "trader", "invest", "investment",
              "stock", "market", "finance", "money", "income", "channel",
              "tv", "official", "the", "and", "crew", "gang", "tips",
              "llc", "inc", "group", "media", "studio", "network",
              "podcast", "education", "entrepreneur", "crypto", "portfolio"}
    for p in parts:
        if p.lower() in reject:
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
        # Filter out non-alpha parts
        clean_parts = [p for p in parts[:3] if p and p.replace("_", "").isalpha() and len(p) > 1]
        if len(clean_parts) >= 2:
            return " ".join(p.capitalize() for p in clean_parts[:2])
    if "_" in local:
        parts = local.split("_")
        clean_parts = [p for p in parts[:3] if p and p.isalpha() and len(p) > 1]
        if len(clean_parts) >= 2:
            return " ".join(p.capitalize() for p in clean_parts[:2])
    # camelCase
    parts = re.findall(r'[A-Z][a-z]+', local)
    clean_parts = [p for p in parts[:3] if len(p) > 1]
    if len(clean_parts) >= 2:
        return " ".join(clean_parts[:2])
    return None

def extract_website(text):
    if not text:
        return None
    urls = re.findall(r"https?://[^\s]+", text)
    for url in urls:
        url = url.rstrip(".,;:!?\"')")
        url_lower = url.lower()
        if any(s in url_lower for s in NARROW_SKIP_DOMAINS):
            continue
        return url
    return None

def scrape_website_name(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return None
        html = resp.text
        for pattern in [
            r'<meta\s+name=["\']author["\']\s+content=["\']([^"\']+)["\']',
            r'<meta\s+property=["\']og:author["\']\s+content=["\']([^"\']+)["\']',
            r'"@type"\s*:\s*"Person"[^}]*"name"\s*:\s*"([^"]+)"',
            r'"author"\s*:\s*\{[^}]*"name"\s*:\s*"([^"]+)"',
        ]:
            m = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
            if m:
                name = m.group(1).strip()
                if looks_like_name(name):
                    return name
        return None
    except Exception:
        return None

def scrape_website_emails(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OptionsScout/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return []
        return EMAIL_REGEX.findall(resp.text)
    except Exception:
        return []

def yt_search(query, max_results=50, page_token=None):
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {"part": "snippet", "q": query, "type": "video",
              "maxResults": max_results, "key": YOUTUBE_API_KEY}
    if page_token:
        params["pageToken"] = page_token
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        print(f"  API error {resp.status_code}")
        return [], None
    data = resp.json()
    return data.get("items", []), data.get("nextPageToken")

def yt_video_details(video_ids):
    if not video_ids:
        return {}
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {"part": "snippet", "id": ",".join(video_ids), "key": YOUTUBE_API_KEY}
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return {}
    return {item["id"]: item for item in resp.json().get("items", [])}

def yt_channel_details(channel_ids):
    if not channel_ids:
        return {}
    url = "https://www.googleapis.com/youtube/v3/channels"
    params = {"part": "snippet,brandingSettings", "id": ",".join(channel_ids), "key": YOUTUBE_API_KEY}
    resp = requests.get(url, params=params, timeout=15)
    if resp.status_code != 200:
        return {}
    return {item["id"]: item for item in resp.json().get("items", [])}

def db_dedup_emails(emails):
    if not emails:
        return set()
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    placeholders = ",".join(["%s"] * len(emails))
    cur.execute(f"SELECT LOWER(email) FROM people.emails WHERE LOWER(email) IN ({placeholders})", [e.lower() for e in emails])
    existing = set(row[0] for row in cur.fetchall())
    cur.close()
    conn.close()
    return existing

def db_insert(first, last, email):
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email) "
            "VALUES (%s, %s, 'options-scout', ARRAY['options_trading'], 'new', %s) RETURNING id",
            (first, last, email)
        )
        pid = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'options-scout') "
            "ON CONFLICT (person_id, email) DO NOTHING",
            (pid, email)
        )
        conn.commit()
        cur.close()
        conn.close()
        return pid
    except psycopg2.IntegrityError:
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

def main():
    prospects = []
    seen_emails = set()

    for term in NARROW_TERMS:
        print(f"\n🔍 '{term}'")
        page_token = None
        for page in range(2):
            videos, page_token = yt_search(term, max_results=50, page_token=page_token)
            if not videos:
                break

            vids = [v["id"]["videoId"] for v in videos if "videoId" in v.get("id", {})]
            v_details = yt_video_details(vids)
            cids = list({v["snippet"]["channelId"] for v in videos})
            c_details = yt_channel_details(cids)

            for video in videos:
                vid = video["id"]["videoId"]
                cid = video["snippet"]["channelId"]
                v_info = v_details.get(vid, {})
                desc = v_info.get("snippet", {}).get("description", "")

                c_info = c_details.get(cid, {})
                c_snip = c_info.get("snippet", {})
                c_title = c_snip.get("title", "")
                c_desc = c_snip.get("description", "")
                branding = c_info.get("brandingSettings", {})
                branding_email = branding.get("channel", {}).get("email", "")

                # STRICT: channel title must look like a person's name
                if not looks_like_name(c_title):
                    continue

                all_emails = []
                if branding_email:
                    all_emails.append(branding_email)
                all_emails.extend(EMAIL_REGEX.findall(desc))
                all_emails.extend(EMAIL_REGEX.findall(c_desc))

                filtered = []
                for email in all_emails:
                    el = email.lower()
                    if el in seen_emails or is_blocked_email(email):
                        continue
                    seen_emails.add(el)
                    filtered.append(email)

                if not filtered:
                    continue

                website = extract_website(desc)
                name = None
                if website:
                    name = scrape_website_name(website)
                    # Also try to get more emails from website
                    web_emails = scrape_website_emails(website)
                    for we in web_emails:
                        wel = we.lower()
                        if wel not in seen_emails and not is_blocked_email(we):
                            seen_emails.add(wel)
                            filtered.append(we)

                if not name:
                    name = parse_name_from_email(filtered[0])

                if name and len(name.split()) >= 2:
                    parts = name.split()
                    first, last = parts[0], " ".join(parts[1:])
                    if len(first) <= 1 or first.lower() in {"admin", "info", "support", "contact"}:
                        continue
                    for email in filtered:
                        # Name-email match check: email local-part should relate to name
                        local = email.split("@")[0].lower()
                        first_lower = first.lower()
                        last_lower = last.lower()
                        # Accept if email contains the first name or last name
                        if first_lower in local or last_lower in local or first_lower[:3] in local:
                            prospects.append({
                                "first_name": first, "last_name": last,
                                "email": email, "source_type": "youtube",
                                "channel": c_title, "query": term,
                                "website": website or "",
                            })
                            print(f"   ✅ {first} {last} <{email}> (channel: {c_title})")
                        else:
                            print(f"   ⚠️  Name/email mismatch: {first} {last} <{email}> (channel: {c_title})")

            time.sleep(0.3)

    # Dedup within results
    seen = set()
    deduped = []
    for p in prospects:
        if p["email"].lower() not in seen:
            seen.add(p["email"].lower())
            deduped.append(p)

    print(f"\n{'=' * 60}")
    print(f"Total candidates: {len(deduped)}")

    # DB dedup
    all_emails = [p["email"] for p in deduped]
    existing = db_dedup_emails(all_emails)
    fresh = [p for p in deduped if p["email"].lower() not in existing]
    print(f"  DB dedup: {len(existing)} already in DB, {len(fresh)} fresh")

    inserted = 0
    inserted_ids = []
    for p in fresh:
        pid = db_insert(p["first_name"], p["last_name"], p["email"])
        if pid:
            inserted += 1
            inserted_ids.append(pid)
            print(f"  INSERTED: {p['first_name']} {p['last_name']} <{p['email']}> → id={pid}")
        else:
            print(f"  SKIPPED (dup): {p['first_name']} {p['last_name']} <{p['email']}>")

    print(f"\nSUMMARY: {len(deduped)} candidates, {len(fresh)} fresh, {inserted} inserted")
    if inserted_ids:
        print(f"IDs: {inserted_ids}")

    with open("/tmp/extra_scoop_prospects.json", "w") as f:
        json.dump(deduped, f, indent=2)

    return deduped

if __name__ == "__main__":
    main()
