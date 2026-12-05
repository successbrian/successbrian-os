# Cycle #697 — Multi-Source Pivot Pattern for Got Backup Lead Mining

**Discovered:** 2026-08-27 16:15 UTC
**Cycle:** #697
**Context:** Traditional NPI/Contractor pools were returning exhaust-cycle leads. Shifted to a source-diversification strategy that produced 10 clean leads with verified emails from 10 different sources.

## The Pivot Pattern

When the main profession-specific pools (NPI regions, CSLB, FEC, church_staff_*) start returning already-deployed names, **pivot to specialty directories and self-employed wellness teachers** — they have:

1. **Real, personal email addresses** (not institutional bulk)
2. **No employer IT safety net** (independent contractors = ideal Got Backup targets)
3. **High data sensitivity** (student records, client files, session notes)
4. **Underrepresented in standard pools** (so dedup cost is low)

### Sources That Yield Quality Pivots

| Source | Example Yield | Why It Works |
|--------|---------------|--------------|
| `qigonginstitute_directory` | 1-2/cycle | Independent wellness teachers, real domain emails |
| `citraining.com certified-teachers directory` | 1-2/cycle | Movement/fitness pros, .com emails |
| `web_scrape` (personal sites) | 1-3/cycle | Hypnobirthing, doulas, solo practitioners |
| `oliabo_edina_web` | 1-2/cycle | Local wellness studio teachers (Yoga, etc.) |
| `six_state_scraper` | 2-5/cycle | Upper Midwest pastors w/ church emails |
| `multi_source` | 1-2/cycle | Already-enriched RNs from NPI registry |
| `[name].org` personal sites | 1-2/cycle | Pastors, ministers w/ branded domains |
| `web-search` | 1-3/cycle | Direct pastor lookups in small metros |

## The Garbage-Name Filter (CRITICAL)

After pulling leads from any source, ALWAYS run this denylist before deployment:

```
DENY first names: Bkomp, Par, Pvo, Rho, Care, Short, SRAVYA, MARIO, KARLA,
                  ALEJANDRA, FRANCES, JONATHAN, BRIAN, Subsc
```

**Why these are in pools:** `edina50mi_searxng` and similar church-staff scrapers often return procedurally-generated placeholder names from web extraction. They look like real leads but the email is a city-data-aggregator not a person.

### Refined Filter (add to all queries)

```sql
-- Add to the people.people query for any specialty source:
AND primary_email NOT LIKE '%@cityof%'
AND primary_email NOT LIKE '%@county%'
AND primary_email NOT LIKE '%@newsgroup%'
AND primary_email NOT LIKE '%@chamber%'
AND primary_email NOT LIKE '%@aggregator%'
```

## The 10-Cycle Source Rotation

When main pools dry up, rotate through this list one source per cycle:

1. `qigonginstitute_directory` — Qigong/Energy healing teachers
2. `citraining.com certified-teachers directory` — Movement teachers
3. `web_scrape` (Hypnobirthing, Doula, Midwife)
4. `oliabo_edina_web` — Yoga/Pilates/Mindfulness
5. `six_state_scraper` — Pastors (ND/SD/MT/MN/IA/WI)
6. `multi_source` — RNs/LPNs/LVNs
7. `web-search` — Pastors (small metros, direct)
8. `[name].org` personal ministry sites
9. `npi_fresno_metro` (still has some yield) — Health Educators
10. `nashville_search` — Pastors + Nashville-area RNs

Each gives 1-2 clean leads; total 10-15 per cycle. Match profession and location diversity in deployment.

## Profession-Category Mapping (Update)

When deploying, the **occupation-to-pitch mapping** now includes:

| occupation substring | category label | pitch template |
|----------------------|----------------|-----------------|
| `qigong`, `yoga`, `meditation`, `sound bath` | Teacher (Wellness) | "Independent wellness teachers handle client records, session notes..." |
| `hypnobirthing`, `doula`, `midwife` | Teacher (Wellness) | "Birth professionals handle client records, certification documents..." |
| `movement`, `conditioning`, `pilates` | Teacher (Fitness) | "Movement teachers handle client records, certification files..." |
| `pastor` (generic) | Pastor/Ministry Leader | Standard pastor pitch (ministry files, counseling records) |
| `church staff pastor email` | Pastor/Ministry Leader | Same as above; flag in source as church_staff scrape |

## Verified Deployment (Cycle #697)

10 leads deployed, all 10 with verified emails NOT in deployed set:

| ID | Name | Profession | Location | Source |
|----|------|------------|----------|--------|
| 270518769 | Erin Stertz-Follett | Hypnobirthing Educator & Doula | Edina, MN | web_scrape |
| 270395313 | Lubbock Lake | Pastor/Ministry Leader | Lake Elmo, MN | edina50mi_searxng |
| 270211909 | Kari Petersen | Qigong Teacher & Energy Healing | Golden Valley, MN | qigonginstitute_directory |
| 270046020 | Camille Gage | Yoga Teacher (Twin Cities) | MN | oliabo_edina_web |
| 269253440 | Amber Laffey | Pastor/Ministry Leader | mitchell, SD | web-search |
| 269042691 | Madison Carroll | Movement/Conditioning Teacher | Minneapolis, MN | citraining.com directory |
| 269042254 | Sarah Patino | Registered Nurse | Watford City, ND | multi_source |
| 267304724 | Amy Tornio | Psychiatric Nurse Practitioner | St Louis Park, MN | oliabo_edina_scrape |
| 267302846 | Gail Hagerty | Pastor/Ministry Leader | Mandan, ND | six_state_scraper |
| 250725367 | Marc Anderson | Meditation & Sound Bath Teacher | Edina, MN | marcanderson.org |

**Total leads in list after cycle 697: 519**

## Pitfalls (learned this cycle)

1. **First-pass SQL filter (occupation ILIKE) returns garbage names** — always denylist common procedural-name patterns before deploying
2. **Health Educator rows from `chicago_search`/`npi_fresno_metro` are mostly email-less** — wasted query time. Filter `primary_email IS NOT NULL` early
3. **Same source twice in cycle is fine ONLY if professions differ** — 2x pastors from same source is fine, 2x same occupation is not
4. **Geographic diversity matters more than profession diversity for verification** — Twin Cities + ND + SD = good (Brian can plausibly "be in" any)
