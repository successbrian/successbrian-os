#!/usr/bin/env python3
"""
Blog Scout Topic Search v3 - Efficient Edition (Aug 30, 2026)

GitHub repo topic/keyword search for fresh blog-related repos.
Uses DB-level dedup (targeted + ON CONFLICT) instead of bulk-loading
209M+ rows into Python memory (which takes 7+ minutes and never completes
in blog_scout_topic_search.py).

Pipeline:
  1. Search GitHub API by topic/keyword (60 req/hr unauthenticated budget)
  2. Pre-verify each repo with git clone --depth=1 (20s timeout)
  3. Clone at depth 100 (60s timeout) - sufficient for theme/starter repos
  4. Extract contributors: git log --format=an|ae
  5. Filter: BOT_NAME, BAD_EMAIL, COMPANY_EMAIL, is_bad_name
  6. Dedup: blog-scout-specific data only (~5K rows, ~1 sec) + ON CONFLICT DO NOTHING
  7. Insert: INSERT ... RETURNING id (no explicit id - avoids setval+nextval race)

NOTE: This script avoids all regex backslash patterns to prevent JSON
encoding issues. String methods are used instead where possible.
"""
import os, shutil, subprocess, html, time
import psycopg2
import psycopg2.extras
import requests

HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-scout-agent)', 'Accept': 'application/vnd.github.v3+json'}
HB = "https://api.github.com"
API_DELAY = 1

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
    "topic:next-blog",
    "next.js+blog",
    "personal+website+template",
    "blog+monetization",
    "blog+seo",
    "blog+income",
    "start+a+blog",
]

# --- FILTERS (string-based, no backslash regex) ---

BOT_KEYWORDS = ['bot', 'dependabot', 'renovate', 'github-actions', 'copilot',
                'swe-agent', 'weblate', 'the gitter badger', 'hosted weblate',
                'the team', 'codecov', 'squer', 'ci skip', 'suspender']

BAD_EMAIL_SUBSTRINGS = [
    '@users.noreply.github.com', 'noreply', 'no-reply', 'donotreply',
    'notifications@', 'mailinator', '.corp', '.internal', '.default',
    '.local', '.home', '@example.',
    'dependabot', 'renovate', 'github-actions', 'copilot', 'swe-agent',
    'bot@', 'weblate.', '@git.wordpress.org',
]

COMPANY_EMAIL_DOMAINS = [
    '@onmicrosoft.com', '@99cloud.net', '@vercel.com', '@linkedin.com',
    '@sugarlabs.org', '@meilleursagents.com', '@procensus.com', '@cqse.eu',
    '@holisticon.de', '@ironsummitmedia.com', '@dppl.com', '@singular-it.de',
    '@webpro.nl', '@dfkhelper.com', '@shadcn.com', '@gatsbyjs.com',
    '@redhat.com', '@splunk.com', '@automattic.com', '@rtcamp.com',
    '@alleyinteractive.com', '@spryker.com', '@senacor.com', '@wiredot.fi',
    '@foxnet.fi', '@neos.io', '@sandstorm.de', '@sandstorm-media.de',
    '@sitegeist.de', '@flownative.com', '@mindscreen.de', '@netlogix.de',
    '@zwei14.de', '@techniconcept.ch', '@kapelan.com', '@punkt.de',
    '@yeebase.com', '@isinett.de', '@netresearch.de', '@dfau.de',
    '@d-s-b.jp', '@weissheiten.at', '@ongoing.ch', '@bluem.net',
    '@craftcms.com', '@pixelandtonic.com', '@codemonauts.com',
    '@dantona.be', '@glue.be', '@funko.com', '@connectical.com',
    '@developion.com', '@emico.nl', '@dolphiq.nl', '@lfamachines.com',
    '@reelworx.at', '@tibe.no', '@3by5.no', '@punchbuggy.com.au',
    '@union.co', '@neplanet.com', '@servusalps.com', '@vividvisions.com',
    '@syncoda.nl', '@typo3.org', '@typo3.com', '@wazum.com',
    '@ambranet.de', '@devsk.io', '@microstrategy.com', '@lookback.io',
    '@derivco.co.za', '@grrr.nl', '@tui.de', '@silexlabs.org',
    '@lundgrenlindqvist.se', '@nitsan.ai', '@rostock-ahoi.de',
    '@synology.com', '@fsfe.org', '@thenewdynamic.com', '@genodata.de',
    '@users.sourceforge.net', '@anonaddy.me', '@pge.com', '@esstudio.nl',
    '@p-m.si', '@freeagent.com', '@sinch.com', '@ibm.com',
    '@linux.vnet.ibm.com', '@gitbook.io', '@gitbook.com', '@astro.build',
    '@write.as', '@swmansion.com', '@invision.de', '@rockettheme.com',
    '@getgrav.org', '@gohugo.io', '@cloudflare.com', '@mozilla.com',
    '@canonical.com', '@scaleway.com', '@schneider-electric.com',
    '@flextype.org', '@gnu.org', '@gnome.org', '@igalia.com',
    '@softwire.com', '@gymglish.com', '@greenbone.net', '@wearejust.com',
    '@wildfish.com', '@succont.de', '@infrabit.de', '@degoya.de',
    '@mrsenko.com', '@uni-bremen.de', '@google.com', '@sap.com',
    '@ghost.org', '@tryghost.com', '@opensuse.org', '@bytedance.com',
    '@roserocket.com', '@shopify.com', '@adobe.com', '@jetbrains.com',
    '@palantir.com', '@kbrwadventure.com', '@silensoft.com', '@bam.tech',
    '@lethalwebapps.com', '@designorant.com', '@webkadabra.com',
    '@multunus.com', '@workbenchteam.com',
    '@fintela.io', '@datum.net', '@seqtek.com',
    '@goto.com', '@amazon.com', '@clever.cloud', '@bitdeli.com',
    '.ac.in', '.ac.uk', '.edu', '.gov', '.mil',
]

NON_PERSON_SUFFIXES = ['podcast', 'show', 'network', 'group', 'media',
                       'family', 'llc', 'inc', 'studio', 'productions',
                       'collective', 'university', 'society', 'church',
                       'ministry', 'gmbh', 'llp', 'ltd', 'corp',
                       'developer', 'publisher', 'agent', 'automator',
                       'automation', 'pipeline', 'expert', 'hobbyist',
                       'protocol', 'chef']

NON_PERSON_FIRST_WORDS = ['the', 'a', 'an', 'how', 'find', 'our', 'your',
                          'get', 'start', 'this', 'these', 'those', 'side',
                          'build', 'content', 'optimal', 'digital', 'impact',
                          'data', 'creative', 'couple', 'pam', 'radiant',
                          'virtual', 'confident', 'new', 'brown', 'writer',
                          'blogger', 'adsy', 'mokkup', 'gigs', 'gigaxon',
                          'feast', 'marketing', 'everything', 'simple',
                          'crazy', 'endless', 'sgt', 'books', 'tax', 'key2',
                          'spanishland', 'design', 'affiliate', 'first',
                          'last', 'captain', 'freakonomics', 'omar', 'os',
                          'thewire', 'twb', 'rick', 'brown', 'impact-pages',
                          'perfect', 'strangers', 'wonders', 'radio',
                          'show', 'network', 'readme', 'really', 'bot',
                          'ci', 'cd', 'github', 'synthetic']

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
    'Bitdeli Chef', 'Ghost Protocol',
}

ASSET_EXTENSIONS = ['.webp', '.svg', '.png', '.jpg', '.jpeg', '.gif',
                    '.woff', '.woff2', '.ttf', '.eot', '.ico', '.css',
                    '.js', '.map']

PERSONAL_DOMAINS = ['gmail.', 'googlemail.', 'outlook.', 'hotmail.',
                    'live.', 'protonmail.', 'proton.me', 'yahoo.',
                    'icloud.', 'foxmail.', '163.com', 'qq.com', 'pm.me']


def is_valid_email_format(email):
    """Basic email format check without regex."""
    if not email or '@' not in email:
        return False
    parts = email.split('@')
    if len(parts) != 2:
        return False
    local, domain = parts
    if not local or not domain:
        return False
    if '.' not in domain:
        return False
    tld = domain.rsplit('.', 1)[-1]
    if len(tld) < 2 or not tld.isalpha():
        return False
    # Reject junk local parts
    for bad in ['test', 'example', 'foo', 'bar', 'admin', 'noreply']:
        if local.lower() == bad or local.lower().startswith(bad + '.'):
            return False
    return True


def is_valid_email(email):
    """Check email is not a bot/noreply/company/asset address."""
    low = email.lower().strip()
    if not is_valid_email_format(low):
        return False
    for bad in BAD_EMAIL_SUBSTRINGS:
        if bad in low:
            return False
    for dom in COMPANY_EMAIL_DOMAINS:
        if dom in low:
            return False
    for ext in ASSET_EXTENSIONS:
        if low.endswith(ext):
            return False
    if low.startswith(('info+', 'podcasts')):
        return False
    return True


def clean_name(n):
    """Decode HTML entities, unwrap CDATA, strip brackets, collapse whitespace."""
    if not n:
        return ""
    n = html.unescape(n).strip()
    n = n.replace("<![CDATA[", "").replace("]]>", "")
    n = n.translate(str.maketrans('', '', '[](){}<>=+'))
    n = n.translate({i: ' ' for i in range(32)})
    # Collapse whitespace using split/join (no regex)
    n = ' '.join(n.split())
    # Reject names with too many combining diacritics (garbled UTF-8)
    if sum(1 for c in n if 0x300 <= ord(c) <= 0x36F) > 3:
        return ""
    return n


def is_bad_name(n):
    """Strict validation: reject show titles, brand names, bots, co-hosts."""
    if not n or not n.strip():
        return True
    n = clean_name(n)
    if not n:
        return True
    low = n.lower()
    for kw in BOT_KEYWORDS:
        if kw in low:
            return True
    if '|' in n:
        return True
    if any(c in n for c in ['^', '~', '<', '>']):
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
    if n in DROP_NAMES:
        return True
    if any(n.lower().endswith(suf) for suf in NON_PERSON_SUFFIXES):
        return True
    if any(n.lower().startswith(w) for w in NON_PERSON_FIRST_WORDS):
        return True
    if any(coh in n.lower() for coh in ['&', ' and ', 'co-host', 'feat']):
        return True
    if len(n) > 50:
        return True
    if n.count(',') > 1:
        return True
    return False


def parse_name(name):
    """Parse full name into (first_name, last_name)."""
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
    """Score email: higher = better (personal email preferred)."""
    p = 0
    low = e.lower()
    for dom in PERSONAL_DOMAINS:
        if dom in low:
            p += 100
            break
    if any(low.startswith(pf) for pf in ['contact@', 'info@', 'hello@',
        'admin@', 'support@', 'sales@', 'team@']):
        p -= 50
    return p


def search_github_topics():
    """Search GitHub API for blog-related repos by topic/keyword."""
    discovered = []
    seen = set()
    print("=== GitHub API Search ===", flush=True)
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
    return discovered


def extract_contributors(repo):
    """Clone repo at depth 100, extract unique author|email pairs."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    slug = repo.replace("/", "__")
    work = "/tmp/blogscout_v3"
    os.makedirs(work, exist_ok=True)
    path = os.path.join(work, slug)

    if os.path.exists(path):
        shutil.rmtree(path)

    # Pre-verify with shallow clone (detects auth-gated repos)
    test_p = os.path.join(work, f"_test_{slug}")
    if os.path.exists(test_p):
        shutil.rmtree(test_p)
    r = subprocess.run(
        ["git", "clone", "--quiet", "--depth=1", f"https://github.com/{repo}.git", test_p],
        capture_output=True, text=True, timeout=20, env=env)
    if r.returncode != 0:
        shutil.rmtree(test_p, ignore_errors=True)
        return None
    shutil.rmtree(test_p, ignore_errors=True)

    # Full clone at depth 100
    r = subprocess.run(
        ["git", "clone", "--quiet", f"--depth=100", f"https://github.com/{repo}.git", path],
        capture_output=True, text=True, timeout=60, env=env)
    if r.returncode != 0:
        return None

    r2 = subprocess.run(
        ["git", "-C", path, "log", "--format=%an|%ae"],
        capture_output=True, text=True, timeout=30)
    lines = sorted(set(l for l in r2.stdout.splitlines() if l.strip() and "|" in l))
    shutil.rmtree(path, ignore_errors=True)
    return lines


def main():
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
    cur = conn.cursor()

    # EFFICIENT DEDUP: only load blog-scout-specific data (small sets, ~1 sec)
    cur.execute("SELECT lower(email) FROM people.emails WHERE source='blog-scout' AND created_at > '2026-08-27'")
    existing_emails = set(r[0] for r in cur.fetchall())
    cur.execute("SELECT lower(first_name), lower(last_name) FROM people.people WHERE source='blog-scout' AND created_date > '2026-08-27'")
    existing_names = set((r[0], r[1]) for r in cur.fetchall())
    conn.commit()
    print(f"DB dedup: {len(existing_emails)} blog-scout emails, {len(existing_names)} blog-scout names", flush=True)

    discovered = search_github_topics()

    seen_local_emails = set()
    seen_local_names = set()
    all_candidates = []

    for repo, desc in discovered:
        lines = extract_contributors(repo)
        if lines is None:
            print(f"  {repo}: SKIP (cannot clone)", flush=True)
            continue
        authors = {}
        for line in lines:
            parts = line.split("|", 1)
            if len(parts) != 2:
                continue
            name, email = parts
            name = clean_name(name)
            email = email.strip().lower()
            if is_bad_name(name):
                continue
            if not is_valid_email(email):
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
        if lines:
            print(f"  {repo}: {len(lines)} authors -> {repo_new} new", flush=True)

    print(f"\nTotal candidates: {len(all_candidates)}", flush=True)

    # INSERT (safe: no explicit id column, avoids setval+nextval race with msv_relative swarm)
    print("\n=== INSERTING ===", flush=True)
    inserted = 0
    skipped = 0
    for first, last, email, src_repo in all_candidates:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data) "
                    "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s) RETURNING id",
                    (first, last, psycopg2.extras.Json({
                        'source_repo': src_repo,
                        'search_method': 'github-topic-search-v3',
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
        except psycopg2.IntegrityError:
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
                        skipped += 1
                        print(f"  SKIP (dup): {first} {last} | {email}", flush=True)
            except Exception as e2:
                conn.rollback()
                print(f"  ERROR: {first} {last}: {e2}", flush=True)
                skipped += 1
        except Exception as e:
            conn.rollback()
            print(f"  ERROR: {first} {last} | {email}: {e}", flush=True)
            skipped += 1

    conn.close()
    shutil.rmtree("/tmp/blogscout_v3", ignore_errors=True)
    print(f"\n=== SUMMARY: {inserted} inserted, {skipped} skipped, from {len(all_candidates)} candidates across {len(discovered)} repos ===", flush=True)
    return inserted


if __name__ == '__main__':
    main()
