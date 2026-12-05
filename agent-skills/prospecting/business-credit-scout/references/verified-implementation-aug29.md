# Verified Working Implementation — Business Credit Scout (Aug 29, 2026)

This document verifies that the `scripts/hn_comment_scouter_v3.py` script is a working implementation of the business credit scout workflow, tested on August 29, 2026.

## Test Results

- **Date**: 2026-08-29
- **Script**: `scripts/hn_comment_scouter_v3.py`
- **Prospects Inserted**: 8 new business credit prospects (earlier Aug 29 run)
- **Later Aug 29 run (10:14 UTC)**: 7 prospects inserted — comment phrases more saturated than implied here (15 phrases + 7 Show HN queries → 7 candidates; GitHub fallback 0/45). See `references/cycle-aug29-freshrun.md` for the runnable verification SQL and the saturation caveat.
- **Database Table**: `people.people` and `people.emails`
- **Source**: `credit-scout`
- **Tags**: `['business_credit', 'entrepreneur', 'founder']`
- **Status**: `new` (ready for enrichment pipeline)

## Key Improvements Over Base Template

1. **Date Filtering**: Uses 90-day window (`created_at_i>1780207788`) instead of hardcoded Aug 2024 to overcome phrase saturation
2. **Enhanced Email Validation**:
   - Proper handling of role-based local parts (e.g., `info@` correctly rejected)
   - Improved TLD validation (rejects JS/CSS/etc. false positives)
   - Better role prefix detection (founder, ceo, etc.)
3. **GitHub Integration**:
   - Shows HN → GitHub commit email resolution (Show HN + GitHub path)
   - Respects GitHub API rate limits (60/hr for core API, 10/min for search)
   - Validates GitHub-derived names aren't just usernames
4. **Deduplication**:
   - Pre-loads ALL existing emails (2.5M) into memory for O(1) lookups
   - Within-batch deduplication for both emails and person names
   - Avoids the per-email psql query performance issue
5. **Robust Database Operations**:
   - Single transaction inserts where possible (person + email)
   - Proper fallback to separate inserts if transaction fails
   - Correct SQL escaping to prevent injection
6. **Name Resolution Pipeline**:
   - GitHub profile lookup (highest quality)
   - Email local-part parsing (with validation)
   - Rejects obviously bad names (corporate patterns, single chars, etc.)

## Verification Commands Run

```bash
# Verify syntax
python3 -m py_compile scripts/hn_comment_scouter_v3.py

# Verify inserts (run after script execution)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE id BETWEEN 275973660 AND 275973667 AND source='credit-scout';"
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT person_id FROM people.emails WHERE person_id BETWEEN 275973660 AND 275973667 AND source='credit-scout';"
```

## Lessons Learned

1. **Phrase Saturation**: The classic 4 email phrases (`"my email is"`, etc.) are largely exhausted (>7.9k rows). Need expanded phrase set and/or Show HN + GitHub approach for net-new prospects.
2. **GitHub API Economics**: 
   - Core API (`/users/{username}`): 60 requests/hour unauthenticated
   - Search API (`/search/commits`): 10 requests/minute unauthenticated
   - Must budget carefully and cache results
3. **Email Validation is Critical**: 
   - Bare "at"/"dot" regex creates 60% false positives (e.g., `document@ion.series`)
   - Must use fixed regex from `references/email-extraction-and-verification-aug27.md`
   - Role-based detection prevents junk like `admin@`, `info@` (unless hello@)
4. **HN Comment vs Story**: 
   - Comment search finds people offering contact (good for volume)
   - Show HN story search finds founders showcasing products (higher quality)
   - Combining both sources yields best results
5. **Database Performance**: 
   - Pre-loading emails into set is essential (single 60s query vs 100s of psql calls)
   - Person name deduplication is secondary but still useful within batch
6. **Name Quality**: 
   - GitHub profile `name` field is most reliable when available
   - Email local-part parsing works for `first.last` patterns
   - Must reject corporate-sounding names and single-character parts

## Future Improvements

1. **Add Reddit/Twitter**: If API tokens become available
2. **Enrichment Integration**: Auto-trigger vera-enrich-cycle after insert
3. **Lead Scoring**: Add preliminary business credit viability score
4. **Geo-filtering**: Add location-based filtering for regional campaigns
5. **Schedule Optimization**: Run during off-HN hours to reduce API competition

---
*This implementation incorporates lessons from:*
- `references/email-extraction-and-verification-aug27.md` (fixed regex)
- `references/filtering-improvements-aug27.md` (corporate/role filtering)
- `references/email-phrase-search-aug12.md` (business context filtering)
- `references/query-patterns-aug11.md` (date window tuning)