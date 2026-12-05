# Canonical Hash System — Product Fingerprinting for DealsDesk

**Status:** LIVE in ecosystem_central (Aug 30, 2026). Backfill complete (37,413 listings).
**Location:** `/home/successbrian/collab/dealsdesk-canonical-hash/`

## The Problem: ILIKE Substring Matching

| Token | Intended | Collides with |
|-------|----------|---------------|
| H100 | NVIDIA H100 80GB | Corsair H100i liquid cooler |
| B200 | NVIDIA B200 96GB | Cisco UCS B200 blade server |
| Xe3 | Intel Xe3P GPU | Dell OptiPlex XE3 desktop |

Verified: Aug 30 2026 — 31 false positives returned, 0 real datacenter GPUs.

## Architecture

### Hash Structure
```
key = hashlib.sha256('|'.join([
    component_type,   -- gpu | cpu | ram | storage | psu | cooling | chassis | accessory | ...
    manufacturer,     -- nvidia | intel | corsair | NULL for generics
    product_family,   -- tesla | xeon | vengeance | NULL
    model_detail,    -- rtx_4090 | e5_2650v2 | xeon_e5_26xx_generic
    vram_gb,         -- 24 | NULL (NULL for non-GPU)
    form_factor,     -- pciex16 | m2_2280 | dimm | NULL
    interface_,      -- pcie_3.0_x16 | nvme | ddr4 | NULL
    condition         -- new | used | parts | broken
]))
```
- `component_type` is FIRST element — H100 GPU ≠ H100i cooler always
- `vram_gb` separates same GPU model with different memory (M40 12GB ≠ M40 24GB)
- NULL serializes as `'?'` — no silent collisions from missing fields
- Generic fallbacks: `xeon_e5_26xx_generic`, `generic_gpu`, `generic_ddr4_server_16gb`

### Tables (live in ecosystem_central)

| Table | Purpose |
|-------|---------|
| `products` | Canonical product registry — the "scientific name" for each component type |
| `builds` | Combo listings with `intended_use_case` and `build_tier_by_use_case` JSONB |
| `build_components` | Components inside each build with `value_by_use_case` JSONB |
| `listing_hash_index` | Companion table (marketplace_listings is postgres-owned, can't ALTER) |
| `flip_items` | Individual specimen tracking — physical items with their own ID, lot, and flip lifecycle |

### Per-Use-Case Value Engine
```
AI_CPU_GENERATION_CUTOFF = 3   -- gen < 3 → $0 for AI inference
AI_VRAM_CUTOFF = 24            -- vram < 24 → $0 for AI inference
SALVAGE_VALUE = 5.0            -- non-ECC RAM salvage floor
```
- Gen < 3 CPU + AI = $0 (pull and recycle)
- VRAM < 24GB GPU + AI = $0
- Homelab = full market value for everything

### Component Order (build_components.component_order)
```
1=GPU  2=CPU  3=RAM  4=Mobo  5=PSU  6=Storage
7=Cooling  8=Networking  9=Cables  10=Chassis  11=Other
```

## Key Parser Bugs Fixed (Aug 30, 2026)

### 1. `\b` word boundary inside numbers breaks "16gb"
- **Symptom:** `re.findall(r'\b(\d{2,4})\b', 'corsair vengeance 16gb')` → `[]`
- **Cause:** `\b` between `6` and `g` fails (word→word, no boundary)
- **Fix:** `r'(\d{2,4}(?!\d))'` — negative lookahead, not word boundary

### 2. RAM "2x16GB" speed = numbers[-1], not numbers[1]
- **Symptom:** `speed = numbers[1]` picked "16" (per-stick) instead of 3600
- **Fix:** `speed = numbers[-1]` — speed is ALWAYS the last number in title

### 3. Cisco UCS regex captured space inside character class
- **Symptom:** `'ucs b200'` with space → invalid hash model detail
- **Fix:** `r'(ucs[bcs]?[- ]?(?:m?\d+[- ]?[a-z0-9]*))'` + `re.sub(r'[- ]', '_', ...)`

### 4. HP DL380 Gen 9 not recognized as server combo
- **Fix:** `detect_server_listing()` early path in `split_combo()` strips chassis and reattaches as fragment

### 5. Vengeance regex greedy `\w*` ate "16gb" as variant name
- **Symptom:** `'corsair vengeance 16gb'` → `vengeance_1_6gb_3000mhz2x`
- **Fix:** `r'(vengeance)\s+([a-z]*)\s+(\d{2,4})\s*gb'` — require space after brand name

## ILIKE → Hash Migration

```sql
-- Find datacenter GPU builds (replaces ILIKE '%H100%')
SELECT b.id, b.listing_price,
       p.model_detail, p.vram_gb, p.manufacturer
FROM builds b
JOIN build_components bc ON b.id = bc.build_id
JOIN products p ON bc.canonical_hash = p.canonical_hash
WHERE p.component_type = 'gpu'
  AND p.manufacturer IN ('nvidia', 'amd', 'intel')
  AND p.vram_gb >= 24
  AND p.condition != 'parts'
ORDER BY b.discount_pct DESC;

-- Per-use-case build value
SELECT SUM((value_by_use_case->>'ai_inference')::numeric)
FROM build_components WHERE build_id = $1;
```

## flip_items — Physical Specimen Tracking

Each physical piece gets its own ID, linked to its species via `canonical_hash`.

Schema:
```
flip_items
  id                  -- serial, the physical item's unique ID
  canonical_hash      -- FK to products — what species it is
  lot_id              -- which acquisition lot it came from
  flip_status         -- acquired | in_prep | ready_to_list | listed | sold
  flip_value          -- FMV from DealsDesk pricing engine (auto-populated)
  listing_price       -- what it's listed at on eBay
  listing_url         -- eBay URL once listed
  acquired_from       -- source of acquisition
  acquisition_cost    -- what we paid
  profit              -- flip_value - acquisition_cost
  notes               -- prep notes, condition details
```

products.flip_candidate = TRUE when excess to ecosystem builds (3-6 months ahead with no build planned).

## Status
- [x] Spec written
- [x] Schema migrated (Aug 30, 2026)
- [x] Title parser built and verified (20/20 tests pass)
- [x] Backfill 37K marketplace_listings — complete (Aug 30, 2026)
- [x] flip_items table created (Aug 30, 2026)
- [ ] FMV lookup — pull eBay sold comps via `sourcing_price_history` JOIN
