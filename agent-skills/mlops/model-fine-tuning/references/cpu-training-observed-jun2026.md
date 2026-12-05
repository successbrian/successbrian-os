# CPU Training Performance — Gemma 4 12B (K11-Alpha, Jun 2026)

## Observed Step Times

**Configuration:**
- Model: google/gemma-4-12B (Gemma4UnifiedForCausalLM)
- LoRA: r=16, alpha=32, dropout=0.05
- Trainable params: 65,568,768 (0.55%)
- Data: 2,834 examples, ~2.7M tokens (truncated to 1536 max)
- Epochs: 1
- Batch: 1, Grad accum: 4

**Step Rate:**
- **~34 seconds per optimization step (measured Jun 19, 2026 with max_length=2048)**
- 709 total steps = ~7 hours total (1 epoch)
- **Note:** Earlier runs at max_length=1536 showed ~10 min/step due to thrashing/memory issues. max_length=2048 is more efficient on this hardware.

**Hardware:**
- AMD Ryzen 9 8945HS (8 cores / 16 threads)
- 90 GB RAM
- 570-585% CPU utilization during training

## Process Monitoring Gotchas

### Process Elapsed Time vs DB Elapsed Time Mismatch

When checking via `ps -p <pid> -o etime`:
- Shows cumulative CPU time, NOT wall-clock time
- A process showing "48:17" (48 minutes) may only have completed 5 steps

**Always trust the DB callback over `ps` elapsed time.**

### DBCallback Verification

```sql
SELECT id, metrics->>'step' as step, 
       metrics->>'loss' as loss,
       metrics->>'elapsed_hours' as elapsed 
FROM altair.training_runs WHERE id = 16;
```

### Checkpoint Timing

With `save_steps=15`:
- First checkpoint expected at step 15
- At ~10 min/step, first checkpoint in ~2.5 hours
- Verify with: `ls -la /path/to/models/ && find /path -name "checkpoint*"`

## Cache-Busting for Truncation Changes

When changing `max_length`:

1. Clear HF datasets cache:
   ```bash
   rm -rf ~/.cache/huggingface/datasets/
   ```

2. Ensure `load_from_cache_file=False` in `dataset.map()`

3. Set tokenizer limit explicitly:
   ```python
   tokenizer.model_max_length = 1536
   ```

The DB `notes` field shows pre-truncation token count. Verify actual via:
```sql
SELECT notes->>'total_tokens' FROM altair.training_runs WHERE id = <run>;
```

Or compute from dataset:
```python
total_tokens = sum(len(x["input_ids"]) for x in tokenized_dataset)
```

## Production Run (Run #17)

- Started: Jun 19 04:42
- Step 7: 01:12 elapsed (DB)
- PID 9348 stable at 570-585% CPU
- No checkpoints yet (save_steps=15, need step 15)

**Estimated completion:** 117 hours (~5 days) from start

## Checkpoint Cleanup (save_total_limit=2)

Training config uses `save_total_limit=2` — only the **2 most recent checkpoints are retained**. Older checkpoints are automatically deleted when new ones are saved. This means:

- Disk checkpoints: only `checkpoint-420` and `checkpoint-435` exist even though training has reached step 440+
- DB progress tracking: still shows the true step (440) via callback updates
- If process crashes, resume only from the last available checkpoint