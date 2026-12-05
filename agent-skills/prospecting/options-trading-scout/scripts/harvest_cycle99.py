#!/usr/bin/env python3
"""
harvest_cycle99.py — Cycle 99 options-scout GitHub harvest.

YouTube API v3 quota EXHAUSTED (429, consumer project 478323558736).
Pivot: GitHub deep harvest on fresh repos (created:>2026-08-26) +
deeper pagination (p9+) on the option-chain-api frontier +
awesome-quant re-mine (accrues contributors fastest — cycle 34).

Produces /tmp/options_scout_cycle99_netnew.json
Next: python3 drain_netnew_reserves.py /tmp/options_scout_cycle99_netnew.json 15
"""
import argparse, json, os, re, sys, time, importlib.util
from urllib.parse import quote_plus
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
CLONE_BASE = "/tmp/options_scout_clones"
OUT_JSON = "/tmp/options_scout_cycle99_netnew.json"
SOURCE = "options-scout"

# Import proven filters from drain_netnew_reserves.py
spec = importlib.util.spec_from_file_location("drain", os.path.join(HERE, "drain_netnew_reserves.py"))
drain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drain)

# ── Cycle 99 search angles ──────────────────────────────────────────────────
# Priority 1: FRESH repos (created since cycle 98) — YouTube quota exhausted
# Priority 2: deep pagination (p9+) on the most productive remaining frontier
# Priority 3: awesome-quant re-mine (accrues contributors — cycle 34)
SEARCH_ANGLES = [
    # Fresh repos — created in last ~3 days (new since cycle 98)
    ("implied volatility surface created:>2026-08-25", 1),
    ("options greeks dashboard created:>2026-08-25", 1),
    ("option chain api created:>2026-08-25", 1),
    ("volatility surface svi created:>2026-08-25", 1),
    ("greek gamma exposure python created:>2026-08-25", 1),
    ("vega greeks options created:>2026-08-25", 1),
    ("options skewness python created:>2026-08-25", 1),
    # Deep pagination on option chain api frontier (cycle 98: 72 repos p3-8)
    ("option chain api", 12),   # p1-12, skip p1-8 (already mined by cycle 98)
    # Re-mine awesome-quant (accrues contributors — cycle 34 finding)
    ("awesome-quant", 1),
]

# ── GitHub Search ───────────────────────────────────────────────────────────
def github_search(query, per_page=12, max_pages=3, start_page=1):
    """Search GitHub repos via unauthenticated API. Returns list of repo dicts."""
    repos = []
    for page in range(start_page, max_pages + 1):
        encoded = quote_plus(query)
        url = f"https://api.github.com/search/repositories?q={encoded}&sort=updated&order=desc&per_page={per_page}&page={page}"
        time.sleep(0.5)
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
                break
            time.sleep(9)  # 10 req/min unauthenticated → sleep ~9s between search calls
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
             "--format=%an%x1f%ae%x1f%ai", "--no-merges"],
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
    parser.add_argument("--clone-depth", type=int, default=80)
    parser.add_argument("--skip-existing-repos", action="store_true")
    parser.add_argument("--max-pages", type=int, default=None,
                        help="Override max_pages for ALL angles (use for quick test)")
    args = parser.parse_args()

    os.makedirs(CLONE_BASE, exist_ok=True)
    candidates = []
    seen_repos = set()
    seen_emails = set()
    repos_scanned = 0
    repos_skipped_collision = 0
    repos_skipped_already = 0
    repos_skipped_empty = 0
    rate_limited = False

    print(f"🚀 Cycle 99 harvest — {datetime.now().isoformat()}")
    print(f"    Source: options-scout")
    print(f"    Angles: {len(SEARCH_ANGLES)} queries")
    print(f"    Output: {OUT_JSON}")
    print()

    for angle, max_pages in SEARCH_ANGLES:
        pages = args.max_pages if args.max_pages else max_pages
        pages = max(1, pages)
        # For "option chain api" deep pagination, skip already-mined p1-8
        start_page = 1
        if angle == "option chain api" and not "created:" in angle:
            start_page = 9  # cycle 98 mined p1-8
        print(f"🔍 Searching: '{angle}' (pages {start_page}-{pages})", flush=True)
        repos = github_search(angle, per_page=12, max_pages=pages, start_page=start_page)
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
            created = repo.get("created_at", "") or ""

            # Skip zero-commit repos (created <14 days ago + 0 stars — cycle 22 pitfall)
            if stars == 0:
                try:
                    created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    age_days = (datetime.now(created_dt.tzinfo) - created_dt).days
                    if age_days < 14:
                        repos_skipped_empty += 1
                        continue
                except Exception:
                    pass

            # Repo relevance filter (description-aware — cycle 96 fix)
            repo_text = f"{full_name} {name}"
            relevant = drain.is_repo_relevant(repo_text, "", desc)
            if not relevant:
                repos_skipped_collision += 1
                continue

            repo_safe = full_name.replace("/", "_")
            clone_path = os.path.join(CLONE_BASE, repo_safe)
            if os.path.exists(clone_path) and args.skip_existing_repos:
                repos_scanned += 1
                authors = extract_authors(clone_path)
            else:
                if os.path.exists(clone_path):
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
                if not drain.is_valid_email(git_email):
                    continue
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
                    "description": desc,
                })

    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)

    print(f"\n{'='*60}")
    print(f"HARVEST COMPLETE")
    print(f"  Repos scanned (cloned + logged): {repos_scanned}")
    print(f"  Repos skipped (token collision): {repos_skipped_collision}")
    print(f"  Repos skipped (already/empty): {repos_skipped_empty}")
    print(f"  Candidates in netnew.json: {len(candidates)}")
    print(f"  Output: {OUT_JSON}")
    if rate_limited:
        print(f"  ⚠️  At least one angle was rate-limited (re-run later)")
    print(f"{'='*60}")
    print(f"\nNext: python3 {HERE}/drain_netnew_reserves.py {OUT_JSON} 15")

if __name__ == "__main__":
    main()
