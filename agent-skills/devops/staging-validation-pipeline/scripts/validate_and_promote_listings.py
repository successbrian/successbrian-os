#!/usr/bin/env python3
"""
Validation & Promotion Pipeline
Moves listings from marketplace_listings_staging → marketplace_listings
Applies validation rules, rejects unwanted items, logs everything.

Run via cron (e.g., every 15 min or hourly) to process staging queue.
"""

import psycopg2
import re
import logging
from datetime import datetime, timezone

# ── Config ──────────────────────────────────────────────────────────────
PG_DB = "ecosystem_central"
PG_USER = "postgres"
PG_HOST = "127.0.0.1"
PG_PORT = 5432

LOG = logging.getLogger("validate_promote")
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [validate] %(message)s",
    datefmt="%H:%M:%S",
)

# ── Validation Rules ────────────────────────────────────────────────────
# Each rule returns (should_reject: bool, reason: str)
VALIDATION_RULES = []

def rule_io_shield(title: str):
    """Block I/O shields at any price"""
    if 'io shield' in title.lower() or 'i/o shield' in title.lower():
        return True, "I/O Shield blocked"
    return False, ""

def rule_eps_cable(title: str):
    """Block EPS 12V power cables for Dell PowerEdge/Precision"""
    if 'eps 12v power cable' in title.lower() or 'riser to eps' in title.lower():
        return True, "EPS 12V Power Cable blocked"
    return False, ""

def rule_ram_under_16gb(title: str):
    """Block RAM under 16GB (including 2x4GB=8GB, 2x8GB=16GB threshold)"""
    ram_keywords = ['ram', 'memory', 'ddr', 'ddr3', 'ddr4']
    if any(kw in title.lower() for kw in ram_keywords):
        gb_match = re.search(r'(\d+(?:\.\d+)?)\s*gb', title.lower())
        if gb_match:
            gb_size = float(gb_match.group(1))
            if gb_size < 16:
                return True, f"RAM under 16GB ({gb_size}GB)"
    return False, ""

# Register rules
VALIDATION_RULES.append(("io_shield", rule_io_shield))
VALIDATION_RULES.append(("eps_cable", rule_eps_cable))
VALIDATION_RULES.append(("ram_under_16gb", rule_ram_under_16gb))


# ── Database Helpers ────────────────────────────────────────────────────
def get_conn():
    return psycopg2.connect(
        host=PG_HOST, port=PG_PORT, dbname=PG_DB, user=PG_USER
    )


def fetch_pending_staging(batch_size=500):
    """Get unprocessed staging items"""
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT staging_id, source, source_id, title, price, deal_tier, source_scraper
            FROM marketplace_listings_staging
            WHERE promotion_status = 'pending'
            ORDER BY received_at ASC
            LIMIT %s
        """, (batch_size,))
        rows = cur.fetchall()
    conn.close()
    return rows


def validate_listing(title: str):
    """Run all validation rules against a title"""
    for rule_name, rule_fn in VALIDATION_RULES:
        rejected, reason = rule_fn(title)
        if rejected:
            return True, rule_name, reason
    return False, None, ""


def promote_to_main(staging_item):
    """Move validated item from staging to main marketplace_listings"""
    staging_id, source, source_id, title, price, deal_tier, source_scraper = staging_item
    
    conn = get_conn()
    with conn.cursor() as cur:
        # Check if already exists in main table
        cur.execute("""
            SELECT id FROM marketplace_listings 
            WHERE source = %s AND source_id = %s
        """, (source, source_id))
        existing = cur.fetchone()
        
        if existing:
            # Update existing
            cur.execute("""
                UPDATE marketplace_listings SET
                    title = %s, price = %s, deal_tier = %s,
                    last_seen = NOW(), status = 'active'
                WHERE id = %s
            """, (title, price, deal_tier, existing[0]))
            LOG.info(f"Updated existing listing {existing[0]}: {title[:60]}")
        else:
            # Insert new
            cur.execute("""
                INSERT INTO marketplace_listings
                    (source, source_id, title, price, deal_tier, status, last_seen, created_at)
                VALUES (%s, %s, %s, %s, %s, 'active', NOW(), NOW())
            """, (source, source_id, title, price, deal_tier))
            LOG.info(f"Promoted new listing: {title[:60]}")
        
        # Update staging status
        cur.execute("""
            UPDATE marketplace_listings_staging SET
                promotion_status = 'promoted',
                processed_at = NOW()
            WHERE staging_id = %s
        """, (staging_id,))
        
    conn.commit()
    conn.close()
    return True


def reject_and_log(staging_item, rule_name, reason):
    """Log rejection and mark staging as rejected"""
    staging_id, source, source_id, title, price, deal_tier, source_scraper = staging_item
    
    conn = get_conn()
    with conn.cursor() as cur:
        # Log to rejection log
        cur.execute("""
            INSERT INTO listing_rejection_log
                (staging_id, source, source_id, title, price, deal_tier, rejection_rule, rejection_reason)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (staging_id, source, source_id, title, price, deal_tier, rule_name, reason))
        
        # Update staging status
        cur.execute("""
            UPDATE marketplace_listings_staging SET
                promotion_status = 'rejected',
                processed_at = NOW(),
                rejection_reason = %s
            WHERE staging_id = %s
        """, (reason, staging_id))
        
    conn.commit()
    conn.close()
    LOG.warning(f"REJECTED [{rule_name}]: {title[:60]} — {reason}")


def run_validation_pipeline(batch_size=500):
    """Main pipeline entry point"""
    LOG.info(f"Starting validation pipeline (batch={batch_size})")
    
    items = fetch_pending_staging(batch_size)
    if not items:
        LOG.info("No pending items in staging")
        return {"processed": 0, "promoted": 0, "rejected": 0}
    
    stats = {"processed": 0, "promoted": 0, "rejected": 0, "by_rule": {}}
    
    for item in items:
        stats["processed"] += 1
        staging_id, source, source_id, title, price, deal_tier, source_scraper = item
        
        # Run validation
        rejected, rule_name, reason = validate_listing(title)
        
        if rejected:
            stats["rejected"] += 1
            stats["by_rule"][rule_name] = stats["by_rule"].get(rule_name, 0) + 1
            reject_and_log(item, rule_name, reason)
        else:
            stats["promoted"] += 1
            promote_to_main(item)
    
    LOG.info(f"Pipeline complete: {stats['promoted']} promoted, {stats['rejected']} rejected")
    for rule, count in stats["by_rule"].items():
        LOG.info(f"  {rule}: {count} rejected")
    
    return stats


# ── Cron Entry Point ────────────────────────────────────────────────────
def main():
    """Entry point for cron execution"""
    try:
        stats = run_validation_pipeline(batch_size=500)
        LOG.info(f"Done: {stats}")
    except Exception as e:
        LOG.error(f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()