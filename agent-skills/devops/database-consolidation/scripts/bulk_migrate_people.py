#!/usr/bin/env python3
"""
Bulk migrate people from snapshot tables to people.people.
Uses batched INSERT with NOT EXISTS for deduplication (works without unique constraints).
Usage: python3 bulk_migrate_people.py <source_table> [batch_size]
"""
import subprocess
import sys

BATCH_SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 5000

def migrate_table(source_table, batch_size=BATCH_SIZE):
    """Migrate from people.<source_table> to people.people using batched inserts."""
    
    # Get total count
    result = subprocess.run([
        'psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c',
        f"SELECT COUNT(*) FROM people.{source_table};"
    ], capture_output=True, text=True, timeout=30)
    
    total = int(result.stdout.strip()) if result.returncode == 0 else 0
    print(f"Total in {source_table}: {total}")
    
    offset = 0
    migrated = 0
    
    while offset < total:
        # Migrate in batches using NOT EXISTS (no unique constraint required)
        result = subprocess.run([
            'psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c',
            f"""
            INSERT INTO people.people (first_name, last_name, primary_email, city, state, source, status)
            SELECT 
                first_name,
                last_name,
                primary_email,
                city,
                state,
                'migrated_from_{source_table}' as source,
                'migrated' as status
            FROM people.{source_table}
            WHERE (first_name, last_name) NOT IN (
                SELECT first_name, last_name FROM people.people WHERE first_name IS NOT NULL
            )
            LIMIT {batch_size};
            """,
        ], capture_output=True, text=True, timeout=120)
        
        # Get count of migrated rows
        cnt = subprocess.run([
            'psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c',
            "SELECT COUNT(*) FROM people.people WHERE source = 'migrated_from_{source_table}';"
        ], capture_output=True, text=True, timeout=10)
        
        migrated = int(cnt.stdout.strip()) if cnt.returncode == 0 else 0
        offset += batch_size
        print(f"Progress: {min(offset, total)}/{total} - {migrated} migrated so far")
    
    print(f"\n✓ Migration complete: {migrated} records from {source_table}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 bulk_migrate_people.py <source_table> [batch_size]")
        sys.exit(1)
    
    migrate_table(sys.argv[1])