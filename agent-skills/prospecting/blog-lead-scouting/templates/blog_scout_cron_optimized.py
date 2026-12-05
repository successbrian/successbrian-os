#!/usr/bin/env python3
"""
Cron-Optimized Blog Scout Template
Based on learnings from September 4, 2026 session

This template provides a reliable starting point for blog prospecting in cron environments
(no user present, execute_code subprocess blocking, rate limits, timeouts).
"""

import os
import shutil
import subprocess
import time
import requests
import psycopg2
import psycopg2.extras

# ===== CONFIGURATION =====
HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-cron-scout)', 'Accept': 'application/vnd.github.v3+json'}
HB = "https://api.github.com"
API_DELAY = 1.5  # Seconds between API requests
CLONE_TIMEOUT = 20  # Seconds for git clone
EXTRACT_TIMEOUT = 10  # Seconds for git log
MAX_REPOS_PER_RUN = 8  # Stay within GitHub rate limits
TARGET_PROSPECTS = 5  # Quality over quantity

# Rotating query sets - change based on time to avoid re-harvesting
QUERY_SETS = [
    ["topic:personal-blog", "topic:blog", "topic:personal-website"],
    ["blogging for beginners", "make money blogging", "how to start a blog"],
    ["personal finance blog", "food blog", "travel blog", "lifestyle blog"],
    ["tech blog", "coding blog", "dev blog", "programming blog"],
    ["mom blog", "dad blog", "parenting blog", "family blog"],
    ["photography blog", "food blogger", "travel blogger", "lifestyle blogger"],
]

# ===== HELPER FUNCTIONS =====

def get_current_query_set():
    """Rotate query sets based on minute of hour for freshness"""
    minute = int(time.strftime("%M"))
    set_index = (minute // 10) % len(QUERY_SETS)
    return QUERY_SETS[set_index]

def search_github(query, sort='updated', per_page=5):
    """Search GitHub API with rate limit handling"""
    url = f"{HB}/search/repositories?q={requests.utils.quote(query)}&sort={sort}&per_page={per_page}"
    
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code == 403:
                print(f"  RATE LIMITED, waiting 65s...", flush=True)
                time.sleep(65)
                continue
            if r.status_code == 200:
                data = r.json()
                return [(x['full_name'], (x.get('description') or '')[:50]) for x in data.get('items', [])]
            print(f"  Unexpected status {r.status_code} for '{query}'", flush=True)
            return []
        except Exception as e:
            print(f"  Search error for '{query}': {e}", flush=True)
            time.sleep(3)
    return []

def extract_authors(repo, depth=50):
    """Clone repo at depth and extract git author|email pairs"""
    slug = repo.replace("/", "__")
    path = f"/tmp/blog_scout_{slug}"
    
    # Clean up first
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)
        
    try:
        # Clone with timeout
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
        r = subprocess.run(
            ["git", "clone", "--quiet", f"--depth={depth}", 
             f"https://github.com/{repo}.git", path],
            capture_output=True, text=True, timeout=CLONE_TIMEOUT, env=env)
        if r.returncode != 0:
            print(f"    CLONE FAILED: {repo}", flush=True)
            return []
            
        # Extract authors
        r2 = subprocess.run(
            ["git", "-C", path, "log", "--format=%an|%ae"],
            capture_output=True, text=True, timeout=EXTRACT_TIMEOUT)
            
        lines = sorted(set(l for l in r2.stdout.splitlines() if l.strip() and "|" in l))
        authors = [tuple(l.split("|", 1)) for l in lines]
        print(f"    Found {len(authors)} authors", flush=True)
        return authors
    except subprocess.TimeoutExpired:
        print(f"    TIMEOUT: {repo}", flush=True)
        return []
    except Exception as e:
        print(f"    Extract error for {repo}: {e}", flush=True)
        return []
    finally:
        shutil.rmtree(path, ignore_errors=True)

def is_valid_candidate(name, email):
    """Validate that we have a real person with a reasonable email"""
    if not name or not email or "@" not in email:
        return False
        
    email_l = email.lower().strip()
    name_l = name.lower().strip()
    
    # Reject obvious bots and non-personal accounts
    bot_indicators = ['noreply', 'no-reply', 'bot@', 'github-actions', '@users.noreply.github.com',
                      'dependabot', 'renovate', 'swe-agent']
    if any(indicator in email_l for indicator in bot_indicators):
        return False
    if any(indicator in name_l for indicator in ['bot', 'dependabot', 'renovate', 'github-actions']):
        return False
        
    # Require at least first + last name
    parts = name.split()
    if len(parts) < 2:
        return False
        
    # Reject single-character parts and all-caps names
    if any(len(part) < 2 for part in parts):
        return False
    if name == name.upper() and any(c.isalpha() for c in name):
        return False
        
    # Reject if first name looks like a handle (lowercase first letter, ASCII)
    if parts[0][0].isalpha() and parts[0][0].islower() and parts[0].isascii():
        return False
        
    # Reject obvious fake names
    fake_indicators = ['test', 'example', 'demo', 'sample', 'foo', 'bar', 'temp', 'tmp']
    if any(indicator in name_l for indicator in fake_indicators):
        return False
        
    return True

def parse_name(name):
    """Parse full name into (first_name, last_name)"""
    parts = name.strip().split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def insert_prospect(conn, first, last, email, repo):
    """Insert a prospect into the database with race condition handling"""
    try:
        with conn.cursor() as cur:
            # Insert person
            cur.execute(
                "INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data, created_date) "
                "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s, NOW()) RETURNING id",
                (first, last, psycopg2.extras.Json({
                    'source_repo': repo,
                    'search_method': 'cron-optimized-blog-scout'
                }))
            )
            pid = cur.fetchone()[0]
            
            # Insert email
            cur.execute(
                "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING",
                (pid, email)
            )
            
            # Set as primary email
            cur.execute(
                "UPDATE people.people SET primary_email=%s WHERE id=%s",
                (email, pid)
            )
            
            conn.commit()
            print(f"  INSERTED: {first} {last} | {email} | {repo}", flush=True)
            return True
    except psycopg2.IntegrityError:
        # Handle race condition - someone else inserted same person
        conn.rollback()
        try:
            with conn.cursor() as cur:
                # Get existing ID
                cur.execute(
                    "SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' ORDER BY id DESC LIMIT 1",
                    (first, last)
                )
                row = cur.fetchone()
                if row:
                    pid = row[0]
                    # Insert email if not exists
                    cur.execute(
                        "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING",
                        (pid, email)
                    )
                    # Ensure it's primary
                    cur.execute(
                        "UPDATE people.people SET primary_email=%s WHERE id=%s",
                        (email, pid)
                    )
                    conn.commit()
                    print(f"  INSERTED (race recovery): {first} {last} | {email}", flush=True)
                    return True
                else:
                    print(f"  SKIP (truly duplicate): {first} {last} | {email}", flush=True)
                    return False
        except Exception as e2:
            conn.rollback()
            print(f"  ERROR in race recovery: {first} {last}: {e2}", flush=True)
            return False
    except Exception as e:
        conn.rollback()
        print(f"  ERROR inserting {first} {last}: {e}", flush=True)
        return False

# ===== MAIN EXECUTION =====

def main():
    print("=" * 60)
    print(f"Cron-Optimized Blog Scout — {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60, flush=True)
    
    # Connect to DB
    conn = psycopg2.connect(
        host="/var/run/postgresql",
        user="successbrian",
        dbname="people_unified"
    )
    conn.autocommit = False
    
    # Get existing blog-scout data for dedup
    with conn.cursor() as cur:
        cur.execute("SELECT lower(email) FROM people.emails WHERE source='blog-scout'")
        existing_emails = set(r[0] for r in cur.fetchall())
        cur.execute("SELECT lower(first_name), lower(last_name) FROM people.people WHERE source='blog-scout'")
        existing_names = set((r[0], r[1]) for r in cur.fetchall())
    print(f"DB dedup: {len(existing_emails)} emails, {len(existing_names)} names", flush=True)
    
    # Get current query set
    SEARCH_QUERIES = get_current_query_set()
    print(f"\nUsing query set: {', '.join(SEARCH_QUERIES)}", flush=True)
    
    # Search for repos
    print("\nSearching GitHub...", flush=True)
    all_repos = []
    seen = set()
    for q in SEARCH_QUERIES:
        repos = search_github(q, sort='updated', per_page=MAX_REPOS_PER_RUN // len(SEARCH_QUERIES) + 1)
        for fn, desc in repos:
            if fn not in seen:
                seen.add(fn)
                all_repos.append((fn, desc))
        time.sleep(API_DELAY)  # Respect rate limits
        
    print(f"Found {len(all_repos)} unique repos to check", flush=True)
    
    # Process repos and collect prospects
    prospects = []
    for repo, desc in all_repos:
        if len(prospects) >= TARGET_PROSPECTS * 3:  # Get extra for filtering
            break
            
        authors = extract_authors(repo, depth=50)
        for raw_name, raw_email in authors:
            name = raw_name.strip()
            email = raw_email.strip().lower()
            
            if not is_valid_candidate(name, email):
                continue
                
            if email in existing_emails:
                continue
                
            first, last = parse_name(name)
            if not first or not last:
                continue
                
            name_key = (first.lower(), last.lower())
            if name_key in existing_names:
                continue
                
            prospects.append({
                'first': first,
                'last': last,
                'email': email,
                'repo': repo
            })
            
            if len(prospects) >= TARGET_PROSPECTS:
                break
        if len(prospects) >= TARGET_PROSPECTS:
            break
    
    print(f"\nFound {len(prospects)} fresh prospects to insert", flush=True)
    
    # Insert prospects
    inserted = 0
    for p in prospects:
        if insert_prospect(conn, p['first'], p['last'], p['email'], p['repo']):
            inserted += 1
    
    # Cleanup
    conn.close()
    shutil.rmtree("/tmp/blog_scout_*", ignore_errors=True)
    
    print(f"\n=== SUMMARY: {inserted} prospects inserted ===", flush=True)
    
    # Save results for monitoring
    import json
    with open("/tmp/blog_scout_cron_results.json", "w") as f:
        json.dump({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "inserted": inserted,
            "prospects_evaluated": len(prospects),
            "query_set": SEARCH_QUERIES
        }, f)
    
    return inserted

if __name__ == '__main__':
    main()