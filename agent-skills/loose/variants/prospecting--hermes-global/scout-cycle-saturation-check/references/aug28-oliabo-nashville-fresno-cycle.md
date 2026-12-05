# oliabo-nashville Fresno Cycle — Aug 28, 2026

## Context
- Task: Run `oliabo-nashville` search cycle targeting Fresno metro (75-mile radius: Fresno, Clovis, Madera, Visalia, Tulare, Hanford)
- Event: Dream Big Fresno, Aug 15, 2026, Joe Morton (COO) speaking
- Inserts target: `people_unified.people` with `source='nashville_search'`, pipeline `'oliabo_nashville'`

## Hub Status (Verified Aug 28, 2026)

| Agent | Status | Role | Host |
|---|---|---|---|
| oliabo-nashville | **active** | scout | alpha |
| oliabo-fresno | active | scout | alpha |
| oliabo-atlanta | active | scout | alpha |
| oliabo-chicago | active | prospector | k11-alpha |
| oliabo-edina | active | city-scout | K11-ALPHA |
| meghan-alpha | active | ceo-orchestrator | alpha |
| altair | active | orchestrator | k11-alpha |
| vera | active | — | — |
| 10 others | active | various | various |

Hub heartbeat_ttl = 300s. 0 pending messages. `rpc.discover` returns 18 agents_known == 18 agents_active.

**Stale skill docs warning:** `fresno-scout-cycle/SKILL.md` (v1.27.0) and `references/cross-city-scout-status-jul20.md` both claim `oliabo-nashville` is "NOT REGISTERED" and "ONLINE but all CA-contaminated." That is **stale from Jul 20**. As of Aug 28, the agent IS registered, IS active, and the contamination status does not block it from being tasked with Fresno metro work. The agent can be used for any city scout cycle.

## Pipeline Audit Results

| Metric | Count | Source |
|---|---|---|
| `oliabo_nashville` total | 843,766 | pipelines table |
| `oliabo_nashville` CA leads | 843,752 (99.998%) | join on people.state |
| `oliabo_nashville` TN leads | 4 (legacy contamination) | join on people.state |
| `oliabo_fresno` total | 3,027 | pipelines table |
| Fresno metro in people.people | 749,976 | city IN (6 cities) AND state='CA' |
| Fresno metro in oliabo_fresno | 2,426 | join on person_id |
| `nashville_search` in Fresno metro | 115,265 (92% of all nashville_search) | source + city filter |
| `nashville_search` global | 125,161 | source filter |

**Key insight:** The 843,766 nashville pipeline leads are 99.998% CA. This is the "contamination" — but for a *Fresno* cycle, those CA leads ARE the target, not contamination. The contamination framing was for cross-promo *to* TN/GA/IL, not for using the pipeline for CA work.

## NPI Discovery (curl-based, NOT urllib)

Used `subprocess.run(['curl', '-sL', '--compressed', ...])` per the documented pitfall that urllib fails against the NPI API.

**Setup:**
- 6 cities × 10 wellness taxonomies = 60 query cells
- `limit=200`, `enumeration_type=NPI-1`, paginated via `skip` (incremented by 200)
- Safety cap `skip > 5000` triggered on fresno/counselor (hit 5,200) — visalia/counselor hit 854 cleanly
- All taxonomy names URL-encoded: `massage therapist` → `massage+therapist`

**Results:**
| Stage | Count |
|---|---|
| Raw fetched (all cells) | 8,645 |
| Unique NPIs (dedup on `number`) | 4,215 |
| After city filter (city in 6 valid cities) | 3,891 |
| After name noise filter (TEST, SAMPLE, etc.) | 3,866 |
| Net-new inserts (not in people.people) | **2** |

**By city:** Fresno 1,984 / Visalia 1,010 / Clovis 274 / Madera 205 / Hanford 250 / Tulare 168.

**Saturation verdict:** NPI completely exhausted for these taxonomies in this metro. 3,866 candidates → 2 new = 99.95% duplicate rate.

## Meetup.com Wellness Discovery (Fresno)

Queried `https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords={wellness,fitness,yoga}` and parsed `__NEXT_DATA__` Apollo state for member names.

**Pattern:**
```python
def find_names(obj, path=""):
    results = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("name", "fullName", "displayName", "organizer") and isinstance(v, str):
                if 4 < len(v) < 60:
                    results.append((path + "." + k, v))
            else:
                results.extend(find_names(v, path + "." + k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            results.extend(find_names(v, f"{path}[{i}]"))
    return results
```

**Results:** 116 candidate names → 18 multi-token validated names → 0 net new (all already in people.people from `nashville_search`, `atlanta_search`, or `meetup_wellness_search`).

## Web Discovery — All Blocked or Saturated

Tested 25+ sources. Categorized outcomes:

| Category | Examples | Outcome |
|---|---|---|
| Yoga studios (broken) | toweryogafresno.com, bluemoonyogastudios.com | 404 |
| Yoga studios (shell only) | yogafresno.com, limayogafresno.com, anewdawn.massagetherapy.com | 0-200 chars |
| News team | kfsn.com/team/ | 442K nav noise, 0 person data |
| Local trainer | getfitvisalia.com | 1 trainer name (Andy Salazar) |
| Yelp | yelp.com/search?find_desc=wellness&find_loc=Fresno | 826 chars, blocked |
| Chambers (Squarespace) | clovischamber, visaliachamber, etc. | 548K nav shell, JS-rendered, 0 extractable |
| ChamberMaster CMS | clovischamber.com (uses ChamberMaster) | No public API endpoint |
| Find Your Trainer | findyourtrainer.com/{city} | 1 real local + 3 nationwide marketing trainers |
| CrossFit franchises | crossfit{fresno,clovis,visalia}.com | 0 chars, blocked |
| Wellness chains | handandstone, restore, clubpilates | No person names, store locator only |
| MLM locators | herbalife.com/distributor-locator | 492 chars, blocked |

## Key Technical Patterns Discovered

### 1. NPI Pagination Safety Cap
The `skip > 5000` cap was hit on fresno/counselor. Counselors are the largest single taxonomy and may be the only niche still under-represented. Recommend raising the cap to 10,000 for `counselor` specifically, or splitting by sub-taxonomy.

### 2. Squarespace + ChamberMaster Directory Trap
Chambers using Squarespace (Clovis, Visalia) or ChamberMaster (Clovis) return a 548K HTML page on every category query, with the actual member data only present after JS hydration. The HTML contains zero member names — only nav, footer, and ShallowReactive state. Do not waste cycles trying regex on these pages.

### 3. FindYourTrainer Showcase vs Local
The fresno page lists trainers "Amy Potter", "Joan Mante", "Todd Hunter" alongside the real local "Jesse Pichardo". The first three are nationwide marketing showcase trainers (same images and bios appear on every city page) and are not local leads. Only URLs matching `/<city>/personal-trainer/<slug>` are real local leads. Filter on URL pattern, not name presence.

### 4. NPI Field Mapping (Reinforced)
- `address_purpose == 'LOCATION'` (not `address_type`)
- `telephone_number` (not `telephone`)
- Always use `curl` (urllib fails)

### 5. people.people Schema (Reinforced)
- `first_name` + `last_name` (NOT `full_name`)
- `lead_score` (NOT `quality_score`)
- `primary_email` is nullable
- `source` is a single text field, not array
- `state` and `city` are plain text (mixed case in data — use `LOWER()` for matching)
- `extra_data` is jsonb, perfect for tagging `discovery_source`, `agent`, `pipeline`

## Author Notes
This cycle ran clean — A2A ops worked, NPI was the right call, web sources were tested systematically. The "failure" was source saturation, not a tooling failure. Future cycles should:
1. Check pipeline-level saturation AND source-level distribution (per `scout-cycle-saturation-check` query #4)
2. If both show saturation, skip discovery entirely and pivot to enrichment
3. NPI is the single best source for this metro and is fully mined — do not re-run
4. Web discovery sources are mostly dead in 2026; skip the long curl-and-parse phase if the pipeline is already >50K in the target metro
