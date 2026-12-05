#!/usr/bin/env python3
"""
Crypto Scout - Mid-size Repo Atom+.patch Technique v2
Fixed: targeted email dedup, better Atom feed handling
"""
import subprocess
import os
import re
import sys
import time
import json
import unicodedata
from datetime import datetime

TMP_DIR = "/tmp/cs_midsize_v2"
os.makedirs(TMP_DIR, exist_ok=True)

def run_cmd(cmd, timeout=30):
    """Run a command and return stdout, stderr, returncode"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1
    except Exception as e:
        return "", str(e), 1

def is_email_valid(email):
    """Strict email validation - fixes Aug 28 .lan/.local bug."""
    if not email:
        return False
    email_lower = email.lower()
    
    # Filter role-based prefixes at START of local-part
    local_part = email_lower.split('@')[0]
    role_prefixes = {
        "admin", "info", "support", "sales", "noreply", "no-reply",
        "donotreply", "bot", "help", "webmaster", "postmaster",
        "hostmaster", "hello", "kontakt", "contact", "comments",
        "team", "hi", "mail", "enquiries", "inquiries"
    }
    for prefix in role_prefixes:
        if local_part.startswith(prefix + "@") or local_part == prefix:
            return False
        if local_part.startswith(prefix + ".") or local_part.startswith(prefix + "_") or local_part.startswith(prefix + "-"):
            return False
    
    # Reject privacy-placeholder local-parts
    if 'github' in local_part or 'noreply' in local_part or 'no-reply' in local_part:
        return False

    # Filter bot/non-person email domains
    domain = email_lower.split('@')[-1]
    bot_domains = {
        "actioncaller.com", "github.com", "users.noreply.github.com",
        "botbot.me", "automated", "bot", "noreply.com",
    }
    low_signal_domains = {
        "88.com", "foxmail.com", "qq.com", "126.com", "163.com",
        "sina.com", "sohu.com", "yeah.net", "live.cn"
    }
    corporate_domains = {
        "google.com", "example.com", "example.org", "test.com",
        "microsoft.com", "apple.com", "amazon.com", "facebook.com",
        "meta.com", "ibm.com", "oracle.com", "intel.com",
    }
    
    for bot_dom in bot_domains:
        if bot_dom in domain:
            return False
    for low_dom in low_signal_domains:
        if domain.endswith(low_dom):
            return False
    for corp_dom in corporate_domains:
        if domain == corp_dom or domain.endswith('.' + corp_dom):
            return False
    
    # Filter .local, .lan, .internal, .test TLDs
    if domain.endswith(('.local', '.lan', '.internal', '.test', '.example', '.localhost')):
        return False
    
    # Reject org-like email domains
    for kw in ("validation", "validator", "staking"):
        if kw in domain:
            return False
    
    # Filter IP address domains
    if re.match(r'^[\d.]+$', domain):
        return False
    
    # Strict regex: MUST have valid TLD (2+ chars)
    if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email):
        return False
    return True

def norm(s):
    n = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    n = n.replace("'", "").replace(".", "").strip().lower()
    return n

def check_name_collision(fn, ln):
    """Point-lookup check against ALL sources for name collision."""
    query = f"SELECT 1 FROM people.people WHERE lower(first_name)=lower('{fn}') AND lower(last_name)=lower('{ln}') LIMIT 1;"
    stdout, stderr, rc = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c {json.dumps(query)}")
    return bool(stdout.strip()) if rc == 0 else False

def insert_lead(fn, ln, email):
    """Insert a lead using CTE atomic pattern"""
    tags = ['crypto', 'github']
    if is_proton_email(email):
        tags.append('privacy-conscious')
    # Add ecosystem tagging based on email domain
    domain = email.split('@')[-1]
    if 'aave' in domain: tags.append('aave')
    elif 'balancer' in domain: tags.append('balancer')
    elif 'compound' in domain: tags.append('compound')
    elif 'maker' in domain or 'makerdao' in domain: tags.append('makerdao')
    elif 'yearn' in domain: tags.append('yearn')
    elif 'convex' in domain: tags.append('convex')
    elif 'frax' in domain: tags.append('frax')
    elif 'synthetix' in domain: tags.append('synthetix')
    elif 'curve' in domain: tags.append('curve')
    elif 'celo' in domain: tags.append('celo')
    elif 'polygon' in domain or 'matic' in domain: tags.append('polygon')
    elif 'zcash' in domain or 'z.cash' in domain: tags.append('zcash')
    elif 'near' in domain: tags.append('near')
    elif 'celestia' in domain: tags.append('celestia')
    elif 'chainlink' in domain or 'smartcontract' in domain: tags.append('chainlink')
    elif 'ren' in domain: tags.append('ren')
    elif 'thales' in domain: tags.append('thales')
    elif 'dopex' in domain: tags.append('dopex')
    elif 'alchemy' in domain or 'alchemysr' in domain: tags.append('alchemy')
    elif 'stellar' in domain: tags.append('stellar')
    elif 'sei' in domain: tags.append('sei')
    elif 'cosmos' in domain or 'gaia' in domain: tags.append('cosmos')
    elif 'lido' in domain: tags.append('lido')
    elif 'scroll' in domain: tags.append('scroll')
    elif 'stark' in domain or 'starkware' in domain: tags.append('starknet')
    elif 'bnb' in domain or 'binance' in domain: tags.append('bnb')
    elif '0x' in domain: tags.append('0x')
    elif 'aptos' in domain: tags.append('aptos')
    elif 'hummingbot' in domain: tags.append('hummingbot')
    elif 'pancake' in domain: tags.append('pancakeswap')
    elif 'liquity' in domain: tags.append('liquity')
    elif 'gekko' in domain: tags.append('gekko')
    elif 'galactic' in domain: tags.append('galacticcouncil')
    else: tags.append('defi-dev')
    
    tags_str = "ARRAY[" + ",".join(f"'{t}'" for t in tags) + "]"
    e_fn = fn.replace("'", "''")
    e_ln = ln.replace("'", "''")
    e_email = email.replace("'", "''")
    
    sql = f"""WITH ins AS (INSERT INTO people.people 
    (first_name, last_name, source, tags, status) 
    VALUES ('{e_fn}', '{e_ln}', 'crypto-scout', {tags_str}, 'new') 
    RETURNING id)
    INSERT INTO people.emails (person_id, email, source) 
    SELECT id, '{e_email}', 'crypto-scout' FROM ins 
    ON CONFLICT DO NOTHING;"""
    
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-c", sql],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result.returncode == 0 and "INSERT 0 1" in result.stdout

def is_proton_email(email):
    email_lower = email.lower()
    proton_domains = {"protonmail.com", "proton.me", "pm.me", "protonmail.ch"}
    for domain in proton_domains:
        if domain in email_lower:
            return True
    return False

def search_repos(query, per_page=10):
    """Search for repos using GitHub Search API"""
    url = f"https://api.github.com/search/repositories?q={query}&sort=stars&per_page={per_page}"
    stdout, stderr, rc = run_cmd(f"curl -sL -H 'Accept: application/vnd.github.v3+json' -H 'User-Agent: crypto-scout/1.0' {url}")
    if rc != 0:
        return []
    try:
        data = json.loads(stdout)
        return [repo['full_name'] for repo in data.get('items', [])]
    except:
        return []

def get_commits_atom(repo):
    """Get commit SHAs from Atom feed, trying both main and master branches"""
    for branch in ['main', 'master']:
        url = f"https://github.com/{repo}/commits/{branch}.atom"
        stdout, stderr, rc = run_cmd(f"curl -sL -m 15 {url}", timeout=20)
        if rc == 0 and stdout:
            # Extract SHA hashes from Atom feed
            shas = re.findall(r'/[0-9a-f]{40}', stdout)
            if shas:
                return [sha[1:] for sha in shas[:20]]  # Remove leading slash, limit to 20
    return []

def get_author_from_patch(repo, sha):
    """Get author email and name from .patch endpoint"""
    url = f"https://github.com/{repo}/commit/{sha}.patch"
    stdout, stderr, rc = run_cmd(f"curl -sL -m 10 {url}", timeout=15)
    if rc != 0:
        return None, None
    # Extract From: line
    for line in stdout.splitlines():
        if line.startswith('From:'):
            # Format: "From: Author Name <email@domain.com>"
            match = re.match(r'From: ([^<]+) <([^>]+)>', line.strip())
            if match:
                name = match.group(1).strip()
                email = match.group(2).strip()
                return name, email
    return None, None

def parse_author_name(name):
    """Parse git author name into (first, last) or None."""
    if not name or len(name) < 2:
        return None
    
    # Handle parenthetical before strict guards: "handle (Real Name)".
    m = re.match(r'^(\S+)\s+\((.+)\)\s*$', name)
    if m:
        inner_parts = m.group(2).strip().split()
        if len(inner_parts) >= 2:
            name = " ".join(inner_parts)

    # Strip trailing junior/senior/generation suffixes
    SUFFIX_TOKENS = {"jr", "sr", "ii", "iii", "iv", "v"}
    parts_raw = name.split()
    while parts_raw and parts_raw[-1].lower().rstrip('.') in SUFFIX_TOKENS:
        parts_raw = parts_raw[:-1]
    name = " ".join(parts_raw)
    
    # Strict real-name guards
    _toks = name.split()
    for _t in _toks:
        _tl = _t.lower().rstrip('.')
        if _tl in {"mr", "ms", "mrs", "dr", "prof", "miss", "sir",
                   "agent", "user", "lnky", "me0w", "unknown", "anonymous",
                   "nobody", "someone", "your", "name", "test", "ghost",
                   "void", "null", "none", "root"}:
            return None
        if re.search(r'\d', _t):
            return None
    if len(_toks) >= 2:
        if not _toks[0][0].isupper() or not _toks[-1][0].isupper():
            return None
    
    # Handle parenthetical: "handle (Real Name)"
    m = re.match(r'^(\S+)\s+\((.+)\)\s*$', name)
    if m:
        inner_parts = m.group(2).strip().split()
        if len(inner_parts) >= 2:
            return (inner_parts[0], inner_parts[-1])
    
    # Handle "Name | Company" format
    if '|' in name:
        left = name.split('|')[0].strip()
        if len(left.split()) >= 2:
            name = left
        else:
            return None
    
    parts = name.split()
    if len(parts) < 2:
        return None
    
    # Skip obvious bot/service accounts
    PSEUDO_WORDS = {
        "serumswap", "uniswap labs service", "service account", "bot", "ci",
        "ci/cd", "merge", "test", "chore", "docs", "fix", "build",
        "release", "deploy", "auto", "dependabot", "renovate",
        "codecov", "coveralls", "github-actions", "github action",
        "nft", "dex", "swap", "hodl", "moon", "satoshi",
        "defi", "web3", "blockchain", "admin", "noreply",
        "unknown", "anonymous", "root",
        "github-actions[bot]", "dependabot[bot]", "renovate[bot]",
    }
    name_lower = name.lower()
    name_words = set(name_lower.split())
    for pseudo in PSEUDO_WORDS:
        if pseudo in name_words:
            return None
        if ' ' in pseudo and pseudo in name_lower:
            return None
    
    first, last = parts[0], parts[-1]
    
    name_key = norm(f"{first} {last}")
    SKIP_NAMES = {
        "idea sermons", "just it", "kourin code", "yl way",
        "harbin kyang", "busy code", "unlock liberty", "zhanrnl github",
        "james niken", "memetic money", "eval exec", "bitcoin hodler",
        "unknown", "anonymous",
        "max power", "steve milk",
    }
    if name_key in SKIP_NAMES:
        return None
    
    # Reject org/company/role-keyword surnames
    ORG_KEYWORDS = {
        "labs", "lab", "ltd", "inc", "llc", "foundation", "protocol",
        "research", "capital", "ventures", "network", "dao", "service",
        "services", "validation", "validator", "staking", "node", "pool",
        "group", "ops", "deploy", "team", "engineering", "development",
    }
    if last.lower().rstrip('.') in ORG_KEYWORDS:
        return None
    
    # Require 2+ chars for last name (ProtonMail exception handled in caller)
    if len(last) < 2:
        return None
    
    # Reject single-char first names
    if len(first) < 2:
        return None
    
    return (first, last)

def main():
    start_time = time.time()
    print("=== Crypto Scout: Mid-size Repo Atom+.patch Technique v2 ===")
    
    # Step 1: Search for mid-size repos (star-range filter avoids scam repo contamination)
    queries = [
        "bitcoin stars:10..100",
        "ethereum stars:10..100", 
        "defi stars:10..100",
    ]
    
    all_repos = []
    for query in queries:
        print(f"  Searching: {query}")
        repos = search_repos(query)
        print(f"    Found {len(repos)} repos")
        all_repos.extend(repos)
    
    # Deduplicate repos
    unique_repos = list(dict.fromkeys(all_repos))  # Preserves order
    print(f"  Total unique repos: {len(unique_repos)}")
    
    # Step 2: Process each repo
    all_candidates = []
    processed_repos = 0
    for repo in unique_repos[:20]:  # Limit to 20 repos for speed
        print(f"  [PROCESS] {repo}...", end=" ", flush=True)
        
        # Get commit SHAs from Atom feed
        shas = get_commits_atom(repo)
        if not shas:
            print("no commits")
            continue
            
        # Get author info from .patch endpoints
        repo_candidates = []
        for sha in shas[:5]:  # Limit to 5 SHAs per repo for speed
            name, email = get_author_from_patch(repo, sha)
            if name and email and is_email_valid(email):
                parsed = parse_author_name(name)
                if parsed:
                    repo_candidates.append((parsed[0], parsed[1], email, name))
        
        if repo_candidates:
            print(f"OK ({len(repo_candidates)} authors)")
            all_candidates.extend(repo_candidates)
            processed_repos += 1
        else:
            print("no valid authors")
    
    elapsed = time.time() - start_time
    print(f"\\nStep 1-2 complete: {processed_repos} repos processed, {len(all_candidates)} valid candidates ({elapsed:.1f}s)")
    
    if not all_candidates:
        print("  No candidates found - exiting")
        return
    
    # Step 3: Targeted email dedup (preferred method - Sep 5, 2026)
    print("\\nStep 3: Targeted email dedup (checking only candidate emails)...")
    candidate_emails = [email.lower() for _, _, email, _ in all_candidates]
    # Build IN-list query, escaping single quotes
    escaped_emails = [email.replace("'", "''") for email in candidate_emails]
    if escaped_emails:
        in_list = "','".join(escaped_emails)
        query = f"SELECT lower(email) FROM people.emails WHERE lower(email) IN ('{in_list}');"
    else:
        query = "SELECT lower(email) FROM people.emails WHERE 1=0;"  # Empty result
    
    stdout, stderr, rc = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c {json.dumps(query)}")
    if rc != 0:
        print(f"  Failed to check emails: {stderr}")
        # Continue anyway - assume no duplicates if query fails
        existing_emails = set()
    else:
        existing_emails = set(line.strip() for line in stdout.splitlines() if line.strip())
    print(f"  Found {len(existing_emails)} existing emails among candidates")
    
    # Step 4: Deduplicate candidates by email (against DB)
    print("\\nStep 4: Cross-source email dedup...")
    deduped = []
    for fn, ln, email, orig_name in all_candidates:
        if email.lower() in existing_emails:
            continue
        deduped.append((fn, ln, email, orig_name))
    print(f"  {len(deduped)} after email dedup ({len(all_candidates) - len(deduped)} dupes removed)")
    
    # Deduplicate within filtered set
    seen = set()
    unique = []
    for fn, ln, email, orig in deduped:
        if email.lower() not in seen:
            seen.add(email.lower())
            unique.append((fn, ln, email, orig))
    print(f"  {len(unique)} after intra-dedup")
    
    if not unique:
        print("  No unique candidates after dedup - exiting")
        return
    
    # Step 5: Name collision check + filter
    print("\\nStep 5: Name collision check (point-lookup against ALL sources)...")
    final = []
    for fn, ln, email, orig in unique:
        if check_name_collision(fn, ln):
            print(f"  [COLLISION] {fn} {ln} already in DB — skip")
            continue
        final.append((fn, ln, email, orig))
    print(f"  {len(final)} after name collision check")
    
    # Deduplicate by name within final set (same person, multiple emails)
    seen_names = set()
    name_deduped = []
    for fn, ln, email, orig in final:
        name_key = norm(f"{fn} {ln}")
        if name_key in seen_names:
            print(f"  [DEDUP] {fn} {ln} — same person, multiple emails, keeping first")
            continue
        seen_names.add(name_key)
        name_deduped.append((fn, ln, email, orig))
    final = name_deduped
    print(f"  {len(final)} after name dedup within set")
    
    if not final:
        print("  No final candidates after deduplication - exiting")
        return
    
    # Step 6: Select up to 10 leads with ProtonMail priority + alphabet diversity
    print("\\nStep 6: Selecting up to 10 leads...")
    proton_leads = [u for u in final if is_proton_email(u[2])]
    regular_leads = [u for u in final if not is_proton_email(u[2])]
    
    selected = []
    selected.extend(proton_leads[:3])
    
    regular_sorted = sorted(regular_leads, key=lambda x: norm(x[1]))
    alphabet_buckets = {'a-e': [], 'f-j': [], 'k-o': [], 'p-t': [], 'u-z': []}
    for u in regular_sorted:
        key = norm(u[1])
        for r in alphabet_buckets:
            if key and key[0] in r:
                alphabet_buckets[r].append(u)
                break
    
    for r in ['a-e', 'f-j', 'k-o', 'p-t', 'u-z']:
        for u in alphabet_buckets[r][:2]:
            if len(selected) >= 10:
                break
            selected.append(u)
        if len(selected) >= 10:
            break
    
    if len(selected) < 10:
        for u in regular_leads:
            if u not in selected and len(selected) < 10:
                selected.append(u)
    
    selected = selected[:10]
    
    if len(selected) < 3:
        print(f"\\n  [WARNING] Only {len(selected)} candidates — dumping all for review")
        for fn, ln, email, orig in final:
            print(f"  -> {fn} {ln} | {email} | (orig: {orig})")
        if len(final) >= 3:
            selected = final[:10]
            print(f"  Using top {len(selected)} from final pool")
        else:
            print("  [FAILED] Not enough candidates.")
            return
    
    print(f"  Selected {len(selected)} leads:")
    for fn, ln, email, orig in selected:
        proton_tag = " [ProtonMail]" if is_proton_email(email) else ""
        print(f"  -> {fn} {ln} | {email} | (orig: {orig}){proton_tag}")
    
    # Step 7: Insert via CTE pattern
    print("\\nStep 7: Inserting via CTE atomic pattern...")
    verified = 0
    for fn, ln, email, orig in selected:
        if insert_lead(fn, ln, email):
            print(f"  [OK] {fn} {ln} -> inserted")
            verified += 1
        else:
            print(f"  [FAIL] {fn} {ln} | {email} -> insert failed")
    
    # Get final count
    stdout, stderr, rc = run_cmd("psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"SELECT count(*) FROM people.people WHERE source='crypto-scout';\"")
    if rc == 0:
        total = stdout.strip()
        print(f"\\n=== COMPLETE: {verified}/{len(selected)} verified, DB total crypto-scout: {total} ===")
    else:
        print(f"\\n=== COMPLETE: {verified}/{len(selected)} verified, failed to get final count ===")

if __name__ == "__main__":
    main()
