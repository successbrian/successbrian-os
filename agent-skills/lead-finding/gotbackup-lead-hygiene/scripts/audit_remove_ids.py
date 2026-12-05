#!/usr/bin/env python3
"""Audit leads-found.md for stale REMOVE_IDS that are still deployed.

Usage:
    python3 audit_remove_ids.py /path/to/leads-found.md /path/to/cycle_script.py

Exit codes:
    0 - clean (no stale REMOVE_IDS found)
    1 - stale REMOVE_IDS detected
"""
import re, sys

def main():
    if len(sys.argv) != 3:
        print("Usage: audit_remove_ids.py <leads.md> <cycle_script.py>", file=sys.stderr)
        sys.exit(2)

    leads_path, script_path = sys.argv[1], sys.argv[2]

    # Load leads file
    with open(leads_path) as f:
        content = f.read()
    rows = re.findall(r"^\|*\s*(\d+)\s*\|\s*\*\*", content, re.MULTILINE)
    deployed = set(int(x) for x in rows)

    # Load cycle script and extract REMOVE_IDS / BLOCKLIST
    with open(script_path) as f:
        script = f.read()

    # Extract BLOCKLIST set contents
    blocklist_match = re.search(r"BLOCKLIST\s*=\s*\{([^}]+)\}", script, re.DOTALL)
    remove_ids_match = re.search(r"REMOVE_IDS\s*=\s*\{([^}]+)\}", script, re.DOTALL)

    known_bad = set()
    for match in (blocklist_match, remove_ids_match):
        if match:
            ids = re.findall(r"\b(\d+)\b", match.group(1))
            known_bad.update(int(x) for x in ids)

    # Intersection = stale junk still deployed
    stale = deployed & known_bad

    print(f"Deployed IDs: {len(deployed)}")
    print(f"Known bad IDs in script: {len(known_bad)}")
    print(f"Stale REMOVE_IDs still in file: {len(stale)}")

    if stale:
        print(f"\nStale IDs:")
        for sid in sorted(stale):
            print(f"  {sid}")
        sys.exit(1)

    print("Clean — no stale REMOVE_IDs found.")
    sys.exit(0)

if __name__ == "__main__":
    main()
