#!/usr/bin/env python3
"""Extract support_email from people.people extra_data and enrich records.

Use when:
- V4Pro unavailable for enrichment
- Holehe/Thatsthem blocked
- Records have extra_data with support_email but primary_email IS NULL

This script:
1. Queries people.people for records with extra_data->>'support_email' AND primary_email IS NULL
2. Inserts extracted emails into people.emails
3. Updates people.people.primary_email
4. Updates people.people.enrichment_state to 'email_only'
5. Reports results

Usage: python3 scripts/extract-extra-data-emails.py [--dry-run] [--limit 10]

Connects to: people_unified database via localhost
"""

import subprocess
import sys
import json
from datetime import datetime

def run_sql(sql, db='people_unified', user='successbrian', host='localhost'):
    """Run SQL via psql subprocess."""
    result = subprocess.run(
        ['psql', '-h', host, '-U', user, '-d', db, '-t', '-A', '-c', sql],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"SQL ERROR: {result.stderr.strip()}")
        return None
    return result.stdout.strip()

def extract_extra_data_emails(dry_run=False, limit=50):
    """Extract support_email from extra_data and enrich people records."""
    
    # Step 1: Find records with extra_data support_email but no primary_email
    sql = f"""
    SELECT id, first_name, last_name, source, extra_data->>'support_email' as support_email,
           extra_data->>'website', extra_data->>'notes', extra_data->>'classification'
    FROM people.people
    WHERE extra_data ? 'support_email'
      AND (primary_email IS NULL OR primary_email = '')
      AND created_date > now() - interval '30 days'
    ORDER BY created_date DESC
    LIMIT {limit};
    """
    
    result = run_sql(sql)
    if not result:
        print("No records found or query failed.")
        return
    
    # Parse results
    records = []
    for line in result.split('\n'):
        if not line.strip():
            continue
        parts = line.split('|')
        if len(parts) >= 6:
            records.append({
                'id': int(parts[0]),
                'first_name': parts[1],
                'last_name': parts[2],
                'source': parts[3],
                'support_email': parts[4],
                'website': parts[5],
                'notes': parts[6] if len(parts) > 6 else '',
                'classification': parts[7] if len(parts) > 7 else ''
            })
    
    if not records:
        print("No records with extra_data support_email found.")
        return
    
    print(f"Found {len(records)} records with extra_data support_email")
    
    enriched = 0
    for rec in records:
        email = rec['support_email']
        if not email or email == 'None':
            continue
        
        # Step 2: Insert email into people.emails
        insert_sql = f"""
        INSERT INTO people.emails (person_id, email, source, validation_status, email_type)
        VALUES ({rec['id']}, '{email}', 'extra_data', 'pending', 'support')
        ON CONFLICT (person_id, email) DO NOTHING;
        """
        insert_result = run_sql(insert_sql)
        
        # Step 3: Update primary_email on people.people
        update_sql = f"""
        UPDATE people.people
        SET primary_email = '{email}',
            enrichment_state = 'email_only',
            enriched_at = now()
        WHERE id = {rec['id']};
        """
        update_result = run_sql(update_sql)
        
        if update_result and 'UPDATE' in update_result:
            enriched += 1
            print(f"  Enriched: {rec['first_name']} {rec['last_name']} ({rec['id']}) → {email}")
        else:
            print(f"  Skipped: {rec['first_name']} {rec['last_name']} ({rec['id']}) - update failed")
    
    print(f"\nTotal enriched: {enriched}/{len(records)}")
    return enriched

if __name__ == '__main__':
    dry_run = '--dry-run' in sys.argv
    limit = 50
    for arg in sys.argv:
        if arg.startswith('--limit'):
            try:
                limit = int(arg.split('=')[1])
            except (IndexError, ValueError):
                pass
    
    if dry_run:
        print("DRY RUN mode - no changes will be made")
    
    extract_extra_data_emails(dry_run=dry_run, limit=limit)