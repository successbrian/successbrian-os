# X79 DDR3 32GB Sourcing — Sep 2026 findings

Session-specific detail from the X79 RAM-sourcing thread (Sep 10, 2026).

## Fleet context (inv_builds)
- 4x Chinese X79 boards (build #6): spec_json motherboard = "Dual CPU Intel Xeon E Series DDR3 128GB Four Channel SATA E-ATX Desktop Motherboard New X79 Chipset LGA 2011 Socket PCI-E" — actually 4 DIMM slots, effectively single-socket, E5-2650 v2. The "Dual CPU" text is Chinese-listing fluff.
- 4x Supermicro X9DR3-F (build #29): dual-socket, 8 DIMM slots, C606.
- 16x E5-2650 v2 CPUs total (8 used by the Chinese boards @2/board, 8 for the Supermicro boards).
- 2x HP DL380p Gen8 (dl380-1/db-2, E5-2670 v2, 128GB each = 16x8GB, 8 free slots each).

## Memory math
- 4 boards x 4 DIMMs = 16 slots. 32GB → 512GB total (128GB/board); 16GB → 256GB (64GB/board).
- DL380p: 24x32GB = 768GB only via LRDIMM; RDIMM caps at 16x32GB = 512GB (quad-rank 2/channel).

## Pricing state (all stale as of Sep 10)
- 32GB DDR3 ECC RDIMM: DB $25-29 (fetched Aug 4); realistic used-tested market ~$18-30/stick.
- 32GB DDR3 LRDIMM: DB $18 (Aug 11, n=4 thin).
- Contamination in price_reference: "32GB DDR3 (4x8GB kit)" $45 from Gemini Pro pollutes single-stick averages; one LRDIMM row shows $8.40-$3316 spread (kit/8GB lumps).

## eBay sold-sweep mechanics
- Browse API `filter=soldItems:true`. eBay bot-blocks browsers on search URLs, so this API is the only reliable path.
- OAuth token succeeded but search returned 429 through 30/60/90/120s backoff → the shared app's DAILY quota was exhausted (multiple sweep crons draw from it). Rescheduled after ~2am CDT reset rather than fighting it.
- Scripts: scripts/ddr3_32gb_sweep_and_store.py (sweep + per-stick summarize + persist to price_reference), also copied to ~/.hermes/scripts/ for cron (cron scripts must live under ~/.hermes/scripts/ and be referenced by bare filename).
- The lot-detection bug that got caught in verification: original regex `x\s*(\d+)\b` matched "2Rx4"/"4Rx4" rank notation as a quantity, dividing every quad-rank price by 4. Fixed with `\bx\s*(\d+)\b` (word boundary skips "Rx4") and `lot\s+of\s+(\d+)` capture group.

## Decisions reached
- Buy 32GB RDIMM (not LRDIMM, not 16GB) — it's the only 32GB path on the Chinese boards AND has a guaranteed fallback home in the DL380p's free slots if the boards reject it.
- DL380p's actual bottleneck is HDD I/O (1.92TB SSD RAID1 upgrade), not RAM — SSD before stacking RAM past 256GB.
