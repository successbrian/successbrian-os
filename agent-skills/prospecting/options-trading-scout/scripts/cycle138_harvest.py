#!/usr/bin/env python3
"""Cycle 138 harvest — fresh pushed window, shallow clone + profile name recovery."""
import json, os, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D  # reuse is_valid_email / recover_name_from_email

GH = "https://api.github.com"
OUT = "/tmp/options_scout_cycle138_netnew.json"
WINDOW = "pushed:>2026-09-02T03:00:00Z"

ANGLES = [
    "options trading",
    "options strategy",
    "covered call",
    "wheel strategy",
    "iron condor",
    "theta gang",
    "black scholes",
    "options pricing",
    "option greeks",
    "0dte",
    "max pain options",
    "option backtest",
    "gamma exposure",
    "put selling",
    "options chain",
    "volatility options",
    "options flow",
    "crypto options",
    "deribit options",
]


def gh_json(url, timeout=25):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "options-scout",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"message": f"HTTP {e.code}"}
    except Exception as e:
        return {"message": str(e)}


def search_repos():
    seen = {}
    for q in ANGLES:
        query = f"{q} {WINDOW}"
        url = (f"{GH}/search/repositories?q={urllib.parse.quote_plus(query)}"
               f"&sort=updated&order=desc&per_page=30")
        d = gh_json(url)
        if isinstance(d, dict) and d.get("message"):
            print(f"  [search] '{q}': {d.get('message')}", flush=True)
            time.sleep(8)
            continue
        items = d.get("items", []) if isinstance(d, dict) else []
        for it in items:
            fn = it["full_name"]
            if fn not in seen:
                seen[fn] = {
                    "full_name": fn,
                    "name": it.get("name", ""),
                    "stars": it.get("stargazers_count", 0),
                    "desc": it.get("description") or "",
                    "pushed_at": it.get("pushed_at", ""),
                }
        print(f"  [search] '{q}': +{len(items)} (cumulative {len(seen)})", flush=True)
        time.sleep(8)  # unauthenticated search ~10/min
    return list(seen.values())


def shallow_clone(full):
    d = "/tmp/oc138_clone"
    subprocess.run(["rm", "-rf", d], check=False)
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    try:
        r = subprocess.run(
            ["git", "clone", "--depth", "1", "--quiet",
             f"https://github.com/{full}.git", d],
            capture_output=True, text=True, timeout=40, env=env)
    except subprocess.TimeoutExpired:
        subprocess.run(["rm", "-rf", d], check=False)
        return None
    if r.returncode != 0:
        subprocess.run(["rm", "-rf", d], check=False)
        return None
    r2 = subprocess.run(
        ["git", "-C", d, "log", "-1", "--format=%an|%ae"],
        capture_output=True, text=True, timeout=10)
    out = r2.stdout.strip()
    subprocess.run(["rm", "-rf", d], check=False)
    if not out or "|" not in out:
        return None
    name, _, email = out.partition("|")
    return name.strip(), email.strip().lower()


def profile_name(handle):
    d = gh_json(f"{GH}/users/{urllib.parse.quote(handle)}")
    if isinstance(d, dict) and not d.get("message"):
        nm = (d.get("name") or "").strip()
        bio = (d.get("bio") or "").strip()
        return nm, bio
    return None, None


def main():
    print(f"Cycle 138 harvest — window {WINDOW}", flush=True)
    repos = search_repos()
    print(f"\nTotal unique fresh repos: {len(repos)}\n", flush=True)

    candidates = []
    seen_emails = set()
    for i, rp in enumerate(repos):
        full = rp["full_name"]
        if full.startswith("api-evangelist/"):
            print(f"  [{i}] skip {full} (api-evangelist)", flush=True)
            continue
        res = shallow_clone(full)
        if not res:
            print(f"  [{i}] {full}: no tip author", flush=True)
            continue
        name, email = res
        if not email or "@" not in email or not D.is_valid_email(email):
            print(f"  [{i}] {full}: invalid email '{email}' (name={name})", flush=True)
            continue
        if " " not in name:
            pname, _ = profile_name(name)
            if pname and " " in pname:
                name = pname
            else:
                rec = D.recover_name_from_email(name, email)
                if rec != name:
                    name = rec
        if " " not in name:
            print(f"  [{i}] {full}: single-token '{name}' <{email}> (no recovery)", flush=True)
        if email in seen_emails:
            print(f"  [{i}] {full}: dup email <{email}>", flush=True)
            continue
        seen_emails.add(email)
        candidates.append({
            "name": name, "email": email, "repo": full,
            "stars": rp["stars"], "description": rp["desc"],
        })
        print(f"  [{i}] {full}: {name} <{email}> ({rp['stars']}★)", flush=True)

    with open(OUT, "w") as f:
        json.dump(candidates, f, indent=2)
    print(f"\nraw={len(candidates)} -> {OUT}")
    print("Next: python3 drain_netnew_reserves.py", OUT, "20")


if __name__ == "__main__":
    main()
