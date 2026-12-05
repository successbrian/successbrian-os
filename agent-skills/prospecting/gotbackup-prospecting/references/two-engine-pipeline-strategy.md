# Two-Engine Pipeline Strategy

Discovered and validated across Cycles #78–#94 (Jul–Aug 2026).

## Engine 1: NPI API — Licensed Healthcare Depth

**When to use:** Sustained depth runs on Chicago-area licensed professionals.

**Strengths:**
- NPI-verified phone numbers (gold-standard contact data)
- Dense single-market coverage (400+ Chicago leads across 16 professions)
- API-based discovery with structured taxonomy codes
- Consistent 5-lead/cycle output per taxonomy

**Weaknesses:**
- Geographic concentration risk (all Chicago)
- API rate limits per taxonomy
- Taxonomy page exhaustion (A-name pages run dry after 30-46 leads)

**Query pattern:**
```
state=IL&enumeration_type=NPI-1&taxonomy_description=Marriage+and+Family+Therapist
```
Key discovery: OMIT `city=Chicago` filter — the city parameter on the NPI API is permanently deprecated for narrow taxonomies. Broad `state=IL` returns Chicago-area results that narrow queries miss.

**Pivot signal:** When a taxonomy's A-name page is fully deployed (40+ leads) AND B-name frontier returns only non-Chicago results → pivot to Engine 2.

## Engine 2: people_unified DB — Geographic & Professional Breadth

**When to use:** Diversification cycles every 12-16 NPI cycles, or when opening new states.

**Strengths:**
- 5,962+ fresh prospects across all target professions
- Multi-state coverage (MN, GA, TN, IL, WI, IA, CA, national)
- Email-first filtering yields immediately contactable leads
- Chiropractors: 1,196 fresh — massive untapped runway

**Weaknesses:**
- Most records lack `primary_email` (MSV enrichment bottleneck)
- `occupation` column quality varies (not structured like NPI taxonomy)
- No phone numbers in most records
- Business owner pool is tiny (2 with emails)

**Email-first query pattern (Cycle #94 validated):**
```sql
SELECT p.id, p.first_name, p.last_name, p.occupation,
       COALESCE(p.city, '') || ', ' || COALESCE(p.state, '') as location,
       p.primary_email
FROM people.people p
WHERE p.status = 'new'
  AND p.occupation IS NOT NULL
  AND p.primary_email IS NOT NULL
  AND p.occupation ILIKE ANY(ARRAY['%chiro%', '%pastor%', '%teacher%', '%nurse%', '%owner%', '%founder%'])
ORDER BY p.created_date DESC NULLS LAST;
```

## ⚠️ Column Name: `occupation` NOT `profession`

The `people.people` table uses **`occupation`**. `p.profession` will fail with:
```
ERROR: column p.profession does not exist
```
Use `p.occupation` for profession-based filtering and `p.tags` for tags-based filtering.

## Pivot Cadence (proven pattern)

- **NPI run:** 12-16 consecutive cycles for sustained licensed-professional depth
- **Diversification cycle:** Insert 1-2 people_unified cycles after every 12-16 NPI cycles
- **Recovery pattern:** When NPI narrow queries return empty, broad `state=IL` (no city) finds fresh

## Cycle #94 — The Pivot That Worked

After 16 consecutive NPI Chicago cycles (#78–#93: 160 leads), Cycle #94 pivoted to people_unified. Results:
- 10 leads deployed across 4 professions
- 3 NEW states opened: IA (Cedar Rapids, Iowa City), WI (Madison, Waukesha)
- Atlanta church vertical reopened (Senior Pastor + 2 staff)
- ALL 10 had verified emails — zero enrichment gap
- Pipeline assessment: 5,962 fresh remaining in people_unified

## Geographic Markets Open (as of Cycle #94)

| State | Cities | Primary Pipeline | Status |
|-------|--------|-----------------|--------|
| MN | Edina, Chaska, Minneapolis | Original market | MATURE |
| GA | Atlanta, Dunwoody, Marietta, Alpharetta | Church + MLM crossover | ACTIVE |
| TN | Antioch, La Vergne, Franklin, Cookeville, Gallatin, Mount Juliet | Nashville metro | ACTIVE |
| IL | Chicago, Northbrook, Skokie, Olympia Fields, etc. | NPI healthcare depth | MATURE |
| WI | Madison, Waukesha | Wellness + chiropractic | NEW (Cycle #94) |
| IA | Cedar Rapids, Iowa City | Chiropractic corridor | NEW (Cycle #94) |
| CA | Fresno | Single NP lead | DORMANT |
