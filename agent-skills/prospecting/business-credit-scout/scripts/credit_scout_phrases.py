#!/usr/bin/env python3
"""Business Credit Scout — phrase-based HN comment search.
Complement to credit_scout_v3.py — targets email-offering phrases
combined with business-owner context, per references/email-phrase-search-aug12.md
and references/filtering-improvements-aug27.md.

Reuses validation + insert functions from credit_scout_v3.py.
"""
import sys, os, time, re, json, subprocess, urllib.request, urllib.parse, unicodedata

# Import hardened validators from v3
sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts')
from credit_scout_v3 import valid_email, valid_person_name, name_from_email_local, name_from_about, insert, pg, EMAIL_RE, HTML_TAG, ROLE_PREFIXES, UA

HN_API = "https://hn.algolia.com/api/v1/search"
FB_API = "https://hacker-news.firebaseio.com/v0"

EMAIL_PHRASES = [
    "my email is",
    "reach me at",
    "email me at",
    "contact me at",
    "shoot me an email",
    "drop me an email",
    "ping me at",
    "happy to chat",
]

BUSINESS_OWNER_PHRASES = [
    '"my business" "email"',
    '"my startup" "email"',
    '"my company" "email"',
    '"started a business" "email"',
    '"built a business" "email"',
    '"I own a business" "email"',
    '"I run a business" "email"',
    '"my business" "reach"',
    '"my startup" "reach"',
    '"my business" "email me"',
    '"my startup" "email me"',
    '"my company" "reach me"',
    '"looking for funding"',
    '"funding my startup"',
    '"raised funding"',
    '"bootstrapped" "email"',
    '"solo founder" "email"',
    '"side hustle" "email"',
    '"side project" "email"',
    '"new LLC" "email"',
    '"incorporated" "email"',
    '"first business loan" "email"',
    '"building my business" "email"',
    '"need business funding" "email"',
]

def hf(url, timeout=15):
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())

def unescape_and_clean(text):
    """Clean HN comment text of HTML entities and tags."""
    text = HTML_TAG.sub(' ', text)
    text = text.replace('&#x2F;','/').replace(''',"'").replace('&','&')
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')
    return text

def get_github_name(username):
    """Try GitHub API for real name. Rate-limited at 60/hr."""
    try:
        url = f"https://api.github.com/users/{username}"
        req = urllib.request.Request(url, headers={**UA, 'Accept': 'application/vnd.github.v3+json'})
        resp = json.loads(urllib.request.urlopen(req, timeout=10).read())
        name = resp.get('name', '').strip()
        login = resp.get('login', '').strip()
        blog = resp.get('blog', '').strip()
        if name and name.lower() != login.lower():
            # Verify name isn't brand/junk
            parts = name.strip().split()
            if len(parts) >= 2 and valid_person_name(parts[0], ' '.join(parts[1:])):
                first = parts[0].capitalize()
                last = ' '.join(parts[1:]).capitalize()
                # Simple check: take first and last meaningful word
                if valid_person_name(first, last.split()[-1]):
                    return first, last.split()[-1]
        return None
    except Exception:
        return None

def search_phrase(phrase, hits=50, tag='comment'):
    """Search HN Algolia for a phrase."""
    params = {
        'query': phrase,
        'tags': tag,
        'hitsPerPage': hits,
        'numericFilters': 'created_at_i>1722000000'  # Aug 2024 onwards
    }
    url = HN_API + '?' + urllib.parse.urlencode(params)
    try:
        data = hf(url)
        return data.get('hits', [])
    except Exception as e:
        print(f"  [!] query fail {phrase}/{tag}: {e}")
        return []

def extract_emails_clean(text):
    """Extract emails with the FIXED regex (explicit delimiters only for obfuscated)."""
    emails = set()
    # Standard email pattern
    for match in EMAIL_RE.findall(text):
        emails.add(match.lower())
    # Explicit obfuscation only: [at] / (at) / &#64; with [dot] / (dot)
    obf_explicit = re.compile(
        r'(?<![A-Za-z0-9])([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|&#64;)\s*([A-Za-z0-9.-]+)\s*(?:\[dot\]|\(dot\))\s*([A-Za-z]{2,})(?![A-Za-z0-9])',
        re.IGNORECASE)
    for match in obf_explicit.finditer(text):
        username, domain, tld = match.groups()
        emails.add(f"{username}@{domain}.{tld}".lower())
    # Spaced obfuscation: "name at domain dot com" (requires whitespace around at/dot)
    obf_spaced = re.compile(
        r'\b([A-Za-z0-9._%+-]+)\s+at\s+([A-Za-z0-9.-]+)\s+dot\s+([A-Za-z]{2,})\b',
        re.IGNORECASE)
    for match in obf_spaced.finditer(text):
        username, domain, tld = match.groups()
        emails.add(f"{username}@{domain}.{tld}".lower())
    return emails

def get_author_profile(author):
    """Fetch HN user profile via Firebase API."""
    try:
        url = f"{FB_API}/user/{author}.json"
        return hf(url, timeout=10)
    except Exception:
        return None

def has_business_context(text):
    """Check comment text for business/funding context."""
    keywords = ['startup', 'founder', 'business', 'company', 'funding', 'credit',
                'loan', 'entrepreneur', 'revenue', 'sba', 'capital', 'investor',
                'venture', 'seed', 'llc', 'sole proprietor', 'freelance', 'consultant',
                'saas', 'app', 'platform', 'mvp', 'bootstrapped', 'side hustle',
                'passive income', 'equity', 'valuation', 'incorporated', 'inc.',
                'raised', 'funding', 'need funding', 'looking for', 'investors']
    tl = text.lower()
    return any(kw in tl for kw in keywords)

def main():
    print("Starting Business Credit Scout — Phrase-Based HN Search...")
    print("=" * 60)

    found_candidates = 0
    inserted = 0
    skipped_exists = 0
    skipped_bad = 0
    seen_emails = set()
    results = []

    # Phase 1: Search email-offering phrases with business context
    all_phrases = EMAIL_PHRASES + BUSINESS_OWNER_PHRASES
    print(f"\n[*] Searching {len(all_phrases)} phrases across HN comments...")

    for phrase in all_phrases:
        hits = search_phrase(phrase, hits=50, tag='comment')
        if not hits:
            continue
        for hit in hits:
            comment_text = unescape_and_clean(hit.get('comment_text', '') or '')
            if not comment_text:
                continue
            # Must have business context
            if not has_business_context(comment_text):
                continue
            # Extract emails
            emails = extract_emails_clean(comment_text)
            if not emails:
                continue
            author = hit.get('author', '')
            if not author:
                continue

            for email in emails:
                if not valid_email(email):
                    skipped_bad += 1
                    continue
                if email in seen_emails:
                    continue
                # Check DB
                found, _, _ = pg(f"SELECT 1 FROM people.emails WHERE lower(email)='{email}' LIMIT 1;")
                if found.strip():
                    skipped_exists += 1
                    seen_emails.add(email)
                    continue
                seen_emails.add(email)
                found_candidates += 1

                # Resolve name: HN profile about -> email local part -> GitHub
                name = None
                profile = None
                if author:
                    profile = get_author_profile(author)
                    if profile:
                        about = profile.get('about') or ''
                        about_clean = unescape_and_clean(about)
                        name = name_from_about(about_clean)
                        if name:
                            # Also check about for email (in case comment email is stale)
                            pass

                if not name:
                    name = name_from_email_local(email)

                if not name:
                    # Try GitHub
                    if author:
                        gh_name = get_github_name(author)
                        if gh_name:
                            name = gh_name
                            time.sleep(7)  # GitHub rate limit: 10 req/min
                        else:
                            time.sleep(0.5)  # GitHub failed, short wait

                if not name or not valid_person_name(name[0], name[1]):
                    print(f"  - {email}: no valid name (author={author})")
                    skipped_bad += 1
                    continue

                first, last = name[0], name[1]
                pid, status = insert(first, last, email, phrase)
                if pid:
                    inserted += 1
                    results.append((pid, first, last, email, phrase))
                    print(f"  ✓ {first} {last} <{email}> id={pid} [phrase: {phrase}]")
                else:
                    print(f"  ✗ insert failed for {first} {last} <{email}>: {status}")
                    skipped_bad += 1

                if inserted >= 10:
                    break
            if inserted >= 10:
                break
        if inserted >= 10:
            break
        time.sleep(0.3)  # Rate limit

    print(f"\n{'=' * 60}")
    print(f"RESULT: {found_candidates} candidates | {inserted} inserted | {skipped_exists} existed | {skipped_bad} skipped (bad name/email)")
    print(f"\nInserted prospects:")
    for pid, first, last, email, phrase in results:
        print(f"  {pid}\t{first} {last}\t{email}\t[{phrase}]")

    return inserted

if __name__ == '__main__':
    try:
        inserted = main()
        sys.exit(0)
    except KeyboardInterrupt:
        print("\nInterrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback; traceback.print_exc()
        sys.exit(1)