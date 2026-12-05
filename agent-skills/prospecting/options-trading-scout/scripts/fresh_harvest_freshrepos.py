#!/usr/bin/env python3
"""Fresh-repo options-trading-scout harvest — cron-mode (clone-broken) variant.

Use this when `git clone` is unavailable in cron/non-interactive mode
(`could not read Username for 'https://github.com': terminal prompts disabled`)
and the standard search angles are saturated from prior cycles.

Key properties (captured Aug 28 2026, cycle 101):
- **Clones via GitHub commits API** (per_page=100, paginated 1-2 pages) — no TTY,
  no credential prompt. per_page=100 + pagination recovers lead authors that a
  single 30-commit fetch (extract_authors_from_commits default in options_scout_improved.py)
  misses on high-author repos.
- **Reuses drain_netnew_reserves filters via importlib** (the SKILL.md line-330 design
  claim that options_scout_improved.py does NOT actually honor — improved.py DUPLICATES
  is_valid_email/normalize_name/is_repo_relevant, so filter edits never propagate.
  This script imports the canonical copies instead).
- Feeds a clean netnew JSON straight into `python3 drain_netnew_reserves.py <json> <cap>`.

See references/fresh-cycle-a2026-notes.md for the full cycle report + verified inserts.
"""
import json, os, sys, time, urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D  # canonical filter reuse (single source of truth)

SOURCE = "options-scout"
OUT_JSON = "/tmp/options_scout_freshrepos_netnew.json"
GH = "https://api.github.com"

# --- Configure per cycle. These are FRESH repos NOT mined in cycles 1-100.
# Rotate: prefer under-mined high-star quant/options repos, DeFi options protocols,
# and broker-SDK ecosystems. Always re-check emails against the DB (drain does this).
TARGET_REPOS = [
    # Fresh high-star under-mined repos — cycle 103 saturation fix
    # Tastytrade SDK ecosystem (cycle 103: 42% yield in cycle 100)
    "tastyware/tastytrade",                              # Tastytrade SDK core
    "tastytrade/tastytrade-sdk-python",                  # Python SDK
    "tastyware/tastytrade-cli",                          # CLI
    "ferdousbhai/tasty-agent",                          # AI agent using tastytrade
    # Fresh high-star quant/options repos
    "Lumiwealth/lumibot",                               # 2,001★ AI trading agents + options
    "goldspanlabs/optopsy",                             # 1,463★ options backtesting
    "rburkholder/trade-frame",                          # 674★ C++17 options framework
    # Large contributor repos — use commits API per_page=100
    "jesse-ai/jesse",                                   # 12,000★+ trading bot with options
    "quantconnect/Lean",                                # 14,000★+ algorithmic trading engine
    # Retained: may still have fresh contributors from less-scouted angles
    "nuglifeleoji/Options-Analytics-Agent",              # 640★ LangGraph options agent
    "khakhasshi/OptionWorkstation",                      # 91★ options replay + vol analytics
]
# Fresh fallback search angles (GitHub search API, ~7 req/min unauthenticated)
# Cycle 103 recommends these fresh angles — current SEARCH_ANGLES are saturated
SEARCH_ANGLES = [
    "options trading bot language:python",
    "options analytics platform",
    "deribit options api",
    "tastytrade strategy",
    "ibkr options api",
    "alpaca options",
    "gamma exposure streamlit",
]


def gh_get(url):
    import subprocess
    r = subprocess.run(["curl", "-s", "--max-time", "20",
                        "-H", "Accept: application/vnd.github+json", url],
                       capture_output=True, text=True, timeout=25)
    try:
        return json.loads(r.stdout.strip())
    except Exception:
        return {}


def repo_meta(full):
    d = gh_get(f"{GH}/repos/{full}")
    if isinstance(d, dict) and d.get("message"):
        return None
    return {"full_name": d.get("full_name", full), "name": d.get("name", ""),
            "stars": d.get("stargazers_count", 0), "desc": d.get("description") or ""}


def harvest_repo(full, meta, candidates, seen_emails):
    """Commits API per_page=100, 1-2 pages -> (name, email), validated + deduped in-run."""
    desc = meta["desc"] if meta else ""
    for page in range(1, 3):  # up to 200 latest commits
        data = gh_get(f"{GH}/repos/{full}/commits?per_page=100&page={page}")
        time.sleep(1)
        if isinstance(data, dict) and data.get("message"):
            if "rate limit" in data.get("message", "").lower():
                print(f"  rate-limited on {full}, stopping pages"); break
            continue
        if not isinstance(data, list) or not data:
            break
        for c in data:
            a = c.get("commit", {}).get("author", {})
            name = (a.get("name") or "").strip()
            email = (a.get("email") or "").strip().lower()
            if not name or not email or "@" not in email or not D.is_valid_email(email):
                continue
            if " " not in name:  # single-token handle -> recover from email
                rec = D.recover_name_from_email(name, email)
                if rec != name:
                    name = rec
            norm = D.normalize_name(name, email)
            if norm is None or not D.is_repo_relevant(meta["name"] if meta else full, email, desc):
                continue
            if email in seen_emails:
                continue
            seen_emails.add(email)
            candidates.append({"name": norm, "email": email, "repo": full,
                               "stars": meta["stars"] if meta else 0, "description": desc})
        if len(data) < 100:
            break


def search_repos(query, candidates, seen_emails, seen_repos, max_pages=2):
    for page in range(1, max_pages + 1):
        url = f"{GH}/search/repositories?q={urllib.parse.quote_plus(query)}&sort=stars&order=desc&per_page=10&page={page}"
        data = gh_get(url)
        time.sleep(8)  # unauthenticated search ~7/min
        items = data.get("items", []) if isinstance(data, dict) else []
        if not items:
            break
        for it in items:
            full = it["full_name"]
            if full in seen_repos:
                continue
            seen_repos.add(full)
            if it.get("stargazers_count", 0) < 5:
                continue
            meta = {"full_name": full, "name": it["name"], "stars": it["stargazers_count"],
                    "desc": it.get("description") or ""}
            harvest_repo(full, meta, candidates, seen_emails)
        if len(candidates) >= 40:
            break


def main():
    print(f"fresh_harvest_freshrepos — {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    candidates = []
    seen_emails = set()
    seen_repos = set()

    print("=== TARGETED FRESH REPOS ===")
    for full in TARGET_REPOS:
        meta = repo_meta(full)
        if not meta:
            print(f"  {full}: not found"); time.sleep(2); continue
        print(f"  {full} ({meta['stars']}★)", flush=True)
        harvest_repo(full, meta, candidates, seen_emails)

    print("\n=== FALLBACK SEARCH ANGLES ===")
    for q in SEARCH_ANGLES:
        print(f"  '{q}'", flush=True)
        search_repos(q, candidates, seen_emails, seen_repos)
        if len(candidates) >= 40:
            break

    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)
    print(f"\nraw={len(candidates)} -> {OUT_JSON}")
    print("Next:  python3 drain_netnew_reserves.py", OUT_JSON, "20")


if __name__ == "__main__":
    main()
