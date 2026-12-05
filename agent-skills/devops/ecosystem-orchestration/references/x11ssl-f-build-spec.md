# X11SSL-F + E3-1230V6 Build Specification

## Motherboard
- **Model:** X11SSL-F (Supermicro)
- **Socket:** LGA 1151 v2 (Coffee Lake / Xeon E-series)
- **Chipset:** C246
- **Form Factor:** ATX (full-size, not micro-ATX)
- **RAM:** DDR4-2400 max, 4 DIMM slots, 64GB max
- **PCIe:** 3.0 x8/x8/x4 (top x16, bottom x16, M.2 x4)
- **IPMI/BMC:** AST2400 (included with -F version)
- **BIOS:** v3.0 supports E3-1230V6

## CPU
- **Model:** Xeon E3-1230V6
- **Cores/Threads:** 4C/8T
- **Base/Boost:** 3.5GHz / 3.9GHz
- **TDP:** 80W
- **Socket:** LGA 1151 v2
- **Note:** Non-K, locked multiplier. No integrated GPU (F suffix = no iGPU)

## RAM
- **Type:** DDR4-2400 ECC UDIMM
- **Max:** 64GB (4x16GB or 2x32GB)
- **Slots:** 4 DIMM slots
- **Note:** DDR4-2666 modules will downclock to 2400 on this board

## PSU
- **Minimum:** 400W 80+ Bronze
- **Recommended:** 500W 80+ Gold (headroom for future GPU add)
- **Connector:** Standard ATX 24-pin + 8-pin CPU

## Case
- **Type:** Full-size ATX tower (NOT mid-tower)
- **Reason:** X11SSL-F is an ATX motherboard — requires ATX case
- **Compatibility:** Mid-tower ATX cases work but verify clearance for the Supermicro board layout
- **Note:** The -F version (no iGPU) is the correct board for this build; non-F versions have iGPU that's unnecessary for a headless server

## Key Specs Summary
| Component | Spec |
|-----------|------|
| Motherboard | X11SSL-F (ATX, C246, DDR4-2400) |
| CPU | Xeon E3-1230V6 (4C/8T, 80W TDP) |
| RAM | DDR4-2400 ECC, 64GB max, 4 slots |
| PSU | 400W minimum, 500W recommended |
| Case | Full-size ATX tower |
| IPMI | AST2400 BMC (on -F version) |
| PCIe | 3.0 x8/x8/x4 |

## Common Pitfalls
- **Mid-tower assumption:** The X11SSL-F is ATX full-size. Do not assume mid-tower compatibility without verifying case clearance for the Supermicro board layout.
- **DDR4 speed mismatch:** DDR4-2666 modules will downclock to 2400 on this board. Buy DDR4-2400 to avoid confusion.
- **F vs non-F:** The -F suffix means no integrated GPU. For a headless server build, this is correct. For a workstation with display output, use the non-F version.
- **IPMI on -F only:** The AST2400 BMC is only on the -F version. If you need remote management, get the -F.