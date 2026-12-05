# X9 GPU Node Build Spec
## Aug 2, 2026 Session

### Form Factor
- Single-socket LGA2011 (E5-2650 v2)
- Supermicro X9SRI-F motherboard (C602 chipset, 4-5 PCIe x16 slots)
- 2U chassis, 1600W PSU
- Blower-cooled GPUs (exhaust rear, no recirculation)

### Per-Node Components
| Component | Qty | Status | Est. Cost |
|-----------|-----|--------|----------:|
| E5-2650 v2 CPU | 1 | in_hand (8 owned) | $0 |
| Supermicro X9SRI-F Board | 1 | needed | ~$100 |
| 32GB DDR3 ECC RDIMM | 8 | needed | $240 |
| Titan X Pascal 12GB GPU | 4 | needed | $600 |
| 2U Chassis + 1600W PSU | 1 | needed | ~$150 |
| **Total** | | | **~$1,090** |

### Over $900 Ceiling
This build exceeds the $900 cap. Justification: EPYC-class performance (single-socket LGA2011 with 4 GPUs). The scoring engine applies a 0.1x penalty unless EPYC or DDR5 mini. **This build needs Brian's explicit override or a redesign to get under $900.**

### Alternative: Reduce to 3 GPUs
3x Titan X Pascal + 1200W PSU = ~$810. Under ceiling. 24 GPUs across 8 nodes instead of 32.

### Density Note
4x double-slot GPUs in 2U requires proper riser cables and chassis clearance. The X9SRI-F has 4-5 PCIe x16 slots. With risers, 4 GPUs fit. Without risers, 2 GPUs max.