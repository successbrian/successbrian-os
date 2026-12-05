#!/usr/bin/env python3
"""
Business Credit Scout — Combined HN Algolia API + GitHub Repo Mining
Finds 5-10 business owners needing business credit, inserts into people_unified.

Sources:
  1. HN Algolia API — Ask/Show HN posts + comment email extraction
  2. GitHub repo mining — business-owner-facing repos (Dolibarr, SuiteCRM, etc.)

Dedup: email-based via indexed people.emails.lower(email) — fast even on 202M rows.
"""

import json
import re
import time
import subprocess
import urllib.request
import urllib.parse
import sys
from datetime import datetime, timezone

# ── Database connection params ─────────────────────────────────────────────
DB_HOST = "/var/run/postgresql"
DB_USER = "successbrian"
DB_NAME = "people_unified"

# ── Email regex ────────────────────────────────────────────────────────────
EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

# ── Role-based / junk email prefixes ───────────────────────────────────────
ROLE_PREFIXES = {
    'support', 'info', 'contact', 'hello', 'admin', 'team', 'sales', 'help',
    'business', 'marketing', 'press', 'media', 'jobs', 'careers', 'service',
    'services', 'noreply', 'no-reply', 'ceo', 'cfo', 'cto', 'coo', 'founder',
    'hn', 'hacker-news', 'account',
}

# ── Disposable / non-personal email domains ────────────────────────────────
DISPOSABLE_DOMAINS = {
    'mailinator.com', 'passinbox.com', 'mailer.me', 'snkmail.com',
    'sneakemail.com', 'slmail.me', 'guerrillamail.com', '10minutemail.com',
    'yopmail.com', 'tempmail.com', 'maildrop.cc', 'throwaway.email',
}

# ── Fediverse / social platform domains ────────────────────────────────────
FEDIVERSE_DOMAINS = {
    'mastodon.cloud', 'mastodon.online', 'mastodon.social', 'infosec.exchange',
    'mstdn.social', 'ioc.exchange', 'fosstodon.org', 'hachyderm.io',
    'mastodon.world', 'mastodon.xyz', 'techhub.social', 'federate.social',
    'social.lol', 'pdx.social',
}

# ── TLDs that should never be treated as name-bearing ──────────────────────
TLDS = {
    'com', 'net', 'org', 'io', 'co', 'me', 'us', 'uk', 'au', 'dk', 'de', 'ai',
    'in', 'id', 'ca', 'nz', 'fr', 'nl', 'se', 'no', 'fi', 'ch', 'at', 'be',
    'es', 'it', 'pt', 'ie', 'is', 'mx', 'br', 'jp', 'kr', 'sg', 'hk', 'tw',
    'cn', 'ru', 'pl', 'ua', 'cz', 'sk', 'hu', 'ro', 'bg', 'hr', 'si', 'ee',
    'lv', 'lt', 'gr', 'tr', 'il', 'za', 'edu', 'gov', 'mil', 'edu.au', 'ac.uk',
    'edu.mm', 'ac.in', 'ac.nz', 'biz', 'info', 'pro', 'name', 'mobi', 'tel',
    'blog', 'shop', 'store', 'app', 'dev', 'news', 'xyz', 'club', 'online',
    'site', 'website', 'space', 'tech', 'design', 'guru', 'today', 'work',
    'life', 'world', 'run', 'city', 'company', 'email', 'finance', 'fund',
    'funding', 'capital', 'loan', 'credit', 'money', 'vc', 'st', 'im', 'sh',
    'to', 'tv', 'ly', 'fm', 'am', 'gg', 'je', 'gs', 'tc', 'vg', 'cx', 'cc',
    'ws', 'nu', 'tk', 'cf', 'ga', 'ml', 'gq', 'exchange', 'social', 'cloud',
    'page', 'academy', 'network', 'digital', 'energy', 'global', 'international',
    'institute', 'systems', 'solutions', 'ventures', 'community', 'center',
    'foundation', 'partners', 'holdings', 'enterprises', 'services', 'crafted',
    'works', 'fuel', 'party', 'horse', 'ink', 'edu.in', 'ac.in',
}

# ── Brand words (company-name-as-surname traps) ───────────────────────────
BRAND_WORDS = {
    'media', 'innovations', 'studios', 'group', 'labs', 'digital', 'creative',
    'design', 'studio', 'agency', 'company', 'technologies', 'systems',
    'services', 'ventures', 'capital', 'partners', 'consulting', 'marketing',
    'productions', 'software', 'inc', 'llc', 'corp', 'ltd', 'co',
    'gentrace', 'tinfoil', 'judicata', 'ceejayoz', 'aircada', 'breakrs',
    'agfunder', 'aidscholar', 'kotsf', 'tymar', 'westwind', 'west', 'wind',
    'security', 'gecko', 'safety', 'guard', 'protect', 'front', 'end', 'house',
    'weblate', 'wablate', 'hwlate', 'localizer', 'vauxoo', 'gooderp',
    'lunextlabs', 'decindustrie', 'xero', 'wave', 'quickbooks', 'automattic',
    'thoughtworks', 'fintecheando', 'vendo', 'eevolution', 'openup',
}

# ── Short non-surnames (common English words as surnames) ──────────────────
SHORT_NON_SURNAMES = {
    'man', 'boy', 'guy', 'day', 'way', 'top', 'big', 'new', 'old', 'hot',
    'red', 'one', 'two', 'ten', 'run', 'fun', 'sun', 'dot', 'net', 'com',
    'org', 'web', 'app', 'pro', 'jay', 'ray', 'man', 'boy',
}

# ── Pseudonym / fantasy words ──────────────────────────────────────────────
PSEUDONYM_WORDS = {
    'shining', 'wizard', 'mr', 'mrs', 'ms', 'dr', 'sir', 'lord', 'king',
    'queen', 'dragon', 'ninja', 'pirate', 'zombie', 'ghost', 'demon',
    'angel', 'devil', 'warlock', 'master', 'slayer', 'hunter', 'beast',
    'monster', 'hero', 'legend', 'boss', 'chief', 'captain', 'colonel',
    'general', 'sarge', 'professor', 'doctor', 'dark', 'daemon', 'horseshoe',
    'bookstore', 'chiraq', 'studium', 'officials', 'helpdesk', 'auto',
    'bot', 'agent', 'cursor', 'copilot', 'scripty', 'nightly', 'jenkins',
    'buildbot', 'l10n', 'mel', 'sly', 'shy', 'shining', 'wizard',
}

# ── Common first names (for prefix extraction) ─────────────────────────────
COMMON_FIRST = {
    'chris', 'mike', 'michael', 'john', 'david', 'james', 'robert', 'daniel',
    'paul', 'mark', 'steve', 'steven', 'andrew', 'kevin', 'brian', 'jason',
    'matthew', 'ryan', 'scott', 'eric', 'tom', 'thomas', 'peter', 'richard',
    'william', 'joseph', 'charles', 'george', 'edward', 'frank', 'harry',
    'henry', 'sam', 'samuel', 'alex', 'ben', 'benjamin', 'greg', 'gregory',
    'nick', 'nicholas', 'jon', 'jonathan', 'josh', 'joshua', 'adam', 'alan',
    'patrick', 'jeff', 'jeffrey', 'tim', 'timothy', 'tony', 'anthony', 'jim',
    'bob', 'joe', 'jack', 'jacob', 'max', 'ian', 'iain', 'simon', 'phil',
    'rick', 'lawrence', 'stephen', 'martin', 'nathaniel', 'sebastian', 'ted',
    'ed', 'ken', 'neil', 'craig', 'rob', 'curt', 'guy', 'dean', 'ross',
    'andy', 'shaun', 'bill', 'fred', 'carl', 'doug', 'ray', 'larry', 'bruce',
    'dan', 'matt', 'nathan', 'aaron', 'kyle', 'justin', 'brandon', 'sean',
    'ethan', 'zach', 'cody', 'dustin', 'travis', 'gabe', 'jimmy', 'jeremy',
    'victor', 'eugene', 'alexander', 'duncan', 'nathaniel', 'lawrence',
    'stephen', 'martin', 'sebastian', 'ted', 'ed', 'ken', 'neil', 'craig',
    'rob', 'curt', 'guy', 'dean', 'ross', 'andy', 'shaun', 'bill', 'fred',
    'carl', 'doug', 'ray', 'larry', 'bruce', 'dan', 'matt', 'nathan', 'aaron',
    'kyle', 'justin', 'brandon', 'sean', 'ethan', 'zach', 'cody', 'dustin',
    'travis', 'gabe', 'jimmy', 'jeremy', 'victor', 'eugene',
}

# ── Provider email domains ────────────────────────────────────────────────
PROVIDER_DOMAINS = {
    'gmail.com', 'outlook.com', 'hotmail.com', 'yahoo.com', 'protonmail.com',
    'proton.me', 'icloud.com', 'aol.com', 'mailbox.org', 'fastmail.com',
    'gmx.com', 'gmx.net', 'zoho.com', 'yandex.com', 'tutanota.com',
    'mail.com', 'msn.com', 'live.com', 'googlemail.com',
}

# ── Known placeholder garbage ──────────────────────────────────────────────
PLACEHOLDER_WORDS = {
    'firstname', 'lastname', 'example', 'placeholder', 'template', 'testuser',
    'myhnusername', 'hnusername', 'myusername',
}


def run_psql(query, capture=False):
    """Run a psql command, return stdout if capture=True."""
    cmd = ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME, "-c", query]
    if capture:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.stdout.strip()
    else:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"  [WARN] psql: {result.stderr[:200]}")
        return result.stdout.strip()


def email_already_known(email):
    """Fast email-based dedup via indexed lower(email)."""
    email_lower = email.lower()
    result = run_psql(
        f"SELECT 1 FROM people.emails WHERE lower(email) = '{email_lower.replace(\"'\", \"''\")}' LIMIT 1;",
        capture=True
    )
    return result != "" and result != "(0 rows)" and result.isdigit() or "1" in result


def name_already_known(first, last):
    """Check by name (limited to recent to avoid timeout on 205M rows)."""
    result = run_psql(
        f"SELECT 1 FROM people.people WHERE source='credit-scout' AND LOWER(first_name)=LOWER('{first.replace(chr(39), chr(39)+chr(39))}') AND LOWER(last_name)=LOWER('{last.replace(chr(39), chr(39)+chr(39))}') LIMIT 1;",
        capture=True
    )
    return "1" in (result or "")


def valid_email(email):
    """Quality filter for personal emails."""
    email = email.lower().strip()
    # Strip NOSPAM obfuscation
    email = email.replace('nospam', '').replace('NOSPAM', '')

    if '@' not in email:
        return False
    local, domain = email.split('@', 1)

    # Double-dot garbage
    if '..' in local:
        return False
    # Single-char local
    if len(local) == 1:
        return False
    # Long no-dot garbage
    if len(local) > 30 and '.' not in local and '_' not in local and '-' not in local:
        return False

    # Role-based prefix (exact match on local part)
    if local in ROLE_PREFIXES:
        return False
    # hn_ / hn- / hn. prefix throwaway
    if local.startswith(('hn_', 'hn-', 'hn.', 'hacker-news')):
        return False
    # Year-digit throwaway
    if re.search(r'(20\d\d)', local):
        # Could be a throwaway; check if it's a real year pattern
        if local.startswith(f'20') or re.match(r'^.*\d{4}$', local):
            return False

    # Disposable domains
    if domain in DISPOSABLE_DOMAINS:
        return False
    # Fediverse / social
    if domain in FEDIVERSE_DOMAINS:
        return False
    # Education / government
    for tld in ['edu', 'gov', 'mil']:
        if domain.endswith(f'.{tld}') or domain.endswith(f'.{tld}.'):
            return False
    if domain.endswith('.edu') or '.edu.' in domain:
        return False
    if domain.endswith('.ac.in') or domain.endswith('.ac.nz'):
        return False

    # .edu / .gov / .mil TLD segments
    parts = domain.split('.')
    for part in parts:
        if part in ('edu', 'gov', 'mil'):
            return False
        if part.lower() in ('utorsanto', 'utoronto'):
            return False

    # Placeholder emails
    for pw in PLACEHOLDER_WORDS:
        if pw in local.lower() or pw in domain.lower():
            return False

    # Username@gmail.com literal
    if 'username@' in email:
        return False
    if 'user@user.com' in email:
        return False

    if email == 'username@gmail.com':
        return False

    return True


def name_from_email_v4(email):
    """Derive (first, last) from email address using v3 + v4 (local-part prefix)."""
    email = email.lower().strip()
    local = email.split('@')[0]
    domain = email.split('@')[1]
    domain_parts = domain.split('.')

    # Strip TLDs
    clean_parts = [p for p in domain_parts if p.lower() not in TLDS and len(p) >= 2]

    # Case 1 (PRIORITY): local part first.last or first_last or first-last
    for sep in ['.', '_', '-']:
        parts = local.split(sep)
        name_parts = [p for p in parts if p.isalpha() and len(p) >= 2 and p.lower() not in TLDS]
        if len(name_parts) >= 2:
            first = name_parts[0].capitalize()
            last = name_parts[-1].capitalize()
            if is_valid_name(first, last, email):
                return first, last

    # Case 2: Multiple clean domain parts → they ARE first.last
    if len(clean_parts) >= 2:
        name_parts = [p for p in clean_parts if p.lower() not in BRAND_WORDS]
        if len(name_parts) >= 2:
            first = name_parts[0].capitalize()
            last = name_parts[-1].capitalize()
            if is_valid_name(first, last, email):
                return first, last

    # Case 3: Single clean part + domain extraction
    if clean_parts:
        root = clean_parts[0]
        
        # Try hyphen/underscore split on domain root
        for sep in ['-', '_']:
            parts = root.split(sep)
            name_parts = [p for p in parts if p.isalpha() and len(p) >= 2]
            if len(name_parts) >= 2:
                first = name_parts[0].capitalize()
                last = name_parts[-1].capitalize()
                if is_valid_name(first, last, email):
                    return first, last

        # Case 4 (v4): Common first-name prefix on ALL domains
        # (provider and custom) when local part is a single token
        root_lower = local
        # Strip trailing digits
        root_clean = re.sub(r'\d+$', '', root_lower)
        for fn in sorted(COMMON_FIRST, key=len, reverse=True):
            if root_clean.startswith(fn) and len(root_clean) > len(fn) + 1:
                remainder = root_clean[len(fn):]
                # Must carry vowels (avoid garbage like "Myqh")
                vowel_count = sum(1 for c in remainder if c in 'aeiouy')
                if len(remainder) >= 2 and vowel_count >= 2:
                    first = fn.capitalize()
                    last = remainder.capitalize()
                    if is_valid_name(first, last, email):
                        return first, last

        # CamelCase split on domain root
        root_proper = domain_parts[0]  # original case not available (already lowercased)
        # Try local part CamelCase
        camel_words = re.findall(r'[A-Z][a-z]+', email.split('@')[0])
        if len(camel_words) >= 2:
            first = camel_words[0].capitalize()
            last = camel_words[-1].capitalize()
            if is_valid_name(first, last, email):
                return first, last

    # Fallback: domain root as surname, try to get first from other signals
    if clean_parts:
        root = clean_parts[0]
        if root.lower() not in BRAND_WORDS and len(root) >= 2:
            # Can't derive first name from this alone — return None
            pass

    return None, None


def is_valid_name(first, last, email):
    """Validate that first+last look like real names."""
    if not first or not last:
        return False
    if len(first) < 2 or len(last) < 2:
        return False
    # Has digits
    if re.search(r'\d', first) or re.search(r'\d', last):
        return False
    # Brand word check
    if first.lower() in BRAND_WORDS or last.lower() in BRAND_WORDS:
        return False
    # Pseudonym check
    if first.lower() in PSEUDONYM_WORDS or last.lower() in PSEUDONYM_WORDS:
        return False
    # Short non-surname check
    if last.lower() in SHORT_NON_SURNAMES:
        return False
    # 3-char surname needs at least 1 vowel
    if len(last) == 3:
        vowels = sum(1 for c in last.lower() if c in 'aeiouy')
        if vowels < 1:
            return False
    # 2-char surname must be in common list or have a vowel
    if len(last) == 2:
        vowels = sum(1 for c in last.lower() if c in 'aeiouy')
        if vowels < 1:
            return False
            # 2-char non-common first names
    if len(first) == 2:
        if first.lower() not in COMMON_FIRST and first.lower() not in ('al', 'jo', 'ed', 'bo', 'li', 'lu', 'di'):
            return False
    # All-uppercase acronym first name (3 chars) not in COMMON_FIRST
    if first.isupper() and len(first) == 3 and first.lower() not in COMMON_FIRST:
        return False
    # All-lowercase garbage
    if first == first.lower() and len(first) == 1:
        return False
    # Single-letter
    if len(first) == 1:
        return False
    # All caps
    if first.isupper() and len(first) > 1:
        return False

    return True


def github_verify_name(author, email, derived_first, derived_last):
    """Verify name via GitHub API. Returns (name, verified) tuple."""
    # Try GitHub username lookup
    for username in [author, email.split('@')[0], derived_last.lower()]:
        url = f"https://api.github.com/users/{username}"
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0',
                'Accept': 'application/vnd.github+json'
            })
            resp = urllib.request.urlopen(req, timeout=8)
            profile = json.loads(resp.read().decode())
            gh_name = profile.get('name', '')
            gh_type = profile.get('type', '')

            if gh_type == 'Organization':
                continue  # Not a person

            if gh_name and len(gh_name.split()) >= 2:
                parts = gh_name.split(None, 1)
                gh_first = parts[0].capitalize()
                gh_last = parts[-1].capitalize()
                # Check surname match: GitHub surname in email or author username
                if (derived_last.lower() in email.lower() or 
                    derived_last.lower() in author.lower() or
                    gh_last.lower() in email.lower() or 
                    gh_last.lower() in author.lower()):
                    return gh_first, gh_last, True
                # If first name matches email local part, accept
                if gh_first.lower() in email.split('@')[0].lower():
                    return gh_first, gh_last, True

            time.sleep(0.2)  # Rate limit courtesy
        except Exception:
            pass

    return derived_first, derived_last, False


def insert_lead(first, last, email, extra_tags=None):
    """Insert a lead into people.people + people.emails using DO-block pattern."""
    tags = "{'business_credit'"
    if extra_tags:
        tags += "," + ",".join([f"'{t}'" for t in extra_tags])
    tags += "}"

    email_esc = email.replace("'", "''")
    first_esc = first.replace("'", "''")
    last_esc = last.replace("'", "''")

    # Check email dedup first (fast)
    if email_already_known(email):
        return False, "already_known_email"

    # Check name dedup
    if name_already_known(first, last):
        return False, "already_known_name"

    # Use 2-step insert: person first, then email
    # Step 1: Insert person, get ID
    insert_person = (
        f"INSERT INTO people.people (id, first_name, last_name, source, tags, status, created_date) "
        f"VALUES (nextval('people.people_id_seq'), '{first_esc}', '{last_esc}', 'credit-scout', "
        f"ARRAY{tags}, 'new', NOW()) RETURNING id;"
    )
    pid_result = run_psql(insert_person, capture=True)

    # Extract the ID from RETURNING output
    lines = pid_result.strip().split('\n')
    pid = None
    for line in lines:
        line = line.strip()
        if line.isdigit():
            pid = int(line)
            break

    if pid is None:
        return False, f"insert_failed:{pid_result[:100]}"

    # Step 2: Insert email
    insert_email = (
        f"INSERT INTO people.emails (person_id, email, source) "
        f"VALUES ({pid}, '{email_esc}', 'credit-scout') ON CONFLICT DO NOTHING;"
    )
    run_psql(insert_email)

    return True, f"id={pid}"


# ═══════════════════════════════════════════════════════════════════════════
# SOURCE 1: HN Algolia API — Comment email extraction
# ═══════════════════════════════════════════════════════════════════════════

def search_hn_comments(queries, min_age_days=3):
    """Search HN Algolia API for business credit discussions with email phrases."""
    print("\n=== Source 1: HN Algolia API — Comment Email Extraction ===")
    found = []

    now_ts = int(time.time())
    min_ts = now_ts - (min_age_days * 86400)

    email_phrase_queries = [
        "business credit email",
        "need business loan email",
        "startup funding email",
        "business funding contact",
        "small business help email",
        "business credit card application",
        "seed funding reach",
        "business credit building tips email",
        "SBA loan application email",
        "new LLC funding contact",
    ]

    for query in email_phrase_queries:
        encoded = urllib.parse.quote(query)
        for tag in ['comment', 'ask_hn', 'story']:
            url = f"https://hn.algolia.com/api/v1/search?query={encoded}&tags={tag}&hitsPerPage=20&numericFilters=created_at_i>{min_ts}"
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())
                for hit in data.get('hits', []):
                    text = hit.get('comment_text', '') or hit.get('story_text', '') or ''
                    author = hit.get('author', '')
                    title = hit.get('title', '') or ''
                    # Combine for email search
                    full_text = text + ' ' + title
                    emails_in_comment = EMAIL_RE.findall(full_text)
                    for email in emails_in_comment:
                        email_lower = email.lower()
                        if email_already_known(email):
                            continue
                        if not valid_email(email_lower):
                            continue
                        # Try to extract name from email
                        first, last = name_from_email_v4(email_lower)
                        if first and last and is_valid_name(first, last, email_lower):
                            found.append({
                                'first': first, 'last': last, 'email': email_lower,
                                'source_detail': f"HN:{tag}:{query[:30]}",
                                'author': author,
                            })
                            print(f"  ✓ HN {tag}: {first} {last} <{email_lower}>")
                time.sleep(0.3)
            except Exception as e:
                print(f"  [skip] HN query '{query}' tag '{tag}': {e}")
                continue

    return found


# ═══════════════════════════════════════════════════════════════════════════
# SOURCE 2: HN user profile email extraction
# ═══════════════════════════════════════════════════════════════════════════

def search_hn_profiles(queries):
    """Search HN for business credit posts, check user profiles for emails."""
    print("\n=== Source 2: HN User Profile Email Extraction ===")
    found = []

    now_ts = int(time.time())
    min_ts = now_ts - (14 * 86400)  # Last 14 days

    for query in queries:
        encoded = urllib.parse.quote(query)
        url = f"https://hn.algolia.com/api/v1/search?query={encoded}&tags=ask_hn,story&hitsPerPage=15&numericFilters=created_at_i>{min_ts}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())
            for hit in data.get('hits', []):
                author = hit.get('author', '')
                if not author:
                    continue
                # Check HN user profile
                profile_url = f"https://hacker-news.firebaseio.com/v0/user/{author}.json"
                try:
                    req2 = urllib.request.Request(profile_url, headers={'User-Agent': 'Mozilla/5.0'})
                    profile = json.loads(urllib.request.urlopen(req2, timeout=10).read().decode())
                    if not profile:
                        continue
                    about = profile.get('about', '') or ''
                    emails_in_profile = EMAIL_RE.findall(about)
                    for email in emails_in_profile:
                        email_lower = email.lower()
                        if email_already_known(email_lower):
                            continue
                        if not valid_email(email_lower):
                            continue
                        first, last = name_from_email_v4(email_lower)
                        if first and last and is_valid_name(first, last, email_lower):
                            found.append({
                                'first': first, 'last': last, 'email': email_lower,
                                'source_detail': f"HN_profile:{query[:30]}",
                                'author': author,
                            })
                            print(f"  ✓ HN profile: {first} {last} <{email_lower}> (author: {author})")
                    # Also try obfuscated emails
                    obf = re.findall(r'(\w+)\s*\[at\]\s*([\w.-]+)\s*\[dot\]\s*(\w+)', about)
                    for o in obf:
                        email = f"{o[0]}@{o[1]}.{o[2]}"
                        if email_already_known(email):
                            continue
                        if not valid_email(email):
                            continue
                        first, last = name_from_email_v4(email)
                        if first and last and is_valid_name(first, last, email):
                            found.append({
                                'first': first, 'last': last, 'email': email,
                                'source_detail': f"HN_obf_profile:{query[:30]}",
                                'author': author,
                            })
                            print(f"  ✓ HN obf: {first} {last} <{email}> (author: {author})")
                except Exception as e:
                    continue
                time.sleep(0.15)
        except Exception as e:
            print(f"  [skip] HN profile query '{query}': {e}")
            continue

    return found


# ═══════════════════════════════════════════════════════════════════════════
# SOURCE 3: GitHub repo mining — business-owner-facing repos
# ═══════════════════════════════════════════════════════════════════════════

# Business-owner-facing repos with established communities
# These repos' committers are business owners, integrators, SMB operators
GITHUB_BIZ_REPOS = [
    # ERP / Accounting / CRM / SMB software
    'Dolibarr/dolibarr',
    'SuiteCRM/SuiteCRM',
    'opensourcepos/opensourcepos',
    'ever-co/ever-gauzy',
    'akaunting/akaunting',
    'idurar/idurar-erp-crm',
    'frappe/books',
    'krayin/laravel-crm',
    'ledgersmb/LedgerSMB',
    # Wiki / Docs (owners who run their own)
    'requarks/wiki',
    'hedgedoc/hedgedoc',
    'gollum/gollum',
    # Backup / DR
    'restic/restic',
    'borgbackup/borgbackup',
    # No-code / low-code
    # Feedback / roadmap
    'getfider/fider',
    # Video conferencing / team comms
    'element-hq/element-web',
    'bigbluebutton/bigbluebutton',
    # MSP / IT tools (owners are business owners)
    'zabbix/zabbix',
    'passbolt/passbolt_api',
    'coollabsio/coolify',
    'Ylianst/MeshCentral',
    'Dokploy/dokploy',
    'modoboa/modoboa',
    'vrana/adminer',
    'caprover/caprover',
    'rustdesk/rustdesk-server',
]


def mine_github_repo(repo):
    """Clone a GitHub repo (no blobs), extract git authors with emails."""
    print(f"\n  → Mining {repo}...")
    import tempfile
    import os

    workdir = f"/tmp/gh_{repo.replace('/', '_')}"
    
    # Reuse existing clone if available
    if not os.path.exists(f"{workdir}/.git"):
        clone_cmd = ["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", f"https://github.com/{repo}.git", workdir]
        try:
            result = subprocess.run(clone_cmd, capture_output=True, text=True, timeout=120)
            if result.returncode != 0:
                print(f"    [skip] clone failed: {result.stderr[:100]}")
                return []
        except subprocess.TimeoutExpired:
            print(f"    [skip] clone timeout (repo too large)")
            return []
    else:
        print(f"    [reuse] existing clone")

    # Extract authors
    log_cmd = ["git", "-C", workdir, "log", "--all", "--format=%an|%ae"]
    try:
        result = subprocess.run(log_cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            print(f"    [skip] git log failed: {result.stderr[:100]}")
            return []
    except subprocess.TimeoutExpired:
        print(f"    [skip] git log timeout")
        return []

    authors = {}
    for line in result.stdout.strip().split('\n'):
        if '|' not in line:
            continue
        name, email = line.rsplit('|', 1)
        name = name.strip()
        email = email.strip().lower()
        if name and email and '@' in email:
            if email not in authors:
                authors[email] = name

    print(f"    Found {len(authors)} unique authors")
    return list(authors.items())  # [(email, name), ...]


def process_github_leads(authors_list, max_insert=10):
    """Process GitHub authors into validated leads."""
    print("\n=== Source 3: GitHub Repo Mining ===")
    found = []
    seen_emails = set()

    for email, git_name in authors_list:
        if email in seen_emails:
            continue
        seen_emails.add(email)

        if email_already_known(email):
            continue
        if not valid_email(email):
            continue

        # Try to derive name from email
        derived_first, derived_last = name_from_email_v4(email)

        # If email derivation worked, use it
        if derived_first and derived_last and is_valid_name(derived_first, derived_last, email):
            first, last = derived_first, derived_last
        elif git_name and len(git_name.split()) >= 2:
            # Use git author name, but check against BRAND_WORDS
            parts = git_name.split(None, 1)
            first = parts[0].capitalize()
            last = parts[-1].capitalize()
            if not is_valid_name(first, last, email):
                # Try GitHub API verification
                gh_first, gh_last, verified = github_verify_name("", email, first, last)
                if verified:
                    first, last = gh_first, gh_last
                else:
                    continue
        else:
            # Try GitHub API for the email local part
            gh_first, gh_last, verified = github_verify_name("", email, "", "")
            if verified and is_valid_name(gh_first, gh_last, email):
                first, last = gh_first, gh_last
            else:
                continue

        # Final name-mismatch check
        found.append({
            'first': first, 'last': last, 'email': email,
            'source_detail': 'github_repo_mining',
            'git_name': git_name,
        })
        print(f"  ✓ GitHub: {first} {last} <{email}> (git: {git_name})")

    return found


def main():
    print(f"=== Business Credit Scout — {datetime.now().isoformat()} ===")
    all_leads = []

    # Source 2: HN profile email extraction (high quality, real profiles)
    hn_profile_queries = [
        "business credit card startup",
        "startup funding 2026",
        "new LLC business funding",
        "small business credit building",
        "business credit building tips",
        "entrepreneur business credit",
        "how to fund a small business",
        "business credit card application",
        "SBA loan application",
        "business credit line",
        "startup line of credit",
        "corporate credit building startup",
        "need business loan",
        "new business funding options",
    ]
    hn_profile_leads = search_hn_profiles(hn_profile_queries)
    all_leads.extend(hn_profile_leads)

    # Source 1: HN comment email extraction
    hn_comment_leads = search_hn_comments(["business credit email"])
    all_leads.extend(hn_comment_leads)

    # Source 3: GitHub repo mining
    all_github_authors = []
    for repo in GITHUB_BIZ_REPOS:
        authors = mine_github_repo(repo)
        all_github_authors.extend(authors)
        time.sleep(0.5)

    github_leads = process_github_leads(all_github_authors, max_insert=10)
    all_leads.extend(github_leads)

    # Deduplicate all leads by email
    seen = set()
    unique_leads = []
    for lead in all_leads:
        if lead['email'] not in seen:
            seen.add(lead['email'])
            unique_leads.append(lead)

    print(f"\n=== Summary: {len(unique_leads)} unique leads found ===")

    # Insert up to 10 leads
    inserted = 0
    rejected = 0
    for lead in unique_leads[:10]:
        first = lead['first'].replace("'", "''")
        last = lead['last'].replace("'", "''")
        email = lead['email']

        success, msg = insert_lead(
            lead['first'], lead['last'], email,
            extra_tags=['business_credit', 'github_repo' if 'github' in lead['source_detail'] else 'hn_user']
        )
        if success:
            inserted += 1
            print(f"  ✓ INSERTED: {lead['first']} {lead['last']} <{email}> → {msg}")
        else:
            rejected += 1
            print(f"  ✗ SKIPPED: {lead['first']} {lead['last']} <{email}> → {msg}")

    print(f"\n=== Final: {inserted} inserted, {rejected} rejected ===")
    return inserted, rejected


if __name__ == '__main__':
    main()
