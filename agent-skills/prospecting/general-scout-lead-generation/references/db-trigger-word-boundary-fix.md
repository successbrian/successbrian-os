# DB Trigger Word-Boundary Fix (Aug 30 2026)

## Problem
The `guard_oliabo_leads_insert` BEFORE INSERT trigger on `lead_scraper.oliabo_leads`
was rejecting legitimate person names because its business-name regex lacked word
boundaries. Examples:
- "Vincent" → matched `INC` (substring) ❌ false reject
- "MPCC" → matched `PC` (substring) ❌ false reject
- "Princess" → matched `INC` (substring) ❌ false reject
- "Lincourt" → matched `INC` (substring) ❌ false reject

This blocked all licensing-board leads (296 rejections in one run, 0 inserts).

## Root Cause
The original trigger regex used bare substring alternation:
```sql
NEW.full_name ~* '(INCORPORATED|INC|CORP|CORPORATION|LTD|LLP|COMPANY|CO|...)'
```
With no word anchors, `INC` matches inside any name containing those letters.

## Fix
Replaced with PostgreSQL POSIX word anchors `\m` (start-of-word) / `\M`
(end-of-word), inside a `$$`-quoted dollar string:

```sql
CREATE OR REPLACE FUNCTION lead_scraper.guard_oliabo_leads_insert()
RETURNS TRIGGER AS $$
DECLARE
    biz_name boolean;
    other_name text;
BEGIN
    IF NEW.source IS NULL OR NEW.source NOT LIKE 'general-scout%' THEN
        RETURN NEW;
    END IF;

    biz_name := (NEW.full_name IS NOT NULL AND (
        -- Word-anchored keywords (MUST use \m / \M, not \b)
        NEW.full_name ~* '$$\\m(INCORPORATED|INC|CORPORATION|CORP|LLC|LTD|LLP|COMPANY|CO|PLLC|PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS)\\M$$'
        -- Trailing P.C. / P C at end of name
        OR NEW.full_name ~* '$$\\mP\\.?C\\.?\\s*$$'
        -- Ampersand partnership check
        OR NEW.full_name ~ '&'
    ));

    IF biz_name THEN
        RETURN NULL;
    END IF;

    -- Exact (full_name, email) duplicate
    IF EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads
               WHERE full_name = NEW.full_name AND email = NEW.email) THEN
        RETURN NULL;
    END IF;

    -- Cross-join guard: email already mapped to a DIFFERENT full_name
    SELECT full_name INTO other_name FROM lead_scraper.oliabo_leads
    WHERE email = NEW.email AND full_name IS DISTINCT FROM NEW.full_name
    LIMIT 1;
    IF other_name IS NOT NULL THEN
        RETURN NULL;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

## PostgreSQL-Specific Notes
- `\b` does NOT work in psql — it's interpreted as backspace in `E''` or `$$`...$$`
  strings. Use POSXI `\m` / `\M` word anchors instead.
- **Flat keyword ordering**: PostgreSQL's regex engine does NOT handle nested
  optional groups like `CORP(CORATION)?`. Use flat alternatives ordered
  longest-first: `INCORPORATED|INC|CORPORATION|CORP|...`.
- `$$...$$` dollar-quoting avoids backslash escaping issues. Inside `$$`,
  `\m`, `\M`, `\.`, `\s` etc. are passed directly to the regex engine.

## Python-Side Mirror
The script-side `is_business_name()` must mirror the DB trigger:
```python
TRIGGER_KEYWORDS = ("INCORPORATED|INC|...")
# P\.?C\.? MUST be INSIDE the \b...\b group (not a bare | alternation)
BUSINESS_PATTERN = re.compile(
    r'\b(?:' + TRIGGER_KEYWORDS + r'|P\.?C\.?|PLLC)\b|&',
    re.IGNORECASE
)
# Separate trailing P.C. check (handles \b after dot failing)
if re.search(r'\bP\.?C\.?\s*$', name, re.IGNORECASE):
    return True
```

### Pitfall: Bare `P\.?C\.?` Alternation
Writing `r'\b(?:KEYWORDS)\b|&|P\.?C\.?'` (P.C. as a bare alternation outside
the `\b...\b` group) causes false matches on person names like "MPCC" (the
"PC" in MPCC matches `\P\.?C\.?`). The P.C. pattern MUST be inside the
word-boundary group.
