# eBay Hardware Sourcing — Filtering & Search Patterns

## Hard Requirement: NO "Parts" Listings
User explicitly: **"we do NOT want 'parts' listings"**

## Filter Function (battle-tested Sep 2026)

```python
def filter_clean_hardware(results, category="motherboard"):
    """
    Filter eBay results to actual hardware, excluding:
    - Accessories (shields, cables, brackets, BIOS chips, manuals)
    - "For parts or not working" listings
    - Non-hardware items (RAM kits, CPU-only listings when searching boards)
    """
    filtered = []
    for r in results:
        title_lower = r['title'].lower()
        cond = r.get('condition', '').lower()
        
        # Universal accessory keywords
        accessory_keywords = [
            'shield', 'i/o shield', 'io shield', 'backplate', 'bracket',
            'bios chip', 'cable', 'connector', 'foam', 'manual',
            'memory', 'ram', 'ddr', 'dimm', 'rdimm', 'lrdimm', 'udimm',
            'kit with', '+', 'cpu only', 'processor only', 'no motherboard',
            'heatsink', 'fan', 'cooler', 'thermal', 'paste', 'pad'
        ]
        
        if any(bad in title_lower for bad in accessory_keywords):
            continue
        
        # Parts listings
        if 'parts' in title_lower or 'for parts' in title_lower:
            continue
        if cond in ['for parts or not working']:
            continue
        
        # Category-specific must-have keywords
        if category == "motherboard":
            if not any(kw in title_lower for kw in [
                'motherboard', 'mainboard', 'server board', 'system board',
                'mobo'  # colloquial but common
            ]):
                continue
        elif category == "cpu":
            if not any(kw in title_lower for kw in [
                'processor', 'cpu', 'xeon', 'epyc', 'ryzen', 'core i'
            ]):
                continue
        elif category == "ram":
            if not any(kw in title_lower for kw in [
                'memory', 'ram', 'ddr', 'rdimm', 'udimm', 'lrdimm', 'dimm'
            ]):
                continue
        
        filtered.append(r)
    return filtered
```

## Search Strategies

### Motherboards
```python
# Standard form factor dual-socket
searches = [
    'Supermicro X10DRi',
    'Supermicro X10DRI', 
    'Supermicro X10DRG',
    'Supermicro X10DRL',
    'ASRock Rack EP2C602',
    'ASRock Rack EP2C612',
    'Tyan S7072',
    'Tyan S7076',
    'Intel S2600CW',
    'Intel S2600WT',
    'Supermicro X11DDW',
    'Supermicro X11DP',
]
```

### CPUs (E5 v3/v4)
```python
cpu_searches = [
    'Xeon E5-2680 v4',
    'Xeon E5-2690 v4',
    'Xeon E5-2696 v4', 
    'Xeon E5-2699 v4',
    'E5-2680 v4',
    'E5-2690 v4',
]
```

### DDR4 RDIMM
```python
ram_searches = [
    '16GB DDR4-2400 RDIMM',
    '32GB DDR4-2400 RDIMM',
    '64GB DDR4-2400 LRDIMM',
    'DDR4 ECC RDIMM 16GB',
    'DDR4 ECC RDIMM 32GB',
]
```

## Rate Limit Handling (eBay Browse API)

- **~100 calls per burst** before 429
- **Fix:** Spread across 4 runs/day (4:30am, 10:30am, 2:30pm, 10:30pm CDT)
- **Delay:** 0.5-2s random between item fetches
- **Never** check 300+ listings in single burst

## Source ID Formats (Critical for Re-check)

| Source | Format | Parser |
|--------|--------|--------|
| `eBay` / `ebay_typo_sniper` | `v1|{itemId}|{variation}` | Split on `\|`, take `[1]` if `[0]=='v1'` |
| `ebay` (lowercase) | Plain `itemId` | Use whole string |
| `manual_*` | `manual_{label}_{timestamp}` | **Exclude** — never API-verifiable |

## Pitfalls Learned

1. **`source_id` has multiple formats** — parse defensively
2. **HTTP 404 = ended listing** — treat as signal, not error
3. **Token expiry = 401/403** — not 404; verify token health first
4. **Accessories dominate raw results** — filter aggressively
5. **"Parts" listings pollute discount>=50 slice** — exclude at query or post-filter

## Related Skills
- `dealsdesk-listing-monitor` — monitoring pipeline
- `staging-validation-pipeline` — staging→validation→promotion
- `infrastructure-planning` — parent umbrella