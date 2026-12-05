# Web Discovery — PsychologyToday Directory Extraction (Aug 24, 2026)

## Working Pattern for Fresno Metro Therapist/LMFT/Counselor Leads

When NPI discovery is still productive but you also want direct-web leads:

### Step 1: Directory URL Discovery via web_search TOOL
```
query = '"PsychologyToday.com" "Fresno" "therapist" OR "counselor" OR "psychologist"'
# Or for specific cities:
query = '"PsychologyToday.com" "Clovis" OR "Visalia" OR "Madera" "therapist"'
```
**Important:** web_search TOOL has a 50-call-per-turn limit. Batch queries efficiently.

### Step 2: Extract Individual Profile URLs from Directory Pages
```bash
curl -sL --compressed -A "Mozilla/5.0" "https://www.psychologytoday.com/us/therapists/ca/fresno?page=N"
```
**Profile URL pattern:** `/us/therapists/{name-slug}-{city}-ca/{numeric-id}`
Filter OUT: `?category=`, `?page=`, `/us/therapists/ca/fresno` (listing pages)

### Step 3: Visit Individual Profile Pages
Extract name from:
1. JSON-LD `<script type="application/ld+json">` → `name` field (most reliable)
2. `<h1>` tag (fallback)
3. `<title>` tag (last resort, pattern: `Name - Title | Psychology Today`)

### Step 4: Store Leads
- **Name + phone**: status='suspect', lead_score=55, occupation="Mental Health Professional"
- **No emails found**: PsychologyToday uses contact forms, not public email addresses
- **source='nashville_search'**, pipeline='oliabo_nashville'

### Results (Aug 24, 2026)
- 273 unique profile URLs extracted from 11 directory pages (6 cities)
- 100 profiles visited (50-profile limit per cron session)
- 76 valid leads after filtering (7 invalid names/organizations removed)
- 0 emails found (all contact forms), 75 phones extracted
- All 76 inserted into people_unified.people with suspect status

### Pitfalls
- Phone numbers from directory page footers (not individual): (119) xxx-xxxx area codes are invalid
- Always validate area codes: NANP requires first digit 2-9 for area codes
- Organization names as "first_name": filter "Allay", "Connections", "Deeply", "Esperanza", "Grant"
- Image filenames picked up as emails: `@2x.png`, `@3x.png` — add to INVALID_EMAILS filter
- Names with "Inc" in them are businesses, not people — skip
