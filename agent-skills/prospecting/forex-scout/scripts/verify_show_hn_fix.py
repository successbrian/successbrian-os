#!/usr/bin/env python3
"""
verify_show_hn_fix.py — Ad-hoc verification that show_hn_forex_scout.py fixes are intact.

Run after any edit to is_forex_repo() or process_repo() in show_hn_forex_scout.py:
    python3 verify_show_hn_fix.py

Verifies:
  1. Empty/None repo descriptions are rejected (pre-filter bypass bug — Sep 5, 2026 fix)
  2. REJECT_REGEX is active (non-forex repos like React, crypto are rejected)
  3. AMBIGUOUS_REJECT is active (non-financial fx/xau contexts like xauth, fx-audio are rejected)
  4. KEEP_REGEX still accepts genuine forex repos (gold-ea, mt4-bot)

If any assertion fails, the fix has regressed — do NOT run prospecting until fixed.
"""
import sys, os

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS_DIR)

import show_hn_forex_scout as fs

results = {"pass": 0, "fail": 0}

def check(label, cond):
    if cond:
        results["pass"] += 1
        print(f"  PASS: {label}")
    else:
        results["fail"] += 1
        print(f"  FAIL: {label}")

print("=== Verify is_forex_repo() post-fix ===\n")

# Empty description rejected (was bypassed before fix)
check("empty description rejected", fs.is_forex_repo("somerepo", "") == False)
check("None description rejected", fs.is_forex_repo("repo", None) == False)

# REJECT_REGEX active
check("react repo rejected", fs.is_forex_repo("next-app", "A React framework for production") == False)
check("crypto repo rejected", fs.is_forex_repo("btc-bot", "Bitcoin trading bot in Python") == False)

# AMBIGUOUS_REJECT active
check("fx audio rejected", fs.is_forex_repo("fx-audio", "Audio effects for video games") == False)
check("xauth rejected", fs.is_forex_repo("xauth", "X11 authorization protocol") == False)

# KEEP_REGEX still accepts genuine forex repos
check("forex EA repo accepted", fs.is_forex_repo("gold-ea", "MetaTrader 4 Expert Advisor for gold scalping") == True)
check("mt4 repo accepted", fs.is_forex_repo("mt4-bot", "Automated trading bot for USDJPY scalping") == True)

print(f"\n=== Results: {results['pass']} passed, {results['fail']} failed ===")
sys.exit(0 if results["fail"] == 0 else 1)
