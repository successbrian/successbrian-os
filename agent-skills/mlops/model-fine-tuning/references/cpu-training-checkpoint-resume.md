# CPU Training Checkpoint Resume Pattern

## Working Pattern (Verified Jun 2026 - Altair Brain Training)

When CPU training runs for weeks, checkpoints are essential for recovery. Here's the pattern that worked:

### Resume from DB-Stored Step

The training script tracks progress in `llm_trainer.altair.training_runs`:

```sql
SELECT metrics->>'step' as current_step FROM altair.training_runs WHERE id = <run_id>;
```

To resume:
1. Get the last completed step from DB
2. Calculate `resume_step = current_step + 1` (account for 0-indexed steps)
3. Skip first `resume_step` examples in dataset
4. Continue training from that point

### Implementation

```python
# In train_altair_brain.py
import psycopg2

def get_resume_offset():
    conn = psycopg3.connect("dbname=llm_trainer", user="successbrian")
    cur = conn.cursor()
    cur.execute("SELECT metrics->>'step' FROM altair.training_runs ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    if row and row[0]:
        return int(row[0])
    return 0

# Apply offset to dataset
resume_step = get_resume_offset()
if resume_step > 0:
    dataset = dataset.select(range(resume_step, len(dataset)))

# Load existing LoRA adapter if checkpoint exists
if resume_from_checkpoint and os.path.exists(f"{output_dir}/checkpoint-{resume_from_checkpoint}"):
    from peft import PeftModel
    peft_model = PeftModel.from_pretrained(model, f"{output_dir}/checkpoint-{resume_from_checkpoint}")
```

### Verified Performance (Jun 2026)

| Condition | Step time | Steps | Notes |
|-----------|-----------|-------|-------|
| Ideal (128 tokens, isolated CPU) | ~1.8 min/step | ~100 steps | From 2026-06-19 reference |
| Current (256 tokens, 105 competing processes) | ~16 min/step | 76/709 | Training resumed from checkpoint-30 |
| System load | 19-26 avg | 105 python processes | Scrapers competing for CPU |

**Key insight:** System load (not token count) dominated slowdown — 8.9x slower due to 105 concurrent Python processes. Loss still converging (1.278 at step 76).

### Critical Flags

- `load_from_cache_file=False` when resuming — old cache may have stale tokenized data
- Don't use `overwrite_output_dir` — trainer refuses if output exists
- Use `ignore_mismatched_sizes=True` when loading LoRA checkpoints with different architectures

### DB-Backed Checkpointing

The `DBCallback` writes progress every step:

```python
class DBCallback(TrainerCallback):
    def on_step_end(self, args, state, control, **kwargs):
        if state.global_step > 0:
            db_log_progress(state.global_step, 
                           state.log_history[-1].get("loss"),
                           state.epoch)
```

This ensures recovery state survives even if the process crashes.

### Process Verification

When resuming, verify the actual Python process is alive:

```bash
pgrep -f "train_altair_brain" -a
cat train.log | tr '\r' '\n' | grep "/709" | tail -3
```

The process may appear idle due to Python GIL during backward pass — check DB for recent step updates instead of relying on CPU usage alone.