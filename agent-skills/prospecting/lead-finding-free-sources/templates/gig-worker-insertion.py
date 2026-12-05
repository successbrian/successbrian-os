#!/usr/bin/env python3
# Template: Gig Worker Prospect Insertion Script
# Use this pattern for inserting gig worker prospects into people_unified

import subprocess
import json

def get_next_id():
    """Get next available ID from sequence"""
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c",
         "SELECT nextval('people.people_id_seq');"],
        capture_output=True, text=True
    )
    return result.stdout.strip()

def insert_prospect(first_name, last_name, email, source, tags=['gig_worker']):
    """Insert a prospect with explicit sequence ID"""
    person_id = get_next_id()
    
    # Insert person
    insert_sql = f"INSERT INTO people.people (id, first_name, last_name, source, tags, status) VALUES ({person_id}, '{first_name}', '{last_name}', '{source}', ARRAY[{','.join(tags)}], 'new');"
    
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-c", insert_sql],
        capture_output=True, text=True
    )
    
    if result.returncode != 0:
        return None, result.stderr
    
    # Insert email
    email_sql = f"INSERT INTO people.emails (person_id, email, source) VALUES ({person_id}, '{email}', '{source}') ON CONFLICT DO NOTHING;"
    subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-c", email_sql],
        capture_output=True, text=True
    )
    
    return person_id, None

# Example usage:
if __name__ == "__main__":
    prospects = [
        ("John", "Doe", "john@example.com", "gig-scout"),
        ("Jane", "Smith", "jane@example.com", "gig-scout"),
    ]
    
    for fn, ln, email, source in prospects:
        pid, err = insert_prospect(fn, ln, email, source)
        if pid:
            print(f"INSERTED: {fn} {ln} - {email} (ID: {pid})")
        else:
            print(f"ERROR: {err}")