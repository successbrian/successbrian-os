# Web Discovery Sources — Post-NPI Saturation (Aug 28, 2026)

## Summary

When NPI Registry API is fully saturated (0 new leads), these web sources still yield results in cron mode:

| Source | Status | Candidates | Inserted | Key Technique |
|--------|--------|------------|----------|---------------|
| Meetup.com | ✅ Working | 73 | ~15 | `__NEXT_DATA__` JSON script tag extraction |
| Blue Moon Yoga & Wellness | ✅ Working | 41 | ~25 | WordPress `data-bg` filename + h3/h4 text |
| Wellness.com | ❌ Empty | 0 | 0 | No Person JSON-LD on Fresno pages |
| findyourtrainer.com | ✅ Working (prior) | — | — | JSON-LD Person (site-wide) |
| HealthProfs.com | ✅ Working (prior) | — | — | React hydration JSON blob |

## Meetup.com — Detailed Method

**URL Pattern**: `https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords={wellness|fitness|networking|entrepreneur}`

**Required Headers** (full Chrome UA):
```bash
-H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
-H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
-H 'Accept-Language: en-US,en;q=0.5'
```

**Extraction**:
1. Find `<script id="__NEXT_DATA__" type="application/json">...</script>`
2. Parse JSON, recursively walk for `name`, `firstName`, `lastName`, `displayName` fields
3. Filter for real person names: `First Last` pattern, both capitalized, alphabetic
4. Exclude non-person entities: meetup, group, event, calendar, home, explore, sign in, get started

**Yield**: ~73 raw candidates → ~15 valid person names after filtering (80% noise)

## Blue Moon Yoga & Wellness — Detailed Method

**URL**: `https://www.bluemoonyogastudios.com/meet-the-team/`

**Required Headers** (same full Chrome UA as above)

**Extraction Patterns**:
1. **data-bg filename**: `data-bg=".../instructor-jane-doe.jpg"` → "Jane Doe"
2. **h3/h4 text**: `<h3>Jane Doe</h3>` → "Jane Doe" (filter out section headers like "Our Team", "Meet the Instructors")

**Yield**: 41 raw candidates → ~25 valid after dedup/filtering

## Wellness.com — No Yield

Tested: `/find/chiropractor/ca/{fresno|clovis|visalia}`
- Pages return LocalBusiness JSON-LD, not Person
- No practitioner names extractable

## Filtering Code Pattern

```python
def is_real_person_name(name: str) -> bool:
    parts = name.strip().split()
    if len(parts) < 2:
        return False
    if not all(p[0].isupper() and p.isalpha() for p in parts[:2]):
        return False
    bad_words = ['meetup', 'group', 'event', 'calendar', 'home', 'explore', 
                 'sign in', 'get started', 'our team', 'meet the', 'instructor',
                 'welcome', 'about', 'contact', 'schedule', 'class']
    if any(bad in name.lower() for bad in bad_words):
        return False
    return True
```

## Results This Cycle (Aug 28, 2026)

| Source | Raw Candidates | After Filter | Unique | Inserted (post-DB dedup) |
|--------|----------------|--------------|--------|--------------------------|
| Meetup (4 keywords) | 73 | ~15 | 15 | ~15 |
| Blue Moon Yoga | 41 | ~25 | 25 | ~25 |
| Wellness.com | 0 | 0 | 0 | 0 |
| **Total** | **114** | **~40** | **40** | **44** |

Note: 44 inserted > 40 unique due to city casing duplicates (Fresno/FRESNO/fresno all separate in pipeline).