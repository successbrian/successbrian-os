#!/usr/bin/env python3
"""
Show HN Forex Scout v2 — With GitHub API pre-filter (KEEP/REJECT regex)
Search Show HN via HN Algolia API for forex/trading projects,
fetch repo metadata from GitHub API, pre-filter, then apply standard workflow.
"""

import subprocess, json, re, os, sys, time, urllib.parse
from datetime import datetime, timezone

# Configuration
CLONE_DIR = f"/tmp/show_hn_forex_v2_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
os.makedirs(CLONE_DIR, exist_ok=True)

# Show HN search terms (verified effective from Sep 2-3, 2026)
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

# ===== SAME PRE-FILTER LOGIC AS forex_scout_v4.py =====

KEEP_REGEX = re.compile(
    r'forex|fx|mt4|mt5|mql4|mql5|metatrader|xauusd|xau|gold-ea|gold-trading|gold-scalper|'
    r'gold-bot|eurusd|gbpusd|usdjpy|scalper|scalping|expert-advisor|cTrader|prop-firm|'
    r'smart-money|order-block|ichimoku|elliott-wave|pips|carry-trade|hedging-fx|tradingview', re.I
)
REJECT_REGEX = re.compile(
    r'board-game|chess|monopoly|jira|safe-chain|security|vulnerability|antigravity|'
    r'smart-home|portfolio|stock|equity|crypto|bitcoin|ethereum|polymarket|web-scraping|'
    r'svelte|react|nextjs|fastapi|django|firebase|supabase|kubernetes|terraform|docker|aws|gcp|'
    r'ml-pipeline|data-pipeline|obituary|genealogy|excel|csv|tabular|nlp|llm|fine-tun|'
    r'face-recog|object-detect|classifier|regression|cluster|microservice|'
    r'xauth|libxau|xautolock|xautomation|xaudio|xaut|xaur|xaub|xaup|xauh|xaun|'
    r'binance|uniswap|bybit|coinbase|ftx|kraken|poloniex|bitso', re.I
)

SCALPER_NONFOREX_REJECT = re.compile(
    r'ticket|currys|bestbuy|best-buy|mapleranking|maplestory|product|concert|reservation|'
    r'yelp|omnivox|schedule|flashloan|gpu|ps5|xbox|sneaker|shoes|retail|'
    r'gis|web-scalp|de-scalp|de-scaler|decaler|no-scalper', re.I
)

JUNK_EMAIL_PATTERNS = [
    r'noreply@', r'support@', r'info@', r'admin@', r'contact@', r'sales@',
    r'webmaster@', r'hello@', r'team@', r'bot@', r'example@',
    r'develop@', r'dev@', r'office@', r'bots@',
    r'@.*\.local', r'@bot\.', r'@forge\.mql5\.io', r'@users\.noreply\.github\.com',
    r'@replit\.com', r'@anthropic\.com', r'@privaterelay\.appleid\.com',
    r'@cursor\.com', r'@github-actions', r'@sentry', r'@wixpress', r'@users\.noreply\.replit\.com',
    r'rambler\.ru', r'@passmail\.com', r'@trading\.local', r'@container',
    r'xaunjt', r'xaupzr', r'xauiij', r'xauyac', r'xauvwl',
    # Corporate/brand employee emails
    r'@tradingview\.com', r'@binance\.com', r'@alibaba\.com', r'@juliadocs\.github\.io',
    r'@seagate\.com', r'@iondv\.com', r'@eztechmedia\.com',
    r'@fx168group\.com', r'@w3\.org', r'@starsgroup\.com', r'@amazon\.com', r'@comarch\.com',
    r'@openfin\.co', r'@paradise-soft\.com\.tw', r'@gecko\.rent', r'@securekey\.com',
    r'\[', r'^\d{5,}@qq\.com$', r'^[a-z]{1,2}@',
    r'notname', r'noname', r'example', r'test123', r'asdf', r'qwer', r'businessmail',
    r'gmai\.com', r'gmmail\.com', r'gamil\.com',
    r'^[a-z]+[0-9]{3,}', r'^[a-z][0-9]',
    r'\.internal$', r'root@localhost', r'\.com\.com$',
    r'vps\.', r'^ubuntu@', r'^[0-9]', r'^[a-z]{10,}[0-9]{2,3}@',
    r'\.home$', r'\.lan$', r'\.local$', r'\.internal',
    # Corporate/OSS-maintainer emails
    r'@ibm\.com', r'@redhat\.com', r'@suse\.com', r'@intuit\.com', r'@arturia\.com',
    r'@armory\.com', r'@wavebridgelabs\.com', r'@hellocld\.com', r'@marsworks\.com',
    r'@greenfield-br\.com', r'@openet\.com', r'@dotcomintl\.com', r'@mentormate\.com',
    r'@dronecode\.org\.uk', r'@netbsd\.org', r'@freebsd\.org', r'@linux-m68k\.org',
    r'@mandriva\.org', r'@reinform\.de', r'@student\.codam\.nl',
    r'@intel\.com', r'@dish\.com', r'@spglobal\.com', r'@netsuite\.com', r'@miyatsu\.vn',
    r'@somotsoftvn\.com', r'@saic\.com', r'@ebi\.ac\.uk', r'@get-it\.us', r'@brokerchooser\.com',
    r'@agrometrics\.com', r'@tintash\.com', r'@gwave\.io', r'@puzzle\.ch', r'@eightfour\.de', r'@monsanto\.com',
    r'@[a-z0-9]+$', r'@alpaca\.markets', r'@mgm-tp\.com',
    r'@lunardigitalassets\.com', r'@uci\.edu',
    r'@blockheaders\.com', r'51fanli\.com', r'@pelotoncycle\.com', r'@sigma\.co\.id', r'@alibaba-inc\.com',
    r'@verve-inc\.jp',
    r'@angular\.io', r'@cloupack\.jp', r'\.markhome$',
]

SKIP_FIRST_NAMES = {
    'no', 'reply', 'cyber', 'email', 'fgcompany', 'digitima',
    'wiseman228', 'nguyendoanphong', 'soham', 'robert', 'avend',
    'devnova', 'new', 'samemon', 'ze', 'management',
    'loopingfx', 'nutchatgpt', 'jousample', 'mr',
    'liteboho', 'brickstype', 'sahibnoor', 'andr', 'ceyx', 'dev', 'ahmet',
    'aka', 'vikaspatel', 'web', 'space', 'codes', 'qwenlm',
    'documenter', 'justalike', 'matthias', 'warhammer', 'scrwdrv',
    'business',
    'everyone', 'brilight', 'neko', 'kme', 'ormraat',
    'tradingview', 'softech', 'fx',
    'mail', 'herklos', 'amysoj', 'lucem', 'lazy', 'lamdt', 'dmt',
    'info', 'coder', 'intelligent', 'dariansteyn', 'deepakkurmi', 'too', 'stramaz',
    'tershixia', 'solitarior', 'leb', 'ch',
    'nigga', 'finance', 'olzy', 'devmood', 'polux', 'cerebrux',
    'ppratik', 'karthu', 'sh', 'dni', 'af',
    'desktop', 'domo',
    'trading', 'smiltnieks', 'mujoko', 'anvar', 'dr', 'davidazzi', 'azurekn', 'engelbert',
    'ta',
    'nh', 'ingf', 'qhuy',
    'lunar', 'fer',
    'it', 'am', 'data', 'quant',
}

SKIP_LAST_NAMES = {
    'pf', 'anda', 'developer', 'in', 'reply', 'it',
    'satan2', 'savadi27', 'tidball1', '2006', 'id', 'nigeria',
    'fx', 'ps', 'boss', 'uclan', 'maars', 'gif', 'example',
    'maseli', 'type', 'singh', 'wmarin', 'trading', 'israelbede', 'lu',
    'mince', 'jdp', 'chef', 'invader', 'traders', 'intl',
    'trade', 'develop', 'atendimento', 'dam', 'nd',
    'algo', 'prog', 'bc', 'nh', 'pte', 'logically', 'shiner', 'algodev',
    'series', 'financegroup', 'army',
    'dev', 'me', 'geek', 'leliel', 'anb', 'jithisha', 'lhs',
    'ninja', 'pinscher',
    'team', 'gp', 'design', 'emoment', 'margin', 'com', 'hwc', 'torre',
    'labs', 'innovation', 'nchez', 'ski', 'tw', 'hi', 'point', 'gr',
    'es', 'cr', 'karthu', 'thatsit', 'codes', 'khr',
    'kp',
    'iii', 'private', 'mri', 'master', 'art', 'personal', 'rez', 'xaut', 'ibm', 'ght',
    'mr', 'one',
    'studio', 'phm', 'yjaden',
    'kh',
    'web', 'work',
    'assets', 'maiajr',
    'exp', 'steak', 'rekt', 'wdg', 'projects', 'atari',
}

SLANG_FULL_NAMES = {
    ('ben', 'dover'),
    ('matthias', 'mt'), ('justalike', 'ds'), ('warhammer', 'ss'),
    ('scrwdrv', 'tech'), ('documenter', 'jl'), ('codes', 'traders'),
    ('web', 'chef'), ('space', 'invader'), ('qwenlm', 'intl'),
}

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
        github_urls = []
        for hit in hits:
            url = hit.get('url', '')
            if 'github.com' in url and '/' in url.split('github.com/')[1]:
                github_urls.append(url)
        return github_urls
    except:
        return []

def fetch_github_repo_info(owner, name):
    """Fetch repo metadata from GitHub API for pre-filtering"""
    url = f"https://api.github.com/repos/{owner}/{name}"
    success, output, _ = run_cmd(f"curl -s '{url}'", timeout=15)
    if not success:
        return None
    try:
        return json.loads(output)
    except:
        return None

def is_forex_repo(name, description):
    """Pre-filter: keep forex repos, reject non-forex"""
    text = f"{name} {description or ''}".lower()
    if REJECT_REGEX.search(text):
        return False
    if not KEEP_REGEX.search(text):
        return False
    if re.search(r'scalp', text) and SCALPER_NONFOREX_REJECT.search(text):
        return False
    return True

def extract_authors_and_emails(repo_path):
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
    if any(ord(c) > 127 for c in email):
        return True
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
    if '\\' in author_name:
        author_name = author_name.split('\\')[-1]
    import unicodedata
    author_name = re.sub(r'\([^)]*\)', '', author_name)
    author_name = unicodedata.normalize('NFKD', author_name).encode('ascii', 'ignore').decode()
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
                if (not re.search(r'\d', first) and not re.search(r'\d', last)
                    and first.lower() not in SKIP_FIRST_NAMES
                    and last.lower() not in SKIP_LAST_NAMES):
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
    """Insert using user-requested exact pattern"""
    if db_email_exists(email):
        return False
    check = f"SELECT id FROM people.people WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'forex-scout' LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    if s and o.strip():
        pid = o.strip()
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
    print(f"=== Show HN Forex Scout v2 (with pre-filter) ===")
    print(f"Search terms: {len(SHOW_HN_TERMS)}")
    print(f"Clone dir: {CLONE_DIR}")

    all_github_urls = []
    seen_urls = set()

    # Step 1: Search Show HN
    for term in SHOW_HN_TERMS:
        print(f"\nSearching: {term}")
        urls = search_show_hn(term)
        print(f"  Found {len(urls)} GitHub URLs")
        time.sleep(1)

        for url in urls:
            if url not in seen_urls:
                seen_urls.add(url)
                all_github_urls.append(url)

    print(f"\nTotal unique GitHub URLs: {len(all_github_urls)}")

    # Step 2: Pre-filter via GitHub API
    print("\n--- Pre-filtering via GitHub API ---")
    filtered_repos = []
    for url in all_github_urls:
        match = re.search(r'github\.com/([^/]+)/([^/?]+)', url)
        if not match:
            continue
        owner, name = match.group(1), match.group(2)
        repo_info = fetch_github_repo_info(owner, name)
        time.sleep(1)  # Rate limit for unauthenticated API
        if repo_info:
            desc = repo_info.get('description') or ''
            if is_forex_repo(name, desc):
                filtered_repos.append((owner, name, url, repo_info.get('stargazers_count', 0)))
                print(f"  KEEP: {owner}/{name} (⭐{repo_info.get('stargazers_count', 0)}) - {desc[:60]}")
            else:
                print(f"  REJECT: {owner}/{name} - {desc[:60]}")
        else:
            print(f"  API FAIL: {owner}/{name}")

    print(f"\nRepos after pre-filter: {len(filtered_repos)}")
    filtered_repos.sort(key=lambda x: x[3], reverse=True)  # Sort by stars

    # Step 3: Process each repo
    prospects = 0
    for i, (owner, name, repo_url, stars) in enumerate(filtered_repos, 1):
        repo_dir = f"{CLONE_DIR}/{owner}_{name}"

        print(f"\n[{i}/{len(filtered_repos)}] {owner}/{name} (⭐{stars})")

        success, _, err = run_cmd(
            f"git clone --filter=blob:none --no-checkout '{repo_url}' '{repo_dir}'",
            timeout=120, cwd=CLONE_DIR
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

            if db_email_exists(email):
                continue

            first, last = infer_name(author_name, email)
            if first and last:
                print(f"  -> {first} {last} via {email} (author: '{author_name}')")
                if insert_prospect(first, last, email):
                    prospects += 1
                continue

            # GitHub profile fallback
            if owner == author_name.lower() or owner.lower() in author_name.lower():
                real_name = get_user_real_name(owner)
                if real_name:
                    tokens = [t for t in re.findall(r'[A-Za-z]+', real_name) if len(t) >= 2]
                    if len(tokens) >= 2:
                        first = tokens[0].title()
                        last = tokens[-1].title()
                        if (not re.search(r'\d', first) and not re.search(r'\d', last)
                            and first.lower() not in SKIP_FIRST_NAMES
                            and last.lower() not in SKIP_LAST_NAMES):
                            print(f"  -> {first} {last} via {email} (profile: '{real_name}')")
                            if insert_prospect(first, last, email):
                                prospects += 1
                            time.sleep(1)

        if i % 5 == 0:
            print(f"  --- {i}/{len(filtered_repos)} done, {prospects} prospects ---")

    print(f"\n=== DONE: {prospects} new prospects ===")

    # Show recent inserts
    run_cmd("""psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
        SELECT p.id, p.first_name, p.last_name, e.email, p.created_date
        FROM people.people p JOIN people.emails e ON p.id = e.person_id
        WHERE p.source = 'forex-scout' ORDER BY p.id DESC LIMIT 10;
    " """)

    return prospects

if __name__ == "__main__":
    sys.exit(main())