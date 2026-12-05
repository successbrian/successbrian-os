#!/usr/bin/env python3
"""
dedup_categorize.py — Strip trailing (variable-length) UUIDs from custom-documents filenames;
report true unique count + duplication factor + top duplicates.

Usage: python3 scripts/dedup_categorize.py

This is the CORRECT way to detect re-ingestion loops. The old one-liner
`sed 's/-[a-f0-9]\{8,\}\.json$//'` fails because UUID lengths vary (8, 12, 36, 42 chars).
"""

import os
import re
import sys
import subprocess
from collections import Counter
from pathlib import Path

CUSTOM_DOCS_DIR = Path("/home/successbrian/anything-llm/storage/documents/custom-documents")
CUSTOM_DOCS_DIR_SERVER = Path("/home/successbrian/anything-llm/server/storage/documents/custom-documents")

# UUID pattern: -<8+ hex chars>.json at end of filename
UUID_SUFFIX_RE = re.compile(r'-[a-f0-9]{8,}\.json$', re.IGNORECASE)

def strip_uuid_suffix(filename: str) -> str:
    """Remove trailing -<uuid>.json suffix, return logical filename."""
    return UUID_SUFFIX_RE.sub('.json', filename)

def analyze_directory(docs_dir: Path, label: str):
    if not docs_dir.exists():
        print(f"{label}: Directory does not exist: {docs_dir}")
        return None
    
    files = list(docs_dir.glob("*.json"))
    if not files:
        print(f"{label}: No JSON files found")
        return None
    
    logical_names = [strip_uuid_suffix(f.name) for f in files]
    counter = Counter(logical_names)
    
    total_files = len(files)
    unique_logical = len(counter)
    dup_factor = total_files / unique_logical if unique_logical > 0 else 0
    
    print(f"\n{'='*60}")
    print(f"{label}")
    print(f"{'='*60}")
    print(f"  Total files on disk:     {total_files:,}")
    print(f"  Unique logical docs:     {unique_logical:,}")
    print(f"  Duplication factor:      {dup_factor:.2f}x")
    
    # Top duplicates
    top_dups = counter.most_common(20)
    print(f"\n  Top 20 duplicated logical docs:")
    for logical, count in top_dups:
        if count > 1:
            print(f"    {count:>6}x  {logical}")
    
    # Re-ingestion loop signals (100+ copies = collector loop)
    print(f"\n  🚨 RE-INGESTION LOOP CANDIDATES (100+ copies):")
    loop_found = False
    for logical, count in top_dups:
        if count >= 100:
            loop_found = True
            print(f"    {count:>6}x  {logical}  <-- LIVE COLLECTOR LOOP")
    if not loop_found:
        print(f"    (none)")
    
    return counter

def main():
    print("AnythingLLM Custom-Documents Deduplication Analysis")
    print("=" * 60)
    
    # Analyze both directories
    counter1 = analyze_directory(CUSTOM_DOCS_DIR, "Primary: /home/successbrian/anything-llm/storage/documents/custom-documents")
    counter2 = analyze_directory(CUSTOM_DOCS_DIR_SERVER, "Server:  /home/successbrian/anything-llm/server/storage/documents/custom-documents")
    
    # Combined if both exist
    if counter1 and counter2:
        combined = counter1 + counter2
        total_files = sum(combined.values())
        unique_logical = len(combined)
        dup_factor = total_files / unique_logical if unique_logical > 0 else 0
        
        print(f"\n{'='*60}")
        print("COMBINED (both directories)")
        print(f"{'='*60}")
        print(f"  Total files on disk:     {total_files:,}")
        print(f"  Unique logical docs:     {unique_logical:,}")
        print(f"  Duplication factor:      {dup_factor:.2f}x")
        
        top_dups = combined.most_common(30)
        print(f"\n  Top 30 duplicated logical docs (combined):")
        for logical, count in top_dups:
            if count > 1:
                marker = " <-- LOOP" if count >= 100 else ""
                print(f"    {count:>6}x  {logical}{marker}")

    # Also check SQLite for the ground truth (DealsDesk W7 raw- files)
    print(f"\n{'='*60}")
    print("SQLITE GROUND TRUTH — DealsDesk W7 raw-* duplicate count")
    print(f"{'='*60}")
    try:
        result = subprocess.run([
            "sqlite3", "-cmd", ".timeout 8000",
            "/home/successbrian/anything-llm/server/storage/anythingllm.db",
            "SELECT substr(filename,1,length(filename)-42) AS logical, COUNT(*) "
            "FROM workspace_documents WHERE workspaceId=7 AND filename LIKE 'raw-%' "
            "GROUP BY logical ORDER BY COUNT(*) DESC LIMIT 10;"
        ], capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0 and result.stdout.strip():
            print(result.stdout)
        else:
            print(f"  SQLite query failed or empty: {result.stderr}")
    except Exception as e:
        print(f"  Error querying SQLite: {e}")

if __name__ == "__main__":
    main()
