# Ecosystem Fleet Inventory — August 2026

## Active Nodes

| Machine | Hostname | Tailscale IP | Role | CPU | RAM | Storage | Status |
|---------|----------|-------------|------|-----|-----|---------|--------|
| K11-Alpha | k11-alpha | 100.118.53.47 | **Evacuating → pure inference** | Ryzen 9 8945HS (8C/16T) | 90GB DDR5 | 2TB NVMe (419GB free) | ACTIVE |
| K11-Bravo | - | - | **Pure inference** | Ryzen 9 8945HS (8C/16T) | 90GB DDR5 | 500GB NVMe | READY |
| Node-Zero | srv1485029 | 100.118.196.66 | A2A hub, SearXNG, Mavity | Hostinger VPS | ? | ? | ACTIVE |
| Laptop | laptop-7civ44bf | 100.92.32.11 | Brian's Windows laptop | ? | ? | ? | ACTIVE |

**⚠️ GPU Correction (Aug 10):** K11-Alpha and K11-Bravo have **Radeon 780M integrated graphics only** — NO discrete GPU. `lspci` shows only AMD Phoenix3. `ollama ps` shows 100% CPU. The RTX 3060 exists only in X11SSL-F (Node Echo) as a PCIe card. All K11 inference is CPU-only.

**⚠️ DL380 GPU Correction (Aug 12):** Brian confirmed: **both DL380 Gen8s have 2 GPUs each** (4 GPUs total). Previous inventory listed them as "Pending install" with NO GPU. They are NOT bare-bones — they are configured with dual GPUs + 128GB RAM each. GPU models UNKNOWN — need to identify exact models. These are the ONLY rack mount equipment. NO DL360s exist (Gen 9 or Gen 10).

## Deployed / Being Provisioned

| ID | Machine | Planned Role | CPU | RAM | Storage | OS | Status |
|----|---------|-------------|-----|-----|---------|----|--------|
| 8 | DL380 #1 | Postgres primary + AnythingLLM (excl. DealsDesk) | 2x E5-2670 V2 (20C/40T) | 128GB DDR3 ECC | 2x 1TB 7.2K SATA, P420 | Pending install | PENDING_INSTALL |
| 9 | DL380 #2 | Ollama inference (CPU, 70B models) | 2x E5-2670 V2 (20C/40T) | 128GB DDR3 ECC | 2x 1TB 7.2K SATA, P420 | Pending install | PENDING_INSTALL |
| 10 | Precision 3620 | DealsDesk monolith + Vera + commerce scrapers | Xeon E3-1220 V5 (4C/4T) | 16GB DDR4 2133MHz | 256GB Patriot SSD | Refurb, ready | READY |
| 11 | M700 Tiny | Scraper node (Waydroid + Playwright) | i3-6100T (2C/4T) | 12GB DDR4 | 256GB SSD | Need Ubuntu 26.04 | READY |
| 12 | K11-Bravo | Pure inference (Radeon 780M, CPU-only) | Ryzen 9 8945HS (8C/16T) | 90GB DDR5 | 500GB NVMe | Ready | READY |
| 13 | Z240 #1 | Oliabo Lead primary + edina + followup | i7-7700 (4C/8T) | 16GB DDR4 2400MHz | **MISSING** | Needs SSD | PENDING_DRIVE |
| 14 | Z240 #2 | Oliabo city scouts (20+ gateways) | i7-7700 (4C/8T) | 16GB DDR4 2400MHz | **MISSING** | Needs SSD | PENDING_DRIVE |

## Z240 SFF Confirmed Specs

- **Model:** HP Z240 SFF Workstation (2 units)
- **CPU:** Intel Core i7-7700, 3.6GHz, 4C/8T (Kaby Lake)
- **RAM:** 16GB DDR4 2400MHz (2x8GB)
- **GPU:** Integrated only
- **Disk:** MISSING — need SSDs
- **Missing:** Power cords, hard drives
- **Defects:** Minor scratches/scuffs, good condition overall
- **Role:** Z240 #1 = Oliabo Lead (primary enrichment + followup + email). Z240 #2 = 20+ Oliabo city gateways + real-estate + onetrade.

## DL380 Gen8 Confirmed Specs (UPDATED Aug 12)

- **Model:** HP ProLiant DL380p Gen8, 2U rackmount (2 units)
- **CPUs:** 2x E5-2670 V2 — 2.5GHz, 25MB SmartCache, 10-core each (20C/40T total per server)
- **RAM:** 128GB (16x 8GB 10600R DDR3 ECC Registered) **per server** — 256GB total
- **GPUs:** **2 GPUs per server (4 GPUs total)** — **MODELS UNKNOWN** — critical to identify
- **RAID:** P420 with 1GB cache + battery
- **Drives:** 2x 1TB 7.2K 6G 2.5" SATA per server (4x 1TB total), 6x blanks per server
- **PSU:** 2x 750W per server
- **Missing:** No bezel, rails, or power cords (server pull, minor abrasions)
- **Memory upgrade path:** Option A from DealsDesk — 16x 16GB DDR3 RDIMMs → 384GB total per server. $400-600.

**Status update (Aug 12):** These are NOT "Pending install" bare-bones units. They have dual GPUs + 128GB RAM each. They are the only rack mount equipment in the fleet. Need GPU model identification to size inference capacity.

## Precision 3620 Confirmed Specs

- **Model:** Dell Precision 3620 tower workstation
- **CPU:** Intel Xeon E3-1220 V5, 3.0GHz, 4C/4T
- **RAM:** 16GB DDR4 2133MHz
- **GPU:** Nvidia Quadro K420 or K620
- **Disk:** 256GB Patriot SSD
- **Source:** Refurbished, pulled from clean environment
- **Role:** Dedicated DealsDesk — all commerce assets consolidated here

## M700 Tiny Confirmed Specs

- **Model:** Lenovo ThinkCentre M700 Tiny (1L form factor)
- **CPU:** Intel i3-6100T, 3.2GHz, 2C/4T, 35W TDP
- **RAM:** 12GB DDR4 (likely 8+4)
- **Disk:** 256GB SSD
- **OS (arrived):** Windows 11 Pro → wipe for Ubuntu 26.04
- **WiFi:** Yes — placement flexibility
- **Role:** Dedicated scraper — Waydroid (Android) + Playwright (Chromium)
- **RAM budget:** 9.6GB loaded (tight — stagger workloads or cgroup caps)

## Node-Zero Commerce Scrapers (Aug 10 Enumerated)

SSH: `ssh -i ~/.ssh/altair_nodezero root@srv1485029.tail957751.ts.net`

| Service | Status | Path |
|---------|--------|------|
| mavity-deal-api.service | active | /root/dash/api_server.py (Flask, 39KB) |
| mavity-upload-api.service | active | /root/dash/upload_api.py |
| deal-analyzer.service | inactive | /root/vibecoder/vpsscripts/deal_analyzer.py |
| x-deal-scraper.service | inactive | /root/vibecoder/vpsscripts/x_deal_scraper.py |

Key scripts: ebay_scraper.py, craigslist_fullscan.py, craigslist_scout.py, computer_partout.py, android_fleet_controller.py
Database: /root/dash/deals.db (3MB SQLite)

**No Amazon, Walmart, or Wix scrapers found on node-zero.**

## Offline / Retired

| Machine | Tailscale IP | Last Seen | Notes |
|---------|-------------|-----------|-------|
| foxtrot4 | 100.74.113.109 | 53d ago | |
| foxtrot5 | 100.70.56.63 | 46d ago | |
| nc-ph-4291-1 | 100.114.127.17 | 47d ago | Gamma node |
| nc-ph-4291-2 | 100.113.67.94 | 30d ago | Gamma node |
| nc-ph-4291-3 | 100.95.91.29 | 27d ago | Gamma node |
| nc-ph-4291-4 | 100.70.114.14 | 13d ago | Gamma node |
| nc-ph-4291-5 | 100.127.180.67 | 16h ago | Gamma node |
| nc-ph-4291 | 100.89.176.27 | 41d ago | Gamma node — Epyc server |
| pixel-10-pro | 100.80.85.109 | 23d ago | Android |
| laptop742000 | 100.106.114.7 | 53d ago | |

## Postgres Database Inventory (K11, Aug 10 2026)

| Database | Size | Destination |
|----------|------|-------------|
| people_unified | 242 GB | DL380 #1 |
| ecosystem_central | 1.7 GB | DL380 #1 (minus DealsDesk tables → Precision 3620) |
| leads_db | 764 MB | DL380 #1 |
| lead_scraper | 520 MB | DL380 #1 |
| intel_hub_prod | 151 MB | DL380 #1 |
| llm_trainer | 44 MB | DL380 #1 |
| anythingllm | 13 MB | DL380 #1 (stale shadow — SQLite is live) |
| altair | 11 MB | DL380 #1 |
| sb_os | 10 MB | DL380 #1 |
| others (<10MB each) | ~50 MB | DL380 #1 |

## Planned Moves

| What | From | To | Priority |
|------|------|----|----------|
| All Postgres databases | K11-Alpha | DL380 #1 | TONIGHT |
| DealsDesk tables (ecosystem_central) | K11 | Precision 3620 | TONIGHT |
| DealsDesk AnythingLLM workspace #7 | K11 | Precision 3620 | TONIGHT |
| Node-zero commerce scrapers | Node-Zero | Precision 3620 | TONIGHT |
| Playwright scrapers | K11 | M700 Tiny | After M700 provisioned |
| Waydroid/Android scraping | New | M700 Tiny | After M700 provisioned |
| Ollama inference offload | K11 | DL380 #2 | After DL380 #2 provisioned |