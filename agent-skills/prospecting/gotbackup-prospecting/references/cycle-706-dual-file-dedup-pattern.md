# Dual-File Dedup Pattern (Cycle #706+)

## Problem
The `leads-found.md` file was TRIMMED at some point in the past. The pre-trim state lives in `.backup_leads_cycle656_pre.md` (121 leads). The current file has only 104 leads. Dedup against ONLY the current file causes re-deployment of names that exist in the backup but were lost during the trim.

## Solution
Load existing names from BOTH files into a single Python set before running the NOT IN clause. This prevents re-deploying trimmed names and catches the 217+ unique deployed names across both files.

## Implementation
```python
BACKUP_FILE = "/home/successbrian/gotbackup-agent-output/.backup_leads_cycle656_pre.md"
LEADS_FILE = "/home/successbrian/gotbackup-agent-output/leads-found.md"

def load_existing_data():
    global_names = set()
    per_source_names = {}
    for filepath in [LEADS_FILE, BACKUP_FILE]:
        if not os.path.exists(filepath):
            continue
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                m = re.search(r'\*\*([^*]+?)\*\*', line)
                if m:
                    name = m.group(1).strip().upper()
                    if name and not name.replace(" ", "").isdigit() and name not in ("TOTAL", "LEADS", "NEW"):
                        global_names.add(name)
                        # Extract source label
                        sm = re.search(r'people_unified\.people\.people\s*/\s*(\S+?)\s*\|?\s*$', line)
                        if sm:
                            src_label = sm.group(1).strip().rstrip('`').rstrip('|').strip()
                            per_source_names.setdefault(src_label, set()).add(name)
    return global_names, per_source_names
```

## Why It Works
- Cycle #706 loaded 217 unique names from both files
- After deploying 10 new leads, the count rose to 228 (one source label was repeated)
- Zero overlap with backup file (verified)
- No duplicates within cycle output

## Pitfall: npi_atlanta Exhaustion
After the file trim, `npi_atlanta` (which had 18 leads in the trimmed file) is now exhausted in the dedup set. Cycle #706 returned 0 fresh rows for that source. Either rotate to a new NPI source (npi_nashville, npi_fresno_metro) or accept the gap.

## File Trim Context
- Pre-trim: 121 leads in `.backup_leads_cycle656_pre.md`
- Post-trim: 104 leads in `leads-found.md`
- Loss during trim: 17 leads (some duplicates, some non-NPI sources)
- Cycle #706 added 10 new leads, bringing current file to 114

## Verification
Run `python3 /tmp/hermes-verify-collect-cycle706.py` (saved in `/tmp/`) — tests dual-file dedup, MAX_PER_SOURCE cap, output JSON schema, header line, and source/profession coherence. 57 checks, all pass.
