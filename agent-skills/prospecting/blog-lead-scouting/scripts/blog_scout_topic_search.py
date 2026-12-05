#!/usr/bin/env python3
"""
Blog Scout Topic Search — v3.2 (Aug 29, 2026)
NEW PRIMARY METHOD: GitHub repository topic + keyword search for fresh
blog-related repos whose contributor pools have NOT been harvested by
deep SSG/CMS sweeps.

Pipeline:
  1. Search GitHub API by topic/keyword (60 req/hr unauthenticated budget)
  2. Pre-verify each repo with git clone --depth=1 (20s timeout)
  3. Clone at depth 100 (60s timeout) — sufficient for theme/starter repos
  4. Extract contributors: git log --format=%an|%ae
  5. Filter: BOT_NAME, BAD_EMAIL, COMPANY_EMAIL, is_bad_name
  6. Dedup against ALL sources (all emails + all names in people_unified)
  7. Safe INSERT: INSERT ... RETURNING id (NO explicit id column — avoids
     setval+nextval race condition with concurrent msv_relative swarm)

Usage: python3 blog_scout_topic_search.py
DB: people_unified on localhost, user=successbrian, no password
"""
import re, os, shutil, subprocess, html, time
import psycopg2
import psycopg2.extras
import requests

# ============================================================
# CONFIG
# ============================================================
SEARCH_QUERIES = [
    "topic:jekyll-theme",
    "topic:hugo-theme",
    "topic:hexo-theme",
    "topic:gatsby-starter",
    "topic:eleventy-theme",
    "topic:eleventy",
    "topic:static-site-generator",
    "blog+template",
    "personal+blog+template",
    "mini+blog+template",
]
CLONE_DEPTH = 100
PREVERIFY_TIMEOUT = 20
CLONE_TIMEOUT = 60
GIT_LOG_TIMEOUT = 30
API_DELAY = 1  # 1s between API calls (stay within 60/hr budget)

# ============================================================
# FILTERS (proven across many sessions, see filter-dedupe.py)
# ============================================================
BOT_NAME = re.compile(
    r"\[bot\]|\bbot\b|dependabot|renovate|github-actions|copilot|swe-agent|weblate|"
    r"the gitter badger|hosted weblate|\bthe team\b|codecov|img src|onerror|alert\(",
    re.IGNORECASE,
)
BAD_EMAIL = re.compile(
    r"@users\.noreply\.github\.com|noreply|no-reply|donotreply|notifications?@|"
    r"weblate\.|@git\.wordpress\.org|mailinator\.com|\.corp\.|\.internal\b|"
    r"\.default\b|dependabot|renovate|github-actions|copilot|swe-agent",
    re.IGNORECASE,
)
COMPANY_EMAIL = re.compile(
    r"@onmicrosoft\.com|@99cloud\.net|@vercel\.com|@linkedin\.com|@sugarlabs\.org|"
    r"@meilleursagents\.com|@procensus\.com|@cqse\.eu|@holisticon\.de|"
    r"@ironsummitmedia\.com|@dppl\.com|@singular-it\.de|@webpro\.nl|"
    r"@dfkhelper\.com|@shadcn\.com|@gatsbyjs\.com|@redhat\.com|@splunk\.com|"
    r"@automattic\.com|@rtcamp\.com|@alleyinteractive\.com|@spryker\.com|"
    r"@senacor\.com|@wiredot\.fi|@foxnet\.fi|"
    r"@neos\.io|@sandstorm\.de|@sandstorm-media\.de|@sitegeist\.de|@flownative\.com|"
    r"@mindscreen\.de|@netlogix\.de|@zwei14\.de|@techniconcept\.ch|@kapelan\.com|"
    r"@punkt\.de|@yeebase\.com|@isinett\.de|@netresearch\.de|@dfau\.de|@d-s-b\.jp|"
    r"@weissheiten\.at|@ongoing\.ch|@bluem\.net|@craftcms\.com|@pixelandtonic\.com|"
    r"@codemonauts\.com|@dantona\.be|@glue\.be|@funko\.com|@connectical\.com|"
    r"@developion\.com|@emico\.nl|@dolphiq\.nl|@lfamachines\.com|@reelworx\.at|"
    r"@tibe\.no|@3by5\.no|@punchbuggy\.com\.au|@union\.co|@neplanet\.com|"
    r"@servusalps\.com|@vividvisions\.com|@syncoda\.nl|@typo3\.org|@typo3\.com|"
    r"@wazum\.com|@ambranet\.de|@devsk\.io|@microstrategy\.com|@lookback\.io|"
    r"@derivco\.co\.za|@grrr\.nl|@tui\.de|@silexlabs\.org|@lundgrenlindqvist\.se|"
    r"@nitsan\.ai|@rostock-ahoi\.de|"
    r"@synology\.com|@fsfe\.org|@thenewdynamic\.com|@genodata\.de|"
    r"@users\.sourceforge\.net|@anonaddy\.me|"
    r"@pge\.com|@esstudio\.nl|@p-m\.si|@freeagent\.com|@sinch\.com|@ibm\.com|"
    r"@linux\.vnet\.ibm\.com|"
    r"@gitbook\.io|@gitbook\.com|@astro\.build|@write\.as|@swmansion\.com|"
    r"@invision\.de|@rockettheme\.com|@getgrav\.org|@gohugo\.io|@cloudflare\.com|"
    r"@mozilla\.com|@canonical\.com|@scaleway\.com|@schneider-electric\.com|@flextype\.org|"
    r"@gnu\.org|@gnome\.org|@igalia\.com|@softwire\.com|@gymglish\.com|@greenbone\.net|"
    r"@wearejust\.com|@wildfish\.com|@succont\.de|@infrabit\.de|@degoya\.de|@mrsenko\.com|"
    r"@uni-bremen\.de|\.ac\.in$|\.ac\.uk$|"
    r"@google\.com|@sap\.com|@ghost\.org|@tryghost\.com|@opensuse\.org|"
    r"\.edu\b|\.gov\b|\.mil\b|@users\.noreply|"
    r"@bytedance\.com|@roserocket\.com|@shopify\.com|"
    r"@adobe\.com|@jetbrains\.com|@palantir\.com|@kbrwadventure\.com|@silensoft\.com|"
    r"@bam\.tech|@lethalwebapps\.com|@designorant\.com|@webkadabra\.com|"
    r"@multunus\.com|@workbenchteam\.com",
    re.IGNORECASE,
)
EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
NON_PERSON_SUFFIX = re.compile(
    r"(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|"
    r"Collective|University|Society|Church|Ministry|GmbH|LLP|Ltd|Corp)",
    re.IGNORECASE,
)
NON_PERSON_FIRST = re.compile(
    r"^(The|A|An|How|Find|Our|Your|Get|Start|This|These|Those|Side|Build|"
    r"Content|Optimal|Digital|Impact|Data|Creative|Couple|Pam|Radiant|"
    r"Virtual|Confident|New|Brown|Writer|Blogger|Adsy|Mokkup|Gigs|Gigaxon|"
    r"Feast|Marketing|Everything|Simple|Crazy|Endless|Sgt|Books|Tax|Key2|"
    r"Spanishland|Design|Affiliate|First|Last|Captain|Freakonomics|Omar|"
    r"Os|TheWire|TWB|Rick|Brown|Impact-Pages|Perfect|Strangers|Wonders|"
    r"Radio|Show|Network|README|Really|Bot|Ci|Cd|Github|Synthetic)",
    re.IGNORECASE,
)
COHOST = re.compile(r"(&| and |\bco-host\b|\bfeat\b)", re.IGNORECASE)
DROP_NAMES = {
    'Exit Five', 'Omniscient Digital', 'Miss Information',
    'Fitness Freak!', 'Launch Solid / Startups',
    'Get Shameless About Money', 'New York Times Opinion',
    'Brown Vegan', 'TWB Podcast', 'Rick Blog Podcast',
    'Purdue University', 'Optimal Living Daily LLC',
    'Mokkup.ai', 'Seoholics GmbH', 'Impact-Pages.de',
    'the CLICKQE', 'Roll Mongers Podcast Network',
    'Freakonomics Radio', 'The New York Times',
    'Andrew Schulz', 'Joe Rogan', 'Tim Ferriss',
    'Barstool Sports', 'Peak Performance', 'Environment+Energy Leader',
    'Serial Entrepreneurs', 'Colorado Press Association', 'Club Poker',
    'Open Letter Books', 'Sanchez Gaunt Capital Mgmt', 'Free Form Freakout',
    'Indie Game Academy', 'Slate Audio', 'Clemson Road Consulting',
    'Host: Martin Willis', 'Ben Thompson / James Allworth',
    'Perfect Strangers', 'Dandies Tapir7y', 'Me Ontherecord',
    'Wonders', 'Radio', 'Show', 'Network',
    'README Critic', 'Really Him', 'Rise Ledger',
    'Zee Agency', 'GitHub Student', 'GitHub Teacher',
}

def clean_name(n):
    n = html.unescape(n).strip()
    n = re.sub(r"<!\[cdata\[(.*?)\]\]>", r"\1", n, flags=re.IGNORECASE)
    n = re.sub(r"[()<>\[\]]", " ", n)
    n = re.sub(r"[\x00-\x1f\x7f]", " ", n)
    n = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]", " ", n)
    n = re.sub(r"\s*\[.*?\]\s*", " ", n).strip()
    n = re.sub(r'\s*\(.*?\)\s*', ' ', n).strip()
    n = re.sub(r'"([^"]*)"', " ", n)
    n = re.sub(r"\s+", " ", n).strip()
    if sum(1 for c in n if 0x300 <= ord(c) <= 0x36F) > 3:
        return ""
    return n

def is_bad_name(n):
    if not n or not n.strip():
        return True
    n = clean_name(n)
    if not n:
        return True
    if BOT_NAME.search(n):
        return True
    if "|" in n:
        return True
    if re.search(r"[\^~<>`]", n):
        return True
    words = n.split()
    if len(words) < 2:
        return True
    for w in words:
        if len(w) < 2:
            return True
    if n == n.upper() and any(c.isalpha() for c in n):
        return True
    if words[0][0].isalpha() and words[0][0].islower() and words[0].isascii():
        return True
    if n in ('GitHub Student', 'GitHub Teacher'):
        return True
    if NON_PERSON_SUFFIX.search(n):
        return True
    if NON_PERSON_FIRST.search(n):
        return True
    if COHOST.search(n):
        return True
    if len(n) > 50:
        return True
    if n.count(',') > 1:
        return True
    if n in DROP_NAMES:
        return True
    return False

def parse_name(name):
    n = clean_name(name)
    if ',' in n:
        parts = [p.strip() for p in n.split(',')]
        for p in parts:
            if not is_bad_name(p) and len(p.split()) >= 2:
                n = p
                break
    parts = n.split()
    if len(parts) >= 2:
        return parts[0], ' '.join(parts[1:])
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def email_priority(e):
    p = 0
    low = e.lower()
    if re.search(r"@(gmail|googlemail|outlook|hotmail|live|protonmail|proton\.me|Yahoo|icloud|foxmail|163\.com|qq\.com|pm\.me)\.", low):
        p += 100
    if low.startswith(("contact@", "info@", "hello@", "admin@", "support@", "sales@", "team@")):
        p -= 50
    return p

def main():
    # Load DB dedup data
    print("Loading DB dedup data...", flush=True)
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    conn.autocommit = False
    cur = conn.cursor()
    cur.execute("SELECT lower(email) FROM people.emails")
    existing_emails = set(r[0] for r in cur.fetchall())
    cur.execute("SELECT lower(first_name), lower(last_name) FROM people.people WHERE first_name IS NOT NULL AND last_name IS NOT NULL")
    existing_names = set((r[0], r[1]) for r in cur.fetchall())
    print(f"DB: {len(existing_emails)} emails, {len(existing_names)} names", flush=True)

    # Search GitHub API
    HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-scout-agent)', 'Accept': 'application/vnd.github.v3+json'}
    HB = "https://api.github.com"
    discovered = []
    seen = set()
    print("\n=== GitHub API Search ===", flush=True)
    for q in SEARCH_QUERIES:
        url = f"{HB}/search/repositories?q={requests.utils.quote(q)}&sort=stars&per_page=10"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code == 403:
                print(f"  Rate limited at '{q}'", flush=True)
                break
            data = resp.json()
            for r in data.get('items', []):
                fn = r['full_name']
                if fn not in seen:
                    seen.add(fn)
                    discovered.append((fn, r.get('description', '') or ''))
            print(f"  '{q}': {len(data.get('items', []))} repos", flush=True)
        except Exception as e:
            print(f"  '{q}': {e}", flush=True)
        time.sleep(API_DELAY)

    print(f"\nDiscovered {len(discovered)} repos", flush=True)

    # Clone + extract
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    WORK = "/tmp/blogscout_topic"
    os.makedirs(WORK, exist_ok=True)
    all_candidates = []
    seen_local_emails = set()
    seen_local_names = set()

    for repo, desc in discovered:
        slug = repo.replace("/", "__")
        # Pre-verify
        test_p = f"{WORK}/_test_{slug}"
        if os.path.exists(test_p):
            shutil.rmtree(test_p)
        r = subprocess.run(
            ["git", "clone", "--quiet", "--depth=1", f"https://github.com/{repo}.git", test_p],
            capture_output=True, text=True, timeout=PREVERIFY_TIMEOUT, env=env)
        if r.returncode != 0:
            shutil.rmtree(test_p, ignore_errors=True)
            continue
        shutil.rmtree(test_p, ignore_errors=True)

        # Clone at depth CLONE_DEPTH
        path = f"{WORK}/{slug}"
        if os.path.exists(path):
            shutil.rmtree(path)
        r = subprocess.run(
            ["git", "clone", "--quiet", f"--depth={CLONE_DEPTH}", f"https://github.com/{repo}.git", path],
            capture_output=True, text=True, timeout=CLONE_TIMEOUT, env=env)
        if r.returncode != 0:
            continue
        r2 = subprocess.run(
            ["git", "-C", path, "log", "--format=%an|%ae"],
            capture_output=True, text=True, timeout=GIT_LOG_TIMEOUT)
        lines = sorted(set(l for l in r2.stdout.splitlines() if l.strip() and "|" in l))
        shutil.rmtree(path, ignore_errors=True)

        # Extract + filter
        authors = {}
        for line in lines:
            name, email = line.split("|", 1)
            name = clean_name(name)
            email = email.strip().lower()
            if is_bad_name(name):
                continue
            if BAD_EMAIL.search(email):
                continue
            if COMPANY_EMAIL.search(email):
                continue
            if not EMAIL_RE.match(email):
                continue
            authors.setdefault(name, set()).add(email)

        repo_new = 0
        for name, emails in authors.items():
            best = sorted(emails, key=lambda e: -email_priority(e))[0]
            first, last = parse_name(name)
            if not first or not last:
                continue
            if best in existing_emails or best in seen_local_emails:
                continue
            name_key = (first.lower(), last.lower())
            if name_key in existing_names or name_key in seen_local_names:
                continue
            seen_local_emails.add(best)
            seen_local_names.add(name_key)
            all_candidates.append((first, last, best, repo))
            repo_new += 1
        if repo_new:
            print(f"  {repo}: {len(lines)} authors → {repo_new} new", flush=True)

    print(f"\nTotal candidates: {len(all_candidates)}", flush=True)

    # Insert (safe: no explicit id column)
    print("\n=== INSERTING ===", flush=True)
    inserted = 0
    for first, last, email, src_repo in all_candidates:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data) "
                    "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s) RETURNING id",
                    (first, last, psycopg2.extras.Json({
                        'source_repo': src_repo,
                        'search_method': 'github-topic-search',
                    }))
                )
                pid = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING",
                    (pid, email))
                cur.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
                conn.commit()
                inserted += 1
                print(f"  INSERTED: {first} {last} | {email} (id={pid}) | {src_repo}", flush=True)
        except psycopg2.IntegrityError as e:
            conn.rollback()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' ORDER BY id DESC LIMIT 1",
                        (first, last))
                    row = cur.fetchone()
                    if row:
                        pid = row[0]
                        cur.execute(
                            "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING",
                            (pid, email))
                        cur.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
                        conn.commit()
                        inserted += 1
                        print(f"  INSERTED (race-recovery): {first} {last} | {email} (id={pid})", flush=True)
                    else:
                        print(f"  SKIP (dup): {first} {last} | {email}", flush=True)
            except Exception as e2:
                conn.rollback()
                print(f"  ERROR: {first} {last}: {e2}", flush=True)
        except Exception as e:
            conn.rollback()
            print(f"  ERROR: {first} {last} | {email}: {e}", flush=True)

    conn.close()
    shutil.rmtree(WORK, ignore_errors=True)
    print(f"\n=== SUMMARY: {inserted} inserted from {len(all_candidates)} candidates across {len(discovered)} repos ===", flush=True)

if __name__ == '__main__':
    main()
