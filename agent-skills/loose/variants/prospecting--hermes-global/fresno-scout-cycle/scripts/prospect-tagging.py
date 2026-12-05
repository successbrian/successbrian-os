#!/usr/bin/env python3
"""Tag high-value Fresno wellness prospects with lead scores.
Run after discovery cycles to prioritize actionable targets.
"""
import subprocess

def tag_leads(sql):
    result = subprocess.run(
        ['psql', '-U', 'successbrian', '-d', 'people_unified', '-c', sql],
        capture_output=True, text=True, timeout=25
    )
    return result.stdout + result.stderr

# Nutritionists/Dietitians - highest priority
sql1 = """UPDATE people.pipelines pl SET lead_score = 80, status = 'suspect'
FROM people.people p WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_fresno'
AND (LOWER(p.occupation) LIKE '%nutrition%' OR LOWER(p.occupation) LIKE '%dietitian%')
AND p.primary_email IS NOT NULL AND UPPER(p.state) = 'CA';"""

# Wellness business owners - medium-high priority  
sql2 = """UPDATE people.pipelines pl SET lead_score = 75, status = 'suspect'
FROM people.people p WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_fresno'
AND (LOWER(p.occupation) LIKE '%wellness%' OR LOWER(p.occupation) LIKE '%health%')
AND (LOWER(p.occupation) LIKE '%business%' OR LOWER(p.occupation) LIKE '%owner%' OR LOWER(p.occupation) LIKE '%center%')
AND UPPER(p.state) = 'CA';"""

# Fitness/Athletic trainers - medium priority
sql3 = """UPDATE people.pipelines pl SET lead_score = 70, status = 'suspect'
FROM people.people p WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_fresno'
AND (LOWER(p.occupation) LIKE '%fitness%' OR LOWER(p.occupation) LIKE '%trainer%' OR LOWER(p.occupation) LIKE '%athletic%')
AND UPPER(p.state) = 'CA';"""

print("Tagging Fresno prospects...")
print(tag_leads(sql1))
print(tag_leads(sql2))  
print(tag_leads(sql3))

# Count prospects
count_sql = "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND status = 'suspect';"
result = subprocess.run(['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', count_sql], capture_output=True, text=True, timeout=15)
print(f"\nTotal prospects tagged: {result.stdout.strip()}")