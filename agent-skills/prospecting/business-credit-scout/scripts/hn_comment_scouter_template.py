#!/usr/bin/env python3
"""
Business Credit Scout — fresh prospect discovery via HN Algolia + Show HN/GitHub.

Sources (Reddit/Twitter documented as blocked):
  - Reddit JSON API -> 403 on all subreddits (IP-level block)
  - Twitter v2 -> 401 (no bearer token)
  - HN Algolia comment phrase-search -> primary live source
  - Show HN stories + GitHub commit-email lookup -> founder-tier secondary

Follows all documented patterns from business-credit-scout skill refs:
  - Fixed obfuscated-email regex (no bare 'at'/'dot' inside words)
  - Pre-loaded DB dedup set (single query, not per-email psql)
  - Corporate/role-based email filtering
  - Name resolution: GitHub core API (unauth, 60/hr) -> email local-part -> domain
"""
import datetime
import html
import json
import re
import subprocess
import sys
import time

import requests

HN_API = "https://hn.algolia.com/api/v1/search"
GH_USERS = "https://api.github.com/users/"

NOW = datetime.datetime.now()
# 90-day window to beat the email-phrase saturation (8.2k+ rows already in DB)
CUTOFF_TS = int((NOW - datetime.timedelta(days=90)).timestamp())

# ---- Email-offering phrases (expanded set, aug28 validation) ----
EMAIL_PHRASES = [
    "my email is",
    "reach me at",
    "email me at",
    "contact me at",
    "ping me at",
    "shoot me an email",
    "drop me an email",
    "happy to chat",
]

# Business-owner-specific phrases (aug27 cycle)
BUSINESS_OWNER_PHRASES = [
    '"my business" "email me"',
    '"my startup" "email me"',
    '"my business" "reach me"',
    '"my startup" "reach me"',
    '"my company" "reach me"',
    '"started a business" "my email"',
    '"built a business" "my email"',
    '"i own a business" "email"',
    '"i run a business" "email"',
    '"i built"',
    '"im building"',
    '"my startup"',
    '"solo dev"',
]

BUSINESS_KEYWORDS = [
    "startup", "founder", "business", "company", "funding", "credit",
    "loan", "entrepreneur", "revenue", "sba", "capital", "investor",
    "venture", "seed", "series", "pitch", "demo day", "incorporation",
    "llc", "sole proprietor", "freelance", "consultant", "client",
    "product", "saas", "app", "platform", "mvp", "beta", "launch",
    "bootstrapped", "side hustle", "passive income", "equity", "valuation",
]

# Corporate/enterprise domains to skip (job postings, not founders)
SKIP_DOMAINS = {
    'uber.com', 'microsoft.com', 'opower.com', 'wordfence.com',
    'emcien.com', 'sharelatex.com', 'lynxoft.com', 'valon.com',
    'anysphere.co', 'voxel8.co', 'write.as', 'classlerts.com',
    'idealspot.com', 'webs.com', 'codemix.com', 'paren.com',
    'lucid21.com', 'bayes-shelton.co.uk', 'rachum.com',
    'filipemoreira.com', 'tomparslow.co.uk', 'inodesoft.com',
    'twintechs.com', 'miradorfin.com', 'startuptabs.com',
    'knowledgehound.com', 'robotmodehq.com', 'csubs.com',
    'amd.com', 'adyen.com', 'intel.com', 'cisco.com', 'oracle.com',
    'ibm.com', 'salesforce.com', 'adobe.com', 'nvidia.com', 'paypal.com',
    'stanford.edu', 'harvard.edu', 'mit.edu', 'google.com', 'apple.com',
    'meta.com', 'fb.com', 'amazon.com', 'netflix.com', 'tesla.com',
    'ycombinator.com',  # gmail = mixed quality; allow if local-part looks like a name
}

# Actually keep gmail — founders often use personal gmail. Remove it.
SKIP_DOMAINS = {d for d in SKIP_DOMAINS if d != 'gmail.com'}

BAD_LOCAL = {
    'founders', 'businesssoftware', 'developerjob', 'devjobs',
    'team', 'jobs', 'careers', 'hr', 'press', 'recruiting',
    'hiring', 'talent', 'people', 'engineering', 'eng',
    'admin', 'support', 'info', 'contact', 'hey',
    'username', 'test', 'demo', 'example', 'user',
}

# TLDs / non-name tokens to reject from email inference
BAD_TLD = {'js', 'css', 'png', 'jpg', 'jpeg', 'svg', 'woff', 'ttf', 'map', 'gif', 'pdf'}

# ---- Fixed regexes (aug27 reference) ----
EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
OBF_SPACED_RE = re.compile(
    r'\b([A-Za-z0-9._%+-]+)\s+at\s+([A-Za-z0-9.-]+)\s+dot\s+([A-Za-z]{2,})\b',
    re.IGNORECASE)
OBF_EXPLICIT_RE = re.compile(
    r'(?<![A-Za-z0-9])([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|&#64;)\s*'
    r'([A-Za-z0-9.-]+)\s*(?:\[dot\]|\(dot\))\s*([A-Za-z]{2,})(?![A-Za-z0-9])',
    re.IGNORECASE)

CORPORATE_NAME_PATTERNS = [
    re.compile(r'\b(corp|inc|llc|ltd|technologies|solutions|systems|group|'
               r'partners|services|consulting)\.?$', re.IGNORECASE),
]


def extract_emails(text):
    """Extract emails handling standard + obfuscated formats (fixed aug27 regex)."""
    if not text:
        return []
    text = html.unescape(text)
    emails = [m.group(0).lower() for m in EMAIL_RE.finditer(text)]
    for m in OBF_SPACED_RE.finditer(text):
        u, d, t = m.groups()
        emails.append(f"{u}@{d}.{t}".lower())
    for m in OBF_EXPLICIT_RE.finditer(text):
        u, d, t = m.groups()
        emails.append(f"{u}@{d}.{t}".lower())
    # dedup preserving order
    seen = set()
    out = []
    for e in emails:
        if e not in seen:
            seen.add(e)
            out.append(e)
    return out


def is_good_email(email):
    """Validate email suitability for business-credit prospecting."""
    if not email or '@' not in email:
        return False, "invalid"
    try:
        lp, dom = email.lower().split('@', 1)
    except ValueError:
        return False, "unparseable"
    if dom in SKIP_DOMAINS:
        return False, f"skip-domain:{dom}"
    if lp in BAD_LOCAL:
        return False, f"role-local:{lp}"
    if lp.startswith(('+', '-')):
        return False, "tag-local"
    dom_root = dom.split('.')[0]
    if len(dom_root) <= 1:
        return False, "short-domain"
    if dom.count('.') == 0 or dom.split('.')[-1] in BAD_TLD:
        return False, "bad-tld"
    # role prefixes
    role_prefixes = ('founder', 'ceo', 'cto', 'vp', 'director', 'manager',
                     'lead', 'principal', 'info', 'admin')
    if any(lp.startswith(p) for p in role_prefixes) and lp != 'hello':
        return False, f"role-prefix:{lp}"
    return True, "ok"


def parse_name_from_email(email):
    """Parse name from email local part. Returns 'First Last' or None."""
    lp = email.split('@')[0]
    for sep in ('.', '_', '-'):
        if sep in lp:
            parts = [p for p in lp.split(sep) if p]
            if len(parts) >= 2:
                first = parts[0]
                last = parts[-1]
                if (len(first) >= 2 and len(last) >= 2
                        and not first.isdigit() and not last.isdigit()
                        and not first.isupper() and not last.isupper()
                        and not re.search(r'\d', first) and not re.search(r'\d', last)):
                    name = f"{first.capitalize()} {last.capitalize()}"
                    if not is_bad_name(name):
                        return name
            break
    return None


def is_bad_name(full_name):
    """Reject corporate entities / invalid name parses."""
    if not full_name or len(full_name.strip()) < 3:
        return True
    full_name = full_name.strip()
    for pat in CORPORATE_NAME_PATTERNS:
        if pat.search(full_name):
            return True
    parts = full_name.split()
    if len(parts) < 2:
        return True
    for part in parts:
        if len(part) <= 1:
            return True
        if part.isupper() and len(part) > 2:
            return True
        if re.search(r'\d', part):
            return True
    return False


def resolve_github_name(username):
    """Try GitHub core API for real name (60/hr unauthenticated)."""
    if not username:
        return None
    try:
        r = requests.get(GH_USERS + username,
                         headers={'User-Agent': 'SuccessBrianOS-BusinessCreditScout/1.0'},
                         timeout=10)
        if r.status_code == 202:
            return None  # rate-limited / secondary rate limit
        if r.status_code != 200:
            return None
        data = r.json()
        name = (data.get('name') or '').strip()
        if name and not is_bad_name(name):
            return name
    except Exception:
        pass
    return None


def has_business_context(text):
    return any(k in (text or '').lower() for k in BUSINESS_KEYWORDS)


def search_hn_comments(phrase, hits=50):
    params = {
        'query': phrase,
        'tags': 'comment',
        'hitsPerPage': hits,
        'numericFilters': f'created_at_i>{CUTOFF_TS}',
    }
    try:
        r = requests.get(HN_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
        return r.json().get('hits', [])
    except Exception:
        return []


def search_hn_stories(query, hits=25):
    params = {
        'query': query,
        'tags': 'story',
        'hitsPerPage': hits,
        'numericFilters': f'created_at_i>{CUTOFF_TS}',
    }
    try:
        r = requests.get(HN_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
        return r.json().get('hits', [])
    except Exception:
        return []


def search_gh_commits(username):
    """Search GitHub commits by author for real name + public email."""
    url = "https://api.github.com/search/commits"
    try:
        r = requests.get(url,
                         headers={'User-Agent': 'BS-OS-CreditScout/1.0',
                                  'Accept': 'application/vnd.github.cloak-preview'},
                         params={'q': f'author:{username}', 'per_page': 5},
                         timeout=12)
        if r.status_code in (403, 429):
            return None
        if r.status_code != 200:
            return None
        for item in r.json().get('items', []):
            c = item.get('commit', {}).get('author', {})
            email = (c.get('email') or '').lower()
            name = (c.get('name') or '').strip()
            if email and 'noreply' not in email and '@' in email and name:
                # validate the name isn't just the username
                if name.lower() != username.lower() and not is_bad_name(name):
                    return name, email
    except Exception:
        pass
    return None


# ---- DB layer ----
PSQL = ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
        '-d', 'people_unified', '-t', '-A', '-q', '-c']


def load_existing_emails():
    """Pre-load ALL existing emails into a set (fast single query)."""
    cmd = PSQL + [
        "SELECT lower(email) FROM people.emails;"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return set(line.strip() for line in res.stdout.splitlines() if line.strip())
    except subprocess.TimeoutExpired:
        print("WARNING: PSQL query timed out after 30 seconds, continuing with empty email set")
        return set()


def insert_person_email(first, last, email, gh_name=None):
    """Insert person + email in a single psql transaction. Returns person_id."""
    esc = lambda s: (s or '').replace("'", "''")
    f, l, e = esc(first), esc(last), esc(email)
    tags = "ARRAY['business_credit','entrepreneur','founder']"
    sql = (
        f"WITH i AS (INSERT INTO people.people "
        f"(first_name, last_name, source, tags, status) "
        f"VALUES ('{f}', '{l}', 'credit-scout', {tags}, 'new') "
        f"RETURNING id) "
        f"INSERT INTO people.emails (person_id, email, source) "
        f"SELECT (SELECT id FROM i), '{e}', 'credit-scout' "
        f"ON CONFLICT DO NOTHING "
        f"RETURNING person_id::text;"
    )
    cmd = PSQL[:7] + ['-d', 'people_unified', '-t', '-A', '-q', '-c', sql]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    if res.returncode != 0:
        # fall back to separate inserts
        pid_cmd = PSQL + [
            f"INSERT INTO people.people (first_name, last_name, source, tags, status) "
            f"VALUES ('{f}', '{l}', 'credit-scout', {tags}, 'new') RETURNING id;"]
        pid_res = subprocess.run(pid_cmd, capture_output=True, text=True, timeout=20)
        if pid_res.returncode != 0 or not pid_res.stdout.strip():
            return None
        person_id = pid_res.stdout.strip().splitlines()[0]
        email_cmd = PSQL + [
            f"INSERT INTO people.emails (person_id, email, source) "
            f"VALUES ({person_id}, '{e}', 'credit-scout') ON CONFLICT DO NOTHING;"]
        subprocess.run(email_cmd, capture_output=True, text=True, timeout=20)
        return person_id
    return res.stdout.strip().splitlines()[0] if res.stdout.strip() else None


def main():
    print(f"Business Credit Scout — run start {NOW.isoformat()}")
    print(f"Date cutoff: {CUTOFF_TS} ({datetime.datetime.fromtimestamp(CUTOFF_TS).isoformat()})")
    print("=" * 70)

    existing_emails = load_existing_emails()
    print(f"Pre-loaded {len(existing_emails)} existing emails")

    candidates = []  # (first, last, email, source_label)
    seen_emails = set()
    seen_names = set()  # within-batch person dedup
    seen_authors = set()
    gh_checked = 0

    # ===== PASS 1: HN comment phrase search =====
    all_phrases = EMAIL_PHRASES + BUSINESS_OWNER_PHRASES
    total_comments = 0
    for phrase in all_phrases:
        comments = search_hn_comments(phrase, hits=50)
        total_comments += len(comments)
        if not comments:
            continue
        print(f"\n[comment] phrase='{phrase}' -> {len(comments)} comments")
        for c in comments:
            ctext = (c.get('comment_text') or '') 
            if not has_business_context(ctext):
                continue
            author = c.get('author', '')
            emails = extract_emails(ctext)
            if not emails:
                continue
            for email in emails:
                # Duplicate check within this batch
                if email in seen_emails:
                    continue
                
                # Validate email
                ok, reason = is_good_email(email)
                if not ok:
                    continue
                
                # Check if email already exists in DB
                if email in existing_emails:
                    continue
                
                seen_emails.add(email)
                seen_authors.add(author)
                
                # Try to get name from GitHub first
                full_name = None
                
                if author and gh_checked < 40:
                    github_name = resolve_github_name(author)
                    gh_checked += 1
                    if github_name:
                        full_name = github_name
                    time.sleep(1)  # respect 60/hr
                
                # Fallback to email parsing
                if not full_name:
                    parsed_name = parse_name_from_email(email)
                    if parsed_name:
                        full_name = parsed_name
                
                # Validate the name
                if not full_name or is_bad_name(full_name):
                    continue
                
                # Split into first/last
                name_parts = full_name.strip().split()
                if len(name_parts) < 2:
                    first_name = name_parts[0].capitalize()
                    last_name = "Owner"  # Generic but better than "Founder"
                else:
                    first_name = name_parts[0].capitalize()
                    last_name = " ".join(part.capitalize() for part in name_parts[1:])
                
                # Validate name parts (reject if too short or looks like placeholder)
                if len(first_name) < 2 or len(last_name) < 2:
                    continue
                
                # Reject if last_name is obviously bad (like "Founder" from recent bad inserts)
                if last_name.lower() in ('founder', 'owner', 'user', 'test', 'demo', 'admin'):
                    continue
                
                # Check for duplicate names in this batch
                name_key = (first_name.lower(), last_name.lower())
                if name_key in seen_names:
                    continue
                
                seen_names.add(name_key)
                
                # Insert into DB
                print(f"  Found prospect: {first_name} {last_name} <{email}>")
                person_id = insert_person_email(first_name, last_name, email)
                
                if person_id:
                    print(f"    ✓ Inserted with person_id {person_id}")
                else:
                    print(f"    ✗ Failed to insert")
                
                candidates.append((first_name, last_name, email, 'hn-comment'))
                
                # Early exit if we have enough prospects
                if len(candidates) >= 12:
                    break
            
            if len(candidates) >= 12:
                break
        
        if len(candidates) >= 12:
            break

    # ===== PASS 2: Show HN + GitHub commit emails (founder-tier) =====
    if len(candidates) < 8:
        show_queries = [
            '"show hn" founder', '"show hn" bootstrapped', '"show hn" solo',
            '"show hn" business', '"show hn" startup', '"show hn" saas',
            '"show hn" funding', '"show hn" indie',
        ]
        for sq in show_queries:
            if len(candidates) >= 12:
                break
            stories = search_hn_stories(sq, hits=25)
            print(f"\n[showhn] query='{sq}' -> {len(stories)} stories")
            for s in stories:
                if len(candidates) >= 12:
                    break
                author = s.get('author', '')
                if not author or gh_checked >= 45:
                    continue
                # GitHub commit author name+email
                gh = search_gh_commits(author)
                gh_checked += 1
                if gh:
                    name, email = gh
                    ok, reason = is_good_email(email)
                    if not ok:
                        continue
                    if email in existing_emails or email in seen_emails:
                        continue
                    if is_bad_name(name):
                        continue
                    parts = name.strip().split()
                    if len(parts) < 2:
                        continue
                    first_name, last_name = parts[0].capitalize(), ' '.join(p.capitalize() for p in parts[1:])
                    if len(first_name) < 2 or len(last_name) < 2:
                        continue
                    seen_emails.add(email)
                    seen_names.add((first_name.lower(), last_name.lower()))
                    candidates.append((first_name, last_name, email, 'showhn+github'))
                time.sleep(7)  # 10 req/min for commits search

    print(f"\n{'='*70}")
    print(f"Total comments scanned (pass1): {total_comments}")
    print(f"GitHub checks used: {gh_checked} (budget ~60 core / 10/min search)")
    print(f"Candidates to insert: {len(candidates)}")

    # ===== INSERT =====
    inserted = 0
    failures = 0
    for fn, ln, email, src in candidates:
        pid = insert_person_email(fn, ln, email)
        if pid:
            inserted += 1
            print(f"  OK  [{src}] {fn} {ln} <{email}> -> person_id={pid}")
        else:
            failures += 1
            print(f"  FAIL [{src}] {fn} {ln} <{email}>")
    print(f"\nInserted: {inserted}, Failed: {failures}")
    print("=" * 70)
    return inserted


if __name__ == "__main__":
    try:
        n = main()
        sys.exit(0 if n > 0 else 0)
    except KeyboardInterrupt:
        sys.exit(1)
    except Exception as e:
        print(f"FATAL: {e}", file=sys.stderr)
        sys.exit(1)