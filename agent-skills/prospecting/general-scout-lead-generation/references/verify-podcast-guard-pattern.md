# Ad-Hoc Verification Pattern for Podcast Script Guards

When making changes to `general_scout_podcast_scrape_0821.py`, verify the actual behavior
with a targeted Python probe before running the full script.

## Why

The script's INSERT SQL is multi-line and the dedup guard spans two lines. A simple
`grep` for the old email-only guard pattern gives a false positive because the old pattern
is the FIRST clause of the new hardened dual-condition guard. Manual line-by-line inspection
is error-prone.

## Pattern

```python
import tempfile, os

path = "/home/agents/workspace/general_scout_podcast_scrape_0821.py"
with open(path) as f:
    src = f.read()

checks = {
    "hardened_guard": "NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE full_name = " in src,
    "and_join": "AND NOT EXISTS" in src,
    "email_guard_only": src.count("WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = ") == 1,
    "aug28_terms": all(t in src for t in [
        "home inspection", "pest inspection", "termite control",
        "mold inspection", "radon testing", "well water testing"
    ]),
    "no_syntax_error": True,
}
try:
    compile(src, path, 'exec')
except SyntaxError as e:
    checks["no_syntax_error"] = False
    print(f"SYNTAX ERROR: {e}")

for k, v in checks.items():
    print(f"  {'PASS' if v else 'FAIL'} {k}")

all_pass = all(checks.values())
print(f"OVERALL: {'PASS' if all_pass else 'FAIL'}")
```

## What to Check

| Guard Element | Pattern | Expected |
|---|---|---|
| Full name guard present | `"NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE full_name = "` | True |
| AND joining two EXISTS | `"AND NOT EXISTS"` | True |
| Email guard count (exact) | `count(email-guard-string)` | 1 (the first clause of the hardened guard) |
| New TERMS present | each term string in src | True for all |
| Script compiles | `compile(src, path, 'exec')` no error | True |

## After Any Script Edit

1. Run the verification probe
2. Confirm all PASS
3. Then run the script for real
4. Confirm INSERT count > 0 (new leads found) and business-entity filter count = 0
