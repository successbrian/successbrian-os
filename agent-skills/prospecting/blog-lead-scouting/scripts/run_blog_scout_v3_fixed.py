#!/usr/bin/env python3
"""
Blog Scout - Podcast RSS Pipeline v3
Implements lessons from skill documentation including:
- Proper co-host parsing (comma, &, | separators)
- Company name detection
- Better email filtering
- Transaction-safe duplicate checking
- FK-safe cleanup approach
"""
import sys
import re
import html
import requests
import psycopg2
import psycopg2.extras
import xml.etree.ElementTree as ET
import time

sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/prospecting/blog-lead-scouting/scripts')

DB_CONFIG = {
    'host': '/var/run/postgresql',
    'user': 'successbrian',
    'database': 'people_unified'
}

# Search terms from the skill
SEARCH_TERMS = [
    "start+a+blog", "blog+monetization", "blog+tips", "blog+traffic", "blog+seo",
    "blog+income", "blog+writer", "blog+side+income", "content+creator+blog",
    "blog+personal+finance", "blogger+lifestyle", "travel+blogger", "food+blogger",
    "tech+blogger", "fitness+blogger", "mom+blogger", "digital+nomad+blog",
    "solo+entrepreneur+blog", "personal+brand+blog", "content+strategy+blog",
    "blogging+for+beginners", "how+to+blog", "blog+growth", "make+money+blogging",
    "affiliate+marketing+blog", "blog+seo+tips", "blog+traffic+growth",
    "content+marketing+blog", "blog+2025"
]

# Enhanced generic email patterns
GENERIC_EMAIL_PATTERNS = [
    r'@anchor\\.fm$', r'@captivate\\.fm$', r'@buzzsprout\\.com$',
    r'@libsyn\\.com$', r'@art19\\.com$', r'@simplecast\\.com$',
    r'@podbean\\.com$', r'@megaphone\\.fm$', r'@rss\\.com$',
    r'@teamspi\\.com$', r'feeds@soundcloud\\.com$', r'feeds@',
    r'^info\\+[a-f0-9]{8,}@', r'@mg-eu\\.acast\\.com$', r'@mg\\.acast\\.com$',
    r'^noreply@', r'^hello@', r'^info@', r'^support@', r'^contact@',
    r'@blogger\\.com$', r'^podcasts\\+[a-f0-9]+@', r'^podcasts\\d+\\+',
    r'^feeds@', r'^staff@', r'^podcasts@', r'^hallo@', r'^customer@',
    r'@nytimes\\.com$', r'@purdue\\.edu$', r'@.*\\.edu$', r'@.*\\.gov$',
    r'sales@', r'support@', r'info@', r'contact@', r'hello@', r'admin@',
    r'podcast@', r'press@', r'media@', r'team@', r'office@'
]

# Company/brand name indicators
COMPANY_INDICATORS = [
    'digital', 'media', 'group', 'network', 'studio', 'labs', 'works',
    'solutions', 'marketing', 'agency', 'consulting', 'services',
    'systems', 'tech', 'technologies', 'creative', 'design', 'productions',
    'collective', 'partners', 'ventures', 'llc', 'inc', 'corp', 'ltd',
    'company', 'co', 'llp', 'plc', 'gmbh', 'kga', 'ab', 'oy', 'as', 'sa',
    'k.k.', 'k.k', 'pty ltd', 'pte ltd'
]

# Non-person suffixes from skill (fixed escaping)
NON_PERSON_SUFFIXES = re.compile(
    r'(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|'
    r'Collective|University|Society|Church|Ministry|Organization|GmbH|LLP|Ltd|'
    r'Corp|PLLP|BV|NV|AB|OY|AS|SA|Sp\\\\ z o\\\\.)',
    re.IGNORECASE,
)

# Non-person first words from skill (fixed escaping)
NON_PERSON_FIRST_WORDS = re.compile(
    r'^(The|A|An|How|Find|Our|Your|Get|Start|This|These|Those|'
    r'Side|Build|Content|Optimal|Digital|Impact|Data|Creative|'
    r'Couple|Pam|Radiant|Virtual|Confident|New|Brown|Writer|Blogger|'
    r'Adsy|Mokkup|Gigs|Gigaxon|Feast|Marketing|Everything|Simple|'
    r'Crazy|Endless|Sgt|Books|Tax|Key2|Spanishland|Design|Affiliate|'
    r'First|Last|Perfect|Strangers|Wonders|Radio|Network|Society|'
    r'Church|Ministry|GmbH|LLP|Ltd|Corp|PLLP|BV|NV|AB|OY|AS|SA|Sp\\\\.)',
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
    'GitHub Student', 'GitHub Teacher'
}

def fetch_podcasts(term, limit=20):
    """Fetch podcasts from Apple Podcasts Search API."""
    params = {'term': term, 'entity': 'podcast', 'limit': limit, 'media': 'podcast'}
    try:
        resp = requests.get('https://itunes.apple.com/search', params=params,
                          headers={'User-Agent': 'Mozilla/5.0'}, timeout=15)
        if resp.status_code != 200:
            return []
        return resp.json().get('results', [])
    except Exception:
        return []

def fetch_rss_feed(feed_url):
    """Fetch and parse RSS feed for itunes:owner."""
    try:
        resp = requests.get(feed_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15)
        if resp.status_code != 200:
            return None
        root = ET.fromstring(resp.content)
        for owner in root.iter():
            if owner.tag.endswith('owner') or 'owner' in owner.tag.lower():
                name = email = None
                for child in owner:
                    if child.tag.endswith('name'):
                        name = child.text
                    elif child.tag.endswith('email'):
                        email = child.text
                if name and email:
                    return {'name': name.strip(), 'email': email.strip()}
    except Exception:
        pass
    return None

def is_generic_email(email):
    """Check if email matches any generic pattern."""
    email_lower = email.lower()
    for pattern in GENERIC_EMAIL_PATTERNS:
        if re.search(pattern, email_lower):
            return True
    return False

def is_company_name(name):
    """Check if name appears to be a company/brand."""
    name_lower = name.lower()
    for indicator in COMPANY_INDICATORS:
        if indicator in name_lower:
            return True
    return False

def extract_lead_person(name):
    """Extract lead person from co-host format."""
    name = html.unescape(name).strip()
    # Handle various separators: comma, ampersand, pipe
    separators = [', ', ' & ', ' | ', ' &', '|', ',']
    for sep in separators:
        if sep in name:
            parts = [p.strip() for p in name.split(sep)]
            if len(parts) == 2:
                # Check if first part is likely a show descriptor
                first = parts[0]
                if re.search(r'\\\\b(Mom|Dad|Show|Podcast|Network|The|A|An|&|\\\\|)\\\\b', first, re.IGNORECASE):
                    return parts[1]  # Second half is lead
                else:
                    return parts[0]  # First half is lead
    return name

def is_person_name(name):
    """Validate that name looks like a single person."""
    if not name or not name.strip():
        return False
    
    name = name.strip()
    if name in DROP_NAMES:
        return False
        
    if NON_PERSON_SUFFIXES.search(name):
        return False
        
    if NON_PERSON_FIRST_WORDS.search(name):
        return False
        
    # Reject if too long (likely show description)
    if len(name) > 50:
        return False
        
    # Reject multiple commas (3+ hosts)
    if name.count(',') > 1:
        return False
        
    # Extract lead and validate
    lead_name = extract_lead_person(name)
    if lead_name != name:  # It was a co-host format
        name = lead_name
        
    # Check if it looks like a person name
    parts = name.split()
    if len(parts) < 2:
        return False
        
    # Check for normal casing (not all caps or all lowercase)
    if any(p.isupper() or p.islower() for p in parts):
        return False
        
    # Reject if contains digits
    if re.search(r'\\\\d', name):
        return False
        
    # Reject if starts with lowercase
    if name[0].islower():
        return False
        
    # Reject if contains company indicators
    if is_company_name(name):
        return False
        
    return True

def parse_name(name):
    """Parse full name into first_name, last_name."""
    name = html.unescape(name).strip()
    name = extract_lead_person(name)
    parts = name.split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def email_exists_in_transaction(cursor, email):
    """Check if email exists in current transaction."""
    cursor.execute("SELECT 1 FROM people.emails WHERE LOWER(email) = LOWER(%s) LIMIT 1", (email,))
    return cursor.fetchone() is not None

def name_exists_in_transaction(cursor, first_name, last_name):
    """Check if name exists in current transaction."""
    cursor.execute(
        "SELECT 1 FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' LIMIT 1",
        (first_name, last_name)
    )
    return cursor.fetchone() is not None

def insert_person(conn, first_name, last_name, email, podcast_title, feed_url, owner_name_raw):
    """Insert person using parameterized queries within transaction."""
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
        
        # Get the person ID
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
        
        # UPDATE primary_email
        cur.execute("""
            UPDATE people.people SET primary_email=%s WHERE id=%s
        """, (email, person_id))
        
        return person_id

def process_term(term, conn, max_prospects=10):
    """Process a single search term within a transaction."""
    print(f"\n=== Searching: {term} ===")
    podcasts = fetch_podcasts(term)
    print(f"  Found {len(podcasts)} podcasts")
    
    prospects = []
    
    for pod in podcasts:
        if len(prospects) >= max_prospects:
            break
            
        feed_url = pod.get('feedUrl')
        podcast_title = pod.get('trackName', '')
        
        if not feed_url or 'anchor.fm' in feed_url:
            continue
            
        owner = fetch_rss_feed(feed_url)
        if not owner:
            continue
            
        owner_name = owner['name']
        owner_email = owner['email']
        
        # Filtering
        if is_generic_email(owner_email):
            continue
        if not is_person_name(owner_name):
            continue
            
        first_name, last_name = parse_name(owner_name)
        if not first_name or not last_name:  # Need both names
            continue
            
        # Check duplicates within this transaction
        if email_exists_in_transaction(conn.cursor(), owner_email):
            print(f"  Duplicate email (tx): {owner_email}")
            continue
        if name_exists_in_transaction(conn.cursor(), first_name, last_name):
            print(f"  Duplicate name (tx): {first_name} {last_name}")
            continue
            
        print(f"  ✓ Prospect: {first_name} {last_name} <{owner_email}> from '{podcast_title}'")
        prospects.append({
            'first_name': first_name,
            'last_name': last_name,
            'email': owner_email,
            'podcast_title': podcast_title,
            'feed_url': feed_url,
            'owner_name_raw': owner_name
        })
        
    return prospects

def main():
    print("=" * 60)
    print("BLOG SCOUT - Podcast RSS Pipeline v3")
    print("=" * 60)
    
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False  # Manual transaction control
    
    all_prospects = []
    max_total = 10
    
    try:
        for term in SEARCH_TERMS:
            if len(all_prospects) >= max_total:
                break
                
            prospects = process_term(term, conn, max_prospects=max_total - len(all_prospects))
            
            for p in prospects:
                try:
                    pid = insert_person(conn, **p)
                    print(f"    → Inserted person_id={pid}")
                    all_prospects.append(p)
                except Exception as e:
                    print(f"    ✗ Insert failed: {e}")
                    conn.rollback()
                    
            # Commit after each search term to save progress
            conn.commit()
            time.sleep(1)  # Rate limit
            
    except Exception as e:
        print(f"\nError: {e}")
        conn.rollback()
    finally:
        conn.close()
    
    print(f"\n{'='*60}")
    print(f"COMPLETE: {len(all_prospects)} prospects inserted")
    print(f"{'='*60}")
    
    for i, p in enumerate(all_prospects, 1):
        print(f"  {i}. {p['first_name']} {p['last_name']} - {p['email']} ({p['podcast_title']})")

if __name__ == '__main__':
    main()