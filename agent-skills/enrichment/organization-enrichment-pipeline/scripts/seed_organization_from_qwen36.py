#!/usr/bin/env python3
"""
Seed organization searches from completed Qwen 3.6 task results.
Run this script periodically (e.g., every 20-30 minutes) to keep the enrichment pipeline fed.
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime, timedelta

def get_db_connection():
    return psycopg2.connect(
        host="/var/run/postgresql",
        dbname="people_unified",
        user="successbrian"
    )

def seed_organization_searches():
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Get distinct company names from recent Qwen 3.6 task results
            cur.execute("""
                SELECT DISTINCT
                    (result_data->>'company') AS company,
                    (result_data->>'city')    AS city,
                    (result_data->>'state')   AS state
                FROM people.tasks
                WHERE task_type = 'qwen3.6_task'
                  AND status = 'done'
                  AND completed_at > NOW() - INTERVAL '4 hours'
                  AND result_data IS NOT NULL
                  AND result_data->>'company' IS NOT NULL
                  AND TRIM(result_data->>'company') <> ''
                ORDER BY company
            """)
            
            companies = cur.fetchall()
            print(f"Found {len(companies)} unique companies from recent Qwen 3.6 results")
            
            # For each company, generate search variations and insert into searxng_search_queue
            inserted = 0
            for row in companies:
                company = row['company'].strip()
                if not company:
                    continue
                
                # Define search variations
                searches = [
                    # Basic search
                    f'"{company}"',
                    # LinkedIn
                    f'"{company}" site:linkedin.com',
                    # News
                    f'"{company}" news',
                    # Crunchbase
                    f'"{company}" crunchbase',
                    # About/Contact
                    f'"{company}" "about us"',
                    f'"{company}" contact'
                ]
                
                for search_term in searches:
                    # Insert into searxng_search_queue
                    cur.execute("""
                        INSERT INTO searxng_search_queue
                            (agent_id, query, search_type, priority, source_group, submitted_at, status)
                        VALUES
                            (%s, %s, 'organization', 5, 'qwen36_org_seed', NOW(), 'pending')
                        ON CONFLICT DO NOTHING
                    """, ('altair', search_term))
                    
                    if cur.rowcount > 0:
                        inserted += 1
            
            conn.commit()
            print(f"Inserted {inserted} new organization search seeds into searxng_search_queue")
            
    except Exception as e:
        print(f"Error seeding organization searches: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    seed_organization_searches()