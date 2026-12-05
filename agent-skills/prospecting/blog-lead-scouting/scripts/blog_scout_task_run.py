#!/usr/bin/env python3
"""
Blog Scout — Cron Task Run
Finds people discussing: starting a blog, growing readership, monetizing content.
Source: Apple Podcasts Search API -> RSS <itunes:owner> extraction.
(Reddit/Twitter/SearXNG are blocked in this environment per blog-lead-scouting skill.)

Implements all filters from blog_scout_podcast_rss.py + fresh niche search terms.
"""

import re
import html
import json
import time
import logging
from urllib.parse import unquote
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import psycopg2
import psycopg2.extras
from xml.etree import ElementTree as ET

# ============================================================
# CONFIGURATION
# ============================================================

DB_PARAMS = {
    "host": "/var/run/postgresql",
    "user": "successbrian",
    "dbname": "people_unified",
    "options": "-c search_path=people,public"
}

HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
APPLE_API_URL = "https://itunes.apple.com/search"
FEED_TIMEOUT = 15

# Blog-focused search terms (starting a blog, growing readership, monetizing content)
SEARCH_TERMS = [
    # Core blog topics the user asked about
    "start+a+blog", "blog+monetization", "blog+tips", "blog+traffic", "blog+seo",
    "blog+income", "blog+writer", "blog+side+income", "content+creator+blog",
    "blog+personal+finance", "blog+growth", "make+money+blogging",
    "affiliate+marketing+blog", "blog+traffic+growth", "content+marketing+blog",
    "blogging+for+beginners", "how+to+blog", "passive+income+blog",
    "profitable+blog", "niche+blog",
    # Fresh niche terms (Aug 30) — adjacent communities that blog
    "writing+community+blog", "freelance+writing+blog", "copywriter+podcast",
    "content+strategy+podcast", "blog+coach+podcast",
    "newsletter+creator", "substack+creator", "indie+hacker+blog",
    "build+in+public+blog", "creator+economy+podcast",
    "personal+branding+podcast", "thought+leadership+blog",
    "ghost+writer+blog", "email+marketing+blog",
    "social+media+blogger", "ai+content+creator+blog",
    "blogging+tools+podcast", "headless+cms+blog",
    "indie+web+blog", "weblog+community",
    "blogging+journey+podcast", "blogging+mistakes",
    "blog+burnout+podcast", "creator+life+podcast",
    "blogger+interviews", "writing+podcast",
    "writers+on+writing", "digital+storytelling+blog",
    "youtube+to+blog", "creator+interview+show",
    "blog+seo+tips", "blog+business",
    # Lifestyle / niche bloggers who answer "how to grow readership"
    "travel+blogger", "food+blogger", "mom+blogger",
    "fitness+blogger", "tech+blogger", "digital+nomad+blog",
    "solo+entrepreneur+blog", "personal+brand+blog",
    "blogger+lifestyle", "content+strategy+blog",
    "blog+2025", "blog+tips+2025",
    # Monetization-specific
    "affiliate+blog", "ad+blog+monetization",
    "blog+sponsorship", "blog+revenue",
]

# Generic / platform email patterns to reject
GENERIC_EMAIL_PATTERNS = [
    r'@anchor\.fm$', r'@captivate\.fm$', r'@buzzsprout\.com$',
    r'@libsyn\.com$', r'@art19\.com$', r'@simplecast\.com$',
    r'@podbean\.com$', r'@megaphone\.fm$', r'@rss\.com$',
    r'@teamspi\.com$', r'feeds@soundcloud\.com$',
    r'^feeds@', r'^info\+[a-f0-9]{8,}@', r'@mg-eu\.acast\.com$',
    r'@mg\.acast\.com$', r'^noreply@', r'^hello@', r'^info@',
    r'^support@', r'^contact@', r'@blogger\.com$',
    r'^podcasts\+[a-f0-9]+@', r'^podcasts\d+\+', r'^staff@',
    r'^podcasts@', r'^hallo@', r'^customer@',
    r'@nytimes\.com$', r'@purdue\.edu$', r'@.*\.edu$', r'@.*\.gov$',
    r'@howstuffworks\.com$', r'@npr\.org$', r'@marketplace\.org$',
    r'@wondery\.com$', r'@barron\.com$', r'@businessinsider\.com$',
]

NON_PERSON_SUFFIXES = re.compile(
    r'(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|'
    r'Collective|University|Society|Church|Ministry|Organization|GmbH|'
    r'Ltd|Chronicles|Broadcasting|Company|Live|Talk|Blogs)$',
    re.IGNORECASE,
)

NON_PERSON_FIRST_WORDS = re.compile(
    r'^(The|A|An|How|Find|Our|Your|Get|Start|This|These|Those|'
    r'Side|Build|Content|Optimal|Digital|Impact|Data|Creative|'
    r'Couple|Pam|Radiant|Virtual|Confident|New|Brown|Writer|Blogger|'
    r'Adsy|Mokkup|Gigs|Gigaxon|Feast|Marketing|Everything|Simple|'
    r'Crazy|Endless|Sgt|Books|Tax|Key2|Spanishland|Design|Affiliate|'
    r'First|Last|Perfect|Strangers|Wonders|Radio|Show|'
    r'Shop|Canon|ChinesePod|Code|Learn|Frontend|Fireside|Jupiter|'
    r'Heavy|Rock|Kneel|RheumNow|Solved|Listen|Black|Based|CodePen|'
    r'Glow|Growing|Nerd|Liberation|iHeart|For|Beyond|Nort|'
    r'Podcast|Blog|Writer|Speaker|Author|Creator|Host|Coach|Expert)',
    re.IGNORECASE,
)

DROP_NAMES = {
    'Exit Five', 'Omniscient Digital', 'Miss Information',
    'Fitness Freak!', 'Launch Solid / Startups',
    'Get Shameless About Money', 'New York Times Opinion',
    'Brown Vegan', 'TWB Podcast', 'Rick Blog Podcast',
    'Purdue University', 'Optimal Living Daily LLC',
    'Mokkup.ai', 'Seoholics GmbH', 'Impact-Pages.de',
    'the CLICKQE', 'Roll Mongers Podcast Network',
    'Bi\'tanıdık Blog', 'Based Camp', 'Beyond Bipolar Blog',
    'Black Brand', 'Blog En Serie', 'Blogueando el Autismo',
    'Catholic Country Chronicles', 'ChinesePod Ltd',
    'CodePen Blog', 'Dawkins Blog', 'El Blog del 6038',
    'Emily Blog It Better', 'Family Life Blogger',
    'Fashion Blogger', 'Fireside Fedi', 'Frontend First',
    'Glow Art Company', 'Growing Small Towns', 'Heavy Blog',
    'iHeartRadio Podcasts', 'Janice Blogging', 'Janice Mostly Blogging',
    'Jupiter Broadcasting', 'Liberation Travel', 'Listen Money Matters',
    'Lindsay Weirich', 'NerdBurger FoodBlog', 'Nort Chorple',
    'Productive Blogging', 'RheumNow Blogs', 'Shop Talk Live',
    'Thinjen Blogger', 'Solved Leadership', 'The Rick Blog Podcast',
    'Growing Small Towns', 'Glow Art Company', 'Oh Mr Sheffield',
    'Family Life Blogger', 'Dawkins Blog', 'El Blog del 6038',
    'Roll Mongers Podcast Network', 'Emily Blog It Better',
    'Fashion Blogger', 'Rajeev Blog Writer', 'Productive Blogging',
    'Asbestos Blog', 'Janice Blogging', 'Janice Mostly Blogging',
    'Thinjen Blogger', 'Catholic Country Chronicles', 'ChinesePod Ltd',
    'RheumNow Blogs', 'Bi\'tanıdık Blog',
    'Based Camp | Simone & Malcolm Collins',
    'Robert Vore & Dr. Holly Oxhandler',
    'Gary Arndt & Jen Leo', 'Marcie Garrison',
    'Marcie Cheung',
}

# Suspicious email local-part patterns (joke / placeholder addresses)
SUSPICIOUS_LOCALPART = re.compile(
    r'(itisshortemailaddress|test|example|foo|bar|authfailed|placeholder|'
    r'your.*email|name.*here|yourname|email.*me)',
    re.IGNORECASE,
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger("blog_scout")

# ============================================================
# FILTER FUNCTIONS (ported from blog_scout_podcast_rss.py)
# ============================================================

def strip_cdata(name):
    name = re.sub(r'< ! \[ CDATA \[ (.*?) \] \] >', r'\1', name, flags=re.IGNORECASE | re.VERBOSE)
    name = name.replace('<![CDATA[', '').replace(']]>', '')
    return name

def extract_lead_person(name):
    """From a co-host itunes:name, extract the lead person."""
    name = html.unescape(name).strip()
    name = strip_cdata(name)
    if ',' in name:
        parts = [p.strip() for p in name.split(',')]
        if len(parts) == 2:
            first = parts[0]
            # If first part is a show descriptor, take second
            if re.search(r'\b(Mom|Dad|Show|Podcast|Network|The|A|An)\b', first, re.IGNORECASE):
                return parts[1]
            else:
                return parts[0]
    return name

def is_generic_email(email):
    email_lower = email.lower().strip()
    for pattern in GENERIC_EMAIL_PATTERNS:
        if re.search(pattern, email_lower):
            return True
    localpart = email_lower.split('@')[0] if '@' in email_lower else ''
    if SUSPICIOUS_LOCALPART.search(localpart):
        return True
    # CSS artifact check: emails ending in image asset suffixes
    if re.search(r'@(webp|svg|png|jpg|jpeg|gif|woff|woff2|ttf|eot|ico|css|js)$', email_lower):
        return True
    if '@2x' in email_lower or email_lower.endswith(('.webp', '.svg', '.png', '.jpg', '.jpeg')):
        return True
    return False

def is_person_name(name):
    if not name or not name.strip():
        return False
    n = name.strip()
    n = html.unescape(n)
    n = strip_cdata(n)
    # Reject if CDATA remnants still present after strip
    if '<![CDATA' in n or ']]>' in n or '<' in n:
        return False
    # Strip title prefixes before validation (Dr., Mr., etc. are not first names)
    n = re.sub(r'^(Dr\.|Mr\.|Ms\.|Mrs\.|Prof\.)\s*', '', n)

    if n in DROP_NAMES or n.lower() in [d.lower() for d in DROP_NAMES]:
        return False
    if NON_PERSON_SUFFIXES.search(n):
        return False
    if NON_PERSON_FIRST_WORDS.search(n):
        return False
    if len(n) > 50:
        return False
    if n.count(',') > 1:
        return False
    # Reject co-host indicators — '&' or ' and ' means a multi-person descriptor
    if '&' in n or re.search(r'\s+and\s+', n, re.IGNORECASE):
        return False

    lead_name = extract_lead_person(n)
    parts = lead_name.split()
    if len(parts) < 2:
        return False
    # Reject if any token is all-upper or all-lower (acronym-style)
    # Use .isalpha() to ignore punctuation like periods in initials (K. -> K)
    if any((p.isupper() and p.isalpha()) or (len(p) > 1 and p.islower()) for p in parts):
        return False
    if re.search(r'\d', lead_name):
        return False
    if lead_name[0].islower():
        return False
    return True

def parse_name(name):
    name = html.unescape(name).strip()
    name = strip_cdata(name)
    name = extract_lead_person(name)
    # Strip title prefixes
    name = re.sub(r'^(Dr\.|Mr\.|Ms\.|Mrs\.|Prof\.)\s*', '', name)
    # Fix mojibake
    name = name.replace('Ã©', 'é').replace('Â', '').strip()
    # Strip trailing periods from single-letter initials (K. -> K)
    name = re.sub(r'\b([A-Za-z])\.(?=\s|$)', r'\1', name)
    parts = name.split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

# ============================================================
# SCRAPING FUNCTIONS
# ============================================================

def search_apple_podcasts(term):
    """Query Apple Podcasts Search API for a search term."""
    url = f"{APPLE_API_URL}?term={term}&entity=podcast&limit=20&media=podcast"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 403:
            log.warning(f"Apple API 403 for term '{term}'")
            return []
        data = resp.json()
        results = []
        for r in data.get('results', []):
            feed_url = r.get('feedUrl', '')
            if feed_url:
                results.append({
                    'podcast_title': r.get('trackName', ''),
                    'feed_url': feed_url,
                    'itunes_id': r.get('trackId', ''),
                })
        return results
    except Exception as e:
        log.warning(f"Apple API error for '{term}': {e}")
        return []

def extract_owner_from_rss(feed_url):
    """Fetch RSS feed and extract itunes:owner itunes:name + itunes:email."""
    try:
        resp = requests.get(feed_url, headers=HEADERS, timeout=FEED_TIMEOUT)
        if resp.status_code != 200:
            return None
        content = resp.content
        try:
            root = ET.fromstring(content)
        except ET.ParseError:
            # Try with a parser that handles bad XML
            from lxml import etree as le
            parser = le.XMLParser(recover=True, huge_tree=True)
            root = le.fromstring(content, parser=parser)
            # Convert to ElementTree-compatible
            root = ET.fromstring(le.tostring(root))

        # itunes:owner -> itunes:name, itunes:email
        owner_elem = None
        for elem in root.iter():
            if elem.tag.endswith('}owner') or elem.tag == 'itunes:owner' or elem.tag.endswith('owner'):
                owner_elem = elem
                break

        if owner_elem is None:
            # Search the raw XML for itunes:owner block
            text = resp.text
            owner_match = re.search(
                r'<itunes:owner>\s*<itunes:name>(.*?)</itunes:name>\s*'
                r'<itunes:email>(.*?)</itunes:email>\s*</itunes:owner>',
                text, re.DOTALL | re.IGNORECASE
            )
            if owner_match:
                return {
                    'owner_name': html.unescape(owner_match.group(1).strip()),
                    'owner_email': html.unescape(owner_match.group(2).strip()),
                }
            return None

        name_elem = None
        email_elem = None
        for child in owner_elem:
            tag = child.tag
            if tag.endswith('name') or tag == 'itunes:name':
                name_elem = child
            elif tag.endswith('email') or tag == 'itunes:email':
                email_elem = child

        if name_elem is not None and email_elem is not None:
            return {
                'owner_name': (name_elem.text or '').strip(),
                'owner_email': (email_elem.text or '').strip(),
            }
        return None
    except Exception as e:
        return None

# ============================================================
# DB FUNCTIONS
# ============================================================

def load_existing_emails(conn):
    """Load existing blog-scout emails for in-memory dedup (small set)."""
    with conn.cursor() as cur:
        cur.execute("SELECT lower(email) FROM people.emails WHERE source='blog-scout'")
        return set(row[0] for row in cur.fetchall())

def check_email_exists(conn, email_lower):
    """Check if email already exists across ALL sources (not just blog-scout)."""
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM people.emails WHERE lower(email)=%s LIMIT 1", (email_lower,))
        return cur.fetchone() is not None

def insert_person(conn, first_name, last_name, email, podcast_title, feed_url, owner_raw):
    """Insert person + email using parameterized queries. Safe for concurrent inserts."""
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data)
                VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s)
            """, (first_name, last_name, psycopg2.extras.Json({
                'podcast_title': podcast_title,
                'feed_url': feed_url,
                'owner_name_raw': owner_raw,
                'search_method': 'podcast_rss_apple',
            })))

            cur.execute("""
                SELECT id FROM people.people
                WHERE first_name=%s AND last_name=%s AND source='blog-scout'
                ORDER BY id DESC LIMIT 1
            """, (first_name, last_name))
            row = cur.fetchone()
            if not row:
                conn.rollback()
                return None, "could not fetch id"
            person_id = row[0]

            cur.execute("""
                INSERT INTO people.emails (person_id, email, source)
                VALUES (%s, %s, 'blog-scout')
                ON CONFLICT DO NOTHING
            """, (person_id, email))

            cur.execute("""
                UPDATE people.people SET primary_email=%s WHERE id=%s
            """, (email, person_id))

            conn.commit()
            return person_id, "ok"
    except psycopg2.IntegrityError:
        conn.rollback()
        # Name collision — check if it's a real dup by email
        exists = check_email_exists(conn, email.lower())
        if exists:
            return None, "dup_email"
        # Person name exists but email is new — attach email to existing person
        return attach_email_to_existing(conn, first_name, last_name, email, podcast_title, feed_url, owner_raw)
    except Exception as e:
        conn.rollback()
        return None, str(e)

def attach_email_to_existing(conn, first_name, last_name, email, podcast_title, feed_url, owner_raw):
    """If name collides but email is genuinely new, find existing person and attach email."""
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id FROM people.people
                WHERE first_name=%s AND last_name=%s AND source='blog-scout'
                ORDER BY id ASC LIMIT 1
            """, (first_name, last_name))
            row = cur.fetchone()
            if not row:
                return None, "name_collision_no_match"
            person_id = row[0]
            cur.execute("""
                INSERT INTO people.emails (person_id, email, source)
                VALUES (%s, %s, 'blog-scout')
                ON CONFLICT DO NOTHING
            """, (person_id, email))
            cur.execute("UPDATE people.people SET primary_email=%s WHERE id=%s AND primary_email IS NULL", (email, person_id))
            conn.commit()
            return person_id, "attached_to_existing"
    except Exception as e:
        conn.rollback()
        return None, str(e)

# ============================================================
# MAIN PIPELINE
# ============================================================

def main():
    conn = psycopg2.connect(**DB_PARAMS)
    conn.autocommit = False

    existing_emails = load_existing_emails(conn)

    # Phase 1: Search Apple Podcasts API (sequential, rate-limited)
    all_feeds = []
    log.info(f"Searching Apple Podcasts for {len(SEARCH_TERMS)} terms...")
    for term in SEARCH_TERMS:
        feeds = search_apple_podcasts(term)
        all_feeds.extend(feeds)
        time.sleep(0.3)  # Be gentle with Apple's API
    log.info(f"Found {len(all_feeds)} unique podcast feed URLs")

    # Deduplicate feed URLs
    seen_feeds = set()
    unique_feeds = []
    for f in all_feeds:
        if f['feed_url'] not in seen_feeds:
            seen_feeds.add(f['feed_url'])
            unique_feeds.append(f)
    log.info(f"After dedup: {len(unique_feeds)} unique feeds")

    # Phase 2: Fetch RSS feeds in parallel (not rate-limited)
    candidates = []
    log.info(f"Fetching {len(unique_feeds)} RSS feeds in parallel...")
    with ThreadPoolExecutor(max_workers=20) as executor:
        future_to_feed = {}
        for feed in unique_feeds:
            future = executor.submit(extract_owner_from_rss, feed['feed_url'])
            future_to_feed[future] = feed

        for future in as_completed(future_to_feed):
            feed = future_to_feed[future]
            try:
                owner_data = future.result()
            except Exception:
                owner_data = None
            if owner_data and owner_data['owner_email'] and owner_data['owner_name']:
                candidates.append({
                    'podcast_title': feed['podcast_title'],
                    'feed_url': feed['feed_url'],
                    'owner_name': owner_data['owner_name'],
                    'owner_email': owner_data['owner_email'],
                })
    log.info(f"Extracted {len(candidates)} itunes:owner candidates")

    # Phase 3: Filter and insert
    inserted = 0
    skipped = 0
    skipped_reasons = {}

    for c in candidates:
        email = c['owner_email'].strip()
        owner_name_raw = c['owner_name'].strip()

        # Filter: generic/platform emails
        if is_generic_email(email):
            skipped += 1
            skipped_reasons['generic_email'] = skipped_reasons.get('generic_email', 0) + 1
            continue

        # Filter: owner name must be a real person
        if not is_person_name(owner_name_raw):
            skipped += 1
            skipped_reasons['non_person_name'] = skipped_reasons.get('non_person_name', 0) + 1
            continue

        # Filter: email must be valid format
        if '@' not in email or len(email.split('@')[0]) < 2:
            skipped += 1
            skipped_reasons['invalid_email_format'] = skipped_reasons.get('invalid_email_format', 0) + 1
            continue

        first_name, last_name = parse_name(owner_name_raw)
        if not first_name or not last_name:
            skipped += 1
            skipped_reasons['name_parse_fail'] = skipped_reasons.get('name_parse_fail', 0) + 1
            continue

        # DB dedup pre-check (cross-source)
        email_lower = email.lower()
        if email_lower in existing_emails or check_email_exists(conn, email_lower):
            skipped += 1
            skipped_reasons['dup_email'] = skipped_reasons.get('dup_email', 0) + 1
            continue

        # Insert
        person_id, status = insert_person(conn, first_name, last_name, email,
                                          c['podcast_title'], c['feed_url'], owner_name_raw)
        if person_id:
            inserted += 1
            existing_emails.add(email_lower)
            log.info(f"INSERTED: {first_name} {last_name} <{email}> via '{c['podcast_title']}' (id={person_id})")
        else:
            skipped += 1
            skipped_reasons[status] = skipped_reasons.get(status, 0) + 1

    conn.close()

    # Summary
    print(f"\n{'='*60}")
    print(f"BLOG SCOUT — PODCAST RSS RUN COMPLETE")
    print(f"{'='*60}")
    print(f"Search terms:       {len(SEARCH_TERMS)}")
    print(f"Podcast feeds found: {len(unique_feeds)}")
    print(f"Owner candidates:   {len(candidates)}")
    print(f"INSERTED:           {inserted}")
    print(f"SKIPPED:            {skipped}")
    print(f"\nSkip breakdown:")
    for reason, count in sorted(skipped_reasons.items(), key=lambda x: -x[1]):
        print(f"  {reason}: {count}")
    print(f"{'='*60}")
    return inserted

if __name__ == '__main__':
    main()
