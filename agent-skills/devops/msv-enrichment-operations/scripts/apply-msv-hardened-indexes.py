#!/usr/bin/env python3
"""
MSV Hardened Scraper — Index Fixes for Performance Stall
Run this script to apply the recommended indexes for the Sep 2026 performance stall.
"""

import psycopg
import os

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "people_unified")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", None)

INDEXES = [
    {
        "name": "idx_tasks_msv_hardened_pending",
        "table": "people.tasks",
        "columns": "(id)",
        "where": "task_type = 'msv_lookup_hardened' AND status = 'pending'",
        "purpose": "Fix 120s FOR UPDATE SKIP LOCKED contention on task claiming"
    },
    {
        "name": "idx_people_no_email_candidate",
        "table": "people.people",
        "columns": "(id)",
        "where": "primary_email IS NULL",
        "purpose": "Fix 833s seq scan on candidate selection (alternative to using msv_queue)"
    }
]

def main():
    print("Connecting to database...")
    conn = psycopg.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
        user=DB_USER, password=DB_PASSWORD, autocommit=True
    )
    
    for idx in INDEXES:
        sql = f"""
        CREATE INDEX CONCURRENTLY IF NOT EXISTS {idx['name']}
        ON {idx['table']} {idx['columns']}
        WHERE {idx['where']};
        """
        print(f"\nCreating {idx['name']}...")
        print(f"  Purpose: {idx['purpose']}")
        print(f"  SQL: {sql.strip()}")
        
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
            print(f"  ✅ Created successfully")
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    print("\n\nVerification:")
    with conn.cursor() as cur:
        for idx in INDEXES:
            cur.execute("""
                SELECT indexname, indexdef 
                FROM pg_indexes 
                WHERE indexname = %s
            """, (idx['name'],))
            row = cur.fetchone()
            if row:
                print(f"  ✅ {row[0]} exists")
            else:
                print(f"  ❌ {idx['name']} NOT FOUND")
    
    conn.close()
    print("\nDone.")

if __name__ == "__main__":
    main()