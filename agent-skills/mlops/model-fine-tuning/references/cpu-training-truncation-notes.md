# CPU Training Performance Notes (June 2026)

## Truncation Behavior

When reducing `max_length` in `train_altair_brain.py`, the dataset may be cached with old token lengths.

### Problem
- Script set `max_length=1536` but DB showed 2.7M tokens (same as 2048)
- Root cause: `dataset.map()` caches by default in `~/.cache/huggingface/datasets/`
- Also: tokenizer object may retain old `model_max_length` value

### Fix
Two changes required:
1. Add `load_from_cache_file=False` to `dataset.map()`:
```python
tokenized_dataset = dataset.map(
    tokenize_fn,
    batched=True,
    batch_size=32,
    num_proc=8,
    load_from_cache_file=False,  # Required when changing max_length
)
```

2. Set tokenizer's model_max_length explicitly:
```python
if hasattr(tokenizer, 'model_max_length'):
    tokenizer.model_max_length = 1536
```

## Measured Performance

| max_length | Avg tokens/ex | Step time | Total steps | Estimated time |
|------------|--------------|-----------|-------------|----------------|
| 2048       | ~1780        | ~10 min   | 2097 (3ep)  | ~14-18 days   |
| 1536       | ~1466        | ~6-8 min  | 699 (1ep)   | ~70 hours     |
| 512        | ~480         | ~2.5 min  | 699 (1ep)   | ~28 hours     |
| 256        | ~249         | ~2 min    | 699 (1ep)   | ~24 hours     |

## Save Frequency

- `save_steps=100`: At 10 min/step, saves every ~16 hours (too long)
- `save_steps=50`: At 10 min/step, saves every ~8 hours
- `save_steps=20`: At 10 min/step, saves every ~3.3 hours

Add checkpoint verification to monitoring.

## Process Monitoring

The bash wrapper (`nohup ... &`) becomes zombie. Check actual Python process:
```bash
# Wrong - shows zombie bash
ps aux | grep train_altair

# Right - shows actual Python
ps aux | grep python3 | grep train_altair
```

## DB Callback Critical Settings

```python
# Call EVERY step, not every N steps
def on_step_end(self, args, state, control, **kwargs):
    if state.global_step > 0:  # NOT: if state.global_step % 10 == 0
        db_log_progress(...)
```

Without this, DB progress stays dark for 70+ minutes during early training.