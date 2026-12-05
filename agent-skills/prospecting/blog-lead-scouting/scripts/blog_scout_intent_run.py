#!/usr/bin/env python3
"""
Blog Scout - Intent Targeted Run (cron-reusable)
Finds bloggers asking about: starting a blog, growing readership, monetizing content.

Approach (Sep 2026 proven):
  - PRIMARY: GitHub repo search (sort=updated) with blog-intent query terms + topic:personal-blog
          → clone --depth=30 → git log %an|%ae → filter → insert.
  - SUPPLEMENTARY: Mastodon API v2 search across multiple instances, extract emails from bios/notes.

Constraints:
  - execute_code blocks subprocess in cron mode → this script runs via terminal() (write_file + run).
  - Foreground terminal() has 600s hard timeout → use terminal(background=true) + process(wait).

Usage:
  python3 /tmp/blog_scout_intent_run.py
  or copy to skills dir and call from cron.
"""

import os
import shutil
import subprocess
import time
import re
import json
import requests
import psycopg2
import psycopg2.extras

HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-intent-scout)', 'Accept': 'application/vnd.github.v3+json'}
HB = "https://api.github.com"
API_DELAY = 1.5
CLONE_TIMEOUT = 20
EXTRACT_TIMEOUT = 10
TARGET_PROSPECTS = 12  # aim for 12, expect ~10 after quality filtering

# Intent-targeted query sets — matches user ask: starting a blog, growing readership, monetizing
QUERY_SETS = [
    # Starting a blog
    ["how to start a blog", "start a blog", "blogging for beginners", "blog setup", "blog tutorial"],
    # Growing readership
    ["grow your blog", "blog audience", "blog traffic", "increase blog traffic", "blog marketing"],
    # Monetizing content
    ["make money blogging", "blog monetization", "blog revenue", "blog income", "content monetization"],
    # GitHub topics (fresh personal blogs)
    ["topic:personal-blog", "topic:blog", "topic:personal-website", "topic:digital-garden"],
]

# Known personal email domains
PERSONAL_DOMAINS = {
    'gmail.com', 'googlemail.com', 'yahoo.com', 'yahoo.co.uk', 'protonmail.com', 'proton.me',
    'hotmail.com', 'outlook.com', 'icloud.com', 'me.com', 'mac.com', 'aol.com', 'zoho.com',
    'gmx.com', 'fastmail.com', 'hey.com',
}

# Company/role name indicators (reject as first_name or any name part)
COMPANY_NAME_INDICATORS = ['publisher', 'admin', 'editor', 'team', 'company', 'corp', 'llc',
                           'inc', 'solutions', 'agency', 'media', 'group', 'studio', 'github', 'actions',
                           'entrepreneur', 'agent', 'paperclip', 'superqa', 'mind', 'crow', 'meetling',
                           'systems', 'ops', 'platform', 'digital', 'content', 'creator', 'writer',
                           'blog', 'blogger', 'newsletter', 'publishing', 'website', 'web', 'official',
                           'community', 'union', 'foundation', 'magazine', 'journal', 'news', 'post',
                           'press', 'money', 'traffic', 'growth', 'monetize', 'starting', 'reader',
                           'audience', 'two', 'espresso', 'lord', 'vortex', 'boop']

def search_github(query, sort='updated', per_page=5):
    url = f"{HB}/search/repositories?q={requests.utils.quote(query)}&sort={sort}&per_page={per_page}"
    for attempt in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code == 403:
                print(f"  RATE LIMITED (403), waiting 65s...", flush=True)
                time.sleep(65)
                continue
            if r.status_code == 200:
                data = r.json()
                return [(x['full_name'], (x.get('description') or '')[:80]) for x in data.get('items', [])]
            print(f"  Status {r.status_code} for '{query}'", flush=True)
            return []
        except Exception as e:
            print(f"  Search error: {e}", flush=True)
            time.sleep(3)
    return []

def extract_authors(repo, depth=30):
    slug = repo.replace("/", "__")
    path = f"/tmp/blogscout_{slug}"
    if os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)
    try:
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
        r = subprocess.run(
            ["git", "clone", "--quiet", f"--depth={depth}", f"https://github.com/{repo}.git", path],
            capture_output=True, text=True, timeout=CLONE_TIMEOUT, env=env)
        if r.returncode != 0:
            return []
        r2 = subprocess.run(
            ["git", "-C", path, "log", "--format=%an|%ae"],
            capture_output=True, text=True, timeout=EXTRACT_TIMEOUT)
        lines = sorted(set(l for l in r2.stdout.splitlines() if l.strip() and "|" in l))
        authors = [tuple(l.split("|", 1)) for l in lines]
        return authors
    except subprocess.TimeoutExpired:
        print(f"    TIMEOUT cloning {repo}", flush=True)
        return []
    except Exception as e:
        print(f"    Extract error {repo}: {e}", flush=True)
        return []
    finally:
        shutil.rmtree(path, ignore_errors=True)

def extract_name_from_email(email):
    """Parse 'first.last@domain' or 'firstlast@domain' into (first, last)."""
    local = email.split('@')[0].lower() if '@' in email else ''
    for prefix in ('dev.', 'dev-', 'io.', 'me.', 'co.', 'com.', 'blog.', 'writer.', 'author.'):
        if local.startswith(prefix):
            local = local[len(prefix):]
    parts = re.split(r'[._-]', local)
    # Numeric suffixes are handle-like, not recoverable person names.
    parts = [p for p in parts if len(p) > 2 and p.isalpha() and p not in ('dev', 'io', 'me', 'co', 'com', 'blog', 'writer', 'author', 'admin', 'info')]
    if len(parts) >= 2:
        return parts[0].capitalize(), ' '.join(p.capitalize() for p in parts[1:])
    return None, None

def is_valid_candidate(name, email):
    if not name or not email or "@" not in email:
        return False
    email_l = email.lower().strip()
    name_l = name.lower().strip()

    # Reject bots and non-personal accounts
    bot_indicators = ['noreply', 'no-reply', '@users.noreply.github.com', 'github-actions',
                      'dependabot', 'renovate', 'git@', 'github@', 'actions@', 'root@',
                      'contact@', 'admin@', 'info@', 'support@']
    if any(ind in email_l for ind in bot_indicators):
        return False
    if any(ind in name_l for ind in ['bot', 'dependabot', 'renovate', 'github-actions']):
        return False

    # Require a known personal inbox domain; custom/business domains are not accepted
    # by this scout even when the address is publicly published.
    email_domain = email_l.rsplit('@', 1)[-1]
    if email_domain not in PERSONAL_DOMAINS:
        return False

    # Reject .local / .invalid / residential-local domains (router mDNS, etc.)
    _LOCAL_TLDS = ('.local', '.invalid', '.fritz.box', '.localhost', '.lan',
                   '.internal', '.test', '.myfip.net')
    if any(email_l.endswith(tld) for tld in _LOCAL_TLDS):
        return False

    # Reject email-like display names (Mastodon) — e.g. "contact@kono.pub 🇫🇷"
    if '@' in name_l:
        return False

    # Reject company/role names as any name part
    name_parts = name.split()
    for part in name_parts:
        if part.lower() in COMPANY_NAME_INDICATORS:
            return False

    # Reject emoji-only last names
    if name_parts and len(name_parts) >= 2:
        last = name_parts[-1]
        # If last name is all non-alpha (emoji/flags), try recovering from email
        if not any(c.isalpha() for c in last):
            ef, el = extract_name_from_email(email)
            if ef and el:
                return True  # name will be reconstructed from email
            return False
        # Reject last names that end in numbers (likely usernames) unless common suffix
        if any(c.isdigit() for c in last) and last.lower() not in ['jr', 'sr', 'ii', 'iii', 'iv', 'v']:
            # Try to recover better name from email
            ef, el = extract_name_from_email(email)
            if ef and el:
                return True  # name will be reconstructed from email
            return False

    # Name must have first + last (or extractable from email)
    first, last = parse_name(name)
    if len(name_parts) < 2:
        ef, el = extract_name_from_email(email)
        if ef and el:
            return True
        return False

    # Reject all-caps and short parts
    if any(len(part) < 2 for part in name_parts):
        return False
    if name == name.upper() and any(c.isalpha() for c in name):
        return False
    if any(indicator in name_l for indicator in ['test', 'example', 'demo', 'sample', 'foo', 'bar', 'temp', 'tmp']):
        return False

    return True

def parse_name(name):
    parts = name.strip().split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def dedup_against_db(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT lower(email) FROM people.emails WHERE source IN ('blog-scout','blog-scout-hn')")
        emails = set(r[0] for r in cur.fetchall())
        cur.execute("SELECT lower(first_name), lower(last_name) FROM people.people WHERE source IN ('blog-scout','blog-scout-hn')")
        names = set((r[0], r[1]) for r in cur.fetchall() if r[0] and r[1])
    return emails, names

def insert_prospect(conn, first, last, email, repo_or_source):
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data, created_date) "
                "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s, NOW()) RETURNING id",
                (first, last, psycopg2.extras.Json({'source_repo': str(repo_or_source), 'method': 'intent-blog-scout'}))
            )
            pid = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING",
                (pid, email)
            )
            cur.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
            conn.commit()
            print(f"  INSERTED: {first} {last} | {email} | {repo_or_source}", flush=True)
            return True
    except psycopg2.IntegrityError:
        conn.rollback()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' ORDER BY id DESC LIMIT 1", (first, last))
                row = cur.fetchone()
                if row:
                    pid = row[0]
                    cur.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING", (pid, email))
                    cur.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
                    conn.commit()
                    return True
                return False
        except Exception:
            conn.rollback()
            return False
    except Exception as e:
        conn.rollback()
        print(f"  ERROR inserting {first} {last}: {e}", flush=True)
        return False

def mastodon_search():
    """Search Mastodon instances for bloggers with contact emails in bios."""
    prospects = []
    instances = ['mastodon.online', 'mastodon.social', 'tech.lgbt', 'fosstodon.org', 'scholar.social']
    queries = ['blog writer contact', 'blog email writer', 'writer contact email', 'blogger writer']
    for inst in instances:
        for q in queries:
            try:
                url = f"https://{inst}/api/v2/search?q={requests.utils.quote(q)}&following=false&tags=false&resolve=false&limit=40"
                r = requests.get(url, timeout=10, headers={'User-Agent': 'blog-scout/1.0'})
                if r.status_code == 200:
                    data = r.json()
                    for acct in data.get('accounts', []):
                        note = acct.get('note', '') or ''
                        name = acct.get('display_name', '') or ''
                        full_text = note + ' ' + name
                        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', full_text)
                        for email in emails:
                            email = email.lower().strip()
                            if any(fake in email for fake in ['@gup.pe', '@brid.gy', '@noreply', 'yourgroup']):
                                continue
                            name_parts = name.strip().split()
                            if name_parts and name_parts[0].lower() in COMPANY_NAME_INDICATORS:
                                continue
                            if '@' in name:
                                continue  # email-like display_name
                            if len(name_parts) >= 2:
                                first, last = name_parts[0], ' '.join(name_parts[1:])
                            else:
                                first, last = extract_name_from_email(email)
                                if not first or not last:
                                    continue
                            if is_valid_candidate(name, email):
                                existing_names_lower = [(p['first'].lower(), p['last'].lower()) for p in prospects]
                                if (first.lower(), last.lower()) not in existing_names_lower:
                                    prospects.append({'first': first, 'last': last, 'email': email,
                                                      'source': f"mastodon:{inst}/{acct.get('acct','')}"})
            except Exception as e:
                print(f"  Mastodon {inst} error: {e}", flush=True)
            time.sleep(0.5)
    return prospects

def main():
    print("=" * 60, flush=True)
    print(f"Blog Scout - Intent Targeted — {time.strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
    print("=" * 60, flush=True)

    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    conn.autocommit = False

    existing_emails, existing_names = dedup_against_db(conn)
    print(f"DB dedup: {len(existing_emails)} emails, {len(existing_names)} names already tracked", flush=True)

    all_prospects = []
    seen_repos = set()
    seen_emails = set(existing_emails)

    # GitHub approach (primary)
    for qset_idx, queries in enumerate(QUERY_SETS):
        print(f"\n[Github Set {qset_idx+1}] Queries: {queries}", flush=True)
        for q in queries:
            repos = search_github(q, sort='updated', per_page=5)
            for fn, desc in repos:
                if fn in seen_repos:
                    continue
                seen_repos.add(fn)
                authors = extract_authors(fn, depth=30)
                for raw_name, raw_email in authors:
                    name = raw_name.strip()
                    email = raw_email.strip().lower()
                    if not is_valid_candidate(name, email):
                        continue
                    if email in seen_emails:
                        continue
                    first, last = parse_name(name)
                    if len(name.split()) < 2:
                        ef, el = extract_name_from_email(email)
                        if ef and el:
                            first, last = ef, el
                    if not first or not last:
                        continue
                    name_key = (first.lower(), last.lower())
                    if name_key in existing_names:
                        continue
                    seen_emails.add(email)
                    existing_names.add(name_key)
                    all_prospects.append({'first': first, 'last': last, 'email': email, 'source': fn})
                    if len(all_prospects) >= TARGET_PROSPECTS:
                        break
                if len(all_prospects) >= TARGET_PROSPECTS:
                    break
            if len(all_prospects) >= TARGET_PROSPECTS:
                break
            time.sleep(API_DELAY)
        if len(all_prospects) >= TARGET_PROSPECTS:
            break

    # Mastodon approach (supplementary)
    if len(all_prospects) < TARGET_PROSPECTS:
        print("\n[Mastodon] Searching for bloggers with contact emails...", flush=True)
        mast_prospects = mastodon_search()
        for p in mast_prospects:
            if p['email'] in seen_emails:
                continue
            if (p['first'].lower(), p['last'].lower()) in existing_names:
                continue
            seen_emails.add(p['email'])
            existing_names.add((p['first'].lower(), p['last'].lower()))
            all_prospects.append(p)
            if len(all_prospects) >= TARGET_PROSPECTS:
                break

    print(f"\n{'='*60}", flush=True)
    print(f"Total prospects to insert: {len(all_prospects)}", flush=True)
    inserted = 0
    for p in all_prospects:
        if insert_prospect(conn, p['first'], p['last'], p['email'], p.get('source', 'blog-scout')):
            inserted += 1

    conn.close()
    # Cleanup clone dirs
    for d in os.listdir('/tmp'):
        if d.startswith('blogscout_'):
            shutil.rmtree(f'/tmp/{d}', ignore_errors=True)

    result = {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "inserted": inserted, "evaluated": len(all_prospects)}
    with open("/tmp/blog_scout_intent_results.json", "w") as f:
        json.dump(result, f)

    print(f"\n=== SUMMARY: {inserted} prospects inserted ===", flush=True)
    return inserted

if __name__ == '__main__':
    main()
