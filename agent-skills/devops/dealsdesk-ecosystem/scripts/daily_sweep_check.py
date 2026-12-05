#!/usr/bin/env python3
"""Daily sweep health check — correct DB connection pattern for ecosystem_central."""
import psycopg2
from datetime import datetime

def main():
    print(f"=== DealsDesk Health Check @ {datetime.now().isoformat()} ===")
    
    try:
        # Local ecosystem_central uses peer authentication
        conn = psycopg2.connect(
            host='127.0.0.1',
            dbname='ecosystem_central',
            user='successbrian'
        )
        cur = conn.cursor()
        
        # Inventory check
        cur.execute("SELECT status, COUNT(*) FROM inv_inventory GROUP BY status;")
        inv = cur.fetchall()
        print(f"\nInventory:")
        for status, count in inv:
            print(f"  {status}: {count}")
        
        # Tier distribution
        cur.execute("""
            SELECT deal_tier, COUNT(*) 
            FROM marketplace_listings 
            GROUP BY deal_tier 
            ORDER BY COUNT DESC;
        """)
        tiers = cur.fetchall()
        print(f"\nTier Distribution:")
        for tier, count in tiers:
            tname = tier or 'Ungraded'
            print(f"  {tname}: {count}")
        
        # Grading status
        cur.execute("""
            SELECT 
                COUNT(*) FILTER (WHERE deal_tier IS NOT NULL) as graded,
                COUNT(*) FILTER (WHERE deal_tier IS NULL) as ungraded
            FROM marketplace_listings;
        """)
        row = cur.fetchone()
        print(f"\nTotal: {row[0] + row[1]} | Graded: {row[0]} | Ungraded: {row[1]}")
        
        cur.close()
        conn.close()
        print("\n✅ Health check complete")
        
    except Exception as e:
        print(f"❌ DB Error: {e}")

if __name__ == "__main__":
    main()