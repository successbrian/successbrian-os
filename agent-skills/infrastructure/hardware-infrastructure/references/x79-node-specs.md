# X79 Board Node Specs — Canonical (Sep 19 2026)

## Nodes 1-4 (Chinese ATX boards on desk)
- Board: Supermicro X79 Dual LGA2011 (4 DIMM slots — VERIFIED BY BRIAN)
- Max RAM: 64GB (4x 16GB DDR3 ECC RDIMM) — NO 128GB upgrade
- CPU: 2x Xeon E5-2650 v2 (10c/20t each) — ON HAND
- GPU: 2x Tesla M40 24GB — NEED TO SOURCE (8 total for 4 boards)
- Storage: 1x 2TB M.2 NVMe per board — NEED TO SOURCE
- Chassis: 4U Rackmount — NEED TO SOURCE (4 total)
- PSU: 1200W 80+ Gold — NEED TO SOURCE (4 total)
- Power cable riser: 4 total — NEED TO SOURCE
- Rack: RACK-01, slots 5-8 (4U each = 16U)
- Cost per board: ~$569
- Total remaining (4 boards): ~$2,236

## Nodes 5-8 (Supermicro X9DR3-F — DIFFERENT hardware)
- Board: Supermicro X9DR3-F (8 DIMM slots — DIFFERENT from Nodes 1-4)
- Max RAM: 256GB (8x 32GB DDR3 ECC RDIMM)
- CPU: 2x Xeon E5-2650 v2
- GPU: 2x Tesla M40 24GB
- Rack: RACK-01, slots 21-33 (4U each = 16U)
- DO NOT MIX specs with Nodes 1-4

## Verification
- User correction Sep 19: Nodes 1-4 have 4 DIMM slots (not 8). RAM max 64GB (not 128GB).
- Prior notes in x79_cluster_build_plan and rack_slots incorrectly suggested 8 DIMM / 128GB for all boards.
- Fixed: x79_cluster_build_plan RAM note, rack_slots Nodes 1-4 notes.