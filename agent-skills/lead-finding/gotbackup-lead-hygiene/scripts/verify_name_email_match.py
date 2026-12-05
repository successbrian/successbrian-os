#!/usr/bin/env python3
"""Standalone name-email match verification for Got Backup leads-found.md

Usage:
  python3 verify_name_email_match.py [leads-found.md]

Exits 0 if all leads pass name/email match, 1 if any fail.
"""

import sys
import re

# Nickname mappings (must match cycle1177_find_apply.py)
NICKNAMES = {
    'jackie': 'jacqueline', 'dave': 'david', 'jenny': 'jennifer',
    'jenn': 'jennifer', 'nick': 'nicholas', 'tom': 'thomas',
    'tommy': 'thomas', 'steve': 'steven', 'joe': 'joseph',
    'joey': 'joseph', 'chris': 'christopher', 'matt': 'matthew',
    'liz': 'elizabeth', 'beth': 'elizabeth', 'kate': 'katherine',
    'katie': 'katherine', 'kathy': 'katherine', 'tony': 'anthony',
    'rick': 'richard', 'bill': 'william', 'billy': 'william',
    'bob': 'robert', 'bobby': 'robert', 'chuck': 'charles',
    'dan': 'daniel', 'danny': 'daniel', 'pat': 'patricia',
    'mike': 'michael',
}

def has_name_fragment(name, text):
    n = name.lower().strip().rstrip('.')
    t = text.lower()
    if not n or len(n) < 2:
        return False
    if n in t:
        return True
    if n in NICKNAMES and NICKNAMES[n] in t:
        return True
    for i in range(len(n) - 2):
        frag = n[i:i+3]
        if len(frag) >= 3 and frag in t:
            return True
    return False

def name_email_match(first, last, email):
    if not email or '@' not in email:
        return True
    local = email.split('@')[0]
    domain = email.split('@')[1] if '@' in email else ''
    first_match = has_name_fragment(first, local) or has_name_fragment(first, domain)
    last_match = has_name_fragment(last, local) or has_name_fragment(last, domain)
    if not first_match and not last_match:
        return True
    return False

def main():
    leads_file = sys.argv[1] if len(sys.argv) > 1 else '/home/successbrian/gotbackup-agent-output/leads-found.md'
    
    ID_RE = re.compile(r'\|\s*(\d{6,})\s*\|')
    bad_leads = []
    total = 0
    
    with open(leads_file) as f:
        for line in f:
            if '**' not in line or '@' not in line:
                continue
            id_m = ID_RE.search(line)
            if not id_m:
                continue
            pid = id_m.group(1)
            name_m = re.search(r'\*\*(.+?)\*\*', line)
            email_m = re.search(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', line)
            if not name_m or not email_m:
                continue
            name = name_m.group(1).strip()
            email = email_m.group(1).strip()
            parts = name.replace(',', '').split()
            if len(parts) < 2:
                continue
            first = parts[0]
            last = parts[-1]
            total += 1
            if name_email_match(first, last, email):
                bad_leads.append((pid, name, email))
    
    print(f"Checked {total} leads in {leads_file}")
    if bad_leads:
        print(f"FAIL: {len(bad_leads)} name/email mismatches:")
        for pid, name, email in bad_leads:
            print(f"  ID:{pid} | {name} | {email}")
        return 1
    else:
        print("PASS: All leads have matching name/email")
        return 0

if __name__ == '__main__':
    sys.exit(main())