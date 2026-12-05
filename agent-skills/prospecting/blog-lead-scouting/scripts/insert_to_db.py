#!/usr/bin/env python3
"""
Insert blog lead prospects into people_unified database.
Usage: python3 insert_to_db.py
Requires: contributors.json from extract_contributors.py
"""

import json
import subprocess
from pathlib import Path

def insert_into_db(contributors):
    """Insert contributors into the database"""
    base_path = Path('/tmp/blog_scout_prospects')
    
    # SQL to insert into people.people and get the ID
    people_insert_template = """
INSERT INTO people.people (first_name, last_name, source, tags, status)
VALUES ('{first_name}', '{last_name}', 'blog-scout', ARRAY['blogger'], 'new')
ON CONFLICT DO NOTHING
RETURNING id;
"""
    
    # SQL to insert email
    email_insert_template = """
INSERT INTO people.emails (person_id, email, source)
VALUES ({person_id}, '{email}', 'blog-scout')
ON CONFLICT DO NOTHING;
"""
    
    # SQL to select existing person ID
    select_sql_template = """
SELECT id FROM people.people 
WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'blog-scout'
LIMIT 1;
"""
    
    inserted_count = 0
    skipped_count = 0
    
    for contrib in contributors:
        # Escape single quotes in names and emails
        first_name = contrib['first_name'].replace("'", "''")
        last_name = contrib['last_name'].replace("'", "''")
        email = contrib['email'].replace("'", "''")
        
        # Insert into people
        people_sql = people_insert_template.format(
            first_name=first_name,
            last_name=last_name
        )
        
        # Write to temp file and execute
        people_sql_file = base_path / 'insert_people.sql'
        with open(people_sql_file, 'w') as f:
            f.write(people_sql)
        
        result = subprocess.run([
            'psql', '-h', '/var/run/postgresql', '-U', 'successbrian', 
            '-d', 'people_unified', '-t', '-A', '-f', str(people_sql_file)
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"Error inserting person: {result.stderr}")
            skipped_count += 1
            continue
            
        # Parse the output - first line is the ID, second line is "INSERT 0 1" or similar
        output_lines = [line.strip() for line in result.stdout.strip().split('\n') if line.strip()]
        person_id_str = None
        
        if output_lines:
            # First line should be the ID if INSERT succeeded
            potential_id = output_lines[0]
            if potential_id.isdigit():
                person_id_str = potential_id
            # If first line is not a digit, check if there's a second line that is
            elif len(output_lines) > 1 and output_lines[1].isdigit():
                person_id_str = output_lines[1]
        
        if not person_id_str:
            # Either conflict occurred or we couldn't parse - try to select existing
            select_sql = select_sql_template.format(
                first_name=first_name,
                last_name=last_name
            )
            
            select_sql_file = base_path / 'select_id.sql'
            with open(select_sql_file, 'w') as f:
                f.write(select_sql)
                
            result = subprocess.run([
                'psql', '-h', '/var/run/postgresql', '-U', 'successbrian', 
                '-d', 'people_unified', '-t', '-A', '-f', str(select_sql_file)
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Error selecting person: {result.stderr}")
                skipped_count += 1
                continue
                
            person_id_str = result.stdout.strip()
            if not person_id_str:
                print(f"Could not find or insert person: {first_name} {last_name}")
                skipped_count += 1
                continue
        
        try:
            person_id = int(person_id_str)
        except ValueError:
            print(f"Invalid person ID: {person_id_str}")
            skipped_count += 1
            continue
        
        # Insert email
        email_sql = email_insert_template.format(
            person_id=person_id,
            email=email
        )
        
        email_sql_file = base_path / 'insert_email.sql'
        with open(email_sql_file, 'w') as f:
            f.write(email_sql)
        
        result = subprocess.run([
            'psql', '-h', '/var/run/postgresql', '-U', 'successbrian', 
            '-d', 'people_unified', '-t', '-A', '-f', str(email_sql_file)
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"Error inserting email: {result.stderr}")
            # Don't skip here - the person was inserted, email failure is less critical
        
        inserted_count += 1
        
        if inserted_count % 10 == 0:
            print(f"Inserted {inserted_count} contributors...")
    
    print(f"\nDone! Inserted: {inserted_count}, Skipped: {skipped_count}")

def main():
    # Load contributors
    with open('/tmp/blog_scout_prospects/contributors.json', 'r') as f:
        contributors = json.load(f)
    
    print(f"Loaded {len(contributors)} contributors")
    insert_into_db(contributors)

if __name__ == '__main__':
    main()