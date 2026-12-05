#!/usr/bin/env python3
"""Ad-hoc verification: research_engine.py DB path fix."""
import sqlite3
import re
import sys
import os

SCRIPT = "/home/successbrian/scripts/mountain_north/research_engine.py"

failures = []

# 1. Check the path constant in the script
with open(SCRIPT) as f:
    src = f.read()

m = re.search(r'ECOSYSTEM_ANYLLM\s*=\s*"([^"]+)"', src)
if not m:
    failures.append("Could not find ECOSYSTEM_ANYLLM constant")
else:
    path = m.group(1)
    print(f"ECOSYSTEM_ANYLLM = {path}")

    # Must NOT be the 0-byte truncated file
    wrong = "/home/successbrian/anything-llm/storage/anythingllm.db"
    if path == wrong:
        failures.append(f"Still points to truncated DB: {wrong}")
    else:
        print("✓ Not pointing to truncated 0-byte DB")

    # Must point to the live server/storage path
    expected = "/home/successbrian/anything-llm/server/storage/anythingllm.db"
    if path != expected:
        failures.append(f"Expected {expected}, got {path}")
    else:
        print("✓ Points to live server/storage DB")

# 2. Verify the DB file exists and has workspace_documents table
db_path = "/home/successbrian/anything-llm/server/storage/anythingllm.db"
if not os.path.exists(db_path):
    failures.append(f"DB file missing: {db_path}")
else:
    size = os.path.getsize(db_path)
    print(f"DB file size: {size} bytes")
    if size == 0:
        failures.append("DB file is 0 bytes")
    else:
        print("✓ DB file is non-empty")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='workspace_documents'")
    if cur.fetchone() is None:
        failures.append("workspace_documents table missing from live DB")
    else:
        print("✓ workspace_documents table exists")

    cur.execute("SELECT COUNT(*) FROM workspace_documents")
    count = cur.fetchone()[0]
    print(f"✓ workspace_documents row count: {count}")

    cur.execute("SELECT MAX(id) FROM workspace_documents")
    max_id = cur.fetchone()[0]
    print(f"✓ Max doc ID: {max_id}")

    # 3. Verify our pushed doc is there
    cur.execute("SELECT id, docId, workspaceId FROM workspace_documents WHERE docId LIKE '%mountain-north%'")
    rows = cur.fetchall()
    if not rows:
        failures.append("No mountain-north doc found in workspace_documents")
    else:
        print(f"✓ Mountain North doc registered: id={rows[0][0]}, docId={rows[0][1]}, workspace={rows[0][2]}")

    # 4. Verify schema matches what the script INSERTs
    cur.execute("PRAGMA table_info(workspace_documents)")
    cols = {r[1] for r in cur.fetchall()}
    required = {"id", "docId", "filename", "docpath", "workspaceId", "createdAt", "lastUpdatedAt"}
    missing = required - cols
    if missing:
        failures.append(f"INSERT columns missing from table: {missing}")
    else:
        print("✓ All INSERT columns present in schema")

    # 5. Verify the script's INSERT statement is valid
    insert_match = re.search(r'INSERT INTO workspace_documents\s*\(([^)]+)\)', src)
    if insert_match:
        insert_cols = {c.strip() for c in insert_match.group(1).split(",")}
        if not insert_cols.issubset(cols):
            failures.append(f"INSERT references columns not in table: {insert_cols - cols}")
        else:
            print(f"✓ INSERT columns valid: {insert_cols}")
    else:
        failures.append("Could not find INSERT INTO workspace_documents in script")

    conn.close()

# 6. Verify the 0-byte file is identified as the problem
truncated = "/home/successbrian/anything-llm/storage/anythingllm.db"
if os.path.exists(truncated):
    tsize = os.path.getsize(truncated)
    print(f"Truncated DB at {truncated}: {tsize} bytes (root-owned)")
    if tsize == 0:
        print("✓ Confirmed: old path is 0-byte truncated file (root cause)")
else:
    print(f"Truncated DB no longer exists at {truncated}")

print()
if failures:
    print("FAILURES:")
    for f in failures:
        print(f"  ✗ {f}")
    sys.exit(1)
else:
    print("ALL CHECKS PASSED")
    sys.exit(0)
