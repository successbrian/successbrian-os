# Ecosystem Node Map — Aug 10, 2026 (Final)

20 nodes in `inv_builds`, all assigned, $1,600/month budget.

## INFERENCE (4)
| Node | RAM | Role |
|------|-----|------|
| DL380 Gen10 | 256GB DDR4 | Ollama primary (SOURCING, $599) |
| K11-Alpha | 90GB DDR5 | Ollama 7B-14B (post-evac) |
| K11-Bravo | 90GB DDR5 | Ollama 7B-14B |
| DL380 #2 | 128GB DDR3 | Real Estate DB → freed for 70B inference |

## DATABASE (2)
| Node | RAM | Role |
|------|-----|------|
| DL380 #1 | 128GB + SSD | people_unified (ecosystem core), AnythingLLM |
| DL380 #2 | 128GB | Real Estate domain (when inference moves to Gen10) |

## COMMERCE (2)
| Node | RAM | Role |
|------|-----|------|
| Precision 3620 | 16GB | DealsDesk + Vera + commerce scrapers |
| M700 Tiny | 12GB | Playwright scraper |

## AGENTS (3)
| Node | RAM | Role |
|------|-----|------|
| Z240 #1 | 16GB + 128GB SSD | Oliabo Lead + followup + email + Zoom |
| Z240 #2 | 16GB + 128GB SSD | 18 city scouts |
| OptiPlex 5050 #3 | 24GB + 340GB SSD | Enrichment pipeline |

## WORKERS (3 — pending 64GB RAM upgrade)
| Node | RAM | Role |
|------|-----|------|
| ProDesk #1 | 8→64GB | Enrichment (post-RAM) — frees OptiPlex 5050 #3 |
| ProDesk #2 | 8→64GB | City scouts (post-RAM) — frees Z240 #2 |
| ASUS Prime #1 | 16GB | Waydroid/Android fleet |

## CONTENT (5)
| Node | RAM | Role |
|------|-----|------|
| Acer Veriton | 8GB + 128GB | Blog + SEO research |
| HP ProDesk G4 | 8GB + 128GB | Social + publishing |
| OptiPlex 5050 #2 | 8GB + 128GB | Content factory (videos, audio, emails, landing pages) |
| ProDesk #3 | 8→64GB | AnythingLLM + infra + video rendering (secondary) |
| ASUS Prime #2 | 16GB | Infrastructure services |

## WEB (2)
| Node | RAM | Role |
|------|-----|------|
| Custom i7-4790 | 16GB + 128GB | WordPress (LEMP stack) |
| OptiPlex 5050 #1 | 8GB + 128GB | Vibe-coded sites (nginx + Node.js) |

## BUILDING (1)
| Node | RAM | Role |
|------|-----|------|
| Node Echo | 64GB | Altair + ecosystem (PARTS_PARTIAL) |

## X79 CLUSTER (4 nodes)
| Node | RAM | Role |
|------|-----|------|
| X79 × 4 | 64GB each | Inference cluster (256GB combined, CPU-only) |

## PROCUREMENT PIPELINE
- 34 scraper targets on eBay
- Daily sync 6am: `procurement_sync.py`
- Tables: procurement_targets, scraper_targets, pricing_history
- Redis purged — A2A only

## DRIVES (19 total)
- 11× 128GB M.2 SATA (6 allocated, 5 spare)
- 3× 120GB SATA III (spares)
- 2× 256GB SSD (allocated ProDesk #1, #2)
- 2× 340GB SSD (allocated ProDesk #3, enrichment)
- 1× 1TB HDD (allocated DL380 #1)

## NETWORKING
- DL380s: 4×1GbE onboard → bond for 4Gbps LAG
- Custom i7-4790: 6GbE + 1GbE → bridge
- Node Echo, ProDesk #1, ProDesk #3: 4×1GbE PCIe NICs in Oct budget
- No switch needed — onboard NICs leveraged

## SEPT + OCT BUDGET ($1,600/mo)
- Sept: $1,450 (ProDesk RAM, DL380 SSDs, Node Echo, 2× X79, rack)
- Oct: $900 (2× X79, content upgrades, web upgrades)
- Surplus: $850 (RAID 10 SSD, PDU, backup drive, spares, NICs)
