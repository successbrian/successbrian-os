# DealsDesk Infrastructure Ranker (`rank_infra.py`)

Threshold-gated weighted scorer that prioritizes `infra_sourcing` eBay listings for hardware procurement. Lives in `/home/successbrian/.hermes/profiles/dealsdesk/scripts/`.

## Run

```bash
cd /home/successbrian/.hermes/profiles/dealsdesk/scripts
python3 rank_infra.py --all-pending --min-score 30
```

## Data flow

- Source: `marketplace_listings` WHERE `scraped_via = 'infra_sourcing'`.
- Output: `infra_rankings` (PK = `listing_id`; `score`, `recommendation` BUY/HOLD/SKIP, `rationale`, per-factor scores, `missing_components`, `strategic_tags_matched`, `risk_flags`, `est_total_cost`, `primary_workload`).
- Config: `weights.yaml` (same dir).
- Postgres trigger `infra_rerank_listing` auto-re-ranks a listing on insert/update.

## Scoring model (`weights.yaml`)

| Factor | Points |
|---|---|
| workload_fit | 30 |
| platform_continuity | 15 |
| power_efficiency | 15 |
| strategic_unblock | 15 |
| risk_adjustment | 10 |
| completeness | 10 |
| resale_option_value | 5 |

Gates: `min_workload_fit` 10, `min_total_score` 50 (below → SKIP).

`fleet_registry`:
- sockets: LGA2011, LGA1151v2, LGA1151, FP8, SP3
- ram_types: DDR3, DDR4, DDR5
- platforms: X79_C606, C236, B250, RDNA3_iGPU

## KNOWN BUG — `VLLM_GPU_DEPLOY` continuity bonus never fires

In `_score_platform_continuity`, the GPU strategic-tag branch:

```python
elif 'VLLM' in tag and any('server' in p.lower() for p in self.fleet_registry['platforms']):
    score += 5
```

No `fleet_registry.platforms` entry contains the literal string "server", and Brian's 2x DL380 Gen8 rack servers (LGA2011 / C602) are NOT registered. Result: the +5 continuity bonus for server-fleet vLLM GPUs (e.g. Tesla T4 16GB, matched to `VLLM_GPU_DEPLOY`) silently never fires.

Observed (Aug 14 2026 run): Tesla T4 16GB scored continuity 0.0 vs RTX A2000's 8.0 (via `VERITON_GPU_UPGRADE`), so the 11 T4s landed at 83 instead of ~88 — despite being the best VRAM/$ for vLLM (16GB @ 70W = 4.4W/GB, right at the power target).

Fix: add DL380 Gen8 (C602) to `fleet_registry.platforms` AND correct the guard to match the actual server chipset rather than the "server" substring. Re-run the ranker after patching.

## GPU TDP map (`_estimate_gpu_tdp`)

RTX A2000 6/12GB = 70W · Tesla T4 16GB = 70W · Tesla M40 24GB = 250W · RTX A3000 = 70W · RTX A4000 = 140W · RTX A5000 = 230W.

## Reference run (Aug 14 2026)

121 scanned → 45 ranked ≥30 → 18 BUY / 11 HOLD / 16 SKIP. All 18 BUY were NVIDIA datacenter GPUs: 7x RTX A2000 @ 91.0 (`VERITON_GPU_UPGRADE`), 11x Tesla T4 16GB @ 83.0 (`VLLM_GPU_DEPLOY`), $320–$475, ~31% discounts (tier "Dropped").

## Readable BUY report (join)

```sql
SELECT r.listing_id, r.score, r.recommendation, r.primary_workload, r.est_total_cost, r.risk_flags, l.title
FROM infra_rankings r JOIN marketplace_listings l ON l.id = r.listing_id
WHERE r.recommendation = 'BUY' ORDER BY r.score DESC, r.est_total_cost ASC;
```

## VRAM-tier blind spot (distinct from the continuity bug; Aug 20 2026)

`workload_fit_score` does not differentiate VRAM tier within a GPU model — every RTX A2000 scores 91.0 whether 6GB or 12GB. For P0 vLLM inference:
- 6GB A2000 is a trap above ~$350 (a $499 6GB card scored 91.0, same as a 12GB at $388).
- 12GB A2000 in the $388–$475 band = true value.
- Tesla T4 16GB ~$400 remains best $/GB for inference (flag "Untested" listings for risk-adjust).

Manual VRAM-tier discrimination is required when reading the BUY list; consider a VRAM-tier modifier on `workload_fit_score` so 6/12/16GB don't all land at 91.0.

## Non-English condition strings slip the broken-hardware gate (Aug 22 2026)

`_extract_condition` matches only English tokens (`for parts`, `broken`, `not working`, `as-is`, …). A listing with raw `condition = "Per parti di ricambio o non funzionante"` (Italian: parts / non-working) was NOT caught, so it skipped the `condition == 'broken'` hard gate and scored normally (SKIP @ 40 instead of gated score 0). Fix: add i18n keywords, or normalize the DB `condition` column to an enum (new/used/refurbished/open_box/broken) before scoring.

## Duplicate source listings (Aug 22 2026)

Same dual-socket X79/C602 board @ $69.99 appeared 3× (ids 780069, 792828, 792829) with distinct ids from `infra_sourcing`. Scraper dedup on `(title+price)` appears missing for this source — worth checking before trusting BUY/HOLD counts.

## Verify a run actually persisted

The ranker prints "Results saved to infra_rankings table" regardless of whether the upsert succeeded. Confirm with:

```sql
SELECT count(*) FILTER (WHERE ranked_at > now()-interval '5 minutes'), max(ranked_at)
FROM infra_rankings;
```

## Reference run (Aug 22 2026)

45 scanned → 17 ranked ≥30 → 9 BUY / 4 HOLD / 4 SKIP. All 9 BUY were NVIDIA datacenter GPUs: RTX A2000 6/12GB @ 91.0, Tesla T4 16GB @ 83.0, $329–$499. Verified 17 rows written to `infra_rankings` within the run window.

## Reference run (Aug 20 2026)

76 scanned → 31 ranked ≥30 → 9 BUY / 6 HOLD / 16 SKIP. All BUY were NVIDIA datacenter GPUs (RTX A2000 6/12GB @ 91.0, Tesla T4 16GB @ 83.0). The 6GB A2000s ($320–$499) scored 91.0 identically to 12GB — see VRAM-tier blind spot above.

## Sep 17 2026 run — bug still unfixed

`python3 rank_infra.py --all-pending --min-score 30` → 37 scanned, 24 ranked ≥30.

| Score | Rec | Count | Est Cost | Tag |
|-------|-----|-------|----------|-----|
| 91 | BUY | 5 | $320–$500 | VERITON_GPU_UPGRADE → C236 match (+8 continuity) |
| 90 | BUY | 1 | $460 | VERITON_GPU_UPGRADE + used_pull risk |
| 83 | BUY | 17 | $415–$450 | VLLM_GPU_DEPLOY → 0 continuity (BUG) |
| 68 | HOLD | 2 | $430, $474 | X79 mobo-only, missing 5 components |

**The VLLM_GPU_DEPLOY bug (documented above since Aug 14) is STILL unfixed.** Fleet registry still lacks a server platform entry. 17 listings are structurally capped at 83 — they would jump to 91 with +8 continuity if DL380 Gen8 (C602) or any server platform were added to `fleet_registry.platforms`.

**Best entry point:** Listing 800516 — PNY RTX A2000 6GB @ $320. Top score (91) at the lowest price in the BUY tier.

**HOLD listings** (799706: ASUS P9X79 WS mobo $100; 811418: Supermicro X9DR3-F $144): motherboard-only, missing CPU/RAM/PSU/Case/NVMe. Viable only as part of a full X79 build, not standalone purchases.

### Bug fix is overdue (30+ days, still unfixed)

The Aug 14 diagnosis prescribed: add DL380 Gen8 (C602) to `fleet_registry.platforms` AND correct the guard to match the actual server chipset. Neither has been applied. The fix needs BOTH: (1) add `- "C602"  # DL380 Gen8` to `fleet_registry.platforms` in `weights.yaml`, AND (2) change the guard from `'server' in p.lower()` to match C602 directly (e.g. `p == 'C602'` or add a `'C602_SERVER'` alias), or the substring check will never match.
