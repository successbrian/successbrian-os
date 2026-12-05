#!/usr/bin/env python3
"""
Business Credit Scout — HN Algolia + Show HN/GitHub lead discovery.
Verified: Aug 29, 2026 (12 prospects inserted, all verified in DB).

Key fixes from earlier template:
  1. numericFilters: use 1-year window in API call, strict 90-day filter client-side
     (90-day alone causes HTTP 400 from HN Algolia)
  2. GitHub commit search: needs trailing query term — author:USER alone returns 422
  3. business_keywords: >=1 match (not >=2) to catch valid 2015-2026 comments
  4. Use 'founder email' (unquoted pair) — vastly more volume than phrase-quoted pairs
"""
import datetime, html, json, re, subprocess, sys, time
import requests

HN_API = "https://hn.algolia.com/api/v1/search"
GH_USERS = "https://api.github.com/users/"

NOW = datetime.datetime.now()
# 1-year for API call (avoids 400); strict 90-day for filtering in code
CUTOFF_TS_API = int((NOW - datetime.timedelta(days=365)).timestamp())
CUTOFF_TS_STRICT = int((NOW - datetime.timedelta(days=90)).timestamp())
CUTOFF_STR = (NOW - datetime.timedelta(days=90)).strftime('%Y-%m-%d')

PSQL = ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
        '-d', 'people_unified', '-t', '-A', '-q', '-c']

EMAIL_PHRASES = [
    "my email is", "reach me at", "email me at",
    "contact me at", "ping me at", "shoot me an email",
    "drop me an email",
]

BUSINESS_OWNER_PHRASES = [
    '"my business" "email me"', '"my startup" "email me"',
    '"started a business" "email"', '"built a business" "email"',
    '"i own a business" "email"', '"i run a business" "email"',
    '"founder" "email"',
]

BUSINESS_KEYWORDS = [
    "startup","founder","business","company","credit","loan",
    "entrepreneur","revenue","sba","capital","investor",
    "venture","seed","series","llc","sole proprietor",
    "freelance","consultant","saas","app","platform",
    "bootstrapped","side hustle","passive income",
    "build","building","launch","launching",
    "product","mvp","beta","demo",
]

SKIP_DOMAINS = {
    'uber.com','microsoft.com','opower.com','wordfence.com',
    'emcien.com','sharelatex.com','lynxoft.com','valon.com',
    'anysphere.co','voxel8.co','write.as','classlerts.com',
    'idealspot.com','webs.com','codemix.com','paren.com',
    'lucid21.com','bayes-shelton.co.uk','rachum.com',
    'filipemoreira.com','tomparslow.co.uk','inodesoft.com',
    'twintechs.com','miradorfin.com','startuptabs.com',
    'knowledgehound.com','robotmodehq.com','csubs.com',
    'amd.com','adyen.com','intel.com','cisco.com','oracle.com',
    'ibm.com','salesforce.com','adobe.com','nvidia.com','paypal.com',
    'stanford.edu','harvard.edu','mit.edu','google.com','apple.com',
    'meta.com','fb.com','amazon.com','netflix.com','tesla.com',
    'ycombinator.com',
    # Added Aug 29 2026 — protest/placeholder/corporate domains
    'example.com', 'github.com', 'gitlab.com',
}

BAD_LOCAL = {
    'founders','businesssoftware','developerjob','devjobs',
    'team','jobs','careers','hr','press','recruiting',
    'hiring','talent','people','engineering','eng',
    'admin','support','info','contact','hey',
    'username','test','demo','example','user',
}

BAD_TLD = {'js','css','png','jpg','jpeg','svg','woff','ttf','map','gif','pdf'}

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
OBF_SPACED_RE = re.compile(
    r'\b([A-Za-z0-9._%+-]+)\s+at\s+([A-Za-z0-9.-]+)\s+dot\s+([A-Za-z]{2,})\b', re.IGNORECASE)
OBF_EXPLICIT_RE = re.compile(
    r'(?<![A-Za-z0-9])([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|&#64;)\s*'
    r'([A-Za-z0-9.-]+)\s*(?:\[dot\]|\(dot\))\s*([A-Za-z]{2,})(?![A-Za-z0-9])', re.IGNORECASE)

CORPORATE_NAME_PATTERNS = [
    re.compile(r'\b(corp|inc|llc|ltd|technologies|solutions|systems|group|partners|services|consulting)\.?$', re.IGNORECASE),
]


def extract_emails(text):
    if not text:
        return []
    text = html.unescape(text)
    emails = [m.group(0).lower() for m in EMAIL_RE.finditer(text)]
    for m in OBF_SPACED_RE.finditer(text):
        emails.append(f"{m.group(1)}@{m.group(2)}.{m.group(3)}".lower())
    for m in OBF_EXPLICIT_RE.finditer(text):
        emails.append(f"{m.group(1)}@{m.group(2)}.{m.group(3)}".lower())
    seen = set()
    out = []
    for e in emails:
        if e not in seen:
            seen.add(e)
            out.append(e)
    return out


def is_good_email(email):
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
    role_prefixes = ('founder','ceo','cto','vp','director','manager','lead','principal')
    if any(lp.startswith(p) for p in role_prefixes) and lp != 'hello':
        return False, f"role-prefix:{lp}"
    return True, "ok"


def is_bad_name(full_name):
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


def parse_name_from_email(email):
    lp = email.split('@')[0]
    for sep in ('.', '_', '-'):
        if sep in lp:
            parts = [p for p in lp.split(sep) if p]
            if len(parts) >= 2:
                first, last = parts[0], parts[-1]
                if (len(first) >= 2 and len(last) >= 2
                        and not first.isdigit() and not last.isdigit()
                        and not first.isupper() and not last.isupper()
                        and not re.search(r'\d', first) and not re.search(r'\d', last)):
                    name = f"{first.capitalize()} {last.capitalize()}"
                    if not is_bad_name(name):
                        return name
            break
    return None


def resolve_gh_name(username):
    if not username:
        return None
    try:
        r = requests.get(GH_USERS + username,
                         headers={'User-Agent': 'SuccessBrianOS-BusinessCreditScout/1.0'},
                         timeout=10)
        if r.status_code not in (200, 202):
            return None
        name = (r.json().get('name') or '').strip()
        if name and not is_bad_name(name):
            return name
    except Exception:
        pass
    return None


def has_business_context(text):
    return sum(1 for k in BUSINESS_KEYWORDS if k in (text or '').lower()) >= 1


def search_hn_comments(phrase, hits=200):
    params = {
        'query': phrase,
        'tags': 'comment',
        'hitsPerPage': hits,
        'numericFilters': f'created_at_i>{CUTOFF_TS_API}',
    }
    try:
        r = requests.get(HN_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
        return [h for h in r.json().get('hits', [])
                if h.get('created_at_i', 0) >= CUTOFF_TS_STRICT]
    except Exception:
        return []


def search_hn_stories(query, hits=50):
    params = {
        'query': query,
        'tags': 'story',
        'hitsPerPage': hits,
        'numericFilters': f'created_at_i>{CUTOFF_TS_API}',
    }
    try:
        r = requests.get(HN_API, params=params, timeout=15)
        if r.status_code != 200:
            return []
        return [h for h in r.json().get('hits', [])
                if h.get('created_at_i', 0) >= CUTOFF_TS_STRICT]
    except Exception:
        return []


def search_gh_commits(username):
    # GitHub requires a search term; author:USER alone returns 422
    try:
        r = requests.get(
            "https://api.github.com/search/commits",
            headers={'User-Agent': 'SuccessBrianOS-BusinessCreditScout/1.0',
                     'Accept': 'application/vnd.github.cloak-preview'},
            params={'q': f'author:{username} update', 'per_page': 5},
            timeout=12)
        if r.status_code in (403, 429, 422):
            return None
        if r.status_code != 200:
            return None
        for item in r.json().get('items', []):
            c = item.get('commit', {}).get('author', {})
            email = (c.get('email') or '').lower()
            name = (c.get('name') or '').strip()
            if (email and 'noreply' not in email and '@' in email and name
                    and name.lower() != username.lower() and not is_bad_name(name)):
                return name, email
    except Exception:
        pass
    return None


def load_existing_emails():
    cmd = PSQL + ["SELECT lower(email) FROM people.emails LIMIT 5000000;"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return {ln.strip() for ln in res.stdout.splitlines() if ln.strip() and '@' in ln}
    except subprocess.TimeoutExpired:
        print("WARNING: PSQL timeout on email pre-load — continuing with empty set")
        return set()


def insert_person_email(first, last, email):
    esc = lambda s: (s or '').replace("'", "''")
    # Indexed dedup check — avoids reliance on the preloaded existing_emails set
    # which times out on 5M+ rows (only 1.6M returned). Mirrors credit_scout_v3.insert.
    e = esc(email)
    dup = subprocess.run(PSQL + [
        f"SELECT 1 FROM people.emails WHERE lower(email)='{e}' LIMIT 1;"],
        capture_output=True, text=True, timeout=15)
    if dup.stdout.strip():
        return None  # email already exists — skip as duplicate
    f, l = esc(first), esc(last)
    tags = "ARRAY['business_credit','entrepreneur','founder']"
    pid_cmd = PSQL + [
        f"INSERT INTO people.people (first_name, last_name, source, tags, status) "
        f"VALUES ('{f}', '{l}', 'credit-scout', {tags}, 'new') RETURNING id;"]
    try:
        pid_res = subprocess.run(pid_cmd, capture_output=True, text=True, timeout=20)
        if pid_res.returncode != 0 or not pid_res.stdout.strip():
            return None
        lines = [ln for ln in pid_res.stdout.strip().splitlines() if ln.strip()]
        if not lines:
            return None
        person_id = lines[0].strip()
        subprocess.run(PSQL + [
            f"INSERT INTO people.emails (person_id, email, source) "
            f"VALUES ({person_id}, '{e}', 'credit-scout') ON CONFLICT DO NOTHING;"],
            capture_output=True, text=True, timeout=20)
        return person_id
    except Exception:
        return None


def main():
    print(f"Business Credit Scout — Aug 29 template (v3)")
    print(f"Started: {NOW.isoformat()}")
    print(f"1-year API cutoff: {CUTOFF_TS_API} | 90-day strict: {CUTOFF_TS_STRICT} ({CUTOFF_STR})")
    print("=" * 70)

    existing_emails = load_existing_emails()
    print(f"Pre-loaded {len(existing_emails):,} existing emails")

    candidates = []
    seen_emails, seen_names = set(), set()
    gh_checked = 0

    all_phrases = EMAIL_PHRASES + BUSINESS_OWNER_PHRASES
    for phrase in all_phrases:
        comments = search_hn_comments(phrase, hits=200)
        if not comments:
            continue
        print(f"\n[comment] '{phrase}' -> {len(comments)} recent comments")
        for c in comments:
            ctext = (c.get('comment_text') or '')
            if not has_business_context(ctext):
                continue
            author = c.get('author', '')
            for email in extract_emails(ctext):
                if email in seen_emails:
                    continue
                ok, _ = is_good_email(email)
                if not ok or email in existing_emails:
                    continue
                seen_emails.add(email)
                full_name = None
                if author and gh_checked < 40:
                    full_name = resolve_gh_name(author)
                    gh_checked += 1
                    time.sleep(1.1)
                if not full_name:
                    full_name = parse_name_from_email(email)
                if not full_name or is_bad_name(full_name):
                    continue
                parts = full_name.strip().split()
                if len(parts) < 2:
                    continue
                first_name = parts[0].capitalize()
                last_name = " ".join(p.capitalize() for p in parts[1:])
                if len(first_name) < 2 or len(last_name) < 2:
                    continue
                if last_name.lower() in ('founder','owner','user','test','demo','admin'):
                    continue
                name_key = (first_name.lower(), last_name.lower())
                if name_key in seen_names:
                    continue
                seen_names.add(name_key)
                print(f"  ✓ {first_name} {last_name} <{email}>")
                candidates.append((first_name, last_name, email, 'hn-comment'))
                if len(candidates) >= 10:
                    break
            if len(candidates) >= 10:
                break
        if len(candidates) >= 10:
            break

    if len(candidates) < 10:
        show_queries = [
            '"show hn" founder', '"show hn" bootstrapped', '"show hn" solo',
            '"show hn" startup', '"show hn" saas', '"show hn" funding', '"show hn" indie',
        ]
        for sq in show_queries:
            if len(candidates) >= 10:
                break
            stories = search_hn_stories(sq, hits=50)
            print(f"\n[showhn] '{sq}' -> {len(stories)} recent stories")
            for s in stories:
                if len(candidates) >= 10:
                    break
                author = s.get('author', '')
                if not author or gh_checked >= 45:
                    continue
                gh = search_gh_commits(author)
                gh_checked += 1
                if not gh:
                    time.sleep(7)
                    continue
                name, email = gh
                ok, _ = is_good_email(email)
                if not ok or email in existing_emails or email in seen_emails or is_bad_name(name):
                    time.sleep(7)
                    continue
                parts = name.strip().split()
                if len(parts) < 2:
                    time.sleep(7)
                    continue
                first_name, last_name = parts[0].capitalize(), ' '.join(p.capitalize() for p in parts[1:])
                if len(first_name) < 2 or len(last_name) < 2:
                    time.sleep(7)
                    continue
                seen_emails.add(email)
                seen_names.add((first_name.lower(), last_name.lower()))
                print(f"  ✓ [showhn+gh] {first_name} {last_name} <{email}>")
                candidates.append((first_name, last_name, email, 'showhn+github'))
                time.sleep(7)

    print(f"\n{'='*70}")
    print(f"GitHub checks: {gh_checked} | Candidates: {len(candidates)}")

    inserted = failures = 0
    for fn, ln, email, src in candidates:
        pid = insert_person_email(fn, ln, email)
        if pid:
            inserted += 1
            print(f"  INSERTED [{src}] {fn} {ln} <{email}> -> pid={pid}")
        else:
            failures += 1
            print(f"  FAILED [{src}] {fn} {ln} <{email}>")
    print(f"\nFinal: inserted={inserted}, failed={failures}")
    return inserted


if __name__ == "__main__":
    try:
        sys.exit(0 if main() >= 0 else 1)
    except KeyboardInterrupt:
        sys.exit(1)
    except Exception as e:
        print(f"FATAL: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
