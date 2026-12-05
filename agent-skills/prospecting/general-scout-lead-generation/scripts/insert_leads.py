#!/usr/bin/env python3
"""
Insert General Scout leads into ecosystem_central.lead_scraper.oliabo_leads
Uses the existing DB trigger guard_oliabo_leads_insert() for all 3 guards:
1. Business-name poison guard (legal suffixes + org keywords)
2. Unique (full_name, email) dedup
3. Cross-join guard (email already mapped to different full_name)
"""

import os
import json
import psycopg2
import psycopg2.extras
import re
from datetime import datetime

# Business-name poison guard (same as DB trigger)
BIZ_RE = re.compile(
    r'(LLC|INC|CORPORATION|CORP|LTD|LLP|COMPANY|CO\b|P\.?C\.?|PLLC|PARTNERSHIP|'
    r'GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|'
    r'CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES|&)',
    re.IGNORECASE
)

# Known business email domains to skip
BUSINESS_EMAIL_DOMAINS = frozenset([
    'biggerpockets.com', 'kw.com', 'egte.co.uk', 'intrigueme.ca', 'hbo.com',
    'internachi.org', 'peaksigning.com', 'concretemystique.com', 'gro.inc',
    'pcapainted.org', 'renoworks.com', 'colepublishing.com', 'mastergrabber.com',
    'miamire.com', 'nowbam.com', 'citruspa.org', 'escrowofficetalk.com',
    'comcast.net', 'scinvestors.com', 'forconstructionpros.com', 'anchor.fm',
    'getsync.pro', 'egte.co.uk', 'intrigueme.ca', 'privaterelay.appleid.com',
    'buzzsprout.com', 'libsyn.com', 'simplecast.com', 'megaphone.fm',
    'podbean.com', 'acast.com', 'spreaker.com', 'transistor.fm', 'fountain.fm',
])

def is_business_name(name):
    """Check if full_name matches a business entity pattern."""
    if not name or not isinstance(name, str):
        return True
    name = name.strip()
    if not name:
        return True
    if BIZ_RE.search(name):
        return True
    return False

def is_business_email(email):
    """Check if email domain is a known business/hosting domain."""
    if not email or '@' not in email:
        return True
    domain = email.split('@')[1].lower()
    if domain in BUSINESS_EMAIL_DOMAINS:
        return True
    return False

def load_leads(filepath):
    """Load leads from JSON file."""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
    return []

def get_connection():
    return psycopg2.connect(
        host="127.0.0.1",
        user="successbrian",
        password=os.environ.get("PGPASSWORD"),
        dbname="ecosystem_central",
        connect_timeout=15
    )

def insert_batch(conn, leads, source, source_url):
    """Insert a batch of leads using staging table approach."""
    if not leads:
        return 0
    
    cur = conn.cursor()
    try:
        # Create temp staging table
        cur.execute("""
            CREATE TEMP TABLE IF NOT EXISTS _gs_staging (
                full_name text,
                email text,
                source text,
                source_url text
            ) ON COMMIT DROP
        """)
        cur.execute("TRUNCATE _gs_staging")
        
        # Insert into staging
        psycopg2.extras.execute_batch(cur,
            "INSERT INTO _gs_staging (full_name, email, source, source_url) VALUES (%s, %s, %s, %s)",
            [(fn, em, source, source_url) for fn, em in leads],
            page_size=1000
        )
        
        # Insert from staging to main table with dedup guards
        # The trigger will handle: business-name, dup (full_name,email), cross-join (email->different name)
        cur.execute("""
            INSERT INTO lead_scraper.oliabo_leads (full_name, email, source, source_url, created_at)
            SELECT s.full_name, s.email, s.source, s.source_url, now()
            FROM _gs_staging s
            WHERE NOT EXISTS (
                SELECT 1 FROM lead_scraper.oliabo_leads t
                WHERE t.full_name = s.full_name AND t.email = s.email
            )
            AND NOT EXISTS (
                SELECT 1 FROM lead_scraper.oliabo_leads t
                WHERE t.email = s.email
                  AND t.full_name IS DISTINCT FROM s.full_name
            )
        """)
        
        inserted = cur.rowcount
        conn.commit()
        return inserted
    except Exception as e:
        conn.rollback()
        print(f"Insert error: {e}")
        return 0
    finally:
        cur.close()

def main():
    # Lead files to process
    lead_files = [
        ('/home/successbrian/nola_str_leads.json', 'general-scout:licensing-board', 'https://data.nola.gov/resource/2ei9-wqw2'),
        ('/home/successbrian/nola_str_apps_leads.json', 'general-scout:licensing-board', 'https://data.nola.gov/resource/en36-xvxg'),
        ('/home/successbrian/tx_notary_leads.json', 'general-scout:licensing-board', 'https://data.texas.gov/resource/gmd3-bnrd'),
        ('/home/successbrian/podcast_personal_leads.json', 'general-scout:podcast-rss', 'https://itunes.apple.com/search'),
    ]
    
    conn = get_connection()
    total_inserted = 0
    total_processed = 0
    total_filtered = 0
    
    try:
        for filepath, source, source_url in lead_files:
            print(f"\nProcessing {filepath}...")
            leads = load_leads(filepath)
            print(f"  Loaded {len(leads)} raw leads")
            
            # Filter leads
            filtered = []
            for full_name, email in leads:
                total_processed += 1
                if is_business_name(full_name):
                    total_filtered += 1
                    continue
                if is_business_email(email):
                    total_filtered += 1
                    continue
                filtered.append((full_name, email))
            
            print(f"  After filtering: {len(filtered)} leads")
            
            # Insert in batches
            batch_size = 5000
            for i in range(0, len(filtered), batch_size):
                batch = filtered[i:i+batch_size]
                inserted = insert_batch(conn, batch, source, source_url)
                total_inserted += inserted
                print(f"  Batch {i//batch_size + 1}: inserted {inserted}")
        
        print(f"\n{'='*50}")
        print(f"Total processed: {total_processed}")
        print(f"Total filtered out (business-name/email): {total_filtered}")
        print(f"Total inserted: {total_inserted}")
        print(f"{'='*50}")
        
    finally:
        conn.close()

if __name__ == '__main__':
    main()