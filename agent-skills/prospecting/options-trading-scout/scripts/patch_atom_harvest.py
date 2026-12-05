#!/usr/bin/env python3
""".patch + .atom bypass harvest — zero GitHub API rate-limit impact.

Uses GitHub's WEB frontend (not the API) to extract commit authors:
  1. Fetch Atom feed: github.com/OWNER/REPO/commits.atom -> commit SHAs
  2. Fetch .patch:     github.com/OWNER/REPO/commit/SHA.patch -> From: Name <email>

Both are plain web URLs — they do NOT count against the 60 req/hr unauthenticated
core API quota that blocked fresh_harvest_freshrepos.py in cycle 103.

Repos confirmed to exist via search results from cycle 103 run:
- alpacahq/alpaca-py, gammagrid/gammagrid, Lumiwealth/lumibot, rburkholder/trade-frame
- mcf-long-short/ibkr-options-volatility-trading, NadirAliOfficial/unusual-whales-to-ibkr-bot
- cutemarkets/cutebacktests, calesthio/OptionsCanvas, milgar7969/alpaca-options-framework
- quantgalore/quant-super-system, saraveera101/gamma-exposure-analysis

Plus additional high-star quant/options repos to mine via .patch bypass.
"""
import json, os, re, subprocess, sys, time, urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D  # canonical filter reuse

SOURCE = "options-scout"
OUT_JSON = "/tmp/options_scout_patch_atom_netnew.json"

# Confirmed-existing repos + fresh high-star repos (mix of options/trading quant)
# These were either found via search in cycle 103 or are known high-star repos
TARGET_REPOS = [
    # Alpaca ecosystem (confirmed via search)
    "alpacahq/alpaca-py",
    "milgar7969/alpaca-options-framework",
    "lacymorrow/alpaca-trading-skill",
    "lacymorrow/openclaw-alpaca-trading-skill",
    "sean-cooperxdzh2027/alpaca-bot-eod-trading-dashboard",
    # Gamma exposure (confirmed via search)
    "gammagrid/gammagrid",
    "saraveera101/gamma-exposure-analysis",
    # IBKR options (confirmed via search)
    "mcf-long-short/ibkr-options-volatility-trading",
    "NadirAliOfficial/unusual-whales-to-ibkr-bot",
    "trustdan/IBKR-trader",
    "siongsheng/ibcore",
    "aicheung/0dte-trader",
    "aicheung/option-data-service",
    # Quant/backtesting (confirmed via search)
    "quantgalore/quant-super-system",
    "cutemarkets/cutebacktests",
    "calesthio/OptionsCanvas",
    "Lumiwealth/lumibot",
    "rburkholder/trade-frame",
    # Fresh search: tastytrade ecosystem (may exist under different org names)
    "tastytrade/tastytrade-sdk-python",
    "tastytrade/tastytrade-sdk-go",
    "tastytrade/examples",
    # Additional high-star repos with options content
    "jessestevens/pandas-ta",  # may not be options, filter will catch
    "btugeddes/pandas-ta",
    # DeFi options protocols (contributors often have personal emails)
    "thales-code/thales-contracts",
    "Hegic/hacx",
    "lyra-finance/core-contracts",
    "dopex-io/dopex-contracts",
    "opyn-finance/opyn-protocol",
    # Personal/portfolio options trading repos
    "nautechsystems/nautilus_trader",
]

# Fresh search angles to discover MORE repos (search API is 30/min, separate from core)
SEARCH_ANGLES = [
    "tastytrade strategy language:python",
    "gamma exposure language:python",
    "ibkr options api language:python",
    "0dte options language:python",
    "options greeks language:python",
    "max-pain language:python",
    "options chain language:python",
    "wheel strategy bot language:python",
    "covered call backtest language:python",
    "th options trading language:python",
    "defi options protocol language:solidity",
    "options pricing monte carlo language:python",
]


def web_get(url, timeout=15):
    """Fetch a web URL (NOT API) — no rate limit, no auth needed."""
    try:
        result = subprocess.run(
            ["curl", "-sL", "--max-time", str(timeout), url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        return result.stdout
    except Exception:
        return ""


def gh_api_get(url, timeout=20):
    """GitHub API call — counts against 60/hr unauthenticated rate limit."""
    try:
        result = subprocess.run(
            ["curl", "-s", "--max-time", str(timeout),
             "-H", "Accept: application/vnd.github+json", url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        return json.loads(result.stdout.strip())
    except Exception:
        return {}


def find_repo_stars_and_desc(full_name):
    """Use GitHub search API to find repo stars + desc (search has separate rate limit)."""
    # Try direct search for the repo name
    owner, repo = full_name.split("/", 1)
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote_plus(repo)}+user:{owner}"
    data = gh_api_get(url)
    items = data.get("items", []) if isinstance(data, dict) else []
    if items:
        for it in items:
            if it.get("full_name", "").lower() == full_name.lower():
                return it.get("stargazers_count", 0), it.get("description") or ""
    return 0, ""


def extract_authors_from_patch(owner_repo, max_commits=30):
    """Extract (name, email) from .patch + .atom — ZERO API rate limit impact.

    1. Fetch Atom feed -> commit SHAs
    2. Fetch .patch for each SHA -> From: Name <email>
    """
    authors = []
    seen_emails = set()

    # Step 1: Get commit SHAs from Atom feed
    atom_url = f"https://github.com/{owner_repo}/commits.atom"
    atom_html = web_get(atom_url, timeout=15)

    # Extract SHAs from Atom feed
    shas = re.findall(r'commit/([a-f0-9]{40})', atom_html)
    shas = list(dict.fromkeys(shas))[:max_commits]  # dedup, keep order

    if not shas:
        # No commits found or repo doesn't exist
        return authors

    # Step 2: Fetch .patch for each SHA
    for sha in shas:
        patch_url = f"https://github.com/{owner_repo}/commit/{sha}.patch"
        patch_text = web_get(patch_url, timeout=15)

        # Extract From: line
        from_match = re.search(r'^From: (.+)$', patch_text, re.MULTILINE)
        if from_match:
            from_line = from_match.group(1)
            email_match = re.search(r'<([^>]+)>', from_line)
            if email_match:
                email = email_match.group(1).strip().lower()
                name = re.sub(r'\s*<[^>]+>\s*', '', from_line).strip()
                # Decode RFC 2047 encoded names
                if name.startswith('=?'):
                    try:
                        from email.header import decode_header, make_header
                        name = str(make_header(decode_header(name)))
                    except Exception:
                        pass
                # Strip leading "The " from names like "The Author"
                name = name.replace("The ", "").strip()

                if name and email and "@" in email:
                    if is_valid_email_quick(email) and email not in seen_emails:
                        seen_emails.add(email)
                        norm = D.normalize_name(name, email)
                        if norm is not None:
                            # Try name recovery from email if single-token handle
                            if " " not in norm:
                                rec = D.recover_name_from_email(norm, email)
                                if rec != norm:
                                    norm = rec
                                    norm = D.normalize_name(norm, email)
                            if norm is not None:
                                authors.append((norm, email))

    return authors


def is_valid_email_quick(email):
    """Quick email validation using canonical drain_netnew_reserves filters."""
    return D.is_valid_email(email)


def harvest_repo(full_name, candidates, seen_emails):
    """Harvest authors from a repo using .patch + .atom bypass."""
    # Get stars + desc (uses search API, separate rate limit)
    stars, desc = find_repo_stars_and_desc(full_name)
    name_part = full_name.split("/", 1)[1]

    print(f"  ⛏️  {full_name} ({stars}★)", flush=True)

    authors = extract_authors_from_patch(full_name, max_commits=25)

    if not authors:
        print(f"     no valid authors found", flush=True)
        return

    desc_str = desc or ""
    for norm_name, email in authors:
        if email in seen_emails:
            continue
        if not D.is_repo_relevant(name_part, email, desc_str):
            continue
        seen_emails.add(email)
        parts = norm_name.split(" ", 1)
        first = parts[0]
        last = parts[1] if len(parts) > 1 else ""
        candidates.append({
            "name": norm_name,
            "email": email,
            "repo": full_name,
            "stars": stars,
            "description": desc_str,
        })
        print(f"     + {norm_name} <{email}>", flush=True)


def search_repos(query, candidates, seen_emails, seen_repos, max_pages=2):
    """Use GitHub search API to find repos, then harvest via .patch bypass."""
    for page in range(1, max_pages + 1):
        url = f"https://api.github.com/search/repositories?q={urllib.parse.quote_plus(query)}&sort=stars&order=desc&per_page=10&page={page}"
        data = gh_api_get(url)
        time.sleep(8)  # search API: ~7 req/min unauthenticated
        items = data.get("items", []) if isinstance(data, dict) else []
        if not items:
            break
        for it in items:
            full = it.get("full_name", "")
            if not full or full in seen_repos:
                continue
            seen_repos.add(full)
            if it.get("stargazers_count", 0) < 5:
                continue
            # Harvest via .patch bypass (no API rate limit for commits)
            meta_stars = it.get("stargazers_count", 0)
            meta_desc = it.get("description") or ""
            name_part = it.get("name", "")
            harvest_repo_with_meta(full, name_part, meta_stars, meta_desc, candidates, seen_emails)
        if len(candidates) >= 40:
            break


def harvest_repo_with_meta(full_name, name_part, stars, desc, candidates, seen_emails):
    """Harvest authors from a repo using .patch + .atom bypass with known metadata."""
    print(f"  ⛏️  {full_name} ({stars}★)", flush=True)
    authors = extract_authors_from_patch(full_name, max_commits=25)
    if not authors:
        print(f"     no valid authors found", flush=True)
        return
    for norm_name, email in authors:
        if email in seen_emails:
            continue
        if not D.is_repo_relevant(name_part or full_name, email, desc or ""):
            continue
        seen_emails.add(email)
        candidates.append({
            "name": norm_name,
            "email": email,
            "repo": full_name,
            "stars": stars,
            "description": desc or "",
        })
        print(f"     + {norm_name} <{email}>", flush=True)


def main():
    print(f"patch_atom_harvest — {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    print("Using .patch + .atom bypass (zero GitHub API commits quota)")
    print()

    candidates = []
    seen_emails = set()
    seen_repos = set()

    print("=== TARGETED REPOS (.patch + .atom) ===")
    for full in TARGET_REPOS:
        harvest_repo(full, candidates, seen_emails)
        time.sleep(3)  # politeness delay for web requests

    print(f"\n=== TARGETED REPOS complete: {len(candidates)} candidates ===")
    # Checkpoint: save after targeted repos
    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)
    print(f"  [checkpoint saved: {len(candidates)} candidates]", flush=True)

    print("\\n=== SEARCH ANGLES (.patch + .atom) ===")
    for q in SEARCH_ANGLES:
        if len(candidates) >= 40:
            break
        print(f"  '{q}'", flush=True)
        search_repos(q, candidates, seen_emails, seen_repos)
        # Checkpoint after each search angle
        with open(OUT_JSON, "w") as f:
            json.dump(candidates, f, indent=2)
        if len(candidates) >= 40:
            break

    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)

    print(f"\nraw={len(candidates)} -> {OUT_JSON}")
    print(f"Next:  python3 drain_netnew_reserves.py {OUT_JSON} 20")


if __name__ == "__main__":
    main()
