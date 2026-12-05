# MT/ID/WY Regional Prospecting — DB Intelligence
**Date:** 2026-08-29
**Source:** Direct DB probe — people_unified, people.people

---

## The Email Problem (Critical)

In Montana (all cities sampled), `primary_email` coverage is **0.03%**:
- MT total records: 724,355
- MT records with primary_email: 248
- That's 1 email per ~2,921 records

**Implication:** Any campaign targeting MT homeowners via email from `people.people.primary_email` will be noise. Do not build email outreach flows against `primary_email` for this region.

---

## Working Outreach Channels (MT/ID/WY)

| Channel | Table/Field | Coverage | Notes |
|---------|-------------|----------|-------|
| **SMS (phone)** | `extra_data->'msv_phones'` | High | Array of raw phone strings, e.g. `["4067493177", "4066560077"]` |
| **Direct mail (address)** | `extra_data->'msv_addresses'` | High | Array of full address strings, e.g. `["25 Crestwood Dr, Billings, MT 59102"]` |
| **Email** | `people.emails` (JOIN via `person_id`) | Very low | 1,071 total MT records; 29 verified, 468 preverified, 355 pending |
| **WhatsApp** | `people.people.whatsapp` | Negligible | 1 record statewide |

**Recommended outreach mode for MT/ID/WY:** SMS (phone) + direct mail (address).

---

## people.people Schema — MT/ID/WY Context

Key columns for this region:
- `id` — integer PK
- `first_name`, `last_name` — present
- `city` — UPPERCASE convention (e.g. `'HELENA'`, `'BOZEMAN'`)
- `state` — `'MT'`, `'ID'`, `'WY'`
- `primary_email` — **AVOID** for MT; use `people.emails` JOIN for ID/WY check
- `whatsapp` — largely empty
- `source` — FEC donor data dominates: `fec_donor_2022` (235K MT), `fec_donor_2010` (341K MT). FEC donor = strong homeowner proxy.
- `extra_data` — JSONB containing `msv_phones` (array), `msv_addresses` (array), `msv_enriched_at`, `msv_relatives`
- `msv_result` — often empty for these records; enrichment data lives in `extra_data`, not in `msv_result` column

### JSONB Access Patterns
```sql
-- Phones (array of strings)
extra_data->'msv_phones'        -- returns JSON array
extra_data->>'msv_phones'       -- returns text (coerced)

-- Addresses (array of full address strings)
extra_data->'msv_addresses'     -- returns JSON array
extra_data->>'msv_addresses'    -- returns text

-- Specific phone by index
extra_data->'msv_phones'->0     -- first phone

-- Check if field exists
extra_data ? 'msv_phones'       -- boolean
```

---

## City Counts (MT — Target Zones)

| City | Total Records | Notes |
|------|--------------|-------|
| MISSOULA | 128,442 | I-90, largest market |
| BOZEMAN | 89,442 | I-90, fastest growing |
| BILLINGS | 78,924 | I-90, largest city |
| HELENA | 50,019 | I-90, state capital |
| GREAT FALLS | 31,590 | I-90 |
| BUTTE | 13,910 | I-90/I-15 junction |
| EAST HELENA | 3,755 | Suburb of Helena |

Same-pattern cities exist in ID (Idaho Falls, Pocatello, Twin Falls) and WY (Cody, Casper, Jackson) — probe with `ILIKE ANY` array filter.

---

## people.emails — MT Email Seed Data

Only viable for tiny seed campaigns or validation testing:

| Status | Count | Use |
|--------|-------|-----|
| preverified | 468 | OK for warm outreach |
| verified | 29 | Best quality |
| pending | 355 | Needs validation first |
| invalid | 87 | Do not use |
| dead_domain | 132 | Do not use |

Query pattern:
```sql
SELECT e.email, p.first_name, p.city, p.state, e.validation_status
FROM people.emails e
JOIN people.people p ON p.id = e.person_id
WHERE p.state = 'MT'
  AND e.validation_status IN ('preverified', 'verified')
ORDER BY e.validation_status DESC
LIMIT 100;
```

---

## Recommended Extraction Query Pattern (MT Zone)

```sql
SELECT
  p.id,
  p.first_name,
  p.last_name,
  p.city,
  p.state,
  (p.extra_data->'msv_phones'->>0) AS primary_phone,
  p.extra_data->'msv_addresses' AS addresses,
  p.source,
  p.created_date
FROM people.people p
WHERE p.state = 'MT'
  AND p.city IN ('HELENA','BOZEMAN','MISSOULA','GREAT FALLS','BILLINGS','BUTTE')
  AND p.extra_data ? 'msv_phones'          -- must have phones
  AND p.extra_data ? 'msv_addresses'        -- must have addresses
  AND p.source LIKE 'fec_donor%'            -- homeowner proxy
  AND p.created_date > '2020-01-01'         -- recent enough
LIMIT 1000;
```

For **ID/WY**, run same query with `state IN ('ID','WY')` and appropriate city lists.

---

## Key Insight: FEC Donor = Homeowner Proxy

98% of MT records sourced from `fec_donor_*` — these are federal campaign donors, which strongly correlates with:
- Age 35+ (FEC donation eligibility)
- Homeowner (homeowners donate at higher rates)
- Registered voter in most states
- Stable address

For rural MT/ID/WY targeting where no other homeowner proxy exists, FEC donor source is a valid proxy marker.

---

## Navien Partnership Context

This DB intelligence was gathered while preparing extraction queries for a Navien manufacturer partnership sales play in MT/ID/WY. The outreach model requires:
1. SMS campaign (phones in `extra_data->'msv_phones'`)
2. Direct mail campaign (addresses in `extra_data->'msv_addresses'`)
3. Email only for the 468 preverified + 29 verified seed records

The `primary_email` column is NOT the primary outreach channel for this region.

---

## Plumber Acquisition — SaaS Vertical (Aug 2026)

MT/ID/WY has massive service gaps in emergency plumbing. Use these plumber targeting patterns:

**Target:** 1-to-3 truck independent operators only — PE-backed shops in Bozeman/Missoula will not bite.

**Outreach channels:**
- Google Maps scraping for "plumber Helena MT" → extract phone/business name
- Local chamber of commerce directories
- Word-of-mouth via existing contractor networks

**Pitch frame:** "Digital mechanic from Minnesota" — builds automated dispatch networks for rural contractors. Never say "marketing" or "leads." Say "dispatch system" and "automated answering."

**The 4-point plumber rebuttal (when they resist customer-supplied equipment):**
1. Zero Supply House Friction — no 65-mile drive at 7PM Saturday for a tank
2. Premium emergency labor rate — they're already staged, charge more
3. Warranty liability shield — plumber only warrants solder joints, not the tank
4. Right-size contractor — 1-3 truck ops only

**Plumber buy-in metric:** $150/dispatch + plumber labor margin + NorthWestern Energy HPWH SPIF ($500/check)

**See also:** `collab/rural-freeze-prep/RURAL-STAGING-STRATEGY.md` — full plumber pitch script, SaaS verticals (septic dispatch, generator maintenance, propane SMS routing), and affiliate ecosystem (Amazon leak detectors, Surfshark VPN, Lifewise coffee, Oliabo/Neumi wellness).
