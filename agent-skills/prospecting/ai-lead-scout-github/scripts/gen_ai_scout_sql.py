#!/usr/bin/env python3
"""
SQL generator for AI scout leads.
Reads /tmp/ai_scout_all_leads.json, does DB-level dedup, generates batch SQL.
"""

import json, subprocess, sys, os

def run_psql(query):
    """Run a psql query and return results as list of strings"""
    cmd = [
        'psql', '-h', '/var/run/postgresql', 
        '-U', 'successbrian', 
        '-d', 'people_unified',
        '-t', '-A',  # tuples only, no alignment
        '-c', query
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"PSQL error: {result.stderr}", file=sys.stderr)
        return []
    return [line.strip() for line in result.stdout.strip().split('\n') if line.strip()]

def main():
    # Load harvested leads
    with open('/tmp/ai_scout_all_leads.json', 'r') as f:
        leads = json.load(f)
    
    print(f"Loaded {len(leads)} leads from harvest", file=sys.stderr)
    
    # Get existing emails from DB for dedup
    existing_emails = set()
    emails_query = "SELECT lower(email) FROM people.emails"
    existing_list = run_psql(emails_query)
    for email in existing_list:
        existing_emails.add(email)
    
    print(f"Found {len(existing_emails)} existing emails in DB", file=sys.stderr)
    
    # Filter leads: remove duplicates and bad emails/names
    filtered_leads = []
    seen_emails = set()
    seen_names = set()
    
    for lead in leads:
        email_lower = lead['email'].lower()
        name_key = f"{lead['first'].lower()}|{lead['last'].lower()}"
        
        # Skip if email already exists in DB or seen in this batch
        if email_lower in existing_emails or email_lower in seen_emails:
            continue
            
        # Skip if name already seen in this batch (optional but recommended)
        if name_key in seen_names:
            continue
            
        # Basic validation (should already be filtered by harvest script)
        if not lead['email'] or '@' not in lead['email']:
            continue
            
        seen_emails.add(email_lower)
        seen_names.add(name_key)
        filtered_leads.append(lead)
    
    print(f"After dedup: {len(filtered_leads)} new leads", file=sys.stderr)
    
    # Generate batch SQL
    sql_lines = ["BEGIN;"]
    
    for lead in filtered_leads:
        # Build extra_data as JSON object (not string)
        extra_data = f'''json_build_object(
            'repo', '{lead['repo']}',
            'stars', {lead['stars']},
            'topic', '{lead['topic']}'
        )'''
        
        sql_lines.append(f'''
INSERT INTO people.people (id, first_name, last_name, source, tags, status, primary_email, extra_data)
VALUES ((SELECT nextval('people.people_id_seq')), 
        '{lead["first"]}', '{lead["last"]}', 
        'ai-scout', ARRAY['ai'], 'new', 
        '{lead["email"]}', 
        {extra_data});
INSERT INTO people.emails (person_id, email, source)
VALUES ((SELECT currval('people.people_id_seq')), 
        '{lead["email"]}', 
        'ai-scout')
ON CONFLICT DO NOTHING;'''.strip())
    
    sql_lines.append("COMMIT;")
    
    # Write SQL file
    sql_content = '\n'.join(sql_lines)
    with open('/tmp/ai_scout_batch.sql', 'w') as f:
        f.write(sql_content)
    
    print(f"Generated batch SQL with {len(filtered_leads)} INSERTs → /tmp/ai_scout_batch.sql", file=sys.stderr)
    
    # Also output leads for verification
    print("\nLeads to be inserted:")
    for lead in filtered_leads:
        print(f"  {lead['first']} {lead['last']} <{lead['email']}> | {lead['repo']} ({lead['stars']}★)")

if __name__ == '__main__':
    main()