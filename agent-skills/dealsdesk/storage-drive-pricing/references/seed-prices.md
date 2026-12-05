# Storage target-price seed data (used market value, USD)

Seeded into `storage_target_prices` (44 rows) by `build_storage_target_prices.py`.
Provenance tags: `ebay_sold` (DB sold/completed), `supplier_sold` (rdt_*_sold rows), `market_estimate` (curated).

## 2.5" SATA SSD (sata25) — consumer + enterprise SATA
| capacity | price | source |
|---|---|---|
| 256gb | 18 | market_estimate |
| 480gb | 28 | market_estimate |
| 500gb | 30 | market_estimate |
| 512gb | 30 | market_estimate |
| 960gb | 68 | market_estimate |
| 1tb | 55 | market_estimate |
| 2tb | 105 | market_estimate |
| 4tb | 275 | market_estimate (870 EVO/QVO ~$250-320) |
| 3.84tb | 300 | supplier_sold (Samsung $300, Micron 5300 $384) |

## 2.5" SAS SSD (sas25)
| 1.92tb | 180 | market_estimate |
| 3.84tb | 360 | supplier_sold (Samsung PM1643) |

## M.2 NVMe (m2nvme)
| 256gb | 22 | market_estimate |
| 500gb / 512gb | 36 | market_estimate |
| 1tb | 65 | market_estimate |
| 2tb | 130 | market_estimate |
| 4tb | 400 | ebay_sold (Gen4 sold $482, P310 $390) |

## M.2 SATA (m2sata)
256gb=20, 500/512gb=34, 1tb=60, 2tb=115 (all market_estimate)

## U.2/U.3 NVMe (u2nvme) — enterprise
960gb=80, 1.92tb=150, 3.84tb=250 (7300pro $300 / PM963 $120 / PM9A3 $350), 4tb=250 (P4510), 7.68tb=450

## 3.5" HDD (hdd35)
1tb=18, 2tb=28, 3tb=35, 4tb=40 (bulk $35 / SAS $40), 6tb=65, 8tb=85, 10tb=100, 12tb=120,
14tb=160 (WD enterprise $210), 16tb=190, 18tb=210, 20tb=250

## 2.5" HDD (hdd25)
500gb=18, 1tb=35, 2tb=60, 4tb=90, 5tb=110

## Specific bug cases fixed (why this exists)
1. **"SATA" misread as HDD** — "Samsung 870 EVO 4TB SATA SSD" keyed `4tbhdd`=$70 instead of `sata25-4tb`=$275. SSD indicators must take precedence over bare sata/sas.
2. **Active-listing inflation** — `price_snapshot_log` "eBay Browse API" = asking prices: "RTX 4060 Ti 16GB" $724 (active) vs $380 (sold); "DDR5 32GB SODIMM" $425 vs ~$150 real. Fixed via source-tier weighting (reject tier-3 active).
3. **Fractional-TB collision** — "1.6TB" was stripped to "16tb" colliding with 16TB. Fix: keep decimals (`u2nvme-3.84tb`), skip bare fractional regex.
4. **Mobile GPU mismatch** — "RTX A2000 Mobile 4GB" (laptop chip) matched desktop A2000 12GB $630. Fix: `mobile` in title → no desktop GPU reference.
5. **Full-system priced as single component** — "Gaming PC RTX 3060 Ti" and "Acer Nitro RTX 4060" priced as a bare GPU. Fix: FULL_SYSTEM_PAT (gaming/pc/windows/nitro/omen/legion/...) → system, never auto-price.
6. **Multi-capacity dropdown** — "870 EVO 250GB 500GB 1TB 2TB 4TB 8TB" is one dropdown, not a 4TB drive. Fix: >=3 distinct capacities → lot.
