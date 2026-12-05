# CPU Training Step Times (Jun 2026 Measurements)

## Configuration Tested
- **Model:** google/gemma-4-12B (Gemma4UnifiedForCausalLM)
- **Hardware:** AMD Ryzen 9 8945HS (8 cores / 16 threads), 90 GB RAM
- **Sequence length:** 2048 → 512 → 256 → 128 tokens
- **Batch size:** 1, **gradient accumulation:** 4
- **Precision:** bfloat16 (model weights), fp32 gradients

## Observed Performance

| max_length | Total tokens | Steps (1 epoch) | Step time | Total time |
|------------|--------------|-----------------|-----------|------------|
| 2048 | 3,291,768 | ~700 | 8-12 min/step | ~14-18 days |
| 512 | 1,270,577 | ~699 | 5-6 min/step | ~58-70 hours |
| 256 | 695,616 | ~699 | 4-5 min/step | ~50-60 hours |
| 128 | 356,194 | 699 | ~2.2 min/step | ~26 hours |

## Key Observations

1. **Linear tokenization improvement:** max_length=512 cuts tokens by 2.6x (3.3M → 1.3M)
2. **Sublinear step improvement:** step time only improves ~20-25% (not 2.6x)
3. **Memory thrashing at 4096:** First step at 7min, second at 27+ min (RAM exhaustion)
4. **DBCallback is critical:** `tail -f` cannot see tqdm progress (`\\r` overwrites lines)
5. **Background process zombie:** `nohup ... &` leaves defunct bash wrapper; check actual Python with pgrep
6. **Actual 128-token performance:** Verified Jun 19 — 2.2 min/step steady, no thrashing, loss decreasing

## Recommendations

- For **quick POC (<1 day):** Use max_length=128, epochs=1 (~26 hours)
- For **production (full quality):** Stay at max_length=256, epochs=1 (~50-60 hours)
- **Monitor via DB:** `SELECT metrics->>'step', metrics->>'loss', metrics->>'elapsed_hours' FROM altair.training_runs WHERE id = <run_id>;`

## Late-Stage Slowdown Warning (Jul 10, 2026 Observation)

At ~84% completion (step 599/709), step time degraded from ~3s/it to ~399s/it (130x slowdown). This indicates:

- **Memory pressure** from optimizer states and gradients
- **Working set exceeds efficient CPU cache** - RAM thrashing triggers swap-like behavior
- **Recovery option:** Let it finish (slower final steps) or interrupt to resume (resets memory state)