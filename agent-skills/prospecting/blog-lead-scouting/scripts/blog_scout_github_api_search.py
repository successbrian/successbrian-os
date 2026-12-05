#!/usr/bin/env python3
"""
Blog Scout — GitHub API repo discovery + contributor extraction
Usage: python3 blog_scout_github_api_search.py

Discovers fresh blog-related GitHub repos via the search API,
clones them, extracts git commit authors, filters for real names
+ personal emails, deduplicates against people_unified.people,
and batch-inserts new prospects.

Based on blog-lead-scouting skill technique (Aug 25, 2026).
"""
import subprocess, re, os, json, sys, urllib.request

EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')

EXCLUDE_DOMAINS = {
    'github.com', 'users.noreply.github.com', 'github.io', 'gitlab.com',
    'example.com', 'example.org',
    'netlify.com', 'netlify.io', 'vercel.com', 'vercel.io',
    'automattic.com', 'wpengine.com', 'acquia.com',
    'wordpress.org', 'wordpress.com', 'ghost.org', 'tryghost.com',
    'strapi.io', 'strapi.com', 'directus.io',
    'payloadcms.com', 'sanity.io', 'django.com', 'python.org',
    'nodejs.org', 'ruby-lang.org', 'mozilla.org', 'chromium.org',
    'google.com', 'amazon.com', 'microsoft.com',
    'shopify.com', 'gohugo.io', 'jekyllrb.com',
    'astro.build', 'svelte.dev', 'vuejs.org', '11ty.dev',
    'drupal.org', 'squarespace.com', 'heroku.com',
}

EXCLUDE_PREFIXES = ('noreply', 'no-reply', 'donotreply', 'git', 'bot',
                    'support', 'info', 'team', 'hello', 'contact',
                    'devnull', 'issues', 'ci', 'do-not-reply', 'release')

HANDLE_RE = re.compile(r'^[a-z]+$|bot|github|actions|cargo|dependabot|renovate', re.I)

COMPANY_NAME_RE = re.compile(r'syntactic|sour|company', re.I)


def search_github_repos(query, per_page=15):
    """Use GitHub API to find fresh blog-related repos."""
    encoded = urllib.parse.quote(query)
    url = f'https://api.github.com/search/repositories?q={encoded}&sort=stars&per_page={per_page}'
    req = urllib.request.Request(url, headers={'Accept': 'application/vnd.github.v3+json'})
    try:
        resp = urllib.request.urlopen(req, timeout=20)
        data = json.loads(resp.read())
        return [(r['full_name'], r.get('description', '') or '') for r in data.get('items', [])]
    except Exception as e:
        print(f"GitHub API error: {e}")
        return []


def clone_repo(repo, dest_dir):
    url = f'https://github.com/{repo}.git'
    result = subprocess.run(
        ['git', 'clone', '--depth=100', '--quiet', url, dest_dir],
        capture_output=True, text=True, timeout=120
    )
    return result.returncode == 0


def extract_authors(repo_path):
    """Extract unique author name|email pairs from git log."""
    cmd = ['git', '-C', repo_path, 'log', '--all', '--format=%an|%ae']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    authors = {}
    for line in result.stdout.strip().split('\n'):
        if not line or '|' not in line:
            continue
        name, email = line.split('|', 1)
        name, email = name.strip(), email.strip().lower()
        if not name or not email:
            continue
        if email not in authors:
            authors[email] = name
    return authors


def is_qualified(name, email):
    name = name.strip()
    if not name or not email:
        return False, 'empty'
    if not EMAIL_RE.match(email):
        return False, 'bad_email'
    domain = email.split('@')[1]
    local = email.split('@')[0]
    for exd in EXCLUDE_DOMAINS:
        if exd in domain:
            return False, f'company_domain:{domain}'
    for exp in EXCLUDE_PREFIXES:
        if local.startswith(exp):
            return False, 'noreply_prefix'
    parts = name.split()
    if len(parts) < 2:
        return False, 'single_word'
    if name.replace(' ', '').isupper() and len(name) > 3:
        return False, 'ALL_CAPS'
    if HANDLE_RE.match(name):
        return False, 'handle'
    if '_' in name:
        return False, 'underscore'
    if COMPANY_NAME_RE.match(name):
        return False, 'company_name'
    if '[' in name and ']' in name:
        return False, 'company_suffix'
    return True, ''


def get_existing_names():
    r = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
         '-d', 'people_unified', '-t', '-A', '-c',
         "SELECT first_name || '|' || last_name FROM people.people "
         "WHERE source = 'blog-scout' AND first_name IS NOT NULL AND last_name IS NOT NULL;"],
        capture_output=True, text=True
    )
    return set(l.lower() for l in r.stdout.strip().split('\n') if l and '|' in l)


def get_existing_emails():
    r = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
         '-d', 'people_unified', '-t', '-A', '-c',
         "SELECT email FROM people.emails WHERE source = 'blog-scout';"],
        capture_output=True, text=True
    )
    return set(l.strip().lower() for l in r.stdout.strip().split('\n') if l)


def main():
    import urllib.parse  # needed for query encoding

    existing_names = get_existing_names()
    existing_emails = get_existing_emails()
    print(f"DB: {len(existing_names)} existing names, {len(existing_emails)} existing emails")

    # Search for fresh blog-related repos
    search_queries = [
        'eleventy blog template',
        'jekyll blog theme',
        'hugo blog theme',
        'blog platform language:go',
        'blog platform language:rust',
        'static blog generator',
        'blog starter template',
    ]

    all_repos = []
    for q in search_queries:
        repos = search_github_repos(q, per_page=10)
        for full_name, desc in repos:
            all_repos.append((full_name.lower(), desc))

    # Dedupe by repo name
    seen = set()
    unique_repos = []
    for repo, desc in all_repos:
        if repo not in seen:
            seen.add(repo)
            unique_repos.append((repo, desc))

    print(f"\nFound {len(unique_repos)} repos from API search")

    candidates = []
    for repo, desc in unique_repos:
        tmpdir = f'/tmp/bsg_{repo.replace("/", "_")}'
        if os.path.exists(tmpdir):
            subprocess.run(['rm', '-rf', tmpdir])

        print(f"\n📦 {repo} — {desc[:60]}")
        if not clone_repo(repo, tmpdir):
            print(f"  ❌ Clone failed")
            continue

        authors = extract_authors(tmpdir)
        q_count = 0
        for email, name in authors.items():
            if email.lower() in existing_emails:
                continue
            ok, reason = is_qualified(name, email)
            if not ok:
                continue
            parts = name.split()
            first, last = parts[0].strip(), ' '.join(parts[1:]).strip()
            key = f"{first.lower()}|{last.lower()}"
            if key in existing_names:
                continue
            candidates.append({
                'first_name': first, 'last_name': last,
                'email': email, 'repo': repo,
                'source': 'blog-scout',
                'tags': ['blogger', 'github-contributor'],
            })
            existing_names.add(key)
            existing_emails.add(email.lower())
            q_count += 1
            print(f"  ✅ {first} {last} | {email}")

        if q_count:
            print(f"  → {q_count} qualified")
        subprocess.run(['rm', '-rf', tmpdir])

    print(f"\n{'='*60}")
    print(f"TOTAL NEW CANDIDATES: {len(candidates)}")
    for c in candidates:
        print(f"  {c['first_name']} {c['last_name']} | {c['email']} | {c['repo']}")

    if candidates:
        json.dump(candidates, open('/tmp/blog_scout_candidates.json', 'w'), indent=2)
        insert_into_db(candidates)


def insert_into_db(candidates):
    """Insert into people.people + people.emails using batch CTE pattern."""
    q = lambda sql: subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
         '-d', 'people_unified', '-t', '-A', '-c', sql],
        capture_output=True, text=True
    )

    # Reset sequence
    q("SELECT setval('people.people_id_seq', (SELECT MAX(id) FROM people.people) + 1, true);")

    # Build people insert with RETURNING
    sql_parts = []
    for c in candidates:
        fn = c['first_name'].replace("'", "''")
        ln = c['last_name'].replace("'", "''")
        tags = ','.join(c['tags'])
        sql_parts.append(
            f"  (nextval('people.people_id_seq'), '{fn}', '{ln}', 'blog-scout', ARRAY['{tags}'], 'new')"
        )
    values_str = ',\n'.join(sql_parts)

    people_sql = f"""
WITH ins AS (
  INSERT INTO people.people (id, first_name, last_name, source, tags, status)
  VALUES {values_str}
  RETURNING id, first_name, last_name
)
SELECT id, first_name, last_name FROM ins;
"""

    print(f"\n⏳ Inserting {len(candidates)} people...")
    r = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
         '-d', 'people_unified', '-t', '-A', '-c', people_sql],
        capture_output=True, text=True
    )

    if r.returncode != 0:
        print(f"❌ People insert failed: {r.stderr}")
        return

    # Parse IDs (last numeric line pattern per skill pitfall)
    id_map = {}
    for line in r.stdout.strip().split('\n'):
        parts = line.split('|')
        if len(parts) == 3 and parts[0].strip().isdigit():
            id_map[(parts[1].strip(), parts[2].strip())] = int(parts[0].strip())

    print(f"  Got {len(id_map)} IDs")

    # Build email inserts
    email_parts = []
    for c in candidates:
        key = (c['first_name'], c['last_name'])
        if key not in id_map:
            print(f"  ⚠️ No ID for {c['first_name']} {c['last_name']}")
            continue
        pid = id_map[key]
        em = c['email'].replace("'", "''")
        email_parts.append(f"  ({pid}, '{em}', 'blog-scout')")

    email_values = ',\n'.join(email_parts)
    email_sql = f"INSERT INTO people.emails (person_id, email, source) VALUES {email_values} ON CONFLICT DO NOTHING;"

    r2 = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
         '-d', 'people_unified', '-c', email_sql],
        capture_output=True, text=True
    )
    print(f"  Emails: {r2.stdout.strip()}")


if __name__ == '__main__':
    main()
