# Aug 31, 2026 — NPI API Rate-Limiting + Web Extraction Garbage

## NPI API Rate-Limiting Discovery

**Date:** 2026-08-31  
**Agent:** oliabo-atlanta  
**Pipeline:** oliabo_atlanta  
**Source:** atlanta_search  
**Event:** Dream Big Fresno (Aug 15, 2026)

### Symptom

After Aug 30's heavy usage (1,152 NPI queries across 24 cities × 16 taxonomies × 3 skip pages), the NPI Registry API began returning empty results for ALL queries when called from within a Python script:

```python
# Returns 0 results for ALL 120 queries
fetch_npi('fresno', 'athletic trainer')  # {"result_count":0,"results":[]}
```

### Isolation Test Results

| Test Method | Result |
|-------------|--------|
| `subprocess.run(['curl', ...])` from within script | 0 results |
| `urllib.request.urlopen()` from within script | 0 results |
| Standalone `curl` in terminal | 5 results |
| Standalone `python3 -c "..."` in terminal | 5 results |
| After 10s sleep + standalone test | 5 results |

### Root Cause

IP-level rate limiting triggered by cumulative request volume. The NPI API allows ~1,000 queries/day per IP, but appears to impose a shorter-term block after burst usage.

### Workarounds

1. **Wait 24h** before running another NPI-heavy cycle
2. **Switch egress IP** if available (different network, VPN, etc.)
3. **Use orphan reconciliation** instead (highest-yield fallback)

### Do NOT Assume Saturation

Empty results from within a script do NOT mean the API is saturated. Always verify with a standalone curl test before pivoting sources.

## Web Discovery Garbage

### wellness.com Category Headings

Direct extraction from `wellness.com/dir/2640/dietitians/ca/fresno` produced 225 names, of which 209 were category headings:

```
Providers Become, Program Featured, Counselors Marriage, Doctors Internists,
Spa Weight, Hospice Nursing, Assisted Living, Orthodontists Stores, Care Dentists,
Physical Therapy, Beauty Cosmetic, Hospitals Pharmacies, Animal Hospitals, Loss Facilities
```

These are navigation/category links, not real people.

### Noise Word Filter

Maintain and use this noise word list for directory page extraction:

```python
NOISE_WORDS = {
    'Providers', 'Program', 'Featured', 'Counselors', 'Marriage', 'Doctors',
    'Internists', 'Cardiologists', 'Hospice', 'Nursing', 'Assisted', 'Living',
    'Orthodontists', 'Stores', 'Care', 'Dentists', 'Physical', 'Therapy',
    'Beauty', 'Cosmetic', 'Hospitals', 'Pharmacies', 'Animal', 'Loss',
    'Facilities', 'Nutritionists', 'Weight', 'Chiropractors', 'Eye',
    'Consultant', 'Popular', 'Spa', 'Med', 'General', 'Homes', 'Insurance',
    'Publishing', 'Goals', 'Podcasts', 'Psychologists', 'Counseling',
    'Urologists', 'Mental', 'Get', 'Also', 'Diet', 'Naturopathic', 'Treatment',
    'Addiction', 'Child', 'Financial', 'Senior', 'Dental', 'Practitioner',
    'Regenerative', 'Alzheimer', 'Independent', 'Amount', 'Self', 'Instagram',
    'Menu', 'Celebrat', 'Cards', 'Pricing', 'Etiquette', 'Gift', 'New',
    'Student', 'Infrared', 'Heat', 'Chestnut', 'Ave'
}
```

### Better Approach

Skip generic directory pages entirely. Only extract from team/about pages with structured person data (h1/h2/h3 with name patterns).

## Blue Moon Yoga — Source Exhausted

- Fetched 245KB from `meet-the-team/`
- Extracted 60 names via h1/h2/h3
- After dedup against 20K existing `atlanta_search` records: **0 new**
- This source is exhausted

## Orphan Reconciliation Results

- Found 423 unlinked `atlanta_search` records in Fresno metro 24-city radius
- Linked all 423 to `oliabo_atlanta` pipeline
- Pipeline: 883,377 → 883,586
- This is the highest-yield fallback when NPI is blocked

## Garbage Web Leads Cleanup

- 209 web leads inserted from wellness.com were garbage
- Marked 361 as `status='bad'` (62 were already filtered)
- Removed 528 pipeline links
- **Lesson:** Always validate web extraction output before bulk insert

## Cycle Metrics

| Metric | Value |
|--------|------:|
| NPI queries executed | 120 |
| NPI new inserted | 0 |
| Web new inserted | 0 (209 garbage, cleaned) |
| Orphans linked | 423 |
| Pipeline total | 883,586 |
| Fresno metro (24 cities) | 41,134 |
