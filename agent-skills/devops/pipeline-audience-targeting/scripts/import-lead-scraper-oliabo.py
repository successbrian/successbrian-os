#!/usr/bin/env python3
"""
Import lead_scraper.oliabo_leads into blog_manager.trafficstreemz_target_audience

Usage:
    python import-lead-scraper-oliabo.py [--batch-size 5000] [--limit 100000]

Features:
- Batched import (configurable batch size)
- Phone normalization to E.164
- Deduplication by phone
- Scoring for TrafficStreemz
- Progress logging
"""

import os
import sys
import psycopg2
import phonenumbers
import logging
from datetime import datetime
from psycopg2.extras import RealDictCursor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database connection
DB_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'database': 'people_unified',
    'port': 5432
}

TARGET_DB_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'database': 'ecosystem_central',
    'port': 5432
}

BATCH_SIZE = 5000
LIMIT = None

def parse_args():
    import argparse
    parser = argparse.ArgumentParser(description='Import Oliabo leads to TrafficStreemz audience')
    parser.add_argument('--batch-size', type=int, default=BATCH_SIZE, help='Batch size for import')
    parser.add_argument('--limit', type=int, default=None, help='Limit total rows (for testing)')
    parser.add_argument('--dry-run', action='store_true', help='Log but do not insert')
    return parser.parse_args()

def normalize_phone(phone: str) -> str:
    """Convert phone to E.164 format (+1XXXXXXXXXX)"""
    if not phone:
        return None
    try:
        parsed = phonenumbers.parse(phone, "US")
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except:
        pass
    return None

def calculate_scores(row: dict) -> dict:
    """Calculate TrafficStreemz interest scores"""
    scores = {
        'oliabo': 100,  # They're in Oliabo leads
        'gotbackup': 30,
        'systems': 40,
        'crypto': 20,
        'mlm': 80,
    }
    
    # Phone bonus
    if row.get('phone'):
        for k in scores:
            scores[k] += 5
    
    # Email bonus
    if row.get('email'):
        for k in scores:
            scores[k] += 5
    
    # Cap at 100
    for k in scores:
        scores[k] = min(scores[k], 100)
    
    return scores

def calculate_composite(scores: dict) -> int:
    weights = {
        'oliabo': 1.0,
        'gotbackup': 0.8,
        'systems': 0.7,
        'crypto': 0.6,
        'mlm': 0.9
    }
    total = sum(min(scores[k], 100) * weights[k] for k in weights)
    max_possible = sum(100 * w for w in weights.values())
    return int((total / max_possible) * 100)

def import_batch(source_cur, target_cur, batch: list, dry_run: bool = False) -> int:
    """Insert a batch of leads"""
    inserted = 0
    
    for row in batch:
        phone = normalize_phone(row['phone'])
        if not phone:
            continue  # Skip if no valid phone
        
        scores = calculate_scores(row)
        composite = calculate_composite(scores)
        
        # Check if already exists (by phone)
        target_cur.execute(
            "SELECT 1 FROM blog_manager.trafficstreemz_target_audience WHERE phone = %s",
            (phone,)
        )
        if target_cur.fetchone():
            continue  # Skip duplicate
        
        # Insert
        sql = """
            INSERT INTO blog_manager.trafficstreemz_target_audience (
                source_table, source_id, full_name, phone, email,
                city, state, pipeline, pipeline_status,
                interest_oliabo, interest_gotbackup, interest_systems_leads,
                interest_crypto_forex, interest_mlm_network, interest_ai,
                composite_score, status, imported_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
        """
        
        values = (
            'lead_scraper.oliabo_leads',
            str(row['id']),
            row['full_name'] or '',
            phone,
            row['email'] or '',
            row['city'] or '',
            row['state'] or '',
            'oliabo_scraped',
            row['status'] or 'new',
            scores['oliabo'],
            scores['gotbackup'],
            scores['systems'],
            scores['crypto'],
            scores['mlm'],
            0,  # interest_ai
            composite,
            'new',
            datetime.utcnow()
        )
        
        if not dry_run:
            target_cur.execute(sql, values)
            inserted += 1
        
        if inserted % 100 == 0:
            logger.info(f"Inserted {inserted} in current batch...")
    
    return inserted

def main():
    args = parse_args()
    
    global BATCH_SIZE, LIMIT
    BATCH_SIZE = args.batch_size
    LIMIT = args.limit
    
    logger.info(f"Starting import: batch_size={BATCH_SIZE}, limit={LIMIT}, dry_run={args.dry_run}")
    
    # Connect to source DB
    source_conn = psycopg2.connect(**DB_CONFIG)
    source_cur = source_conn.cursor(cursor_factory=RealDictCursor)
    
    # Connect to target DB
    target_conn = psycopg2.connect(**TARGET_DB_CONFIG)
    target_cur = target_conn.cursor()
    target_conn.autocommit = False
    
    try:
        # Check source table
        source_cur.execute("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE phone IS NOT NULL")
        total = source_cur.fetchone()['count']
        logger.info(f"Source leads with phone: {total}")
        
        if LIMIT:
            total = min(total, LIMIT)
            logger.info(f"Limited to: {total}")
        
        # Fetch and process in batches
        offset = 0
        total_inserted = 0
        
        while offset < total:
            limit = min(BATCH_SIZE, total - offset)
            
            source_cur.execute(
                "SELECT id, full_name, email, phone, city, state, status, discovered_at, source "
                "FROM lead_scraper.oliabo_leads "
                "WHERE phone IS NOT NULL "
                "ORDER BY id LIMIT %s OFFSET %s",
                (limit, offset)
            )
            
            batch = source_cur.fetchall()
            if not batch:
                break
            
            batch_inserted = import_batch(source_cur, target_cur, batch, args.dry_run)
            total_inserted += batch_inserted
            
            if not args.dry_run:
                target_conn.commit()
            
            offset += limit
            logger.info(f"Progress: {offset}/{total} processed, {total_inserted} inserted")
            
            if LIMIT and offset >= LIMIT:
                break
        
        logger.info(f"Import complete. Total inserted: {total_inserted}")
        
    except Exception as e:
        logger.error(f"Import failed: {e}")
        target_conn.rollback()
        raise
    finally:
        source_cur.close()
        source_conn.close()
        target_cur.close()
        target_conn.close()

if __name__ == '__main__':
    main()