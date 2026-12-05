#!/usr/bin/env python3
"""
Ad-hoc verification for enrichment-people-heartbeat.py patches.
Run this after any patch to the heartbeat script to ensure:
1. Missing table queries are handled gracefully (no error spam)
2. V4Pro detection works correctly
3. Full heartbeat runs end-to-end without crashing
"""
import importlib.util
import sys
import subprocess
import os

sys.path.insert(0, '/home/agents/workspace/scripts')
spec = importlib.util.spec_from_file_location("enrichment", "/home/agents/workspace/scripts/enrichment-people-heartbeat.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

passed = 0
failed = 0

# Test 1: check_holehe_email handles missing table
print("T1: check_holehe_email missing table...")
try:
    r = mod.check_holehe_email("x@y.com")
    if r == []:
        print("  PASS"); passed += 1
    else:
        print(f"  FAIL: got {r}"); failed += 1
except Exception as e:
    print(f"  FAIL: {e}"); failed += 1

# Test 2: check_msv_scraper handles missing table
print("T2: check_msv_scraper missing table...")
try:
    r = mod.check_msv_scraper("x@y.com", "Test User")
    if r is None:
        print("  PASS"); passed += 1
    else:
        print(f"  FAIL: got {r}"); failed += 1
except Exception as e:
    print(f"  FAIL: {e}"); failed += 1

# Test 3: V4Pro detection
print("T3: V4Pro detection...")
mt, k = mod.get_model_and_url()
if mt == "deepseek" and k:
    print("  PASS"); passed += 1
else:
    print(f"  FAIL: {mt}/{bool(k)}"); failed += 1

# Test 4: End-to-end heartbeat
print("T4: Full heartbeat...")
env = {**os.environ, 'HOME': '/home/successbrian'}
r = subprocess.run(["python3", "/home/agents/workspace/scripts/enrichment-people-heartbeat.py"],
                   capture_output=True, text=True, timeout=120, env=env)
if r.returncode == 0:
    print("  PASS"); passed += 1
else:
    print(f"  FAIL: exit {r.returncode}"); failed += 1

# Test 5: No spurious error logs
print("T5: No spurious error logs...")
err_count = sum(1 for l in r.stdout.split('\n') if 'check_holehe_error' in l.lower() or 'msv check error' in l.lower())
if err_count == 0:
    print("  PASS"); passed += 1
else:
    print(f"  FAIL: {err_count} spurious errors"); failed += 1

print(f"\nResult: {passed}/{passed+failed} passed")
sys.exit(0 if failed == 0 else 1)
