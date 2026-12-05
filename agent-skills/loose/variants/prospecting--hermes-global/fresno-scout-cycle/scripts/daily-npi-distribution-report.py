#!/usr/bin/env python3
"""Query daily NPI additions for Fresno metro wellness distribution.
Run after discovery cycles to report on new lead patterns.
""";
import subprocess
from datetime import datetime, timedelta

def query_db(sql):
    result = subprocess.run(
        ['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-F', ',', '-c', sql],
        capture_output=True, text=True, timeout=30
    )
    return result.stdout.strip() if result.returncode == 0 else None

def main():
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Daily NPI metro distribution by city
    city_dist_sql = """
    SELECT p.city, COUNT(*) as cnt 
    FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND p.created_date >= CURRENT_DATE - INTERVAL '1 day' 
    AND UPPER(p.state) = 'CA' 
    GROUP BY p.city 
    ORDER BY cnt DESC;
    """
    
    # Wellness distribution from today's additions
    wellness_dist_sql = """
    SELECT p.occupation, COUNT(*) as cnt 
    FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND p.created_date >= CURRENT_DATE - INTERVAL '1 day' 
    AND UPPER(p.state) = 'CA' 
    AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%health%' 
         OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%nutrition%' 
         OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%')
    AND p.occupation IS NOT NULL
    GROUP BY p.occupation 
    ORDER BY cnt DESC;
    """
    
    print(f"# Daily NPI Discovery Report - {today}")
    print(f"\n## City Distribution:")
    result = query_db(city_dist_sql)
    if result:
        for line in result.split('\n'):
            parts = line.split(',')
            if len(parts) == 2:
                print(f"  {parts[0]}: {parts[1]}")
    
    print(f"\n## Wellness Occupation Distribution (today's additions):")
    result = query_db(wellness_dist_sql)
    if result:
        for line in result.split('\n'):
            parts = line.split(',')
            if len(parts) == 2:
                print(f"  {parts[0]}: {parts[1]}")

if __name__ == "__main__":
    main()