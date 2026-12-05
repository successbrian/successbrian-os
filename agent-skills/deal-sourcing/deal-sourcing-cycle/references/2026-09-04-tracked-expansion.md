# 2026-09-04 TRACKED List Expansion — Detail

## Before: 23 tracked items
All hardware categories, but narrow keyword coverage.

## After: 38 tracked items
Added 15 new entries focused on 4TB 2.5" SSDs and Gen 10 enterprise servers.

### New SSD entries (7 items):
| Name | Keywords | Max Price | Priority | Rationale |
|------|----------|-----------|----------|-----------|
| Samsung 870 EVO 4TB | samsung 870 evo 4tb, mz-77e4t0 | $250 | 1 | Best-selling consumer 4TB SATA — high demand |
| Samsung PM1643 4TB | samsung pm1643 4tb, pm1643 4tb sas | $300 | 1 | Enterprise SAS SSD — data center decommission |
| Intel D7-P4510 4TB | intel 4tb 2.5 ssd, d7-p4510 | $250 | 1 | Enterprise NVMe U.2 — server pulls |
| Micron 5300 4TB | micron 5300 4tb | $250 | 2 | Enterprise SATA — common in Dell/HP servers |
| Dell 4TB SSD extract | dell ssd 4tb 2.5, dell 4tb ssd | $200 | 2 | Extract from Dell server lots |
| HP 4TB SSD extract | hp 4tb ssd, hp 4tb solid state | $200 | 2 | Extract from HP server lots |
| Generic 4TB 2.5 SATA | 4tb 2.5 inch ssd, 4tb 2.5 sata ssd | $200 | 2 | Broad catch-all for unbranded 4TB drives |

### New Server entries (8 items):
| Name | Keywords | Max Price | Priority | Rationale |
|------|----------|-----------|----------|-----------|
| Dell R740 | dell r740, dell poweredge r740 | $150 | 1 | Gen 10 dual-socket — common data center refresh |
| Dell R640 | dell r640, dell poweredge r640 | $120 | 2 | Gen 10 1U — smaller refresh pool |
| Dell R730 | dell r730, dell poweredge r730 | $100 | 2 | Gen 9 — older but still usable |
| Dell R440 | dell r440, dell poweredge r440 | $80 | 2 | Gen 10 1U entry-level |
| HP DL360 G10 | hp dl360 g10, hp proliant dl360 g10 | $150 | 1 | Gen 10 — direct competitor to R740 |
| HP DL380 G10 | hp dl380 g10, hp proliant dl380 g10 | $150 | 2 | Gen 10 2U variant |
| HPE DL360 G9 | dl360 g9, dl360e g9, dl360p g9 | $80 | 2 | Gen 9 — older refresh |
| HPE DL380 G9 | dl380 g9, dl380e g9, dl380p g9 | $80 | 2 | Gen 9 2U variant |

## Verification
- Syntax check: PASSED (ast.parse on modified dealsdesk_agent.py)
- TRACKED count confirmed: 38 items
- Agent restarted: PID 6730
- Cycle #1 post-restart: 14 new finds, 42 total hits, snipe alerts for 870 EVO 4TB ($109.99) and Intel D7 ($190)

## Pitfall: Don't search "4tb 2.5 inch ssd" too broadly
Broad searches return enclosures, USB adapters, tray stickers, and I/O shields.
The BLOCKLIST catches these after results come back, but each blocked result
still burns API quota. Better to use targeted model-specific searches.
