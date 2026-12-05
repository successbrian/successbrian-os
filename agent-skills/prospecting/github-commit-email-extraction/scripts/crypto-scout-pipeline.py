#!/usr/bin/env python3
"""
Crypto Scout Pipeline — Sep 17 2026
GitHub Search API → clone → extract → dedup → insert
Default categories (wallet infra, DAO, payments, explorers, bots).
Use for fresh repo discovery when primary crypto repos are saturated.

Usage: python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/github-commit-email-extraction/scripts/crypto-scout-pipeline.py
"""
import subprocess, re, json, os, sys, time, urllib.request, urllib.parse
import psycopg2

HEADERS = {'User-Agent': 'BS-CryptoScout/1.0', 'Accept': 'application/vnd.github.cloak-preview'}
if os.environ.get('GITHUB_TOKEN'):
    HEADERS['Authorization'] = f'token {os.environ["GITHUB_TOKEN"]}'

BAD_EMAIL_DOMAINS = [
    'noreply', 'no-reply', 'example.com', 'email.com', 'domain.com',
    'yourdomain', 'youremail', 'support@', 'help@', 'admin@', 'info@',
    'hello@', 'contact@', 'webmaster@', 'reddit.com', 'youtube.com',
    'google.com', 'wixsite.com', 'github.com', 'users.noreply',
    'gitlab.com', 'bitbucket.org', 'localhost', '.local', '.lan',
    'qq.com', '163.com', '126.com', 'sina.com', 'sohu.com',
    'outlook.com', 'hotmail.com', 'live.com', 'msn.com',
    'tamu.edu', 'goclaw.local',
]

SEARCH_QUERIES = [
    'crypto wallet language:rust stars:50..500',
    'dao governance ethereum stars:50..500',
    'crypto payment bitcoin stars:50..500',
    'blockchain explorer etherscan stars:50..500',
    'crypto trading bot telegram stars:50..500',
]

def is_good_email(email):
    if not email or '@' not in email: return False
    low = email.lower()
    for bad in BAD_EMAIL_DOMAINS:
        if bad in low: return False
    if low.endswith(('@noreply.github.com', '@users.noreply.github.com')): return False
    domain = email.split('@')[1]
    if '.' not in domain or len(domain.split('.')[-1]) < 2: return False
    return True

def parse_name(name, email):
    name = name.strip()
    paren = re.search(r'^([^()]+)\s*\(([^()]+)\)', name)
    if paren: name = paren.group(1).strip()
    name = re.sub(r'["\']', '', name).strip()
    parts = name.split()
    if len(parts) >= 2:
        first, last = parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        local = email.split('@')[0]
        if '.' in local:
            ep = local.split('.', 1)
            first = ep[0].strip().title()
            last = (ep[1].split('.')[0] if '.' in ep[1] else ep[1]).strip().title()
        elif '_' in local:
            ep = local.split('_', 1)
            first = ep[0].strip().title()
            last = (ep[1].split('_')[0] if '_' in ep[1] else ep[1]).strip().title()
        else: return None, None
    else: return None, None
    if len(first) < 2 or len(last) < 2: return None, None
    if first.isdigit() or last.isdigit(): return None, None
    if re.match(r'^[a-z0-9]{6,}$', first.lower()): return None, None
    return first.title(), last.title()

def clone_extract(repo_full, depth=50):
    dname = f"/tmp/cs_{repo_full.replace('/', '_')}_{int(time.time())}"
    try:
        if os.path.exists(dname): os.rename(dname, dname + '_old')
        subprocess.run(['git', 'clone', '--quiet', '--depth', str(depth), f'https://github.com/{repo_full}.git', dname], capture_output=True, timeout=120)
        log = subprocess.run(['git', '-C', dname, 'log', '--all', '--format=%an|%ae', '--no-merges'], capture_output=True, text=True, timeout=30)
        subprocess.run(['rm', '-rf', dname], capture_output=True, timeout=10)
        if not log.stdout.strip(): return []
        return [(name.strip(), email.strip().lower()) for line in log.stdout.strip().split('\n') if '|' in line for name, email in [line.rsplit('|', 1)]]
    except:
        if os.path.exists(dname): subprocess.run(['rm', '-rf', dname], capture_output=True, timeout=10)
        return []

def main():
    print("=== Crypto Scout Pipeline ===", file=sys.stderr)
    conn = psycopg2.connect(host='localhost', port=5432, user='successbrian', dbname='people_unified')
    cur = conn.cursor()
    cur.execute("SELECT lower(email) FROM people.emails WHERE source='crypto-scout'")
    existing = set(r[0] for r in cur.fetchall())
    all_repos = []
    seen = set()
    for query in SEARCH_QUERIES:
        print(f"Search: {query}", file=sys.stderr)
        url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&per_page=10&sort=stars"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            d = json.loads(urllib.request.urlopen(req, timeout=15).read())
            for item in d.get('items', []):
                full = f"{item['owner']['login']}/{item['name']}"
                if full not in seen: seen.add(full); all_repos.append(full)
        except: pass
        time.sleep(2)
    print(f"Found {len(all_repos)} repos", file=sys.stderr)
    candidates = []
    seen_emails = set()
    for repo in all_repos[:12]:
        print(f"Clone: {repo}", file=sys.stderr)
        for name, email in clone_extract(repo):
            if not is_good_email(email) or email in existing or email in seen_emails: continue
            seen_emails.add(email)
            first, last = parse_name(name, email)
            if first and last: candidates.append((first, last, email, repo))
        time.sleep(2)
    print(f"Candidates: {len(candidates)}", file=sys.stderr)
    n = 0
    for first, last, email, repo in candidates:
        try:
            cur.execute("SELECT id FROM people.people WHERE first_name=%s AND last_name=%s LIMIT 1", (first, last))
            row = cur.fetchone()
            if row: pid = row[0]
            else:
                cur.execute("INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES (%s, %s, 'crypto-scout', ARRAY['crypto'], 'new') RETURNING id", (first, last))
                pid = cur.fetchone()[0]
            cur.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'crypto-scout') ON CONFLICT DO NOTHING", (pid, email))
            conn.commit(); n += 1
            print(f"  + {first} {last} <{email}>", file=sys.stderr)
        except Exception as e:
            conn.rollback(); print(f"  ! {e}", file=sys.stderr)
    print(f"Done: {n} inserted", file=sys.stderr)
    cur.close(); conn.close()

if __name__ == '__main__':
    main()
