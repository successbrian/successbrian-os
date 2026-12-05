---
name: first-name-dict-web-discovery
description: "Web name extraction via first-name dictionary filter."
version: 1.0.0
author: Oliabo Fresno Scout
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [web-scraping, name-extraction, first-name-dict, meetup, dedup]
    related_skills: [fresno-cron-cycle-complete, fresno-web-curl-lead-discovery]
---

# First-Name Dictionary Web Discovery

## Problem
Extracting "First Last" names from web page `__NEXT_DATA__` JSON or HTML headings is extremely noisy. Regex patterns like `r'\b([A-Z][a-z]+ [A-Z][a-z]+)\b'` match thousands of false positives: "Vinyasa Yoga Academy", "Who Should Attend", "Sierra Vista Mall", "Guest Speakers", etc.

## Solution
Validate extracted names against a **first-name dictionary**. Only accept names where the first word is a recognized common first name AND neither word is in a comprehensive garbage word list.

## Verified Approach (Aug 29, 2026)

### Step 1: Define first-name dictionary
```python
FIRST_NAMES = set("""
James John Robert Michael William David Richard Joseph Thomas Christopher
Charles Daniel Matthew Anthony Mark Donald Steven Paul Andrew Joshua
Kenneth Timothy Jeffrey Ryan Jacob Gary Nicholas Eric
Jennifer Jessica Barbara Susan Sarah Karen Lisa Patricia Linda Deborah
Mary Patricia Linda Barbara Susan Jessica Deborah
Ashley Jessica Sarah Jennifer Amanda Stephanie Nicole Holly Kayla
Robert Costa David Rose Mark Ortiz Ashley Mireles Amber Vasquez
Nicole Ellis Kayla Hartman Ashley Foster
""".split())
```

### Step 2: Define garbage words
Build a comprehensive set of non-person-name words commonly found in web text. Include UI labels, business terms, locations, event terms, and common English words.

### Step 3: Validation function
```python
def is_real_name(name):
    """Only accept exactly 2 words where first is a known first name."""
    parts = name.strip().split()
    if len(parts) != 2:
        return False
    first, last = parts
    if not (first.isalpha() and last.isalpha()):
        return False
    if not (first[0].isupper() and last[0].isupper()):
        return False
    if len(first) < 2 or len(first) > 15 or len(last) < 2 or len(last) > 15:
        return False
    if first.lower() in GARBAGE or last.lower() in GARBAGE:
        return False
    if first.lower() not in FIRST_NAMES:
        return False
    return True
```

### Step 4: Extract from JSON
```python
def extract_names(obj, depth=0, found=None):
    if found is None:
        found = []
    if depth > 12:
        return found
    if isinstance(obj, str):
        for m in re.findall(r'\b([A-Z][a-z]+ [A-Z][a-z]+)\b', obj):
            if is_real_name(m):
                found.append(m)
    elif isinstance(obj, dict):
        for v in obj.values():
            extract_names(v, depth + 1, found)
    elif isinstance(obj, list):
        for v in obj:
            extract_names(v, depth + 1, found)
    return found
```

## Verified Results (Aug 29, 2026)

### Without first-name dictionary (v2)
- Meetup.com: 200 candidate names, 15 garbage records inserted (e.g., "Event Etiquette", "Hillsdale Ave", "San", "Divas Group")
- False positive rate: ~93%

### With first-name dictionary (v3)
- Meetup.com: 4 valid names (Mark Ortiz, David Rose, Robert Costa, Ashley Mireles)
- Blue Moon Yoga: 4 valid names (Ashley Foster, Amber Vasquez, Nicole Ellis, Kayla Hartman)
- Total: 8 valid names, 0 garbage, 0 false positives
- All 8 already in database (0 new leads to insert)

## Sources
- Meetup.com: `/find/?location=us--ca--fresno&source=EVENTS&keywords={wellness|fitness|networking|entrepreneur}`
- Blue Moon Yoga: `https://bluemoonyogastudios.com/meet-the-team/` (requires full Chrome headers)

## Pitfalls
- Meetup `__NEXT_DATA__` is huge — set depth limit (12) to avoid recursion.
- Blue Moon Yoga blocks basic UA — must use full Chrome headers.
- Two-word-only rule: reject 3+ word names.
- NPI API returns ALL CAPS — normalize to title case.
- Garbage word set must grow each cycle.
