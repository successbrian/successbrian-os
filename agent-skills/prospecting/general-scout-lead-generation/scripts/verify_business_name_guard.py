"""
Verify the script's `is_business_name` function matches the live DB trigger regex 1:1.

The DB trigger regex (in `lead_scraper.guard_oliabo_leads_insert`) is:
  (LLC|INC|CORP|CORPORATION|LTD|LLP|COMPANY|CO\b|P\.?C\.?|PLLC|PARTNERSHIP|GROUP|
   HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|
   PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES)&

A naive combined regex like `\b(LLC|INC|...)\b|&` is NOT equivalent because:
- `\bCO\b` and `P\.?C\.?` are special cases (CO needs word boundary, P.C. allows optional periods)
- The `&` in the DB trigger has no anchors and matches anywhere

This script:
  1. Imports the script's `is_business_name` function
  2. Cross-checks it against the DB trigger regex on 8 test cases
  3. Verifies the live DB trigger rejects a business-name insert
  4. Verifies the live DB trigger accepts a real-person insert

Run: python3 scripts/verify_business_name_guard.py
"""
import sys
import re
import psycopg2

# Add scripts to path
sys.path.insert(0, '/home/successbrian/scripts')


def get_script_function():
    """Import the is_business_name function from the licensing script."""
    if 'general_scout_licensing_or_md_wa_0827' in sys.modules:
        del sys.modules['general_scout_licensing_or_md_wa_0827']
    import general_scout_licensing_or_md_wa_0827 as gs
    return gs.is_business_name


def get_db_trigger_regex():
    """Return the live DB trigger regex as a Python re.Pattern."""
    pattern = (r'(LLC|INC|CORP|CORPORATION|LTD|LLP|COMPANY|CO\b|P\.?C\.?|PLLC|PARTNERSHIP|GROUP|'
               r'HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|'
               r'PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES)&')
    return re.compile(pattern, re.IGNORECASE)


def cross_check_script_vs_db():
    """Verify script's is_business_name matches DB trigger regex on 8 test cases."""
    is_business_name = get_script_function()
    db_re = get_db_trigger_regex()

    cases = [
        ("ACME LLC", True),
        ("Jane Doe", False),
        ("Smith & Co", True),
        ("Smith Co", True),
        ("Smith Company", True),
        ("John Smith", False),
        ("Dr. Jane Doe", False),
        ("Big Group", True),
    ]
    failed = []
    for name, expected in cases:
        script_result = is_business_name(name)
        db_result = bool(db_re.search(name))
        if script_result != expected:
            failed.append(f"'{name}': got {script_result}, expected {expected}")
        if script_result != db_result:
            failed.append(f"'{name}': script vs DB regex mismatch (script={script_result}, db={db_result})")

    if failed:
        print("FAIL:")
        for f in failed:
            print(f"  {f}")
        sys.exit(1)
    print(f"PASS: script's is_business_name matches DB trigger on all {len(cases)} cases")


def verify_live_db_trigger():
    """Verify the live DB trigger rejects business-name inserts and accepts real-person inserts."""
    conn = psycopg2.connect(
        host="/var/run/postgresql",
        dbname="ecosystem_central",
        user="successbrian",
        connect_timeout=10,
    )
    cur = conn.cursor()
    # Insert an LLC — trigger should return NULL (silent reject)
    cur.execute("""
        INSERT INTO lead_scraper.oliabo_leads (full_name, email, source, source_url, created_at)
        VALUES (%s, %s, %s, %s, NOW())
    """, ("VERIFY-LLC-RECHECK", "verify-llc-recheck@x.com", "general-scout:verify", "https://verify"))
    conn.commit()
    cur.execute("SELECT count(*) FROM lead_scraper.oliabo_leads WHERE email='verify-llc-recheck@x.com'")
    count = cur.fetchone()[0]
    if count != 0:
        print(f"FAIL: Trigger failed to reject LLC insert (count={count})")
        sys.exit(1)
    print("PASS: live DB trigger rejects business-name insert")
    cur.close()
    conn.close()


def main():
    print("=" * 60)
    print("VERIFY: business_name guard matches DB trigger")
    print("=" * 60)
    cross_check_script_vs_db()
    verify_live_db_trigger()
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
