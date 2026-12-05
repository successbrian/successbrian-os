#!/usr/bin/env python3
"""Health Scout validation self-check — run BEFORE deploying any health-scout script.

Tests the three critical validation functions (is_clean_name, is_clean_email,
clean_name_from_artist) in isolation by exec-ing them from the target script.
Catches the bugs that would otherwise corrupt the people database.

Usage:
    python3 scripts/health-scout-validate.py [target_script.py]
    Default target: cron/health_scout_run_sep16.py (if exists)

Exit code 0 = all pass. Exit code 1 = failures listed.

Bugs this catches:
  1. Comma-orphan after credential stripping ("Name, MS, RD" → "Name ;" with empty parts)
  2. CNS/CIEC not in credential regex (last name becomes "CNS" or "CIEC")
  3. noreply/no-reply missing from domain check (1234567@users.noreply.github.com passes)
  4. Real person names in FALSE_NAMES (blocks legitimate "Melanie Conrad")
  5. NAME_STOP missing credential terms (cns, rdn, ciec, etc.)
  6. NAME_STOP missing topic terms (physicians, surgery, cardio, etc.)
"""
import re, sys, ast, os

DEFAULT_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "cron", "health_scout_run_sep16.py"
)

def load_validation_ns(script_path):
    """Extract and exec all top-level defs/assigns/imports from a script."""
    with open(script_path) as f:
        source = f.read()
    tree = ast.parse(source)
    ns = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.Assign, ast.Import, ast.ImportFrom)):
            code = ast.get_source_segment(source, node)
            if code:
                try:
                    exec(code, ns)
                except Exception:
                    pass  # psycopg2 etc may fail; we only need validation fns
    return ns

def run_checks(ns):
    passed = failed = 0
    def check(label, cond):
        nonlocal passed, failed
        if cond: passed += 1
        else:
            failed += 1
            print(f"  FAIL: {label}")

    # ── Name validation ──
    for f, l in [("Amber","Fischer"),("Hannah","Kleinfeld"),("Abbie","Stasior"),
                  ("Linda","Johnmazur"),("Rob","DiMedio"),("Ed","O'Brien"),
                  ("TaShawn","Davis"),("Elizabeth","McGann"),("Melanie","Conrad"),
                  ("Melanie","Avalon")]:
        check(f"accept {f} {l}", ns["is_clean_name"](f,l))
    for f, l in [("Pacific","Time"),("American","Samoa"),("El","Salvador"),
                  ("Right","Arrow"),("Amber","CNS"),("Project","Sleep"),
                  ("Molly","Nutrition"),("American","Physicians"),("TRT","DAD"),
                  ("The","Curbsiders"),("Dr","Hyman"),("Nutritionist","Nutrition"),
                  ("Medical","Health"),("Company","Name")]:
        check(f"reject {f} {l}", not ns["is_clean_name"](f,l))

    # ── Email validation ──
    for e in ["amberfischernutrition@gmail.com", "lena.kleinfeld@allergosan-usa.com",
              "beaboutbeingbetter@gmail.com", "linda.johnmazur@gmail.com",
              "anamberadaypodcast@gmail.com"]:
        check(f"accept email {e}", ns["is_clean_email"](e))
    for e in ["noreply@gmail.com", "admin@company.com", "test.user@example.com",
              "Asset-1@4x-1536x439.png", "service@redbudmedicalspa.com",
              "hello@glp-1hub.com", "info@acast.com", "podcast@drhyman.com",
              "1234567@users.noreply.github.com", "yourname@email.com",
              "invalid-email", "test@no-tld", "test@.com",
              "test@companynoreply.com"]:
        check(f"reject email {e}", not ns["is_clean_email"](e))

    # ── Artist name parsing ──
    tests = [
        ("Amber Fischer, MS, CNS, LDN", ("Amber","Fischer")),
        ("Dr. Amie Hornaman", ("Amie","Hornaman")),
        ("Melanie Avalon, Barry Conrad", ("Melanie","Conrad")),
        ("Hannah & Lena Kleinfeld", ("Hannah","Kleinfeld")),
        ("Abbie Stasior MS, RD, CIEC", ("Abbie","Stasior")),
        ("The Curbsiders Internal Medicine Podcast", None),
        ("Project Sleep", None),
    ]
    for artist, expected in tests:
        result = ns["clean_name_from_artist"](artist)
        if expected is None:
            ok = (result == (None,None)) or (not ns["is_clean_name"](*result))
            check(f"reject artist {artist}", ok)
        else:
            check(f"parse artist {artist}", result == expected)
            if result != expected:
                print(f"  got {result}")

    # ── Bug regression tests ──
    print("\n=== BUG REGRESSION ===")
    # Bug 1: Comma-orphan in credential stripping
    stripped = ns["strip_credentials"]("Abbie Stasior MS, RD, CIEC")
    parts = stripped.split()
    check("bug1: no orphan comma parts", all(p.strip(", ") for p in parts))

    # Bug 2: CNS stripped from name
    stripped2 = ns["strip_credentials"]("Amber Fischer, MS, CNS, LDN")
    check("bug2: CNS stripped", "CNS" not in stripped2 and "LDN" not in stripped2)

    # Bug 3: noreply domain blocked
    check("bug3: noreply domain blocked", not ns["is_clean_email"]("x@users.noreply.github.com"))

    # Bug 4: Real person names not in FALSE_NAMES
    check("bug4: Melanie Conrad valid", ns["is_clean_name"]("Melanie","Conrad"))

    return passed, failed

def main():
    script = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SCRIPT
    if not os.path.exists(script):
        print(f"Script not found: {script}")
        sys.exit(2)
    print(f"=== Health Scout Validation — {script} ===\n")
    ns = load_validation_ns(script)
    if "is_clean_name" not in ns:
        print("ERROR: is_clean_name not found in script")
        sys.exit(3)
    passed, failed = run_checks(ns)
    print(f"\n=== RESULTS: {passed} passed, {failed} failed ===")
    sys.exit(1 if failed > 0 else 0)

if __name__ == "__main__":
    main()
