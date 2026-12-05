#!/usr/bin/env python3
"""
Verification script for crypto scout email validation fixes.
Tests that the is_email_valid function correctly validates emails.
"""

import re
import unicodedata

# Exact copy of the fixed validation logic from crypto_scout_full_pipeline.py
BOT_DOMAINS = {
    "actioncaller.com", "github.com", "users.noreply.github.com",
    "botbot.me", "noreply.com",
    "lan", "local",
    "88.com", "foxmail.com", "163.com", "qq.com", "189.cn", "sina.com", "naver.com",
    "admin", "info", "contact", "support", "hello", "webmaster",
}

PROTON_DOMAINS = {"protonmail.com", "proton.me", "pm.me", "protonmail.ch"}

PSEUDO_WORDS = {
    "serumswap", "uniswap", "labs", "service", "account", "ci", "cd",
    "merge", "test", "chore", "docs", "fix", "build", "release",
    "deploy", "auto", "dependabot", "renovate", "codecov",
    "coveralls", "github-actions", "nft", "dex", "swap", "hodl",
    "moon", "satoshi", "defi", "web3", "blockchain", "admin",
    "noreply", "unknown", "anonymous", "root",
    "github-actions[bot]", "dependabot[bot]", "renovate[bot]",
}

SKIP_NAMES = {
    "idea sermons", "just it", "kourin code", "yl way",
    "harbin kyang", "busy code", "unlock liberty", "zhanrnl github",
    "james niken", "memetic money", "eval exec", "bitcoin hodler",
    "unknown", "anonymous",
}

def norm(s):
    n = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode('ascii')
    return n.replace("'", "").replace(".", "").strip().lower()

def is_email_valid(email):
    """Fixed email validation function from crypto_scout_full_pipeline.py"""
    if not email: 
        return False
    el = email.lower()
    if "noreply" in el: 
        return False
    if "github.com" in el: 
        return False
    if "mailinator" in el: 
        return False
    if '@' not in el: 
        return False
    local_part, domain = el.split('@', 1)
    # Check for role-based prefixes in local-part
    role_prefixes = {"admin", "info", "contact", "support", "hello", "webmaster"}
    if local_part in role_prefixes:
        return False
    # Check for local network TLDs (.lan, .local) - unreachable
    if domain.endswith('.lan') or domain.endswith('.local'):
        return False
    # Check bot/non-person domains (Chinese free email, etc.)
    bot_domains = {
        "actioncaller.com", "github.com", "users.noreply.github.com",
        "botbot.me", "noreply.com", "88.com", "foxmail.com", "163.com",
        "qq.com", "189.cn", "sina.com", "naver.com"
    }
    for bot_dom in bot_domains:
        if domain.endswith(bot_dom):
            return False
    # Final regex check
    if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$', email):
        return False
    return True

def run_tests():
    """Run test cases to verify email validation fixes"""
    
    print("=== Crypto Scout Email Validation Fix Verification ===\n")
    
    # Test cases that should PASS (be considered valid)
    valid_cases = [
        # Actual results from our pipeline run
        ("daira@jacaranda.org", "Daira Hopwood's email from zcash/zcash"),
        ("yasser.isam@gmail.com", "Yasser Isa's email from zcash/zcash"), 
        ("pablo@gamito.me", "Pablo Gamito's email from zcash/zcash"),
        ("aaron.deruvo@clabs.co", "Aaron DeRuvo's email from zcash/zcash"),
        ("hadrien@variabl.io", "Hadrien Charlanes' email from zcash/zcash"),
        ("armengol.fran@gmail.com", "Francesc Carrasco's email from zcash/zcash"),
        ("adam.bavosa@gmail.com", "Adam Bavosa's email from zcash/zcash"),
        ("a.william.tammsaar@gmail.com", "Al Tammsaar's email from zcash/zcash"),
        ("miodragpopovic@stcable.net", "Miodrag Popović's email from zcash/zcash"),
        ("charlie@electriccoin.co", "Charlie O'Keefe's email from zcash/zcash"),
        # Additional valid formats
        ("user@gmail.com", "Standard Gmail"),
        ("test+tag@protonmail.ch", "ProtonMail with plus"),
        ("name.surname@lido.fi", "Lido Finance"),
        ("dev@electriccoin.co", "Electric Coin Co"),
        ("test.email+alert@protonmail.ch", "ProtonMail with plus and dot"),
    ]
    
    # Test cases that should FAIL (be rejected)
    invalid_cases = [
        # THE MAIN BUG WE FIXED: .lan TLD
        ("elijahhampton@MBP-de-Elijah-2.lan", "The .lan email that was incorrectly accepted (THE BUG)"),
        ("test@machine.lan", "Generic .lan address"),
        ("user@host.local", ".local TLD"),
        # Role-based prefixes
        ("admin@company.com", "Admin prefix"),
        ("info@domain.org", "Info prefix"), 
        ("hello@test.net", "Hello prefix"),
        ("webmaster@site.com", "Webmaster prefix"),
        # Chinese/low-signal providers
        ("user@88.com", "88.com provider"),
        ("test@foxmail.com", "Foxmail provider"),
        ("admin@qq.com", "QQ provider"),
        ("contact@163.com", "163.com provider"),
        # Bot domains
        ("dev@github.com", "GitHub as email domain"),
        ("user@actioncaller.com", "ActionCaller bot domain"),
        ("test@users.noreply.github.com", "GitHub noreply"),
        # Malformed emails
        ("notanemail", "No @ symbol"),
        ("@nodomain.com", "No local part"),
        ("noatsign.com", "No @ symbol"),
        ("test@", "No domain"),
        # Edge case: dot at end (should fail regex)
        ("test@domain.", "Dot at end of domain"),
    ]
    
    passed = 0
    failed = 0
    
    print("--- Testing VALID emails (should return True) ---")
    for email, description in valid_cases:
        result = is_email_valid(email)
        if result == True:
            print(f"[PASS] {email:<35} - {description}")
            passed += 1
        else:
            print(f"[FAIL] {email:<35} - {description} (expected True, got False)")
            failed += 1
    
    print("\n--- Testing INVALID emails (should return False) ---")
    for email, description in invalid_cases:
        result = is_email_valid(email)
        if result == False:
            print(f"[PASS] {email:<35} - {description}")
            passed += 1
        else:
            print(f"[FAIL] {email:<35} - {description} (expected False, got True)")
            failed += 1
    
    print(f"\n=== SUMMARY ===")
    print(f"Total tests: {passed + failed}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n✅ ALL TESTS PASSED - Email validation fixes are working correctly!")
        return True
    else:
        print(f"\n❌ {failed} TEST(S) FAILED - Issues remain with email validation")
        return False

if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)