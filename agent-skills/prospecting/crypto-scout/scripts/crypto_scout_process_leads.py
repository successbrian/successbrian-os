#!/usr/bin/env python3
"""
Crypto Scout - Process Extracted Leads
Handles deduplication, name collision checking, and atomic insertion of crypto leads.
Usage: 
  1. Extract leads via GitHub API or other means into /tmp/crypto_raw_leads.json
  2. Run this script to process and insert them
Input format: [{"first_name": "...", "last_name": "...", "email": "...", "repo": "..."}, ...]
"""

import json
import subprocess
import sys

def load_leads(path):
    """Load leads from JSON file."""
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"ERROR: Leads file not found: {path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in {path}: {e}")
        sys.exit(1)

def check_email_dedup(leads):
    """Check leads against existing emails in people_emails table."""
    if not leads:
        return []
    
    emails = [lead['email'] for lead in leads]
    emails_sql = ','.join(f"'{e.replace(chr(39), chr(39)*2)}'" for e in emails)
    
    query = f"""
    SELECT e.email
    FROM people.emails e
    WHERE e.email IN ({emails_sql})
    """
    
    result = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', query],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    existing = set()
    if result.stdout.strip():
        for line in result.stdout.strip().split('\n'):
            existing.add(line.strip())
    
    print(f"Email dedup: {len(leads)} input -> {len([l for l in leads if l['email'] not in existing])} new after email check")
    return [lead for lead in leads if lead['email'] not in existing]

def check_name_collisions(leads):
    """Check leads for name collisions against ALL sources in people_people."""
    if not leads:
        return [], []
    
    good = []
    collisions = []
    
    for lead in leads:
        fn = lead['first_name'].replace("'", "''")
        ln = lead['last_name'].replace("'", "''")
        
        query = f"""
        SELECT id, source FROM people.people 
        WHERE lower(first_name)=lower('{fn}') 
          AND lower(last_name)=lower('{ln}')
        LIMIT 1;
        """
        
        result = subprocess.run(
            ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', query],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.stdout.strip():
            collisions.append((lead, result.stdout.strip()))
        else:
            good.append(lead)
    
    print(f"Name collision check: {len(leads)} -> {len(good)} good, {len(collisions)} collisions")
    if collisions:
        print("  Collisions:")
        for lead, info in collisions[:5]:  # Show first 5
            print(f"    {lead['first_name']} {lead['last_name']} ({lead['email']}) -> {info}")
        if len(collisions) > 5:
            print(f"    ... and {len(collisions) - 5} more")
    
    return good, collisions

def build_insert_sql(leads):
    """Build single-file CTE SQL for atomic insertion."""
    if not leads:
        return ""
    
    sql_lines = []
    for lead in leads:
        fn = lead['first_name'].replace("'", "''")
        ln = lead['last_name'].replace("'", "''")
        em = lead['email'].replace("'", "''")
        repo = lead['repo'].replace("'", "''")
        
        sql_lines.append(f"""
WITH ins AS (
    INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, extra_data)
    VALUES ('{fn}', '{ln}', 'crypto-scout', ARRAY['crypto','GitHub','developer'], 'new', '{em}',
            json_build_object('repo', '{repo}', 'extracted_at', NOW()::text))
    RETURNING id
)
INSERT INTO people.emails (person_id, email, source)
SELECT id, '{em}', 'crypto-scout' FROM ins
ON CONFLICT DO NOTHING;
""")
    
    return '\n'.join(sql_lines)

def execute_insert(sql):
    """Execute the insertion SQL."""
    if not sql.strip():
        print("No leads to insert.")
        return 0
    
    # Write to temp file
    with open('/tmp/crypto_insert.sql', 'w') as f:
        f.write(sql)
    
    print(f"Inserting {sql.count('WITH ins AS')} leads...")
    result = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-f', '/tmp/crypto_insert.sql'],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    if result.returncode != 0:
        print(f"INSERT FAILED:")
        print(f"STDERR: {result.stderr}")
        return 0
    
    # Count inserted rows by counting "INSERT 0 1" in stdout
    inserted = result.stdout.count('INSERT 0 1')
    print(f"Successfully inserted {inserted} leads.")
    if result.stderr.strip():
        print(f"NOTICES: {result.stderr.strip()}")
    
    return inserted

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Process and insert crypto scout leads')
    parser.add_argument('--leads-file', default='/tmp/crypto_raw_leads.json',
                       help='Path to JSON file containing raw leads')
    parser.add_argument('--skip-email-dedup', action='store_true',
                       help='Skip email deduplication check')
    parser.add_argument('--skip-name-check', action='store_true',
                       help='Skip name collision check')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be inserted without actually inserting')
    
    args = parser.parse_args()
    
    # Load leads
    leads = load_leads(args.leads_file)
    if not leads:
        print("No leads to process.")
        return
    
    print(f"Loaded {len(leads)} raw leads from {args.leads_file}")
    
    # Step 1: Email deduplication
    if not args.skip_email_dedup:
        leads = check_email_dedup(leads)
        if not leads:
            print("No leads remaining after email deduplication.")
            return
    else:
        print("Skipping email deduplication check.")
    
    # Step 2: Name collision check
    if not args.skip_name_check:
        leads, collisions = check_name_collisions(leads)
        if not leads:
            print("No leads remaining after name collision check.")
            return
    else:
        print("Skipping name collision check.")
        collisions = []
    
    # Step 3: Build and execute insertion
    sql = build_insert_sql(leads)
    
    if args.dry_run:
        print("\n=== DRY RUN - SQL that would be executed ===")
        print(sql)
        print(f"\nWould insert {len(leads)} leads.")
        return
    
    inserted = execute_insert(sql)
    
    # Verification
    if inserted > 0:
        print("\n=== Verification ===")
        result = subprocess.run(
            ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c',
             "SELECT count(*) FROM people.people WHERE source='crypto-scout';"],
            capture_output=True,
            text=True
        )
        if result.stdout.strip():
            print(f"Total crypto-scout leads in DB: {result.stdout.strip()}")

if __name__ == '__main__':
    main()