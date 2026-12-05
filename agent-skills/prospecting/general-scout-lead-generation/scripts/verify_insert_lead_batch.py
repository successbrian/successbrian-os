"""
Verify the temp-table fix for `insert_lead_batch`.

Bug: Original script's `DROP TABLE IF EXISTS _gs_staging` followed by `CREATE TEMP TABLE _gs_staging`
worked for the first batch but FAILED on the second batch in the same connection
(the first commit had already invalidated the temp table).

Fix: Use `CREATE TEMP TABLE IF NOT EXISTS _gs_staging` + `TRUNCATE _gs_staging`.

This script runs `insert_lead_batch` twice in the same connection to verify the fix.

Run: python3 scripts/verify_insert_lead_batch.py
"""
import sys
import uuid
import psycopg2

sys.path.insert(0, '/home/successbrian/scripts')


def test_patched_function_reuses_temp_table():
    """Run insert_lead_batch twice in a row to verify the temp-table bug is fixed."""
    if 'general_scout_podcast_scrape_0821' in sys.modules:
        del sys.modules['general_scout_podcast_scrape_0821']
    import general_scout_podcast_scrape_0821 as gs

    conn = psycopg2.connect(
        host="/var/run/postgresql",
        dbname="ecosystem_central",
        user="successbrian",
        connect_timeout=10,
    )
    # Use unique emails each run to avoid the email-dedup block
    s1 = uuid.uuid4().hex[:6]
    s2 = uuid.uuid4().hex[:6]
    leads1 = [
        (f"Patch Verify One {s1}", f"patch-verify-1-{s1}@x.com", "https://verify"),
        (f"Patch Verify Two {s1}", f"patch-verify-2-{s1}@x.com", "https://verify"),
    ]
    leads2 = [
        (f"Patch Verify Three {s2}", f"patch-verify-3-{s2}@x.com", "https://verify"),
    ]
    n1 = gs.insert_lead_batch(conn, leads1)
    n2 = gs.insert_lead_batch(conn, leads2)
    assert n1 >= 0, f"First batch failed: {n1}"
    assert n2 >= 0, f"Second batch failed (this is the bug we just fixed): {n2}"
    print(f"PASS: insert_lead_batch runs twice without temp-table bug (n1={n1}, n2={n2})")
    print(f"  Test rows for cleanup: {leads1[0][1]}, {leads1[1][1]}, {leads2[0][1]}")
    cur = conn.cursor()
    cur.close()
    conn.close()


def test_function_signature_unchanged():
    """The patch should NOT have changed the function signature or main flow."""
    if 'general_scout_podcast_scrape_0821' in sys.modules:
        del sys.modules['general_scout_podcast_scrape_0821']
    import general_scout_podcast_scrape_0821 as gs
    import inspect
    sig = inspect.signature(gs.insert_lead_batch)
    assert "conn" in sig.parameters
    assert "leads" in sig.parameters
    print("PASS: insert_lead_batch signature unchanged")


def main():
    print("=" * 60)
    print("VERIFY: insert_lead_batch temp-table fix")
    print("=" * 60)
    test_patched_function_reuses_temp_table()
    test_function_signature_unchanged()
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
