# eBay Browse API itemId Format for Dropdown Detection

## Format

The eBay Browse API returns `itemId` in versioned format:

```
v1|<base_item_id>|<variant_id>
```

- `v1` — version prefix
- `<base_item_id>` — numeric base item ID (e.g., `395390270889`)
- `<variant_id>` — numeric variant identifier

## Dropdown Bait Detection

**`variant_id != 0` = Multi-variation dropdown bait listing**

| variant_id | Meaning |
|------------|---------|
| `0` | Single-variation listing (legitimate) |
| `>0` | Dropdown listing — price shown is for cheapest variant, title describes top config |

## Scraper Integration

**Critical:** Scrapers must preserve the raw `itemId` in `source_id` for the validation pipeline trigger to work.

### Scraper Code Pattern

```python
# In eBay scraper (typo_sniper_pipeline.py, ebay_browse_flips_fallback.py, etc.)
raw_item_id = item.get('itemId', '')  # e.g., "v1|395390270889|123"

if raw_item_id and raw_item_id.startswith('v1|'):
    # Preserve raw format for dropdown detection trigger
    source_id = raw_item_id
else:
    # Fallback for non-Browse API sources
    source_id = f"ebay_{sku}-{numeric_item_id(item_id)}"

# Then INSERT with this source_id
cur.execute("""
    INSERT INTO marketplace_listings_staging (source_id, ...)
    VALUES (%s, ...)
""", (source_id, ...))
```

### Pipeline Trigger (PostgreSQL)

The `trigger_exclude_listing` function on `marketplace_listings` checks:

```sql
-- Inside trigger_exclude_listing()
IF NEW.source_id LIKE 'v1|%|%' THEN
    parts := string_to_array(NEW.source_id, '|');
    IF array_length(parts, 1) >= 3 AND parts[3] != '0' THEN
        -- Mark as multi-variation, drop from promotion
        NEW.is_multi_variation := true;
        NEW.deal_tier := 'DROPPED';
    END IF;
END IF;
```

## Validation Pipeline Defense-in-Depth

Even if the trigger misses it (scraper didn't preserve raw itemId), the validation pipeline catches it via `rule_dropdown_scam()`:

```python
def rule_dropdown_scam(source_id: str, title: str):
    # 1. Check source_id format (primary signal)
    if source_id and source_id.startswith('v1|'):
        parts = source_id.split('|')
        if len(parts) >= 3 and parts[2] != '0':
            return True, f"MULTI-VARIATION DROPDOWN SCAM: source_id variant={parts[2]}"
    
    # 2. Check title patterns (fallback)
    t = title.lower()
    if re.search(r'\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)', t):
        return True, "MULTI-VARIATION TITLE: multiple capacities in title (dropdown bait)"
    if re.search(r'[A-Z0-9]+(?:-[A-Z0-9]+)?\s*/\s*[A-Z0-9]+(?:-[A-Z0-9]+)?', title):
        return True, "MULTI-VARIATION TITLE: slash-separated configs (dropdown bait)"
    
    return False, ""
```

## Test Case (Proven Aug 25, 2026)

```python
# Staging insert
source_id = 'v1|12345|123'
title = '8GB 16GB 32GB DDR5 4800 5600 Desktop Memory'

# Result: REJECTED [dropdown_scam]
# "MULTI-VARIATION DROPDOWN SCAM: source_id variant=123 (price = cheapest variant, title = top config)"
```

## Files Modified

- `/home/dealsdesk/scripts/typo_sniper_pipeline.py` — preserves raw itemId
- `/home/successbrian/.hermes/profiles/dealsdesk/scripts/ebay_browse_flips_fallback.py` — preserves raw itemId
- `/home/dealsdesk/scripts/run_typo_sniper_cron.py` — preserves raw itemId
- `/home/dealsdesk/scripts/validate_and_promote_listings.py` — rule_dropdown_scam() + rule ordering

## Pitfall: Rule Ordering

`dropdown_scam` **must run before** `ram_under_16gb` because titles like "8GB 16GB 32GB DDR5" trigger the RAM rule (finds "8GB") first. Register rules in this order:

```python
VALIDATION_RULES.append(("dropdown_scam", rule_dropdown_scam))
VALIDATION_RULES.append(("io_shield", rule_io_shield))
VALIDATION_RULES.append(("eps_cable", rule_eps_cable))
VALIDATION_RULES.append(("ram_under_16gb", rule_ram_under_16gb))
```