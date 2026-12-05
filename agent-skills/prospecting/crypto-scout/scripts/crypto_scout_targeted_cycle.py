#!/usr/bin/env python3
"""
Crypto Scout - Targeted Fresh Repo Mining Cycle
Refined implementation of the proven GitHub commit harvesting approach.
Uses proven fresh repositories + rich remaining pools from skill references.
Run directly: python3 scripts/crypto_scout_targeted_cycle.py
"""
import subprocess
import os
import re
import unicodedata
import sys
import shutil
import time

TMP_DIR = "/tmp/cs_fresh_targeted"
os.makedirs(TMP_DIR, exist_ok=True)

# PROVEN fresh repos from Aug 29 fresh cycle + rich remaining pools
REPOS = [
    # Aug 29 fresh cycle repos (14 leads from 9 repos)
    "hummingbot/hummingbot",
    "stellar/stellar-core",
    "near/nearcore",
    "galacticcouncil/galacticcouncil",
    "askmike/gekko",
    "balancer/balancer-v2-monorepo",
    "pancakeswap/pancake-swap-core",
    "liquity/dev",
    "irnb/irnb",
    
    # Rich remaining pools (bnb-bsc, 0x-protocol, aptos-core)
    "bnb-chain/bsc",
    "0xProject/protocol",
    "aptos-labs/aptos-core",
    
    # Additional proven accessible
    "zcash/zcash",
    "cosmos/gaia",
    "lidofinance/lido-dao",
    "scroll-tech/scroll",
    "starkware-libs/starkgate-contracts",
    "curvefi/curve-contract",
    "consensys/evm-dafny",
    "consensys/surya",
    "aave/aave-v3-core",
    
    # Other promising
    "celestiaorg/celestia-app",
    "sei-protocol/sei-chain",
    "strangelove-ventures/horcrux",
    "cosmwasm/cosmwasm",
    "neutron-org/neutron",

    # NEW verified public repos (Aug 29 additional sweep)
    # Verified via curl -sL that 301 redirects resolve to 200
    "paritytech/polkadot-sdk",
    "polkadot-js/apps",
    "trustwallet/wallet-core",
    "cardano-foundation/cardano-wallet",
    "zondax/ledger-cosmos",
    "Algorand/go-algorand",
    "LedgerHQ/ledgerjs",
    "bitcoinknots/bitcoin",
    "dfinity/ic",
    "argotorg/solidity",
    "IntersectMBO/cardano-node",
    "XRPLF/xrpl.js",

    # Rust Bitcoin ecosystem (largely unmined — Aug 31 saturation mitigation)
    "rust-bitcoin/rust-bitcoin",
    "lightningdevkit/rust-lightning",
    "lightningnetwork/lnd",
    "Blockstream/electrs",

    # Cosmos app chains (largely unmined)
    "osmosis-labs/osmosis",
    "CosmosContracts/juno",
    "akash-network/node",
    "evmos/evmos",

    # Fresh unmined pools (added Aug 31 #2 — JS/TS + alt-L1 ecosystems)
    "bitcoinjs/bitcoinjs-lib",
    "ethers-io/ethers.js",
    "web3/web3.js",
    "ethereum/web3.py",
    "ethereum/consensus-specs",
    "monero-project/monero",
    "zcash/halo2",
    "dogecoin/dogecoin",
    "litecoin-project/litecoin",
    "cosmos/ibc-go",

    # Pre-2017 real-email pools (added Aug 31 #3 — highest unmined real-name yield)
    # peercoin (421), vertcoin (605), namecoin (43), dashpay/dash (15)
    "peercoin/peercoin",
    "vertcoin/vertcoin",
    "namecoin/namecoin",
    "dashpay/dash",
]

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

SKIP_NAMES = {
    "idea sermons", "just it", "kourin code", "yl way",
    "harbin kyang", "busy code", "unlock liberty", "zhanrnl github",
    "james niken", "memetic money", "eval exec", "bitcoin hodler",
    "unknown", "anonymous",
    "max power", "steve milk",  # joke/pseudonym names (Aug 31 #4 cycle)
}

# Org/company/role keywords that must NEVER be a surname or bare name token.
# Catches "Alex | Interchain Labs" -> "Alex Labs", "Chill Validation",
# "DevOps Service", and validator/staking/node org names (Sep 1 #2, 2026).
ORG_KEYWORDS = {
    "labs", "lab", "ltd", "inc", "llc", "foundation", "protocol",
    "research", "capital", "ventures", "network", "dao", "service",
    "services", "validation", "validator", "staking", "node", "pool",
    "group", "ops", "deploy", "team", "engineering", "development",
}

PROTON_DOMAINS = {"protonmail.com", "proton.me", "pm.me", "protonmail.ch"}

BOT_DOMAINS = {
    "actioncaller.com", "github.com", "users.noreply.github.com",
    "botbot.me", "automated", "bot", "noreply.com",
}

ROLE_PREFIXES = {
    "admin", "info", "support", "sales", "noreply", "no-reply",
    "donotreply", "bot", "help", "webmaster", "postmaster",
    "hostmaster", "hello", "kontakt", "contact", "comments",
    "team", "hi", "mail", "enquiries", "inquiries"
}

LOW_SIGNAL_DOMAINS = {
    "88.com", "foxmail.com", "qq.com", "126.com", "163.com",
    "sina.com", "sohu.com", "yeah.net", "live.cn"
}

# Corporate/placeholder commit emails (low-signal, not personal outreach targets)
CORPORATE_DOMAINS = {
    "google.com", "example.com", "example.org", "test.com",
    "microsoft.com", "apple.com", "amazon.com", "facebook.com",
    "meta.com", "ibm.com", "oracle.com", "intel.com",
}


def norm(s):
    n = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    n = n.replace("'", "").replace(".", "").strip().lower()
    return n


def is_email_valid(email):
    """Strict email validation - fixes Aug 28 .lan/.local bug."""
    if not email:
        return False
    email_lower = email.lower()
    
    # Filter role-based prefixes at START of local-part
    local_part = email_lower.split('@')[0]
    for prefix in ROLE_PREFIXES:
        if local_part.startswith(prefix + "@") or local_part == prefix:
            return False
        if local_part.startswith(prefix + ".") or local_part.startswith(prefix + "_") or local_part.startswith(prefix + "-"):
            return False
    
    # Reject privacy-placeholder local-parts — authors who set their git email
    # to a fake/obfuscated value like "github.com@esuza.com" (local-part is
    # literally "github.com") to hide their real address (Sep 1 #3).
    if 'github' in local_part or 'noreply' in local_part or 'no-reply' in local_part:
        return False

    # Filter bot/non-person email domains
    domain = email_lower.split('@')[-1]
    for bot_dom in BOT_DOMAINS:
        if bot_dom in domain:
            return False
    for low_dom in LOW_SIGNAL_DOMAINS:
        if domain.endswith(low_dom):
            return False

    for corp_dom in CORPORATE_DOMAINS:
        if domain == corp_dom or domain.endswith('.' + corp_dom):
            return False
    
    # Filter .local, .lan, .internal, .test TLDs (Aug 28 bug fix)
    if domain.endswith(('.local', '.lan', '.internal', '.test', '.example', '.localhost')):
        return False

    # Reject org-like email domains that signal a service/validator/org rather
    # than a personal inbox (e.g. *validation*, *validator*, *staking*) (Sep 1 #2)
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
            ["curl", "-sL", "-o", "/dev/null", "-w", "%{http_code}", "-m", "15",
             "-H", "User-Agent: crypto-scout/1.0", url],
            capture_output=True, text=True, timeout=20
        )
        code = result.stdout.strip()
        return code == "200"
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


SUFFIX_TOKENS = {"jr", "sr", "ii", "iii", "iv", "v"}


def parse_author_name(name):
    """Parse git author name into (first, last) or None."""
    if not name or len(name) < 2:
        return None

    # Strip trailing junior/senior/generation suffixes (Aug 31 bug fix):
    # "Eric Shaw Jr" -> "Eric Shaw"; "Fabian H jr." -> "Fabian H".
    # Prevents last_name from becoming a bare suffix token ("Jr", "jr.", etc.)
    parts_raw = name.split()
    while parts_raw and parts_raw[-1].lower().rstrip('.') in SUFFIX_TOKENS:
        parts_raw = parts_raw[:-1]
    name = " ".join(parts_raw)

    # Strict real-name guards (Aug 31 #2): reject handles, titles, leetspeak,
    # lowercase names, and generic/anonymous tokens before first/last split.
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

    # Handle "Name | Company" format (Aug 31 #4): the right-hand segment is a
    # company/project/org, not a surname. Keep only the left segment; require
    # it to contain a real first+last name (2+ tokens) or reject the row.
    if '|' in name:
        left = name.split('|')[0].strip()
        if len(left.split()) >= 2:
            name = left
        else:
            return None

    parts = name.split()
    if len(parts) < 2:
        return None

    # Skip obvious bot/service accounts - word-boundary matching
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

    # Reject org/company/role-keyword surnames ("Alex Labs", "Chill Validation",
    # "DevOps Service") — these are org/role names, not real people (Sep 1 #2).
    if last.lower().rstrip('.') in ORG_KEYWORDS:
        return None

    # Require 2+ chars for last name (ProtonMail exception handled in caller)
    if len(last) < 2:
        return None

    # Reject single-char first names (bare initials like "R Broadley" from
    # "R E Broadley") — no full given name, useless for outreach (Sep 1 #3).
    if len(first) < 2:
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

    print("=== Crypto Scout: Targeted Fresh Repo Cycle ===")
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

    # Step 5: Select up to 10 leads with ProtonMail priority + alphabet diversity
    print("\nStep 5: Selecting up to 10 leads...")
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
        print(f"\n  [WARNING] Only {len(selected)} candidates — dumping all for review")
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

    # Step 6: Insert via CTE pattern
    print("\nStep 6: Inserting via CTE atomic pattern...")
    blocks = []
    for fn, ln, email, orig in selected:
        tags = ['crypto', 'github']
        if is_proton_email(email):
            tags.append('privacy-conscious')
        domain = email.split('@')[-1]
        # Ecosystem tagging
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

    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c", "SELECT count(*) FROM people.people WHERE source='crypto-scout';"],
        capture_output=True, text=True, timeout=15
    )
    total = result.stdout.strip()
    print(f"\n=== COMPLETE: {verified}/{len(selected)} verified, DB total crypto-scout: {total} ===")

if __name__ == "__main__":
    main()