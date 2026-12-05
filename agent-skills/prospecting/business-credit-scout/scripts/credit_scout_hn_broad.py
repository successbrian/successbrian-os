#!/usr/bin/env python3
"""Business Credit Scout — HN comment search with expanded phrase patterns.
Searches HN comments + stories for business-owner self-identification + email phrases.
Uses HN Firebase API for profile context (karma, about text).
"""
import json, re, time, subprocess, urllib.request, urllib.parse
from datetime import datetime, timedelta

HN_API = "https://hn.algolia.com/api/v1/search"
FB_API = "https://hacker-news.firebaseio.com/v0/user/"

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
CUTOFF_TS = int((datetime.now() - timedelta(days=180)).timestamp())  # 6 months

SKIP_DOMAINS = {
    'gmail.com', 'google.com', 'github.com', 'googlegroups.com',
    'microsoft.com', 'amazon.com', 'apple.com', 'meta.com', 'netflix.com',
    'uber.com', 'linkedin.com', 'twitter.com', 'ycombinator.com',
    'stanford.edu', 'harvard.edu', 'mit.edu', 'aol.com', 'yahoo.com',
    'outlook.com', 'hotmail.com', 'live.com', 'msn.com',
    'amazonaws.com', 'cloudflare.com', 'github.com',
    'amd.com', 'intel.com', 'nvidia.com', 'oracle.com', 'ibm.com',
    'google.com', 'apple.com', 'meta.com', 'amazon.com',
    'microsoft.com', 'amazon.com', 'salesforce.com', 'sap.com',
    'accenture.com', 'deloitte.com', 'ey.com', 'pwc.com', 'kpmg.com',
    'bcg.com', 'mckinsey.com', 'bain.com', 'bcg.com',
}
ROLE_PREFIX = {'info', 'contact', 'hello', 'admin', 'support', 'team', 'jobs',
               'careers', 'hr', 'press', 'noreply', 'notify', 'root', 'git',
               'bot', 'ci', 'dev', 'build', 'github', 'gitlab', 'automation',
               'me', 'my', 'mail', 'postmaster', 'webmaster', 'hostmaster',
               'billing', 'sales', 'help', 'office'}
BAD_LOCAL = {'founders', 'team', 'jobs', 'careers', 'hr', 'info', 'support',
             'admin', 'press', 'hello', 'contact', 'noreply', 'notify',
             'test', 'user', 'admin', 'ci', 'builds', 'bot', 'github'}
BAD_NAME_PARTS = {
    'founder', 'owner', 'dev', 'coder', 'hacker', 'maker', 'creator',
    'engineer', 'developer', 'designer', 'consultant', 'freelance', 'startup',
    'business', 'credit', 'loan', 'funding', 'money', 'capital', 'accounting',
    'marketing', 'sales', 'support', 'admin', 'contact', 'hello', 'hi', 'hey',
    'team', 'office', 'staff', 'user', 'test', 'system', 'bot',
    'github', 'git', 'ci', 'cd', 'build', 'deploy', 'release', 'nightly',
    'example', 'sample', 'placeholder', 'yourname', 'nobody', 'someone',
    'anyone', 'anonymous', 'username', 'subscriber', 'unsubscribe',
    'jobs', 'careers', 'press', 'media', 'noreply', 'notification',
    'deluxe', 'software', 'technologies', 'solutions', 'labs', 'group',
    'digital', 'creative', 'agency', 'company', 'systems', 'services',
    'ventures', 'capital', 'partners', 'productions', 'works',
    'house', 'collective', 'network', 'global', 'page', 'tech',
    'app', 'io', 'dev', 'lab', 'hub', 'plus', 'searchrush',
    'official', 'news', 'magazine', 'accounting', 'founder',
    'gentrace', 'tinfoil', 'judita', 'ceejayoz', 'aircada', 'breakrs',
    'agfunder', 'aidscholar', 'kotsf', 'tymar', 'westwind', 'west',
    'wind', 'block', 'crafted', 'fuel', 'security', 'gecko', 'safety',
    'guard', 'protect', 'front', 'end', 'money', 'sql', 'design',
    'hire', 'the', 'xero', 'wave', 'quickbooks', 'automattic',
    'thoughtworks', 'fintecheando', 'vendo', 'space', 'filmport',
    'moneyco', 'deepsql', 'finance', 'fund', 'funding', 'credit',
    'officials', 'helpdesk', 'media', 'innovations', 'studios',
    'studio', 'inc', 'ltd', 'co', 'exchange', 'cloud', 'institute',
    'foundation', 'holdings', 'enterprises', 'academy', 'center',
    'community', 'energy', 'climate', 'cyber', 'technology',
    'products', 'product', 'store', 'shop', 'supplies', 'supply',
    'clothing', 'foods', 'farms', 'builders', 'construction', 'logistics',
    'transport', 'manufacturing', 'automotive', 'fitness', 'wellness',
    'works', 'workshop', 'collective', 'house', 'kitchen', 'market',
    'mart', 'coffee', 'brewing', 'roasters', 'distillery', 'winery',
    'bakery', 'restaurant', 'tech', 'technology', 'ai', 'app',
    'official', 'news', 'magazine', 'page', 'pro', 'live', 'studio',
}

def hf(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': 'SuccessBrianOS-CreditScout/2.0'})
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
    if dom in SKIP_DOMAINS:
        return False
    if any(d in dom for d in ['.edu', '.gov', '.mil', '.ac.']):
        return False
    base = lp.split('+')[0]
    if base in ROLE_PREFIX or base.split('.')[0] in ROLE_PREFIX:
        return False
    if base in BAD_LOCAL:
        return False
    if len(base) < 2:
        return False
    return True

def extract_name_from_email(email):
    """Extract name from email local part, trying multiple patterns."""
    local = email.split('@')[0].lower().split('+')[0]
    domain = email.split('@')[1]
    # Try . separation
    for sep in ('.', '_', '-'):
        if sep in local:
            parts = [p for p in local.split(sep) if p and not p.isdigit() and len(p) >= 2]
            if len(parts) >= 2:
                first, last = parts[0], parts[-1]
                fl, ll = first.lower(), last.lower()
                if fl not in BAD_NAME_PARTS and ll not in BAD_NAME_PARTS:
                    # Check for TLD-like last segments
                    if ll not in {'com','net','org','io','co','dev','app','ai','me',
                                  'info','biz','tech','xyz','online','site','work',
                                  'email','mail','blog','news','media','shop','store',
                                  'web','page','pro','live','cloud','digital','space',
                                  'design','studio','agency','group','ltd','inc','corp',
                                  'edu','gov','mil','eu','uk','us','ca','de','fr','au',
                                  'nz','in','jp','ch','nl','se','no','dk','fi','es','it',
                                  'pt','pl','ru','ua','cz','at','be','ie'}:
                        if len(first) >= 2 and len(last) >= 2 and first.isalpha() and last.isalpha():
                            return first.capitalize(), last.capitalize()
    # Try domain as surname
    domain_parts = domain.split('.')
    if len(domain_parts) >= 2:
        # Check if local part has a name-like word
        for sep in ('.', '_', '-'):
            if sep in local:
                parts = local.split(sep)
                if parts[0] and len(parts[0]) >= 3 and parts[0].isalpha():
                    first = parts[0]
                    last = domain_parts[0]
                    fl, ll = first.lower(), last.lower()
                    if fl not in BAD_NAME_PARTS and ll not in BAD_NAME_PARTS and len(last) >= 3:
                        return first.capitalize(), last.capitalize()
    return None

def extract_name_from_text(text, email_local=None):
    """Extract person name from surrounding comment text."""
    # Look for "I'm John Smith" or "my name is John Smith"
    patterns = [
        r"(?:I'm|I am|my name is|name's)\s+([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})",
        r"(?:Hi|Hey|Hello),?\s+(?:I'm|my name is)\s+([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})",
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            g1, g2 = m.group(1), m.group(2)
            if g1 and g2 and len(g1.strip()) >= 2 and len(g2.strip()) >= 2:
                return g1.strip(), g2.strip()
    # Look for "by FirstName LastName" pattern
    m = re.search(r'by\s+([A-Z][a-z]+)\s+([A-Z][a-z]+)', text)
    if m:
        g1, g2 = m.group(1), m.group(2)
        if g1 and g2:
            return g1.strip(), g2.strip()
    return None

def email_exists(email):
    sql = f"SELECT 1 FROM people.emails WHERE lower(email)=lower('{email.replace(chr(39), chr(39)*2)}') LIMIT 1;"
    out, _, _ = pg(sql)
    return out.strip() == '1'

def insert_person(first, last, email, source='credit-scout', tags=None):
    if email_exists(email):
        return None, 'exists'
    fe, le = first.replace("'", "''"), last.replace("'", "''")
    ee = email.lower().replace("'", "''")
    tag_arr = "ARRAY['business_credit']" if not tags else f"ARRAY{tags}"
    _, _, rc = pg(f"""INSERT INTO people.people
        (first_name, last_name, source, tags, status, created_date)
        VALUES ('{fe}', '{le}', '{source}', {tag_arr}, 'new', NOW());""")
    if rc != 0:
        return None, f'err_insert'
    out, _, _ = pg(f"SELECT id FROM people.people WHERE first_name='{fe}' AND last_name='{le}' AND source='{source}' ORDER BY id DESC LIMIT 1;")
    if not out.strip().isdigit():
        return None, 'err_id'
    pid = int(out.strip())
    _, _, _ = pg(f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{ee}', '{source}') ON CONFLICT DO NOTHING;")
    return pid, 'ok'

# Broader phrase patterns combining business identity + email disclosure
PHRASES = [
    # Direct email disclosure phrases (proven from credit_scout_hn.py)
    '"email me at"', '"reach me at"', '"contact me at"',
    '"drop me an email"', '"shoot me an email"', '"my email is"',
    # Business identity + email phrases
    '"my business" "email"',
    '"my startup" "email"',
    '"my company" "email"',
    '"my LLC" "email"',
    '"my product" "email"',
    # Business credit + email
    '"business credit" "email"',
    '"need funding" "email"',
    '"need capital" "email"',
    '"new LLC" "email"',
    '"just started" "email"',
    # Founder identity + contact
    '"founded" "my email"',
    '"co-founded" "email"',
    '"solo founder" "email"',
    '"first-time founder" "email"',
    '"indie founder" "email"',
    # Business context + contact phrases
    '"small business" "reach"',
    '"startup" "contact me"',
    '"freelance" "email"',
    '"consulting" "email me"',
    '"saaS" "email"',
    '"ecommerce" "email"',
    '"restaurant" "email"',
    '"trading" "email"',
    '"investing" "email"',
    '"real estate" "email"',
    '"coaching" "email"',
    '"consulting" "reach"',
    '"agency" "email me"',
]

# Business-context keywords filter (skip tech job posts)
JOB_KEYWORDS = {'hiring', 'seeking work', 'for hire', 'location:', 'willing to relocate',
                'remote', 'frontend engineer', 'backend engineer', 'full-stack',
                'data engineer', 'devops', 'software engineer', 'ml engineer',
                'staff engineer', 'principal engineer', 'product manager', 'recruiting',
                'looking for work', 'open to work', 'jobs', 'career'}

def is_job_post(text):
    text_lower = text.lower()
    return any(kw in text_lower for kw in JOB_KEYWORDS)

def main():
    print(f"=== Business Credit Scout — HN Broad Search ===")
    print(f"Time: {datetime.now().isoformat()}")
    print(f"Cutoff: {CUTOFF_TS}")

    all_emails = {}  # email -> (author, comment_snippet, match_phrase)
    for phrase in PHRASES:
        try:
            params = urllib.parse.urlencode({
                'query': phrase, 'tags': 'comment', 'hitsPerPage': 50,
                'numericFilters': f'created_at_i>{CUTOFF_TS}'
            })
            url = f"{HN_API}?{params}"
            data = hf(url, timeout=20)
            hits = data.get('hits', [])
            new_count = 0
            for hit in hits:
                author = hit.get('author', '')
                text = (hit.get('comment_text') or '')
                if not text or not author:
                    continue
                if is_job_post(text):
                    continue
                emails = EMAIL_RE.findall(text)
                for email in emails:
                    email = email.lower().strip().rstrip('.')
                    if not valid_email(email):
                        continue
                    if email in all_emails:
                        continue
                    all_emails[email] = (author, text[:300], phrase)
                    new_count += 1
            print(f"  [{phrase}] -> {len(hits)} hits, {new_count} new valid emails")
            time.sleep(0.2)
        except Exception as e:
            print(f"  [{phrase}] ERROR: {e}")

    print(f"\n[*] Total unique valid emails found: {len(all_emails)}")

    # Try to resolve names
    prospects = []
    for email, (author, text_snippet, phrase) in all_emails.items():
        if len(prospects) >= 10:
            break
        if email_exists(email):
            continue
        # Try name from email
        name = extract_name_from_email(email)
        if not name:
            # Try name from comment text
            name = extract_name_from_text(text_snippet)
        if not name:
            # Try HN Firebase profile
            try:
                prof = hf(f"{FB_API}{author}.json", timeout=10)
                about = (prof or {}).get('about', '')
                if about:
                    name = extract_name_from_text(about)
            except:
                pass
        if not name:
            continue
        first, last = name
        # Final validation
        fl, ll = first.lower(), last.lower()
        if fl in BAD_NAME_PARTS or ll in BAD_NAME_PARTS:
            continue
        if len(first) < 2 or len(last) < 2:
            continue
        if not first.isalpha() or not last.isalpha():
            continue
        prospects.append((first, last, email, author, phrase, text_snippet[:100]))
        print(f"  + {first} {last} <{email}> via {author} [{phrase}]")

    print(f"\n[*] Valid prospects to insert: {len(prospects)}")
    print(f"{'='*50}")

    inserted = 0
    for first, last, email, author, phrase, snippet in prospects:
        pid, status = insert_person(first, last, email)
        if pid:
            print(f"  ✓ Inserted: {first} {last} <{email}> id={pid}")
            inserted += 1
        else:
            print(f"  ✗ {first} {last} <{email}> -> {status}")
        time.sleep(0.3)

    print(f"\n==== FINAL ====")
    print(f"Inserted: {inserted} | Skipped: {len(prospects) - inserted}")
    return inserted

if __name__ == '__main__':
    main()