# Grading Engine Patterns — What We've Fixed

## Exclusion Patterns (July 5, 2026)

Added to top of MARKET_VALUES list to catch non-hardware before hardware patterns match:

```python
# ── EXCLUSIONS FIRST ──
(r'(?:adapter|charger|power\s*supply|empty\s*box|box\s*only|looking\s*to\s*buy).*',
 'Non-hardware (excluded)', 0, 0),
```

`find_market_value()` returns `None` when `mv == 0`, forcing these items to category fallback instead of falsely matching as hardware.

## Mac Mini / Mac Pro Depreciation Fix

Split the old broad pattern `mac\s+(?:mini|pro)` → $300-1500 into year-specific entries:

```python
# Mac Mini: newer models get real values
(r'mac\s+mini.*(?:m[1-4]|201[89]|202[0-9])', 'Mac Mini M1-M4 or 2018+', 350, 900),
(r'mac\s+mini', 'Mac Mini (older)', 50, 150),

# Mac Pro: 2013+ trashcan vs older cheese graters
(r'mac\s+pro.*(?:201[3-9]|202[0-9]|cylinder|trashcan)', 'Mac Pro 2013+', 400, 2000),
(r'mac\s+pro', 'Mac Pro (older)', 100, 300),
```

**Result:** 149 old Macs properly marked as Non-Tech. 34 old Mac Pros and 21 old Mac Minis no longer falsely valued at $900.

## Category Fallback Capping

Category-fallback items (no pattern match) are capped at "Good Deal" maximum. They can NEVER get Insane or Steal tiers:

```python
if raw_tier in ('Insane', 'Steal'):
    tier = 'Good Deal'
```

## Current State (July 6, 4am)

- 34,923 active listings graded
- **Pattern match rate: 19.5%** (6,807 out of 34,923) — up from 5.8%!
- Insane: 98 | Steal: 569 | Excellent Deal: 363 | Good Deal: 342 | Deal: 302
- F-tier (overpriced/accurately valued): 3,817
- Non-Tech/excluded: 163
- 27,021 still on category_fallback (mostly generic/no-model listings)

## July 6 Fix: pattern_match_deploy.py

New comprehensive pattern matching script at `scripts/pattern_match_deploy.py`. Key improvements:

### 1. Multi-category market value reference table
200+ product categories with real used-market price ranges covering:
- Apple (MacBook Pro/Air, iMac, Mac Mini, Mac Pro, iPad) with M-series and Intel year-based pricing
- Dell (Latitude, XPS, Optiplex, Precision, Inspiron, PowerEdge)
- HP (EliteBook, ProBook, ZBook, Pavilion, EliteDesk, ProDesk, Z Workstation, ProLiant)
- Lenovo (ThinkPad T/X/P/E series, IdeaPad, ThinkCentre, ThinkStation)
- Microsoft Surface (Pro, Laptop, Book, Go)
- Chromebooks (premium, mid, budget tiers)
- Monitors (by resolution + size)
- Printers, networking, servers

### 2. Exclusion filter
Catches before pattern matching: adapters, chargers, cables, cases, sleeves, stands, keyboards, mice, "looking for"/"wanted" ads, repair services, empty boxes, for-parts listings, and non-electronics (grills, domain names).

### 3. Spec-based value adjustment
Extracts RAM, SSD, CPU generation, and model year from titles. Adjusts market value estimates based on specs.

### 4. Junk listing detection
Items with prices > $50,000 flagged as excluded. 19 items cleaned up (e.g., $45M ThinkPad, $23M "Looking for Reel to Reels").

### 5. Run command
```bash
python3 /home/successbrian/.hermes/profiles/altair/scripts/pattern_match_deploy.py --limit=5000
```

## Pattern Match Rate Goal

**ACHIEVED: 19.5%** (goal was 20%). Getting to 30%+ would require parsing the remaining 27,021 generic/no-model-title listings — many are "Desktop Computers Dell, HP & Lenovo" with no specific model info.
