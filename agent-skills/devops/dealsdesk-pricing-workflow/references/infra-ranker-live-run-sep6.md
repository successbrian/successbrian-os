# Infra Ranker Live Run — Sep 6 2026

## Command
```
cd /home/successbrian/.hermes/profiles/dealsdesk/scripts && python3 rank_infra.py --all-pending --min-score 30
```

## Input: 22 Active infra_sourcing Listings

```sql
SELECT * FROM marketplace_listings
WHERE scraped_via = 'infra_sourcing' AND status = 'active'
ORDER BY deal_tier DESC, discount_pct DESC NULLS LAST;
```

Confirmed: the `--all-pending` flag name is a **misnomer** — it selects `status = 'active'`, not a literal 'pending' status. There is no `pending` value in `marketplace_listings.status` (values: active, dropped, excluded, new, removed, scam, inactive, home_base, dropped_low_value, excluded_dominated).

## Output: 10 Ranked (min_score ≥ 30)

| ID | Score | Rec | EstCost | Workload | Strategic Tags |
|----|-------|-----|---------|----------|----------------|
| 800516 | 91.0 | BUY | $320 | P0 GPU Inference (vLLM) | {VERITON_GPU_UPGRADE} |
| 813125 | 91.0 | BUY | $500 | P0 GPU Inference (vLLM) | {VERITON_GPU_UPGRADE} |
| 811413 | 83.0 | BUY | $419 | P0 GPU Inference (vLLM) | {VLLM_GPU_DEPLOY} |
| 811438 | 83.0 | BUY | $420 | P0 GPU Inference (vLLM) | {VLLM_GPU_DEPLOY} |
| 811423 | 83.0 | BUY | $420 | P0 GPU Inference (vLLM) | {VLLM_GPU_DEPLOY} |
| 800510 | 83.0 | BUY | $425 | P0 GPU Inference (vLLM) | {VLLM_GPU_DEPLOY} |
| 810034 | 83.0 | BUY | $420 | P0 GPU Inference (vLLM) | {VLLM_GPU_DEPLOY} |
| 792833 | 83.0 | BUY | $435 | P0 GPU Inference (vLLM) | {VLLM_GPU_DEPLOY} |
| 799706 | 68.0 | HOLD | $430 | General Compute | {X79_RAM_DEPLOY, X79_BOARD_DEPLOY, X79_FLEET_COMPLETION} |
| 811418 | 68.0 | HOLD | $474 | General Compute | {X79_RAM_DEPLOY, X79_BOARD_DEPLOY, X79_FLEET_COMPLETION} |

**12 of 22 listings scored below 30** — they were never written to `infra_rankings` (min-score gates DB writes, not just display).

## Scoring-Weight Lens: GPU Inference Dominance

All 7 BUY recommendations map to `P0 GPU Inference (vLLM)` with workload_fit = 30.0 (the max). Scoring breakdown for the 83-tier:
- workload_fit: 30.0 (GPU inference cards max this axis)
- power_efficiency: 15.0 (Tesla T4 / RTX A2000 run at 70-115W — highly efficient)
- strategic_unblock: 15.0 (matches `VLLM_GPU_DEPLOY` strategic tag)
- risk_adjustment: 10.0 (low risk for enterprise GPUs)
- resale_option: 5.0 (solid resale floor)
- completeness: 8.0 (card-only sell, no motherboard needed)
- platform_continuity: 0.0 (no existing T4 fleet to maintain)

The ranker is **tuned for GPU acquisition**. X79 motherboards scored only 68 (HOLD) because:
- workload_fit: 25.0 (General Compute, not P0 GPU)
- power_efficiency: 0.0 (no GPU power savings to capture)
- strategic_unblock: 15.0 (matches X79 fleet tags but not GPU-focused)

**Implication:** If the current procurement bottleneck is not GPU inference, the ranker's weight config (`weights.yaml`) needs adjustment — it will always over-rank GPUs and under-rank platform-completing parts (motherboards, RAM kits, chassis).

## min-score DB-Write Gating (Confirmed Live)

Only rows with `score >= 30` are UPSERTed into `infra_rankings`. The 12 sub-threshold listings were not persisted at all — they exist only as input rows in `marketplace_listings`, not in `infra_rankings`. This means:
- The `infra_rankings` table reflects only this run's passing candidates (after the self-cleanup purges dead/stale).
- Sub-threshold rows from prior runs do NOT linger in the table.
- The "row-count gotcha" in `infra-ranker-status-filter.md` applies only to rows that *previously cleared* the threshold and then dropped below it on a subsequent run (their old rows persist until the stale-purge catches them).

## Post-Run Cleanup (Confirmed)

```
Post-run cleanup: purged 0 dead + 0 stale rows.
```

Zeroes are normal — the Sep 5 self-cleanup patch left the table clean, so there were no dead (status ≠ active) or stale (>1h old) rows to purge. The unscoped dead-listing DELETE caught 0 rows (no `dropped`/`excluded`/`inactive` listings leaked from other sources this run) and the infra_sourcing-scoped stale purge caught 0 (all 10 rows had fresh `ranked_at = NOW()`).

## Top Pick

**Listing 800516** — PNY NVIDIA RTX A2000 6GB, $320 (vs MV $473, STEAL tier). Tied at 91.0 with the 12GB A2000 but at the lowest price point. **Caveat:** 6GB VRAM barely fits vLLM 3B models — escalate to DealsDesk before committing (see `infra-ranker-status-filter.md` VRAM limitation pitfall).
