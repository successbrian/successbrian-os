#!/usr/bin/env python3
"""
Blog Scout — GitHub Personal-Blog Repo Extraction (cron-safe skeleton)
Searches GitHub for personal-blog repos, clones depth-50, extracts author emails.
CRON-SAFE: Use write_file + terminal() pattern. NEVER use execute_code for this —
execute_code blocks subprocess in cron mode (hard security boundary).
"""
import os
import subprocess
import requests
import psycopg2
import psycopg2.extras
import shutil
import json
import sys

# ── CONFIG ──────────────────────────────────────────────────────────────────
# Change per run to avoid re-harvesting the same repos
SEARCH_URL = "https://api.github.com/search/repositories?q=topic:personal-blog&sort=updated&per_page=5"
# Other good queries:
#   "https://api.github.com/search/repositories?q=blogging+for+beginners&sort=updated&per_page=5"
#   "https://api.github.com/search/repositories?q=make+money+blogging&sort=updated&per_page=5"
#   "https://api.github.com/search/repositories?q=topic:blogging&sort=updated&per_page=5"
HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-scout-agent)'}
WORK_DIR = "/tmp/blogscout_cron"
DEDUP_CUTOFF = "2026-09-01"   # skip prospects inserted after this date
# ─────────────────────────────────────────────────────────────────────────────

def search_github(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    data = r.json()
    return [(x['full_name'], (x.get('description') or '')[:80]) for x in data.get('items', [])]

def extract_authors(repo):
    """Clone depth-50, extract git log %an|%ae, cleanup. Returns list of (name, email)."""
    slug = repo.replace("/", "__")
    path = os.path.join(WORK_DIR, slug)
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(WORK_DIR, exist_ok=True)
    try:
        r = subprocess.run(
            ["git", "clone", "--quiet", "--depth=50", f"https://github.com/{repo}.git", path],
            capture_output=True, text=True, timeout=30,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}
        )
        if r.returncode != 0:
            shutil.rmtree(path, ignore_errors=True)
            return []
    except Exception:
        shutil.rmtree(path, ignore_errors=True)
        return []
    try:
        r2 = subprocess.run(
            ["git", "-C", path, "log", "--format=%an|%ae"],
            capture_output=True, text=True, timeout=15
        )
    except Exception:
        shutil.rmtree(path, ignore_errors=True)
        return []
    lines = sorted(set(l for l in r2.stdout.splitlines() if l.strip() and "|" in l))
    shutil.rmtree(path, ignore_errors=True)
    return [tuple(l.split("|", 1)) for l in lines if "|" in l]

def is_valid_candidate(name, email):
    """Basic filter — enhance as needed."""
    if not name or not email or "@" not in email:
        return False
    email_l = email.lower()
    if "bot" in name.lower() or "github-actions" in email_l or "noreply.github" in email_l:
        return False
    if email_l.endswith(".local") or email_l.endswith("@example.com"):
        return False
    parts = name.split()
    if len(parts) < 2:
        return False
    return True

def insert_person(conn, first, last, email, repo):
    with conn.cursor() as c:
        c.execute(
            "INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data, created_date) "
            "VALUES (%s,%s,'blog-scout',ARRAY['blogger'],'new',%s,now()) RETURNING id",
            (first, last, psycopg2.extras.Json({'source_repo': repo, 'search_method': 'github-cron-template'}))
        )
        pid = c.fetchone()[0]
        c.execute(
            "INSERT INTO people.emails (person_id, email, source) VALUES (%s,%s,'blog-scout') ON CONFLICT DO NOTHING",
            (pid, email))
        c.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
        conn.commit()
    return pid

def main():
    os.makedirs(WORK_DIR, exist_ok=True)
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    cur.execute("SELECT lower(email) FROM people.emails WHERE source='blog-scout' AND created_at > %s", (DEDUP_CUTOFF,))
    existing_emails = set(r[0] for r in cur.fetchall())
    cur.execute("SELECT lower(first_name), lower(last_name) FROM people.people WHERE source='blog-scout' AND created_date > %s", (DEDUP_CUTOFF,))
    existing_names = set((r[0], r[1]) for r in cur.fetchall())
    print(f"dedup: {len(existing_emails)} emails, {len(existing_names)} names", flush=True)

    repos = search_github(SEARCH_URL)
    print(f"Found {len(repos)} repos", flush=True)

    inserted = 0
    for repo, desc in repos:
        lines = extract_authors(repo)
        for raw_name, raw_email in lines:
            name, email = raw_name.strip(), raw_email.strip().lower()
            if not is_valid_candidate(name, email):
                continue
            if email in existing_emails:
                continue
            parts = name.split()
            first, last = parts[0], ' '.join(parts[1:])
            if (first.lower(), last.lower()) in existing_names:
                continue
            try:
                pid = insert_person(conn, first, last, email, repo)
                existing_emails.add(email)
                existing_names.add((first.lower(), last.lower()))
                inserted += 1
                print(f"  INSERTED: {first} {last} <{email}>", flush=True)
            except psycopg2.IntegrityError:
                conn.rollback()
                print(f"  DUP: {first} {last}", flush=True)
            except Exception as e:
                conn.rollback()
                print(f"  ERR {first} {last}: {e}", flush=True)
        print(f"  {repo}: {len(lines)} authors", flush=True)

    conn.close()
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    print(f"\nSUMMARY: {inserted} inserted", flush=True)

if __name__ == "__main__":
    main()
