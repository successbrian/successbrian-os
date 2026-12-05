# Got Backup Pipeline State — Updated Cycle #357 (2026-08-12 — BREAKTHROUGH)

## 🟢 STATUS: STREAK RESTARTED — NEW SOURCE UNLOCKED

**Cycle #357 deployed 10 leads (#3370-#3379) from `lead_scraper.oliabo_leads`** — a previously untapped database table with **4,911 records, 475 named email-bearing individuals, ~3,250 total emails**. The pipeline is no longer dependent on the depleted `people_unified.oliabo_edina_leads`.

## PRIMARY DATA SOURCE: `lead_scraper.oliabo_leads`

| Metric | Value |
|--------|-------|
| Database | `lead_scraper` |
| Table | `oliabo_leads` |
| Connection | `psql -h /var/run/postgresql -U successbrian -d lead_scraper` |
| Total records | 4,911 |
| Named + email | 475 (distinct emails) |
| Total emails (incl. unnamed) | ~3,293 |
| Key taxonomy categories | Wellness/MLM prospect (281), Resident (60), Wellness prospect (38), Directory prospect (4), +15 individually-identified business owners |
| First deployment | Cycle #357 (10 leads) |
| Runway | ~46 cycles (at 10/cycle from named pool) |

### City Breakdown

| City | Total Records | With Email | Named + Email | Status |
|------|-------------|-----------|---------------|--------|
| Edina | 2,471 | 2,304 | ~300+ | 🟢 ACTIVE — primary deployment pool |
| Nashville | 1,764 | 521 | 0 | 🟡 Names NULL — enrichment needed |
| Chicago | 547 | 468 | 0 | 🟡 Names NULL — enrichment needed |
| Atlanta | 67 | 30 | ~10+ | 🟢 Ready (fourthchurch.org staff) |

### High-Value Individual Leads (Business Owners + Leaders)

These 15 individually-identified leads have names, emails, and specific professional details:

| Name | Profession | Email | Phone |
|------|-----------|-------|-------|
| David Belseth | CEO, Newbridge Health & Wellness | contact@newbridgeclinic.com | 612-730-2237 |
| Katie Jepsen/Kayla Stoos | Owners, Flex Fitness MN | studiomanager13@flex-fitnessmn.com | (612) 326-1946 |
| Fr. Allen R. Kuss | Pastor, Church of St. Patrick | contact@stpatrick-edina.org | (952) 941-3164 |
| Shawn Severson | Senior GM, Life Time | SSeverson@lt.life | — |
| Wendy Oberg | Owner, The Yoga Rooms | theyogaroomtc@gmail.com | (612) 351-3838 |
| Macy Grishaw | Owner, Lymph Lounge | macy@lymphlounge.co | — |
| Cari Stemmler | Owner, Paragon Pilates & PT | cari@paragonpilatespt.com | 952-405-9765 |
| Christina Sandok | Owner, Prescribe Nutrition | hello@prescribe-nutrition.com | — |
| Stacy Lemmer | Owner, The DRIPBaR Edina | stacy.lemmer@thedripbar.com | 612-315-7653 |
| Heidi Swinney | Pilates Studio Owner | hswinney@me.com | — |
| Hallie Mann | Registered Dietitian, CFC Health | info@cfchealth.com | 612-425-0090 |
| Bailey Weirens | RD, Eating Disorders | renewednutritionrd@gmail.com | (508) 296-0862 |

**Deployment status:** Macy Grishaw, Cari Stemmler, Christina Sandok, Stacy Lemmer, Heidi Swinney, Hallie Mann, Bailey Weirens were deployed in earlier cycles. David Belseth, Flex Fitness, Fr. Kuss, Shawn Severson, Wendy Oberg deployed in Cycle #357. ~3-4 remain undeployed.

## Previous State — RESOLVED

~~The `oliabo_edina_leads` table in `people_unified` is 100% deployed for email-bearing records.~~ **This limitation no longer applies.** The pipeline now uses `lead_scraper.oliabo_leads` as its primary source.

### TABLE NAME DISAMBIGUATION

There are TWO different `oliabo_leads` tables — do NOT confuse them:

| Table | Database | Owner | Access | Records | Status |
|-------|----------|-------|--------|---------|--------|
| `lead_scraper.oliabo_leads` | lead_scraper | successbrian | ✅ ACCESSIBLE | 4,911 | 🟢 PRIMARY SOURCE |
| `people_unified.oliabo_leads` | people_unified | memory_writer | ❌ PERMISSION DENIED | unknown | 🔴 INACCESSIBLE |

## Current Pipeline (Cycle #357+)

| Vertical | Est. Remaining (named) | Status |
|----------|----------------------|--------|
| Business Owners/Leaders | ~3-4 | 🟢 5 deployed at #357, 3-4 remaining |
| Wellness/MLM prospects | ~270 | 🟢 3 deployed at #357, massive pool |
| Wellness prospects | ~35 | 🟢 2 deployed at #357 |
| Atlanta church staff | ~10 | 🟢 Ready — next cycle target |
| Chiropractic | ~1-2 | 🟡 Thin in DB. Sioux Falls cluster (5 names, 0 contact) |
| Nutrition/RD | ~1-2 | 🟡 Most deployed in earlier cycles |
| Massage/Yoga/Pilates | ~2-3 | 🟡 Most deployed in earlier cycles |
| LMFT/Psych | ~2-3 | ⚠️ psychologytoday.com still accessible via browser |

## 🔴 CRITICAL INFRASTRUCTURE ISSUES

| Issue | Impact | Fix |
|-------|--------|-----|
| SearXNG Czech engine | All US-local queries return garbage | Switch engines to Google/Bing/DuckDuckGo |
| web_extract blocked | SearXNG is search-only backend | Needs firecrawl/tavily/exa or browser fallback |
| Directory bot detection | WebMD, Healthgrades, state boards block | Target individual clinic websites |
| Nashville/Chicago names NULL | 989 emails without names | Enrich via holehe/That'sThem reverse email lookup |

## Blocked Verticals (Zero Leads — CRITICAL)

| Vertical | Blocker | Recommendation |
|----------|---------|----------------|
| Real Estate Agents | Zero valid leads | State real estate commission licensee lookups |
| Nurses | Zero valid leads | State Board of Nursing license verification |
| Teachers | Zero valid leads | School district staff directories |

## Active Cities

| State | Cities | Count |
|-------|--------|-------|
| MN | Edina, Rochester, Eagan, Bloomington, Minnetonka, Chanhassen, Burnsville, Eden Prairie, Apple Valley, Brooklyn Park, Plymouth, Owatonna, Minneapolis, St Cloud, Hopkins, Golden Valley, St Louis Park, Richfield + Twin Cities metro | 18+ |
| IA | Cedar Falls, Davenport, Ankeny, Sioux City, Des Moines, Cedar Rapids, Ames, Urbandale, Johnston, Fayette | 8+ |
| WI | Madison, Milwaukee, Green Bay, Superior, Wauwatosa, Greenfield | 6 |
| NE | Omaha, Lincoln, La Vista, Blair, Hastings, South Sioux City | 6 |
| SD | Sioux Falls (Chiro Cluster — 5 names, 0 contact) | 1 |
| ND | Fargo, Bismarck, Grand Forks | 3 |

## Cycle History (Recent)

| Cycle | Date | Leads | Theme | Total |
|-------|------|-------|-------|-------|
| #357 | Aug 12 | 10 | 🔥 NEW SOURCE: lead_scraper.oliabo_leads — Business Leaders + Wellness/MLM | 1,752 |
| #356 | Aug 12 | 0 | 🔴 ZERO-DEPLOYMENT — DB 100% mined (wrong DB queried), SearXNG broken | 1,742 |
| #355 | Aug 12 | 6 | 🏃 RightFit Cohort Complete + 🦴 Cadence Chiro Duo | 1,742 |
| #354 | Aug 12 | 10 | 🎯 Omaha Cluster Complete + Rochester PT + Madison Twin RDs | 1,736 |
| #353 | Aug 12 | 10 | Rochester Surge + Edina Chiro Cluster + Ames Debut | 1,726 |
| #352 | Aug 12 | 10 | Chiropractic Revival + Omaha Cluster | 1,716 |
| #351 | Aug 12 | 10 | Business Owner Surge + Cedar Falls Debut | 1,706 |
| #350 | Aug 11 | 10 | — | 1,696 |

## DB Query Best Practices

- **PRIMARY TABLE: `lead_scraper.oliabo_leads`** — 4,911 records, 475 named emails, 3,293 total emails. Access: `psql -h /var/run/postgresql -U successbrian -d lead_scraper`
- **DEPLETED: `people_unified.oliabo_edina_leads`** — 143 records, 40 had emails, ALL 40 deployed. Only 39 non-email records remain.
- **INACCESSIBLE: `people_unified.oliabo_leads`** — OWNED BY `memory_writer`. PERMISSION DENIED for successbrian. This is DIFFERENT from `lead_scraper.oliabo_leads`.
- **DO NOT USE: `people_unified.people`** — 205M+ rows, COUNT queries time out. Not useful for prospecting.
- **DO NOT USE: `lead_scraper.enriched_leads`** — 45K rows but mostly NULL names. Low yield.
- **DO NOT USE: `lead` table** — 5,033 rows but ONLY crypto_intelligence pipeline. All email columns NULL.
- **SearXNG web_search is BROKEN for US queries** — uses Czech `seznam` engine. Do not use web_search/web_extract for US-local prospecting.
- **Dedup approach**: Use TABLE-ROW regex pattern, NOT email grep. `grep -c "| [0-9]* | \\*\\*Full Name\\*\\* |" leads-found.md`
- **read_file FAILS on >1MB leads-found.md** — use terminal commands (tail, grep) for large file access
- **Nashville/Chicago name gap**: These cities have hundreds of emails but NULL first_name/last_name in `lead_scraper.oliabo_leads`. Enrich with holehe or That'sThem before deployment.
- **Lead numbering**: Check last deployed number with `grep -oP '^\| \K3[0-9]{3}' leads-found.md | tail -1`