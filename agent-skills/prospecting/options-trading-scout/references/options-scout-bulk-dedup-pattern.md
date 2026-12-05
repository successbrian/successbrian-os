# Bulk Dedup & Insert Pattern

Use when harvesting prospects from multiple git clones and inserting net-new into DB in one batch. Verified Sep 17 2026: 121 candidates, 36 net-new inserts.

Pattern: Extract git log pairs, filter in Python, generate single SQL file with BEGIN/COMMIT, run via psql -f, verify.

Key pitfall: Name-based JOIN for email insert can match wrong person. Use exact email matching where possible.