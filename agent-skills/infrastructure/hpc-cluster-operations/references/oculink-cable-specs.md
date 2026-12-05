# OCuLink Cable Specifications — 11U HPC Pod

**Source:** Gemini review + vendor datasheets
**Date:** 2026-09-18

---

## Critical Constraints

| Constraint | Reality |
|------------|---------|
| **Port on MACO** | SFF-8611 (OCuLink 1.0 / PCIe 4.0 x4) |
| **Max link width** | **PCIe 4.0 x4 only** — x8/x16 physically impossible |
| **Cable form factor** | **Flexible twinax only** for 0.5m runs |
| **Rigid cables** | Do not exist at 0.5m — rigid = right-angle adapter PCBs only |

---

## Validated Cable: Amphenol 10141823-0001LF

| Spec | Value |
|------|-------|
| **Manufacturer** | Amphenol ICC |
| **Part Number** | 10141823-0001LF |
| **Length** | 0.5m (19.7") |
| **Protocol** | PCIe 4.0 (16 GT/s) |
| **Lanes** | x4 (SFF-8611 to SFF-8611) |
| **Cable Type** | 30 AWG twinax, shielded |
| **Bend Radius** | 25mm minimum |
| **Operating Temp** | -40°C to +80°C |
| **Insertion Loss** | < 3 dB @ 8 GHz |
| **Return Loss** | > 10 dB @ 8 GHz |

### Alternates (if Amphenol unavailable)
| Vendor | Part Number | Notes |
|--------|-------------|-------|
| **JEYI** | JY-OCULINK-0.5M | Budget option, validate PCIe 4.0 x4 |
| **Molex** | 205340-0001 | Enterprise, higher cost |
| **Samtec** | OCL-050-04-F-T | Custom length available |

---

## Signal Integrity Limits

### PCIe 4.0 x4 @ 0.5m Twinax
- **Insertion loss budget:** ~3 dB @ 8 GHz (Nyquist for 16 GT/s)
- **0.5m twinax:** ~1.5-2 dB typical — **within budget with margin**
- **0.5m rigid PCB:** Not available — would exceed budget if existed
- **1.0m twinax:** ~3.5-4 dB — **marginal, not recommended**

### Why x8/x16 Fails
| Link Width | Lanes | Connector | Available on MACO? |
|------------|-------|-----------|-------------------|
| x4 | 4 | SFF-8611 | ✅ Yes |
| x8 | 8 | SFF-8644 (Mini SAS HD) | ❌ No — different connector |
| x16 | 16 | Dual SFF-8644 or custom | ❌ No |

**MACO chassis has single SFF-8611 cutout — physically limited to x4.**

---

## Cable Routing Rules

1. **No sharp bends** — maintain 25mm minimum bend radius
2. **No cable ties on signal portion** — use velcro straps only
3. **Separate from power cables** — minimum 50mm separation from ATX PSU cables
4. **Label both ends** — `maco-01 ↔ dock-1`, etc.
5. **Strain relief** — secure at both chassis ends, no tension on connector

---

## Testing Procedure

```bash
# Verify link width and speed on each MACO
lspci -vvv | grep -A5 "LnkCap:\|LnkSta:"

# Expected output:
# LnkCap: Port #0, Speed 16GT/s, Width x4
# LnkSta: Speed 16GT/s, Width x4

# If Width x2 or x1 → cable/connector issue
# If Speed 8GT/s → PCIe 3.0 fallback (BIOS/ASPM issue)
```

---

## Thermal Derating

| Ambient Temp | Max Length | Notes |
|--------------|------------|-------|
| 25°C | 0.5m | Standard |
| 45°C | 0.5m | Within spec (cable rated 80°C) |
| 60°C | 0.5m | Near limit — monitor for link flaps |
| >60°C | Not recommended | Add active cooling at cable path |

---

## Procurement

| Item | Qty | Unit Cost | Total | Vendor |
|------|-----|-----------|-------|--------|
| Amphenol 10141823-0001LF | 8 | ~$45 | ~$360 | DigiKey / Mouser / Amphenol direct |
| Velcro cable ties (roll) | 1 | ~$15 | ~$15 | Amazon |
| Cable labels | 1 pack | ~$10 | ~$10 | Amazon |

**Total cable budget: ~$385**