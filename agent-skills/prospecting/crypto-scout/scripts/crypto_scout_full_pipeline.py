#!/usr/bin/env python3
"""
Crypto Scout - Full Pipeline Script (Aug 29 v2)
Clone → Extract → Dedup → Insert all-in-one.

Usage:
  python3 crypto_scout_full_pipeline.py

Implements all 6 pitfalls fixes from references/aug29-v2-cycle-pitfalls.md.
Target repos: ecosystem apps built ON top of major chains (not core protocol repos
which are already saturated).

Pre-flight: terminate idle PG connections:
  psql -h /var/run/postgresql -U successbrian -d people_unified -c \\
    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='successbrian' AND pid != pg_backend_pid() AND state='idle';"
"""
import subprocess, os, re, unicodedata, sys, shutil, time

TMP_DIR = "/tmp/cs_full_pipeline"
os.makedirs(TMP_DIR, exist_ok=True)

# Fresh/unmined repos: ecosystem apps built ON major chains (not core protocol repos which are saturated)
# These repositories were verified productive in cycle tested on Aug 29, 2026
REPOS = [
    # Web3 interaction
    "ethereum/web3.py",
    # Lodestar (Eth2 client)
    "ChainSafe/lodestar",
    # Cardano wallet
    "cardano-foundation/cardano-wallet",
    # Polkadot JS apps
    "polkadot-js/apps",
    # Trust Wallet core
    "trustwallet/wallet-core",
    # Cosmos SDK ledger support
    "zondax/ledger-cosmos",
    # Rust Bitcoin
    "rust-bitcoin/rust-bitcoin",
    # Binance Smart Chain
    "bnb-chain/bsc",
]

# Auth-gated repos — DO NOT ATTEMPT
AUTH_GATED = {
    "eigenlayer/eigenlayer-contracts", "sui/sui", "icp",
    "injective-protocol/injective-core", "linea-protocol/linea",
    "polygon-org/polygon-solidity", "synthetixio/synthetix",
    "optimism/optimism", "arbitrumone/nitro",
    "uniswap/uniswap-v4-periphery", "helix-bridge/helix-contracts",
    "Stride-Labs/stride", "jup-ag/jup-ag-smartconfig",
    "raydium-io/raydium-core", "orca-so/orca-sdk",
    "marinade-finance/marinade-validator-packages",
    "saber-developer/saber", "frax-finance/frax-solidity",
    "frax-finance/frax-v2", "yearn-finance/yvault-monorepo",
    "yearn-finance/yv-edge", "convex-finance/convex-contracts",
    "convex-finance/convex-protocol-libraries",
    "thalesnetwork/thales-solidity-deps",
    "thalesnetwork/thales-v1-core",
    "dopex-io/dopex-contracts-v2",
}

# Bot/non-person email domains and TLDs
BOT_DOMAINS = {
    "actioncaller.com", "github.com", "users.noreply.github.com",
    "botbot.me", "noreply.com",
    # Local network domains — unreachable (skill pitfall ref)
    "lan", "local",
    # Chinese / low-signal free providers (zero name correlation)
    "88.com", "foxmail.com", "163.com", "qq.com", "189.cn", "sina.com", "naver.com",
    # Role-based prefixes
    "admin", "info", "contact", "support", "hello", "webmaster",
}

PROTON_DOMAINS = {"protonmail.com", "proton.me", "pm.me", "protonmail.ch"}

# Word-level pseudonym words (matched against set(name.split()), not substring)
PSEUDO_WORDS = {
    "serumswap", "uniswap", "labs", "service", "account", "ci", "cd",
    "merge", "test", "chore", "docs", "fix", "build", "release",
    "deploy", "auto", "dependabot", "renovate", "codecov",
    "coveralls", "github-actions", "nft", "dex", "swap", "hodl",
    "moon", "satoshi", "defi", "web3", "blockchain", "admin",
    "noreply", "unknown", "anonymous", "root",
    "github-actions[bot]", "dependabot[bot]", "renovate[bot]",
}

SKIP_NAMES = {
    "idea sermons", "just it", "kourin code", "yl way",
    "harbin kyang", "busy code", "unlock liberty", "zhanrnl github",
    "james niken", "memetic money", "eval exec", "bitcoin hodler",
    "unknown", "anonymous",
}

def norm(s):
    """NFKD normalize + strip apostrophes/periods → lowercase ASCII."""
    n = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    return n.replace("'", "").replace(".", "").strip().lower()

def is_email_valid(email):
    if not email: return False
    el = email.lower()
    if "noreply" in el: return False
    if "github.com" in el: return False
    if "mailinator" in el: return False
    # Split into local-part and domain
    if '@' not in el: return False
    local_part, domain = el.split('@', 1)
    # Check for role-based prefixes in local-part
    role_prefixes = {"admin", "info", "contact", "support", "hello", "webmaster"}
    if local_part in role_prefixes:
        return False
    # Check for local network TLDs (.lan, .local, .home) - unreachable
    if domain.endswith('.lan') or domain.endswith('.local') or domain.endswith('.home'):
        return False
    # Check bot/non-person domains (Chinese free email, etc.)
    bot_domains = {
        "actioncaller.com", "github.com", "users.noreply.github.com",
        "botbot.me", "noreply.com", "88.com", "foxmail.com", "163.com",
        "qq.com", "189.cn", "sina.com", "naver.com"
    }
    for bot_dom in bot_domains:
        if domain.endswith(bot_dom):
            return False
    # Final regex check
        if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email):
            return False
    return True

def is_proton_email(email):
    el = email.lower()
    for d in PROTON_DOMAINS:
        if d in el: return True
    return False

def check_repo_public(repo):
    """Pre-flight visibility check — saves ~5s per private/404 repo."""
    url = f"https://github.com/{repo}"
    try:
        result = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-m", "15",
             "-H", "User-Agent: crypto-scout/1.0", url],
            capture_output=True, text=True, timeout=20
        )
        return result.stdout.strip() == "200"
    except:
        return False

def clone_repo(repo, depth=150):
    """Clone repo, return list of (email, name) tuples from git log."""
    clone_path = os.path.join(TMP_DIR, repo.replace('/', '_'))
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
        log = subprocess.run(
            ["git", "-C", clone_path, "log", "--format=%aN|%aE", "--all"],
            capture_output=True, text=True, timeout=60
        )
        authors = {}
        for line in log.stdout.strip().split('\n'):
            if '|' not in line: continue
            name, email = line.rsplit('|', 1)
            name, email = name.strip(), email.strip()
            if is_email_valid(email) and name:
                if email not in authors or len(name) > len(authors[email]):
                    authors[email] = name
        return list(authors.items())  # [(email, name), ...]
    except:
        return None
    finally:
        if os.path.exists(clone_path):
            shutil.rmtree(clone_path, ignore_errors=True)

def parse_author_name(name):
    """Parse git author name → (first, last) or None.
    Handles parenthetical: 'handle (Real Name)' → (Real, Name)."""
    if not name or len(name) < 2: return None
    # Parenthetical display name
    m = re.match(r'^(\S+)\s+\((.+)\)\s*$', name)
    if m:
        parts = m.group(2).strip().split()
        if len(parts) >= 2:
            return (parts[0], parts[-1])
    parts = name.split()
    if len(parts) < 2: return None
    # Word-boundary pseudonym check (NOT substring — see pitfall #2)
    name_lower = name.lower()
    name_words = set(name_lower.split())
    for pseudo in PSEUDO_WORDS:
        if pseudo in name_words: return None
        if ' ' in pseudo and pseudo in name_lower: return None
    first, last = parts[0], parts[-1]
    if norm(f"{first} {last}") in SKIP_NAMES: return None
    if len(last) < 2: return None
    return (first, last)

def check_name_collision(fn, ln):
    """Point-lookup against ALL sources — avoids full-table timeout."""
    q = f"SELECT 1 FROM people.people WHERE lower(first_name)=lower('{fn}') AND lower(last_name)=lower('{ln}') LIMIT 1;"
    try:
        r = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
             "-d", "people_unified", "-t", "-A", "-c", q],
            capture_output=True, text=True, timeout=15
        )
        return bool(r.stdout.strip())
    except:
        return False

def main():
    t0 = time.time()
    print("=== Crypto Scout Full Pipeline (Aug 29 v2) ===")

    # Step 1: Clone + extract
    candidates = []
    cloned = 0
    for repo in REPOS:
        if repo in AUTH_GATED:
            continue
        print(f"  [CHECK] {repo}...", end=" ", flush=True)
        if not check_repo_public(repo):
            print("private/404 — skip")
            continue
        print("public — clone...", end=" ", flush=True)
        authors = clone_repo(repo)
        if authors is None:
            print("failed")
            continue
        cnt = 0
        for email, name in authors:  # NOTE: (email, name) — pitfall #1
            parsed = parse_author_name(name)
            if parsed:
                candidates.append((parsed[0], parsed[1], email, name))
                cnt += 1
        print(f"OK ({len(authors)} authors, {cnt} valid)")
        cloned += 1

    print(f"\nStep 1: {cloned} repos cloned, {len(candidates)} candidates")

    # Step 2: Cross-source email dedup
    print("Step 2: Cross-source email dedup...")
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c", "SELECT lower(email) FROM people.emails WHERE email IS NOT NULL GROUP BY lower(email);"],
        capture_output=True, text=True, timeout=600
    )
    existing_emails = set(l.strip() for l in r.stdout.split('\n') if l.strip())
    print(f"  {len(existing_emails)} existing emails loaded")
    deduped = [c for c in candidates if c[2].lower() not in existing_emails]
    print(f"  {len(deduped)} after email dedup")

    # Intra-dedup
    seen = set()
    unique = []
    for fn, ln, email, orig in deduped:
        if email.lower() not in seen:
            seen.add(email.lower())
            unique.append((fn, ln, email, orig))

    # Step 3: Name collision check (point-lookup)
    print("Step 3: Name collision check (point-lookup)...")
    final = []
    for fn, ln, email, orig in unique:
        if check_name_collision(fn, ln):
            continue
        final.append((fn, ln, email, orig))
    print(f"  {len(final)} after collision check")

    # Name-level dedup within set (pitfall #5)
    seen_names = set()
    name_deduped = []
    for fn, ln, email, orig in final:
        nk = norm(f"{fn} {ln}")
        if nk in seen_names: continue
        seen_names.add(nk)
        name_deduped.append((fn, ln, email, orig))
    final = name_deduped
    print(f"  {len(final)} after name dedup")

    # Step 4: Select 10 with alphabet diversity + ProtonMail priority
    proton = [u for u in final if is_proton_email(u[2])]
    regular = sorted([u for u in final if not is_proton_email(u[2])], key=lambda x: norm(x[1]))

    selected = list(proton[:3])
    buckets = {'a-e': [], 'f-j': [], 'k-o': [], 'p-t': [], 'u-z': []}
    for u in regular:
        k = norm(u[1])
        if k and k[0] in ''.join(buckets.keys()).replace('-', ''):
            for r in buckets:
                if k[0] in r:
                    buckets[r].append(u)
                    break
    for r in buckets:
        for u in buckets[r][:2]:
            if len(selected) >= 10: break
            selected.append(u)
        if len(selected) >= 10: break
    if len(selected) < 10:
        for u in regular:
            if u not in selected and len(selected) < 10:
                selected.append(u)
    selected = selected[:10]

    if len(selected) < 3:
        print(f"[FAILED] Only {len(selected)} candidates")
        return

    print(f"\nSelected {len(selected)} leads:")
    for fn, ln, email, orig in selected:
        tag = " [ProtonMail]" if is_proton_email(email) else ""
        print(f"  {fn} {ln} | {email} | (orig: {orig}){tag}")

    # Step 5: Insert via CTE pattern
    print("\nStep 5: Inserting...")
    blocks = []
    for fn, ln, email, orig in selected:
        tags = ['crypto']
        domain = email.split('@')[-1]
        if is_proton_email(email): tags.append('privacy-conscious')
        if 'aave' in domain: tags.append('aave')
        elif 'balancer' in domain: tags.append('balancer')
        elif 'zcash' in domain or 'z.cash' in domain: tags.append('zcash')
        elif 'near' in domain: tags.append('near')
        elif 'celo' in domain: tags.append('celo')
        elif 'compound' in domain: tags.append('compound')
        elif 'synthetix' in domain: tags.append('synthetix')
        elif 'curve' in domain: tags.append('curve')
        elif 'celestia' in domain: tags.append('celestia')
        else: tags.append('defi-dev')
        tags_str = "ARRAY[" + ",".join(f"'{t}'" for t in tags) + "]"  # pitfall #3
        e_fn = fn.replace("'", "''")
        e_ln = ln.replace("'", "''")
        e_em = email.replace("'", "''")
        blocks.append(
            f"WITH ins AS (INSERT INTO people.people "
            f"(first_name, last_name, source, tags, status) "
            f"VALUES ('{e_fn}', '{e_ln}', 'crypto-scout', {tags_str}, 'new') "
            f"RETURNING id) "
            f"INSERT INTO people.emails (person_id, email, source) "
            f"SELECT id, '{e_em}', 'crypto-scout' FROM ins ON CONFLICT DO NOTHING"
        )
    sql = ";\n".join(blocks) + ";"
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-c", sql],
        capture_output=True, text=True, timeout=60
    )
    print(f"  {r.stdout}")
    if r.stderr: print(f"  stderr: {r.stderr}")

    # Step 6: Verify
    print("\nStep 6: Verifying...")
    verified = 0
    for fn, ln, email, orig in selected:
        e_fn = fn.replace("'", "''")
        e_ln = ln.replace("'", "''")
        e_em = email.replace("'", "''")
        r = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
             "-t", "-A", "-c",
             f"SELECT p.id FROM people.people p JOIN people.emails e ON p.id=e.person_id WHERE p.first_name='{e_fn}' AND p.last_name='{e_ln}' AND e.email='{e_em}' LIMIT 1;"],
            capture_output=True, text=True, timeout=15
        )
        if r.stdout.strip():
            print(f"  [OK] {fn} {ln} -> id={r.stdout.strip()}")
            verified += 1
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c", "SELECT COUNT(*) FROM people.people WHERE source='crypto-scout';"],
        capture_output=True, text=True, timeout=30
    )
    print(f"\n=== DONE: {verified}/{len(selected)} verified | Total crypto-scout: {r.stdout.strip()} | {time.time()-t0:.1f}s ===")

if __name__ == "__main__":
    main()
