#!/usr/bin/env python3
"""
crypto-scout: Git clone + commit extraction + IN-clause dedup + batch insert.

Replaces ad-hoc shell pipelines with a single deterministic script.
Idempotent re-runs (caller passes same email list = same candidates).

Usage:
    python3 scripts/crypto_scout_cycle.py            # extract + dedup + write SQL
    python3 scripts/crypto_scout_cycle.py --apply   # also execute the SQL
"""
import subprocess
import re
import json
import sys
from pathlib import Path

# ---- Config (proven Aug 28, update as repos retire) ----
WORK_DIR = Path("/tmp/crypto-scout")
REPOS = [
    ("Uniswap/v3-core",                "DeFi DEX"),
    ("ethereum/solidity",              "smart contracts"),
    ("makerdao/dss",                   "DeFi CDP"),
    ("aave/aave-v3-core",              "DeFi lending"),
    ("compound-finance/compound-protocol", "DeFi lending"),
    ("cosmos/cosmos-sdk",              "L1 blockchain"),
    ("ethereum/go-ethereum",           "Ethereum client"),
    # Proven Aug 28 list (non-auth-gated):
    ("lidofinance/lido-dao",           "Lido DAO"),
    ("scroll-tech/evm-dafny",          "EVM verification"),
    ("crytic/surya",                   "Solidity analysis"),
    ("curvefi/curve-contract",         "Curve DEX"),
    ("gaia-pipeline/gaia",             "Cosmos tooling"),
]
# Auth-gated (DO NOT ATTEMPT): eigenlayer/eigenlayer-contracts, sui/sui, icp,
# injective-protocol/injective-core, linea-protocol/linea, polygon-org/polygon-solidity,
# synthetixio/synthetix, optimism/optimism, arbitrumone/nitro

BLOCKED_EMAIL_DOMAINS = (
    'noreply.github.com', 'users.noreply.github.com', '.local', 'oraclevcn.com',
    'qq.com', '163.com', '189.cn', 'foxmail.com', 'sina.com', '88.com', 'naver.com',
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
    return True


def is_valid_name(first: str, last: str) -> bool:
    if len(first) < 2 or len(last) < 2:
        return False
    if first.lower() in BLOCKED_LAST or last.lower() in BLOCKED_LAST:
        return False
    if first.isupper() or last.isupper() or first.islower() or last.islower():
        return False
    return True


def clone_repos():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    for repo, _ in REPOS:
        target = WORK_DIR / (repo.replace('/', '__') + '.git')
        if target.exists():
            print(f"[skip] {repo} (exists)")
            continue
        print(f"[clone] {repo} ...")
        try:
            subprocess.run(
                ["git", "clone", "--depth", "200", "--bare",
                 f"https://github.com/{repo}.git", str(target)],
                capture_output=True, text=True, timeout=120,
            )
        except Exception as e:
            print(f"  ERROR: {e}")


def extract_leads():
    leads = []
    seen_emails = set()
    seen_names = set()
    for repo, topic in REPOS:
        repo_path = WORK_DIR / (repo.replace('/', '__') + '.git')
        if not repo_path.exists():
            print(f"[miss] {repo}")
            continue
        result = subprocess.run(
            ["git", "-C", str(repo_path), "log", "--all", "-n", "200",
             "--format=%an|%ae"],
            capture_output=True, text=True, timeout=60,
        )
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
            leads.append({
                "first_name": first, "last_name": last,
                "email": author_email, "repo": repo,
                "topic": topic, "raw_name": author_name,
            })
    return leads


def dedup_against_db(leads):
    """IN-clause dedup (works on >2M rows, <2s)."""
    emails = [l["email"] for l in leads]
    em_sql = "','".join(emails)
    r1 = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", "people_unified", "-t", "-A", "-c",
         f"SELECT lower(email) FROM people.emails WHERE lower(email) IN ('{em_sql}');"],
        capture_output=True, text=True, timeout=60,
    )
    existing_emails = set(e.strip() for e in r1.stdout.strip().split("\n") if e.strip())

    name_clauses = " OR ".join(
        f"(lower(first_name)='{l['first_name'].lower()}' AND lower(last_name)='{l['last_name'].lower()}')"
        for l in leads
    )
    r2 = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", "people_unified", "-t", "-A", "-c",
         f"SELECT lower(first_name)||' '||lower(last_name) FROM people.people WHERE {name_clauses};"],
        capture_output=True, text=True, timeout=60,
    )
    existing_names = set(n.strip() for n in r2.stdout.strip().split("\n") if n.strip())

    return [
        l for l in leads
        if l["email"] not in existing_emails
        and f"{l['first_name'].lower()} {l['last_name'].lower()}" not in existing_names
    ]


def build_batch_sql(leads, out_path="/tmp/crypto_batch.sql"):
    parts = ["BEGIN;"]
    for l in leads:
        fn = l["first_name"].replace("'", "''")
        ln = l["last_name"].replace("'", "''")
        repo = l["repo"].replace("'", "''")
        raw = l["raw_name"].replace("'", "''")
        extra = (f"json_build_object('repo', '{repo}', 'topic', '{l['topic']}', "
                 f"'raw_name', '{raw}')")
        parts.append(
            f"INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data)\n"
            f"VALUES ('{fn}', '{ln}', 'crypto-scout', ARRAY['crypto'], 'new', {extra});"
        )
        parts.append(
            f"INSERT INTO people.emails (person_id, email, source)\n"
            f"SELECT id, '{l['email']}', 'crypto-scout' FROM people.people\n"
            f"WHERE first_name='{fn}' AND last_name='{ln}' AND source='crypto-scout'\n"
            f"ORDER BY id DESC LIMIT 1\n"
            f"ON CONFLICT DO NOTHING;"
        )
    parts.append("COMMIT;")
    Path(out_path).write_text("\n".join(parts))
    return out_path


def main():
    clone_repos()
    leads = extract_leads()
    print(f"raw: {len(leads)}")
    leads = dedup_against_db(leads)
    print(f"net: {len(leads)}")
    if not leads:
        sys.exit(0)
    sql_path = build_batch_sql(leads)
    print(f"SQL: {sql_path}")
    if "--apply" in sys.argv:
        subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
             "-d", "people_unified", "-f", sql_path],
            check=True,
        )


if __name__ == "__main__":
    main()
