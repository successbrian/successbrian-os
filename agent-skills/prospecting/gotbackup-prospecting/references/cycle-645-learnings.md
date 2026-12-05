# Cycle #645 Learnings — DB Query Reality at 209M Rows

**Supersedes parts of cycle-644-learnings.md** with hard data from this cycle on what
query patterns actually return in the time budget.

## Test Results (people.people = 209,253,789 rows, successbrian user)

All queries used `SET statement_timeout = 30000;` and `LIMIT 5-8`.

| Query | Result | Time |
|-------|--------|------|
| `occupation ILIKE '%nurse%'` + LIMIT 8 | 6 rows | 2.3s ✅ |
| `occupation ILIKE '%pastor%' OR '%minister%' OR '%priest%'` + LIMIT 8 | 8 rows | 1.8s ✅ |
| `occupation ILIKE '%teacher%' OR '%educator%'` + LIMIT 8 | 8 rows | 2.1s ✅ |
| `occupation ILIKE '%yoga%' OR '%fitness%' OR '%wellness%'` + LIMIT 10 | 10 rows | 2.4s ✅ |
| `occupation ILIKE '%self-emp%' OR '%consultant%'` + LIMIT 5 | 5 rows | 0.9s ✅ |
| `occupation ILIKE '%church%' AND ('%staff%' OR '%director%')` + LIMIT 8 | 8 rows | 3.0s ✅ |
| `occupation ILIKE '%realtor%'` + LIMIT 5 | **TIMEOUT @ 20s** | ❌ |
| `occupation ILIKE '%realtor%' OR '%broker%'` + LIMIT 5 | **TIMEOUT @ 30s** | ❌ |
| `occupation ILIKE '%realtor%' OR '%broker%' OR '%real estate%' OR '%realty%'` + LIMIT 10 | **TIMEOUT** | ❌ |
| `occupation ILIKE '%entrepreneur%' OR '%consultant%'` + LIMIT 10 | **TIMEOUT @ 20s** | ❌ |

## Hard Rules (Replacing The General Guidance In cycle-644)

1. **One ILIKE term + LIMIT 5-8 = safe** for nurse/pastor/teacher/yoga/self-emp/consultant.
2. **Two-term OR chains on realtor/broker/real_estate = ALWAYS TIMEOUT.** Stop trying.
3. **The realtor vertical is exhausted via ILIKE on people.people.** Source realtor
   leads from `cslb_contractors` (~2,850 fresh, per gotbackup-prospecting SKILL.md
   description) or other tables. Do NOT spend more cycles timing out on this.
4. **`ORDER BY id DESC` is cheap (PK index).** Use it instead of `ORDER BY lead_score DESC`
   when you only need fresh leads. The score sort is more expensive.
5. **`SET statement_timeout = 30000`** (30s) is the upper bound. Don't try 60s+ for
   these queries — the planner is the problem, not the data size.
6. **tags && ARRAY[...]** with GIN index (mentioned in cycle-644) is the documented
   fast path but this cycle did not verify it. Test it in a future cycle before
   relying on it.

## Email-Less Leads Are Real — Deploy Them Anyway

3/10 cycle #645 leads had empty `primary_email` (Sarah Gil, Katherine Chamberlain,
Ma Carla Santos, Tawne Fishback from NPI registry).

**Decision:** Deploy to leads-found.md anyway. The name+city+occupation is
the prospecting asset; email will be enriched in a later pass. Outreach queue
should filter them out until email is filled in.

## Mitchell, SD Vertical Density Confirmed

Five pastors in one city (Mitchell, SD) came from two churches:
- **Downtown First UMC** — 3 leads (Short Larson, Amber Laffey, Keith Nelson)
- **Northridge Mitchell** — 1 lead (Benjamin Payne)
- **1 from multi_source** (Craig Strain, gmail.com)

When a city surfaces 2+ church staff from the same employer, this is a signal to
note the city in the cycle summary. Mitchell, SD is now flagged as a pastor-rich
geographic pocket.

## Cycle #645 Stack
- 4 NICU/Critical Care nurses (Madera/Clovis CA) — NPI registry
- 5 pastors (Mitchell SD) — church staff sweep
- 1 fitness business owner (Bellevue NE) — first fitness vertical lead
- 290 straight cycles, 4,685 total leads
- File: 212 lines, 23,609 bytes
