# Used Server Buying Economics — Buy the Platform, Not the Parts (2026-09-11)

## Core economics (verified against live PicClick pricing)
- RAM and drives inside a used server are priced at FULL MARKET. A 64GB-DDR4 server
  runs ~$180 more than the same no-RAM server; bare 64GB DDR4 is ~$150-200. There is
  no discount to harvest.
- "Buy a loaded server to strip its RAM" is NOT cheaper. Buy bare RAM and bare drives.
- The "buy whole" savings are in the PLATFORM: chassis + motherboard + dual PSU +
  RAID controller + NIC + risers + cages + fans + cooling. These are expensive and
  finicky to buy piecemeal; a complete off-lease server bundles them at a discount
  with zero assembly risk.

## Bare price anchors (PicClick, 2026-09-11)
- 32GB DDR4 RDIMM: $130-160
- 64GB DDR4 LRDIMM: $245-350
- E5-2680 v4 CPU: $11-17 (CPUs are nearly free now)
- 2TB SAS 3.5" HDD: $14-28

## Playbook
1. Consolidate owned hardware first (free).
2. Buy COMPLETE servers already close to the target config (the platform is the discount).
3. Buy BARE RAM to top up (cheapest bare, generation-locked).
4. Buy BARE drives for storage.
5. Harvest RAM/drives only from a donor already owned — not as a buying strategy.

## Generation mapping (DDR3 vs DDR4 is the real axis)
- Gen8 (HP) / Dell 12G R720: E5-2600 v2, DDR3. AMD equiv: Opteron 6300 (skip).
- Gen9 / Dell 13G R730: E5-2600 v3/v4, DDR4. AMD: EPYC 7001 Naples.
- Gen10 / Dell 14G R740/R7525: Xeon Scalable 1st/2nd gen (Cascade Lake), DDR4,
  PCIe 3.0. AMD: EPYC 7002 Rome (PCIe 4.0).
- Gen10 Plus / Dell 15G: Xeon Ice Lake, DDR4. AMD: EPYC 7003 Milan.
- Next gen: Xeon Sapphire Rapids / EPYC 9004 Genoa, DDR5.

## EPYC 7xx2 (Rome) = the value sweet spot
- SP3 socket (single: H11SSL-i; dual: MZ32-AR0 / H11DSi / ROMED8-2T), DDR4-3200,
  PCIe 4.0, up to 64 cores.
- 64-core 7702/7742 are now cheap; more cores per dollar than any Intel Gen10.
- SP3 boards require REGISTERED ECC DDR4 (RDIMM/LRDIMM), NOT non-ECC UDIMM.
- Best fit: database (PCIe 4.0 NVMe + high RAM) and inference (high core count / lots of RAM).

## Chassis swap: HP/Dell = no, Supermicro = yes
- HP ProLiant + Dell PowerEdge: proprietary motherboard form factor, PSU, fans,
  backplane, front panel, iLO/iDRAC power handshake. A non-vendor board will NOT
  power on. Do NOT attempt the swap.
- Supermicro SSI-EEB/E-ATX: standard standoffs, ATX 24-pin + 8-pin EPS (2x EPS for
  dual-socket), PDB with standard outputs, 4-pin PWM fans, SFF-8087/8643 backplanes.
  EPYC boards drop in.
- Reusable candidates: Supermicro X9DR3-F boxes (SSI-EEB, DDR3) → swap the board for
  H11SSL-i / MZ32-AR0.
- Cost verdict: a board swap is cheaper ONLY if you already own RAM/drives/PSU/chassis;
  otherwise a complete used EPYC server is within ~10% and zero-risk.
