#!/usr/bin/env python3
"""Supplemental Business Credit Scout — stricter name validation + GitHub fallback.
Finds replacements for bad-name records using ENGLISH_WORDS filter.
"""
import sys, os, time, re, json, urllib.request, urllib.parse, unicodedata

sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts')
from credit_scout_v3 import valid_email, name_from_email_local, name_from_about, insert, pg, EMAIL_RE, HTML_TAG, ROLE_PREFIXES, JUNK_WORDS, BRAND_WORDS, UA

HN_API = "https://hn.algolia.com/api/v1/search"
FB_API = "https://hacker-news.firebaseio.com/v0"

# Common English function words that should NEVER be name parts
ENGLISH_WORDS = {
    'you','can','know','am','is','are','was','were','be','been','being','to','too',
    'do','does','did','done','for','and','or','but','if','then','than','so','as','at',
    'by','of','on','in','off','out','up','down','no','yes','how','why','what','when',
    'where','which','who','whom','whose','this','that','these','those','the','a','an',
    'some','any','all','every','each','both','either','neither','one','two','three',
    'very','just','only','also','even','still','now','here','there','says','said',
    'say','says','will','would','could','should','may','might','must','can','shall',
    'do','going','got','get','got','has','have','had','want','need','use','used',
    'way','day','time','year','work','last','next','first','second','week','month',
    'new','old','good','bad','big','small','long','short','last','much','many','more',
    'most','least','less','such','same','different','own','other','another','few',
    'seems','looks','feels','becomes','leaves','me','my','mine','we','us','our','ours',
    'they','them','their','theirs','he','him','his','she','her','hers','it','its',
    'i','im','ive','id','ill','youre','youve','youd','weve','theyre','theyve',
    'isnt','arent','wasnt','werent','hasnt','havent','hadnt','doesnt','didnt',
    'wont','wouldnt','cant','couldnt','shouldnt','dont','didnt','ill','youll',
    'well','oh','ah','hey','hi','yo','ok','okay','hmm','yep','nope','nah','bro',
    'dude','man','guy','gal','kid','pal','bud','folks','folks','team','crew',
    'gang','mate','buddy','friend','folks','ppl','people','human','being',
    'life','live','living','real','true','right','left','back','front','end',
    'start','stop','begin','finish','open','close','read','write','think','thought',
    'make','made','making','let','take','took','taken','gave','given','go','went',
    'gone','come','came','coming','going','see','saw','seen','looking','watched',
    'told','says','asked','answered','help','helping','please','thanks','thank',
    'sorry','excuse','congratulations','congrats','welcome','pardon','hello','bye',
    'goodbye','morning','afternoon','evening','night','today','tomorrow','yesterday',
    'already','yet','still','now','soon','later','earlier','later','currently',
    'previously','currently','finally','eventually','initially','recently','recently',
    'actually','basically','simply','just','really','very','quite','rather','too',
    'much','many','enough','more','most','least','less','such','same','different',
    'own','other','another','few','several','both','either','neither','each',
    'amazing','awesome','great','nice','cool','bad','good','best','worst','better',
    'worse','fast','slow','hard','easy','simple','complex','difficult','possible',
    'impossible','likely','unlikely','probably','maybe','perhaps','sure','okay',
    'fine','ok','right','wrong','correct','incorrect','true','false','real','fake',
    'fake','actual','virtual','digital','physical','online','offline','remote',
    'local','global','national','international','regional','local','central',
    'east','west','north','south','east','west','midwest','mid','north','south',
}

def is_common_english_word(word):
    return word.lower() in ENGLISH_WORDS or word.lower() in JUNK_WORDS or word.lower() in BRAND_WORDS

def validate_name_parts(first, last):
    """Stricter name validation — reject common English words."""
    if not first or not last:
        return False
    if not first.replace(' ','').isalpha() or not last.replace(' ','').isalpha():
        return False
    if len(first) < 2 or len(last) < 2:
        return False
    # Reject if either part is a common English word
    for w in first.split():
        if is_common_english_word(w):
            return False
    for w in last.split():
        if is_common_english_word(w):
            return False
    return True

def get_hn_profile(author):
    """Fetch HN user profile via Firebase API."""
    try:
        url = f"{FB_API}/user/{author}.json"
        req = urllib.request.Request(url, headers=UA)
        return json.loads(urllib.request.urlopen(req, timeout=10).read())
    except Exception:
        return None

def get_github_name(username):
    """Try GitHub API for real name."""
    try:
        url = f"https://api.github.com/users/{username}"
        req = urllib.request.Request(url, headers={**UA, 'Accept': 'application/vnd.github.v3+json'})
        resp = json.loads(urllib.request.urlopen(req, timeout=10).read())
        name = resp.get('name', '').strip()
        login = resp.get('login', '').strip()
        if name and name.lower() != login.lower():
            parts = name.strip().split()
            if len(parts) >= 2:
                first = parts[0].capitalize()
                last = parts[-1].capitalize()
                if validate_name_parts(first, last):
                    return first, last
    except Exception:
        pass
    return None

def resolve_name_with_email_check(email, author):
    """Try multiple name sources, validate against email local part."""
    local_part = email.split('@')[0].lower().split('+')[0]
    local_words = set(re.split(r'[._\-]', local_part))

    # 1. Try HN profile about field
    if author:
        profile = get_hn_profile(author)
        if profile:
            about = profile.get('about') or ''
            about = HTML_TAG.sub(' ', about)
            about = about.replace('&#x2F;','/').replace(''',"'").replace('&','&')
            about = unicodedata.normalize('NFKD', about).encode('ascii','ignore').decode('ascii')
            name = name_from_about(about)
            if name:
                first, last = name[0], name[1]
                if validate_name_parts(first, last):
                    # Check: does the email local part support this name?
                    if '.' in local_part:
                        if first.lower() in local_words or last.lower() in local_words:
                            return first, last
                    else:
                        return first, last

    # 2. Try GitHub API
    if author:
        gh_name = get_github_name(author)
        if gh_name:
            time.sleep(7)  # GitHub rate limit
            return gh_name
        time.sleep(0.5)

    # 3. Try email local part
    name = name_from_email_local(email)
    if name:
        first, last = name[0], name[1]
        if validate_name_parts(first, last):
            return first, last

    return None

def search_phrase(phrase, hits=50):
    """Search HN Algolia for a phrase in comments."""
    params = {
        'query': phrase,
        'tags': 'comment',
        'hitsPerPage': hits,
        'numericFilters': 'created_at_i>1735689600'  # Sep 2025 onwards (more recent)
    }
    url = HN_API + '?' + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(url, headers=UA)
        data = json.loads(urllib.request.urlopen(req, timeout=15).read())
        return data.get('hits', [])
    except Exception as e:
        print(f"  [!] query fail {phrase}: {e}")
        return []

def has_business_context(text):
    keywords = ['startup', 'founder', 'business', 'company', 'funding', 'credit',
                'loan', 'entrepreneur', 'revenue', 'sba', 'capital', 'investor',
                'venture', 'seed', 'llc', 'freelance', 'consultant', 'saas',
                'app', 'platform', 'mvp', 'bootstrapped', 'side hustle',
                'passive income', 'equity', 'valuation', 'incorporated',
                'inc.', 'raised', 'need funding', 'looking for', 'investors',
                'small business', 'smb', 'solo', 'indie']
    tl = text.lower()
    return any(kw in tl for kw in keywords)

def extract_emails(text):
    emails = set()
    for match in EMAIL_RE.findall(text):
        emails.add(match.lower())
    # Explicit obfuscation only
    obf = re.compile(r'(?<![A-Za-z0-9])([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|&#64;)\s*([A-Za-z0-9.-]+)\s*(?:\[dot\]|\(dot\))\s*([A-Za-z]{2,})(?![A-Za-z0-9])', re.IGNORECASE)
    for m in obf.finditer(text):
        emails.add(f"{m.group(1)}@{m.group(2)}.{m.group(3)}".lower())
    return emails

def unescape(text):
    text = HTML_TAG.sub(' ', text)
    text = text.replace('&#x2F;','/').replace(''',"'").replace('&','&')
    text = unicodedata.normalize('NFKD', text).encode('ascii','ignore').decode('ascii')
    return text

def main():
    print("Supplemental Credit Scout — Stricter Name Validation + GitHub Fallback")
    print("=" * 60)

    inserted = 0
    skipped_exists = 0
    skipped_bad = 0
    seen_emails = set()
    results = []
    target = 3  # We need 3 more

    PHRASES = [
        '"my business" "email"',
        '"my startup" "email"',
        '"my company" "email"',
        '"started a business" "my email"',
        '"built a business" "my email"',
        '"I own a business" "email"',
        '"I run a business" "email"',
        '"my business" "reach me"',
        '"my startup" "reach me"',
        '"my company" "reach me"',
        '"bootstrapped" "email"',
        '"solo founder" "email"',
        '"side hustle" "email"',
        '"side project" "email"',
        '"new LLC" "email"',
        '"looking for investors" "email"',
        '"funding my startup" "email"',
        '"raised funding" "email"',
        '"incorporated" "email"',
        '"first business loan" "email"',
        '"building my business" "email"',
        '"need business funding" "email"',
    ]

    for phrase in PHRASES:
        if inserted >= target:
            break
        hits = search_phrase(phrase, hits=50)
        if not hits:
            continue
        print(f"\n[{phrase}] — {len(hits)} comments")
        for hit in hits:
            if inserted >= target:
                break
            comment_text = unescape(hit.get('comment_text', '') or '')
            if not has_business_context(comment_text):
                continue
            emails = extract_emails(comment_text)
            if not emails:
                continue
            author = hit.get('author', '')
            if not author:
                continue

            for email in sorted(emails):
                if not valid_email(email):
                    continue
                if email in seen_emails:
                    continue
                found, _, _ = pg(f"SELECT 1 FROM people.emails WHERE lower(email)='{email}' LIMIT 1;")
                if found.strip():
                    skipped_exists += 1
                    seen_emails.add(email)
                    continue
                # Also check people.emails for lower-cased email
                found2, _, _ = pg(f"SELECT 1 FROM people.emails WHERE email='{email}' LIMIT 1;")
                if found2.strip():
                    skipped_exists += 1
                    seen_emails.add(email)
                    continue
                seen_emails.add(email)

                name = resolve_name_with_email_check(email, author)
                if not name:
                    print(f"  - {email}: no valid name (author={author})")
                    skipped_bad += 1
                    continue
                first, last = name
                if not validate_name_parts(first, last):
                    print(f"  - {email}: name '{first} {last}' rejected by stricter filter (author={author})")
                    skipped_bad += 1
                    continue

                pid, status = insert(first, last, email, phrase)
                if pid:
                    inserted += 1
                    results.append((pid, first, last, email, phrase))
                    print(f"  ✓ {first} {last} <{email}> id={pid}")
                else:
                    print(f"  ✗ failed: {status} for {first} {last} <{email}>")
                    skipped_bad += 1
                time.sleep(0.3)

    print(f"\n{'=' * 60}")
    print(f"RESULT: {inserted} inserted | {skipped_exists} existed | {skipped_bad} skipped (bad name/email)")
    for pid, first, last, email, phrase in results:
        print(f"  {pid}\t{first} {last}\t{email}\t[{phrase}]")
    return inserted

if __name__ == '__main__':
    try:
        inserted = main()
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        import traceback; traceback.print_exc()
        sys.exit(1)