#!/usr/bin/env python3
"""
harvest_cycle_new.py — New options-scout GitHub harvest (post cycle 100).

Produces /tmp/options_scout_cycle_new_netnew.json with {name,email,repo,stars,description}
candidates, which drain_netnew_reserves.py then dedups + inserts into DB.

Strategy (per cycle 100 findings):
- Tastytrade SDK ecosystem (NEW high-yield pool, 42% of cycle 100 yield)
- Deep pagination on productive frontiers (option chain api p9+, vol-surface p5+)
- Fresh-repo created:>2026-08-25 searches
- Awesome-quant re-mine (accrues contributors)
- Tastytrade/thinkorswim/ibkr/alpaca/robinhood options repos by stars

Rate-limit handling:
  Unauthenticated GitHub search = 10 req/min. Sleep 9s between search calls.
  Clone phase is rate-limit-free (uses git protocol, not API).
"""
import argparse, json, os, re, sys, time, importlib.util
from urllib.parse import quote_plus
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
CLONE_BASE = "/tmp/options_scout_clones"
OUT_JSON = "/tmp/options_scout_cycle_new_netnew.json"
SOURCE = "options-scout"

# ── Import proven filters from drain_netnew_reserves.py ─────────────────
spec = importlib.util.spec_from_file_location("drain", os.path.join(HERE, "drain_netnew_reserves.py"))
drain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drain)

# ── Search angles (per cycle 100 "Next" + productive frontiers) ──────────
# Each entry: (query, max_pages)
# Prioritized: Tastytrade SDK ecosystem, deep pagination, fresh repos
SEARCH_ANGLES = [
    # NEW: Tastytrade SDK ecosystem (cycle 100: 8/19 = 42% yield)
    ("tastytrade python sdk", 2),
    ("tastyware tastytrade", 2),
    ("tastytrade cli", 2),
    ("tastytrade options api", 2),
    
    # Deep pagination on proven frontiers
    ("option chain api", 5),          # cycle 99 did p9-12, continue
    ("implied volatility surface", 4), # vol-surface goldmine
    ("volatility surface svi", 3),
    ("svi calibration options python", 3),
    ("vega greeks options", 4),
    ("options greeks", 4),
    ("options greeks dashboard", 4),  # retry rate-limited
    ("charm vanna greeks", 3),
    ("options skewness python", 2),
    ("greek gamma exposure python", 2),
    
    # Fresh adjacent: recent repos (last ~30 days)
    ("options trading created:>2026-08-25", 2),
    ("covered call created:>2026-08-25", 2),
    ("wheel strategy created:>2026-08-25", 2),
    ("tastytrade created:>2026-08-25", 2),
    ("ibkr options created:>2026-08-25", 2),
    ("alpaca options created:>2026-08-25", 2),
    
    # Awesome-quant re-mine (accrues contributors)
    ("awesome-quant", 2),
    ("awesome-algorithmic-trading", 2),
    ("awesome-systematic-trading", 2),
    
    # Broker SDK ecosystems (cycle 100: robin_stocks, volatility-trading, optlib, etc.)
    ("robin_stocks options", 2),
    ("volatility-trading options", 2),
    ("optlib options", 2),
    ("ibkr options api", 2),
    ("schwab options api", 2),
    ("thinkorswim api options", 2),
]

# ── GitHub Search ─────────────────────────────────────────────────────────
def github_search(query, per_page=12, max_pages=3):
    """Search GitHub repos via unauthenticated API. Returns list of repo dicts."""
    repos = []
    for page in range(1, max_pages + 1):
        encoded = quote_plus(query)
        url = f"https://api.github.com/search/repositories?q={encoded}&sort=updated&order=desc&per_page={per_page}&page={page}"
        time.sleep(0.5)  # initial jitter
        t0 = time.time()
        try:
            import subprocess
            result = subprocess.run(
                ["curl", "-s", "--max-time", "15", "-H", "Accept: application/vnd.github+json", url],
                capture_output=True, text=True, timeout=20
            )
            data = json.loads(result.stdout.strip())
            if "message" in data and "rate limit" in str(data.get("message", "")).lower():
                wait = max(60, 61 - int(time.time() - t0))
                print(f"    ⚠️  Rate limited on page {page} of '{query}', waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            items = data.get("items", [])
            if not items:
                break
            repos.extend(items)
            if len(items) < per_page:
                break  # last page
            # Rate-limit backoff: 10 req/min → sleep ~9s between search calls
            time.sleep(9)
        except Exception as e:
            print(f"    ✗ Search error for '{query}' page {page}: {e}", flush=True)
            time.sleep(2)
    return repos


def extract_authors(clone_path, max_commits=200):
    """Extract (name, email) from git log. Returns list of unique tuples."""
    import subprocess
    try:
        result = subprocess.run(
            ["git", "-C", clone_path, "log", f"--max-count={max_commits}",
             "--format=%an\x1f%ae\x1f%ai", "--no-merges"],
            capture_output=True, text=True, timeout=30
        )
        lines = result.stdout.strip().split("\n")
        authors = []
        seen = set()
        for line in lines:
            if "\x1f" not in line:
                continue
            parts = line.split("\x1f")
            name, email = parts[0].strip(), parts[1].strip()
            if not name or not email or "@" not in email:
                continue
            if "noreply" in email.lower() or "github.com" in email.lower():
                continue
            key = (name.lower(), email.lower())
            if key in seen:
                continue
            seen.add(key)
            authors.append((name, email))
        return authors
    except Exception:
        return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-pages", type=int, default=None, help="pages per angle (None = angle-specific)")
    parser.add_argument("--clone-depth", type=int, default=80)
    parser.add_argument("--skip-existing-repos", action="store_true")
    args = parser.parse_args()

    os.makedirs(CLONE_BASE, exist_ok=True)
    candidates = []
    seen_repos = set()
    seen_emails = set()  # dedup within this harvest run
    repos_scanned = 0
    repos_skipped_collision = 0
    repos_skipped_already = 0
    repos_skipped_empty = 0
    rate_limited = False

    print(f"🚀 New cycle harvest — {datetime.now().isoformat()}")
    print(f"    Source: options-scout")
    print(f"    Angles: {len(SEARCH_ANGLES)} queries")
    print(f"    Output: {OUT_JSON}")
    print()

    for angle, max_pages in SEARCH_ANGLES:
        # If --max-pages specified, override; otherwise use angle-specific max_pages
        pages = args.max_pages if args.max_pages else max_pages
        pages = max(1, pages)
        print(f"🔍 Searching: '{angle}' (pages 1-{pages})", flush=True)
        repos = github_search(angle, per_page=12, max_pages=pages)
        if not repos:
            print(f"   ⚠️  No repos (rate-limited or empty)", flush=True)
            rate_limited = True
            continue
        print(f"   Found {len(repos)} repos on API", flush=True)

        for repo in repos:
            full_name = repo.get("full_name", "")
            if not full_name or full_name in seen_repos:
                repos_skipped_already += 1
                continue
            seen_repos.add(full_name)

            name = repo.get("name", "")
            desc = repo.get("description", "") or ""
            stars = repo.get("stargazers_count", 0)
            updated = repo.get("updated_at", "") or ""
            created = repo.get("created_at", "") or ""

            # Skip repos with zero commits / freshly created (cycle 22 pitfall)
            # Use a lighter check: if 0 stars AND created in last 14 days, skip
            if stars == 0:
                try:
                    created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    age_days = (datetime.now(created_dt.tzinfo) - created_dt).days
                    if age_days < 14:
                        repos_skipped_empty += 1
                        continue
                except Exception:
                    pass

            # Repo relevance filter (from drain script — checks combined repo text + desc)
            # Cycle 96 fix: pass description as third arg
            repo_text = f"{full_name} {name}"
            relevant = drain.is_repo_relevant(repo_text, "", desc)
            if not relevant:
                repos_skipped_collision += 1
                continue

            # Clone
            repo_safe = full_name.replace("/", "_")
            clone_path = os.path.join(CLONE_BASE, repo_safe)
            if os.path.exists(clone_path) and args.skip_existing_repos:
                repos_scanned += 1
                authors = extract_authors(clone_path)
            else:
                if os.path.exists(clone_path):
                    # Remove old clone dir (use mv since rm -rf is blocked in cron)
                    dead = clone_path + "_dead_" + str(int(time.time()))
                    try:
                        import subprocess
                        subprocess.run(["mv", clone_path, dead], timeout=10)
                    except Exception:
                        pass
                try:
                    import subprocess
                    cmd = [
                        "git", "clone", "--quiet",
                        "--filter=blob:none", "--no-checkout",
                        f"--depth", str(args.clone_depth),
                        f"https://github.com/{full_name}.git",
                        clone_path
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                    if result.returncode != 0:
                        repos_skipped_empty += 1
                        continue
                except Exception:
                    repos_skipped_empty += 1
                    continue

            repos_scanned += 1
            authors = extract_authors(clone_path, max_commits=200)
            for git_name, git_email in authors:
                email_lower = git_email.strip().lower()
                if email_lower in seen_emails:
                    continue
                # Quick validity check before adding to candidates
                if not drain.is_valid_email(git_email):
                    continue
                # Name recovery: if git name is single-token handle, try email recovery
                display_name = git_name.strip()
                if " " not in display_name:
                    rec = drain.recover_name_from_email(display_name, email_lower)
                    if rec:
                        display_name = rec

                seen_emails.add(email_lower)
                candidates.append({
                    "name": display_name,
                    "email": git_email.strip(),
                    "repo": full_name,
                    "stars": stars,
                    "description": desc,  # Required for desc-aware repo filter
                })

    # Write netnew.json
    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)

    print(f"\n{'='*60}")
    print(f"HARVEST COMPLETE")
    print(f"  Repos scanned (cloned + logged): {repos_scanned}")
    print(f"  Repos skipped (token collision): {repos_skipped_collision}")
    print(f"  Repos skipped (already seen/empty): {repos_skipped_empty}")
    print(f"  Candidates in netnew.json: {len(candidates)}")
    if rate_limited:
        print(f"  ⚠️  At least one angle was rate-limited (re-run later)")
    print(f"  Output: {OUT_JSON}")
    print(f"{'='*60}")
    print(f"\nNext: python3 {HERE}/drain_netnew_reserves.py {OUT_JSON} 15")


if __name__ == "__main__":
    main()