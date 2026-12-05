#!/usr/bin/env python3
"""Business Credit Scout — Show HN founders + GitHub commit email extraction.
Proven approach per business-credit-scout-showhn-github skill.
Finds founders showcasing products on HN, extracts real names + commit emails from GitHub.
"""
import json, re, time, subprocess, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta

HN_API = "https://hn.algolia.com/api/v1/search"
GH_COMMITS_API = "https://api.github.com/search/commits"
GH_USERS_API = "https://api.github.com/users/"
FB_API = "https://hacker-news.firebaseio.com/v0/user/"

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
CUTOFF_TS = int((datetime.now() - timedelta(days=365)).timestamp())  # 1 year window

# Skip role-based / corporate / bot emails
SKIP_DOMAINS = {
    'gmail.com', 'google.com', 'github.com', 'googlegroups.com',
    'microsoft.com', 'amazon.com', 'apple.com', 'meta.com', 'netflix.com',
    'uber.com', 'linkedin.com', 'twitter.com', 'ycombinator.com',
    'stanford.edu', 'harvard.edu', 'mit.edu', 'aol.com', 'yahoo.com',
    'outlook.com', 'hotmail.com', 'live.com', 'msn.com',
    'amazon.com', 'google.com', 'apple.com', 'intel.com', 'nvidia.com',
    'oracle.com', 'ibm.com', 'amazon.com',
}
ROLE_PREFIX = {'info', 'contact', 'hello', 'admin', 'support', 'team', 'jobs',
               'careers', 'hr', 'press', 'noreply', 'notify', 'root', 'git',
               'bot', 'ci', 'dev', 'build', 'github', 'gitlab', 'automation'}

BAD_WORDS = {
    'founder', 'owner', 'dev', 'code', 'coder', 'hacker', 'maker', 'creator',
    'engineer', 'developer', 'designer', 'consultant', 'freelance', 'startup',
    'business', 'credit', 'loan', 'funding', 'money', 'capital', 'accounting',
    'marketing', 'sales', 'support', 'admin', 'contact', 'hello', 'hi', 'hey',
    'team', 'office', 'staff', 'user', 'test', 'admin', 'system', 'bot',
    'github', 'git', 'ci', 'cd', 'build', 'deploy', 'release', 'nightly',
    'jenkins', 'weblate', 'transbot', 'localizer', 'daemon', 'script',
    'example', 'test', 'sample', 'placeholder', 'yourname', 'nobody',
    'anyone', 'anonymous', 'username', 'subscriber', 'unsubscribe',
    'noreply', 'notification', 'notifications',
}

def hf(url, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': 'SuccessBrianOS-CreditScout/1.0'})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())

def pg(sql, timeout=15):
    p = subprocess.run(['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
                        '-d', 'people_unified', '-t', '-A', '-c', sql],
                       capture_output=True, text=True, timeout=timeout)
    return p.stdout.strip(), p.stderr.strip(), p.returncode

def valid_email(email):
    if not email or '@' not in email:
        return False
    lp, dom = email.lower().split('@', 1)
    if dom in SKIP_DOMAINS or any(d in dom for d in ['.edu', '.gov', '.mil', '.ac.']):
        return False
    base = lp.split('+')[0]
    if base in ROLE_PREFIX or base.split('.')[0] in ROLE_PREFIX:
        return False
    if base in {'test', 'noreply', 'no-reply'}:
        return False
    if len(base) < 2:
        return False
    return True

def valid_name(first, last):
    if not first or not last:
        return False
    f, l = first.strip(), last.strip()
    if len(f) < 2 or len(l) < 2:
        return False
    if len(f) > 15 or len(l) > 20:
        return False
    if not f.isalpha() or not l.isalpha():
        return False
    fl, ll = f.lower(), l.lower()
    if fl in BAD_WORDS or ll in BAD_WORDS:
        return False
    if fl in {'mr', 'mrs', 'ms', 'dr', 'sir', 'lord', 'king', 'ninja', 'wizard',
               'ghost', 'demon', 'angel', 'master', 'chief', 'captain', 'boss'}:
        return False
    # consonant-only 3-char surnames = initials
    if len(l) == 3 and not any(c in 'aeiouy' for c in ll):
        return False
    # reject single-letter + consonant-only
    if len(f) == 1 and not f.lower() in {'a', 'e', 'i', 'o'}:
        return False
    return True

def parse_name_from_email(email):
    local = email.split('@')[0].lower().split('+')[0]
    for sep in ('.', '_', '-'):
        if sep in local:
            parts = [p for p in local.split(sep) if len(p) >= 2]
            if len(parts) >= 2:
                first, last = parts[0], parts[-1]
                if valid_name(first, last):
                    return first.capitalize(), last.capitalize()
    # Single word local part — try domain as surname
    for sep in ('.', '_', '-'):
        if sep in local and len(local.split(sep)[0]) >= 3:
            first = local.split(sep)[0]
            domain_parts = email.split('@')[1].split('.')
            if len(domain_parts) >= 2:
                last = domain_parts[0]
                if valid_name(first, last):
                    return first.capitalize(), last.capitalize()
    return None

def email_exists(email):
    sql = f"SELECT 1 FROM people.emails WHERE lower(email)=lower('{email.replace(chr(39), chr(39)*2)}') LIMIT 1;"
    out, _, rc = pg(sql)
    return out.strip() == '1'

def insert_person(first, last, email, source='credit-scout'):
    if email_exists(email):
        return None, 'exists'
    fe, le = first.replace("'", "''"), last.replace("'", "''")
    ee = email.lower().replace("'", "''")
    _, _, rc = pg(f"""INSERT INTO people.people
        (first_name, last_name, source, tags, status, created_date)
        VALUES ('{fe}', '{le}', '{source}',
                ARRAY['business_credit', 'entrepreneur'], 'new', NOW());""")
    if rc != 0:
        return None, 'err_insert'
    out, _, _ = pg(f"SELECT id FROM people.people WHERE first_name='{fe}' AND last_name='{le}' AND source='{source}' ORDER BY id DESC LIMIT 1;")
    if not out.strip().isdigit():
        return None, 'err_id'
    pid = int(out.strip())
    _, _, _ = pg(f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{ee}', '{source}') ON CONFLICT DO NOTHING;")
    return pid, 'ok'

def search_hn_showhn():
    """Search HN for Show HN stories by founders."""
    queries = [
        '"show hn" founder', '"show hn" bootstrapped', '"show hn" solo',
        '"show hn" business', '"show hn" startup', '"show hn" saas',
        '"show hn" indie', '"show hn" company', '"show hn" launched',
        '"show hn" product',
    ]
    authors = {}
    for q in queries:
        try:
            params = urllib.parse.urlencode({
                'query': q, 'tags': 'story', 'hitsPerPage': 25,
                'numericFilters': f'created_at_i>{CUTOFF_TS}'
            })
            url = f"{HN_API}?{params}"
            data = hf(url, timeout=20)
            for story in data.get('hits', []):
                author = story.get('author', '')
                if author and author not in authors:
                    title = story.get('title', '')
                    url_story = story.get('story_url') or story.get('url', '')
                    authors[author] = {'title': title, 'url': url_story}
            print(f"  [{q}] -> {len(data.get('hits', []))} stories, {len(authors)} unique authors")
        except Exception as e:
            print(f"  [{q}] ERROR: {e}")
        time.sleep(0.3)
    return authors

def get_github_commit_email(username):
    """Search GitHub commits for a username, return (real_name, email)."""
    try:
        params = urllib.parse.urlencode({'q': f'author:{username}', 'per_page': 10})
        url = f"{GH_COMMITS_API}?{params}"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'SuccessBrianOS-CreditScout/1.0',
            'Accept': 'application/vnd.github.cloak-preview+json'
        })
        data = json.loads(urllib.request.urlopen(req, timeout=15).read())
        for item in data.get('items', []):
            c = item.get('commit', {}).get('author', {})
            email = (c.get('email') or '').lower()
            name = (c.get('name') or '').strip()
            if email and '@' in email and 'noreply' not in email:
                if not valid_email(email):
                    continue
                # Use commit author name if real, else try GitHub profile
                real_name = name if name and len(name.split()) >= 2 else None
                if not real_name:
                    # Try GitHub profile
                    try:
                        req2 = urllib.request.Request(f"{GH_USERS_API}{username}",
                            headers={'User-Agent': 'SuccessBrianOS-CreditScout/1.0'})
                        prof = json.loads(urllib.request.urlopen(req2, timeout=10).read())
                        gh_name = (prof.get('name') or '').strip()
                        if gh_name and len(gh_name.split()) >= 2:
                            real_name = gh_name
                    except:
                        pass
                if not real_name:
                    # Derive from email
                    real_name = parse_name_from_email(email)
                if real_name and valid_name(real_name[0], real_name[1]):
                    return real_name[0], real_name[1], email
        return None, None, None
    except urllib.error.HTTPError as e:
        if e.code == 403:
            print(f"    GitHub API rate-limited for {username}")
        return None, None, None
    except Exception:
        return None, None, None

def main():
    print(f"=== SHOW HN + GitHub Commit Scout ===")
    print(f"Time: {datetime.now().isoformat()}")
    print(f"\n[*] Phase 1: Discovering founder authors via Show HN stories...")
    authors = search_hn_showhn()
    print(f"\n[*] Found {len(authors)} unique founder authors to profile-check")

    prospects = []
    skipped = 0
    for i, (username, info) in enumerate(authors.items()):
        if len(prospects) >= 8:
            break
        try:
            first, last, email = get_github_commit_email(username)
            if first and last and email:
                if not email_exists(email):
                    prospects.append((first, last, email, username))
                    print(f"  + {first} {last} <{email}> via {username} (HN: {info['title'][:80]})")
                else:
                    print(f"  ~ Already exists: {email} (via {username})")
                    skipped += 1
            else:
                skipped += 1
        except Exception as e:
            print(f"  [!] {username}: {e}")
            skipped += 1
        time.sleep(1)  # GitHub API rate limit: 10 req/min unauthenticated

    print(f"\n[*] Found {len(prospects)} new prospects ({skipped} skipped/rate-limited/existing)")
    print(f"{'='*50}")

    inserted = 0
    for first, last, email, username in prospects:
        pid, status = insert_person(first, last, email)
        if pid:
            print(f"  ✓ Inserted: {first} {last} <{email}> id={pid}")
            inserted += 1
        else:
            print(f"  ✗ {first} {last} <{email}> -> {status}")

    print(f"\n==== FINAL ====")
    print(f"Inserted: {inserted} | Skipped: {len(prospects) - inserted}")
    return inserted

if __name__ == '__main__':
    main()