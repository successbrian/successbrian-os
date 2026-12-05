# Database Access Patterns — Aug 11, 2026

## Accessible Tables (people_unified DB)

### oliabo_edina_leads — PRIMARY SOURCE
- **79 rows**, full read access as successbrian
- Columns: id, first_name, last_name, full_name, role, organization, source_url, source_group, grade, notes, created_at
- Role distribution: 20 Personal Trainers, 17 blank, 7 Chiropractors, 2 Nutrition Consultants, 2 Yoga Instructors, mix of other wellness
- Grade distribution: A (highest quality, ~16 entries), B (bulk, ~40 entries), C (sparse contact, ~23 entries)
- **Email locations:** Some in notes field (e.g., "Email: xxx@gmail.com"), some need source_url scraping
- **IDs 1-98:** Mostly deployed in Cycles 175-189 (wellness vertical, PT vertical)
- **IDs 99-112:** Grade A, all deployed (Cycles 175-287)
- **IDs 113-123:** Mixed, some deployed (Cycle 189: #1929-1932)
- **IDs 124-143:** FRESH VEIN — 20 entries, 14 with verified emails, not yet deployed (as of #288)
  - IDs 124-137: Grade B personal trainers with emails — steady pipeline
  - IDs 138: Byron Jacobson (deployed from oliabo_leads #186 in Cycles 176/207, no email here)
  - IDs 139-140: Chiropractors (Haeg, Calderon-Santini) — Grade B/C, sparse contact
  - ID 141: Dr. Bevanda, Chiropractor — DEPLOYED #2751
  - IDs 142-143: Nicole LMT, Dr. Brennan Weber — Grade C, no email

### oliabo_leads — PERMISSION DENIED
- Table exists (listed in \dt) but SELECT returns "permission denied for table oliabo_leads"
- Owned by memory_writer user — different from the successbrian user we connect as
- Previously accessible in earlier cycles (Byron Jacobson #186 was sourced here)
- WORKAROUND: Use oliabo_edina_leads instead

### lead — EXISTS BUT EMPTY
- 0 rows — no leads in the pipeline tracking table
- Columns: full_name, phone, email, city, state, pipeline, source, source_url, status, score, notes, id, created_at, updated_at
- Pipeline field is NULL for all (0 rows); gotbackup pipeline count = 0

### Other Tables (present but unused for prospecting)
- scout: 0 rows
- campaign: 0 rows  
- intel_sources: 39 rows (competitive intel, not leads)
- ga_lien_state, georgia_lien_state: tax lien state machines

## Query Tips

### people.people table — PRIMARY SOURCE FOR NEW VERTICALS (Cycle #311+)

```bash
# Connection (Unix socket, successbrian user)
psql -h /var/run/postgresql -U successbrian -d people_unified

# Find prospects by tag — real estate, coaches, entrepreneurs
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT p.first_name, p.last_name, p.tags, p.status, p.created_date
FROM people.people p
WHERE p.status = 'new'
  AND p.tags && ARRAY['real_estate', 'entrepreneur', 'coach', 'franchise-owner', 'business-owner']
ORDER BY p.created_date DESC
LIMIT 30;
"

# Get emails for discovered prospects
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT p.first_name, p.last_name, COALESCE(e.email, 'NO EMAIL') AS email, p.tags
FROM people.people p
LEFT JOIN people.emails e ON e.person_id = p.id
WHERE p.first_name IN ('Brandon','Curt','Scott', ...)
  AND p.status = 'new'
  AND p.tags && ARRAY['real_estate', 'entrepreneur', 'coach']
ORDER BY p.last_name;
"

# Discover available tags (to find new verticals)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT DISTINCT unnest(tags) AS tag, COUNT(*) AS cnt
FROM people.people
WHERE status = 'new'
GROUP BY tag
ORDER BY cnt DESC
LIMIT 30;
"
```

### PITFALL: Column name is `created_date`, NOT `created_at`

The `people.people` table uses `created_date` (not `created_at`). Using `created_at` in queries will fail with:
```
ERROR: column p.created_at does not exist
HINT: Perhaps you meant to reference the column "p.created_date".
```
Always use `p.created_date` in all queries against `people.people`.

### Query Tips (legacy oliabo_edina_leads)

```bash
# Get role distribution
psql -d people_unified -c "SELECT role, COUNT(*) FROM oliabo_edina_leads GROUP BY role ORDER BY COUNT(*) DESC;"

# Find fresh entries with emails in notes
psql -d people_unified -c "SELECT id, full_name, role, organization, grade, notes FROM oliabo_edina_leads WHERE notes LIKE '%@%' ORDER BY id DESC;"

# Check if a name has been deployed (search leads file)
grep -n 'Name\\|DB #[0-9]' /home/successbrian/gotbackup-agent-output/leads-found.md | grep 'ID_NUMBER'
```

## Fourth Presbyterian Church — Church Center Platform

- Staff page is gated behind Church Center (Planning Center) iframe
- fourthchurch.org/contact shows "Staff Directory" link but it doesn't navigate to a scrapeable page
- Footer "Staff" link also routes through Church Center
- Church Center loads staff data dynamically via JavaScript
- **Alternatives for #289:** Web search "Fourth Presbyterian Church Chicago staff", LinkedIn company page, or Church Center API exploration
- Church reception: 312.787.4570, staff voicemail: 312.787.2729
