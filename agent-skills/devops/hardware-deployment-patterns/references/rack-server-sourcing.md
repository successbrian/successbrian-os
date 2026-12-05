# Hardware Deployment Patterns for Xeon E5 Fleet

## Pattern: Rack Server Discovery (Preferred)

**When:** Deploying 4+ Xeon systems for ecosystem needs

**Process:**
1. **Let DealsDesk source** — He has the eBay pipeline and pricing expertise
2. **Focus on rack form factor** — 1U/2U rackmount servers are more efficient
3. **Power planning** — 120V requires 2x 20A circuits per rack; 240V is more efficient

**Common successful builds:**
- Dell R720XD (2U, dual-socket, 256GB max)
- HP DL380e Gen8 (1U, dual-socket, 256GB max)
- Supermicro 2U twin-node (2x dual-socket in 2U)

**Why rackmount over tower:**
- Shared power distribution
- Better cooling airflow
- Cable management
- Professional deployment

## Pattern: Individual Tower Builds (Avoid)

**Only when:** No rack available, single system needed

**Issues:**
- Inefficient power usage
- More cable clutter
- Harder to scale
- Poor airflow management

## Power Planning

| Voltage | Circuits | Capacity | Best For |
|---------|----------|----------|----------|
| 120V | 2x 20A | ~3,000W | Small setups |
| 240V | 1x 30A | ~7,200W | Larger racks |

## Component Sourcing Priority

1. **Motherboard/server chassis** (eBay lots, Craigslist)
2. **DDR3 ECC RAM** (DealsDesk pricing, bulk lots)
3. **Storage** (SATA HDD for cache, existing SSDs for OS)
4. **PSUs** (if not included with chassis)

## Key Lesson

**Don't spec individual components until DealsDesk has sourced the chassis.** The server chassis determines:
- RAM compatibility (max capacity, supported speeds)
- PSU requirements (wattage, connector types)
- Expansion slots available
- Drive bay count