"""Database utility for scraping platform — uses psycopg2 directly.
All scripts should import this instead of shelling out to psql.

Usage:
    import sys, os
    sys.path.insert(0, os.path.expanduser('~/scraping-platform/pipelines/utils'))
    from db import query, query_val, insert, get_stats

Note: For local (k11-alpha) scripts, use psql CLI.
      For remote scraping boxes, use this module.
"""
import psycopg2
import psycopg2.extras

# k11-alpha Tailscale IP — PostgreSQL server
DB_CONFIG = {
    'host': '100.118.53.47',
    'port': 5432,
    'dbname': 'ecosystem_central',
    'user': 'memory_writer',
    'password': 'Mem0ry_Wr1t3!2026',
}

_conn = None

def get_conn():
    global _conn
    if _conn is None or _conn.closed:
        _conn = psycopg2.connect(**DB_CONFIG)
        _conn.autocommit = True
    return _conn

def query(sql):
    """Execute SQL, return list of tuples."""
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(sql)
        try:
            return cur.fetchall()
        except psycopg2.ProgrammingError:
            return []

def query_one(sql):
    """Execute SQL, return first row or None."""
    rows = query(sql)
    return rows[0] if rows else None

def query_val(sql):
    """Execute SQL, return first column of first row."""
    row = query_one(sql)
    return row[0] if row else None

def insert(sql):
    """Execute INSERT/UPDATE, return rowcount."""
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(sql)
        return cur.rowcount

def check_connection():
    """Test DB connectivity."""
    try:
        val = query_val('SELECT 1')
        return val == 1
    except Exception as e:
        return False

def get_stats():
    """Get pipeline stats."""
    stats = {}
    stats['total_obits'] = query_val('SELECT COUNT(*) FROM lead_scraper.obituary_raw')
    stats['total_leads'] = query_val('SELECT COUNT(*) FROM lead_scraper.oliabo_leads')
    stats['guestbook_leads'] = query_val("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE source='legacy_guestbook'")
    stats['new_leads'] = query_val("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status='new'")
    stats['enriched'] = query_val("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status='enriched'")
    return stats
