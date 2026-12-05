#!/usr/bin/env python3
"""
Crypto Scout - Fresh Repo Mining Cycle (v2)
Fixes: 
- Verify repos are public via curl HEAD before cloning
- Point-lookup name dedup instead of table-wide dump (avoids timeout)
- Broader repo list including repos verified public
"""
import subprocess
import os
import re
import unicodedata
import sys
import shutil
import time

TMP_DIR = "/tmp/cs_fresh_clone2"
os.makedirs(TMP_DIR, exist_ok=True)

# Broader repo list — only public repos that haven't been exhausted
# Mix of ecosystems the skill says to target: ecosystem apps, periphery, new L2s
REPOS = [
    # Balancer (worked already, but try related)
    "balancer/balancer-v2-monorepo",
    "balancer/balancer-v2-sd-vaults",
    "balancer/balancer-v2-mixers",
    # Aave ecosystem
    "aave/aave-v3-periphery",
    "aave/protocol-v2",
    "aave/protocol-v3",
    "aave/aave-address-book",
    # Compound ecosystem
    "compound-finance/compound-v3",
    "compound-finance/compound-js",
    # MakerDAO
    "makerdao/dss",
    "makerdao/dss-exec-lib",
    "makerdao/multicall",
    # Yearn — correct org name
    "yearn-finance/yvault-monorepo",
    "yearn-finance/yv-edge",
    # Convex — correct org
    "convex-finance/convex-contracts",
    "convex-finance/convex-protocol-libraries",
    # Frax
    "frax-finance/frax-solidity",
    "frax-finance/frax-v2",
    # Synthetix v3
    "synthetixio/synthetix-v3",
    # Curve — already partially mined but try periphery
    "curvefi/curve-dao-contracts",
    "curvefi/metanode",
    # Thales
    "thalesnetwork/thales-solidity-deps",
    "thalesnetwork/thales-v1-core",
    # Dopex
    "dopex-io/dopex-contracts-v2",
    # Lido related (not core which was done)
    "lidofinance/lido-cairo-implementation",
    "lidofinance/staking-pool-sdk",
    # Celo
    "celo-org/celo-monorepo",
    # Polygon ecosystem (not the auth-gated one)
    "maticnetwork/maticjs",
    "maticnetwork/pos-bridge",
    # Alchemy SDK
    "alchemysr/alchemy-sdk",
    # Chainlink (might be saturated, but try newer repos)
    "smartcontractkit/chainlink-py",
    "smartcontractkit/ocr2a",
    # RenVM
    "ren-project/renVM",
    # Zcash
    "zcashfoundation/zips",
    "zcash/zcash",
    # Near
    "near/nearcore",
    # Celestia
    "celestiaorg/celestia-node",
    "celestiaorg/tia-portal",
]

PSEUDO_WORDS = {
    "serumswap", "uniswap labs service", "service account", "bot", "ci",
    "ci/cd", "merge", "test", "chore", "docs", "fix", "build",
    "release", "deploy", "auto", "dependabot", "renovate",
    "codecov", "coveralls", "github-actions", "github action",
    "nft", "dex", "swap", "hodl", "moon", "satoshi",
    "defi", "web3", "blockchain", "admin", "noreply",
    "unknown", "anonymous", "root", "noreply", "noreply",
    "github-actions[bot]", "dependabot[bot]", "renovate[bot]",
}

SKIP_NAMES = {
    "idea sermons", "just it", "kourin code", "yl way",
    "harbin kyang", "busy code", "unlock liberty", "zhanrnl github",
    "james niken", "memetic money", "eval exec", "bitcoin hodler",
    "unknown", "anonymous",
}

PROTON_DOMAINS = {"protonmail.com", "proton.me", "pm.me", "protonmail.ch"}

# Bot/non-person email domains to filter
BOT_DOMAINS = {
    "actioncaller.com", "github.com", "users.noreply.github.com",
    "botbot.me", "automated", "bot", "noreply.com",
}


def norm(s):
    n = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    n = n.replace("'", "").replace(".", "").strip().lower()
    return n


def is_email_valid(email):
    if not email:
        return False
    email_lower = email.lower()
    if "noreply" in email_lower:
        return False
    if "github.com" in email_lower:
        return False
    if "mailinator" in email_lower:
        return False
    # Filter bot/non-person email domains
    domain = email_lower.split('@')[-1]
    for bot_dom in BOT_DOMAINS:
        if bot_dom in domain:
            return False
    if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email):
        return False
    return True


def is_proton_email(email):
    email_lower = email.lower()
    for domain in PROTON_DOMAINS:
        if domain in email_lower:
            return True
    return False


def check_repo_public(repo):
    """Check if a GitHub repo is public and accessible."""
    url = f"https://github.com/{repo}"
    try:
        result = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-m", "15",
             "-H", "User-Agent: crypto-scout/1.0", url],
            capture_output=True, text=True, timeout=20
        )
        code = result.stdout.strip()
        if code == "200":
            return True
        return False
    except:
        return False


def clone_repo(repo, depth=150):
    """Clone a repo and extract unique author email+name pairs."""
    repo_name = repo.replace('/', '_')
    clone_path = os.path.join(TMP_DIR, repo_name)

    if os.path.exists(clone_path):
        shutil.rmtree(clone_path)

    try:
        result = subprocess.run(
            ["git", "clone", "--depth", str(depth), "--quiet",
             f"https://github.com/{repo}.git", clone_path],
            capture_output=True, text=True, timeout=180
        )
        if result.returncode != 0:
            return None

        log_result = subprocess.run(
            ["git", "-C", clone_path, "log", "--format=%aN|%aE", "--all"],
            capture_output=True, text=True, timeout=60
        )

        authors = {}
        for line in log_result.stdout.strip().split('\n'):
            if '|' not in line:
                continue
            parts = line.rsplit('|', 1)
            name, email = parts[0].strip(), parts[1].strip()
            if is_email_valid(email) and name:
                if email not in authors:
                    authors[email] = name
                elif len(name) > len(authors[email]):
                    authors[email] = name

        return list(authors.items())
    except subprocess.TimeoutExpired:
        return None
    except Exception:
        return None
    finally:
        if os.path.exists(clone_path):
            shutil.rmtree(clone_path, ignore_errors=True)


def parse_author_name(name):
    """Parse git author name into (first, last) or None."""
    if not name or len(name) < 2:
        return None

    # Handle parenthetical: "handle (Real Name)"
    m = re.match(r'^(\S+)\s+\((.+)\)\s*$', name)
    if m:
        inner_parts = m.group(2).strip().split()
        if len(inner_parts) >= 2:
            return (inner_parts[0], inner_parts[-1])

    parts = name.split()
    if len(parts) < 2:
        return None

    # Skip obvious bot/service accounts — use word-boundary matching
    # to avoid substring false positives (e.g., "ci" matching "francisco")
    name_lower = name.lower()
    name_words = set(name_lower.split())
    for pseudo in PSEUDO_WORDS:
        if pseudo in name_words:
            return None
        if ' ' in pseudo and pseudo in name_lower:
            return None

    first, last = parts[0], parts[-1]

    name_key = norm(f"{first} {last}")
    if name_key in SKIP_NAMES:
        return None

    # Require 2+ chars for last name (ProtonMail exception handled in caller)
    if len(last) < 2:
        return None

    return (first, last)


def check_name_collision(fn, ln):
    """Point-lookup check against ALL sources for name collision."""
    query = f"SELECT 1 FROM people.people WHERE lower(first_name)=lower('{fn}') AND lower(last_name)=lower('{ln}') LIMIT 1;"
    try:
        result = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
             "-d", "people_unified", "-t", "-A", "-c", query],
            capture_output=True, text=True, timeout=15
        )
        return bool(result.stdout.strip())
    except:
        return False


def main():
    start_time = time.time()

    print("=== Crypto Scout: Fresh Repo Mining Cycle v2 ===")
    print(f"Target repos: {len(REPOS)}")
    print()

    # Step 1: Check repo visibility + clone
    all_candidates = []
    cloned_repos = 0
    for repo in REPOS:
        print(f"  [CHECK] {repo}...", end=" ", flush=True)
        if not check_repo_public(repo):
            print("private/404 — skip")
            continue

        print("public — cloning...", end=" ", flush=True)
        authors = clone_repo(repo)
        if authors is None:
            print("clone failed/timeout")
            continue

        # Parse names and filter — authors is list of (email, name) tuples
        parsed_count = 0
        for email, name in authors:
            parsed = parse_author_name(name)
            if parsed:
                all_candidates.append((parsed[0], parsed[1], email, name))
                parsed_count += 1

        print(f"OK ({len(authors)} authors, {parsed_count} valid names)")
        cloned_repos += 1

    elapsed = time.time() - start_time
    print(f"\nStep 1 complete: {cloned_repos} repos cloned, {len(all_candidates)} valid candidates ({elapsed:.1f}s)")

    # Step 2: Load existing emails from DB (cross-source dedup)
    print("\nStep 2: Loading existing emails from DB (all sources)...")
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c", "SELECT lower(email) FROM people.emails WHERE email IS NOT NULL GROUP BY lower(email);"],
        capture_output=True, text=True, timeout=600
    )
    existing_emails = set(line.strip() for line in result.stdout.split('\n') if line.strip())
    print(f"  Loaded {len(existing_emails)} existing emails from all sources")

    # Step 3: Deduplicate candidates by email (against DB)
    print("\nStep 3: Cross-source email dedup...")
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

    # Step 4: Name collision check + filter
    print("\nStep 4: Name collision check (point-lookup against ALL sources)...")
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

    # Step 5: Select 10 leads with alphabet diversity + ProtonMail priority
    print("\nStep 5: Selecting 10 leads...")
    proton_leads = [u for u in final if is_proton_email(u[2])]
    regular_leads = [u for u in final if not is_proton_email(u[2])]

    selected = []
    # Take ProtonMail leads first (high signal for crypto)
    selected.extend(proton_leads[:3])

    # Fill with regular leads, spread across alphabet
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

    # Fill any remaining slots
    if len(selected) < 10:
        for u in regular_leads:
            if u not in selected and len(selected) < 10:
                selected.append(u)

    selected = selected[:10]

    if len(selected) < 5:
        print(f"\n  [WARNING] Only {len(selected)} candidates — dumping all for review")
        for fn, ln, email, orig in final:
            print(f"  -> {fn} {ln} | {email} | (orig: {orig})")
        # If we have at least 3, still insert them
        if len(final) >= 3:
            selected = final[:10]
            print(f"  Using top {len(selected)} from final pool")
        else:
            print("  [FAILED] Not enough candidates. Dumping raw candidates:")
            for fn, ln, email, orig in all_candidates[:50]:
                print(f"  -> {fn} {ln} | {email} | (orig: {orig})")
            return

    print(f"  Selected {len(selected)} leads:")
    for fn, ln, email, orig in selected:
        proton_tag = " [ProtonMail]" if is_proton_email(email) else ""
        print(f"  -> {fn} {ln} | {email} | (orig: {orig}){proton_tag}")

    # Step 6: Insert via CTE pattern
    print("\nStep 6: Inserting via CTE atomic pattern...")
    blocks = []
    for fn, ln, email, orig in selected:
        tags = ['crypto']
        if is_proton_email(email):
            tags.append('privacy-conscious')
        # Add ecosystem tags based on email domain
        domain = email.split('@')[-1]
        if 'aave' in domain:
            tags.append('aave')
        elif 'balancer' in domain:
            tags.append('balancer')
        elif 'compound' in domain:
            tags.append('compound')
        elif 'maker' in domain or 'makerdao' in domain:
            tags.append('makerdao')
        elif 'yearn' in domain:
            tags.append('yearn')
        elif 'convex' in domain:
            tags.append('convex')
        elif 'frax' in domain:
            tags.append('frax')
        elif 'synthetix' in domain:
            tags.append('synthetix')
        elif 'curve' in domain:
            tags.append('curve')
        elif 'celo' in domain:
            tags.append('celo')
        elif 'polygon' in domain or 'matic' in domain:
            tags.append('polygon')
        elif 'zcash' in domain or 'z.cash' in domain:
            tags.append('zcash')
        elif 'near' in domain:
            tags.append('near')
        elif 'celestia' in domain:
            tags.append('celestia')
        elif 'chainlink' in domain or 'smartcontract' in domain:
            tags.append('chainlink')
        elif 'ren' in domain:
            tags.append('ren')
        elif 'thales' in domain:
            tags.append('thales')
        elif 'dopex' in domain:
            tags.append('dopex')
        elif 'alchemy' in domain:
            tags.append('alchemy')
        elif 'alchemysr' in domain:
            tags.append('alchemy')
        elif 'eth' in domain:
            tags.append('ethereum')
        else:
            tags.append('defi-dev')

        tags_str = "ARRAY[" + ",".join(f"'{t}'" for t in tags) + "]"
        e_fn = fn.replace("'", "''")
        e_ln = ln.replace("'", "''")
        e_email = email.replace("'", "''")
        block = (
            f"WITH ins AS (INSERT INTO people.people "
            f"(first_name, last_name, source, tags, status) "
            f"VALUES ('{e_fn}', '{e_ln}', 'crypto-scout', {tags_str}, 'new') "
            f"RETURNING id) "
            f"INSERT INTO people.emails (person_id, email, source) "
            f"SELECT id, '{e_email}', 'crypto-scout' FROM ins "
            f"ON CONFLICT DO NOTHING"
        )
        blocks.append(block)

    sql = ";\n".join(blocks) + ";"
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-c", sql],
        capture_output=True, text=True, timeout=60
    )
    print(f"  psql stdout: {result.stdout}")
    if result.stderr:
        print(f"  psql stderr: {result.stderr}")

    # Step 7: Verify
    print("\nStep 7: Verifying inserts...")
    verified = 0
    for fn, ln, email, orig in selected:
        e_fn = fn.replace("'", "''")
        e_ln = ln.replace("'", "''")
        e_email = email.replace("'", "''")
        result = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
             "-t", "-A", "-c",
             f"SELECT p.id, p.first_name, p.last_name, e.email FROM people.people p "
             f"JOIN people.emails e ON p.id = e.person_id "
             f"WHERE p.first_name='{e_fn}' AND p.last_name='{e_ln}' AND e.email='{e_email}' LIMIT 1;"],
            capture_output=True, text=True, timeout=15
        )
        if result.stdout.strip():
            print(f"  [OK] {fn} {ln} -> {result.stdout.strip()}")
            verified += 1
        else:
            print(f"  [MISS] {fn} {ln} | {email} (deduped or collision)")

    # Final count
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c",
         "SELECT COUNT(*) FROM people.people WHERE source='crypto-scout';"],
        capture_output=True, text=True, timeout=30
    )
    total = result.stdout.strip()

    elapsed = time.time() - start_time
    print(f"\n=== RESULTS ===")
    print(f"Repos checked: {len(REPOS)}, cloned: {cloned_repos}")
    print(f"Raw candidates: {len(all_candidates)}, after dedup: {len(final)}")
    print(f"Leads inserted: {verified}/{len(selected)}")
    print(f"Total crypto-scout people in DB: {total}")
    print(f"Time: {elapsed:.1f}s")


if __name__ == "__main__":
    main()
