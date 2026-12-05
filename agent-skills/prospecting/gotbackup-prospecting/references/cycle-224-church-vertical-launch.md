# Cycle #224 — Church Vertical Launch + WI Cross-State + FL 105

**Date:** 2026-08-11 (same day as #223 — heartbeat ran twice)
**Deployment:** 10 leads (#2267-#2276)
**Cycle:** #224

## Sources

### Part 1: Church Staff Vertical — LAUNCHED (6 leads, verified emails)

Church staff are an underserved Got Backup market: non-traditional benefits, often 1099 or housing-allowance compensated, with member data + counseling records + sermons to protect.

**Christ Presbyterian Church (CPC) Edina — cpcedina.org (16 total contacts):**
- #2267 Petey Crowder — Lead Pastor, petey@cpcedina.org
- #2268 Jenna Holst — Care Ministry Coordinator, jenna@cpcedina.org
- #2269 Mara Amiot — Executive Director, mara@cpcedina.org

**Mount Olivet Lutheran Church, Minneapolis — mtolivet.org (5000+ members, 15+ contacts):**
- #2270 David J. Lose — Senior Pastor, seniorpastor@mtolivet.org
- #2271 Rebecca W. Freeman — Church Staff (Edina), rfreeman@mtolivet.org
- #2272 Monica M. Hammersten — Church Staff (Edina), monicah@mtolivet.org

**Pipeline depth:** CPC has 13 more staff untapped. Mount Olivet has 12+ more. Cross of Glory, St. Gabriel, Hope Church deployed in #223. Church vertical is HIGH-YIELD with verified org-email quality.

### Part 2: WI Cross-State Wellness Expansion (1 lead)

- #2273 Amanda (Harmony Wellness) — Wellness Practitioner, Oshkosh WI, Amanda@HarmonyOshkosh.com
- FIRST Wisconsin deployment — expands Got Backup beyond Minnesota
- WI/IA pipeline is thin compared to MN; cross-state expansion needs systematic city-by-city queries

### Part 3: FL Real Estate — 3 New Cities (105 total)

- #2274 Lawrence — Crawfordville (Wakulla County seat, Big Bend, ~5K), lead #72
- #2275 Elliott — Crystal River (Citrus County, manatee capital, ~3K), lead #27
- #2276 Tomkow — Dade City (Pasco County seat, historic district, ~7K), lead #979

**FL cities: 105 of 679+ (15.5% penetration). Enrichment backlog: 115 leads.**

## Key Findings

### MN Wellness Pipeline: Near-Exhausted
All top Edina-area wellness prospects from oliabo_leads already deployed in #175-176, #211, #222-#223. Cross-reference confirmed duplicates for Joel Fugleberg, Michelle Millar, Arthur Hoffman, Libby Larson-Judy, Sandra Conde — all previously deployed. Fresh wellness prospects in MN require deeper pagination into the 3M+ row table or cross-state expansion.

### Church Vertical: HIGH-YIELD, IMMEDIATELY DEPLOYABLE
Unlike FL real estate (zero contact info, enrichment-dependent) and PT (exhausted), church contacts come with verified org-domain emails. CPC Edina alone has 16 staff with cpcedina.org emails. Mount Olivet has 15+ with mtolivet.org emails. Both organizations are entirely new to the pipeline. Church staff = pastors, ministry coordinators, operations directors — all with non-traditional benefits structures.

### oliabo_leads Schema Confirmed
Columns: `id, full_name, email, phone, city, state, status, discovered_at, source, source_url, notes, last_processed_by`. Use `city` and `state` (NOT `location_city`, `location_state`). Table owned by `memory_writer`; cron access requires `PGPASSWORD='' psql -h 127.0.0.1 -U postgres`.

### n8n Community Edition Still Free
Live pricing page confirmed: Community Edition self-hosted = $0. Affiliate program confirmed in FAQ. Enrichment backlog at 115 FL leads — n8n pipeline build remains highest-ROI action.

## Strategy #225
- n8n enrichment pipeline BUILD (CRITICAL — 115 leads waiting)
- CPC continuation: 3 more staff
- Mount Olivet continuation: 3 more staff
- 3-5 FL cities
- WI/IA cross-state oliabo exploration
- PT: skip (page 20 exhaustion confirmed #223)
