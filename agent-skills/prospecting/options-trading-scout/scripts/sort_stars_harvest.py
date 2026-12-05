#!/usr/bin/env python3
"""Sort=stars harvest — find established devs missed by time filter.
Uses GitHub search API + shallow clone (depth=1) to get the owner directly.
"""

import json, os, re, subprocess, sys, time, urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D

SOURCE = "options-scout"
OUT_JSON = "/tmp/options_scout_sort_stars_netnew.json"

# Sort=stars angles (established devs)
SEARCH_ANGLES = [
    "options strategy language:python stars:>5",
    "covered call language:python stars:>5", 
    "iron condor language:python stars:>5",
    "options greeks language:python stars:>5",
    "black scholes language:python stars:>5",
    "0dte language:python stars:>3",
]

def gh_api_search(query, per_page=15):
    """GitHub search API call — uses search rate limit (10/10 available)."""
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote_plus(query)}&sort=stars&order=desc&per_page={per_page}"
    try:
        result = subprocess.run(
            ["curl", "-s", "--max-time", "20",
             "-H", "Accept: application/vnd.github+json", url],
            capture_output=True, text=True, timeout=25
        )
        return json.loads(result.stdout.strip())
    except Exception as e:
        print(f"  ERROR: {e}", flush=True)
        return {}

def shallow_clone_owner(full_name):
    """Shallow clone (depth=1) to get the owner's name+email from the latest commit."""
    tmp_dir = f"/tmp/options_scout_shallow_{full_name.replace('/', '_')}"
    # Clean up any existing
    subprocess.run(["rm", "-rf", tmp_dir], capture_output=True)
    # Shallow clone — wrap in try/except to handle timeouts without crashing
    try:
        result = subprocess.run(
            ["git", "clone", "--depth", "1", "--quiet", f"https://github.com/{full_name}.git", tmp_dir],
            capture_output=True, text=True, timeout=20
        )
    except subprocess.TimeoutExpired:
        print(f"     clone TIMEOUT {full_name}", flush=True)
        subprocess.run(["rm", "-rf", tmp_dir], capture_output=True)
        return None
    if result.returncode != 0:
        subprocess.run(["rm", "-rf", tmp_dir], capture_output=True)
        return None
    # Get latest commit author
    try:
        result = subprocess.run(
            ["git", "-C", tmp_dir, "log", "-1", "--format=%an|%ae"],
            capture_output=True, text=True, timeout=5
        )
    except subprocess.TimeoutExpired:
        subprocess.run(["rm", "-rf", tmp_dir], capture_output=True)
        return None
    subprocess.run(["rm", "-rf", tmp_dir], capture_output=True)
    if result.returncode != 0 or not result.stdout.strip():
        return None
    line = result.stdout.strip()
    if "|" not in line:
        return None
    name, email = line.split("|", 1)
    return name.strip(), email.strip().lower()

def main():
    print(f"sort_stars_harvest — {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    print()

    candidates = []
    seen_emails = set()
    seen_repos = set()

    # First, get already-harvested repos from DB
    try:
        import psycopg2
        conn = psycopg2.connect("host=/var/run/postgresql dbname=people_unified user=successbrian")
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT extra_data->>'repo' FROM people.people WHERE source='options-scout' AND extra_data IS NOT NULL")
        for row in cur.fetchall():
            if row[0]:
                seen_repos.add(row[0])
        conn.close()
        print(f"Already-harvested repos in DB: {len(seen_repos)}")
    except Exception as e:
        print(f"Warning: couldn't fetch harvested repos: {e}")

    try:
        for query in SEARCH_ANGLES:
            print(f"  '{query}'", flush=True)
            data = gh_api_search(query)
            time.sleep(8)  # respect search rate limit (~7 req/min)
            items = data.get("items", []) if isinstance(data, dict) else []
            if not items:
                print(f"     no results", flush=True)
                continue
            print(f"     {len(items)} repos found", flush=True)
            for it in items:
                full = it.get("full_name", "")
                if not full or full in seen_repos:
                    continue
                seen_repos.add(full)
                stars = it.get("stargazers_count", 0)
                desc = it.get("description") or ""
                # Skip very low-star repos
                if stars < 1:
                    continue
                # Shallow clone to get owner
                owner_data = shallow_clone_owner(full)
                if not owner_data:
                    print(f"     skip {full} (clone failed)", flush=True)
                    continue
                name, email = owner_data
                if email in seen_emails:
                    continue
                # Validate email
                if not D.is_valid_email(email):
                    continue
                # Repo relevance check
                if not D.is_repo_relevant(full, email, desc):
                    print(f"     SKIP repo relevance: {full}", flush=True)
                    continue
                # Name recovery
                norm_name = D.normalize_name(name, email)
                if norm_name is None:
                    # Try recover from email if single-token
                    if " " not in name:
                        rec = D.recover_name_from_email(name, email)
                        if rec != name:
                            norm_name = D.normalize_name(rec, email)
                if norm_name is None:
                    print(f"     SKIP name: '{name}' <{email}>", flush=True)
                    continue
                seen_emails.add(email)
                candidates.append({
                    "name": norm_name,
                    "email": email,
                    "repo": full,
                    "stars": stars,
                    "description": desc,
                })
                print(f"     + {norm_name} <{email}> ({full}, {stars}★)", flush=True)
                if len(candidates) >= 30:
                    break
            if len(candidates) >= 30:
                break
            # Save checkpoint after each search angle
            with open(OUT_JSON, "w") as f:
                json.dump(candidates, f, indent=2)
            print(f"  [checkpoint saved: {len(candidates)} candidates]", flush=True)
    except Exception as e:
        print(f"\nERROR: {e}", flush=True)
        import traceback
        traceback.print_exc()
    finally:
        # Always save what we have
        with open(OUT_JSON, "w") as f:
            json.dump(candidates, f, indent=2)
        print(f"\nraw={len(candidates)} -> {OUT_JSON}")
        print(f"Next: python3 drain_netnew_reserves.py {OUT_JSON} 15")

if __name__ == "__main__":
    main()