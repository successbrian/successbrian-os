#!/usr/bin/env python3
"""
Forex Scout - End-to-end implementation of forex trading prospecting via GitHub
Implements the methodology from the forex-scout skill with description pre-filtering.
Updated with Aug 28 fixes for alpha-numeric handle emails and improved name validation.
"""

import subprocess
import json
import re
import os
import sys
import time
from datetime import datetime, timedelta
import urllib.parse

def run_cmd(cmd, cwd=None, timeout=30):
    """Run a command and return (success, stdout, stderr)"""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd
        )
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)

def check_rate_limit():
    """Check GitHub API rate limit"""
    success, output, _ = run_cmd("curl -s 'https://api.github.com/rate_limit'")
    if success:
        try:
            data = json.loads(output)
            search = data.get('resources', {}).get('search', {})
            core = data.get('resources', {}).get('core', {})
            print(f"Rate limit - Search: {search.get('remaining', 0)}/{search.get('limit', 0)}")
            print(f"Rate limit - Core: {core.get('remaining', 0)}/{core.get('limit', 0)}")
            return search.get('remaining', 0) > 0
        except:
            pass
    return True

def search_github_repos(query):
    """Search GitHub repositories and return items"""
    encoded_query = urllib.parse.quote(query, safe='')
    url = f"https://api.github.com/search/repositories?q={encoded_query}&sort=created&per_page=100"
    success, output, _ = run_cmd(f"curl -s '{url}'")
    if not success:
        print(f"  Search failed for query: {query}")
        return []
    try:
        data = json.loads(output)
        return data.get('items', [])
    except json.JSONDecodeError as e:
        print(f"  JSON decode error: {e}")
        print(f"  Output preview: {output[:200]}")
        return []

# Forex terms to search (from skill)
FOREX_TERMS = [
    'forex', 'mt5', 'xauusd', 'mql5', 'metatrader', 'smc', 'xau', 'gold', 'scalper',
    'trading-bot', 'forex-trading', 'price-action', 'lot-size', 'lot-calculator',
    'forex-analysis', 'gold-trading', 'gold-ea', 'forex-signal', 'expert-advisor',
    'mt4', 'mql4', 'prop-firm', 'prop-challenge', 'carry-trade', 'usdjpy', 'gbpusd',
    'eurusd', 'scalping'
]

# Keep regex (forex hints) - from skill
KEEP_REGEX = re.compile(
    r'forex|fx|mt4|mt5|mql4|mql5|metatrader|xauusd|xau|gold-ea|gold-trading|gold-scalper|'
    r'gold-bot|eurusd|gbpusd|usdjpy|scalper|scalping|expert-advisor|cTrader|prop-firm|'
    r'smart-money|order-block|ichimoku|elliott-wave|pips|carry-trade|hedging-fx',
    re.I
)

# Reject regex (strong negative) - from skill
REJECT_REGEX = re.compile(
    r'board-game|chess|monopoly|jira|safe-chain|security|vulnerability|antigravity|'
    r'smart-home|portfolio|stock|equity|crypto|bitcoin|ethereum|polymarket|web-scraping|'
    r'svelte|react|nextjs|fastapi|django|firebase|supabase|kubernetes|terraform|docker|aws|gcp|'
    r'ml-pipeline|data-pipeline|obituary|genealogy|excel|csv|tabular|nlp|llm|fine-tun|'
    r'face-recog|object-detect|classifier|regression|cluster|microservice',
    re.I
)

# Junk email patterns to skip
# Aug 28 fix: Added [a-z]+[0-9]{3,} to catch alpha-numeric handle burners
# Aug 28 v2 fix: Added no[-_]?reply to catch no-reply and no_reply variants
# Aug 28 v2 fix: Added @netlify.com and @howest.be institutional domains
JUNK_EMAIL_PATTERNS = [
    r'noreply@', r'no[-_]?reply@', r'support@', r'info@', r'admin@', r'contact@', r'sales@',
    r'webmaster@', r'hello@', r'team@', r'dev@', r'bot@', r'example@',
    r'@.*\.local', r'@bot\.', r'@forge\.mql5\.io', r'@users\.noreply\.github\.com',
    r'@replit\.com', r'@anthropic\.com', r'@privaterelay\.appleid\.com',
    r'@cursor\.com', r'@github-actions', r'@sentry', r'@wixpress',
    r'rambler\.ru', r'@passmail\.com', r'@trading\.local', r'@container',
    r'xaunjt', r'xaupzr', r'xauiij', r'xauyac', r'xauvwl',  # Chinese spam farms
    r'^\d{5,}@qq\.com$',  # QQ number burners
    r'^[a-z]{1,2}@',  # Short local-part emails
    r'notname', r'noname', r'example', r'test123', r'asdf', r'qwer',  # Burner local-part
    r'gmai\.com', r'gmmail\.com',  # Typos
    r'[a-z]+[0-9]{3,}@',  # Alpha+numeric handle burners (Aug 28 fix: anaskhan4732@)
    r'[a-z]+[0-9]{2,}@',  # Tightened: also catch 2+ digit handle burners (Aug 28 v2: minhtu.bk14)
    r'@netlify\.com',  # Netlify no-reply
    r'howest\.be',  # Institutional/student
    r'@devrev\.ai',  # Corporate/AI company
    r'@vertus\.ai',  # Corporate/AI company
    r'@langate\.com',  # Corporate
    r'@marsgc\.net',  # Corporate
]

def is_forex_repo(name, description):
    """Check if repo is forex-related using regex filters"""
    text = f"{name} {description}".lower()
    if REJECT_REGEX.search(text):
        return False
    return bool(KEEP_REGEX.search(text))

def extract_emails_from_git(repo_path):
    """Extract unique author emails from git log"""
    success, output, _ = run_cmd(
        "git log --all --format='%ae' --no-merges", cwd=repo_path, timeout=60
    )
    if not success:
        return set()
    emails = set()
    for line in output.split('\n'):
        email = line.strip().lower()
        if email and '@' in email:
            skip = any(re.search(p, email, re.I) for p in JUNK_EMAIL_PATTERNS)
            if not skip:
                emails.add(email)
    return emails

def infer_name_from_email(email):
    """Infer first and last name from email local-part"""
    local_part = email.split('@')[0]
    
    # Aug 28 fix: reject alpha+numeric handle emails (e.g., anaskhan4732@)
    if re.search(r'[a-z]+[0-9]{3,}@', email, re.I):
        return None, None
    
    # Aug 28 v2 fix: also reject emails with 2+ trailing digits (e.g., minhtu.bk14@)
    if re.search(r'[a-z]+[0-9]{2,}@', email, re.I):
        return None, None
    
    # Reject if local-part ends with 2+ digits
    if re.search(r'[0-9]{2,}$', local_part):
        return None, None
    
    # Common words that are NOT real names (handle-like, common English words, etc.)
    COMMON_WORDS = {
        'in', 'it', 'is', 'is', 'the', 'a', 'an', 'of', 'for', 'and', 'or',
        'to', 'at', 'on', 'in', 'by', 'up', 'us', 'no', 'so', 'do',
        'us', 'uk', 'ca', 'io', 'ai', 'ml', 'dev', 'tech', 'code',
        'bot', 'app', 'web', 'net', 'com', 'org', 'edu', 'gov',
        'info', 'tech', 'media', 'digital', 'online', 'services',
        'trading', 'trade', 'fx', 'forex', 'crypto', 'stock', 'bot',
        'algo', 'ai', 'ml', 'data', 'quant', 'trade'
    }
    
    # Try common separators
    for sep in ['.', '_', '-']:
        if sep in local_part:
            parts = [p for p in local_part.split(sep) if len(p) >= 2]
            if len(parts) >= 2:
                first, last = parts[0].title(), parts[-1].title()
                # Aug 28 v2 fix: reject names where any part contains digits
                if re.search(r'[0-9]', first) or re.search(r'[0-9]', last):
                    return None, None
                # Aug 29 v2 fix: reject names where last name is a common word
                # (e.g., "Digitima In", "Nguyendoanphong It")
                if last.lower() in COMMON_WORDS:
                    return None, None
                # Aug 29 v2 fix: reject if first name is a common word (handle-like)
                if first.lower() in COMMON_WORDS:
                    return None, None
                return first, last
    
    # Fallback: try to split alphanumeric boundaries
    # Extract sequences of letters
    letter_parts = re.findall(r'[a-zA-Z]+', local_part)
    letter_parts = [p for p in letter_parts if len(p) >= 2]
    if len(letter_parts) >= 2:
        first, last = letter_parts[0].title(), letter_parts[-1].title()
        # Aug 28 v2 fix: reject names where any part contains digits
        if re.search(r'[0-9]', first) or re.search(r'[0-9]', last):
            return None, None
        # Aug 29 v2 fix: reject names where any part is a common word
        if first.lower() in COMMON_WORDS or last.lower() in COMMON_WORDS:
            return None, None
        return first, last
    
    return None, None

def insert_person(first_name, last_name, email):
    """Insert person and email into database"""
    person_id_sql = f"SELECT id FROM people.people WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'forex-scout' LIMIT 1;"
    
    success, output, _ = run_cmd(
        f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{person_id_sql}\""
    )
    
    if success and output.strip():
        person_id = output.strip().split('\n')[0]
        print(f"  Person exists: {first_name} {last_name} (ID: {person_id})")
    else:
        insert_person_sql = f"INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email) VALUES ('{first_name}', '{last_name}', 'forex-scout', ARRAY['forex','trader'], 'new', '{email}') RETURNING id;"
        
        success, output, _ = run_cmd(
            f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{insert_person_sql}\""
        )
        
        if success and output.strip():
            person_id = output.strip().split('\n')[0]
            print(f"  INSERTED person: {first_name} {last_name} (ID: {person_id})  email={email}")
        else:
            print(f"  FAILED to insert person: {first_name} {last_name}")
            print(f"  PSQL output: '{output}'")
            return False
    
    # Insert email with all required fields
    insert_email_sql = f"INSERT INTO people.emails (person_id, email, source, email_type, holehe_status, validation_status, cadence_state) VALUES ({person_id}, '{email}', 'forex-scout', 'personal', 'invalid', 'pending', 'cold_42d') ON CONFLICT DO NOTHING;"
    
    success, output, _ = run_cmd(
        f"psql -h /var/run/postgresql -U successbrian -d people_unified -c \"{insert_email_sql}\""
    )
    
    if success:
        if "INSERT 0 1" in output:
            print(f"  INSERTED email: {email}")
            return True
        else:
            print(f"  Email already exists: {email}")
            return True  # Still consider it successful since the email is in the DB
    else:
        print(f"  FAILED to insert email: {email}")
        print(f"  PSQL output: '{output}'")
        return False

def main():
    print("=== Forex Scout Started ===")
    print(f"Time: {datetime.utcnow().isoformat()}Z")
    
    # Create directories
    os.makedirs("/tmp/forex_scout_results", exist_ok=True)
    os.makedirs("/tmp/forex_scout_clones", exist_ok=True)
    
    # Check rate limit
    if not check_rate_limit():
        print("WARNING: GitHub API rate limit may be exhausted")
    
    # Define search windows
    today = datetime.utcnow()
    yesterday = today - timedelta(days=1)
    today_str = yesterday.strftime('%Y-%m-%d')  # created:>YESTERDAY
    
    # Monthly range: previous month
    if today.month == 1:
        month_start = datetime(today.year - 1, 12, 1)
        month_end = datetime(today.year - 1, 12, 31)
    else:
        month_start = datetime(today.year, today.month - 1, 1)
        if month_start.month == 12:
            month_end = datetime(month_start.year, 12, 31)
        else:
            month_end = datetime(month_start.year, month_start.month + 1, 1) - timedelta(days=1)
    
    month_start_str = month_start.strftime('%Y-%m-%d')
    month_end_str = month_end.strftime('%Y-%m-%d')
    
    print(f"Search windows:")
    print(f"  Today: created:>{today_str}")
    print(f"  Monthly: created:{month_start_str}..{month_end_str}")
    
    all_repos = []
    seen_repos = set()
    
    # Search each term in both windows
    for term in FOREX_TERMS:
        print(f"\nSearching term: {term}")
        
        # Today window
        query_today = f"{term} created:>{today_str}"
        print(f"  Today query: {query_today}")
        items_today = search_github_repos(query_today)
        print(f"    Found {len(items_today)} repos")
        time.sleep(7)  # Rate limit: 10/min for unauthenticated search
        
        # Monthly window
        query_monthly = f"{term} created:{month_start_str}..{month_end_str}"
        print(f"  Monthly query: {query_monthly}")
        items_monthly = search_github_repos(query_monthly)
        print(f"    Found {len(items_monthly)} repos")
        time.sleep(7)  # Rate limit: 10/min for unauthenticated search
        
        # Process today results
        for item in items_today:
            repo_key = f"{item['owner']['login']}/{item['name']}"
            if repo_key not in seen_repos:
                seen_repos.add(repo_key)
                all_repos.append(item)
        
        # Process monthly results
        for item in items_monthly:
            repo_key = f"{item['owner']['login']}/{item['name']}"
            if repo_key not in seen_repos:
                seen_repos.add(repo_key)
                all_repos.append(item)
    
    print(f"\nTotal unique repos found: {len(all_repos)}")
    
    if len(all_repos) == 0:
        print("ERROR: No repos found. Checking network/API...")
        return 0
    
    # Filter by description (from search results - no extra API call needed)
    print("\nApplying description pre-filter...")
    forex_repos = []
    for i, repo in enumerate(all_repos):
        if i % 20 == 0:
            print(f"  Processed {i}/{len(all_repos)} repos...")
        
        name = repo['name']
        description = repo.get('description') or ''
        
        if is_forex_repo(name, description):
            repo['description'] = description
            forex_repos.append(repo)
            if len(forex_repos) <= 5:
                print(f"  KEEP: {repo['owner']['login']}/{name} - {description[:50]}...")
    
    print(f"\nForex repos after description filter: {len(forex_repos)}")
    
    if len(forex_repos) == 0:
        print("ERROR: No forex repos after filtering. Check regex patterns.")
        print("First 3 repos from search:")
        for repo in all_repos[:3]:
            print(f"  - {repo['owner']['login']}/{repo['name']}")
        return 0
    
    # Limit clones to avoid excessive processing
    repos_to_process = forex_repos[:120]
    print(f"Processing {len(repos_to_process)} repos (limited to 120)")
    
    # Process each repo: clone, extract emails, insert
    prospects_found = 0
    for i, repo in enumerate(repos_to_process, 1):
        owner = repo['owner']['login']
        name = repo['name']
        description = repo.get('description', '')
        clone_url = repo['clone_url']
        
        print(f"\n[{i}/{len(repos_to_process)}] Processing {owner}/{name}")
        print(f"  Description: {description[:100]}...")
        
        # Clone repo with --filter=blob:none for fast clone (commits + trees only)
        repo_dir = f"/tmp/forex_scout_clones/{owner}_{name}"
        if os.path.exists(repo_dir):
            print(f"  Directory exists, removing...")
            run_cmd(f"rm -rf '{repo_dir}'")
        
        success, output, error = run_cmd(f"git clone --filter=blob:none '{clone_url}' '{repo_dir}'", timeout=120)
        if not success:
            print(f"  FAILED to clone: {error}")
            run_cmd(f"rm -rf '{repo_dir}'")
            continue
        
        # Extract emails
        emails = extract_emails_from_git(repo_dir)
        print(f"  Found {len(emails)} unique emails")
        
        # Process each email
        for email in emails:
            first_name, last_name = infer_name_from_email(email)
            if first_name and last_name:
                print(f"  Processing email: {email} -> {first_name} {last_name}")
                if insert_person(first_name, last_name, email):
                    prospects_found += 1
            else:
                print(f"  Skipping email (could not infer name): {email}")
        
        # Clean up clone directory
        run_cmd(f"rm -rf '{repo_dir}'")
        
        # Show progress every 10 repos
        if i % 10 == 0:
            print(f"  Progress: {i}/{len(repos_to_process)} repos processed, {prospects_found} prospects found")
    
    print(f"\n=== Forex Scout Completed ===")
    print(f"Prospects found/inserted: {prospects_found}")
    
    # Show recent inserts
    print("\nRecent forex-scout prospects:")
    run_cmd("""
    psql -h /var/run/postgresql -U successbrian -d people_unified -c "
    SELECT p.id, p.first_name, p.last_name, e.email, p.created_date
    FROM people.people p
    JOIN people.emails e ON p.id = e.person_id
    WHERE p.source = 'forex-scout'
    ORDER BY p.id DESC LIMIT 15;
    " 2>/dev/null || echo 'Query failed'
    """)
    
    return prospects_found

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
