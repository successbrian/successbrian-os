# Cycle #655 — atlanta_search is a Healthgrades provider directory

Discovered 2026-08-27 (Heartbeat #655, 131 total leads, 301 straight cycles).

## Key finding
`atlanta_search` (31,832 rows in `people.people`) is **not** a low-volume real-estate
source as previously noted. It is a large Healthgrades medical/wellness provider
directory. Occupation distribution (top ~30 by count):

- physician 2180, psychologist 1832, pharmacist 1630, physical therapist 1192,
  behavior technician 1109, nurse practitioner 1053, dietitian 1016, social worker 1012,
  chiropractor 983, physician assistant 947, dentist 879, optometrist 815,
  marriage & family therapist 651, occupational therapist 255, massage therapist 209,
  acupuncturist 182, personal trainer 90, yoga instructor 55, church_staff 57, midwife 59.

## Rich fresh lead families (cycle #655 deployed chiropractors from here)
- Chiropractors, psychologists, counselors/therapists, social workers, dietitians,
  massage therapists, acupuncturists, dentists, optometrists, personal trainers,
  yoga instructors — all independent/solo practitioners = ideal Got Backup targets.

## Data-quality gotchas (IMPORTANT for dedup)
NPI/Healthgrades rows carry title/degree junk that will defeat name dedup:
- `first_name` may be `"Dr."`
- `last_name` may be `"Kenneth Smith Jr DC"` (suffixes: Jr/Sr/II/III, DC/DDS/DMD/
  PhD/MD/DO/LPC/LPCC/LCSW/LMt/etc.)
- Consequence: the SAME real person appears twice ("Jeffrey Stoltenberg" id
  269251037 AND "Dr. Jeffrey Stoltenberg DC" id 269251019).

**Fix:** normalize before dedup — strip leading `Dr.|Mr.|Mrs.|Ms.|Rev.` from the full
name, strip degree/license suffixes, collapse whitespace, lowercase for the key.

```python
TITLE_RE = re.compile(r'^(dr|mr|mrs|ms|rev|prof)\.?\s+', re.I)
SUFFIX_RE = re.compile(r'\b(jr|sr|ii|iii|iv|dc|dds|dmd|phd|md|do|od|psyd|lpc|lpcc|lmft|lcsw|msw|rn|np|fnp|dnp|...)\b', re.I)
def norm(name):
    name = TITLE_RE.sub('', name)
    name = SUFFIX_RE.sub(' ', name)
    return re.sub(r'\s+', ' ', name).strip().lower()
```

## Query template (exact source=, id DESC for freshest, then filter in Python)
```sql
SELECT id, first_name, last_name, occupation, city, state
FROM people.people
WHERE source = 'atlanta_search'
  AND (occupation ILIKE '%chiropractor%' OR occupation ILIKE '%psychologist%'
       OR occupation ILIKE '%therapist%' OR occupation ILIKE '%dietitian%'
       OR occupation ILIKE '%massage%' OR occupation ILIKE '%acupuncturist%'
       OR occupation ILIKE '%personal trainer%' OR occupation ILIKE '%yoga%'
       OR occupation ILIKE '%dentist%' OR occupation ILIKE '%optometrist%')
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND first_name != last_name
  AND city IS NOT NULL AND state IS NOT NULL
ORDER BY id DESC LIMIT 30;
```

Deployed lead IDs this cycle (all verified against live DB): 269251037, 269251036,
269251033, 269251030 (chiropractors, Clovis CA) + npi_fresno_metro nurses
232711982/981/980/979 (Hanford CA) + npi_chicago nurses 231337199/198 (Lake Forest IL).
