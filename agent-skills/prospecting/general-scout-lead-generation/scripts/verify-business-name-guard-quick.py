#!/usr/bin/env python3
"""
Quick business-name guard verification for General Scout scripts.

Usage: Run standalone to verify the business-name guard regex.
For script-specific guards, copy the guard function inline.

This is the verification pattern from the Sep 16 2026 General Scout session.

Run: python3 scripts/verify-business-name-guard-quick.py
"""
import re, sys

# ── Business-name guard (update this to match target script) ──────────────
BUSINESS_PATTERN = re.compile(
    r'\b(INCORPORATED|INC|CORPORATION|CORP|LLC|LTD|LLP|COMPANY|CO|P\.?C\.?|PLLC|'
    r'PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|'
    r'SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|'
    r'MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|EDUCATION|FOUNDATION|'
    r'UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?)\\b|&',
    re.IGNORECASE
)

def is_business_name(name):
    if not name or not name.strip():
        return False
    if BUSINESS_PATTERN.search(name):
        return True
    if re.search(r'\bP\.?C\.?\s*$', name, re.IGNORECASE):
        return True
    return False

# ── Test cases ────────────────────────────────────────────────
TESTS = [
    # Business entities (should be REJECTED)
    ("ACME Corporation LLC", True, "Standard LLC"),
    ("Jane Doe LLC", True, "Person + LLC suffix"),
    ("Concrete Contractor LLC", True, "Trade + LLC"),
    ("ACME INC", True, "INC suffix"),
    ("Test Corporation", True, "CORPORATION suffix"),
    ("Smith P.C.", True, "P.C. suffix"),
    ("Doe & Associates", True, "& + ASSOCIATES"),
    
    # Person names (should PASS)
    ("John Smith", False, "Simple person name"),
    ("Mary Johnson", False, "Common person name"),
    ("Mobile Notary", False, "Occupation/role (NOT a business entity)"),
    
    # Known gaps (script allows, trigger catches most)
    ("Well There Is Your Problem", False, "Show name (KNOWN GAP - not in keywords)"),
    ("On Tap Podcast", False, "Show name (KNOWN GAP - PODCAST not in keywords)"),
    ("Stamford Preschool", False, "Org without keyword (KNOWN GAP)"),
    
    # Edge cases
    ("", False, "Empty string"),
    ("   ", False, "Whitespace only"),
    ("O'Brien", False, "Name with apostrophe"),
    ("Mary-Jane Smith", False, "Hyphenated name"),
]

def main():
    print("=== Business-Name Guard Quick Verification ===\n")
    passed = 0
    failed = 0
    gaps = []
    
    for name, expected, desc in TESTS:
        got = is_business_name(name)
        if got == expected:
            status = "PASS"
            passed += 1
        else:
            status = "FAIL"
            failed += 1
            gaps.append((name, got, expected, desc))
        
        flag = "✓" if got else "✗"
        print(f"  [{status}] {flag} {name!r:45s} -> {got:5s} ({desc})")
    
    print(f"\nResults: {passed} passed, {failed} failed, {len(TESTS)} total")
    
    if gaps:
        print("\nKnown gaps (script lenient, trigger catches most):")
        for name, got, expected, desc in gaps:
            print(f"  Script ALLOWS: {name!r} - {desc}")
    
    if failed == 0:
        print("\nAll tests passed!")
    else:
        print(f"\n{failed} test(s) failed")

if __name__ == "__main__":
    main()
