#!/usr/bin/env python3
"""
Blog Scout — Fresh Personal Blog Repos (Aug 31)
Targets people who blog / want to grow readership / monetize content.
GitHub API search for personal-blog repos sorted by RECENTLY UPDATED (fresh,
unharvested), shallow clone, extract owner+contributor names+emails.

Round 2 (Aug 31 cron): 65 net-new. Adds keyword-term expansion + search 403 retry.
Round 3 (Aug 31 cron #2): 61 inserted / 56 clean after 5 bad cleaned. Fixed:
  - git clone TimeoutExpired crash (now caught in extract() -> returns None).
  - Fresh rotation terms added (how to start a blog, make money blogging, etc.).
New non-person rows that still slip (mark bad post-insert):
  - "Cursor Agent" / cursoragent@cursor.com  (AI agent identity)
  - "DevOps Automator" / devops@aibizlab.local  (.local hostname + role name)
  - "SEO Hobby Expert"  (handle, not name)
  - "Purposeful Living After 60"  (brand/blog title)
  - "John Doe" / johndoe@example.com  (placeholder)
  Add 'Agent'/'Automator' to NON_PERSON_SUFFIXES; reject @example.com and
  cursoragent@cursor.com in is_valid_email.
Known residual filter gaps (fix in is_valid_email/is_bad_name when patching v3):
  1. '|' inside author names breaks %an|%ae splitting -> repair post-insert via
     primary_email LIKE '%|%' (take last |-token matching a valid email regex).
  2. role/bot suffixes: add 'Developer' and 'Publisher' to NON_PERSON_SUFFIXES;
     reject action@github.com / @users.noreply.github.com in is_valid_email.
  3. '.local' hostname emails (erfanhassan@erfans-macbook-air.local) slip through.
"""
import os, sys, shutil, subprocess, time
import psycopg2, psycopg2.extras, requests

sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/prospecting/blog-lead-scouting/scripts')
from blog_scout_topic_search_v3 import (
    is_bad_name, is_valid_email, clean_name, parse_name, email_priority,
)

HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-scout-agent)', 'Accept': 'application/vnd.github.v3+json'}
HB = "https://api.github.com"

# Fresh personal-blog queries — sort by recently updated to find unharvested bloggers
SEARCH_QUERIES = [
    "topic:blog",
    "topic:personal-website",
    "topic:personal-blog",
    "topic:blogging",
    "topic:indieweb",
    "topic:github-io",
    "topic:gatsby-starter",
    "topic:hugo-theme",
    "topic:jekyll-theme",
    "topic:eleventy",
    # fresh rotation (Aug 31 cron #3) — new blog-intent terms to restore yield
    "blogging for beginners",
    "blog tutorial",
    "grow your blog",
    "blog audience",
    "blogging business",
    "niche blog",
    "blogging side hustle",
    "blog writing",
    "blog marketing",
    "increase blog traffic",
    "blog revenue",
    "blogging course",
    "blog setup",
    "content monetization",
    "blogging tools",
    "blog monetization guide",
    "freelance blogging",
    "blogging ebook",
    # Round 4 rotation (Aug 31) — niche personal-blog topics surface single-author
    # repos (travel/food/lifestyle/newsletter) that yield high-signal blogger emails.
    "travel blog",
    "food blog",
    "lifestyle blog",
    "personal finance blog",
    "email newsletter",
    "newsletter",
    "substack",
    "content creator",
    "make money blogging",
    "blog income",
    "passive income blog",
    "side hustle blog",
    "start a blog",
    "how to start a blog",
    "guest post",
    # Round 5 rotation (Aug 31 cron #3) — fresh micro-niche personal-blog terms
    # surface single-author repos the core terms are now saturated on.
    "mom blog",
    "mommy blog",
    "food blogger",
    "recipe blog",
    "fitness blog",
    "tech blog",
    "coding blog",
    "dev blog",
    "photography blog",
    "fashion blog",
    "book blog",
    "parenting blog",
    "diy blog",
    "home decor blog",
    "review blog",
    "niche site",
    "affiliate blog",
    "travel blogger",
    "lifestyle blogger",
]

def search_github(q, sort='updated', per_page=15):
    url = f"{HB}/search/repositories?q={requests.utils.quote(q)}&sort={sort}&per_page={per_page}"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 403:
                # search rate limit (10/min unauthenticated) — wait out the window
                print(f"  RATE LIMITED at '{q}', waiting 65s", flush=True)
                time.sleep(65); continue
            data = r.json()
            return [(x['full_name'], (x.get('description') or '')[:80]) for x in data.get('items', [])]
        except Exception as e:
            print(f"  err '{q}': {e}", flush=True); time.sleep(3)
    return []

def extract(repo, depth=50):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    slug = repo.replace("/", "__")
    work = "/tmp/blogscout_pb"; os.makedirs(work, exist_ok=True)
    path = os.path.join(work, slug)
    if os.path.exists(path): shutil.rmtree(path)
    try:
        r = subprocess.run(["git","clone","--quiet",f"--depth={depth}",
                            f"https://github.com/{repo}.git", path],
                           capture_output=True, text=True, timeout=60, env=env)
    except (subprocess.TimeoutExpired, Exception) as e:
        shutil.rmtree(path, ignore_errors=True)
        return None
    if r.returncode != 0:
        shutil.rmtree(path, ignore_errors=True)
        return None
    try:
        r2 = subprocess.run(["git","-C",path,"log","--format=%an|%ae"],
                            capture_output=True, text=True, timeout=30)
    except (subprocess.TimeoutExpired, Exception):
        shutil.rmtree(path, ignore_errors=True)
        return None
    lines = sorted(set(l for l in r2.stdout.splitlines() if l.strip() and "|" in l))
    shutil.rmtree(path, ignore_errors=True)
    return lines

def main():
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    cur.execute("SELECT lower(email) FROM people.emails WHERE source='blog-scout' AND created_at > '2026-08-27'")
    existing_emails = set(r[0] for r in cur.fetchall())
    cur.execute("SELECT lower(first_name), lower(last_name) FROM people.people WHERE source='blog-scout' AND created_date > '2026-08-27'")
    existing_names = set((r[0], r[1]) for r in cur.fetchall())
    print(f"dedup: {len(existing_emails)} emails, {len(existing_names)} names", flush=True)

    repos = []
    seen = set()
    for q in SEARCH_QUERIES:
        items = search_github(q)
        for fn, desc in items:
            if fn not in seen:
                seen.add(fn); repos.append((fn, desc))
        print(f"  '{q}': {len(items)} repos", flush=True)
        time.sleep(1.5)
    print(f"total repos: {len(repos)}", flush=True)

    candidates = []
    seen_le = set(); seen_ln = set()
    for repo, desc in repos:
        lines = extract(repo)
        if lines is None:
            continue
        authors = {}
        for line in lines:
            p = line.split("|", 1)
            if len(p) != 2: continue
            name, email = p
            name = clean_name(name); email = email.strip().lower()
            if is_bad_name(name): continue
            if not is_valid_email(email): continue
            authors.setdefault(name, set()).add(email)
        repo_new = 0
        for name, emails in authors.items():
            best = sorted(emails, key=lambda e: -email_priority(e))[0]
            first, last = parse_name(name)
            if not first or not last: continue
            if best in existing_emails or best in seen_le: continue
            nk = (first.lower(), last.lower())
            if nk in existing_names or nk in seen_ln: continue
            seen_le.add(best); seen_ln.add(nk)
            candidates.append((first, last, best, repo)); repo_new += 1
        if lines:
            print(f"  {repo}: {len(lines)} authors -> {repo_new} new", flush=True)

    print(f"\ncandidates: {len(candidates)}", flush=True)
    # Persist candidates to disk (recovery if connection drops mid-insert)
    import json as _json
    with open('/tmp/blogscout_pb_candidates.json','w') as f:
        _json.dump(candidates, f)
    # Reconnect: the idle connection got dropped during the clone phase
    conn.close()
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    inserted = 0
    for first, last, email, src in candidates:
        try:
            with conn.cursor() as c2:
                c2.execute("INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data, created_date) "
                           "VALUES (%s,%s,'blog-scout',ARRAY['blogger'],'new',%s, now()) RETURNING id",
                           (first, last, psycopg2.extras.Json({'source_repo': src, 'search_method':'github-personal-blogs'})))
                pid = c2.fetchone()[0]
                c2.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s,%s,'blog-scout') ON CONFLICT DO NOTHING", (pid, email))
                c2.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
                conn.commit(); inserted += 1
                print(f"  INSERTED {first} {last} | {email} | {src}", flush=True)
        except psycopg2.IntegrityError:
            conn.rollback(); print(f"  DUP {first} {last}", flush=True)
        except Exception as e:
            conn.rollback(); print(f"  ERR {first} {last}: {e}", flush=True)

    conn.close(); shutil.rmtree("/tmp/blogscout_pb", ignore_errors=True)
    print(f"\nSUMMARY: {inserted} inserted", flush=True)
    return inserted

if __name__ == '__main__':
    main()
