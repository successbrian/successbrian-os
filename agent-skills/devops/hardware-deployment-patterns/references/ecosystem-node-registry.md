# Ecosystem Node Registry via inv_builds

**Pattern:** Track all ecosystem nodes using `ecosystem_central.public.inv_builds` with `is_active_utility=true` and `build_stage='DEPLOYED'`.

## Why inv_builds

DealsDesk analysis (Aug 2026): "It's ~70% there. For managing 20+ nodes long-term, a dedicated ecosystem_nodes table with proper columns (hostname, IP, OS, RAM, CPU, GPU, assigned_agent, status) would be cleaner. But inv_builds works for now."

## Key Columns

| Column | Usage |
|--------|-------|
| `build_name` | Machine hostname (dl380-1, m700-tiny, k11-bravo) |
| `status` | `PENDING_INSTALL`, `READY`, `ACTIVE`, `DECOMMISSIONED` |
| `build_stage` | Always `'DEPLOYED'` for ecosystem nodes |
| `is_active_utility` | `true` |
| `spec_json` | CPU, RAM, disk, GPU, NIC, PSU, form factor, model |
| `assigned_workloads` | JSONB array of `{workload, note, models, components, source, target}` |
| `notes` | Freeform migration/planning context |

## Workload JSONB Pattern

```json
[
  {
    "workload": "postgresql_primary",
    "dbs": ["people_unified", "leads_db"],
    "target": "2026-08-10"
  },
  {
    "workload": "anythingllm_server",
    "exclude_workspaces": ["dealsdesk"],
    "target": "2026-08-10"
  }
]
```

## Current Fleet (Aug 10, 2026)

| ID | Name | Status | CPU | RAM | Workloads |
|----|------|--------|-----|-----|-----------|
| 8 | dl380-1 | PENDING_INSTALL | 2x E5-2670 V2 (40T) | 128GB DDR3 | Postgres primary + AnythingLLM (excl DealsDesk) |
| 9 | dl380-2 | PENDING_INSTALL | 2x E5-2670 V2 (40T) | 128GB DDR3 | Ollama CPU inference — Shakespeare 70B |
| 10 | precision-3620 | READY | Xeon E3 V5 (4C) | 16GB DDR4 | DealsDesk monolith + commerce scrapers |
| 11 | m700-tiny | READY | i3-6100T (2C/4T) | 12GB DDR4 | Playwright + Waydroid scraper |
| 12 | k11-alpha | ACTIVE | Ryzen 9 8945HS (16T) | 90GB DDR5 | Ollama + agents (post-migration, lightened) |
| 13 | k11-bravo | READY | Ryzen 9 8945HS (16T) | 90GB DDR5 | AI inference (same specs as Alpha, 500GB NVMe) |

## Migration Plan

**From K11-Alpha → DL380 #1:** people_unified (242GB), ecosystem_central (1.7GB), leads_db (764MB), lead_scraper, intel_hub_prod, llm_trainer, all other PG DBs. AnythingLLM server (excl workspace #7).

**From K11-Alpha → Precision 3620:** DealsDesk tables from ecosystem_central, AnythingLLM workspace #7 (106 docs), /home/dealsdesk/ scripts, deal_api.py, dealsdesk-agent, redis-bridge.

**From Node-Zero → Precision 3620:** mavity-deal-api.service, /root/dash/ (Craigslist, Android fleet), /root/vibecoder/vpsscripts/ (x_deal_scraper, deal_analyzer, ebay_image_analyzer), eBay scraper scripts, deals.db (3MB SQLite). SSH via `root@srv1485029.tail957751.ts.net` with `~/.ssh/altair_nodezero` key.

## K11 GPU Reality (Aug 2026)

**Both K11-Alpha and K11-Bravo: Radeon 780M integrated graphics only.** No discrete GPU. Ollama runs 100% CPU. Do not assume GPU acceleration — verify with `lspci | grep -i vga` and `ollama ps`.

## Known Gaps

- No dedicated `ecosystem_nodes` table — inv_builds works for now
- No IP/hostname/OS columns — stuffed in notes or spec_json
- No workload→node FK — assigned_workloads is freeform JSONB
- No RAM/CPU as first-class columns — buried in spec_json
