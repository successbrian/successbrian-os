# Infrastructure Requirements Specification — DealsDesk Pipeline Reference

**Created:** Jul 19, 2026  
**Source:** `infra_requirements.py` + `infra_sourcing_engine.py` + `grade_infra_local.py`

---

## Spec Registry: 12 Workloads, 55 Nodes Needed

| # | Workload | Nodes Needed | Spec Key | Budget |
|---|----------|--------------|----------|--------|
| 1 | AI Orchestration Node (Hermes + AnythingLLM + PostgreSQL) | 1 | `ai_node_995` | $200 |
| 2 | Dual-Socket X79 Compute (v1/v2 Xeons) | 4 | `x79_dual_socket` | $1,200 |
| 3 | AMD GPU Inference (7900 XTX / 780M) | 3 | `amd_gpu_inference` | $3,000 |
| 4 | NVIDIA GPU Inference (T4 / M40 / A2000) | 4 | `nvidia_gpu_inference` | $4,000 |
| 5 | PostgreSQL Primary (high RAM, fast NVMe) | 2 | `pg_primary` | $1,500 |
| 6 | PostgreSQL Replica | 2 | `pg_replica` | $800 |
| 7 | Qdrant Vector DB Node | 2 | `qdrant_node` | $1,200 |
| 8 | Redis Cache / Queue Node | 2 | `redis_node` | $600 |
| 9 | AnythingLLM Worker | 3 | `anythingllm_worker` | $1,500 |
| 10 | SearXNG Search Node | 2 | `searxng_node` | $800 |
| 11 | ComfyUI / Media Generation | 2 | `comfyui_node` | $2,500 |
| 12 | Scraper / Enrichment Worker | 8 | `scraper_worker` | $1,600 |
| 13 | Monitor / Alerting Node | 2 | `monitor_node` | $400 |
| 14 | Backup / Archive Node | 4 | `backup_node` | $1,600 |
| 15 | GPU Compute Cluster (multi-GPU) | 2 | `gpu_cluster` | $6,000 |

**Total Budget:** $23,100  
**Already Acquired:** 3 (2× HPE DL380p Gen8 E5-2680v2 128GB, 1× AMD M40)  
**Remaining:** 52 nodes

---

## Sourcing Engine: 72 Spec→Query Mappings

Each spec expands to 3-8 eBay search queries via SearXNG. Example mappings:

| Spec | Search Queries (sample) |
|------|-------------------------|
| `x79_dual_socket` | "dual xeon e5-2600 v2 motherboard", "x79 dual socket lga2011", "supermicro x9dri-f", "asus z9pe-d8 ws" |
| `nvidia_gpu_inference` | "tesla t4 16gb", "tesla m40 24gb", "rtx a2000 12gb", "quadro rtx 4000" |
| `amd_gpu_inference` | "radeon 7900 xtx 24gb", "radeon 780m mini pc", "rx 7900 xtx" |
| `pg_primary` | "dell r740xd 256gb ram", "hp dl380 gen10 256gb", "supermicro 2u 256gb nvme" |
| `scraper_worker` | "optiplex 7060 micro i5 8th gen 16gb", "elitedesk 800 g4 mini 16gb", "thinkcentre m720q tiny i5-8500t" |

**Total queries executed per sourcing run:** ~72  
**Results per query:** 5 (SearXNG default)  
**Candidates per run:** ~360 raw → ~134 deduped → pushed to grading queue

---

## Grader: Salvage Value Logic

**Base market value** from SearXNG median sold prices.

**Salvage bonuses (additive):**
- "no ram" / "no memory" / "without ram" → **+$75**
- "no ssd" / "no hdd" / "no storage" / "without drive" → **+$50**
- "no os" / "without os" / "no operating system" → **+$50**
- "parts only" / "for parts" / "as-is" → **+$100**

**Platform awareness:**
- X79/C602 = v1/v2 Xeons (LGA 2011) — **NOT compatible** with v3/v4
- X99/C612 = v3/v4 Xeons (LGA 2011-3) — **NOT compatible** with v1/v2
- Grader tags listings with platform mismatches

**Bulk pricing parser:**
Extracts quantities and unit prices from patterns like:
- "2@$11.86, 3@$10.46, 4+@$9.07"
- "Buy 2 for $11.86 each"
- "Lot of 4"

Uses best available unit price for grading.

---

## Pipeline Status Query

```sql
-- Pipeline overview
SELECT gq.status, COUNT(*), MIN(ml.price), MAX(ml.price), AVG(ml.price)::numeric(10,2)
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE ml.scraped_via = 'infra_sourcing'
GROUP BY gq.status;

-- Graded deals by tier
SELECT ml.deal_tier, COUNT(*), MIN(ml.discount_pct), MAX(ml.discount_pct), AVG(ml.discount_pct)::numeric(5,1)
FROM marketplace_listings ml
JOIN grading_queue gq ON ml.id = gq.listing_id
WHERE ml.scraped_via = 'infra_sourcing' AND ml.deal_tier IS NOT NULL
GROUP BY ml.deal_tier
ORDER BY CASE ml.deal_tier WHEN 'Insane' THEN 1 WHEN 'Steal' THEN 2 WHEN 'Excellent Deal' THEN 3 WHEN 'Deal' THEN 4 ELSE 5 END;
```

---

## Cron Integration

| Job ID | Name | Schedule | Script |
|--------|------|----------|--------|
| (auto) | dealsdesk-infra-sourcing | 0 */6 * * * | `infra_sourcing_engine.py` |
| (auto) | dealsdesk-grade-infra-local | 0 */6 * * * | `grade_infra_local.py` |
| (auto) | dealsdesk-infra-procurement-report | 0 8 * * * | `infra_requirements.py status` + SQL queries |

All jobs use `skills: ["dealsdesk-ecosystem"]` and `deliver: local`.

---

## Key Patterns for Future Sessions

1. **Spec-first sourcing** — never hunt without a spec. The spec defines the search queries.
2. **Local grading fallback** — when remote DB auth fails, grade against local `ecosystem_central` with SearXNG market lookups.
3. **Salvage-aware grading** — "no RAM" listings are often the best deals; grade them correctly.
4. **Platform matching** — X79 vs X99 mismatch = instant pass (or flag for parts-only).
5. **Report-driven decisions** — daily 8am report shows pipeline health + top 10 deals by discount %.