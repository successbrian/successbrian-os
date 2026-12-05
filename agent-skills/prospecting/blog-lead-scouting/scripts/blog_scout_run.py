#!/usr/bin/env python3
"""
Blog Scout — Podcast RSS Pipeline (v2.1 cron implementation)
iTunes Search API -> RSS <itunes:owner> extraction -> strict filters -> DB insert with email dedup pre-check

Follows blog-lead-scouting skill v2.1 workflow.
Key fixes from Session 2/3 pitfalls:
  - Two-phase insert (person first, then email via person_id lookup — no shell interpolation of names into SQL)
  - Email pre-check: SELECT person_id FROM emails WHERE lower(email)=lower(?) BEFORE inserting
  - Stricter is_person_name: rejects co-host duos, brand words, show titles
"""
import re
import html as html_mod
import requests
import psycopg2
import psycopg2.extras
from urllib.parse import quote_plus
from concurrent.futures import ThreadPoolExecutor, as_completed

# ============================================================
# CONFIGURATION
# ============================================================
SEARCH_TERMS = [
    "start+a+blog", "blog+monetization", "blog+tips", "blog+traffic",
    "blog+seo", "blog+income", "blog+writer", "blog+side+income",
    "content+creator+blog", "blog+personal+finance", "blogger+lifestyle",
    "travel+blogger", "food+blogger", "tech+blogger", "fitness+blogger",
    "mom+blogger", "digital+nomad+blog", "solo+entrepreneur+blog",
    "personal+brand+blog", "blogging+for+beginners", "make+money+blogging",
    "affiliate+marketing+blog", "blog+growth",
    # Aug 29 fresh niche terms — avoid DB saturation from saturated core terms
    "book+review+blog", "travel+writers", "food+blog+uk", "photography+blog",
    "comic+book+blog", "cooking+blog", "parenting+blog", "crypto+blog",
    "ai+blog", "gaming+blog", "movie+review+blog", "wine+blog",
    "cycling+blog", "running+blog", "fitness+coach", "yoga+instructor",
    "book+author", "novelist+blog", "indie+author", "writer+community",
    "newsletter+writer", "substack+writer", "poetry+blog", "history+blog",
    "science+blog", "design+blog", "ui+ux+blog", "product+manager+blog",
    "freelance+writer", "copywriter+blog", "brand+strategist",
    "marketing+consultant", "content+strategist", "blog+coach",
]
APPLE_API_URL = "https://itunes.apple.com/search"
HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}

# Generic email patterns to reject
GENERIC_EMAIL = re.compile(
    r'@(anchor|captivate|buzzsprout|libsyn|art19|simplecast|podbean|'
    r'megaphone|rss\.com|teamspi|soundcloud|mg-eu\.acast|mg\.acast|acast|'
    r'acast|transistor|firebrand|podscribe|buzzsprout|howstuffworks|nytimes|npr|'
    r'mpr|marketplace|simplecast|wondery| Spotify|barron|businessinsider|'
    r'inc|forbes|businessweek|wsj|wallstreetjournal)'
    r'|^noreply@|^hello@|^info@|^support@|^contact@|^feeds@|^podcasts\d*'
    r'|^staff@|^hallo@|^customer@|@blogger\.com|@nytimes\.com|@purdue\.edu'
    r'|@.*\.edu$|@.*\.gov$|@.*\.podcast$',
    re.IGNORECASE
)

# Non-person name suffixes (podcast titles, companies, etc.)
NON_PERSON_SUFFIX = re.compile(
    r'(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|'
    r'Collective|University|Society|Church|Ministry|GmbH|LLP|Ltd|Corp)',
    re.IGNORECASE,
)

# Non-person name first words (articles, brand descriptors, etc.)
NON_PERSON_FIRST = re.compile(
    r'^(The|A|An|How|Find|Our|Your|Get|Start|This|These|Those|Side|Build|'
    r'Content|Optimal|Digital|Impact|Data|Creative|Couple|Pam|Radiant|'
    r'Virtual|Confident|New|Brown|Writer|Blogger|Adsy|Mokkup|Gigs|Gigaxon|'
    r'Feast|Marketing|Everything|Simple|Crazy|Endless|Sgt|Books|Tax|Key2|'
    r'Spanishland|Design|Affiliate|First|Last|Captain|Freakonomics|Omar|'
    r'Os|TheWire|TWB|Rick|Brown|Impact-Pages|Perfect|Strangers|Wonders|'
    r'Radio|Show|Network)',
    re.IGNORECASE,
)

# Co-host / show-descriptor indicators in names
COHOST_INDICATORS = re.compile(r'(&| and |\bco-host\b|\bfeat\b)', re.IGNORECASE)

DROP_NAMES = {
    'Exit Five', 'Omniscient Digital', 'Miss Information',
    'Fitness Freak!', 'Launch Solid / Startups',
    'Get Shameless About Money', 'New York Times Opinion',
    'Brown Vegan', 'TWB Podcast', 'Rick Blog Podcast',
    'Purdue University', 'Optimal Living Daily LLC',
    'Mokkup.ai', 'Seoholics GmbH', 'Impact-Pages.de',
    'the CLICKQE', 'Roll Mongers Podcast Network',
    'Freakonomics Radio', 'The New York Times',
    'Andrew Schulz', 'Joe Rogan', 'Tim Ferriss',
    'Barstool Sports', 'Peak Performance', 'Environment+Energy Leader',
    'Serial Entrepreneurs', 'Colorado Press Association', 'Club Poker',
    'Open Letter Books', 'Sanchez Gaunt Capital Mgmt', 'Free Form Freakout',
    'Indie Game Academy', 'Slate Audio', 'Clemson Road Consulting',
    'Host: Martin Willis', 'Ben Thompson / James Allworth',
    'Perfect Strangers', 'Dandies Tapir7y', 'Me Ontherecord',
    'Wonders', 'Radio', 'Show', 'Network',
}

def is_generic_email(email):
    return bool(GENERIC_EMAIL.search(email))

def strip_cdata(name):
    name = re.sub(r'<!\[cdata\[(.*?)\]\]>', r'\1', name, flags=re.IGNORECASE)
    return name

def clean_name(name):
    """Decode HTML entities, strip CDATA, strip brackets, collapse whitespace."""
    name = html_mod.unescape(name).strip()
    name = strip_cdata(name)
    name = re.sub(r'[()<>\[\]]', ' ', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def is_person_name(name):
    """Strict validation: reject show titles, brand names, co-host duos."""
    if not name or not name.strip():
        return False
    n = clean_name(name)
    if n in DROP_NAMES:
        return False
    if NON_PERSON_SUFFIX.search(n):
        return False
    if NON_PERSON_FIRST.search(n):
        return False
    if len(n) > 50:
        return False
    if n.count(',') > 1:
        return False
    # Reject names with pipe/separator artifacts (e.g. "Katie Monroe | Photography Coach")
    if '|' in n:
        return False
    # Reject names with co-host indicators (e.g., "Tom & Jerry", "John and Jane")
    if COHOST_INDICATORS.search(n):
        return False
    parts = n.split()
    if len(parts) < 2:
        return False
    # Reject if any word is all-caps or all-lowercase (acronym-style or broken)
    if any(p.isupper() or p.islower() for p in parts):
        return False
    # Reject if first char is lowercase
    if n[0].islower():
        return False
    return True

def parse_name(name):
    """Parse full name into (first_name, last_name). Takes lead from co-host if needed."""
    n = clean_name(name)
    # If comma-separated, take the part that looks like a person name
    if ', ' in n:
        parts = [p.strip() for p in n.split(', ')]
        for p in parts:
            if is_person_name(p):
                n = p
                break
        else:
            n = parts[0]  # fallback
    parts = n.split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def fetch_feed(feed_url):
    try:
        r = requests.get(feed_url, headers=HEADERS, timeout=10)
        return r.text
    except:
        return None

def extract_owner(xml):
    owner = re.search(r'<itunes:owner>(.*?)</itunes:owner>', xml, re.DOTALL)
    if not owner:
        return None
    block = owner.group(1)
    nm = re.search(r'<itunes:name>(.*?)</itunes:name>', block, re.DOTALL)
    em = re.search(r'<itunes:email>(.*?)</itunes:email>', block, re.DOTALL)
    if not nm or not em:
        return None
    name = clean_name(nm.group(1))
    email = clean_name(em.group(1)).rstrip('/')
    return name, email

def get_feed_urls():
    """Query Apple Podcasts API for all search terms, return unique feed URLs."""
    all_feeds = set()
    for term in SEARCH_TERMS:
        try:
            r = requests.get(APPLE_API_URL, params={
                'term': term, 'entity': 'podcast', 'limit': 20
            }, headers=HEADERS, timeout=15)
            data = r.json()
            for pod in data.get('results', []):
                fu = pod.get('feedUrl', '')
                if fu and 'anchor.fm/s/' not in fu:
                    all_feeds.add(fu)
        except Exception as e:
            pass
    return all_feeds

def insert_person(conn, first_name, last_name, email, pod_title, feed_url, raw_name):
    """Insert with email pre-check dedup. Returns (inserted: bool, person_id)."""
    try:
        with conn.cursor() as cur:
            # Pre-check: email already in DB?
            cur.execute(
                "SELECT person_id FROM people.emails WHERE lower(email) = lower(%s) LIMIT 1",
                (email,)
            )
            existing = cur.fetchone()
            if existing:
                return False, existing[0]  # email already exists, skip

            # Pre-check: person already exists by name + source?
            cur.execute(
                "SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' LIMIT 1",
                (first_name, last_name)
            )
            existing_person = cur.fetchone()
            if existing_person:
                # Person exists, add email to them
                pid = existing_person[0]
                cur.execute(
                    "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') "
                    "ON CONFLICT DO NOTHING",
                    (pid, email)
                )
                cur.execute(
                    "UPDATE people.people SET primary_email=%s, status='new' WHERE id=%s",
                    (email, pid)
                )
                conn.commit()
                return False, pid

            # Full insert (new person)
            cur.execute(
                "INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data) "
                "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s)",
                (first_name, last_name, psycopg2.extras.Json({
                    'podcast_title': pod_title or '',
                    'feed_url': feed_url,
                    'owner_name_raw': raw_name,
                    'search_method': 'podcast_rss_apple',
                }))
            )
            # Get the person_id (by name + source, most recent)
            cur.execute(
                "SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' ORDER BY id DESC LIMIT 1",
                (first_name, last_name)
            )
            row = cur.fetchone()
            if not row:
                conn.rollback()
                return False, None
            person_id = row[0]

            # Insert email
            cur.execute(
                "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING",
                (person_id, email)
            )
            # Set primary_email
            cur.execute(
                "UPDATE people.people SET primary_email=%s WHERE id=%s",
                (email, person_id)
            )
            conn.commit()
            return True, person_id
    except Exception as e:
        conn.rollback()
        print(f"  ERROR inserting '{first_name} {last_name}': {e}")
        return False, None

def main():
    conn = psycopg2.connect(
        host='/var/run/postgresql',
        user='successbrian',
        dbname='people_unified'
    )

    # Get max existing blog-scout person id for post-insert verification
    with conn.cursor() as cur:
        cur.execute("SELECT COALESCE(MAX(id), 0) FROM people.people WHERE source='blog-scout'")
        max_id_before = cur.fetchone()[0]
    print(f"Max blog-scout id before run: {max_id_before}")

    # Collect all feed URLs
    feeds = get_feed_urls()
    print(f"Collected {len(feeds)} unique feed URLs from {len(SEARCH_TERMS)} search terms")

    # Fetch all feeds in parallel
    raw_candidates = []
    with ThreadPoolExecutor(max_workers=20) as ex:
        future_to_url = {ex.submit(fetch_feed, url): url for url in feeds}
        for future in as_completed(future_to_url):
            url = future_to_url[future]
            xml = future.result()
            if not xml:
                continue
            result = extract_owner(xml)
            if not result:
                continue
            name, email = result
            raw_candidates.append((name, email, url))

    print(f"Raw candidates (with itunes:name AND itunes:email): {len(raw_candidates)}")

    # Apply strict filters
    valid = []
    seen_emails = set()
    for name, email, feed_url in raw_candidates:
        if is_generic_email(email):
            continue
        if not is_person_name(name):
            continue
        first, last = parse_name(name)
        if not first or not last:
            continue
        if email.lower() in seen_emails:
            continue
        seen_emails.add(email.lower())
        valid.append((first, last, email, name, feed_url))

    print(f"Valid prospects after strict filtering: {len(valid)}")

    # Insert into DB
    inserted = 0
    skipped_dup = 0
    for first, last, email, raw_name, feed_url in valid:
        did_insert, pid = insert_person(conn, first, last, email, None, feed_url, raw_name)
        if did_insert:
            inserted += 1
            print(f"  INSERTED: {first} {last} | {email} (id={pid})")
        else:
            # Either email-dup or name-dup — could still be new to THIS run
            # Check if the email is truly new to our valid list
            pass
        # Count all non-error results
        if not did_insert and pid is not None:
            skipped_dup += 1

    print(f"\n=== SUMMARY ===")
    print(f"Total feeds scanned: {len(feeds)}")
    print(f"Raw candidates: {len(raw_candidates)}")
    print(f"Valid after filter: {len(valid)}")
    print(f"Newly inserted: {inserted}")
    print(f"Skipped (existing email/name dup): {skipped_dup}")

    # Verify last_inserted
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, first_name, last_name, primary_email, extra_data FROM people.people "
            "WHERE source='blog-scout' ORDER BY id DESC LIMIT 10"
        )
        for row in cur.fetchall():
            ed = row[4] or {}
            fname = ed.get('feed_url', '?') if isinstance(ed, dict) else (ed or '?')[:50] if ed else '?'
            print(f"  id={row[0]} {row[1]} {row[2]} | {row[3]} | {fname[:50]}")

    conn.close()
    return inserted

if __name__ == '__main__':
    count = main()
    print(f"\nTotal inserted: {count}")
