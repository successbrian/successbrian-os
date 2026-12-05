#!/usr/bin/env python3
"""
Crypto Scout - Fresh Repo Extraction (Aug 29, 2026)
Clones unmined repos, extracts commit authors, filters for valid leads.
Proven working repos from this session: 14 leads from 5 repos.
"""
import subprocess
import json
import re
from pathlib import Path

WORK_DIR = Path("/tmp/crypto-scout")

# Proven fresh repos (Aug 29, 2026) - all HTTP 200, non-auth-gated
REPOS = [
    ("hummingbot/hummingbot", "trading bot"),
    ("stellar/stellar-core", "L1 blockchain"),
    ("near/nearcore", "L1 blockchain"),
    ("galacticcouncil/hydration-node", "Polkadot DeFi"),
    ("irnb/crypto-papers", "research"),
    ("askmike/gekko", "trading bot"),
    ("balancer/balancer-v2-monorepo", "DeFi DEX"),
    ("pancakeswap/pancake-swap-core", "DeFi DEX"),
    ("liquity/dev", "DeFi lending"),
]

BLOCKED_EMAIL_DOMAINS = (
    'noreply.github.com', 'users.noreply.github.com', '.local', 'oraclevcn.com',
    'qq.com', '163.com', '189.cn', 'foxmail.com', 'sina.com', '88.com', 'naver.com',
    'actioncaller.com', 'github.com', 'botbot.me', 'noreply.com',
)
BLOCKED_PREFIXES = (
    'webmaster@', 'admin@', 'info@', 'contact@', 'support@', 'hello@',
    'noreply@', 'no-reply@', 'you@', 'test@', 'action@', 'actions@',
    'ec2-user@', 'git@', 'github@',
)
BLOCKED_LAST = {
    'solutions', 'technologies', 'labs', 'inc', 'corp', 'llc', 'services', 'group',
    'partners', 'systems', 'software', 'studios', 'works', 'digital', 'media',
    'consulting', 'ventures', 'capital', 'holdings', 'enterprises', 'networks',
    'analytics', 'innovations', 'agency', 'creative', 'interactive', 'design',
    'productions', 'unlimited', 'international',
}
NAME_RE = re.compile(r"([A-Z][a-zA-Z'\-]+)\s+([A-Z][a-zA-Z'\-]+)")

def is_valid_email(email: str) -> bool:
    el = email.lower()
    if el.startswith(BLOCKED_PREFIXES):
        return False
    for blocked in BLOCKED_EMAIL_DOMAINS:
        if blocked in el:
            return False
    if re.match(r".*@\d+\.\d+\.\d+\.\d+", el):
        return False
    if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', el):
        return False
    return True

def is_valid_name(first: str, last: str) -> bool:
    if len(first) < 2 or len(last) < 2:
        return False
    if first.lower() in BLOCKED_LAST or last.lower() in BLOCKED_LAST:
        return False
    if first.isupper() or last.isupper() or first.islower() or last.islower():
        return False
    return True

def check_repo_public(repo: str) -> bool:
    url = f"https://github.com/{repo}"
    try:
        result = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-m", "15",
             "-H", "User-Agent: crypto-scout/1.0", url],
            capture_output=True, text=True, timeout=20
        )
        return result.stdout.strip() == "200"
    except Exception:
        return False

def clone_repo(repo: str) -> bool:
    target = WORK_DIR / (repo.replace('/', '__') + '.git')
    if target.exists():
        print(f"[skip] {repo} (already exists)")
        return True
    print(f"[clone] {repo} ...")
    try:
        subprocess.run(
            ["git", "clone", "--depth", "200", "--bare",
             f"https://github.com/{repo}.git", str(target)],
            capture_output=True, text=True, timeout=180,
        )
        return True
    except Exception as e:
        print(f"  ERROR: {e}")
        return False

def extract_leads():
    leads = []
    seen_emails = set()
    seen_names = set()
    
    for repo, topic in REPOS:
        repo_path = WORK_DIR / (repo.replace('/', '__') + '.git')
        if not repo_path.exists():
            print(f"[miss] {repo}")
            continue
        print(f"[extract] {repo} ...")
        result = subprocess.run(
            ["git", "-C", str(repo_path), "log", "--all", "-n", "200",
             "--format=%an|%ae"],
            capture_output=True, text=True, timeout=60,
        )
        count = 0
        for line in result.stdout.strip().split("\n"):
            if "|" not in line:
                continue
            author_name, author_email = line.split("|", 1)
            author_email = author_email.strip().lower()
            author_name = author_name.strip()
            
            if not is_valid_email(author_email) or author_email in seen_emails:
                continue
            m = NAME_RE.search(author_name)
            if not m:
                continue
            first, last = m.group(1), m.group(2)
            if not is_valid_name(first, last):
                continue
            full = f"{first.lower()} {last.lower()}"
            if full in seen_names:
                continue
            
            seen_emails.add(author_email)
            seen_names.add(full)
            count += 1
            leads.append({
                "first_name": first,
                "last_name": last,
                "email": author_email,
                "repo": repo,
                "topic": topic,
                "raw_name": author_name,
            })
        print(f"  -> {count} valid leads")
    return leads

def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    
    print("=== Checking repo availability ===")
    for repo, topic in REPOS:
        if not check_repo_public(repo):
            print(f"  {repo} -> NOT PUBLIC (404/private)")
            continue
        print(f"  {repo} -> OK")
    
    print("\n=== Cloning repos ===")
    for repo, topic in REPOS:
        clone_repo(repo)
    
    print("\n=== Extracting leads ===")
    leads = extract_leads()
    print(f"\nTotal raw leads: {len(leads)}")
    
    with open('/tmp/crypto_raw_leads.json', 'w') as f:
        json.dump(leads, f, indent=2)
    print(f"Saved to /tmp/crypto_raw_leads.json")
    
    for i, l in enumerate(leads[:15]):
        print(f"  {i+1}. {l['first_name']} {l['last_name']} | {l['email']} | {l['repo']}")

if __name__ == '__main__':
    main()