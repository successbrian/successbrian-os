# Sep 3 2026 Midday Run — Podcast RSS Exhaustion + NJ Licensed Vendors

**Date:** 2026-09-03 12:26-12:28 CDT
**Run type:** Dual-method (podcast RSS + licensing board combined)

---

## Run 1: Podcast RSS (general_scout_podcast_scrape_0821.py)

**Terms:** 25 deep-cut niches (squash, racquetball, paramotor, paragliding, tugboat captain, harbor pilot, sailing instructor, claims adjuster, insurance adjuster, asphalt paving, hydro excavation, directional boring, dog breeder, horse breeder, storm chasing, aurora photography, fishmonger, cheesemonger, punch needle, rug tufting, drone photography, 3d printing business, woodturning, bookbinding, letterpress)

| Metric | Value |
|--------|-------|
| Podcasts checked | 190 |
| Feeds with email | 50 |
| Unique personal emails | 44 |
| Business-name rejected | 4 |
| **New inserts** | **0** |

**Verdict:** ALL 44 unique emails already existed in the DB. The same deep-cut niche rotation (individual sports, aviation, maritime, construction trades, animal breeding, weather, hobbies) that yielded 72 raw/47 clean on Sep 2 is now also exhausted. Podcast RSS at the current filter has hit a **hard saturation ceiling**.

**Action:** Rotate to genuinely untested niche clusters. Do not re-run these 25 terms. See `references/podcast-terms-history.md` for the full used-term pool.

---

## Run 2: Licensing Board (general_scout_licensing_combined.py)

**Datasets:** 22 Socrata datasets (Montgomery MD contracts/construction/nonprofit, NJ certified/outofstate/SAVI, TX DIR Coop, NOLA DBE, Austin SBE, Chicago Veteran, DE wastewater 8 classes, DE awarded vendor, TX HHSC Daycare, VT Childcare, TX PUCT Utilities)

| Metric | Value |
|--------|-------|
| Raw leads fetched | 36,053 |
| After email dedup | 18 |
| **New inserts** | **9** |

**Source of all 9 inserts:** `data.nj.gov/resource/8anu-hsjm` (NJ certified vendors by zip) — `contact_name` + `email_address` fields. All 9 leads are person names with personal email domains (gmail.com, mac.com, yahoo.com, etc.).

**All other datasets:** Zero new inserts. These 22 datasets are now effectively exhausted at the current DB state.

---

## Cumulative DB State

| | Before run | After run |
|--|--|--|
| Total leads | 1,054,822 | 1,054,831 |
| Podcast RSS (cumulative) | 10,688 | 10,688 |
| Licensing board (cumulative) | 528,804 | 528,813 |

---

## Key Signals

1. **Podcast RSS: hard saturation** — deep-cut niche rotation (batch C/D terms) now exhausted. Fresh terms needed.
2. **Licensing board: NJ SAVI/certified vendors remaining** — `data.nj.gov/resource/8anu-hsjm` is the last productive dataset in the combined script. All others drained.
3. **Both methods approaching terminal exhaustion** — total DB growth this run: +9 leads from ~36,000 records processed.

---

## Recommended Next Actions

- **Podcast RSS:** Scan for genuinely untested niche clusters not in `references/podcast-terms-history.md`. Try: specialized medical sub-niches (endodontist, periodontist, oral surgeon private practices), legal sub-specialties (family law mediator, estate planning attorney, immigration lawyer solo), real estate investor niches (note buyer, hard money lender, lease option specialist).
- **Licensing board:** Discover new NJ/TX/DE Socrata datasets with person+email fields not yet in the combined script. NJ SAVI has additional sub-datasets. TX has additional program-year copies of HHSC Daycare.
- **Alternative source:** STR license registries from additional states/cities (check data.nola.gov, data.texas.gov, data.delaware.gov for additional registry types beyond what's already in combined script).
