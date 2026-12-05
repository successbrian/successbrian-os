---
name: rack-server-deployment
description: "Deploying Xeon E5-2650 v2 systems in rack form factor for ecosystem compute"
version: 1.0.0
author: Altair / SuccessBrianOS
tags: [hardware, servers, rack, dealsdesk, xeon, e5-2650]
---

# Rack Server Deployment for Xeon Fleet

## Decision: Rack Server Discovery

**For 4x dual-socket Xeon E5-2650 v2 builds:**
- **Preferred approach:** Let DealsDesk source complete rack servers (Dell R720XD, HP DL380e Gen8)
- **Why:** More efficient than tower builds, shared power/cooling, professional deployment

## Key Pattern

**Don't spec individual components until chassis is sourced.** The server chassis determines:
- Max RAM capacity (256GB for X79 boards)
- RAM speed compatibility (DDR3 ECC 1600MHz)
- PSU requirements (wattage, connector types)
- Drive bay count and form factor

## Power Planning for 120V

| Configuration | Circuits | Capacity |
|---------------|----------|----------|
| 1 rack (4 servers) | 2x 20A | ~3,000W |
| 2 racks | 4x 20A | ~6,000W |

## Sourcing Priority

1. Server chassis (eBay lots, Craigslist)
2. DDR3 ECC RAM (DealsDesk has pricing pipeline)
3. Storage (use existing 128GB M.2 SSDs for boot)
4. HDDs for model cache (1TB SATA)

## Reference File

See `references/rack-server-sourcing.md` for detailed eBay patterns and successful builds.