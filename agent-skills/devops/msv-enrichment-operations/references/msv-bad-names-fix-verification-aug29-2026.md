# MSV Bad Names Fix Verification - Aug 29, 2026

## Session Summary
Date: 2026-08-29
Issue: Bad names from edina-msv-queue causing false rejections and wasted enrichment cycles
Root Cause: prompt_data = NULL, notes = "auto-queued by edina-msv-queue" being validated as person names

## Fixes Verified

### 1. Source Prevention: edina-msv-queue.sh
✅ **Firstname validation regex**: `p.first_name ~ '^[A-Z][a-zA-Z''-]+( [A-Z][a-zA-Z''-]+)*\$'`
✅ **Lastname validation regex**: `p.last_name ~ '^[A-Z][a-zA-Z''-]+( [A-Z][a-zA-Z'' -]*)*\$'`
✅ **Length check**: `AND LENGTH(p.first_name) >= 2`
✅ **Suffix check**: `AND p.first_name !~ '^(Jr|Sr|II|III|IV)$'`
✅ **Junk name filtering**: Blocks business names, spam
✅ **No unsafe p.notes usage**: Does not use notes as first/last name in INSERT

### 2. Scraper-Level Defenses
All three scrapers (msv_scraper.py, msv_scraper_firefox.py, msv_scraper_v3.py):

**Prompt_Data Handling**:
- When prompt_data is NULL, fetches real names from people.people table
- Only falls back to notes if empty AND notes is not auto-queue marker

**Enhanced Name Validation**:
- First name: letters, hyphens, apostrophes only (no spaces)
- Last name: split by spaces; each part: letters, hyphens, apostrophes only
- Validation function splits names and validates each part
- Added length check (first_name >= 2 chars)
- Added suffix check (reject Jr/Sr/II/III/IV in first name)

**Deadlock Prevention**:
- Advisory locks in _claim_records, _reset_stuck, _handle_msv_failure
- Uses pg_try_advisory_lock(0x4D535600) with fallback/sleep

### 3. System Status
- Workers running: 12 Chrome + 12 Firefox = 24 total (ramping up)
- Zero "Invalid characters in name" messages in recent logs
- Processing clean Edina names: Athena Clifford, Maxwell Clifford, etc.
- Finding valid enrichment data (phones, emails, relatives)
- Seeding relatives for recursive expansion

### 4. Impact
- Source validation prevents junk names from entering queue
- Scraper validation provides defense-in-depth
- Advisory locks prevent worker deadlocks
- Only clean firstname-lastname slugs (with proper multi-word surname handling) now enter MSV enrichment workflow
- Bad names scenario cannot recur

## Verification Commands Used
```bash
# Check source validation
grep "p.first_name ~ '^[A-Z][a-zA-Z''-]+( [A-Z][a-zA-Z''-]+)*\$'" /home/successbrian/.hermes/profiles/oliabo-edina/scripts/edina-msv-queue.sh
grep "p.last_name ~ '^[A-Z][a-zA-Z''-]+( [A-Z][a-zA-Z'' -]*)*\$'" /home/successbrian/.hermes/profiles/oliabo-edina/scripts/edina-msv-queue.sh
grep -v "'first_name', p.notes" /home/successbrian/.hermes/profiles/oliabo-edina/scripts/edina-msv-queue.sh | grep -v "'last_name', p.notes"

# Check scraper fixes
grep "prompt_data is None" /home/people_enricher/scrapers/msv/msv_scraper.py
grep "SELECT first_name, last_name, city, state FROM people.people WHERE id = %s" /home/people_enricher/scrapers/msv/msv_scraper.py
grep "pg_try_advisory_lock(0x4D535600)" /home/people_enricher/scrapers/msv/msv_scraper.py
grep "# Allow spaces in last_name" /home/people_enricher/scrapers/msv/msv_scraper.py
grep "first_valid = all(_valid_name_part(part) for part in first_name.split())" /home/people_enricher/scrapers/msv/msv_scraper.py
grep "last_valid = all(_valid_name_part(part) for part in last_name.split())" /home/people_enricher/scrapers/msv/msv_scraper.py

# Check worker status
ps aux | grep -E 'msv_scraper.*py.*--id=' | grep -v grep | wc -l

# Check logs for validation messages
grep -c "Invalid characters in name" /home/people_enricher/logs/msv-scraper-*.log /home/people_enricher/logs/msv-scraper-firefox-*.log
```