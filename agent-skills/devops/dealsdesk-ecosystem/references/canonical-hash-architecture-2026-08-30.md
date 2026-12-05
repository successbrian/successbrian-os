# Canonical Hash Architecture — DealsDesk Product Fingerprinting

**Date:** 2026-08-30
**Status:** SPEC written, not yet implemented
**Spec:** `/home/successbrian/collab/dealsdesk-canonical-hash/SPEC.md`

## Problem

Substring matching (`ILIKE '%H100%'`) on GPU model numbers collides with unrelated products:

| Token | Intended | Collides with |
|-------|----------|---------------|
| H100 | NVIDIA H100 80GB GPU | Corsair H100i liquid cooler |
| B200 | NVIDIA B200 96GB GPU | Cisco UCS B200 blade server |
| Xe3 | Intel Xe3P GPU | Dell OptiPlex XE3 desktop |

Verified: 31 false positives, 0 real datacenter GPUs found (Aug 30 2026).

## Solution: Canonical Hash

Every unique physical product gets a deterministic hash. Hash inputs:

```
canonical_hash = hash(
    component_type,    -- gpu | cpu | ram | storage | psu | motherboard | cooling | networking | chassis | cable | accessory | unknown
    manufacturer,     -- nvidia | intel | amd | corsair | NULL for generics
    product_family,   -- tesla | xeon | core | ryzen | NULL for generics
    model_detail,     -- rtx_4090 | e5_2650v2 | xeon_e5_26xx_generic | generic_gpu
    vram_gb,         -- 12 | 24 | 48 | 80 | NULL for non-GPU and generics
    form_factor,      -- pciex16 | m2_2280 | dimm | atx | sff | NULL
    interface_,       -- pcie_3.0_x16 | nvme | ddr4 | sata | NULL
    condition         -- new | open_box | used | parts | broken
)
```

**Key separations (verified with real listings):**

| Listing | component_type | hash |
|---------|---------------|------|
| NVIDIA RTX A2000LP 8GB used | gpu | `d1984518d438d6e0` |
| NVIDIA RTX A2000LP 8GB open_box | gpu | `de06537b2a5d9281` (condition differs) |
| Dell NVIDIA Tesla K80 24GB | gpu | `a8242f70e54bffb9` |
| Nvidia Tesla cooling shroud M40/P100 | **accessory** | `5f8e6101bd3947fc` (NOT a GPU!) |
| AMD EPYC 7352 24-core | cpu | `939e0fe227d547fd` |
| AMD EPYC 7451 24-core | cpu | `d5b1f2f19c18cce3` (different chip = different hash) |

## Schema (pending implementation)

Three new tables + 3 columns on marketplace_listings. See SPEC.md for full DDL.

```
products           — canonical registry of all unique physical products
builds             — combo listings (2+ component types), priced as a unit
build_components   — components inside each build, with value_by_use_case JSONB
```

## Context-Dependent Value (Pull-and-Recycle)

Same hardware has different values depending on intended use:

| Component | AI Inference | Homelab | Database | Scraper |
|-----------|-------------|---------|---------|---------|
| GPU vRAM ≥ 24GB | market_value | market_value | market_value | market_value |
| GPU vRAM < 24GB | **$0 (pull)** | market_value | market_value | market_value |
| CPU Gen ≥ 3 | market_value | market_value | market_value | market_value |
| CPU Gen < 3 | **$0 (pull)** | market_value | salvage | market_value |
| ECC RAM | market_value | market_value | market_value | market_value |
| Non-ECC RAM | salvage | market_value | salvage | market_value |

Example: DL380 Gen9 with Xeon V3 — CPU worth $0 for AI inference (will be pulled), but worth $75 for homelab.

`build_components.value_by_use_case` JSONB stores per-build per-use-case values:
```json
{"ai_inference": 0, "homelab": 75, "database": 40, "scraper": 60, "note": "xeon_e5_2650v2_will_be_pulled_for_ai"}
```

## Backfill Priority

1. All STEAL/INSANE listings (highest value — verify first)
2. All GOOD_DEAL listings
3. Everything else

Run as batch cron, 500 rows/transaction, no table locks. ~37K listings total.

## ILIKE Fix Query Migration

```sql
-- BEFORE (broken): ILIKE '%H100%' matches Corsair H100i
-- AFTER (correct):
SELECT b.id, b.listing_price, b.market_value, b.discount_pct
FROM builds b
JOIN build_components bc ON b.id = bc.build_id
JOIN products p ON bc.canonical_hash = p.canonical_hash
WHERE p.component_type = 'gpu'
  AND p.manufacturer IN ('nvidia', 'amd', 'intel')
  AND p.vram_gb >= 24
  AND p.condition != 'parts';
```
