# Guard Fixes Discovered - Sep 17 2026 Session

During the fresh-niche podcast RSS sweep on September 17 2026, two gaps were discovered in the general-scout guard stack:

## 1. Missing RESTAURANT Keyword in BUSINESS_NAME_RE

A business name "Smith Family Restaurant" slipped through the `_is_business_name()` guard and inserted as a lead. The keyword list was missing "RESTAURANT".

**Fixed:** Added `RESTAURANT` to the BUSINESS_NAME_RE pattern:
```python
BUSINESS_NAME_RE = re.compile(
    r'\b(?:LLC|INC|CORP(?:ORATION)?|LTD|LLP|COMPANY|CO|P\.?C\.?|PLLC|'
    r'PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|ASSOCIATION|'
    r'SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|'
    r'MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|EDUCATION|FOUNDATION|'
    r'UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?|CLINIC|'
    r'ACADEMY|CENTER|CENTRE|SPA|SALON|STUDIO|BARBERSHOP|SURGERY|'
    r'ENTERTAINMENT|FITNESS|COSMETIC|COACHING|WORKER|UNFILTERED|BAR|RESTAURANT|'  # <-- Added
    r'PODCAST|SHOW|MAGAZINE|NETWORK|RADIO|MEDIA|BROADCAST|TALKS?|CAST|'
    # ... rest unchanged
```

**Rule of thumb:** After adding new niche terms to podcast RSS sweeps, audit the BUSINESS_NAME_RE list for relevant keywords (especially food/hospitality terms).

## 2. Missing exe TLD in BAD_TLDS

An email `name@company.exe` passed the `_valid_email()` guard because `.exe` was not in the BAD_TLDS blocklist.

**Fixed:** Added `"exe"` to the BAD_TLDS frozenset:
```python
BAD_TLDS = frozenset({
    "png", "jpg", "jpeg", "gif", "svg", "bmp", "webp", "ico",
    "pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx",
    "mp3", "mp4", "wav", "mov", "webm", "avi", "mkv",
    "exe"  # <-- Added
})
```

## 3. Ad-Hoc Verification Script Pattern

Created a targeted verification script to test guard functions with positive and negative test cases:

**Pattern:**
```python
import sys
sys.path.insert(0, '/path/to/script/')
from script_name import _is_business_name, _is_person_name, _valid_email

def check(label, expected, actual):
    results.append((label, expected == actual))
    status = "PASS" if expected == actual else "FAIL"
    print(f"  [{status}] {label}: expected={expected}, got={actual}")

# Test all three guards with business names, person names, and emails
# See the verification script for full test matrix

passed = sum(1 for _, v in results if v)
total = len(results)
sys.exit(0 if passed == total else 1)
```

**Usage:** Run this pattern after modifying guard logic or before major production runs to ensure no regressions.

**Example test cases:**
- Business names: `ABC Contracting LLC`, `Smith Family Restaurant` (should reject)
- Person names: `John Smith`, `Dr. James Wilson` (should accept)  
- Emails: `john@gmail.com` (valid), `info@company.com` (invalid role prefix), `name@company.exe` (invalid TLD)

## Session Context
- Fresh niche terms: wedding, food, crafts, personal services, creative arts (86 terms)
- 917 podcasts checked, 352 feeds with email found
- 180 unique personal emails discovered, 175 business-name rows rejected by guard
- 51 initial leads inserted, 6 cleaned up post-insertion (3 business-name + 1 role-email + 2 invalid)
- Final qualified leads: 45
- Runtime: ~10 minutes for 86 terms

## Why This Matters
These guard fixes prevent business entity contamination of the Oliabo/Holehe enrichment pipeline. The hardened guard stack (script + DB trigger + dedup) must remain complete to maintain 90-100% real-email rates.