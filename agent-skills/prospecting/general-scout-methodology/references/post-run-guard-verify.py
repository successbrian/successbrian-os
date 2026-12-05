#!/usr/bin/env python3
"""General Scout Post-Run Guard Verification Harness.

Run AFTER every General Scout script edit to verify the guard stack.
Usage: python3 references/post-run-guard-verify.py /path/to/script.py
Tests: credential stripping, business-name rejection, person-name gate, email validation, dedup SQL.
Covers regressions from Sep 18 2026 session.
"""
import ast, re, sys, os

def verify(script_path):
    src = open(script_path).read()
    ns = {"__name__": "not_main"}
    exec(compile(src, script_path, "exec"), ns)
    failures = []
    for fn in ["is_business_name", "is_person_name", "is_valid_email", "clean_name"]:
        if fn not in ns:
            failures.append(f"Missing function: {fn}")
    if "clean_name_for_check" in ns:
        for name, expected in [("Joe Tatta, PT, DPT", "Joe Tatta"), ("Sarah Smith, RN", "Sarah Smith"), ("Heather Hammerstedt MD", "Heather Hammerstedt")]:
            result = ns["clean_name_for_check"](name)
            if result != expected:
                failures.append(f"strip({name!r})={result!r} (expected {expected!r})")
    for name in ["My LLC", "ABC Corp", "Solve Accounting", "Add Tax Studios", "Big Pond Podcasts", "Primedia Broadcasting", "Texas Dept of Insurance"]:
        if not ns["is_business_name"](name):
            failures.append(f"BIZ-REJECT: '{name}' should be rejected")
    for name in ["Joe Tatta, PT, DPT", "Sarah Smith, RN", "David Draghinas MD", "Heather Hammerstedt MD", "Dr. James Martin"]:
        if not ns["is_person_name"](name):
            failures.append(f"PERSON-CRED: '{name}' should pass")
    for name in ["Joe", "ABC Corp", "The Show Title"]:
        if ns["is_person_name"](name):
            failures.append(f"PERSON-REJECT: '{name}' should be rejected")
    for email in ["test@gmail.com", "user@outlook.com"]:
        if ns["is_valid_email"](email) is None:
            failures.append(f"EMAIL-ACCEPT: '{email}' should pass")
    for email in ["info@company.com", "test@anchor.fm", "test+token@gmail.com", "multi@email.com", "test---bad@gmail.com"]:
        if ns["is_valid_email"](email) is not None:
            failures.append(f"EMAIL-REJECT: '{email}' should fail")
    if "NOT EXISTS" in src and src.count("%s") < 4:
        failures.append("Dedup SQL suspiciously few placeholders")
    if failures:
        print("VERIFICATION FAILED:")
        for f in failures:
            print(f"  ✗ {f}")
        sys.exit(1)
    print("VERIFICATION PASSED: all guard functions verified")
    sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <script.py>")
        sys.exit(1)
    verify(sys.argv[1])
