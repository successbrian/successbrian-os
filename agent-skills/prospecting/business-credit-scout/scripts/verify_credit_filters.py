#!/usr/bin/env python3
"""Fast verification of filter/guard changes in a credit-scout cloneN script.

Why: confirming a filter patch by re-running the full clone (20 repos, ~3 min)
is slow. This imports the clone script as a module (safe — main() runs only
under the __main__ guard) and asserts on the shared guard surface instead.
Seconds, deterministic, re-runnable.

Usage:
    python3 verify_credit_filters.py /path/to/scout_credit_cloneN.py

Exit 0 = all pass; 1 = at least one failure (names printed). Extend the check
battery inline as you discover new guard gaps (new academic domains, role
prefixes, burner words, corporate/startup domains).

All clone scripts share these guards: valid_email, is_edu_gov, parse_name,
NON_NAMES, CORPORATE_DOMAINS, BAD_LOCAL_PREFIX, EMAIL_PROVIDERS.
"""
import importlib.util
import sys


def load(path):
    spec = importlib.util.spec_from_file_location("clone", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    if len(sys.argv) < 2:
        print("usage: verify_credit_filters.py <path-to-cloneN.py>")
        return 2
    m = load(sys.argv[1])
    fails = []

    def check(label, actual, expected=True):
        ok = actual == expected
        print(("PASS" if ok else "FAIL") + "  " + label + "  got=%r want=%r" % (actual, expected))
        if not ok:
            fails.append(label)

    # Role/forwarding local prefixes must be rejected by valid_email
    for bad in ("accounts+github@chiller3.com", "billing@acme.com", "noreply@x.com"):
        check("valid_email(%s) False" % bad, m.valid_email(bad) is False)
    # ...but a real personal email still passes
    check("valid_email(andrea.sessa@gmail.com) True", m.valid_email("andrea.sessa@gmail.com") is True)

    # Academic/government domains must be caught by is_edu_gov
    for dom in ("queensu.ca", "mit.edu", "example.gov"):
        check("is_edu_gov(%s) True" % dom, m.is_edu_gov(dom) is True)
    check("is_edu_gov(gmail.com) False", m.is_edu_gov("gmail.com") is False)

    # Burner / non-name words must be in NON_NAMES and rejected by parse_name
    for w in ("produktivitet", "ahh"):
        check("%r in NON_NAMES" % w, w in m.NON_NAMES)
    fn, ln = m.parse_name("Para", "ahh-produktivitet@tutanota.com")
    check("burner parse rejects (Para/ahh-produktivitet)", fn is None or ln is None)

    # Known corporate/startup domains must be present in CORPORATE_DOMAINS
    for d in ("scarf.sh", "odoo.com", "automattic.com"):
        check("%r in CORPORATE_DOMAINS" % d, d in m.CORPORATE_DOMAINS)

    # Regression: a clean firstname.lastname still parses
    check("parse_name(Andrea Sessa)",
          m.parse_name("Andrea Sessa", "andrea.sessa@gmail.com") == ("Andrea", "Sessa"))

    print("\nRESULT:", "ALL PASS" if not fails else "FAILURES: " + repr(fails))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
