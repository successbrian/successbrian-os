# Dropdown Scam Detection (eBay Multi-Variation Bait)

## Problem
eBay listings with multi-variation dropdowns show the TOP config in title (e.g., "8GB 16GB 32GB DDR5") but the LISTED PRICE is for the CHEAPEST variant (usually 8GB). This creates false "Steal/Insane" alerts.

## Detection Patterns

### 1. Source ID Format (eBay Browse API)
```
v1|{base_item_id}|{variant_id}
```
- `variant_id != 0` = multi-variation dropdown bait
- `variant_id == 0` = single-variation (safe)

### 2. Title Patterns
```python
import re

def is_dropdown_scam_title(title: str) -> bool:
    t = title.lower()
    # Multiple capacities: "8GB 16GB 32GB", "1TB 2TB 4TB"
    if re.search(r'\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)', t):
        return True
    # Multiple capacities no spaces: "8GB16GB32GB"
    if re.search(r'\d+(?:GB|TB)\s*\d+(?:GB|TB)\s*\d+(?:GB|TB)', t):
        return True
    # Slash-separated SKUs: "E5-2690V2/2695V2", "RTX A3000/A4000"
    if re.search(r'[A-Z0-9]+(?:-[A-Z0-9]+)?\s*/\s*[A-Z0-9]+(?:-[A-Z0-9]+)?', title):
        return True
    return False
```

### 3. Validation Pipeline Integration
Add to `validate_and_promote_listings.py` as FIRST rule (before RAM size check):
```python
def rule_dropdown_scam(source_id: str, title: str):
    # Check source_id format
    if source_id and source_id.startswith('v1|'):
        parts = source_id.split('|')
        if len(parts) >= 3 and parts[2] != '0':
            return True, f"MULTI-VARIATION DROPDOWN SCAM: source_id variant={parts[2]}"
    
    # Check title patterns (see above)
    if is_dropdown_scam_title(title):
        return True, "MULTI-VARIATION TITLE: dropdown bait"
    
    return False, ""
```

## Database Trigger (marketplace_listings)
```sql
CREATE OR REPLACE FUNCTION trigger_exclude_listing()
RETURNS trigger AS $$
BEGIN
    IF NEW.source_id LIKE 'v1|%|%' THEN
        -- Extract variant (3rd pipe-delimited field)
        IF split_part(NEW.source_id, '|', 3) <> '0' THEN
            NEW.status := 'deleted';
            NEW.deal_flags = jsonb_set(
                COALESCE(NEW.deal_flags, '{}'),
                '{scam_reason}',
                to_jsonb('Multi-variation dropdown bait: source_id variant=' || split_part(NEW.source_id, '|', 3))
            );
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER exclude_dropdown_scam
BEFORE INSERT OR UPDATE ON marketplace_listings
FOR EACH ROW EXECUTE FUNCTION trigger_exclude_listing();
```

## Defense-in-Depth Layers

| Layer | Location | Catches |
|-------|----------|---------|
| 1. Scraper | `typo_sniper_pipeline.py`, `ebay_browse_flips_fallback.py` | Preserves raw `v1|...|variant` in `source_id` |
| 2. DB Trigger | `trigger_exclude_listing()` on `marketplace_listings` | Auto-drops on INSERT/UPDATE |
| 3. Validation Pipeline | `validate_and_promote_listings.py` rule `dropdown_scam` | Catches staging → main promotion |
| 4. Alerting | `deal_alerter.py` / Telegram | Final human review |

## Fixed This Session (Aug 25, 2026)

### Files Modified
- `/home/dealsdesk/scripts/validate_and_promote_listings.py` — Added `dropdown_scam` rule as FIRST validation rule
- `/home/dealsdesk/scripts/typo_sniper_pipeline.py` — Preserves raw `item_id` in `source_id` when it starts with `v1|`
- `/home/dealsdesk/scripts/ebay_browse_flips_fallback.py` — Preserves raw `itemId` in `source_id` when it starts with `v1|`
- `/home/dealsdesk/scripts/run_typo_sniper_cron.py` — Preserves raw `item_id` in `source_id` when it starts with `v1|`

### Test Result
```python
source_id = 'v1|12345|123'
title = '8GB 16GB 32GB DDR5 4800 5600 Desktop Memory'
# Result: REJECTED [dropdown_scam]: MULTI-VARIATION DROPDOWN SCAM: source_id variant=123
```

## Pitfalls

1. **Rule order matters** — `dropdown_scam` MUST run before `ram_under_16gb` (which sees "8GB" and rejects for wrong reason)

2. **Not all scrapers preserve raw itemId** — Only the three fixed above do. Others (jawa, govdeals, scrapfly) use synthetic `source_id`. Check each scraper.

3. **Title pattern false positives** — Legitimate bundles like "2x 16GB = 32GB kit" may match. Refine with context (e.g., require "DDR5 4800 5600" style speed listings).

4. **Source ID not always available** — Some scrapers don't capture eBay's versioned itemId. Title pattern is fallback.

5. **Trigger doesn't fire on staging** — Only on `marketplace_listings`. Validation pipeline catches staging→main.