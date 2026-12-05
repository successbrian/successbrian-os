#!/usr/bin/env python3
"""
Run the blog scout podcast RSS pipeline to find 5-10 prospects.
Fixed version with better co-host parsing and filtering.
"""
import sys
sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/prospecting/blog-lead-scouting/scripts')

from blog_scout_podcast_rss import (
    SEARCH_TERMS, APPLE_API_URL, HEADERS, GENERIC_EMAIL_PATTERNS,
    NON_PERSON_SUFFIXES, NON_PERSON_FIRST_WORDS, DROP_NAMES,
    is_generic_email, strip_cdata, extract_lead_person, is_single_person,
    is_person_name, parse_name, insert_person
)
import requests
import psycopg2
import psycopg2.extras
import xml.etree.ElementTree as ET
import re
import html
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

DB_CONFIG = {
    'host': '/var/run/postgresql',
    'user': 'successbrian',
    'database': 'people_unified'
}

def fetch_podcasts(term, limit=20):
    """Fetch podcasts from Apple Podcasts Search API."""
    params = {'term': term, 'entity': 'podcast', 'limit': limit, 'media': 'podcast'}
    try:
        resp = requests.get(APPLE_API_URL, params=params, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            print(f"  API error for '{term}': {resp.status_code}")
            return []
        data = resp.json()
        return data.get('results', [])
    except Exception as e:
        print(f"  API exception for '{term}': {e}")
        return []

def fetch_rss_feed(feed_url):
    """Fetch and parse RSS feed for itunes:owner."""
    try:
        resp = requests.get(feed_url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return None
        root = ET.fromstring(resp.content)
        # Find itunes:owner
        for owner in root.iter():
            if owner.tag.endswith('owner') or 'owner' in owner.tag.lower():
                name = None
                email = None
                for child in owner:
                    if child.tag.endswith('name'):
                        name = child.text
                    elif child.tag.endswith('email'):
                        email = child.text
                if name and email:
                    return {'name': name, 'email': email}
    except Exception as e:
        pass
    return None

def email_exists_in_db(conn, email):
    """Check if email already exists in people.emails."""
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM people.emails WHERE LOWER(email) = LOWER(%s) LIMIT 1", (email,))
        return cur.fetchone() is not None

def name_exists_in_db(conn, first_name, last_name):
    """Check if name already exists in people.people for blog-scout."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' LIMIT 1",
            (first_name, last_name)
        )
        return cur.fetchone() is not None

def is_generic_sales_email(email):
    """Check for generic/sales/support email patterns."""
    email_lower = email.lower()
    generic_prefixes = ['sales@', 'support@', 'info@', 'contact@', 'hello@', 'admin@', 'podcast@', 'press@', 'media@', 'team@', 'office@']
    for prefix in generic_prefixes:
        if email_lower.startswith(prefix):
            return True
    return False

def is_company_name(name):
    """Heuristic to detect company/brand names vs person names."""
    name_lower = name.lower()
    company_indicators = [
        'digital', 'media', 'group', 'network', 'studio', 'labs', 'works', 'solutions',
        'marketing', 'agency', 'consulting', 'services', 'systems', 'tech', 'technologies',
        'creative', 'design', 'studio', 'productions', 'collective', 'partners', 'ventures'
    ]
    for indicator in company_indicators:
        if indicator in name_lower:
            return True
    return False

def process_term(term, conn, max_prospects=10):
    """Process a single search term."""
    print(f"\n=== Searching: {term} ===")
    podcasts = fetch_podcasts(term)
    print(f"  Found {len(podcasts)} podcasts")
    
    prospects = []
    
    for pod in podcasts:
        if len(prospects) >= max_prospects:
            break
            
        feed_url = pod.get('feedUrl')
        podcast_title = pod.get('trackName', '')
        
        if not feed_url:
            continue
            
        # Skip anchor.fm feeds early (rarely have itunes:email)
        if 'anchor.fm' in feed_url:
            continue
            
        owner = fetch_rss_feed(feed_url)
        if not owner:
            continue
            
        owner_name = owner['name']
        owner_email = owner['email']
        
        # Filter generic emails
        if is_generic_email(owner_email):
            continue
        if is_generic_sales_email(owner_email):
            continue
            
        # Validate person name
        if not is_person_name(owner_name):
            continue
            
        first_name, last_name = parse_name(owner_name)
        
        # Reject company names
        if is_company_name(f"{first_name} {last_name}"):
            continue
            
        # Check DB for duplicates
        if email_exists_in_db(conn, owner_email):
            print(f"  Duplicate email: {owner_email}")
            continue
        if name_exists_in_db(conn, first_name, last_name):
            print(f"  Duplicate name: {first_name} {last_name}")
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
    print("BLOG SCOUT - Podcast RSS Pipeline (Fixed)")
    print("=" * 60)
    
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    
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
                    
            time.sleep(1)  # Rate limit Apple API
            
    finally:
        conn.close()
    
    print(f"\n{'='*60}")
    print(f"COMPLETE: {len(all_prospects)} prospects inserted")
    print(f"{'='*60}")
    
    for i, p in enumerate(all_prospects, 1):
        print(f"  {i}. {p['first_name']} {p['last_name']} - {p['email']} ({p['podcast_title']})")

if __name__ == '__main__':
    main()