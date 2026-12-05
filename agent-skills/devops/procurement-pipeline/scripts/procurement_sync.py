#!/usr/bin/env python3
"""
procurement_sync.py — Sync inv_inventory needs → procurement_targets → scraper_targets
Run: daily via cron (0 6 * * *), or on-demand when new inventory is logged.
"""
import os, sys, json
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timezone

DB = "ecosystem_central"
DSN = f"dbname={DB} user=successbrian host=/var/run/postgresql"

def get_conn():
    return psycopg2.connect(DSN)

def sync_inventory_to_targets():
    """Pull all inv_inventory items with status='needed' into procurement_targets."""
    conn = get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        INSERT INTO procurement_targets (inventory_id, build_id, component_type, component_name, 
                                         quantity_needed, priority, status, search_terms, notes)
        SELECT 
            i.id, i.build_id,
            CASE 
                WHEN i.notes ILIKE '%ddr4%2666%' OR i.notes ILIKE '%32gb%ddr4%non-ecc%' THEN 'ram'
                WHEN i.notes ILIKE '%ddr4%ecc%udimm%' THEN 'ram'
                WHEN i.notes ILIKE '%ddr3%ecc%reg%' THEN 'ram'
                WHEN i.notes ILIKE '%chassis%' OR i.notes ILIKE '%4u%' OR i.notes ILIKE '%sc842%' THEN 'chassis'
                WHEN i.notes ILIKE '%psu%' OR i.notes ILIKE '%1200w%' THEN 'psu'
                WHEN i.notes ILIKE '%storage%drive%' OR i.notes ILIKE '%ssd%500gb%' OR i.notes ILIKE '%hdd%500gb%' THEN 'storage'
                ELSE 'other'
            END,
            CASE
                WHEN i.notes ILIKE '%32gb%ddr4%' OR i.notes ILIKE '%DDR4 RAM upgrade%' THEN '32GB DDR4-2666 non-ECC'
                WHEN i.notes ILIKE '%ECC UDIMM 16GB%' THEN '16GB DDR4 ECC UDIMM'
                WHEN i.notes ILIKE '%32GB DDR3%' THEN '32GB DDR3-1866 ECC REG (RDIMM)'
                WHEN i.notes ILIKE '%SC842TQ%' THEN 'Supermicro SC842TQ-665B'
                WHEN i.notes ILIKE '%4U rackmount%' THEN '4U Rackmount Case'
                WHEN i.notes ILIKE '%1200W%' THEN '1200W 80+ Gold PSU'
                WHEN i.notes ILIKE '%Storage drive%' OR i.notes ILIKE '%500GB%' THEN '500GB+ SSD or HDD'
                ELSE substring(i.notes, 1, 80)
            END,
            CASE WHEN i.notes ILIKE '%need 4%' THEN 4 WHEN i.notes ILIKE '%need 2%' THEN 2 ELSE 1 END,
            'critical', 'searching',
            CASE
                WHEN i.notes ILIKE '%ddr4%2666%' THEN '["32GB DDR4-2666", "ddr4 32gb 2666 non-ecc"]'::jsonb
                WHEN i.notes ILIKE '%ECC UDIMM%' THEN '["16GB DDR4 ECC UDIMM", "samsung m391a2k43bb1"]'::jsonb
                WHEN i.notes ILIKE '%DDR3 ECC REG%' THEN '["32GB DDR3 ECC REG", "32gb pc3-14900r"]'::jsonb
                WHEN i.notes ILIKE '%SC842%' THEN '["supermicro SC842TQ-665B", "sc842tq 665b"]'::jsonb
                WHEN i.notes ILIKE '%4U rackmount%' THEN '["4U rackmount case", "4u server chassis atx"]'::jsonb
                WHEN i.notes ILIKE '%1200W%' THEN '["1200W 80+ gold PSU", "1200w power supply"]'::jsonb
                WHEN i.notes ILIKE '%storage%' OR i.notes ILIKE '%500GB%' THEN '["500GB SSD", "512gb ssd sata"]'::jsonb
                ELSE '[]'::jsonb
            END,
            i.notes
        FROM inv_inventory i
        WHERE i.status = 'needed'
        AND NOT EXISTS (
            SELECT 1 FROM procurement_targets pt WHERE pt.inventory_id = i.id
        );
    """)
    added = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return added

def push_to_dealsdesk():
    """Generate a summary of active procurement targets for DealsDesk."""
    conn = get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT component_type, component_name, SUM(quantity_needed) as total, 
               search_terms, priority
        FROM procurement_targets 
        WHERE status = 'searching'
        GROUP BY component_type, component_name, search_terms, priority
        ORDER BY priority, component_type
    """)
    targets = cur.fetchall()
    cur.close()
    conn.close()
    return targets

def generate_scraper_targets():
    """Create scraper_targets rows for eBay from procurement_targets."""
    conn = get_conn()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO scraper_targets (procurement_id, platform, search_query, filters)
        SELECT pt.id, 'ebay', 
               (pt.search_terms->>0), 
               '{"condition":"used","sort":"price+shipping lowest"}'::jsonb
        FROM procurement_targets pt
        WHERE pt.status = 'searching'
        AND pt.search_terms IS NOT NULL
        AND NOT EXISTS (
            SELECT 1 FROM scraper_targets st WHERE st.procurement_id = pt.id
        );
    """)
    added = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return added

if __name__ == "__main__":
    new_targets = sync_inventory_to_targets()
    new_scrapers = generate_scraper_targets()
    summary = push_to_dealsdesk()
    
    print(f"Synced: {new_targets} new procurement targets, {new_scrapers} scraper targets")
    print(f"\nActive procurement needs ({datetime.now().strftime('%Y-%m-%d %H:%M')}):")
    for t in summary:
        print(f"  [{t['priority']}] {t['component_type']}: {t['total']}x {t['component_name']}")
