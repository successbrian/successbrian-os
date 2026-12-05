# Infrastructure Sourcing Pipeline — Reference

**Created:** Jul 19, 2026  
**Source Session:** DealsDesk infra_requirements.py + infra_sourcing_engine.py + grade_infra_local.py deployment

---

## Pipeline Architecture

```
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│ infra_requirements  │────▶│ infra_sourcing_engine│────▶│ marketplace_listings│
│   (spec registry)   │     │  (SearXNG queries)   │     │   + grading_queue   │
└─────────────────────┘     └──────────────────────┘     └──────────┬──────────┘
                                                                      │
                                                                      ▼
                                                         ┌─────────────────────┐
                                                         │ grade_infra_local   │
                                                         │ (SearXNG market +   │
                                                         │  salvage bonuses)   │
                                                         └──────────┬──────────┘
                                                                    │
                                                                    ▼
                                                         ┌─────────────────────┐
                                                         │ procurement report  │
                                                         │ (daily 8am, top     │
                                                         │  deals by tier)     │
                                                         └─────────────────────┘
```

---

## Component 1: Spec Registry (`infra_requirements.py`)

**Purpose:** Define what infrastructure we NEED, not what we happen to find.

**Key outputs:**
- 15 workloads (AI node, X79 dual-socket, GPU inference, PG primary/replica, Qdrant, Redis, AnythingLLM, SearXNG, ComfyUI, scrapers, monitor, backup, GPU cluster)
- 55 total nodes needed
- $23,100 budget
- 3 nodes already acquired (2× DL380p Gen8, 1× M40)
- 72 search queries mapped from specs

**Pattern:** Each `Spec` has:
```python
Spec(
    name="x79_dual_socket",
    workload="Dual-Socket X79 Compute (v1/v2 Xeons)",
    nodes_needed=4,
    budget_per_node=300,
    search_queries=[
        "dual xeon e5-2600 v2 motherboard",
        "x79 dual socket lga2011",
        "supermicro x9dri-f",
        ...
    ],
    required={"min_cpu_cores": 16, "min_ram_gb": 128, "platform": "x79_c602"}
)
```

---

## Component 2: Sourcing Engine (`infra_sourcing_engine.py`)

**Purpose:** Execute SearXNG searches for each query, normalize results, upsert to `marketplace_listings` with `scraped_via='infra_sourcing'`, enqueue to `grading_queue`.

**Key patterns:**
- **Rate limiting:** 1.5s delay between SearXNG requests
- **Deduping:** ON CONFLICT (source, source_id) upsert — uses `source_id = f"infra_{spec}_{hash(url)}"`
- **Priority queue:** All infra_sourcing items enqueued at priority=1 (highest)
- **Deal flags:** JSON stored with spec, workload, query, raw title/content for grading context

**Database schema dependency:** `marketplace_listings` needs unique constraint on (source, source_id) for ON CONFLICT to work. Current workaround: `INSERT ... ON CONFLICT DO UPDATE` fails without constraint — uses `EXISTS` check + separate INSERT/UPDATE (see script).

---

## Component 3: Local Grader (`grade_infra_local.py`)

**Purpose:** Grade infra_sourcing items when remote grader (DealsDesk canonical agent) has auth/connection issues.

**Market price lookup:** Queries SearXNG for `"{item} sold price ebay 2025"`, extracts median from snippets.

**Salvage bonuses (additive to market value):**
| Missing Component | Bonus | Rationale |
|-------------------|-------|-----------|
| no RAM / no memory | +$75 | DDR4 32GB ECC ≈ $70 |
| no SSD / no storage | +$50 | NVMe 512GB ≈ $35 |
| no HDD | +$25 | |
| no OS | +$15 | |
| no CPU | +$100 | |
| parts only / as-is | +$100 | |
| bulk lot / qty lot | +$25 | |

**Platform awareness:** Detects X79/C602 (v1/v2) vs X99/C612 (v3/v4) from title keywords. Mismatch = flag, not instant fail (could be parts).

**Bulk pricing parser:** Extracts unit prices from patterns like `2@$11.86, 3@$10.46, 4+@$9.07` or `Buy 2 for $11.86 each`.

**Grading tiers:**
- Insane: ≥80% discount
- Steal: 50-79%
- Excellent Deal: 30-49%
- Deal: 15-29%
- Fair: <15%

---

## Component 4: Procurement Report (Daily 8am)

**Query pattern:**
```sql
-- Pipeline status
SELECT gq.status, COUNT(*), MIN(ml.price), MAX(ml.price), AVG(ml.price)::numeric(10,2)
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE ml.scraped_via = 'infra_sourcing'
GROUP BY gq.status;

-- Graded by tier
SELECT ml.deal_tier, COUNT(*), MIN(ml.discount_pct), MAX(ml.discount_pct), AVG(ml.discount_pct)::numeric(5,1)
FROM marketplace_listings ml
JOIN grading_queue gq ON ml.id = gq.listing_id
WHERE ml.scraped_via = 'infra_sourcing' AND ml.deal_tier IS NOT NULL
GROUP BY ml.deal_tier
ORDER BY CASE ml.deal_tier WHEN 'Insane' THEN 1 WHEN 'Steal' THEN 2 WHEN 'Excellent Deal' THEN 3 WHEN 'Deal' THEN 4 ELSE 5 END;
```

**Output:** Telegram message with pipeline health + top 10 deals by discount%.

---

## Cron Jobs (Active)

| Job | Schedule | Script | Skill |
|-----|----------|--------|-------|
| dealsdesk-infra-sourcing | 0 */6 * * * (every 6h) | `infra_sourcing_engine.py` | dealsdesk-ecosystem |
| dealsdesk-grade-infra-local | 0 */6 * * * (every 6h) | `grade_infra_local.py` | dealsdesk-ecosystem |
| dealsdesk-infra-procurement-report | 0 8 * * * (daily 8am) | `infra_requirements.py status` + SQL | dealsdesk-ecosystem |

All use `deliver: local` (no Telegram spam — reports go to local cron output files).

---

## Key Lessons (Jul 19 Deployment)

1. **Spec-first sourcing works:** 134 candidates from 72 queries, 45 graded — all relevant to actual infra needs. No random junk.

2. **Local grader bypasses remote auth issues:** Canonical DealsDesk agent needs PostgreSQL TCP + trust auth; local grader connects as `successbrian` directly. Both write to same tables.

3. **Salvage bonuses are critical:** "No RAM" listings were grading Fair without bonuses — with +$75 they hit Insane/Steal. This matches real flip economics.

4. **Platform detection saves bad buys:** X79 (LGA 2011, DDR3) ≠ X99 (LGA 2011-3, DDR4). Grader tags mismatches so Brian doesn't buy wrong generation.

5. **Bulk pricing parser = real unit economics:** eBay listings often hide best price in "Buy 4+ at $X each" — extracting this changes tier assignment.

6. **Market lookup via SearXNG is brittle but functional:** Median from snippet regex works for common parts (Xeon E5-2680 v2 ≈ $40). Rare parts need manual lookup.

---

## Next Evolution (Not Yet Built)

- [ ] **Spec validation:** Auto-check acquired hardware against spec `required` fields (cores, RAM, platform)
- [ ] **Gap-driven sourcing:** Only run queries for specs with `remaining > 0` (already implemented)
- [ ] **Multi-source:** Add Craigslist, FB Marketplace, GovDeals scrapers for same specs
- [ ] **Auto-buy triggers:** If Insane tier + matches spec exactly → auto-alert Brian with "BUY NOW" link
- [ ] **Cost tracking:** Update `spec.acquired` with actual purchase prices, track budget burn
- [ ] **Shipping calculator:** Estimate freight for servers (DL380p ≈ $80-120 freight) in total cost