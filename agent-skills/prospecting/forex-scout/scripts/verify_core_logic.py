#!/usr/bin/env python3
"""
Verification script for forex-scout core logic.
Tests is_junk_email and infer_name functions with known good/bad cases.
"""

import sys
import os

# Add the forex-scout scripts directory to path
script_dir = os.path.join(os.path.dirname(__file__))
sys.path.insert(0, script_dir)

def test_is_junk_email():
    """Test the is_junk_email function."""
    try:
        from forex_scout_v4 import is_junk_email
        
        # Test cases that should be junk (return True)
        junk_emails = [
            'noreply@github.com',
            'support@broker.com',
            'admin@site.local',
            'user@bot.',
            'test@forge.mql5.io',
            '12345@qq.com',
            'ab@gmail.com',  # too short
            'a1b2c3@gmail.com',  # alpha+numeric handle
            'vps.admin@server.com',
            'ubuntu@host.ovh.ca',
            'abcdefghij12@gmail.com',  # long handle + 2 digits
            'ehsan.r.s2@gmail.com.com',  # note: double .com from our actual results
            'han@lunardigitalassets.com',  # corporate (Sep 1 Run 21)
            'yoonhs@uci.edu',  # institutional (Sep 1 Run 21)
            'hitoshi@alpaca.markets',  # corporate (Sep 1 Run 20)
            'x@mgm-tp.com',  # corporate broker (Sep 1 Run 20)
            'bots@boppleton.com',  # role email (Sep 1 Run 21)
        ]
        
        # Test cases that should NOT be junk (return False)
        valid_emails = [
            'real.person@gmail.com',
            'trader.expert@yahoo.com',
            'first_last@domain.com',
            'first-last@domain.com',
            'first.last@domain.com',
            'john.doe@company.co.uk',
            's.trading@protonmail.ch',
            'm.rohit.patel42@gmail.com',  # from our actual results
            'shyampworkspace@gmail.com',  # from our actual results
            'fariborz.vrm@gmail.com',  # from our actual results
        ]
        
        print("Testing is_junk_email function:")
        all_passed = True
        
        for email in junk_emails:
            result = is_junk_email(email)
            if not result:
                print(f"  ❌ FAIL: '{email}' should be junk but returned {result}")
                all_passed = False
            else:
                print(f"  ✅ PASS: '{email}' correctly identified as junk")
                
        for email in valid_emails:
            result = is_junk_email(email)
            if result:
                print(f"  ❌ FAIL: '{email}' should be valid but returned {result}")
                all_passed = False
            else:
                print(f"  ✅ PASS: '{email}' correctly identified as valid")
        
        return all_passed
    except Exception as e:
        print(f"❌ Error testing is_junk_email: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_infer_name():
    """Test the infer_name function."""
    try:
        from forex_scout_v4 import infer_name
        
        # Test cases based on what we actually saw in the run
        test_cases = [
            # (author_name, email, expected_first, expected_last, description)
            ('Sandeep Verma', 'm.rohit.patel42@gmail.com', 'Sandeep', 'Verma', 'from actual result - git author has real name'),
            ('Shyam Prakash', 'shyampworkspace@gmail.com', 'Shyam', 'Prakash', 'from actual result - git author has real name'),
            ('Fariborz Vermuei', 'fariborz.vrm@gmail.com', 'Fariborz', 'Vermuei', 'from actual result - git author has real name'),
            ('ehsan', 'ehsan.r.s2@gmail.com.com', None, None, 'git author is handle, should rely on profile API (returns None without API call)'),
            ('Adam Mahmood', 'adds.mahmmod786@gmail.com', None, None, 'git author looks like handle'),
            ('markjspivey-xwisee', 'mark.spivey@xwisee.com', 'Mark', 'Spivey', 'handle author, email local-part with separator gives real name'),
            # Additional test cases
            ('John Doe', 'john.doe@email.com', 'John', 'Doe', 'basic case'),
            ('jane_smith', 'jane_smith@email.com', 'Jane', 'Smith', 'underscore in email'),
            ('bob-jones', 'bob-jones@trading.com', 'Bob', 'Jones', 'hyphen in author'),
            ('Mr.Durgut', 'pcseviyoz@gmail.com', None, None, 'Mr prefix rejected by v3 SKIP_FIRST_NAMES'),
        ]
        
        print("\nTesting infer_name function:")
        all_passed = True
        
        for author_name, email, expected_first, expected_last, desc in test_cases:
            first, last = infer_name(author_name, email)
            if first == expected_first and last == expected_last:
                print(f"  ✅ PASS: {desc}")
                print(f"      '{author_name}' / '{email}' -> {first} {last}")
            else:
                print(f"  ❌ FAIL: {desc}")
                print(f"      '{author_name}' / '{email}' -> {first} {last}, expected {expected_first} {expected_last}")
                all_passed = False
                
        return all_passed
    except Exception as e:
        print(f"❌ Error testing infer_name: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_regex_patterns():
    """Test that the forex/reject regex patterns work."""
    try:
        from forex_scout_v4 import KEEP_REGEX, REJECT_REGEX
        
        print("\nTesting regex patterns:")
        
        # Test cases that should match KEEP (and ideally not REJECT)
        keep_tests = [
            ("forex-trading-bot", True, "should match KEEP"),
            ("MT5 Expert Advisor", True, "should match KEEP"),
            ("gold scalper ea", True, "should match KEEP"),
            ("bitcoin miner", False, "should NOT match KEEP (crypto)"),
            ("django web app", False, "should NOT match KEEP (framework)"),
            ("security scanner", False, "should NOT match KEEP (security)"),
        ]
        
        # Test cases that should match REJECT
        reject_tests = [
            ("board-game ai", True, "should match REJECT"),
            ("forex analyzer", False, "should NOT match REJECT (forex term)"),
            ("mt5 indicator", False, "should NOT match REJECT (mt5 term)"),
            ("gold trading system", False, "should NOT match REJECT (gold term)"),
        ]
        
        all_passed = True
        
        for text, should_keep, desc in keep_tests:
            keep_result = bool(KEEP_REGEX.search(text))
            if keep_result == should_keep:
                print(f"  ✅ PASS KEEP: '{text}' -> {keep_result} ({desc})")
            else:
                print(f"  ❌ FAIL KEEP: '{text}' -> {keep_result}, expected {should_keep} ({desc})")
                all_passed = False
        
        for text, should_reject, desc in reject_tests:
            reject_result = bool(REJECT_REGEX.search(text))
            if reject_result == should_reject:
                print(f"  ✅ PASS REJECT: '{text}' -> {reject_result} ({desc})")
            else:
                print(f"  ❌ FAIL REJECT: '{text}' -> {reject_result}, expected {should_reject} ({desc})")
                all_passed = False
        
        return all_passed
    except Exception as e:
        print(f"❌ Error testing regex patterns: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=== Forex Scout Core Logic Verification ===\n")
    
    test1 = test_is_junk_email()
    test2 = test_infer_name()
    test3 = test_regex_patterns()
    
    print("\n" + "="*50)
    if test1 and test2 and test3:
        print("🎉 All verification tests PASSED")
        return 0
    else:
        print("❌ Some verification tests FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())