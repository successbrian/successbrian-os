#!/usr/bin/env python3
"""
show_hn_forex_scout.py — Forex prospecting via Show HN (HN Algolia API → GitHub clone → email extract)

Primary source for forex traders now that GitHub 2018 windows are exhausted (binary 0).
Searches Show HN posts via HN Algolia API, extracts GitHub repos, applies forex-scout filters.

Best queries per skill:
- Show HN: metatrader
- Show HN: algo trading
- Show HN: forex
- Show HN: foreign exchange
- Show HN: fx
- Show HN: expert advisor
- Show HN: scalping bot
- Show HN: trading strategy
- Show HN: backtest
- Show HN: quantitative

Uses the exact 3-call DB insertion pattern from forex-scout skill.
"""

import re
import sys
import time
import subprocess
import tempfile
import os
from pathlib import Path

import requests

# HN Algolia API
HN_API = "https://hn.algolia.com/api/v1/search"

# Show HN search queries (from skill references)
SHOW_HN_QUERIES = [
    "Show HN: metatrader",
    "Show HN: algo trading",
    "Show HN: forex",
    "Show HN: foreign exchange",
    "Show HN: fx",
    "Show HN: expert advisor",
    "Show HN: scalping bot",
    "Show HN: trading strategy",
    "Show HN: backtest",
    "Show HN: quantitative",
]

# GitHub API for repo description pre-filter
GITHUB_API = "https://api.github.com/repos"

# Keep regex (forex hints) - specific forex terms + general algo trading terms
KEEP_REGEX = re.compile(
    r"forex|mt4|mt5|mql4|mql5|metatrader|xauusd|xau|gold-ea|gold-trading|gold-scalper|"
    r"gold-bot|eurusd|gbpusd|usdjpy|scalper|scalping|expert-advisor|cTrader|prop-firm|"
    r"smart-money|order-block|ichimoku|elliott-wave|pips|carry-trade|hedging-fx|"
    r"currency.*trading|foreign.*exchange|fx.*trading|fx.*bot|fx.*ea|fx.*signal|"
    r"algorithmic.*trading|quantitative.*finance|backtest(?:ing)?|trading.*strategy|"
    r"trading.*bot|high.*frequency.*trading|hft|market.*making|proprietary.*trading|"
    r"quantitative.*trading|statistical.*arbitrage|pairs.*trading|cointegration|"
    r"machine.*learning.*trading|ai.*trading|deep.*learning.*trading|"
    r"portfolio.*management|risk.*management|technical.*analysis|fundamental.*analysis",
    re.IGNORECASE
)

# Reject regex (strong negative) - from forex_scout_v4.py + non-forex "fx" contexts
REJECT_REGEX = re.compile(
    r"board-game|chess|monopoly|jira|safe-chain|security|vulnerability|antigravity|"
    r"smart-home|portfolio|stock|equity|crypto|bitcoin|ethereum|polymarket|web-scraping|"
    r"svelte|react|nextjs|fastapi|django|firebase|supabase|kubernetes|terraform|docker|aws|gcp|"
    r"ml-pipeline|data-pipeline|obituary|genealogy|excel|csv|tabular|nlp|llm|fine-tun|"
    r"face-recog|object-detect|classifier|regression|cluster|microservice|"
    r"video.*effect|audio.*effect|graphics|shader|upscale|json|terminal.*json|terminal.*viewer|"
    r"widget|android|kitkat|jelly|pocket.*operator|teenage.*engineering|audio.fx|fx.*audio|"
    r"game.*library|game.*engine|fxgl|lollipop|fx.upscale|fx.yt|fx.script|mission.*script",
    re.IGNORECASE
)

# Ambiguous term guard - reject non-finance xau/scalper/tradingview + fx effects contexts
AMBIGUOUS_REJECT = re.compile(
    r"xauth|libxau|xaut\b|xaub|xaue|xauh|xauk|xaun|xaup|xaur|xaus|xauv|xauw|xaux|xauy|xauz|"
    r"yelp.*scalper|restaurant.*scalper|protection.*scalper|scalper.*bot.*detect|"
    r"tradingview.*(?:tutorial|learn|education|course|guide|intro|basics)|"
    r"fx.*(?:effect|video|audio|graphics|shader|upscale|json|terminal|widget|android|kitkat)",
    re.IGNORECASE
)

# Junk email patterns - from forex_scout_v4.py (simplified)
JUNK_EMAIL_PATTERNS = [
    r"noreply@", r"support@", r"info@", r"admin@", r"contact@", r"sales@", r"webmaster@",
    r"hello@", r"team@", r"dev@", r"bot@", r"example@", r"@.*\.local", r"@.*\.internal",
    r"root@localhost", r"@bot\.", r"@forge\.mql5\.io", r"@users\.noreply\.github\.com",
    r"@replit\.com", r"@anthropic\.com", r"@privaterelay\.appleid\.com", r"@cursor\.com",
    r"@github-actions", r"@sentry", r"@wixpress", r"rambler\.ru", r"passmail\.com",
    r"trading\.local", r"container", r"gmai\.com", r"gmmail\.com",
    r"^dev@", r"@tradingview\.com", r"@binance\.com", r"@alibaba\.com",
    r"@juliadocs\.github\.io", r"@wavesplatform\.com", r"@google\.com",
    r"@[a-z0-9]+$",  # single-label/no-TLD domain
    r"podcasts\+.*@anchor\.fm", r"info\+.*@mg-eu\.acast\.com",
]

# Skip first names (handle-like, corporate, slang)
SKIP_FIRST_NAMES = {
    "loopingfx", "nutchatgpt", "jousample", "liteboho", "brickstype", "sahibnoor",
    "andr", "ceyx", "dev", "ahmet", "aka", "vikaspatel", "web", "space", "codes",
    "qwenlm", "documenter", "justalike", "matthias", "warhammer", "scrwdrv",
    "business", "tradingview", "softech", "fx", "mail", "herklos", "amysoj",
    "lucem", "lazy", "lamdt", "dmt", "ppratik", "karthu", "sh", "dni", "af",
    "info", "coder", "intelligent", "dariansteyn", "deepakkurmi", "too", "stramaz",
    "tershixia", "solitarior", "leb", "ch", "no", "reply", "cyber", "email",
    "fgcompany", "digitima", "wiseman228", "nguyendoanphong", "soham", "robert",
    "avend", "nh", "ingf", "qhuy", "ta", "office", "data", "quant", "everyone",
    "brilight", "neko", "kme", "ormraat", "trading", "smiltnieks", "mujoko",
    "anvar", "dr", "davidazzi", "azurekn", "engelbert", "lunar", "fer", "assets",
    "maiajr", "ninja", "pinscher"
}

# Skip last names (fragments, handles, company suffixes)
SKIP_LAST_NAMES = {
    "pf", "anda", "developer", "in", "reply", "it", "satan2", "savadi27", "tidball1",
    "2006", "maseli", "type", "singh", "wmarin", "trading", "israelbede", "lu",
    "mince", "jdp", "chef", "invader", "traders", "intl", "series", "financegroup",
    "army", "dev", "me", "geek", "leliel", "anb", "jithisha", "lhs", "nd", "trade",
    "develop", "atendimento", "dam", "es", "cr", "karthu", "thatsit", "codes", "khr",
    "team", "gp", "design", "emoment", "margin", "com", "hwc", "torre", "studio",
    "phm", "yjaden", "web", "chef", "invader", "projects", "atari", "rekt", "wdg",
    "gif", "iii", "private", "mri", "master", "art", "personal", "rez", "xaut",
    "ibm", "ght", "algo", "prog", "bc", "nh", "pte", "logically", "shiner", "algodev",
    "exp", "steak", "businessmail", "kp", "domo", "desktop"
}

# Slang/handle full names to reject
SLANG_FULL_NAMES = {
    ("ben", "dover"), ("ze", "boss"), ("matthias", "mt"), ("justalike", "ds"),
    ("warhammer", "ss"), ("scrwdrv", "tech"), ("documenter", "jl"),
    ("codes", "traders"), ("web", "chef"), ("space", "invader"), ("qwenlm", "intl"),
    ("matthias", "mt"), ("justalike", "ds"), ("warhammer", "ss"),
    ("scrwdrv", "tech"), ("documenter", "jl")
}

COMMON_WORDS = {
    'in', 'it', 'is', 'the', 'a', 'an', 'of', 'for', 'and', 'or',
    'to', 'at', 'on', 'by', 'up', 'us', 'no', 'so', 'do',
    'uk', 'ca', 'io', 'ai', 'ml', 'dev', 'tech', 'code',
    'bot', 'app', 'web', 'net', 'com', 'org', 'edu', 'gov',
    'info', 'media', 'digital', 'online', 'services',
    'trading', 'trade', 'fx', 'forex', 'crypto', 'stock',
    'algo', 'data', 'quant'
}

# DB connection details
DB_HOST = "/var/run/postgresql"
DB_USER = "successbrian"
DB_NAME = "people_unified"
SOURCE = "forex-scout"


def is_forex_repo(name, description):
    """Check if repo is forex-related using keep/reject regexes."""
    if not description:
        return False
    text = f"{name} {description}"
    if REJECT_REGEX.search(text):
        return False
    if AMBIGUOUS_REJECT.search(text):
        return False
    return bool(KEEP_REGEX.search(text))


def is_junk_email(email):
    """Check if email is junk/burner/corporate."""
    if not email or "@" not in email:
        return True
    email_lower = email.lower()
    for pattern in JUNK_EMAIL_PATTERNS:
        if re.search(pattern, email_lower):
            return True
    return False


def infer_name(author_name, email_local):
    """Infer first/last name from git author name and email local-part."""
    # Strategy 1: git author name (real full name, not handle)
    if author_name:
        # Split on Windows DOMAIN\username - keep right side
        if "\\" in author_name:
            author_name = author_name.split("\\")[-1]
        # Strip parenthetical handles: "John Doe (jdoe)" -> "John Doe"
        author_name = re.sub(r"\s*\([^)]+\)\s*", " ", author_name).strip()
        # NFKD accent normalization
        import unicodedata
        author_name = unicodedata.normalize("NFKD", author_name).encode("ascii", "ignore").decode("ascii")
        tokens = [t for t in re.findall(r"[A-Za-z]+", author_name) if len(t) >= 2]
        if len(tokens) >= 2:
            first, last = tokens[0].title(), tokens[-1].title()
            if first.lower() not in COMMON_WORDS and last.lower() not in COMMON_WORDS:
                if not re.search(r"[0-9]", first) and not re.search(r"[0-9]", last):
                    if (first.lower(), last.lower()) not in SLANG_FULL_NAMES:
                        if first.lower() not in SKIP_FIRST_NAMES and last.lower() not in SKIP_LAST_NAMES:
                            if len(first) >= 2 and len(last) >= 2:
                                return first, last

    # Strategy 2: email local-part with separators
    if email_local:
        for sep in [".", "_", "-"]:
            if sep in email_local:
                parts = [p for p in email_local.split(sep) if len(p) >= 2]
                if len(parts) >= 2:
                    first, last = parts[0].title(), parts[-1].title()
                    if first.lower() not in COMMON_WORDS and last.lower() not in COMMON_WORDS:
                        if not re.search(r"[0-9]", first) and not re.search(r"[0-9]", last):
                            if (first.lower(), last.lower()) not in SLANG_FULL_NAMES:
                                if first.lower() not in SKIP_FIRST_NAMES and last.lower() not in SKIP_LAST_NAMES:
                                    if len(first) >= 2 and len(last) >= 2:
                                        return first, last

    return None, None


def get_repo_description(owner, repo):
    """Get repo description from GitHub API (search response has it, but fallback here)."""
    try:
        r = requests.get(f"{GITHUB_API}/{owner}/{repo}", timeout=10)
        if r.status_code == 200:
            return r.json().get("description") or ""
    except Exception:
        pass
    return ""


def extract_github_urls_from_hn(text):
    """Extract github.com/owner/repo URLs from HN post text."""
    pattern = r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"
    matches = re.findall(pattern, text)
    urls = []
    for owner, repo in matches:
        repo = repo.rstrip(").,;")
        urls.append(f"https://github.com/{owner}/{repo}")
    return list(dict.fromkeys(urls))  # dedup preserving order


def search_show_hn(query, hits=50):
    """Search HN Algolia for Show HN posts."""
    params = {"query": query, "hitsPerPage": hits, "tags": "show_hn"}
    try:
        r = requests.get(HN_API, params=params, timeout=15)
        if r.status_code == 200:
            return r.json().get("hits", [])
    except Exception as e:
        print(f"  HN search error for '{query}': {e}")
    return []


def clone_and_extract(repo_url, clone_dir):
    """Clone repo with --filter=blob:none and extract all author emails."""
    try:
        result = subprocess.run(
            ["git", "clone", "--filter=blob:none", "--no-checkout", repo_url, clone_dir],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode != 0:
            # Private repo or other issue - skip silently
            return []

        # Get all author emails from full history
        result = subprocess.run(
            ["git", "-C", clone_dir, "log", "--all", "--format=%an|%ae", "--no-merges"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            return []

        pairs = []
        for line in result.stdout.strip().split("\n"):
            if "|" in line:
                name, email = line.split("|", 1)
                pairs.append((name.strip(), email.strip()))
        return list(dict.fromkeys(pairs))  # dedup
    except Exception as e:
        print(f"  Clone/extract error for {repo_url}: {e}")
        return []


def psql_query(sql):
    """Run a psql query and return CompletedProcess."""
    return subprocess.run(
        ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME,
         "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=30
    )


def insert_prospect(first, last, email, detail):
    """Insert prospect using 3-call pattern."""
    # Step 1: Insert person
    insert_person_sql = (
        f"INSERT INTO people.people (first_name, last_name, source, tags, status) "
        f"VALUES ('{first}', '{last}', '{SOURCE}', ARRAY['forex'], 'new')"
    )
    result = psql_query(insert_person_sql)
    if result.returncode != 0:
        # Check if it's a duplicate (unique constraint on name+source)
        if "duplicate key" in result.stderr.lower():
            return "exists"
        print(f"  ERROR inserting person {first} {last}: {result.stderr.strip()[:300]}")
        return False

    # Step 2: Read back person_id
    select_id_sql = (
        f"SELECT id FROM people.people "
        f"WHERE first_name='{first}' AND last_name='{last}' AND source='{SOURCE}' "
        f"ORDER BY id DESC LIMIT 1"
    )
    id_result = psql_query(select_id_sql)
    person_id = id_result.stdout.strip()
    if not person_id or not person_id.isdigit():
        print(f"  ERROR: Could not read back ID for {first} {last}: '{person_id}'")
        return False
    person_id = int(person_id)

    # Step 3: Insert email with ON CONFLICT DO NOTHING
    insert_email_sql = (
        f"INSERT INTO people.emails (person_id, email, source) "
        f"VALUES ({person_id}, '{email}', '{SOURCE}') "
        f"ON CONFLICT DO NOTHING"
    )
    em_result = psql_query(insert_email_sql)
    if "INSERT 0 1" in em_result.stdout:
        print(f"  INSERTED: {first} {last} | {email} | (id={person_id}) | {detail}")
        return True
    else:
        print(f"  SKIPPED (email exists): {first} {last} | {email} | (id={person_id}) | {detail}")
        return "exists"


def check_email_exists(email):
    """Check if email already exists in DB."""
    result = psql_query(f"SELECT 1 FROM people.emails WHERE lower(email) = lower('{email}') LIMIT 1")
    return bool(result.stdout.strip())


def process_repo(owner, repo):
    """Process a single GitHub repo: pre-filter, clone, extract, validate, insert."""
    print(f"  Checking: {owner}/{repo}")
    # Pre-filter: get description from GitHub search API
    desc = ""
    try:
        r = requests.get("https://api.github.com/search/repositories", 
                        params={"q": f"repo:{owner}/{repo}"}, 
                        headers={"Authorization": f"token {os.environ.get('GITHUB_TOKEN', '')}"} if os.environ.get('GITHUB_TOKEN') else {},
                        timeout=10)
        if r.status_code == 200:
            data = r.json()
            items = data.get("items", [])
            if items:
                desc = items[0].get("description") or ""
    except Exception as e:
        print(f"    API error: {e}")
    
    if not desc:
        # No description means we cannot verify forex relevance — skip
        print(f"    No description found, rejecting")
        return []
    else:
        print(f"    Description: {desc[:100]}...")
        pass_keep = is_forex_repo(repo, desc)
        pass_reject = not is_junk_email(f"test@{repo}.com")  # dummy email test
        print(f"    Keep: {pass_keep}, Reject: {pass_reject}")
    
    if not pass_keep:
        print(f"    -> REJECTED by keep regex")
        return []
    if not pass_reject:
        print(f"    -> REJECTED by reject/junk email check")
        return []

    print(f"    -> PASSING pre-filter")
    # Clone and extract
    with tempfile.TemporaryDirectory() as tmpdir:
        clone_dir = Path(tmpdir) / repo
        pairs = clone_and_extract(f"https://github.com/{owner}/{repo}.git", clone_dir)
        if not pairs:
            print(f"    No email pairs extracted")
            return []

        prospects = []
        for author_name, email in pairs:
            if is_junk_email(email):
                continue
            if check_email_exists(email):
                continue

            local, _, _ = email.partition("@")
            first, last = infer_name(author_name, local)
            if not first or not last:
                continue

            detail = f"Show HN: {owner}/{repo}"
            prospects.append((first, last, email, detail))

        print(f"    Found {len(prospects)} valid prospects from {len(pairs)} email pairs")
        return prospects


def main():
    print("=== Show HN Forex Scout ===")
    all_github_urls = set()
    all_prospects = []

    # Step 1: Search Show HN
    for query in SHOW_HN_QUERIES:
        print(f"\nSearching: {query}")
        hits = search_show_hn(query)
        for hit in hits:
            url = hit.get("url", "")
            if "github.com" in url:
                github_urls = extract_github_urls_from_hn(url)
                for gu in github_urls:
                    # Parse owner/repo
                    match = re.search(r"github\.com/([^/]+)/([^/?#]+)", gu)
                    if match:
                        all_github_urls.add((match.group(1), match.group(2)))

    print(f"\nTotal unique GitHub repos found: {len(all_github_urls)}")

    # Step 2: Process each repo
    for owner, repo in sorted(all_github_urls):
        try:
            prospects = process_repo(owner, repo)
            all_prospects.extend(prospects)
            time.sleep(1)  # Be polite to GitHub API
        except Exception as e:
            print(f"  Error processing {owner}/{repo}: {e}")

    # Step 3: Insert prospects
    print(f"\n=== Inserting {len(all_prospects)} prospects ===")
    inserted = 0
    for first, last, email, detail in all_prospects:
        result = insert_prospect(first, last, email, detail)
        if result is True:
            inserted += 1

    print(f"\n=== SUMMARY ===")
    print(f"Repos processed: {len(all_github_urls)}")
    print(f"Prospects found: {len(all_prospects)}")
    print(f"New prospects inserted: {inserted}")


if __name__ == "__main__":
    main()