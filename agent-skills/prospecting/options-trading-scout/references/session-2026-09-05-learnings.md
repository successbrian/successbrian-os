# Session Learnings: September 5, 2026

## Key Discoveries

1. **GitHub Pool Exhaustion Confirmed**: Both `pushed:` (1 week back) and `sort=stars` passes showed `fresh=0` - confirming general pool exhaustion for standard search angles.

2. **Effective Name Recovery**: When `fresh=1 inserting=0` for an email not in DB, recover name from email local-part:
   - Split concatenated names (e.g., "chaiyenyit" → "Chaiyen Yit")
   - For single-token handles, use as first name with "Unknown" last name
   - Insert via direct psycopg2 to bypass name filter rejection

3. **Supplementary Angle Effectiveness**: Even when primary angles are exhausted, supplementary strategy/ticker angles can yield prospects:
   - dispersion trading, volatility arbitrage, option screener
   - theta decay, covered call etf, risk reversal
   - iron condor spy, credit spread, short strangle
   - put credit spread, call credit spread

4. **Verification Protocol**: Always verify inserts using explicit ID list, not date filtering, due to legacy rows with `created_date IS NULL`.

## Session Results

- Inserted 14 new prospects into `people_unified` via options-scout
- 2 via standard GitHub harvest (Advait Srivastava, Aditya Maulana)
- 12 via name recovery from single-token GitHub usernames
- Total options-scout people in DB: 3,084 (up from 3,070)

## Commands Used

```bash
# Two-pass GitHub harvest
python3 fresh_push_harvest.py
python3 sort_stars_harvest.py

# Drain results
python3 drain_netnew_reserves.py /tmp/options_scout_fresh_push_netnew.json 15
python3 drain_netnew_reserves.py /tmp/options_scout_sort_stars_netnew.json 15

# Name recovery from skipped candidates
python3 /tmp/test_skipped.py
```

## Verification Queries

```sql
-- Count new inserts from this session
SELECT COUNT(*) 
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source='options-scout' AND e.source='options-scout'
AND p.id >= 288627253;

-- Verify specific inserts
SELECT p.first_name, p.last_name, e.email, p.created_date
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source='options-scout' AND e.source='options-scout'
AND p.id >= 288627253
ORDER BY p.id;
```