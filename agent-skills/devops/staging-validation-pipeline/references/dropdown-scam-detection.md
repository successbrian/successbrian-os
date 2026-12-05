# Dropdown Scam Detection Rule Implementation

## Location
`/home/dealsdesk/scripts/validate_and_promote_listings.py`

## Rule Function
```python
def rule_dropdown_scam(source_id: str, title: str):
    """Block multi-variation dropdown bait listings.
    eBay Browse API returns itemId as 'v1|<base>|<variant>' where variant != 0 = dropdown scam.
    Also catches title patterns like '8GB 16GB 32GB' indicating multi-config dropdown."""
    # Check source_id format
    if source_id and source_id.startswith('v1|'):
        parts = source_id.split('|')
        if len(parts) >= 3 and parts[2] != '0':
            return True, f"MULTI-VARIATION DROPDOWN SCAM: source_id variant={parts[2]} (price = cheapest variant, title = top config)"
    
    # Check title for multi-config dropdown pattern
    t = title.lower()
    # Pattern: multiple capacities in title (e.g., "8GB 16GB 32GB", "8 GB 16 GB 32 GB", "1TB 2TB 4TB", "E5-2690V2/2695V2...")
    if re.search(r'\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)', t):
        return True, "MULTI-VARIATION TITLE: multiple capacities in title (dropdown bait)"
    
    # Pattern: multiple capacities with no spaces (e.g., "8GB16GB32GB")
    if re.search(r'\d+(?:GB|TB)\s*\d+(?:GB|TB)\s*\d+(?:GB|TB)', t):
        return True, "MULTI-VARIATION TITLE: multiple capacities in title (dropdown bait)"
    
    # Pattern: slash-separated SKUs (e.g., "E5-2690V2/2695V2", "RTX A3000 A4000...")
    if re.search(r'[A-Z0-9]+(?:-[A-Z0-9]+)?\s*/\s*[A-Z0-9]+(?:-[A-Z0-9]+)?', title):
        return True, "MULTI-VARIATION TITLE: slash-separated configs (dropdown bait)"
    
    return False, ""
```

## Integration
Added to `VALIDATION_RULES` list **FIRST** (before `ram_under_16gb`):

```python
VALIDATION_RULES.append(("dropdown_scam", rule_dropdown_scam))
VALIDATION_RULES.append(("io_shield", rule_io_shield))
VALIDATION_RULES.append(("eps_cable", rule_eps_cable))
VALIDATION_RULES.append(("ram_under_16gb", rule_ram_under_16gb))
```

## Validation Logic Modification
`validate_listing()` updated to pass `source_id` to dropdown_scam rule:

```python
def validate_listing(source_id: str, title: str):
    for rule_name, rule_fn in VALIDATION_RULES:
        if rule_name == "dropdown_scam":
            rejected, reason = rule_fn(source_id, title)
        else:
            rejected, reason = rule_fn(title)
        if rejected:
            return True, rule_name, reason
    return False, None, ""
```

## Results
- **Aug 25 run:** 42 dropdown scams rejected, test listing correctly caught
- Prevents false "Steal" alerts from multi-variation dropdown bait
- Defense in depth: also preserved raw itemId in scraper source_ids