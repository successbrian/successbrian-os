#!/usr/bin/env python3
"""
Fresno Metro Lead Query Script
Quick metric checks for scout cycle reporting
"""
import subprocess

def pg_query(sql, db='people_unified'):
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', db, '-t', '-A', '-c', sql],
                       capture_output=True, text=True, timeout=30)
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr[:100]}"

if __name__ == '__main__':
    METRO = "'fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford'"
    
    # Total pipeline
    total = pg_query("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';")
    
    # With contact
    contact = pg_query(f"SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND LOWER(p.city) IN ({METRO}) AND p.primary_email IS NOT NULL;")
    
    # Wellness pros
    wellness = pg_query(f"SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND LOWER(p.city) IN ({METRO}) AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%nutrition%') AND p.primary_email IS NOT NULL;")
    
    # MLM consultants
    mlm = pg_query(f"SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND LOWER(p.city) IN ({METRO}) AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%' OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%');")
    
    # Chiropractors
    chiro = pg_query(f"SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.occupation ILIKE '%chiropractor%';")
    
    print(f"PIPELINE|{total}")
    print(f"CONTACT|{contact}")
    print(f"WELLNESS|{wellness}")
    print(f"MLM|{mlm}")
    print(f"CHIRO|{chiro}")