# K11-Alpha Evacuation Plan — Aug 10, 2026

## Node Inventory (14 machines)

| Node | CPU | RAM | Disk | Status | Assignment |
|------|-----|-----|------|--------|------------|
| dl380-1 | 2x E5-2670 V2 (40T) | 128GB DDR3 | 2x1TB HDD | PENDING_INSTALL | Postgres ALL + AnythingLLM |
| dl380-2 | 2x E5-2670 V2 (40T) | 128GB DDR3 | 2x1TB HDD | PENDING_INSTALL | Ollama 70B models |
| k11-alpha | Ryzen 9 8945HS | 90GB DDR5 | 2TB NVMe | ACTIVE | Ollama (post-evac) |
| k11-bravo | Ryzen 9 8945HS | 90GB DDR5 | 500GB NVMe | READY | Ollama |
| precision-3620 | Xeon E3-1220 V5 | 16GB DDR4 | 256GB SSD | READY | DealsDesk + Vera |
| m700-tiny | i3-6100T (4T) | 12GB DDR4 | 256GB SSD | READY | Playwright |
| z240-1 | i7-7700 (8T) | 16GB DDR4 | MISSING | PENDING_DRIVE | Oliabo Lead |
| z240-2 | i7-7700 (8T) | 16GB DDR4 | MISSING | PENDING_DRIVE | Enrichment + scouts |
| asus-prime-1 | i5-7600K (4T) | 16GB DDR4 | 256GB SSD | READY | Waydroid fleet |
| asus-prime-2 | i5-7600K (4T) | 16GB DDR4 | 256GB SSD | READY | Infrastructure |
| hp-prodesk-1 | i5-10500 (12T) | 8GB DDR4 | 512GB SSD | READY | TBD |
| hp-prodesk-2 | i5-10500 (12T) | 8GB DDR4 | 512GB SSD | READY | TBD |
| hp-prodesk-3 | i5-10500 (12T) | 8GB DDR4 | 512GB SSD | READY | TBD |
| optiplex-5050-1 | i5-7600 (4T) | 8GB DDR4 | MISSING | PENDING_DRIVE | TBD |
| optiplex-5050-2 | i5-7600 (4T) | 8GB DDR4 | MISSING | PENDING_DRIVE | TBD |

## Machines Needing Drives
- z240-1, z240-2: need SSDs + power cords
- optiplex-5050-1, optiplex-5050-2: need SSDs

## Machines Needing OS
- dl380-1, dl380-2: need Ubuntu 26.04 install

## Workloads Still on K11-Alpha (Post-Evacuation)
After all assigned moves, these remain on Alpha:
- Waydroid fleet (moving to asus-prime-1)
- Infrastructure services (moving to asus-prime-2)
- 84 cron jobs (to be redistributed)

## A2A Hub
- On Node-Zero (srv1485029 at 100.118.196.66:18087) — stays

## Key Decisions
- Redis dropped entirely — A2A handles all messaging
- inv_builds used as transitional node registry
- DL380 #2 repurposed from Proxmox to CPU inference when K11-Bravo arrived
- Both K11s have Radeon 780M integrated (no discrete GPU)
