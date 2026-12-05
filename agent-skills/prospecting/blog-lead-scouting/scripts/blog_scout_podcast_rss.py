#!/usr/bin/env python3
"""
Podcast RSS Blog Scouting v2.1
Apple Podcasts Search API -> RSS <itunes:owner> -> strict filter -> psycopg2 insert
Implements the v2.1 technique from Session 3 (Aug 28, 2026 Cron Run)
"""

import re
import html
import requests
import psycopg2
from urllib.parse import quote_plus

# ============================================================
# CONFIGURATION
# ============================================================
SEARCH_TERMS = [
    "start+a+blog", "blog+monetization", "blog+tips", "blog+traffic", "blog+seo",
    "blog+income", "blog+writer", "blog+side+income", "content+creator+blog",
    "blog+personal+finance",
    "blogger+lifestyle", "travel+blogger", "food+blogger", "tech+blogger",
    "fitness+blogger", "mom+blogger", "digital+nomad+blog", "solo+entrepreneur+blog",
    "personal+brand+blog", "content+strategy+blog", "blogging+for+beginners",
    "how+to+blog", "blog+growth", "make+money+blogging", "affiliate+marketing+blog",
    "blog+seo+tips", "blog+traffic+growth", "content+marketing+blog", "blog+2025"
]

APPLE_API_URL = "https://itunes.apple.com/search"
HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}

# Generic email patterns to reject
GENERIC_EMAIL_PATTERNS = [
    r'@anchor\.fm$',
    r'@captivate\.fm$',
    r'@buzzsprout\.com$',
    r'@libsyn\.com$',
    r'@art19\.com$',
    r'@simplecast\.com$',
    r'@podbean\.com$',
    r'@megaphone\.fm$',
    r'@rss\.com$',
    r'@teamspi\.com$',
    r'feeds@soundcloud\.com$',
    r'feeds@',
    r'^info\+[a-f0-9]{8,}@',
    r'@mg-eu\.acast\.com$',
    r'@mg\.acast\.com$',
    r'^noreply@',
    r'^hello@',
    r'^info@',
    r'^support@',
    r'^contact@',
    r'@blogger\.com$',
    r'^podcasts\+[a-f0-9]+@',
    r'^podcasts\d+\+',
    r'^feeds@',
    r'^staff@',
    r'^podcasts@',
    r'^hallo@',
    r'^customer@',
    r'@nytimes\.com$',
    r'@purdue\.edu$',
    r'@.*\.edu$',
    r'@.*\.gov$',
]

# Non-person name validators
NON_PERSON_SUFFIXES = re.compile(
    r'(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|'
    r'Collective|University|Society|Church|Ministry|Organization|GmbH)',
    re.IGNORECASE,
)

NON_PERSON_FIRST_WORDS = re.compile(
    r'^(The|A|An|How|Find|Our|Your|Get|Start|This|These|Those|'
    r'Side|Build|Content|Optimal|Digital|Impact|Data|Creative|'
    r'Couple|Pam|Radiant|Virtual|Confident|New|Brown|Writer|Blogger|'
    r'Adsy|Mokkup|Gigs|Gigaxon|Feast|Marketing|Everything|Simple|'
    r'Crazy|Endless|Sgt|Books|Tax|Key2|Spanishland|Design|Affiliate|'
    r'First|Last)', re.IGNORECASE,
)

DROP_NAMES = {
    'Exit Five', 'Omniscient Digital', 'Miss Information',
    'Fitness Freak!', 'Launch Solid / Startups',
    'Get Shameless About Money', 'New York Times Opinion',
    'Brown Vegan', 'TWB Podcast', 'Rick Blog Podcast',
    'Purdue University', 'Optimal Living Daily LLC',
    'Mokkup.ai', 'Seoholics GmbH', 'Impact-Pages.de',
    'the CLICKQE', 'Roll Mongers Podcast Network',
}

def is_generic_email(email):
    """Check if email matches any generic pattern."""
    email_lower = email.lower()
    for pattern in GENERIC_EMAIL_PATTERNS:
        if re.search(pattern, email_lower):
            return True
    return False

def strip_cdata(name):
    """Strip CDATA tags (case-insensitive)."""
    name = re.sub(r'<!\[cdata\[(.*?)\]\]>', r'\1', name, flags=re.IGNORECASE)
    name = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', name)
    return name

def extract_lead_person(name):
    """From a co-host itunes:name, extract the lead person."""
    name = html.unescape(name).strip()
    if ', ' in name:
        parts = [p.strip() for p in name.split(', ')]
        if len(parts) == 2:
            # Check if first part is a show descriptor
            first = parts[0]
            if re.search(r'\b(Mom|Dad|Show|Podcast|Network|The|A|An)\b', first, re.IGNORECASE):
                return parts[1]  # Second half is the lead
            else:
                return parts[0]  # First half is the lead
    return name

def is_single_person(name):
    """Validate that name looks like a single person."""
    parts = name.split()
    if len(parts) < 2:
        return False
    # Reject if any part is all uppercase or all lowercase (except normal casing)
    if any(p.isupper() or p.islower() for p in parts):
        return False
    if re.search(r'\d', name):
        return False
    if name[0].islower():
        return False
    return True

def is_person_name(name):
    """Heuristic: reject obvious non-person names from itunes:owner."""
    if not name or not name.strip():
        return False
    n = name.strip()
    n = html.unescape(n)
    n = strip_cdata(n)
    
    # Check drop list
    if n in DROP_NAMES:
        return False
    
    # Reject names ending in show/network/company terms
    if NON_PERSON_SUFFIXES.search(n):
        return False
    
    # Reject names starting with definite/indefinite articles or brand words
    if NON_PERSON_FIRST_WORDS.search(n):
        return False
    
    # Reject very long names (>50 chars) — likely show descriptions
    if len(n) > 50:
        return False
    
    # Reject names with multiple commas (likely 3+ hosts)
    if n.count(',') > 1:
        return False
    
    # Extract lead person if co-host
    lead_name = extract_lead_person(n)
    
    # Validate the lead name looks like a real person
    return is_single_person(lead_name)

def parse_name(name):
    """Parse full name into first_name, last_name."""
    name = html.unescape(name).strip()
    name = strip_cdata(name)
    name = extract_lead_person(name)
    parts = name.split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def insert_person(conn, first_name, last_name, email, podcast_title, feed_url, owner_name_raw):
    """Insert a person and their email using parameterized queries."""
    try:
        with conn.cursor() as cur:
            # INSERT people.people
            cur.execute("""
                INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data)
                VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s)
            """, (first_name, last_name, psycopg2.extras.Json({
                'podcast_title': podcast_title,
                'feed_url': feed_url,
                'owner_name_raw': owner_name_raw,
                'search_method': 'podcast_rss_apple'
            })))
            
            # SELECT id by name + source
            cur.execute("""
                SELECT id FROM people.people 
                WHERE first_name=%s AND last_name=%s AND source='blog-scout' 
                ORDER BY id DESC LIMIT 1
            """, (first_name, last_name))
            row = cur.fetchone()
            if not row:
                raise Exception(f"Failed to get ID for {first_name} {last_name}")
            person_id = row[0]
            
            # INSERT people.emails
            cur.execute("""
                INSERT INTO people.emails (person_id, email, source) 
                VALUES (%s, %s, 'blog-scout') 
                ON CONFLICT DO NOTHING
            """, (person_id, email))
            
            # UPDATE primary_email on people
            cur.execute("""
                UPDATE people.people SET primary_email=%s WHERE id=%s
            """, (email, person_id))
            
            conn.commit()
            return person_id
    except Exception as e:
        conn.rollback()
        raise e


def fetch_feed(feed_url):
    """Fetch and parse RSS feed, extract itunes:owner email and name."""
    try:
        resp = requests.get(feed_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        content = resp.text
        
        # Extract <itunes:owner><itunes:name> and <itunes:owner><itunes:email>
        owner_name_match = re.search(r'<itunes:owner>\s*<itunes:name>(.*?)</itunes:name>', content, re.IGNORECASE | re.DOTALL)
        owner_email_match = re.search(r'<itunes:owner>\s*<itunes:email>(.*?)</itunes:email>', content, re.IGNORECASE | re.DOTALL)
        
        # Fallback to <managingEditor> and <webMaster>
        if not owner_email_match:
            owner_email_match = re.search(r'<managingEditor>(.*?)</managingEditor>', content, re.IGNORECASE | re.DOTALL)
        if not owner_name_match:
            owner_name_match = re.search(r'<webMaster>(.*?)</webMaster>', content, re.IGNORECASE | re.DOTALL)
        
        owner_name = owner_name_match.group(1).strip() if owner_name_match else None
        owner_email = owner_email_match.group(1).strip() if owner_email_match else None
        
        return owner_name, owner_email
    except Exception as e:
        print(f"  Error fetching {feed_url}: {e}")
        return None, None


def search_podcasts(term):
    """Search Apple Podcasts API for a term."""
    try:
        params = {'term': term, 'entity': 'podcast', 'limit': 25}
        resp = requests.get(APPLE_API_URL, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get('results', [])
    except Exception as e:
        print(f"  Error searching '{term}': {e}")
        return []


if __name__ == "__main__":
    import psycopg2.extras
    
    print("Starting Blog Scout Podcast RSS v2.1")
    print(f"Search terms: {len(SEARCH_TERMS)}")
    
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    
    total_inserted = 0
    total_checked = 0
    
    for term in SEARCH_TERMS:
        print(f"\nSearching: {term}")
        podcasts = search_podcasts(term)
        print(f"  Found {len(podcasts)} podcasts")
        
        for pod in podcasts:
            feed_url = pod.get('feedUrl')
            podcast_title = pod.get('collectionName', 'Unknown')
            if not feed_url:
                continue
            
            total_checked += 1
            owner_name, owner_email = fetch_feed(feed_url)
            
            if not owner_name or not owner_email:
                continue
            
            owner_email = owner_email.lower()
            
            # Validate
            if is_generic_email(owner_email):
                continue
            if not is_person_name(owner_name):
                continue
            
            first_name, last_name = parse_name(owner_name)
            if not first_name or not last_name:
                continue
            
            print(f"  INSERT: {first_name} {last_name} | {owner_email} | {podcast_title}")
            
            try:
                insert_person(conn, first_name, last_name, owner_email, podcast_title, feed_url, owner_name)
                total_inserted += 1
            except Exception as e:
                print(f"  Error inserting: {e}")
    
    conn.close()
    print(f"\nDone. Checked {total_checked} feeds, inserted {total_inserted} new prospects.")