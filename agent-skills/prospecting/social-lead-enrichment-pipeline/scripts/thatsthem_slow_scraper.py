#!/usr/bin/env python3
"""
thatsthem_slow_scraper.py — That's Them reverse lookup at 1 req/min.

Designed to run 24/7 as a background daemon. Queries people_unified DB for
phone-only tracey_biller leads (phone exists, no email found yet), runs
That's Them at exactly 1 request per minute to avoid HTTP 429 rate limiting.

Designed for BOTH Alpha and Zero deployment:
- Alpha: starts with 60-min initial delay
- Zero: starts immediately

Data pulled per request:
  - Email addresses (from JSON-LD Person.email)
  - Phone numbers (from JSON-LD Person.telephone)
  - Addresses (from JSON-LD Person.address)
  - Relatives (from JSON-LD Person.knows)
  - Also scrapes raw page text for emails not in JSON-LD

Usage:
  python3 thatsthem_slow_scraper.py                    # Alpha mode (60min delay)
  python3 thatsthem_slow_scraper.py --immediate         # Zero mode (no delay)
  python3 thatsthem_slow_scraper.py --dry-run           # Test run, no changes
  python3 thatsthem_slow_scraper.py --once              # Single cycle, no loop
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime, timezone

# ── Config ─────────────────────────────────────────────────────────────────
DB_NAME = "people_unified"
DB_USER = "successbrian"
DB_HOST = "/var/run/postgresql"
THATSTHEM_DELAY = 60  # seconds between requests
INITIAL_DELAY_ALPHA = 3600  # 60 min delay for Alpha

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

# ── Stats tracking ─────────────────────────────────────────────────────────
stats = {
    "started": datetime.now().isoformat(),
    "requests": 0,
    "emails_found": 0,
    "phones_found": 0,
    "addresses_found": 0,
    "relatives_found": 0,
    "rate_limited": 0,
    "not_found": 0,
    "errors": 0,
}

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

def sql(query, fetch=True):
    """Run SQL query via psql over Unix socket."""
    cmd = ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME, "-t", "--csv", "-c", query]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if r.returncode != 0 or not fetch or not r.stdout.strip():
            return []
        rows = []
        for line in r.stdout.strip().split("\n"):
            if line.strip():
                parts = []
                current = ""
                in_quotes = False
                for ch in line:
                    if ch == '"':
                        in_quotes = not in_quotes
                    elif ch == ',' and not in_quotes:
                        parts.append(current.strip().strip('"'))
                        current = ""
                    else:
                        current += ch
                parts.append(current.strip().strip('"'))
                rows.append(parts)
        return rows
    except:
        return []

def sql_exec(query):
    cmd = ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME, "-c", query]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return True
    except:
        return False

def get_next_lead():
    """Get one phone-only lead that hasn't been reverse-looked-up yet."""
    rows = sql(f"""
        SELECT p.id, p.first_name, p.last_name, p.city, p.state,
               (SELECT ph.phone FROM people.phones ph WHERE ph.person_id = p.id LIMIT 1) as phone
        FROM people.people p
        WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
          AND p.primary_email IS NULL
          AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
          AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
          AND (p.extra_data IS NULL 
               OR NOT (p.extra_data::text LIKE '%reverse_lookup%' 
                       AND p.extra_data::text LIKE '%"email_found": true%')
               OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
          AND p.msv_date IS NULL
        ORDER BY p.id
        LIMIT 1
    """)
    if rows:
        return rows[0]
    return None

def search_thatsthem(first_name, last_name, city):
    """Hit That's Them for a name. Returns dict with found data."""
    name_key = f"{first_name.lower()}-{last_name.lower()}"
    url = f"https://thatsthem.com/name/{urllib.parse.quote(name_key)}"
    
    result = {
        "email": None,
        "phones": [],
        "address": None,
        "relatives": [],
        "status": "ok"
    }
    
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=30) as resp:
            html = resp.read().decode('utf-8', errors='replace')
        
        # Check for rate limit
        if resp.status == 429 or 'too many requests' in html.lower() or 'rate limit' in html.lower():
            result["status"] = "rate_limited"
            return result
        
        # Check for no results page
        if "no results" in html.lower() or "we couldn't find" in html.lower():
            result["status"] = "not_found"
            return result
        
        # ── Parse JSON-LD ──
        for match in re.finditer(
            r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
            html, re.DOTALL
        ):
            try:
                data = json.loads(match.group(1))
                if isinstance(data, dict) and data.get("@type") == "Person":
                    # Email
                    emails = data.get("email", [])
                    if isinstance(emails, list) and emails:
                        result["email"] = emails[0]
                    elif isinstance(emails, str) and emails:
                        result["email"] = emails
                    
                    # Telephone
                    tel = data.get("telephone", "")
                    if tel:
                        result["phones"].append(tel)
                    
                    # Address
                    addr = data.get("address", {})
                    if isinstance(addr, dict):
                        street = addr.get("streetAddress", "")
                        city_a = addr.get("addressLocality", "")
                        state_a = addr.get("addressRegion", "")
                        if street:
                            result["address"] = f"{street}, {city_a}, {state_a}"
                    
                    # Relatives / knows
                    knows = data.get("knows", [])
                    if isinstance(knows, list):
                        for person in knows:
                            if isinstance(person, dict):
                                name = person.get("name", "")
                                if name:
                                    result["relatives"].append(name)
            except:
                pass
        
        # ── Fallback: scrape emails from raw HTML ──
        if not result["email"]:
            emails_in_page = re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', html)
            real_emails = [e for e in emails_in_page if not any(
                x in e.lower() for x in ['example.com', 'domain.com']
            )]
            # Filter for name proximity
            for e in real_emails[:5]:
                ctx = html[max(0, html.lower().find(e) - 300):html.lower().find(e) + 100]
                if first_name.lower() in ctx and last_name.lower() in ctx:
                    result["email"] = e
                    break
        
        # ── Fallback: scrape phone from FAQ ──
        if not result["phones"]:
            phones_found = re.findall(r'phone number is ([^.<\"]+)', html)
            if phones_found:
                result["phones"] = [p.strip() for p in phones_found[:3]]
        
        # ── Fallback: scrape relatives ──
        if not result["relatives"]:
            rels = re.findall(r'also known as ([^.<]+)', html)
            if rels:
                result["relatives"] = [r.strip() for r in rels[:5]]
        
    except urllib.error.HTTPError as e:
        if e.code == 429:
            result["status"] = "rate_limited"
        elif e.code == 404:
            result["status"] = "not_found"
        else:
            result["status"] = f"http_{e.code}"
    except Exception as e:
        result["status"] = f"error: {str(e)[:50]}"
    
    return result

def store_result(person_id, result, fn, ln):
    """Store That's Them results in the DB."""
    updates = []
    
    if result.get("email"):
        email = result["email"].strip().strip("'").strip('"')
        updates.append(f"primary_email = '{email.replace(chr(39), chr(39)*2)}'")
        sql_exec(f"""
            INSERT INTO people.emails (person_id, email, source, verified)
            VALUES ({person_id}, '{email.replace(chr(39), chr(39)*2)}', 'thatsthem_slow', false)
            ON CONFLICT DO NOTHING
        """)
    
    rt_data = {
        "thatsthem_scraped": datetime.now().isoformat(),
        "email_found": bool(result.get("email")),
        "phones_found": len(result.get("phones", [])),
        "address_found": bool(result.get("address")),
        "relatives_found": len(result.get("relatives", [])),
        "status": result.get("status", "ok")
    }
    rt_json = json.dumps(rt_data).replace("'", "''")
    updates.append(f"extra_data = COALESCE(extra_data, '{{}}'::jsonb) || '{rt_json}'::jsonb")
    
    if updates:
        sql_exec(f"UPDATE people.people SET {', '.join(updates)} WHERE id = {person_id}")
    
    # Store relatives in personal_connections
    for relative in result.get("relatives", [])[:5]:
        rel_escaped = relative.replace("'", "''")
        sql_exec(f"""
            INSERT INTO people.personal_connections (person_id, connected_name, connected_person_id, source)
            VALUES ({person_id}, '{rel_escaped}', NULL, 'thatsthem_slow')
            ON CONFLICT DO NOTHING
        """)

def run_cycle(dry_run=False):
    """Run one scrape cycle: get a lead, hit That's Them, store result."""
    lead = get_next_lead()
    if not lead:
        log("No pending leads found. Sleeping 60s...")
        time.sleep(60)
        return False
    
    person_id, fn, ln, city, state, phone = lead[0], lead[1], lead[2], (lead[3] or ""), (lead[4] or ""), (lead[5] or "")
    log(f"Checking: {fn} {ln} ({city}, {state}) [phone: {phone}]")
    
    if dry_run:
        log(f"  [DRY RUN] Would search That's Them for {fn} {ln}")
        return True
    
    result = search_thatsthem(fn, ln, city)
    stats["requests"] += 1
    
    if result["status"] == "rate_limited":
        stats["rate_limited"] += 1
        log(f"  ⛔ RATE LIMITED! Waiting 1 hour before retry.")
        store_result(person_id, result, fn, ln)
        return "rate_limited"
    
    if result["status"] == "not_found":
        stats["not_found"] += 1
        log(f"  → no results on That's Them")
        store_result(person_id, result, fn, ln)
        return True
    
    if result.get("email"):
        stats["emails_found"] += 1
        log(f"  ✅ EMAIL FOUND: {result['email']}")
    if result.get("phones"):
        stats["phones_found"] += len(result["phones"])
        log(f"  📞 Phones: {', '.join(result['phones'])}")
    if result.get("address"):
        stats["addresses_found"] += 1
        log(f"  📍 Address: {result['address']}")
    if result.get("relatives"):
        stats["relatives_found"] += len(result["relatives"])
        log(f"  👥 Relatives: {', '.join(result['relatives'][:3])}")
    
    store_result(person_id, result, fn, ln)
    return True

def print_stats():
    """Print current stats."""
    elapsed = time.time() - stats.get("_start_time", time.time())
    hours = elapsed / 3600
    print(f"\n{'='*50}")
    print(f"  SCRAPER STATISTICS")
    print(f"{'='*50}")
    print(f"  Runtime:       {hours:.1f} hours")
    print(f"  Requests:      {stats['requests']}")
    print(f"  Rate:          {stats['requests']/hours:.1f}/hr" if hours > 0 else "  Rate:         N/A")
    print(f"  Emails found:  {stats['emails_found']}")
    print(f"  Phones found:  {stats['phones_found']}")
    print(f"  Addresses:     {stats['addresses_found']}")
    print(f"  Relatives:     {stats['relatives_found']}")
    print(f"  Rate limited:  {stats['rate_limited']}")
    print(f"  No results:    {stats['not_found']}")
    print(f"  Errors:        {stats['errors']}")
    print(f"{'='*50}\n")

def main():
    parser = argparse.ArgumentParser(description="That's Them slow scraper (1 req/min)")
    parser.add_argument("--immediate", action="store_true",
                        help="Skip initial delay (for Zero deployment)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Dry run — show what would be checked")
    parser.add_argument("--once", action="store_true",
                        help="Single cycle, then exit")
    parser.add_argument("--delay", type=int, default=THATSTHEM_DELAY,
                        help=f"Seconds between requests (default: {THATSTHEM_DELAY})")
    args = parser.parse_args()
    
    stats["_start_time"] = time.time()
    
    # Initial delay (Alpha: 60 min, Zero: immediate)
    if not args.immediate and not args.dry_run and not args.once:
        delay_minutes = INITIAL_DELAY_ALPHA // 60
        log(f"Alpha mode — waiting {delay_minutes} minutes before starting...")
        log(f"(This avoids conflict with any other That's Them instances)")
        time.sleep(INITIAL_DELAY_ALPHA)
    else:
        log(f"{'Zero' if args.immediate else 'Test'} mode — starting immediately")
    
    log(f"That's Them slow scraper starting (1 req every {args.delay}s)")
    log(f"Sources: tracey_biller:hawaii, tracey_biller:hot_list, tracey_biller:nutrition_networkers")
    log(f"Total phone-only leads across all sources: checking...")
    
    # Count pending
    count = sql(f"""
        SELECT COUNT(*) FROM people.people p
        WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
          AND p.primary_email IS NULL
          AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
          AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
          AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
    """)
    pending = int(count[0][0]) if count else 0
    log(f"Pending leads: {pending}")
    log(f"Estimated time at 1/min: {pending} minutes ({pending/60:.1f} hours)")
    
    if args.dry_run:
        run_cycle(dry_run=True)
        return
    
    if args.once:
        run_cycle()
        print_stats()
        return
    
    # Main loop — 24/7
    log("Entering 24/7 loop...")
    consecutive_rate_limits = 0
    
    while True:
        try:
            result = run_cycle()
            
            if result == "rate_limited":
                consecutive_rate_limits += 1
                # Rate limited — wait 1 hour
                log(f"Rate limited (x{consecutive_rate_limits}). Waiting 60 min...")
                time.sleep(3600)
                continue
            else:
                consecutive_rate_limits = 0
            
            # Normal delay between requests
            time.sleep(args.delay)
            
            # Print stats every 100 requests
            if stats["requests"] > 0 and stats["requests"] % 100 == 0:
                print_stats()
                
        except KeyboardInterrupt:
            log("\nShutting down...")
            print_stats()
            break
        except Exception as e:
            stats["errors"] += 1
            log(f"ERROR in main loop: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
