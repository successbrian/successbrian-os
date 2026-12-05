# Infrastructure Ranking System Design — Jul 19, 2026

## Context
Aug 12 buying window: $800-1000 budget. Need a ranking layer on top of price-only grading to prioritize deals that actually serve our workloads.

## The Problem with Current Grading
- Only price-based: "Insane" = ≥40% below market, "Steal" = 25-39%
- Xeon E5-2680 v2 lots grade "Insane" at $12-35 but are DDR3/X79 — dead platform for inference
- No platform continuity bonus (buying 4× X79 boards should score higher than 4 different platforms)
- No power/thermal cost (DL380p = 400W idle vs Firebat mini-PC = 15W)
- No completeness factor (board+CPU+RAM kit > bare board)
- No strategic value (does this unblock a specific agent/revenue stream?)
- No risk adjustment (China seller, no returns, "open box" vs US seller with 30-day return)

## 7-Factor Ranking Framework (IMPLEMENTED)

| Factor | Weight | Description |
|--------|--------|-------------|
| **Workload Fit** | 30 | Directly serves P0/P1 workload? (LLM inference, embeddings, PG, Qdrant) — **Hard gate at 10/30** |
| **Platform Continuity** | 15 | Matches existing/ordered platform (X79, X99, AM5, LGA1151v2)? — socket + RAM match |
| **Completeness** | 10 | Ready to rack (CPU+RAM+board) vs parts hunting needed |
| **Power Efficiency** | 15 | Perf/W for target workload (TDP/core heuristic) |
| **Strategic Unblock** | 15 | Unblocks specific agent or revenue stream? (tags from `marketplace_listings.strategic_tags`) |
| **Risk Adjustment** | 10 | Seller reputation, return policy, shipping, DOA risk — China/no-return = -10 |
| **Resale/Option Value** | 5 | Can flip parts if workload changes? |

**Output:** `rank_score` (0-100), `recommendation` (BUY/HOLD/SKIP), `primary_workload`, `strategic_tags_matched`, `risk_flags`, `missing_components`, `est_total_cost`, `notes`

**Threshold-gated scoring:** Workload fit must hit ≥10/30 (DDR4+AVX2 minimum) else total score forced to 0. Total must hit ≥50 for BUY recommendation.

## Current Pipeline State (Jul 19 — IMPLEMENTED)

### Files Created
| File | Purpose |
|------|---------|
| `~/.hermes/profiles/dealsdesk/scripts/rank_infra.py` | `InfrastructureRanker` class with full parsing, scoring, DB integration (718 lines) |
| `~/.hermes/profiles/dealsdesk/scripts/weights.yaml` | Configurable weights, thresholds, fleet registry, strategic tag bonuses |
| `~/.hermes/profiles/dealsdesk/scripts/infra_rerank_listener.py` | PostgreSQL LISTEN/NOTIFY daemon for real-time re-ranking |
| `infra_rankings` table | `ecosystem_central` — listing_id PK/FK, score, breakdown JSONB, ranked_at |

### Database Schema
```sql
-- infra_rankings (created Jul 19)
CREATE TABLE infra_rankings (
    listing_id INTEGER PRIMARY KEY REFERENCES marketplace_listings(id),
    score NUMERIC(6,2) NOT NULL,
    recommendation TEXT NOT NULL,  -- BUY / HOLD / SKIP
    primary_workload TEXT,
    strategic_tags_matched TEXT[],
    risk_flags TEXT[],
    raw_breakdown JSONB NOT NULL,
    ranked_at TIMESTAMPTZ DEFAULT now()
);

-- owned_hardware (fleet tracking, created Jul 19)
CREATE TABLE owned_hardware (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,  -- server, gpu, cpu, ram, board, storage, network, accessory
    cpu_model TEXT, cpu_cores INT, cpu_threads INT, cpu_tdp INT, socket TEXT,
    ram_type TEXT, ram_gb INT,
    gpu_model TEXT, gpu_vram_gb INT, gpu_tdp INT,
    storage TEXT, network TEXT,
    workload_profile TEXT, location TEXT, status TEXT DEFAULT 'active',
    strategic_priority INTEGER DEFAULT 0,
    acquired_date DATE, notes TEXT,
    created_at TIMESTAMPTZ DEFAULT now(), updated_at TIMESTAMPTZ DEFAULT now()
);
-- Indexes on category, socket, cpu_model, gpu_model, strategic_priority
```

### Triggers — Real-Time Re-Rank
```sql
-- Function sends pg_notify on INSERT/UPDATE
CREATE FUNCTION trigger_infra_rerank() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    PERFORM pg_notify('infra_rerank', json_build_object(
        'table', TG_TABLE_NAME,
        'operation', TG_OP,
        'id', NEW.id,
        'category', NEW.category,
        'strategic_tags', NEW.strategic_tags
    )::text);
    RETURN NEW;
END $$;

-- Trigger on marketplace_listings
CREATE TRIGGER infra_rerank_listing
AFTER INSERT OR UPDATE ON marketplace_listings
FOR EACH ROW EXECUTE FUNCTION trigger_infra_rerank();

-- Trigger on owned_hardware
CREATE TRIGGER infra_rerank_owned
AFTER INSERT OR UPDATE ON owned_hardware
FOR EACH ROW EXECUTE FUNCTION trigger_infra_rerank();
```

### Listener Daemon
- `infra_rerank_listener.py` runs as `@reboot` cron job
- `LISTEN infra_rerank` → parses payload → runs `rank_infra.py --listing-id <id>`
- Verified working: INSERT listing 780195 (RTX A2000 12GB) → notification received → ranked in <2s

### Strategic Tags Applied (125 listings tagged)
| Tag | Count | Source |
|-----|-------|--------|
| `VERITON_GPU_UPGRADE` | 12 | RTX A2000 6GB for Veriton SFF |
| `B250_GPU_UPGRADE` | 12 | RTX A2000 6GB for B250 mining rigs |
| `VLLM_GPU_DEPLOY` | 3 | T4 16GB / A2000 12GB for vLLM |
| `X79_BOARD_DEPLOY` | 5 | X9DR3-F / X79 dual-socket boards |
| `X79_CPU_DEPLOY` | 13 | E5-26xx v2 CPUs |
| `X79_RAM_DEPLOY` | 22 | DDR3 ECC DIMMs for X79 |
| `NVME_BOOT_DEPLOY` | 18 | NVMe 256GB boot drives |
| `NETWORK_10GBE` | 12 | 10GbE NICs (Intel X540/X550) |
| `X99_PLATFORM_FRAGMENTATION_RISK` | 2 | X99 boards (DDR4, LGA2011-3, C612) |

### Ranking Results (44 ≥ 30 pts)
| Top Listings | Score | Rec | Workload |
|---|---|---|---|
| RTX A2000 12GB (test + real) | 91 | BUY | P0 GPU Inference |
| RTX A2000 6GB (Veriton/B250) | 91 | BUY | P0 GPU Inference |
| Tesla T4 16GB | 83 | BUY | P0 GPU Inference |
| X9DR3-F X79 boards | 68 | HOLD | General Compute |
| E5-2680v2 CPUs | 53 | HOLD | General Compute |
| NVMe 256GB | 50 | HOLD | P1 Vector DB/Archive |

### Cron Jobs Active
| Job | Schedule | Purpose |
|-----|----------|---------|
| `dealsdesk-infra-ranker` | `15,45 * * * *` | Periodic full re-rank of pending listings |
| `dealsdesk-infra-rerank-listener` | `@reboot` | Real-time LISTEN/NOTIFY daemon |

### Weights Configuration (`weights.yaml`)
```yaml
weights:
  workload_fit: 30
  platform_continuity: 15
  completeness: 10
  power_efficiency: 15
  strategic_unblock: 15
  risk_adjustment: 10
  resale_option: 5

thresholds:
  workload_fit_gate: 10  # hard gate: below this = score forced to 0
  total_buy: 50          # BUY if >= 50
  total_hold: 30         # HOLD if >= 30, else SKIP

fleet_registry:
  sockets: [LGA2011, LGA1151v2, LGA1151, LGA1700, AM4, AM5, SP3, FP8, sTR4, sTRX4, LGA3647, LGA4189]
  ram_generations: [DDR3, DDR4, DDR5]

strategic_tags:
  VERITON_GPU_UPGRADE: 15
  B250_GPU_UPGRADE: 15
  VLLM_GPU_DEPLOY: 15
  NVME_BOOT_DEPLOY: 10
  NETWORK_10GBE: 10
  X79_BOARD_DEPLOY: 15
  X79_CPU_DEPLOY: 15
  X79_RAM_DEPLOY: 10
  X99_PLATFORM_FRAGMENTATION_RISK: -15
  X79_FLEET_COMPLETION: 15
```

## Critical Bug Fixed This Session
**Grader filter:** `grade_infra_local.py` only queried `scraped_via = 'infra_sourcing'`. Manual entries with `scraped_via = 'manual_infra_sourcing'` were invisible to grader.

**Fix applied:** Updated WHERE clause to `scraped_via IN ('infra_sourcing', 'manual_infra_sourcing')`.

**Insert pattern for manual listings:**
```sql
INSERT INTO marketplace_listings (source, source_id, title, price, condition, category, city, url, scraped_via, status)
VALUES ('ebay', 'x99_dual_e5_2680v4_liulong', '...', 139.79, 'Open box', 'compute', 'Guangdong, China', '...', 'manual_infra_sourcing', 'active')
RETURNING id;

INSERT INTO grading_queue (listing_id, priority, status)
VALUES (<id>, 1, 'pending')
ON CONFLICT (listing_id) DO UPDATE SET status = 'pending', priority = 1;
```

## SearXNG Issues
- Endpoint: `http://100.118.196.66:8888/search?q={query}&format=json`
- Search requests timing out (exit -1) — market price lookups failing
- Need to debug connectivity or add fallback

## Hardware Inventory Source of Truth
**Database:** `leads_db` (PostgreSQL)
- `hardware_inventory`: 9 nodes tracked (K11-Alpha, 2× DL380p Gen8 inbound, 2× Vostro, Veriton SFF, 2× ASUS B250M-C, PNY 120GB SSD)
- `hardware_needs`: 24 active needs — 16GB DDR4 DIMMs are the bottleneck (6 needed), NVMe boot drives, RTX A2000 12GB GPUs (2), network infrastructure

## Workload Taxonomy (P0/P1/P2/P3)
| Tier | Workload | Hardware Needs |
|------|----------|----------------|
| P0 | Local LLM Inference (llama.cpp, vLLM) | DDR4/5, AVX2+, 24GB+ VRAM or 32+ CPU cores |
| P0 | Embedding Pipeline | Batch GPU or many CPU cores, fast NVMe |
| P1 | PostgreSQL Primary | 256GB+ RAM, low latency, NVMe |
| P1 | Qdrant Vector Search | 128GB+ RAM, fast NVMe, AVX2 |
| P2 | Scraper Fleet | Many low-power cores, 10GbE, IP rotation |
| P2 | Build/CI | GPU or many cores, fast storage |
| P3 | Monitoring/Logging | Low power, reliable |

## Budget Reality
- Monthly hardware budget: ~$2,000-3,000 (revenue-funded)
- Per-node target: $300-800 compute, $1,500 max GPU
- Fleet target: 8-12 nodes by end of 2026
- Power budget: ~3kW continuous

## Aug 12 Procurement Plan — Option A Committed (~$777)
| Item | Qty | Est. Cost | Purpose |
|------|-----|-----------|---------|
| RTX A2000 12GB | 1 | $450 | 2nd GPU for Veriton + B250 vLLM nodes |
| DDR4 16GB DIMMs | 6 | $150 | X79 fleet completion (22 DIMMs on order) |
| NVMe 256GB | 2 | $67 | Boot drives for new nodes |
| Network infra (10GbE, cables, switch ports) | - | $110 | Fleet networking |

## Deliverable Requested from Gemini → IMPLEMENTED
Python module `rank_infra.py` with:
- `InfrastructureRanker` class
- `rank_listing(listing_dict) -> RankResult` dataclass
- Configurable weights (YAML)
- CLI: `python3 rank_infra.py --listing-id 780191 --explain`
- Batch: `python3 rank_infra.py --all-pending --min-score 30`

## Integration Complete
1. ✅ `rank_infra.py` created and tested
2. ✅ `infra_rankings` table created and populated
3. ✅ `owned_hardware` table created with fleet data (7 test rows: 2× DL380p G8, B250 mining rig, Veriton SFF, 2× Vostro, RTX A2000)
4. ✅ Triggers on `marketplace_listings` + `owned_hardware` verified working
5. ✅ `infra_rerank_listener.py` daemon running
6. ✅ Cron jobs scheduled
7. ✅ 125 listings tagged with strategic_tags
8. ✅ 44 listings ranked ≥ 30, top 6 in BUY/HOLD territory

## Open Issues
- **openclaw-gateway SIGKILL** at ~19s intervals (4848+ restarts) — port conflict detection kills child, systemd restarts. Not OOM. `KillMode=control-group` + `Restart=always` creates loop. Fix: add `MemoryMax=2G`, `OOMScoreAdjust=-100`, or isolate with `systemd-run --scope`.
- **SearXNG timeouts** breaking market price lookups in grader
- **DEEPSEEK_KEY not set** — lyra_watchdog diagnose_failure will fail

## Next Steps
1. Fix openclaw-gateway stability
2. Set DEEPSEEK_KEY for lyra_watchdog
3. Execute Aug 12 procurement (Option A)
4. Document DL380p G8 bring-up as servers arrive
5. Verify Saturday deep-dive cron jobs execute and log to `altair.system_logs`