#!/usr/bin/env python3
"""
Crypto Scout Comprehensive — GitHub API (real names) + YouTube known channels (emails).
Checks DB for duplicates, inserts new prospects. Target: 5-10 new prospects total.
"""
import json
import re
import sys
import urllib.request
import psycopg2

# High-yield crypto repos from crypto-scout-api-complement skill
GITHUB_REPOS = [
    "jgarzik/cpuminer",        # Bitcoin mining software
    "rotki/rotki",             # Crypto portfolio manager
    "trezor/trezor-firmware",  # Hardware wallet firmware
    "BitMaker-hub/NerdMiner_v2",  # Open BTC mining rig
    "CryptoSignal/Crypto-Signal",  # Trading signal tool
    "bitcoin/bitcoin",         # Bitcoin Core
    "ethereum/go-ethereum",    # Go Ethereum
    "lightningnetwork/lnd",    # Lightning Network Daemon
]

# Known YouTube channels with emails (from crypto_scout_fast.py)
YOUTUBE_CHANNELS = [
    ("DataDash", "contactdatadash@gmail.com"),
    ("Boxmining", "contact@boxmining.com"),
    ("CryptoCoinShow", "ashton@cryptocoinshow.com"),
    ("thecrypto", "nthecryptobusinesschannel@gmail.com"),
    ("CoinBureau", "contact@coinbureau.com"),
    ("WhiteboardCrypto", "info@whiteboardcrypto.com"),
    ("LarkDavis", "lark@larkdavis.com"),
    ("BitBoyCrypto", "bitboycrypto@gmail.com"),
    ("AltcoinDaily", "altcoindaily@gmail.com"),
    ("TheModernInvestor", "moderninvestor@gmail.com"),
    ("CryptoRobert", "robert@cryptorob.net"),
    ("CryptoCasey", "casey@cryptocasey.com"),
    ("ChicoCrypto", "chico@chicocrypto.com"),
    ("CryptoStache", "stache@cryptostache.com"),
    ("AlessioRives", "alessio@alessiorives.com"),
]

BAD_EMAIL_DOMAINS = [
    'noreply', 'no-reply', 'example.com', 'email.com', 'domain.com',
    'yourdomain', 'youremail', 'support@', 'help@', 'admin@',
    'reddit.com', 'youtube.com', 'google.com', 'wixsite.com',
    'github.com', 'users.noreply.github.com'
]

def curl_get(url, headers=None, timeout=20):
    if headers is None:
        headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
    req = urllib.request.Request(url, headers=headers)
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        return resp.read().decode('utf-8', errors='replace')
    except Exception as e:
        print(f"  [curl] {url}: {e}", file=sys.stderr)
        return ""

def db_connect():
    return psycopg2.connect(dbname='people_unified', host='localhost', port=5432, user='successbrian')

def email_exists_in_db(email):
    try:
        conn = db_connect()
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM people.emails WHERE lower(email) = %s LIMIT 1", (email.lower(),))
        exists = cur.fetchone() is not None
        conn.close()
        return exists
    except Exception:
        return False

def person_exists_in_db(first_name, last_name):
    try:
        conn = db_connect()
        cur = conn.cursor()
        cur.execute("SELECT id FROM people.people WHERE lower(first_name) = %s AND lower(last_name) = %s LIMIT 1",
                    (first_name.lower(), last_name.lower()))
        exists = cur.fetchone() is not None
        conn.close()
        return exists
    except Exception:
        return False

def insert_prospect(first_name, last_name, email, source_tag='crypto-scout', source_platform='github'):
    email = email.lower().strip()
    if not email or email_exists_in_db(email):
        return False
    if person_exists_in_db(first_name, last_name):
        return False
    try:
        conn = db_connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO people.people (first_name, last_name, source, tags, status)
            VALUES (%s, %s, %s, ARRAY['crypto'], 'new')
            RETURNING id
        """, (first_name, last_name, source_tag))
        row = cur.fetchone()
        if not row:
            conn.close()
            return False
        person_id = row[0]
        cur.execute("""
            INSERT INTO people.emails (person_id, email, source)
            VALUES (%s, %s, %s)
            ON CONFLICT DO NOTHING
        """, (person_id, email, source_tag))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"  [DB] ERROR inserting {first_name} {last_name}: {e}", file=sys.stderr)
        return False

def is_bad_email(email):
    email_lower = email.lower()
    return any(bad in email_lower for bad in BAD_EMAIL_DOMAINS)

def parse_commit_name(name):
    """Parse git commit author name into first/last. Handle formats: 'First Last', 'Last First', 'First (Nick) Last'."""
    name = name.strip()
    # Remove parenthetical nicknames
    name = re.sub(r'\s*\([^)]+\)\s*', ' ', name)
    parts = name.split()
    if len(parts) >= 2:
        return parts[0], " ".join(parts[1:])
    elif len(parts) == 1:
        return parts[0], "GitHub"
    return "Unknown", "Contributor"

def fetch_github_commits(repo):
    """Fetch commits from GitHub API for a repo."""
    url = f"https://api.github.com/repos/{repo}/commits?per_page=30"
    headers = {'User-Agent': 'CryptoScout/1.0', 'Accept': 'application/vnd.github.v3+json'}
    text = curl_get(url, headers=headers, timeout=30)
    if not text:
        return []
    try:
        data = json.loads(text)
        if isinstance(data, dict) and 'message' in data:
            print(f"  GitHub API error for {repo}: {data.get('message', 'unknown')}")
            return []
        if not isinstance(data, list):
            return []
        return data
    except Exception as e:
        print(f"  JSON parse error for {repo}: {e}", file=sys.stderr)
        return []

def process_github_repos():
    """Process GitHub repos for commit authors with real emails."""
    print("=== GitHub API: Crypto Repo Commit Authors ===", flush=True)
    inserted = 0
    seen_emails = set()
    
    for repo in GITHUB_REPOS:
        print(f"  Scanning {repo}...", flush=True)
        commits = fetch_github_commits(repo)
        for c in commits:
            try:
                email = c['commit']['author']['email']
                name = c['commit']['author']['name']
                if is_bad_email(email) or email in seen_emails:
                    continue
                seen_emails.add(email)
                first_name, last_name = parse_commit_name(name)
                if insert_prospect(first_name, last_name, email, source_tag='crypto-scout', source_platform='github'):
                    print(f"    ✓ {first_name} {last_name} <{email}> ({repo})", flush=True)
                    inserted += 1
                    if inserted >= 10:
                        break
            except Exception:
                pass
        if inserted >= 10:
            break
    print(f"  GitHub inserts: {inserted}", flush=True)
    return inserted

def process_youtube_channels():
    """Process known YouTube channels with pre-verified emails."""
    print("=== YouTube Known Channels ===", flush=True)
    inserted = 0
    
    for channel_name, email in YOUTUBE_CHANNELS:
        if is_bad_email(email) or email_exists_in_db(email):
            continue
        # Derive names from channel name (fallback; real names from GitHub preferred)
        parts = channel_name.split()
        first_name = parts[0] if parts else "Crypto"
        last_name = " ".join(parts[1:]) if len(parts) > 1 else "Channel"
        if insert_prospect(first_name, last_name, email, source_tag='crypto-scout', source_platform='youtube'):
            print(f"  ✓ {first_name} {last_name} <{email}> (@{channel_name})", flush=True)
            inserted += 1
        else:
            print(f"  ✗ Skipped (dup): @{channel_name} → {email}", flush=True)
    print(f"  YouTube inserts: {inserted}", flush=True)
    return inserted

def main():
    print("=== Crypto Scout Comprehensive ===", flush=True)
    
    total_inserted = 0
    total_inserted += process_github_repos()
    print("", flush=True)
    total_inserted += process_youtube_channels()
    
    print(f"\n=== SUMMARY ===", flush=True)
    print(f"Total new prospects inserted: {total_inserted}", flush=True)
    
    # Verify final state
    conn = db_connect()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.first_name, p.last_name, e.email, p.source
        FROM people.people p
        JOIN people.emails e ON p.id = e.person_id
        WHERE p.source = 'crypto-scout'
        ORDER BY p.created_date DESC
        LIMIT 15
    """)
    print("\n=== Recent crypto-scout entries ===", flush=True)
    for row in cur.fetchall():
        print(f"  {row[0]} {row[1]} <{row[2]}> ({row[3]})", flush=True)
    conn.close()

if __name__ == "__main__":
    main()