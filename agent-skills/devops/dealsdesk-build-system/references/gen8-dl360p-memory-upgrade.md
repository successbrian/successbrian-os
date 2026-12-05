# Gen 8 DL360p Memory Upgrade Strategy — Option A

**Authority:** DealsDesk Build System — Enforced by `dealsdesk_gen8_memory_strategy.py`

---

## Executive Summary

**Option A is the ONLY approved memory upgrade path for Gen 8 DL360p systems.**

| Parameter | Value |
|-----------|-------|
| **Target Capacity** | 384 GB total (192 GB per CPU) |
| **DIMM Type** | 16 GB DDR3-1600/1866 ECC RDIMM (2Rx4 or 2Rx8, 1.35V) |
| **Quantity** | 16 total (8 per CPU, 2 per channel) |
| **Rank/Channel** | 6 (2 ranks headroom from 8 max) |
| **Cost** | $400–600 total ($25–38/stick) |
| **Slots Used** | All 24 slots (12 per CPU) |

---

## Hardware Constraints (Gen 8 DL360p)

| Parameter | Limit |
|-----------|-------|
| CPUs | 2 × Xeon E5-2650 v2 (Ivy Bridge-EP) |
| Channels/CPU | 4 |
| Slots/Channel | 3 |
| Max Ranks/Channel | 8 (hardware limit) |
| Safe Rank Target | 6 (Option A target) |
| DIMM Type | DDR3 RDIMM only |

---

## Rank Math (Why Option A Works)

### Current State (256 GB = 16×16 GB)
- 16 GB DDR3 RDIMM = 2 ranks (2Rx4/2Rx8)
- 16 DIMMs / 4 channels = 4 DIMMs/channel → 4 × 2R = **8 ranks/channel** (at limit!)

### Option A Upgrade (Add 8×16 GB per CPU)
- Add 8 DIMMs per CPU = 2 per channel
- Added ranks: 2 DIMMs × 2 ranks = **+4 ranks/channel**
- **Final: 6 ranks/channel** (2 headroom from 8 max) ✅

### Why 32 GB DIMMs Fail
- 32 GB DDR3 RDIMM = 4 ranks (4Rx4)
- Adding even 1×32 GB per channel = +4 ranks → 8+ ranks = **EXCEEDS LIMIT** ❌

---

## Validated Configurations

### ✅ APPROVED: Option A (8×16 GB per CPU)
- 8 empty slots/CPU (2 per channel) → Add 8×16 GB
- Final: 6 ranks/channel, 384 GB total
- **ALWAYS APPROVED**

### ❌ BLOCKED: Insufficient Slots
- < 8 empty slots/CPU → Cannot add 8 DIMMs
- Example: 4 empty slots/CPU (1 per channel) → BLOCKED

### ❌ BLOCKED: Rank Limit Exceeded
- Existing 32 GB DIMMs (4R) + Option A → >8 ranks/channel
- Any config exceeding 8 ranks/channel → BLOCKED

---

## Implementation Files

| File | Purpose |
|------|---------|
| `scripts/dealsdesk_gen8_memory_strategy.py` | Core validation & upgrade logic |
| `scripts/verify_option_a.py` | Ad-hoc verification script |

---

## Integration with DealsDesk

### Database Tables (ecosystem_central)
- `dealsdesk.builds` — Track Gen 8 builds
- `dealsdesk.build_items` — DIMM line items
- `altair.knowledge_bridge` — Alerts & huddle intelligence

### Key Tables for Memory Upgrades
```sql
-- Check build RAM status
SELECT b.name, b.ram_goal, b.status,
       COUNT(bi.id) as dimm_count,
       SUM(bi.capacity_gb) as ram_gb
FROM dealsdesk.builds b
LEFT JOIN dealsdesk.build_items bi ON bi.build_id = b.id AND bi.component_name ILIKE '%DDR3%'
WHERE b.model ILIKE '%DL360p%Gen8%'
GROUP BY b.id;
```

### Knowledge Bridge Alerts
```sql
-- Auto-alerts for stuck MSV detected by enrichment monolith
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('enrichment-monolith', 'altair', 'MSV Stuck Alert', 
        'Cycle {cycle}: {reasons}', 'important');
```

---

## Purchase Order Template

```json
{
  "system_id": "DL360p-G8-001",
  "strategy": "Option A",
  "items": [{
    "description": "16GB DDR3-1600/1866 ECC RDIMM (2Rx4/2Rx8, 1.35V)",
    "quantity": 16,
    "unit_cost_usd": {"min": 25, "max": 38},
    "total_cost_usd": {"min": 400, "max": 600}
  }],
  "installation_notes": [
    "Install 2 DIMMs per channel (8 per CPU, 16 total)",
    "Populate farthest slot first (Slot 3 → Slot 2 → Slot 1)",
    "Ensure identical population across CPU0 and CPU1 channels",
    "Verify 6 ranks/channel post-install"
  ],
  "expected_result": "384GB per system (384GB total)"
}
```

---

## Installation Procedure

1. **Power down & unplug** both systems
2. **Open chassis** — access DIMM slots
3. **Per CPU, per channel** (4 channels × 2 CPUs = 8 channels):
   - Slot 3 (farthest) → New 16 GB DDR3-1600/1866 RDIMM
   - Slot 2 → New 16 GB DDR3-1600/1866 RDIMM
   - Slot 1 (closest) → Existing 16 GB DDR3
4. **Verify identical population** CPU0 vs CPU1
5. **Power on** → BIOS should show 384 GB, 6 ranks/channel
6. **Run verification** — `python3 verify_ranks.py`

---

## Common Pitfalls (Do Not Do)

| ❌ Mistake | Consequence |
|------------|-------------|
| Adding 32 GB DIMMs | Exceeds 8 ranks/channel → won't POST |
| Mixing 16 GB + 32 GB in same channel | Rank count exceeds 8 |
| Uneven population CPU0 vs CPU1 | NUMA imbalance, instability |
| Skipping rank verification | Silent corruption risk |
| Using non-RDIMM (UDIMM) | Won't work in Gen 8 |

---

## Related Documentation

- `references/decision-engine-scoring.md` — Business rules in code, not notes
- `references/x9-gpu-node.md` — GPU node build specs (different platform)
- `references/pipeline-grading-connection.md` — Pipeline → deal_pipeline wiring

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| 2026-08-09 | Created — Option A enforcement for Gen 8 DL360p | Altair |
| 2026-08-09 | Verified — All 5 test cases pass | Altair |

---

*This document is the canonical reference for Gen 8 DL360p memory upgrades. Enforced by `dealsdesk_gen8_memory_strategy.py`.*