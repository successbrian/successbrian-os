#!/usr/bin/env python3
"""Forex Scout V3 - Updated Aug 29 run. Adds GITHUB_TOKEN support,
   'mr' to SKIP_FIRST_NAMES, replaces dead 'usdjpy' term with 'eurusd',
   and advances WINDOWS past JAN-2025 (mined for 14 net-new).

   Diff from V2:
   - gh_auth() helper adds -H 'Authorization: token $GITHUB_TOKEN' to all curl calls
   - 'mr' added to SKIP_FIRST_NAMES (title-as-name false positive: "Mr.Durgut")
   - 'usdjpy' → 'eurusd' in FOREX_TERMS (usdjpy yielded 0 repos across 2 windows)
   - WINDOWS advanced: JAN-2025 marked as mined, next untapped DEC-2024
   - JAN-2025 no longer listed as "next untapped" in WINDOWS comment
"""

import subprocess, json, re, os, sys, time, urllib.parse
from datetime import datetime, timedelta, timezone

SEARCH_SLEEP = 7  # seconds between search API calls (10/min unauth, 30/min w/ token)
CLONE_TIMEOUT = 120
CLONE_DIR = f"/tmp/forex_scout_v3_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"

def gh_auth():
    """Return GitHub auth header fragment for curl, or empty string."""
    token = os.environ.get('GITHUB_TOKEN', '')
    return f"-H 'Authorization: token {token}'" if token else ''

# Top 14 most productive terms (from skill source priority)
FOREX_TERMS = [
    'forex', 'mt5', 'xauusd', 'mql5', 'metatrader', 'scalper', 'xau',
    'forex-trading', 'trading-bot', 'expert-advisor', 'price-action',
    'gold-trading', 'prop-firm', 'eurusd',  # eurusd replaces dead 'usdjpy' (0 repos Aug 29)
]

# 2025 monthly windows (proven productive by Tier history Tiers 85-97)
# NOTE: JUL/MAY/JUN/APR-2025 exhausted by Aug 29 runs.
# MAR/FEB-2025 exhausted by Aug 29 evening run.
# JAN-2025 mined Aug 29 (14 net-new). DEC-2024 mined Aug 30 (8 net-new).
# Next untapped: SEP/OCT/NOV-2024 all mined Aug 30 (55 net-new after cleanup).
# DEC-2024/JAN-2025/TODAY mined by Aug 30. Advance to AUG/JUL-2024.
WINDOWS = [
    ("2024-07-01..2024-07-31", "JUL-2024"),
    ("2024-08-01..2024-08-31", "AUG-2024"),
    (">2026-08-30", "TODAY"),
]

KEEP_REGEX = re.compile(
    r'forex|fx|mt4|mt5|mql4|mql5|metatrader|xauusd|xau|gold-ea|gold-trading|gold-scalper|'
    r'gold-bot|eurusd|gbpusd|usdjpy|scalper|scalping|expert-advisor|cTrader|prop-firm|'
    r'smart-money|order-block|ichimoku|elliott-wave|pips|carry-trade|hedging-fx', re.I
)
REJECT_REGEX = re.compile(
    r'board-game|chess|monopoly|jira|safe-chain|security|vulnerability|antigravity|'
    r'smart-home|portfolio|stock|equity|crypto|bitcoin|ethereum|polymarket|web-scraping|'
    r'svelte|react|nextjs|fastapi|django|firebase|supabase|kubernetes|terraform|docker|aws|gcp|'
    r'ml-pipeline|data-pipeline|obituary|genealogy|excel|csv|tabular|nlp|llm|fine-tun|'
    r'face-recog|object-detect|classifier|regression|cluster|microservice', re.I
)

JUNK_EMAIL_PATTERNS = [
    r'noreply@', r'support@', r'info@', r'admin@', r'contact@', r'sales@',
    r'webmaster@', r'hello@', r'team@', r'dev@', r'bot@', r'example@',
    r'@.*\.local', r'@bot\.', r'@forge\.mql5\.io', r'@users\.noreply\.github\.com',
    r'@replit\.com', r'@anthropic\.com', r'@privaterelay\.appleid\.com',
    r'@cursor\.com', r'@github-actions', r'@sentry', r'@wixpress', r'@users\.noreply\.replit\.com',
    r'rambler\.ru', r'@passmail\.com', r'@trading\.local', r'@container',
    r'xaunjt', r'xaupzr', r'xauiij', r'xauyac', r'xauvwl',
    r'^\d{5,}@qq\.com$', r'^[a-z]{1,2}@',
    r'notname', r'noname', r'example', r'test123', r'asdf', r'qwer',
    r'gmai\.com', r'gmmail\.com',  # typo domains only, NOT gmail.com
    r'^[a-z]+[0-9]{3,}',  # Alpha+numeric handle burners at local-part start
    r'^[a-z][0-9]',  # Interleaved handle emails (a1b2c3@) — added Aug 30
    r'\\.internal$',  # AWS/Cloud internal domains (ec2-user@ip-...compute.internal) — added Aug 30
    r'root@localhost',  # localhost junk — added Aug 30
    r'\\.com\\.com$',  # Double-domain typo (gmail.com.com) — added Aug 30
    # --- Post-cleanup filters (session 2026-08-29) ---
    r'vps\.', r'^ubuntu@',  # cloud/VPS default account emails (ubuntu@vps-*.ovh.ca)
    r'^[0-9]',  # local parts starting with digits (96pedroelias96)
    r'^[a-z]{10,}[0-9]{2,3}@',  # long no-separator handle + 2-digit suffix (muhammadzainrajput82)
]

SKIP_FIRST_NAMES = {'no', 'reply', 'cyber', 'email', 'fgcompany', 'digitima',
                    'wiseman228', 'nguyendoanphong', 'soham', 'robert', 'avend',
                    'devnova', 'new', 'samemon', 'ze', 'management',
                    'loopingfx', 'nutchatgpt', 'jousample', 'mr'}  # handle-like; 'mr' = title-as-name false positive (Aug 29)
SKIP_LAST_NAMES = {'pf', 'anda', 'developer', 'in', 'reply', 'it',
                   'satan2', 'savadi27', 'tidball1', '2006', 'id', 'nigeria',
                   'fx', 'ps', 'boss', 'uclan', 'maars', 'gif', 'example'}  # 'gif' = handle file-format suffix, not a real surname

# Full-name slang/brand pairs to reject (name looks real but is a known pseudonym)
SLANG_FULL_NAMES = {('ben', 'dover')}  # British slang; not a real trader identity

os.makedirs(CLONE_DIR, exist_ok=True)

def run_cmd(cmd, timeout=30, cwd=None):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           timeout=timeout, cwd=cwd)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)

def search_github(term, window_spec):
    """Search GitHub API. Returns list of repo items (with description from search response)."""
    encoded = urllib.parse.quote(f"{term} created:{window_spec}", safe='')
    url = f"https://api.github.com/search/repositories?q={encoded}&per_page=100"
    auth = gh_auth()
    success, output, _ = run_cmd(f"curl -s {auth} '{url}'")
    if not success:
        return []
    try:
        data = json.loads(output)
        if 'message' in data and 'rate' in str(data.get('message','')).lower():
            print(f"    RATE LIMITED")
            return []
        return data.get('items', [])
    except:
        return []

def is_forex_repo(name, description):
    text = f"{name} {description or ''}".lower()
    if REJECT_REGEX.search(text):
        return False
    return bool(KEEP_REGEX.search(text))

def extract_authors_and_emails(repo_path):
    """Extract (author_name, email) pairs from full git history."""
    success, output, _ = run_cmd(
        "git log --all --format='%an|%ae' --no-merges",
        cwd=repo_path, timeout=60
    )
    if not success:
        return []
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
    return pairs

def is_junk_email(email):
    for pat in JUNK_EMAIL_PATTERNS:
        if re.search(pat, email, re.I):
            return True
    return False

def infer_name(author_name, email):
    """Name inference priority: git author name > email local-part.
    Returns (first, last) or (None, None)."""
    local = email.split('@')[0]

    # Skip alpha-numeric handle burners
    if re.match(r'^[a-z]+[0-9]{3,}', local, re.I):
        return None, None
    if re.search(r'[0-9]{3,}$', local):
        return None, None

    # 1. Git author name — must look like a real name (2+ alpha tokens, not all-lowercase)
    tokens = re.findall(r'[A-Za-z]+', author_name)
    tokens = [t for t in tokens if len(t) >= 2 and not t.isdigit()]
    if len(tokens) >= 2:
        if any(t[0].isupper() for t in tokens):
            first = tokens[0].title()
            last = tokens[-1].title()
            if (not re.search(r'\d', first) and not re.search(r'\d', last)
                and first.lower() not in SKIP_FIRST_NAMES
                and last.lower() not in SKIP_LAST_NAMES
                and (first.lower(), last.lower()) not in SLANG_FULL_NAMES):
                return first, last

    # 1b. Git author name is a single lowercase handle token (e.g., "loopingfx", "nutchatgpt").
    # Do NOT bail here — fall through to email-based inference (step 2). If the email local-part
    # has a separator (e.g. mark.spivey@...), we can still extract a valid name. Only
    # if email-based inference also fails do we return None.
    # (Removed: if ' ' not in author_name and author_name == author_name.lower() and len(author_name) >= 6: return None, None)

    # 2. Email local-part with separators
    for sep in ['.', '_', '-']:
        if sep in local:
            parts = [p for p in local.split(sep) if len(p) >= 2]
            if len(parts) >= 2:
                first = parts[0]
                last = parts[-1]
                if not re.search(r'\d{3,}', first) and not re.search(r'\d{3,}', last):
                    f = first.title()
                    l = last.title()
                    if re.match(r'^[A-Z][a-zA-Z]+$', f) and re.match(r'^[A-Z][a-zA-Z]+$', l):
                        if f.lower() not in SKIP_FIRST_NAMES and l.lower() not in SKIP_LAST_NAMES:
                            return f, l

    # 3. No-separator local part: try to split at digit boundary
    m = re.match(r'^([a-zA-Z]+)([0-9]+)$', local)
    if m:
        word = m.group(1)
        name_parts = re.findall(r'[A-Z]?[a-z]+', word)
        name_parts = [p for p in name_parts if len(p) >= 2]
        if len(name_parts) >= 2:
            first = name_parts[0].title()
            last = name_parts[-1].title()
            if first.lower() not in SKIP_FIRST_NAMES and last.lower() not in SKIP_LAST_NAMES:
                if re.match(r'^[A-Z][a-zA-Z]+$', first) and re.match(r'^[A-Z][a-zA-Z]+$', last):
                    return first, last

    return None, None

def get_user_real_name(username):
    """Fetch GitHub user profile name. Costs 1 core API call."""
    url = f"https://api.github.com/users/{username}"
    auth = gh_auth()
    success, output, _ = run_cmd(f"curl -s {auth} '{url}'", timeout=15)
    if not success:
        return None
    try:
        data = json.loads(output)
        name = data.get('name', '') or ''
        return name if name else None
    except:
        return None

def insert_prospect(first_name, last_name, email):
    """Insert person + email into DB. Returns True if new prospect inserted."""
    check = f"SELECT 1 FROM people.emails WHERE lower(email) = lower('{email}') LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    if s and o.strip():
        return False

    check = f"SELECT id FROM people.people WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'forex-scout' LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    pid = o.strip().split('\n')[0] if s and o.strip() else None

    if pid is None:
        ins = f"""INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, created_date)
        VALUES ('{first_name}', '{last_name}', 'forex-scout', ARRAY['forex','trader'], 'new', '{email}', NOW())
        RETURNING id;"""
        s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{ins}\"")
        if s and o.strip():
            pid = o.strip().split('\n')[0]
            print(f"    INSERTED: {first_name} {last_name} (ID: {pid}) email={email}")
        else:
            print(f"    FAILED: {first_name} {last_name}")
            return False
    else:
        print(f"    EXISTS: {first_name} {last_name} (ID: {pid})")

    if pid:
        eins = f"""INSERT INTO people.emails (person_id, email, source, email_type, holehe_status, validation_status, cadence_state)
        VALUES ({pid}, '{email}', 'forex-scout', 'personal', 'invalid', 'pending', 'cold_42d')
        ON CONFLICT DO NOTHING;"""
        s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -c \"{eins}\"")
        return True
    return False

def main():
    print("=== Forex Scout V3 (2025 Windows + GITHUB_TOKEN) ===")
    print(f"Time: {datetime.now(timezone.utc).isoformat()}Z")
    print(f"Windows: {[w[1] for w in WINDOWS]}")
    print(f"Terms: {len(FOREX_TERMS)}")
    if os.environ.get('GITHUB_TOKEN'):
        print("GITHUB_TOKEN: ✓ set (5000/hr core limit)")
    else:
        print("GITHUB_TOKEN: ✗ not set (60/hr unauthenticated — profile fallbacks limited)")

    all_repos = []
    seen_keys = set()

    for window_spec, window_label in WINDOWS:
        print(f"\n--- Window: {window_label} ({window_spec}) ---")
        for term in FOREX_TERMS:
            items = search_github(term, window_spec)
            print(f"  {term}: {len(items)} repos")
            time.sleep(SEARCH_SLEEP)
            for item in items:
                key = f"{item['owner']['login']}/{item['name']}"
                if key not in seen_keys:
                    seen_keys.add(key)
                    desc = item.get('description') or ''
                    if is_forex_repo(item['name'], desc):
                        all_repos.append(item)

    print(f"\nTotal forex repos after pre-filter: {len(all_repos)}")
    if not all_repos:
        print("No repos found. Aborting.")
        return 0

    # When unauthenticated, limit repos processed to avoid exhausting GitHub API budget
    # for profile lookups (see references/session-2026-08-30-cron.md)
    max_repos = 180 if not os.environ.get('GITHUB_TOKEN') else 200
    repos = all_repos[:max_repos]
    print(f"Processing {len(repos)} repos (max: {max_repos})")
    prospects = 0
    api_budget = 52 if not os.environ.get('GITHUB_TOKEN') else 5000

    for i, repo in enumerate(repos, 1):
        owner = repo['owner']['login']
        name = repo['name']
        repo_dir = f"{CLONE_DIR}/{owner}_{name}"
        print(f"\n[{i}/{len(repos)}] {owner}/{name}")

        # rm -rf removed for cron mode (security scanner blocks it); timestamped CLONE_DIR ensures fresh start
        success, _, err = run_cmd(
            f"git clone --filter=blob:none --no-checkout '{repo['clone_url']}' '{repo_dir}'",
            timeout=CLONE_TIMEOUT, cwd=CLONE_DIR
        )
        if not success:
            print(f"  Clone FAILED: {err[:80]}")
            continue

        pairs = extract_authors_and_emails(repo_dir)
        clean_pairs = [(an, ae) for an, ae in pairs if not is_junk_email(ae)]
        print(f"  Found {len(pairs)} pairs, {len(clean_pairs)} clean")

        emails_seen = set()
        for author_name, email in clean_pairs:
            if email in emails_seen:
                continue
            emails_seen.add(email)

            check = f"SELECT 1 FROM people.emails WHERE lower(email) = lower('{email}') LIMIT 1;"
            s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
            if s and o.strip():
                continue

            first, last = infer_name(author_name, email)

            if first and last:
                print(f"  -> {first} {last} via {email} (author: '{author_name}')")
                if insert_prospect(first, last, email):
                    prospects += 1
            elif api_budget > 0:
                real_name = get_user_real_name(owner)
                api_budget -= 1
                if real_name:
                    tokens = [t for t in re.findall(r'[A-Za-z]+', real_name) if len(t) >= 2]
                    if len(tokens) >= 2:
                        first = tokens[0].title()
                        last = tokens[-1].title()
                        if not re.search(r'\d', first) and not re.search(r'\d', last):
                            if first.lower() not in SKIP_FIRST_NAMES and last.lower() not in SKIP_LAST_NAMES:
                                print(f"  -> {first} {last} via {email} (profile: '{real_name}')")
                                if insert_prospect(first, last, email):
                                    prospects += 1
                                continue
                print(f"  SKIP: {email} (author: '{author_name}', profile: '{real_name}')")
            else:
                print(f"  SKIP: {email} (no API budget)")

        if i % 20 == 0:
            print(f"  --- {i}/{len(repos)} done, {prospects} prospects, {api_budget} API left ---")

    print(f"\n=== DONE: {prospects} new prospects ===")
    run_cmd("""psql -h /var/run/postgresql -U successbrian -d people_unified -c "
    SELECT p.id, p.first_name, p.last_name, e.email, p.created_date
    FROM people.people p JOIN people.emails e ON p.id = e.person_id
    WHERE p.source = 'forex-scout' ORDER BY p.id DESC LIMIT 15;" 2>/dev/null""")
    return prospects

if __name__ == "__main__":
    sys.exit(main())
