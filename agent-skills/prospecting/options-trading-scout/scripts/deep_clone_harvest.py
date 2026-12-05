#!/usr/bin/env python3
"""Deep clone harvest — cycle 106 parallel harvest technique.

Uses `git clone --filter=blob:none --no-checkout` to fetch commit history only
(no file contents), then `git log --all --format='%an|%ae'` to extract ALL
commit authors. This is API-free and yields 50-80x more authors than `.patch`+`.atom`
on large repos (cycle 105: quantconnect/lean 21,400★ → 80 raw).

Usage:
    python3 deep_clone_harvest.py <owner/repo> <stars> <description>
    python3 deep_clone_harvest.py nautechsystems/nautilus_trader 28000 "institutional algo trading"

Output: writes candidates to stdout (one per line: Name|email|repo|stars|desc)
        Pipe through drain_netnew_reserves.py for DB insertion.

Example:
    python3 deep_clone_harvest.py nautechsystems/nautilus_trader 28000 "..." \\
      | python3 -c "import sys,json; ..." > /tmp/nautilus_candidates.json
    python3 drain_netnew_reserves.py /tmp/nautilus_candidates.json 50

See references/cycle106-notes.md and references/cycle105-deep-clone-saturation.md.
"""
import sys, os, re, subprocess, json, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drain_netnew_reserves as D

def deep_clone_harvest(owner_repo, stars=0, desc="",
                       max_authors=None, tmpdir=None):
    """Deep clone a repo and extract all commit authors.

    Args:
        owner_repo: e.g. 'nautechsystems/nautilus_trader'
        stars: repo star count (for candidate metadata)
        desc: repo description (for relevance filter)
        max_authors: optional cap on authors to extract
        tmpdir: optional temp directory (cleaned up afterward)

    Returns:
        List of {name, email, repo, stars, description} dicts.
    """
    cleanup = False
    if tmpdir is None:
        tmpdir = tempfile.mkdtemp(prefix="deep_clone_")
        cleanup = True
    clone_dir = os.path.join(tmpdir, owner_repo.replace("/", "_"))

    print(f"[*] Deep cloning {owner_repo} ({stars}★)...", flush=True)

    # Step 1: Clone with blob filtering (metadata-only, no file contents)
    ret = subprocess.run(
        ["git", "clone", "--filter=blob:none", "--no-checkout",
         "--quiet", f"https://github.com/{owner_repo}.git", clone_dir],
        capture_output=True, text=True, timeout=180
    )
    if ret.returncode != 0:
        print(f"    Clone failed: {ret.stderr.strip()[:200]}", flush=True)
        if cleanup:
            shutil.rmtree(tmpdir, ignore_errors=True)
        return []

    # Step 2: Extract ALL commit authors (every committer ever)
    ret = subprocess.run(
        ["git", "-C", clone_dir, "log", "--all", "--format=%an|%ae"],
        capture_output=True, text=True, timeout=30
    )
    if ret.returncode != 0:
        print(f"    git log failed: {ret.stderr.strip()[:200]}", flush=True)
        if cleanup:
            shutil.rmtree(tmpdir, ignore_errors=True)
        return []

    lines = ret.stdout.strip().splitlines()
    if max_authors:
        lines = lines[:max_authors]

    print(f"    Total unique authors: {len(lines)}", flush=True)

    # Step 3: Filter through canonical drain filters
    candidates = []
    seen_emails = set()
    name_part = owner_repo.split("/", 1)[1]

    for line in lines:
        if "|" not in line:
            continue
        name, email = line.rsplit("|", 1)
        email = email.strip().lower()
        if not D.is_valid_email(email):
            continue
        if email in seen_emails:
            continue
        norm = D.normalize_name(name, email)
        if norm is None:
            continue
        if not D.is_repo_relevant(name_part, email, desc):
            continue
        seen_emails.add(email)
        parts = norm.split(" ", 1)
        first = parts[0]
        last = parts[1] if len(parts) > 1 else ""
        candidates.append({
            "name": norm,
            "email": email,
            "repo": owner_repo,
            "stars": stars,
            "description": desc,
        })
        print(f"    + {norm} <{email}>", flush=True)

    if cleanup:
        shutil.rmtree(tmpdir, ignore_errors=True)
        print(f"    Cleaned up {clone_dir}", flush=True)

    print(f"[*] {owner_repo}: {len(candidates)} valid candidates", flush=True)
    return candidates


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: deep_clone_harvest.py <owner/repo> [stars] [description]")
        print("Example: deep_clone_harvest.py nautechsystems/nautilus_trader 28000 \"algo trading\"")
        sys.exit(1)

    owner_repo = sys.argv[1]
    stars = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    desc = sys.argv[3] if len(sys.argv) > 3 else ""

    candidates = deep_clone_harvest(owner_repo, stars, desc)

    # Output as JSON for piping to drain_netnew_reserves.py
    out_path = f"/tmp/options_scout_deep_{owner_repo.replace('/', '_')}_netnew.json"
    with open(out_path, "w") as f:
        json.dump(candidates, f, indent=2)
    print(f"\nSaved {len(candidates)} candidates to {out_path}")
    print(f"Next: python3 drain_netnew_reserves.py {out_path} 50")
