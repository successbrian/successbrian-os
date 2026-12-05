#!/usr/bin/env python3
"""
Show HN Forex Scout — Fixed version with working regex patterns
Search Show HN via HN Algolia API for forex/trading projects,
extract GitHub repo URLs, apply standard forex-scout workflow,
insert to DB using user-requested pattern.
"""

import subprocess, json, re, os, sys, time, urllib.parse
from datetime import datetime, timezone

# Configuration
CLONE_DIR = f"/tmp/show_hn_forex_fixed_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
os.makedirs(CLONE_DIR, exist_ok=True)

# Show HN search terms (verified effective from Sep 2, 2026)
SHOW_HN_TERMS = [
    "Show HN forex",
    "Show HN fx", 
    "Show HN foreign exchange",
    "Show HN metatrader",
    "Show HN mt4",
    "Show HN mt5",
    "Show HN expert advisor",
    "Show HN scalping bot",
    "Show HN algo trading",
    "Show HN trading strategy"
]

def run_cmd(cmd, timeout=120, cwd=None):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           timeout=timeout, cwd=cwd)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)

def search_show_hn(term):
    """Search Show HN via HN Algolia API"""
    encoded = urllib.parse.quote(term, safe='')
    url = f"https://hn.algolia.com/api/v1/search?query={encoded}&hitsPerPage=20"
    success, output, _ = run_cmd(f"curl -s '{url}'", timeout=15)
    if not success:
        return []
    try:
        data = json.loads(output)
        hits = data.get('hits', [])
        # Filter for GitHub URLs only
        github_urls = []
        for hit in hits:
            url = hit.get('url', '')
            if 'github.com' in url and '/' in url.split('github.com/')[1]:
                github_urls.append(url)
        return github_urls
    except:
        return []

# Import validation functions from forex_scout_v4.py (known to work)
def is_junk_email(email):
    if any(ord(c) > 127 for c in email):
        return True  # non-ASCII chars
    JUNK_EMAIL_PATTERNS = [
        r'noreply@', r'support@', r'info@', r'admin@', r'contact@', r'sales@',
        r'webmaster@', r'hello@', r'team@', r'bot@', r'example@',
        r'develop@',  # role email (develop@lumtu.de slipped Aug 31 Run 8)
        r'dev@',  # role email (dev@phil.world slipped Sep 2 Run 1)
        r'office@',  # role email (office@dnilabs.com slipped Aug 31 Run 9)
        r'bots@',  # role email (bots@boppleton.com slipped Sep 1 Run 21)
        r'@.*\.local', r'@bot\.', r'@forge\.mql5\.io', r'@users\.noreply\.github\.com',
        r'@replit\.com', r'@anthropic\.com', r'@privaterelay\.appleid\.com',
        r'@cursor\.com', r'@github-actions', r'@sentry', r'@wixpress', r'@users\.noreply\.replit\.com',
        r'rambler\.ru', r'@passmail\.com', r'@trading\.local', r'@container',
        r'xaunjt', r'xaupzr', r'xauiij', r'xauyac', r'xauvwl',
        # Corporate/brand employee emails - not individual traders
        r'@tradingview\.com', r'@binance\.com', r'@alibaba\.com', r'@juliadocs\.github\.io',
        r'@seagate\.com', r'@iondv\.com', r'@eztechmedia\.com',  # corporate emails (Aug 31 Run 6)
        r'@fx168group\.com', r'@w3\.org', r'@starsgroup\.com', r'@amazon\.com', r'@comarch\.com',  # corporate (Aug 31 Run 8)
        r'@openfin\.co', r'@paradise-soft\.com\.tw', r'@gecko\.rent', r'@securekey\.com',  # corporate (Aug 31 Run 8)
        r'\[',  # bracketed/malformed emails from commit parsing
        r'^\d{5,}@qq\.com$', r'^[a-z]{1,2}@',
        r'notname', r'noname', r'example', r'test123', r'asdf', r'qwer', r'businessmail',
        r'gmai\.com', r'gmmail\.com', r'gamil\.com',  # typo domains only, NOT gmail.com
        r'^[a-z]+[0-9]{3,}',  # Alpha+numeric handle burners at local-part start
        r'^[a-z][0-9]',  # Interleaved handle emails (a1b2c3@)
        r'\.internal$',  # AWS/Cloud internal domains
        r'\.home$', r'\.lan$', r'\.local$', r'\.internal',
        r'@ibm\.com', r'@redhat\.com', r'@suse\.com', r'@intuit\.com', r'@arturia\.com',
        r'@armory\.com', r'@wavebridgelabs\.com', r'@hellocld\.com', r'@marsworks\.com',
        r'@greenfield-br\.com', r'@openet\.com', r'@dotcomintl\.com', r'@mentormate\.com',
        r'@dronecode\.org\.uk', r'@netbsd\.org', r'@freebsd\.org', r'@linux-m68k\.org',
        r'@mandriva\.org', r'@reinform\.de', r'@student\.codam\.nl',
        r'@intel\.com', r'@dish\.com', r'@spglobal\.com', r'@netsuite\.com', r'@miyatsu\.vn',
        r'@somotsoftvn\.com', r'@saic\.com', r'@ebi\.ac\.uk', r'@get-it\.us', r'@brokerchooser\.com',
        r'@agrometrics\.com', r'@tintash\.com', r'@gwave\.io', r'@puzzle\.ch', r'@eightfour\.de', r'@monsanto\.com',
        r'@[a-z0-9]+$',
        r'@alpaca\.markets', r'@mgm-tp\.com',
        r'@lunardigitalassets\.com', r'@uci\.edu',
        r'@blockheaders\.com', r'51fanli\.com', r'@pelotoncycle\.com', r'@sigma\.co\.id', r'@alibaba-inc\.com',
        r'@verve-inc\.jp',
        r'@angular\.io', r'@cloupack\.jp', r'\.markhome$',
    ]
    for pat in JUNK_EMAIL_PATTERNS:
        if re.search(pat, email, re.I):
            return True
    return False

def infer_name(author_name, email):
    local = email.split('@')[0]
    if re.match(r'^[a-z]+[0-9]{3,}', local, re.I):
        return None, None
    if re.search(r'[0-9]{3,}$', local):
        return None, None
    if '\\\\' in author_name:
        author_name = author_name.split('\\\\')[-1]
    import unicodedata
    author_name = re.sub(r'\([^)]*\)', '', author_name)
    author_name = unicodedata.normalize('NFKD', author_name).encode('ascii', 'ignore').decode()
    tokens = re.findall(r'[A-Za-z]+', author_name)
    tokens = [t for t in tokens if len(t) >= 2 and not t.isdigit()]
    if len(tokens) >= 2:
        if any(t[0].isupper() for t in tokens):
            first = tokens[0].title()
            last = tokens[-1].title()
            if (not re.search(r'\d', first) and not re.search(r'\d', last)):
                return first, last
    for sep in ['.', '_', '-']:
        if sep in local:
            parts = local.split(sep)
            clean_parts = []
            for p in parts:
                p_clean = re.sub(r'\d+$', '', p)
                if len(p_clean) >= 2:
                    clean_parts.append(p_clean)
            if len(clean_parts) >= 2:
                first = clean_parts[0].title()
                last = clean_parts[-1].title()
                if (not re.search(r'\d', first) and not re.search(r'\d', last)):
                    if re.match(r'^[A-Z][a-zA-Z]+$', first) and re.match(r'^[A-Z][a-zA-Z]+$', last):
                        return first, last
    return None, None

def get_user_real_name(username):
    url = f"https://api.github.com/users/{username}"
    success, output, _ = run_cmd(f"curl -s '{url}'", timeout=15)
    if not success:
        return None
    try:
        data = json.loads(output)
        name = data.get('name', '') or ''
        return name if name else None
    except:
        return None

def db_email_exists(email):
    check = f"SELECT 1 FROM people.emails WHERE lower(email) = lower('{email}') LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    return bool(s and o.strip())

def insert_prospect(first_name, last_name, email):
    """Insert using user-requested pattern"""
    if db_email_exists(email):
        return False
    check = f"SELECT id FROM people.people WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'forex-scout' LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    if s and o.strip():
        pid = o.strip()
        # Reuse existing person id
        eins = f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{email}', 'forex-scout') ON CONFLICT DO NOTHING;"
        run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -c \"{eins}\"")
        return False
    ins = f"INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES ('{first_name}', '{last_name}', 'forex-scout', ARRAY['forex'], 'new');"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{ins}\"")
    if s and o.strip():
        pid_cmd = f"SELECT id FROM people.people WHERE first_name='{first_name}' AND last_name='{last_name}' LIMIT 1;"
        s2, o2, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{pid_cmd}\"")
        if s2 and o2.strip():
            pid = o2.strip()
            eins = f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{email}', 'forex-scout') ON CONFLICT DO NOTHING;"
            run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -c \"{eins}\"")
            return True
    return False

def main():
    print(f"=== Show HN Forex Scout (Fixed) ===")
    print(f"Search terms: {len(SHOW_HN_TERMS)}")
    print(f"Clone dir: {CLONE_DIR}")
    
    all_github_urls = []
    seen_urls = set()
    
    # Step 1: Search Show HN
    for term in SHOW_HN_TERMS:
        print(f"\nSearching: {term}")
        urls = search_show_hn(term)
        print(f"  Found {len(urls)} GitHub URLs")
        time.sleep(1)  # Be gentle with Algolia API
        
        for url in urls:
            if url not in seen_urls:
                seen_urls.add(url)
                all_github_urls.append(url)
    
    print(f"\nTotal unique GitHub URLs: {len(all_github_urls)}")
    
    # Step 2: Process each repo with standard forex-scout workflow
    prospects = 0
    for i, repo_url in enumerate(all_github_urls, 1):
        # Extract owner/repo from URL
        match = re.search(r'github\.com/([^/]+)/([^/?]+)', repo_url)
        if not match:
            print(f"\n[{i}/{len(all_github_urls)}] Invalid URL: {repo_url}")
            continue
        
        owner, name = match.group(1), match.group(2)
        repo_dir = f"{CLONE_DIR}/{owner}_{name}"
        
        print(f"\n[{i}/{len(all_github_urls)}] {owner}/{name}")
        
        # Clone
        success, _, err = run_cmd(
            f"git clone --filter=blob:none --no-checkout '{repo_url}' '{repo_dir}'",
            timeout=120, cwd=CLONE_DIR
        )
        if not success:
            print(f"  Clone FAILED: {err[:80]}")
            continue
        
        # Extract authors/emails
        success, output, _ = run_cmd(
            "git log --all --format='%an|%ae' --no-merges",
            cwd=repo_dir, timeout=60
        )
        if not success:
            print(f"  Git log FAILED")
            continue
            
        pairs = []
        seen = set()
        for line in output.split('\n'):
            line = line.strip()
            if '|' not in line:
                continue
            an = line.rsplit('|', 1)[0].strip()
            ae = line.rsplit('|', 1)[1].strip().lower()
            key = f"{an}|{ae}"
            if key in seen:
                continue
            seen.add(key)
            if '@' in ae:
                pairs.append((an, ae))
        
        clean_pairs = [(an, ae) for an, ae in pairs if not is_junk_email(ae)]
        print(f"  Found {len(pairs)} pairs, {len(clean_pairs)} clean")
        
        emails_seen = set()
        for author_name, email in clean_pairs:
            if email in emails_seen:
                continue
            emails_seen.add(email)
            
            if db_email_exists(email):
                continue
                
            first, last = infer_name(author_name, email)
            if first and last:
                print(f"  -> {first} {last} via {email} (author: '{author_name}')")
                if insert_prospect(first, last, email):
                    prospects += 1
                continue
                
            # Try GitHub profile fallback
            if owner == author_name.lower() or owner.lower() in author_name.lower():
                real_name = get_user_real_name(owner)
                if real_name:
                    tokens = [t for t in re.findall(r'[A-Za-z]+', real_name) if len(t) >= 2]
                    if len(tokens) >= 2:
                        first = tokens[0].title()
                        last = tokens[-1].title()
                        if (not re.search(r'\d', first) and not re.search(r'\d', last)):
                            print(f"  -> {first} {last} via {email} (profile: '{real_name}')")
                            if insert_prospect(first, last, email):
                                prospects += 1
                            time.sleep(1)  # Rate limit for GitHub API
        
        if i % 5 == 0:
            print(f"  --- {i}/{len(all_github_urls)} done, {prospects} prospects ---")
    
    print(f"\n=== DONE: {prospects} new prospects ===")
    
    # Show recent inserts
    run_cmd("""psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
        SELECT p.id, p.first_name, p.last_name, e.email, p.created_date
        FROM people.people p JOIN people.emails e ON p.id = e.person_id
        WHERE p.source = 'forex-scout' ORDER BY p.id DESC LIMIT 10;
    """)
    
    return prospects

if __name__ == "__main__":
    sys.exit(main())