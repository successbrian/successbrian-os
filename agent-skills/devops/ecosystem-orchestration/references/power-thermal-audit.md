# Power, Thermal & Infrastructure Audit — July 2026
> Gemini Round 5 findings. Reality check for 24/7 home lab deployment.

## Circuit Capacity: SAFE
- 15A circuit → 1,800W total → 1,440W continuous (NEC 80% rule)
- Our full fleet: ~350-410W = 25% capacity
- Room for 3x more clusters before second breaker needed
- No electrical upgrade required

## Individual Power Draw
| Device | Idle | Load | Notes |
|--------|------|------|-------|
| M6 Ultra | 8-12W | 35W | 35W TDP |
| EVO-X2 | ~15W | ~120W | Strix Halo |
| K11-Alpha | ~15W | ~65W | 8845HS |
| K11-Bravo | ~15W | ~65W | 8845HS |
| R730 (2x E5-2680 v4, 128GB) | ~100W | 250-350W | DUAL SOCKET — high base draw |
| Switch/Modem | ~15W | ~20W | Fanless SOHO |

**Key insight: R730 uses entire mini PC fleet power budget just to exist.** Mini PC fleet = 6x more efficient. R730 = TRAINING ONLY node — power on, run training, power off.

## Thermal Throttling Reality
- Mini PCs engineered for "burst" workloads, not sustained 24/7
- WILL throttle at ambient >25°C (77°F) after 72+ hours continuous
- Fix: $15 USB-powered laptop cooling pad under each unit
- Or: remove decorative side/top panels for passive airflow
- Stock cooling is for office work, not 24/7 LLM inference
- Expect 10-15% performance dip if ambient exceeds 25°C without mitigation

## Heat Output
- 400W draw = ~1,400 BTU/hr
- Equivalent to small space heater at 30% intensity
- Closed office: room temp rises 3-5°F
- Need floor vent or door crack for passive circulation
- Noticeable but manageable

## Network Switch: Fanless Required
**Top picks (all ~$120-150):**
- QNAP QSW-1108-8T-R2 — 8-port 2.5GbE, fanless, 24/7 rated
- TP-Link TL-SG108-M2 — 8-port 2.5GbE, fanless, popular
- D-Link DMS-108 — 8-port 2.5GbE, fanless, metal housing

**AVOID:** Enterprise/Cisco/Brocade 1U rackmount — 40mm jet-engine fans. SOHO lines only.

## UPS: 1500VA Line-Interactive (NOT Standby)
- 1500VA = ~900-1000W actual output
- 20-30 min runtime at 400W load
- Enough for graceful shutdown of Proxmox/storage
- Line-interactive (AVR) required — protects CPUs from voltage fluctuations
- DO NOT buy standby/offline UPS — no voltage regulation
- Cost: $200-350
- Avoid <1000VA — overload alarm on startup surge from multiple nodes

## Power Efficiency: Mini PC Fleet Wins
- R730 24/7: 250-350W × 24h × 365d × $0.12/kWh = $263-368/year
- Mini PC fleet 24/7: 140W × 24h × 365d × $0.12/kWh = $147/year
- Savings: ~$116-221/year with mini PCs
- Use R730 as TRAINING ONLY — power on, run, power off
