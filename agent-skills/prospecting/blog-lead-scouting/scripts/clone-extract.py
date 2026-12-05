#!/usr/bin/env python3
"""Stage 1: clone blog-platform repos and extract git author names+emails.

EDIT `REPOS` each session — list of (org/repo, depth) tuples. DEFAULT DEPTH = 2000
(see SKILL.md "Depth Refinements" — curated-list repos surface 80-90% of their
contributor pool in commits beyond depth 100). Unauthenticated git-over-HTTPS
rate-limits after ~6-8 clones/session, so keep the batch to ~7 repos. Auth-gated
repos fail with "could not read Username" — pre-verify with `git ls-remote` first.

Output: /tmp/blogscout/raw_authors.txt (### REPO <name> AUTHORS <n> then name|email lines).
"""
import subprocess, os, shutil

REPOS = [
    # CRON Sep 2 — fresh blog-adjacent headless-CMS/SSG repos (Sep 2 "next run guidance").
    ("payloadcms/payload", 2000),
    ("directus/directus", 2000),
    ("sanity-io/sanity", 2000),
    ("strapi/strapi", 2000),
    ("getgrav/grav", 2000),
    ("withastro/astro", 2000),
    ("jekyll/jekyll", 2000),
    ("gohugoio/hugo", 2000),
]

WORK = "/tmp/blogscout"
os.makedirs(WORK, exist_ok=True)
out = open(f"{WORK}/raw_authors.txt", "w")

env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}

for repo, depth in REPOS:
    slug = repo.replace("/", "__")
    path = f"{WORK}/{slug}"
    if os.path.exists(path):
        shutil.rmtree(path)
    r = subprocess.run(
        ["git", "clone", "--quiet", f"--depth={depth}",
         f"https://github.com/{repo}.git", path],
        capture_output=True, text=True, timeout=180, env=env)
    if r.returncode != 0:
        err = (r.stderr or "").strip()
        out.write(f"### REPO {repo} CLONE_FAIL {err[:200]}\n")
        out.flush()
        print(f"FAIL {repo}: {err[:120]}", flush=True)
        continue
    r2 = subprocess.run(
        ["git", "-C", path, "log", "--format=%an|%ae"],
        capture_output=True, text=True, timeout=60)
    authors = sorted(set(l for l in r2.stdout.splitlines() if l.strip()))
    out.write(f"### REPO {repo} AUTHORS {len(authors)}\n")
    for a in authors:
        out.write(a + "\n")
    out.flush()
    print(f"DONE {repo}: {len(authors)} authors", flush=True)

out.close()
print("ALL_DONE", flush=True)
