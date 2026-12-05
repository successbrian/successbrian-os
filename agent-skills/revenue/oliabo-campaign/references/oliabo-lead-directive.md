# Oliabo Lead Directive: Geographic Name Discovery & Enrichment Pipeline

## From: Brian (via Altair)
## Date: July 26, 2026
## Status: Active Directive

---

## Executive Summary

Chamber scout, obituary scraper, and all name-discovery processes need to operate as a **geographic hopping system**. They discover names in metro areas, hit 45-65% coverage, then move to the next prime target area. The shared enrichment fabric at `/home/people_enricher/` handles all enrichment once names are discovered.

---

## 1. CURRENT STATE

### Active Discovery Processes
| Process | Status | Notes |
|---------|--------|-------|
| chamber-scout | Removed (script missing) | Needs rebuild |
| edina_chamber_scrape.py | Running | Edina, MN only |
| obituary_scraper_zero.py | Running | Obituary-based discovery |
| people_scout.py | Running | General people discovery |
| people-discovery-swarm | Running | Obituaries, news, directories |
| mass_discovery.py | Running | Broad discovery |

### Current Target Area
- **Dallas & Fort Worth, TX** — 150-mile radius
- Identified as prime target by Oliabo Lead
- Immediate goal: 45-65% metro population coverage

---

## 2. THE HOPPING SYSTEM — HOW IT WORKS

### Phase 1: Scout a Metro Area
1. Deploy scouts to a metro area (e.g., Dallas-Fort Worth, 150-mile radius)
2. Scouts run continuously, discovering names from:
   - Chamber of commerce member lists
   - Obituary databases
   - Public records
   - Business directories
   - News articles
   - Social media
3. Names are discovered and inserted into the shared queue

### Phase 2: Measure Coverage
1. Track discovered names vs. estimated metro population
2. Target: **45-65% coverage** before moving on
3. Coverage is measured by unique names discovered per metro area
4. Once 45-65% is reached, the scout team moves to the next area

### Phase 3: Move to Next Area
1. Select next prime target metro area
2. Deploy scouts to new area
3. Repeat Phase 1-2
4. The system hops continuously — never staying in one area too long

### Phase 4: Enrichment (Handled by /home/people_enricher/)
1. Discovered names enter the shared enrichment queue
2. `/home/people_enricher/` workers handle enrichment:
   - MSV lookups
   - Holehe email checks
   - Maigret social profiles
   - Vera email enrichment
   - SearXNG deep research
3. Enriched records are tagged with `pipeline` and `geo` metadata
4. Business pipelines (Oliabo, Got Backup, Neumi) consume enriched data via API

---

## 3. WHAT OLIABO LEAD MUST BUILD/DO

### 3.1 Rebuild Chamber Scout
- The old `chamber-scout.service` was removed (script missing)
- Rebuild as a shared, business-agnostic scraper
- Should work for ANY metro area, not just Edina
- Place at `/home/people_enricher/scrapers/chamber/`
- Should accept a `metro_area` and `radius` parameter
- Should write discovered names to the shared queue

### 3.2 Configure Dallas-Fort Worth as Active Target
- Set current target metro: Dallas-Fort Worth, TX
- Set radius: 150 miles
- Set coverage target: 45-65%
- Deploy scouts to DFW area immediately

### 3.3 Build Coverage Tracking
- Track discovered names per metro area
- Calculate coverage percentage vs. estimated metro population
- Alert when 45-65% threshold is reached
- Trigger automatic move to next area

### 3.4 Define Prime Target Areas
- Build a list of prime target metro areas (priority order)
- DFW is #1 right now
- Next areas should be selected based on:
  - Population size
  - Business density
  - Data availability (chamber, obituaries, public records)
  - Geographic diversity (hop around the country)

### 3.5 Integrate with Shared Enrichment
- Discovered names flow into `/home/people_enricher/` automatically
- No manual handoff needed
- Enrichment workers pick up names from the shared queue
- Results are tagged with `pipeline` and `geo` metadata

### 3.6 Automation Requirements
- The entire hopping cycle must be automated:
  - Scout → Measure → Move → Enrich → Repeat
- No Brian intervention needed between hops
- Brian only gets alerts when:
  - A hop is complete (45-65% reached)
  - A new area is being scouted
  - Enrichment results are ready for review
  - A service goes down for > 4 hours

---

## 4. ARCHITECTURE CONSTRAINTS

### Shared Enrichment (/home/people_enricher/)
- Business-agnostic core — scrapers know nothing about Oliabo, Got Backup, or Neumi
- All enrichment goes through the shared fabric
- Health API on port 8082 for monitoring
- Watchdog restarts dead workers within 60s
- Telegram alerts if enrichment stops > 4 hours

### Discovery Processes
- Can be Oliabo-specific in implementation but must feed into shared queue
- Must support geographic targeting (metro area + radius)
- Must track coverage percentage per area
- Must support automated hopping between areas

### Database
- Discovered names go to `public.msv_queue` or equivalent shared queue
- Enriched results go to `people_unified` database
- Coverage tracking goes to a new `metro_coverage` table (to be created)

---

## 5. ACCEPTANCE CRITERIA

1. **DFW Scouting Active**: Scouts are discovering names in Dallas-Fort Worth 150-mile radius
2. **Coverage Tracking Working**: Coverage percentage is calculated and monitored
3. **Hop Trigger Works**: When 45-65% is reached, system automatically moves to next area
4. **Enrichment Pipeline Connected**: Discovered names flow through `/home/people_enricher/` automatically
5. **Automation Complete**: No manual intervention needed between hops
6. **Alerting Working**: Brian gets Telegram alerts for hop completions and service failures
7. **Chamber Scout Rebuilt**: New shared chamber scraper works for any metro area

---

## 6. IMMEDIATE NEXT STEPS

1. **This week**: Rebuild chamber scout as shared scraper, deploy to DFW
2. **Next week**: Build coverage tracking, start DFW scouting
3. **Week 3**: Configure hop automation, define next prime target areas
4. **Week 4**: Full automation test — scout DFW, hit 45-65%, hop to next area

---

## 7. KEY NUMBERS

| Parameter | Value |
|-----------|-------|
| Current target | Dallas-Fort Worth, TX |
| Radius | 150 miles |
| Coverage target | 45-65% |
| Hop trigger | 45-65% reached |
| Enrichment | `/home/people_enricher/` (Altair managed) |
| Health API | Port 8082 |
| Watchdog | 60s restart, 4h Telegram alert |

---

*This directive replaces all previous chamber scout and discovery configurations. The hopping system is the primary mode of operation going forward.*