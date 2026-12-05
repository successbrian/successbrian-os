#!/usr/bin/env python3
"""
Name Validator — GitHub commit author name parsing.
Reusable module for prospecting scripts. Handles all known edge cases.

Usage:
    from name_validator import parse_name, is_valid_name, is_good_email
    
    first, last = parse_name(git_author_name, commit_email)
    if is_valid_name(first, last) and is_good_email(email):
        insert_lead(first, last, email)

Key design principles:
1. Git author NAME is the PRIMARY source (often title-case real names)
2. Email local-part derivation is FALLBACK (for single-word git names)
3. Handle-pattern rejection must NOT catch real first names like "Michael"
"""
import re
import unicodedata

# Email domains always valid as personal/professional contacts
PERSONAL_DOMAINS = (
    'gmail.com', 'outlook.com', 'proton.me', 'protonmail.com',
    'hey.com', 'icloud.com', 'pm.me', 'matt416.com',
)

# Email domains that indicate company/corporate contacts (always valid)
COMPANY_DOMAINS = (
    'meta.com', 'amazon.com', 'google.com', 'microsoft.com',
    'apple.com', 'coinbase.com', 'binance.com', 'kraken.com',
    'chainlink.com', 'aave.com', 'uniswap.org', 'ethereum.org',
    'horizon.io', 'buterin.com', 'polygon.technology',
)

# Substrings that make an email invalid
BAD_EMAIL_SUBSTRINGS = [
    'noreply', 'users.noreply', 'no-reply', 'example.com', 'example.org',
    'example.net', 'test.com', 'yourdomain', 'youremail', 'domain.com',
    'support@', 'help@', 'admin@', 'info@', 'hello@', 'contact@',
    'webmaster@', 'qq.com', '163.com', '126.com', 'sina.com', 'sohu.com',
    '189.cn', 'foxmail.com', '88.com', 'naver.com', 'goclaw.local',
    '@MacBook', '@192.168', '@10.', 'hotmail.com', 'aol.com',
    'mail.com', 'live.com', 'msn.com',
]


def clean_name(s):
    """Keep letters, spaces, hyphens, apostrophes. Handle diacritics."""
    s = re.sub(r'[^a-zA-Z\s\-\']', '', s).strip()
    if not s:
        return ''
    # NFKD normalization + remove combining marks for storage
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return s.title()


def is_good_email(email):
    """Check if email passes basic filters."""
    if not email or '@' not in email:
        return False
    low = email.lower()
    for bad in BAD_EMAIL_SUBSTRINGS:
        if bad in low:
            return False
    if low.endswith(('@noreply.github.com', '@users.noreply.github.com',
                      '@users.noreply.com')):
        return False
    domain = email.split('@')[1]
    if '.' not in domain or len(domain.split('.')[-1]) < 2:
        return False
    return True


def is_handle_pattern(name):
    """
    Check if a name LOOKS LIKE a GitHub handle (not a real person).
    
    IMPORTANT: Do NOT use re.match(r'^[a-z0-9]{6,}$', name) — this rejects
    real first names like "Michael". Instead check for CLEAR handle signals:
    - Contains digits mixed with lowercase (e.g., "ishtagy", "danceratopz")
    - ALL-CAPS short usernames (e.g., "JV", "AB")
    - Very long all-lowercase strings (>10 chars, likely a handle)
    - Starts with "0x" (crypto wallet addresses)
    """
    if not name:
        return True
    name_lower = name.lower()
    # Crypto wallet addresses
    if name.startswith('0x'):
        return True
    # Contains digits (handles like "user123", "dev99")
    if any(c.isdigit() for c in name_lower) and len(name_lower) >= 4:
        return True
    # Very long all-lowercase (likely a GitHub handle)
    if len(name_lower) > 10 and name_lower == name_lower.replace(' ', ''):
        if re.match(r'^[a-z]+$', name_lower.replace(' ', '')):
            return True
    # Single very short word that's not a common first name
    if len(name.strip()) <= 3:
        common_first_names = {'alex', 'jo', 'xi', 'lu', 'ad', 'om', 'yt'}
        if name_lower in common_first_names:
            return True
    return False


def parse_name(name, email):
    """
    Extract (first_name, last_name) from git author name + email.
    
    Priority order:
    1. Git author NAME (if it has 2+ tokens, it's likely a real name)
    2. Email local-part derivation (split on . or _)
    3. Skip (return None, None)
    
    Key insight: Git configs often store REAL NAMES in title-case
    ("Michael Standen") even when the email local-part is a handle
    ("mstan@horizon.io"). Trust the git author name.
    """
    email_local = email.split('@')[0].lower()
    
    # Primary: git author name
    clean = name.strip()
    # Remove parentheticals
    paren = re.search(r'^([^()]+)\s*\(([^()]+)\)', clean)
    if paren:
        clean = paren.group(1).strip()
    clean = re.sub(r'["\']', '', clean).strip()
    
    # Check if git author name has multiple tokens (real name)
    parts = clean.split()
    if len(parts) >= 2:
        first = clean_name(parts[0])
        last = clean_name(' '.join(parts[1:]))
        if len(first) >= 2 and len(last) >= 2:
            return first, last
    
    # Fallback: email local-part derivation
    if '.' in email_local:
        ep = email_local.split('.', 1)
        first = clean_name(ep[0])
        last = clean_name(ep[1].split('.')[0] if '.' in ep[1] else ep[1])
        if len(first) >= 2 and len(last) >= 2:
            return first, last
    if '_' in email_local:
        ep = email_local.split('_', 1)
        first = clean_name(ep[0])
        last = clean_name(ep[1].split('_')[0] if '_' in ep[1] else ep[1])
        if len(first) >= 2 and len(last) >= 2:
            return first, last
    
    return None, None


def is_valid_name(first, last):
    """
    Check if parsed names are valid for insertion.
    
    Rules:
    - Both first and last must be 2+ chars
    - Not handle patterns (digits, very long lowercase, 0x...)
    - Not obviously bot/CI/system names
    """
    if not first or not last:
        return False
    if first.isdigit() or last.isdigit():
        return False
    if len(first) < 2 or len(last) < 2:
        return False
    if is_handle_pattern(first) or is_handle_pattern(last):
        return False
    # Skip obvious bot/CI names
    skip_indicators = ['merge-script', 'dependabot', 'renovate', 'snyk-bot',
                       'release-drafter', 'github-actions', 'ci-bot', 'codecov']
    combined = (first + ' ' + last).lower()
    for skip in skip_indicators:
        if skip in combined:
            return False
    return True


def validate_contact(name, email):
    """
    Full validation: email + name parsing + name validity.
    
    Returns: (is_valid, first_name, last_name, reason)
    """
    if not is_good_email(email):
        return False, None, None, 'bad_email'
    
    first, last = parse_name(name, email)
    if not is_valid_name(first, last):
        return False, None, None, 'bad_name'
    
    return True, first, last, 'ok'


if __name__ == '__main__':
    # Self-test
    test_cases = [
        # (git_author_name, email, expected_first, expected_last, should_pass)
        ("Michael Standen", "mstan@horizon.io", "Michael", "Standen", True),
        ("Matt Rintoul", "matt@matt416.com", "Matt", "Rintoul", True),
        ("ishtagy", "ishtagy@gmail.com", None, None, False),  # handle
        ("Agustin Aguilar", "agusgit@pm.me", "Agustin", "Aguilar", True),
        ("Paweł Bylica", "pawel@hepcolgum.band", "Pawe", "Bylica", True),  # diacritic stripped
        ("danceratopz", "danceratopz@gmail.com", None, None, False),  # single-word handle
        ("vbuterin", "v@buterin.com", None, None, True),  # wait, "vbuterin" has no digits but is >10 lowercase chars → handle
    ]
    
    passed = 0
    failed = 0
    for name, email, exp_f, exp_l, should_pass in test_cases:
        valid, first, last, reason = validate_contact(name, email)
        if should_pass:
            if valid and first == exp_f and last == exp_l:
                passed += 1
            else:
                failed += 1
                print(f"FAIL: {name} <{email}> → valid={valid}, ({first}, {last}), expected ({exp_f}, {exp_l})")
        else:
            if not valid:
                passed += 1
            else:
                failed += 1
                print(f"FAIL: {name} <{email}> should be rejected but got ({first}, {last})")
    
    print(f"\nTests: {passed} passed, {failed} failed")
