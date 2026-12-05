# Cycle #696 — `fec_donor_2022` Donor Occupation Vein (Realtors, Contractors, Biz Owners)

## What Worked
- **9 of 10 leads** for cycle #696 came from `people.people` where `source = 'fec_donor_2022'` and `occupation` contains target-profession keywords.
- High yield professions in this source: `REALTOR` (huge — 20+/query in a single ID range), `CONTRACTOR`, `OWNER`, `PASTOR`, `TEACHER`, `SMALL BUSINESS`.
- The source has tens of millions of records (table is 240K+ in people_unified) so it is far from exhausted when ID-range-scoped.
- This is the **highest-leverage source the agent has underutilized** — most prior cycles went to NPI, CSLB, church_staff_*, fec_donor (no year), nashville_search, atlanta_search. `fec_donor_2022` is the new top generalist vein.

## Query Pattern That Doesn't Time Out
The people_unified `people.people` table is 100M+ rows. Any broad `ILIKE '%X%' AND state IN (...)` over the full table **times out at 30s**. The fix: **ID-range scope**.

```sql
-- REALTORS — between 215000000 and 216200000 yields 20-30 fresh per state filter
SELECT id, first_name, last_name, occupation, city, state, source
FROM people.people
WHERE source = 'fec_donor_2022'
  AND occupation ILIKE '%realtor%'
  AND state IN ('CA','TX','FL','GA','NC','AZ','NV','CO')
  AND id BETWEEN 216000000 AND 216200000
LIMIT 25;
-- ~3-5s runtime

-- CONTRACTORS in CA
SELECT id, first_name, last_name, occupation, city, state, source
FROM people.people
WHERE source = 'fec_donor_2022'
  AND occupation ILIKE '%contractor%'
  AND state = 'CA'
  AND id BETWEEN 110000000 AND 145000000
LIMIT 25;

-- OWNERS (excluding home owner / homeowner)
SELECT id, first_name, last_name, occupation, city, state, source
FROM people.people
WHERE source = 'fec_donor_2022'
  AND (occupation ILIKE '%owner%' AND occupation NOT ILIKE '%home owner%' AND occupation NOT ILIKE '%homeowner%')
  AND state IN ('CA','TX','FL','GA','NC','AZ')
  AND id BETWEEN 200000000 AND 201000000
LIMIT 25;
```

**ID ranges that yielded cycle-696 candidates:**
- Realtors: 215000000–216200000 (TX/CA/FL/GA/NC/CO/NV/AZ)
- Contractors: 110000000–145000000 (CA)
- Owners: 200000000–201000000 (FL/CA/TX/AZ/GA/NC)
- Pastors: 211000000–220000000 (CA/TX/FL/GA) — query was 0 results in some ranges, retry with broader ID window
- Teachers: 220000000–224000000 (TX) — yields 10-15 in 5s

## Filter Out FEC Org-Name Noise
The `occupation` field in FEC records often contains **the donor's EMPLOYER, not their profession**. Junk to filter:
- `* RETIREMENT SYSTEM` (e.g., `TEACHER RETIREMENT SYSTEM`, `GA TEACHERS RETIREMENT SYSTEM`) — these are orgs, not teachers
- `* CENTER` (e.g., `NEW TEACHER CENTER`) — these are orgs
- `* ASSOCIATION` (e.g., `FLORIDA REALTORS`, `ORLANDO REGIONAL REALTOR ASSN`) — these are trade orgs, the person works for them or pays dues
- `* INC`, `* LLC`, `* PC`, `* PA` — suffix in occupation is a company

**When the occupation IS the company**, the person is still a valid Got Backup lead if they're a small business owner / contractor / sole proprietor. Just adjust the "category" label to reflect what they actually do (e.g., `Realtor` not `REALTOR ASSN MEMBER`).

## Dedup Gotchas
- **Same person appears multiple times in FEC** (donation events, not unique people). JAMES F DUZICK / JAMES DUZICK both appear at `BHHS TROTH REALTORS`. SHAWN SALGE at id 86527603 and 89577894 are the same person. Dedup by **normalized name** (uppercase, collapse whitespace) NOT by ID.
- **Names with company suffix in the name field**: `LANELLE MCKAY` and `LANELLE L. TREVARTHEN` may or may not be the same person — when in doubt, treat as fresh.
- When the deployed-names set is large (500+), always run a normalize-uppercase dedup, not exact match.

## What's In the Source But Lower Priority
- `* SELF EMPLOYED*` — but the FEC records usually have a more specific occupation. Skip in this source; better to use fec_donor (no year) for self-employed hunters.
- `* NOT EMPLOYED` — drop.
- `* HOMEMAKER` / `* RETIRED` — drop, not a profession.

## Geographic Coverage
- `fec_donor_2022` has excellent CA, TX, FL, GA, NC, AZ, CO, NV, IL, NY coverage.
- **MN is overrepresented in the deployed file** because earlier cycles leaned on fec_donor (no year) which is Minnesota-heavy. `fec_donor_2022` provides geographic DIVERSITY the deployed file needs.
- ID range 195000000–220000000 covers most high-quality 2022-cycle records.

## Lead Type Labeling (cycle #696 convention)
When the occupation is a company name that IMPLIES the person's profession, use:
- `Realtor` (not `REALTORS INC` or `HARRY NORMAN, REALTORS`)
- `Licensed Contractor` (not `INDEPENDENT CONTRACTOR`)
- `Small Business Owner (Beauty Salon)` (not `BEAUTY SALON OWNER`)
- `Small Business Owner (Communications)` (not `WORDSMITH COMMUNICATIONS`)
- `Small Business Owner (Salon)` (not `SELF/SALON OWNER`)

This makes the leads file more searchable and the "why Got Backup fits" pitch more on-target.

## What Didn't Work This Cycle
- **Broad `state IN (...)` without ID range** → 30s timeout, kill query.
- **Pastors query for `id BETWEEN 211000000 AND 220000000`** → 0 results (the ID ranges for pastors in fec_donor_2022 are non-contiguous). Use 195000000–211000000 for the next pastor pass.
- **Generic `occupation ILIKE '%realtor%' LIMIT 10`** → 30s timeout. Always ID-scope.

## Recommended Cycle Sequence
1. Realtors (CA, TX, FL, GA, NC) — 3-4 leads
2. Small business owners (CA, TX, FL, AZ, GA) — 2-3 leads
3. Contractors (CA) — 1-2 leads
4. Nurses (Nashville_search, ID 236267000–236267500) — 1 lead
5. (Optional) Teachers (TX, FL, NC, GA) — 1-2 leads, but **filter out RETIREMENT SYSTEM** before adding

Total cycle: ~30-50s of query time + dedup + append.
