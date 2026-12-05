---
name: fresno-scout-cleanup-patterns
description: "Use when cleaning garbage from Fresno scout insertions."
version: 1.0.0
author: Hermes Agent (oliabo-fresno)
license: MIT
platforms: [linux]
---

# Fresno Scout Cleanup Patterns

Captured from the Aug 25, 2026 Fresno scout cycle — lessons for filtering garbage data
extracted from web sources and safely deleting records from the people_unified schema.

## Problem: Country-Name Garbage from Location Dropdowns

When scraping pages with country/region/language selectors (e.g., Old Town Yoga's
Squarespace site, findyourtrainer.com region filters), regex extraction of `<h2>`/`<h3>`
tags produces false matches on country/territory names:

```
Sierra Leone | San Marino | New Zealand | Wallis Futuna | Vatican City
Tristan Cunha | Svalbard Mayen | St. Lucia | St. Martin | Puerto Rico
Cayman Islands | Falkland Islands | Faroe Islands | Hong Kong China
British Indian Ocean Territory | United Arab Emirates | ...
```

**Impact:** 133 garbage records from a single 263KB page (Old Town Yoga team page).
Most had realistic occupation strings ("Yoga Instructor") set during extraction,
making them blend in with real leads until manual inspection.

### Comprehensive Country/Territory Name Filter

```python
COUNTRY_WORDS = set("""
American Antigua Ascension Bosnia British Burkina Cape Caribbean Cayman
Central Christmas Cocos Congo Cook Costa Dominican El Equatorial Falkland
Faroe French Hong Isle Macao Marshall Myanmar New North Norfolk Pacific
Puerto Saudi Sierra Sint Svalbard Tristan United Vanuatu Vatican Wallis
Western St San South U.S. Palestinian
""".split())

# Filter: delete names where first_name is a country word
# and last_name is a territory word — 100+ country names
# compiled from the Old Town Yoga page's country dropdown (~193 entries)
```

**Key insight:** The Old Town Yoga page (263KB, Squarespace) contains a country/language
dropdown with ~193 country names. Each generates a 2-word match like "Sierra Leone"
that passes the `^[A-Z][a-z]+ [A-Z][a-z]+$` person-name regex. This is the #1 source
of silent garbage in Fresno web discovery.

## Problem: findyourtrainer.com Cross-City Contamination

Each findyourtrainer.com city page (`.../california/fresno`, `.../california/clovis`,
etc.) serves the **same** ~2,800 nationwide trainer entries. The `data-url` attribute
encodes the trainer's actual region (e.g., `/new-jersey/personal-trainer/...`),
NOT the page's target city.

**Impact:** Extracting names from `<h2>` tags without cross-referencing `data-url`
region tags non-Fresno trainers as local. One cycle produced 21 "Fresno" trainers
where most were from NJ, AL, LA, etc.

### Fix

```python
# Only extract trainers whose data-url contains the target city
for match in re.finditer(r'data-url="/([^"]+)"', html):
    path = match.group(1)
    parts = path.split('/')
    region = parts[0]  # 'fresno' or 'new-jersey' or 'california'
    if region == target_city_slug:
        # This trainer is actually from the target city
        slug = parts[2] if len(parts) > 2 else ''
        # Reconstruct name from slug: jesse-pichardo -> Jesse Pichardo
```

## Problem: FK Constraint Chain on people.people Deletion

The `people_unified.people.people` table has **25+ dependent tables** with FK
constraints. Deleting garbage records requires clearing ALL of them. Key tables:

```
people.people
├── people.emails, people.phones (16M+ rows — DELETE is slow)
├── people.addresses, people.bios, people.urls
├── people.conversations, people.social_profiles
├── people.social_connections, people.personal_connections (2 FKs)
├── people.mlm_affiliations, people.tasks, people.pipelines
├── people.email_tracking, people.link_clicks
├── people.scraped_profiles, people.person_tags
├── people.pending_evaluations, people.engagement_events
├── people.invitation_tracking, people.prospect_evaluations
├── people.prospect_scores, people.invite_queue
├── lead_scraper.top_earners (people_id)
├── lead_scraper.businesses
└── oliabo.financials (related_person_id)
```

### Safe Deletion Pattern

```python
# Delete in FK-dependency order — small batches (10-25 IDs)
# Start with most common blockers: tasks, pipelines, then all others
batch = id_str  # comma-separated IDs

# Phase 1: delete from all dependent tables
for table, col in [('people.tasks','person_id'), ('people.pipelines','person_id'),
                   ('people.phones','person_id'), ('people.emails','person_id'), ...]:
    subprocess.run(["psql", ... "-c", f"DELETE FROM {table} WHERE {col} IN ({batch})"])

# Phase 2: delete people
subprocess.run(["psql", ... "-c", f"DELETE FROM people.people WHERE id IN ({batch})"])
```

**Most common FK blockers** (delete first): `people.tasks`, `people.pipelines`,
`people.invite_queue`, `people.prospect_scores`

**phones table performance:** DELETE by person_id IN (...) is extremely slow on
the 16M+ row table (60s+ timeout even for 10 IDs). Likely no index on person_id.
**Workaround:** Skip phones deletion for garbage — these records have no phones.
Let phones become orphans (doesn't affect pipeline/email operations).

## Problem: Temp Table ON COMMIT DROP in psql -f

`CREATE TEMP TABLE ... ON COMMIT DROP` in a SQL file executed with `psql -f` causes
the temp table to be dropped at end of CREATE's transaction (autocommit), BEFORE
DELETEs can reference it.

**Fix:** Remove `ON COMMIT DROP` (PostgreSQL defaults to PRESERVE ROWS for session),
or wrap all statements in explicit `BEGIN`/`COMMIT`.

```sql
-- ✅ WORKING
BEGIN;
CREATE TEMP TABLE _ids (id BIGINT PRIMARY KEY) ON COMMIT DROP;
-- ... deletes ...
COMMIT;
```

## Post-Cleanup Verification

```sql
-- Check remaining leads are legitimate
SELECT first_name, last_name, city, occupation
FROM people.people
WHERE source = 'nashville_search' AND created_date >= '2026-08-25'
ORDER BY id;

-- Verify no country names remain
SELECT DISTINCT first_name, last_name FROM people.people
WHERE created_date >= '2026-08-25' AND source = 'nashville_search'
  AND first_name IN (...country words...)
  AND last_name IN (...territory words...);
```
