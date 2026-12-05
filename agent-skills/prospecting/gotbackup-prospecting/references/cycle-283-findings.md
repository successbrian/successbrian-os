# Cycle #283 Findings — DB ID Staleness + Cathedral Cloudflare Block

**Date:** 2026-08-10  
**Cycle:** #283 (1,057 → 1,067, +10 leads)

## 🔴 PITFALL: DB ID References in Strategy Files Are Often Stale

The Strategy headers in leads-found.md (written by the previous cycle) reference DB IDs — e.g., "DB #1294 Reeve, #1301 Garner" — that DO NOT correspond to the actual `lead_scraper.oliabo_leads` table. When we queried `oliabo_leads WHERE id IN (1294, 1301, ...)`, we got 0 rows.

**Root cause:** These IDs appear to be from a different tracking system (possibly `people_discovery` table or an older internal numbering system that doesn't map to actual DB primary keys). The `lead_scraper.oliabo_leads` IDs are in the 63,000+ range for church staff.

**Correct approach:** When executing a strategy that lists DB IDs:
1. Search `lead_scraper.oliabo_leads` by **name/email/organization**, NOT by the numeric DB IDs
2. Use `email ILIKE '%@allsaintschurch.net%'` or `full_name ILIKE '%Reeve%'` patterns
3. Cross-reference against the actual website staff directory to confirm roles
4. The DB IDs from strategy headers are HINTS at best — treat them as lookup pointers, not primary keys

**Example — Cycle #283 strategy said "DB #1294 Reeve" but the actual record was:**
```
id=63288 | Alex Reeve | alex.reeve@allsaintschurch.net | Communications Director
```

## 🔴 Cathedral Cloudflare Block — Strategy Pivot Needed

Three major US Catholic cathedrals tested for browser scraping — ALL blocked by Cloudflare:

| Cathedral | URL | Result |
|-----------|-----|--------|
| Cathedral of St. Paul (MN) | cathedralsaintpaul.org | Cloudflare challenge 🚫 |
| St. Patrick's Cathedral (NYC) | saintpatrickscathedral.org | Cloudflare challenge 🚫 |
| Cathedral of Our Lady of the Angels (LA) | olacathedral.org | Cloudflare challenge 🚫 |

**Why Holy Name Cathedral (Chicago) worked:** It's a diocesan cathedral, not a major tourist destination. Smaller/mid-tier cathedrals and large parishes are less likely to have Cloudflare than the internationally famous ones.

**Strategy pivot for Catholic expansion:**
1. Prioritize **mid-tier cathedrals** (Basilica of St. Mary Minneapolis, St. Matthew's DC)
2. Target **large Catholic parishes** (500+ families) with public staff directories — these rarely use Cloudflare
3. Avoid internationally famous cathedrals (St. Patrick's, National Shrine, etc.)
4. Verify accessibility with browser_navigate before committing to a scraping pipeline
5. Use SearXNG/web_search as fallback for staff name discovery when browser is blocked

## All Saints Church Staff — 17 Total (5 Deployed in Cycle #283)

From browser crawl of https://kingdom146590343.wordpress.com/clergy-and-staff/:

| Role | Name | Email (inferred @allsaintschurch.net) |
|------|------|--------------------------------------|
| Rector | The Rev. Edward T. Kelaher | ed.kelaher ✅ deployed #2695 |
| Associate Rector | The Rev. Nathaniel Jung-Chul Lee | nlee |
| Theologian-in-Residence | The Rev. Theodore Lewis | tlewis |
| Minister of Music | Peter Crisafulli | pcrisafulli |
| Family Pastor | Gary Wieder | gary.wieder ✅ deployed #2696 |
| Children's Minister | Katie Freer | kfreer |
| Director of Mission & Outreach | Shireen David | sdavid |
| Seminarian Intern | Jonathan Rosnick | jonathan.rosnick ✅ deployed #2697 |
| Verger | David Angus Reeve | dreeve |
| Parish Administrator | Lois McDonald | lmcdonald |
| Accountant | Nancy Harris | nharris |
| Community & Connections Pastor | Liz McReady | lmcready |
| Communications Director | Alex Huntress-Reeve | alex.reeve ✅ deployed #2698 |
| Communications Specialist | Brad Record | brecord |
| Facilities Manager | Bill Garner | bill.garner ✅ deployed #2699 |
| Health & Wellness Minister | Linda Hall RN | lhall |
| Poet-in-Residence | Peggy Eastman | peastman |
| Preschool Administrator | Lisa Hollingsworth | lhollingsworth |
| Preschool Administrator | Sara Tobin | stobin |
| Night Watchman | Desta Tesemma | — |

**Remaining for Cycle #284:** 12 more deployable staff. The complete list is stored here for future cycle reference — no need to re-scrape the website.

## PHIMC Staff — All 11 (7 Deployed, 4 Remaining)

| Role | Name | Email | Deployed |
|------|------|-------|----------|
| President & CEO | Karen A. Reitan | karen.reitan@phimc.org | ✅ #2683 |
| Chief Program Officer | Dan'iel Kendricks | daniel.kendricks@phimc.org | ✅ #2700 |
| Program Director — Public Health Practice | Bryan Gooding | bryan.gooding@phimc.org | ✅ #2684 |
| Program Director — The Alliance | Julio Flores | julio.flores@phimc.org | ✅ #2701 |
| Program Manager — NextGen Wellness | James Lones | james.lones@phimc.org | ✅ #2702 |
| Managing Director — Community Health Innovation | Meghana Menon | meghana.menon@phimc.org | ✅ #2703 |
| Managing Director — Public Health Practice | Katie Morin | katie.morin@phimc.org | ✅ #2704 |
| Program Coordinator — The Alliance | Jay Diaz | jay.diaz@phimc.org | ⬜ #284 target |
| Outreach & Prevention Specialist | Tevin Giles | tevin.giles@phimc.org | ⬜ #284 target |
| Program Manager — Community Reentry | Brittany Spralls | brittany.spralls@phimc.org | ⬜ #284 target |
| Managing Director — Communications | RoiAnn R. Phillips | roiann.phillips@phimc.org | ⬜ #284 target |
