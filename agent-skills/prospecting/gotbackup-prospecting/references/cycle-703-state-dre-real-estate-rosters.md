# Cycle #703 — State Real Estate Licensing Rosters (DRE/DORA/RED)

**Date**: 2026-08-27
**Pivot**: First Got Backup cycle using state-level real estate licensing rosters.

## Why Real Estate

Real estate agents/brokers are **independent contractors (1099)** with no employer IT safety net. They handle:

- Client contracts and listing agreements
- Transaction files, escrow paperwork, broker-of-record docs
- Confidential buyer/seller information
- Marketing materials and MLS data

One device loss = lost deals, compliance violations, license risk. **Broker tier** (responsible broker) carries additional broker-of-record liability.

## Untapped Sources Discovered (Cycle #703)

| Source | Count | State | License Types |
|--------|-------|-------|---------------|
| `unified_agents\|ca_dre_roster` | 592 | CA | Salesperson (442), Broker (121), Officer (29) |
| `unified_agents\|co_dora_roster` | 533 | CO | Responsible Broker, Independent, Associate |
| `unified_agents\|AZ ADRE Individual Licensee` | 167 | AZ | Individual Licensee |
| `unified_agents\|nv_red_roster` | 131 | NV | Real Estate Division roster |
| `fastexpert_realtor` | 155 | TN/IL | Mixed brokers |
| `npi_fresno_metro_dreambig` | 275 | CA | Fresno metro agents |

**Total untapped**: ~1,800+ fresh RE prospects across 5 states.

## Key Query Pattern — License Type via JSONB

The state DRE rosters have **empty `occupation` field**. License type lives in `extra_data->>'license_type'`:

```sql
SELECT 
  extra_data->>'license_type' as license_type,
  COUNT(*) 
FROM people.people
WHERE source = 'unified_agents|ca_dre_roster'
  AND COALESCE(deceased, false) = false
  AND primary_email IS NOT NULL
GROUP BY extra_data->>'license_type'
ORDER BY 2 DESC;
```

Result for CA DRE: Salesperson (442), Broker (121), Officer (29). Use this to write targeted fit text — broker tier gets broker-specific fit language (compliance, broker-of-record liability).

## Multi-State DEDUP Pattern

When running 5+ sources in a single cycle, the existing `load_existing_data()` regex parser can miss names from old file sections. Use in-line `unnest(ARRAY[...])` to build the dedup set:

```sql
WITH file_names AS (
  SELECT name FROM unnest(ARRAY[
    'ALINA MALONE','APRIL EDWARDS',  -- all 50 names from leads-found.md
    ...
  ]) AS name
)
SELECT ...
WHERE upper(first_name || ' ' || last_name) NOT IN (
  SELECT upper(name) FROM file_names
);
```

Combine with `row_number() OVER (PARTITION BY source ORDER BY id DESC) AS rn` + `WHERE rn <= 2` for `MAX_PER_SOURCE = 2` diversity across multiple sources in one query.

## Cycle #703 Output (12 leads, 5 states)

| # | Name | Source | Location | License Tier |
|---|------|--------|----------|--------------|
| 1 | ALEX BLAKE | fastexpert_realtor | FRANKLIN, TN | Realtor |
| 2 | JERRY LAQUIERE | fastexpert_realtor | ANTIOCH, TN | Realtor |
| 3 | YOSCELINDA ROOZE | AZ ADRE | MESA, AZ | Individual |
| 4 | WAYNE THOMPSON | AZ ADRE | SURPRISE, AZ | Individual |
| 5 | ZIHAO ZHANG | CA DRE | CHINO, CA | Salesperson |
| 6 | ZHE XU | CA DRE | CHINO HILLS, CA | Salesperson |
| 7 | ZACHARY THORNTON | CO DORA | BRUSH, CO | Employing Broker |
| 8 | ZACHARY BROWN | CO DORA | ARVADA, CO | Independent Broker |
| 9 | ZHOU ZHANG | NV RED | LAS VEGAS, NV | Agent |
| 10 | YVONNE THOMPSON | NV RED | LAS VEGAS, NV | Agent |
| 11 | JEFFREY SANDERS | fresno DRE | FRESNO, CA | Agent |
| 12 | JAMES LASEK | fresno DRE | FRESNO, CA | Agent |

## Pitfalls

- **`npi_fresno_metro_dreambig` has NULL `primary_email` for many rows**. Filter strictly: `AND primary_email IS NOT NULL`. Cycle #703 found 2 with email; without filter, you'd get blank-email leads that pollute the file.
- **Fastexpert has duplicate people across states** (same name+city appearing in multiple scrapes). Dedup by name OR use `row_number() OVER (PARTITION BY upper(first_name||' '||last_name) ORDER BY id DESC) = 1` to pick freshest record.
- **CO DORA and AZ ADRE have uppercase names** ("YOSCELINDA ROOZE"); CA DRE has mixed case. Normalize with `UPPER()` in dedup and in the lead row NAME field.
- **File lock** (`/tmp/gotbackup-leads.lock`): all collectors must use `fcntl.flock` to prevent concurrent overwrites.

## Rotation Strategy for Future Cycles

Real estate rosters yield ~12 leads/cycle for 8-12 cycles before depletion. To sustain:

1. **Cycle N**: Run 6 state DRE sources (CA, CO, AZ, NV, fastexpert, fresno) — ~12 fresh
2. **Cycle N+1**: Switch to other verticals (NPI social workers, occupational therapists, psychologists — see npi_nashville family)
3. **Cycle N+2**: Back to DRE rosters with deeper pagination (rows already deployed won't re-appear due to dedup)

Combined with existing npi_nashville_Nurse_Practitioner (6,000), npi_nashville_Physical_Therapist (6,000), npi_nashville_Social_Worker (6,000), npi_nashville_Occupational_Therapist (475), npi_nashville_Psychologist (429) — easily 200+ cycles of fresh leads without re-touching already-deployed names.
