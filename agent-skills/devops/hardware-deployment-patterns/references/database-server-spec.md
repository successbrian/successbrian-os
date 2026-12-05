# PostgreSQL Production Server Spec
> For people_unified — the most critical database in the SuccessBrian ecosystem.
> Research date: Aug 1, 2026. Sources: agent training data, PicClick market reference.

## Requirements
- 2U rack, dual Xeon E5-2600 v4 or Xeon Scalable
- 128GB DDR4 ECC RDIMM minimum (256GB preferred), room for expansion
- NVMe support for PostgreSQL PGDATA (U.2 or PCIe adapter)
- Hardware RAID for OS/WAL drives
- Dual redundant PSUs, IPMI/iDRAC/iLO
- DDR4 platform (NOT DDR3)

## #1 Pick: Dell PowerEdge R730xd (24-bay SFF)

| Component | Spec |
|-----------|------|
| CPUs | 2x Xeon E5-2680 v4 (14C/28T each, 2.4GHz) |
| RAM | 256GB DDR4 ECC RDIMM (24 slots, 12 free — 1.5TB max) |
| Chassis | 2U, 24-bay SFF (2.5") + 2x rear flex-bay |
| NVMe | Native U.2 on front backplane (up to 4 drives) |
| RAID | PERC H730P 2GB cache |
| PSU | Dual 750W Platinum redundant |
| Remote | iDRAC8 Enterprise |
| Network | 4x 1GbE Broadcom 5720 |

**Estimated cost:** $699 + $75 shipping + $50 rails + $20 bezel = ~$844 delivered

### Storage Layout
| Layer | Drives | Purpose |
|-------|--------|---------|
| NVMe U.2 | 2x Intel P4510 2TB (~$140-200/ea) | PostgreSQL PGDATA (software RAID 1 or ZFS mirror) |
| SATA SSD | 2x Intel S4610 480GB (~$40-65/ea) | OS + PostgreSQL WAL (hardware RAID 1 on PERC) |
| SATA SSD | 1x 480GB (optional) | pgBackRest backups, staging |

**All-in: ~$1,250-1,450**

### Why R730xd over alternatives
- Best NVMe support at this price — native U.2 backplane, no PCIe adapters
- 24-bay chassis — dedicated drives for OS, WAL, data, backups
- 12 open DIMM slots — double RAM without replacing anything
- H730P RAID controller — best-in-class for the OS/WAL pair
- iDRAC8 Enterprise — full remote management, never touch the machine

## Alternatives

| Rank | Model | Delivered Price | Best For |
|------|-------|----------------:|----------|
| #2 | Dell R740 (8/16-bay) | ~$1,264 (128GB) | Premium — Xeon Scalable, DDR4-2666, iDRAC9 |
| #3 | HP DL380 Gen9 (12-bay) | ~$849-859 (256GB) | HP alternative — great iLO4, often cheaper |
| #4 | Dell R730 (8-bay) | ~$753 (256GB) | Budget — limited bays, needs PCIe NVMe adapters |
| #5 | Supermicro 6028U (12-bay LFF) | ~$714 (128GB) | Max flexibility — tons of PCIe, no vendor lock-in |

## eBay Search Strings
Copy-paste exactly:
1. `Dell R730xd 256GB DDR4`
2. `Dell R740 128GB DDR4`
3. `DL380 Gen9 128GB DDR4`

Filter: Condition=Used or Seller Refurbished, Buy It Now, sort Price+Shipping lowest.

## Trusted Sellers
TechMikeNY (99.9%, 50K+), SaveMyServer (99.8%, 30K+), ServerSupply (99.7%, 20K+), 
PCSP (99.8%, 40K+), UnixSurplus (99.6%, 15K+), GarlandComputer (99.5%, 10K+),
TheServerStore (99.7%, 25K+)

## RAID Notes
- H730P for OS/WAL: hardware RAID 1, 2GB cache — excellent
- NVMe data drives: software RAID (Linux MD or ZFS mirror) — hardware NVMe RAID is expensive/rare
- AVOID: PERC H330 (no cache), P840ar (overkill)
