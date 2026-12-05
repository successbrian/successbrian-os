# K11-Alpha Evacuation — Aug 10, 2026

## Goal
Move ALL workloads off K11-Alpha so it becomes a pure inference node alongside K11-Bravo and DL380 #2.

## Final Node Map (20 machines)

```
INFERENCE (4 — all CPU-only, no discrete GPUs in fleet):
  K11-Alpha      90GB/2TB      Ollama (Ryzen 9 8945HS, Radeon 780M integrated)
  K11-Bravo      90GB/500GB    Ollama (Ryzen 9 8945HS, Radeon 780M integrated)
  DL380 #2       128GB/2x1TB   Ollama 70B (2x E5-2670 V2 40T, DDR3)
  Node Echo      64GB/128GB    Altair + ecosystem services (E3-1230V6, PARTS_PARTIAL)

DATA:
  DL380 #1       128GB/2x1TB   Postgres ALL + AnythingLLM server

COMMERCE:
  Precision 3620 16GB/256GB    DealsDesk monolith + Vera + commerce scrapers
  M700 Tiny      12GB/256GB    Playwright scraper

AGENTS:
  Z240 #1        16GB/128GB    Oliabo Lead (lead, followup, email, Zoom)
  Z240 #2        16GB/128GB    18 Oliabo city scouts + real-estate + onetrade
  OptiPlex 5050 #3 24GB/128GB  Enrichment pipeline (Firefox, MSV, ThatsThem, SearXNG)

UTILITY:
  ASUS Prime #1  16GB/256GB    Waydroid/Android fleet
  ASUS Prime #2  16GB/256GB    Infrastructure (meghan, openclaw, kilo, sbos, lyra)

UNASSIGNED (8GB — lightweight only, pending RAM upgrades):
  HP ProDesk #1  8GB/512GB     TBD (i5-10500 6C/12T — deserves 16GB)
  HP ProDesk #2  8GB/512GB     TBD
  HP ProDesk #3  8GB/512GB     TBD
  HP ProDesk G4  8GB/128GB     TBD (i7-6700 4C/8T)
  OptiPlex 5050 #1 8GB/128GB  TBD
  OptiPlex 5050 #2 8GB/128GB  TBD
  Acer Veriton   8GB/128GB     TBD (i7-6700 4C/8T)
  Custom i7-4790 16GB/128GB    TBD (GTX 980 pulled — no GPU)

EXTERNAL (NOT migrated):
  srv1485029     Node-Zero      A2A hub + SearXNG + Mavity
```

## What Moved Where

| Source | Workload | Destination | DB Ref |
|--------|----------|-------------|--------|
| K11-Alpha | Postgres (all 20 DBs) | DL380 #1 | ID 8 |
| K11-Alpha | AnythingLLM (minus DealsDesk ws #7) | DL380 #1 | ID 8 |
| K11-Alpha | DealsDesk (API, agent, DB, AnythingLLM ws #7) | Precision 3620 | ID 10 |
| K11-Alpha | Vera enricher | Precision 3620 | ID 10 |
| K11-Alpha | Playwright scrapers | M700 Tiny | ID 11 |
| K11-Alpha | Waydroid fleet | ASUS Prime #1 | ID 13 |
| K11-Alpha | Infrastructure services | ASUS Prime #2 | ID 14 |
| K11-Alpha | Oliabo Lead + followup + email | Z240 #1 | ID 14 |
| K11-Alpha | 18 city scouts | Z240 #2 | ID 15 |
| K11-Alpha | Enrichment pipeline | OptiPlex 5050 #3 | ID 25 |
| K11-Alpha | Altair + ecosystem services | Node Echo | ID 26 |
| Node-Zero | Commerce scrapers (eBay, Craigslist, X-deal) | Precision 3620 | ID 10 |
| All | Redis (dropped, not migrated) | N/A | N/A |

## Inventory Allocated

6x 128GB M.2 SATA SSDs from `inv_inventory` IDs 50, 54-58 → Z240 #1, Z240 #2, OptiPlex 5050 #1, #2, Acer Veriton, Custom i7-4790.
9 drives remain in warehouse.

**Compatibility verified:** Z240 SFF and OptiPlex 5050 SFF M.2 slots accept M.2 SATA III protocol. Drives are M.2 form factor with SATA III — NOT NVMe. Always verify slot protocol before allocating.

## Execution Order

1. DL380 #1 — Ubuntu install, pg_dumpall from K11 (BLOCKER — 242GB people_unified)
2. Precision 3620 — Linux install, DealsDesk config
3. Z240 #1, Z240 #2 — SSD install, Linux, Oliabo gateways
4. OptiPlex 5050 #3 — enrichment pipeline
5. ASUS Prime #1, #2 — Waydroid, infrastructure
6. M700 Tiny — Playwright scraper
7. DL380 #2 — Ubuntu, Ollama
8. Node Echo — order RAM (64GB DDR4 ECC UDIMM) + chassis (SC842TQ-665B), then build
9. Remaining unassigned nodes — TBD

## Key Decisions

- **Redis purged Aug 10.** redis-server, redis-bridge, redis-inbox-a2a-bridge stopped/disabled/removed. Altair↔DealsDesk now pure A2A.
- **No discrete GPUs in fleet.** K11s are Radeon 780M integrated. Node Echo RTX 3060 cancelled — part unavailable. All inference is CPU-only.
- **DL380 #2 is strongest CPU inference** — 40 threads, 128GB. Fits 70B models.
- **Node Echo** (X11SSL-F, E3-1230V6, 64GB DDR4 ECC) — mobo+CPU in hand. NEED: 64GB DDR4 ECC UDIMM (4x16GB), SC842TQ-665B chassis. Status: PARTS_PARTIAL.
- **A2A hub stays on Node Zero** (srv1485029, 100.118.196.66:18087).
- **Node-Zero SSH:** root@srv1485029.tail957751.ts.net with key ~/.ssh/altair_nodezero. successbrian and altair users rejected.
- **242GB DB on 128GB RAM works** — `shared_buffers=40GB`, OS caches hot pages. Check `pg_stat_user_tables` for scan patterns. HDDs are bottleneck, not RAM.
