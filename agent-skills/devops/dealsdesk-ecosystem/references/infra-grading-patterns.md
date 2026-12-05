# Infrastructure Grading Patterns — Reference (Jul 19, 2026)

## Salvage Value Adjustments

The `grade_infra_local.py` grader applies bonuses to `market_value` for incomplete listings:

| Missing Component | Bonus | Rationale |
|-------------------|-------|-----------|
| No RAM | +75 | DDR4 ECC 64GB ≈ $150-200; buyer must source |
| No storage | +50 | NVMe/SSD ≈ $50-100 |
| No OS | +50 | Time/license value |
| No heatsink | +25 | Server heatsinks $20-40 each |

**Implementation** (from `grade_infra_local.py`):
```python
def calculate_salvage_bonus(title: str) -> int:
    title_lower = title.lower()
    bonus = 0
    if 'no ram' in title_lower or 'without ram' in title_lower: bonus += 75
    if 'no ssd' in title_lower or 'no hdd' in title_lower or 'no storage' in title_lower: bonus += 50
    if 'no os' in title_lower or 'without os' in title_lower: bonus += 50
    if 'no heatsink' in title_lower or 'without heatsink' in title_lower: bonus += 25
    return bonus
```

## Platform Awareness

Grader distinguishes socket/platform generations:

| Platform | Socket | DDR | Xeon Gen | Example CPUs |
|----------|--------|-----|----------|--------------|
| X79 / C602 | LGA 2011 | DDR3 | v1 (Sandy Bridge-EP) / v2 (Ivy Bridge-EP) | E5-2650 v2, E5-2680 v2, E5-2697 v2 |
| X99 / C612 | LGA 2011-3 | DDR4 | v3 (Haswell-EP) / v4 (Broadwell-EP) | E5-2680 v3, E5-2680 v4, E5-2697 v4 |

**Critical**: X79 and X99 are **not cross-compatible**. Grader tags mismatches in `deal_flags`.

## Bulk Pricing Parser

Handles eBay tiered pricing format:
```
$13.95/ea (bulk: 2@$11.86, 3@$10.46, 4+@$9.07)
```
Parsed into `deal_flags.bulk_pricing` dict for per-unit valuation at different quantities.

## Manual Entry Support

Both `scraped_via` values are queried:
- `'infra_sourcing'` — auto-sourced by `infra_sourcing_engine.py`
- `'manual_infra_sourcing'` — manually added by Altair/Brian

Grading query:
```sql
WHERE ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing')
```

## Example: X99 Dual E5-2680 v4 (Jul 19)

| Field | Value |
|-------|-------|
| Listing | X99 Motherboard + 2× E5-2680 v4, open box, $139.79 shipped |
| Platform | X99 / C612, DDR4-2400, 80 PCIe lanes |
| CPUs | 2× 14C/28T, 2.4/3.3 GHz, 35MB L3 each |
| Market (SearXNG) | ~$220.71 |
| Discount | 36.7% |
| Tier | **Steal** |
| Grading notes | DDR4 bandwidth ~150 GB/s vs DDR3 ~60 GB/s — critical for LLM inference |

## Sourcing Query Mappings (72 total)

`infra_sourcing_engine.py` maps each `InfraSpec` to multiple eBay search queries:

| Spec Category | Example Queries |
|---------------|-----------------|
| X79 dual-socket | "X79 dual LGA2011 motherboard 2 cpu", "dual xeon E5-2600 v2 motherboard" |
| X99 dual-socket | "X99 dual LGA2011-3 motherboard", "dual xeon E5-2600 v4 motherboard" |
| DDR4 ECC RAM | "DDR4 ECC 32GB 2666 server", "DDR4 2400 ECC RDIMM 16GB lot" |
| Tesla T4 | "Tesla T4 16GB", "NVIDIA T4 inference GPU" |
| Radeon 780M mini | "Ryzen 780M mini PC", "8845HS barebone" |
| 10GbE NIC | "Intel X540-T2", "Intel X550-T2 10GbE" |

Each spec generates 3-8 queries covering model numbers, marketing names, and common misspellings.

## Pipeline Flow

```
infra_requirements.py (specs)
    ↓ defines 12 workloads, 55 nodes, $23.1k budget
infra_sourcing_engine.py (hunt)
    ↓ 72 queries → SearXNG → marketplace_listings (scraped_via='infra_sourcing')
    ↓ pushes to grading_queue
grade_infra_local.py (verify)
    ↓ SearXNG market lookup + salvage bonus + platform check
    → marketplace_listings.market_value, discount_pct, deal_tier
dealsdesk-infra-procurement-report (surface)
    ↓ daily 8am → top deals by discount %, gaps by workload
```

## Known Gaps (Tracked in infra_requirements.py status)

| Workload | Nodes Needed | Acquired | Gap |
|----------|--------------|----------|-----|
| X79 dual-socket build | 4 | 0 | Need 4× motherboard + CPU kits |
| AMD GPU inference | 3 | 0 | Need 780M/7900XTX/7900GRE |
| Tesla T4/M40 | 2 | 0 | Need T4 16GB or M40 24GB |
| Radeon 780M mini PC | 2 | 0 | Need 8845HS/8945HS barebones |
| PostgreSQL primary | 2 | 0 | Need DDR4 + NVMe + 10GbE |
| Qdrant vector node | 2 | 0 | Need 128GB+ RAM, NVMe |

## Files in This Session

| File | Location | Purpose |
|------|----------|---------|
| infra_requirements.py | `~/.hermes/profiles/dealsdesk/scripts/` | Spec registry |
| infra_sourcing_engine.py | `~/.hermes/profiles/dealsdesk/scripts/` | Sourcing engine |
| grade_infra_local.py | `~/.hermes/profiles/dealsdesk/scripts/` | Local grader |