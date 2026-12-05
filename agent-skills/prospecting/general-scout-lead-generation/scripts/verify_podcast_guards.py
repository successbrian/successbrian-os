#!/usr/bin/env python3
"""
hermes-verify-general_scout_podcast_guards.py
Ad-hoc verification of 2026-08-27 guards in general_scout_podcast_scrape_0821.py

Usage:
    python3 scripts/verify_podcast_guards.py

This script imports the actual podcast RSS script functions via exec() and tests
the business-name poison guard, email validation, and SQL dedup structure.
"""

import re
import sys

# Import the actual script's functions by exec
SCRIPT_PATH = '/home/successbrian/scripts/general_scout_podcast_scrape_0821.py'

with open(SCRIPT_PATH, 'r') as f:
    script_code = f.read()

namespace = {}
exec(script_code, namespace)

_is_business_name = namespace['_is_business_name']
_valid_email = namespace['_valid_email']

failures = []

# === Business-name guard tests ===
biz_tests = [
    ("John Smith", False),
    ("Jane Doe", False),
    ("Acme LLC", True),
    ("Smith & Associates", True),
    ("Corp Inc", True),
    ("Innova Corp", True),
    ("Smith Co", True),
    ("Smith Co.", True),
    ("Dr. P.C.", True),
    ("Fogsons Electrical", False),  # trade name, no entity suffix - not guarded
    ("CFW_Podcast", True),  # handle pattern
    ("The Un-Pastor's Spouses", False),
    ("Michel Felton", False),
    ("Ailin Darling", False),
    ("Josh Green & David Dominguez", True),  # ampersand
    ("a", True),
    ("ab", True),
    ("abc", False),
    ("Co", True),
    ("Co.", True),
    ("Smith Company", True),
    ("Venture Group", True),
    ("Holdings LLC", True),
]

print("=== Business-name guard ===")
for name, expected in biz_tests:
    result = _is_business_name(name)
    if result != expected:
        failures.append(f"biz: '{name}' -> {result} (exp {expected})")
        print(f"  FAIL: '{name}' -> {result} (expected {expected})")
    else:
        print(f"  OK: '{name}' -> {result}")

# === Email validation tests ===
email_tests = [
    ("john@gmail.com", "john@gmail.com"),
    ("info@example.com", None),
    ("sales@company.org", None),
    ("noreply@podcast.com", None),
    ("hello@domain.net", None),
    ("coach.john@yahoo.com", "coach.john@yahoo.com"),
    ("john@company.com", None),
    ("jane.doe@outlook.com", "jane.doe@outlook.com"),
    ("support@domain.io", None),
    ("no-reply@site.com", None),
    ("booking.smith@gmail.com", None),
    ("producer.jane@gmail.com", None),
    ("editor.bob@yahoo.com", None),
    ("host.mike@gmail.com", None),
    ("podcast.tom@yahoo.com", None),
]

print("\n=== Email validation ===")
for email, expected in email_tests:
    result = _valid_email(email)
    if result != expected:
        failures.append(f"email: '{email}' -> {result} (exp {expected})")
        print(f"  FAIL: '{email}' -> {result} (expected {expected})")
    else:
        print(f"  OK: '{email}' -> {result}")

# === SQL dedup structure ===
print("\n=== SQL dedup structure ===")
if 'WHERE NOT EXISTS (\n            SELECT 1 FROM lead_scraper.oliabo_leads o WHERE o.email = s.email\n        )' in script_code:
    print("  OK: Per-email dedup guard present")
else:
    failures.append("Missing per-email dedup in SQL")

if 'WHERE o.full_name = s.full_name AND o.email = s.email' in script_code:
    print("  OK: Cross-join (name+email) dedup guard present")
else:
    failures.append("Missing cross-join dedup in SQL")

# === Business-name regex ===
print("\n=== Business-name regex ===")
if "BUSINESS_NAME_RE" in script_code:
    print("  OK: BUSINESS_NAME_RE defined")
else:
    failures.append("BUSINESS_NAME_RE not found")

# === Source tag ===
if 'SOURCE = "general-scout:podcast-rss"' in script_code:
    print("  OK: Source tag correct")
else:
    failures.append("Source tag missing/incorrect")

# === Personal domains ===
if '"gmail.com"' in script_code and '"yahoo.com"' in script_code:
    print("  OK: Personal domains include gmail/yahoo")
else:
    failures.append("Personal domains missing expected entries")

# === Summary ===
print(f"\n=== SUMMARY: {len(failures)} failure(s) ===")
for f in failures:
    print(f"  - {f}")

sys.exit(1 if failures else 0)