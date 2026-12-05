#!/usr/bin/env python3
"""Out-of-state contamination check for Fresno pipeline.
Run this to verify contamination counts and state breakdown.
Updated Jul 20, 2026: Added contamination source breakdown.
"""
import subprocess

def query_db(sql):
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return result.stdout.strip() if result.returncode == 0 else None

# Check contamination by state
print("=== OUT-OF-STATE CONTAMINATION BY STATE ===")
oos = query_db("""
    SELECT p.state, COUNT(*) as cnt 
    FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND p.state IS NOT NULL 
    AND UPPER(p.state) NOT IN ('CA')
    GROUP BY p.state 
    ORDER BY cnt DESC
""")
print(oos or "No contamination")

# Total contamination count
total = query_db("""
    SELECT COUNT(*) 
    FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND p.state IS NOT NULL 
    AND UPPER(p.state) NOT IN ('CA')
""")
print(f"\nTotal contamination: {total or 0}")

# Contamination source breakdown
print("\n=== CONTAMINATION SOURCE BREAKDOWN ===")
src = query_db("""
    SELECT s.name as source_name, COUNT(*) as cnt
    FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    LEFT JOIN people.sources s ON p.source_id = s.id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND p.state IS NOT NULL 
    AND UPPER(p.state) NOT IN ('CA')
    GROUP BY s.name 
    ORDER BY cnt DESC
""")
print(src or "No contamination sources")