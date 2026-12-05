#!/usr/bin/env python3
# Query helper for out-of-state contamination detection
import subprocess

def query_db(sql):
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return result.stdout.strip() if result.returncode == 0 else None

def get_out_of_state_breakdown():
    """Get contamination breakdown by state - handles column ambiguity fix."""
    sql = "SELECT p.state, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA') GROUP BY p.state ORDER BY COUNT(*) DESC"
    result = query_db(sql)
    if result:
        for line in result.split('\n'):
            if ',' in line:
                parts = line.split(',')
                print(f"{parts[0]}: {parts[1]}")
    return result

if __name__ == "__main__":
    get_out_of_state_breakdown()