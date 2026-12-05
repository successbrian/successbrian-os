#!/usr/bin/env python3
"""
Infra Sourcing Engine — DealsDesk Pipeline
Takes infra_requirements.py specs, generates eBay search queries via SearXNG,
pushes candidates to marketplace_listings + grading_queue (scraped_via='infra_sourcing').
"""
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import psycopg2
import psycopg2.extras
from typing import List, Dict, Any
from infra_requirements import SPECS

# ── Config ──────────────────────────────────────────────────────────

SEARXNG_URL = "http://100.118.196.66:8888/search"
DB_CONFIG = {"host": "localhost", "user": "successbrian", "database": "ecosystem_central"}
RESULTS_PER_QUERY = 5
RATE_LIMIT_DELAY = 1.5  # seconds between SearXNG requests

# ── SearXNG Search ──────────────────────────────────────────────────

def search_searxng(query: str) -> List[Dict]:
    """Search SearXNG, return list of result dicts."""
    q = urllib.parse.quote(query)
    url = f"{SEARXNG_URL}?q={q}&format=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "DealsDesk-InfraSourcing/1.0"})
        resp = urllib.request.urlopen(req, timeout=15)
        data = json.loads(resp.read().decode())
        return data.get("results", [])
    except Exception as e:
        print(f"  SearXNG error for '{query}': {e}", file=sys.stderr)
        return []

# ── Result Normalization ─────────────────────────────────────────────

def extract_price(text: str) -> float:
    """Extract first plausible price from text."""
    import re
    for match in re.finditer(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text):
        val = float(match.group(1).replace(',', ''))
        if 1 <= val <= 10000:
            return val
    return None

def normalize_result(result: Dict, spec_name: str, query: str) -> Dict:
    """Normalize SearXNG result to marketplace_listings schema."""
    title = result.get("title", "")
    content = result.get("content", "")
    url = result.get("url", "")
    full_text = f"{title} {content}"

    price = extract_price(full_text)
    if not price:
        return None

    # Determine category/subcategory from spec
    spec = next(s for s in SPECS if s.name == spec_name)
    category_map = {
        "x79_dual_socket": ("compute", "motherboard"),
        "nvidia_gpu_inference": ("gpu", "nvidia"),
        "amd_gpu_inference": ("gpu", "amd"),
        "pg_primary": ("server", "database"),
        "pg_replica": ("server", "database"),
        "qdrant_node": ("compute", "sff"),
        "redis_node": ("compute", "sff"),
        "anythingllm_worker": ("compute", "sff"),
        "searxng_node": ("compute", "sff"),
        "comfyui_node": ("gpu", "workstation"),
        "scraper_worker": ("compute", "sff"),
        "monitor_node": ("compute", "sff"),
        "backup_node": ("storage", "server"),
        "gpu_cluster": ("gpu", "cluster"),
        "ai_node_995": ("compute", "sff"),
    }
    category, subcategory = category_map.get(spec_name, ("compute", "general"))

    # Extract location if present
    location = ""
    import re
    loc_match = re.search(r'\b([A-Z][a-z]+,\s*[A-Z]{2})\b', full_text)
    if loc_match:
        location = loc_match.group(1)

    return {
        "source": "ebay",
        "source_id": f"infra_{spec_name}_{hash(url) % 1000000:06d}",
        "title": title[:500],
        "price": price,
        "price_text": f"${price:.2f}",
        "condition": "Used",
        "location": location or "Unknown",
        "city": location.split(',')[0] if location else "",
        "category": category,
        "subcategory": subcategory,
        "url": url,
        "scraped_via": "infra_sourcing",
        "deal_flags": json.dumps({
            "spec": spec_name,
            "workload": spec.workload,
            "query": query,
            "raw_title": title,
            "raw_content": content[:500]
        }),
        "status": "active"
    }

# ── Database Operations ──────────────────────────────────────────────

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)

def upsert_listing(conn, listing: Dict) -> int:
    """Insert or update marketplace_listings, return listing_id."""
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO marketplace_listings
        (source, source_id, title, price, price_text, condition, location, city,
         category, subcategory, url, scraped_via, deal_flags, status)
        VALUES (%(source)s, %(source_id)s, %(title)s, %(price)s, %(price_text)s,
                %(condition)s, %(location)s, %(city)s, %(category)s, %(subcategory)s,
                %(url)s, %(scraped_via)s, %(deal_flags)s, %(status)s)
        ON CONFLICT (source, source_id) DO UPDATE SET
            title = EXCLUDED.title,
            price = EXCLUDED.price,
            price_text = EXCLUDED.price_text,
            deal_flags = EXCLUDED.deal_flags,
            last_seen = NOW()
        RETURNING id;
    """, listing)
    listing_id = cur.fetchone()[0]
    conn.commit()
    return listing_id

def enqueue_for_grading(conn, listing_id: int, priority: int = 5):
    """Add to grading_queue if not already there."""
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO grading_queue (listing_id, priority, status)
        VALUES (%s, %s, 'pending')
        ON CONFLICT (listing_id) DO UPDATE SET status = 'pending', priority = EXCLUDED.priority
        RETURNING id;
    """, (listing_id, priority))
    result = cur.fetchone()
    conn.commit()
    return result[0] if result else None

# ── Main Pipeline ────────────────────────────────────────────────────

def run_sourcing(dry_run: bool = False):
    conn = get_db_connection()
    total_candidates = 0
    total_enqueued = 0

    for spec in SPECS:
        if spec.remaining <= 0:
            continue

        print(f"\n{'='*60}")
        print(f"SPEC: {spec.name} — {spec.workload} ({spec.remaining} needed)")
        print(f"{'='*60}")

        for query in spec.search_queries:
            print(f"  Query: {query}")
            results = search_searxng(query)
            time.sleep(RATE_LIMIT_DELAY)

            for result in results[:RESULTS_PER_QUERY]:
                normalized = normalize_result(result, spec.name, query)
                if not normalized:
                    continue

                total_candidates += 1

                if dry_run:
                    print(f"    [DRY] ${normalized['price']:.2f} | {normalized['title'][:80]}")
                    continue

                try:
                    listing_id = upsert_listing(conn, normalized)
                    qid = enqueue_for_grading(conn, listing_id, priority=1)
                    total_enqueued += 1
                    if total_enqueued % 20 == 0:
                        print(f"    ... {total_enqueued} enqueued so far")
                except Exception as e:
                    print(f"    DB error: {e}")
                    conn.rollback()

    conn.close()
    print(f"\n{'='*60}")
    print(f"COMPLETE: {total_candidates} candidates, {total_enqueued} enqueued for grading")
    print(f"{'='*60}")

if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv
    run_sourcing(dry_run=dry_run)