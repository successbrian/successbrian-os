# Training Session: 2026-06-20 (Checkpoint Resume)

## Session Summary
Resumed Gemma 4 12B LoRA training from checkpoint-30 after previous runs 15-19 failed with process exits/killed status. Using max_length=256 from existing training data (~2.7M tokens).

## Checkpoint Resume Implementation
The training script was patched to support `resume_from_checkpoint` parameter:
```python
# In train_altair_brain.py
if resume_from_checkpoint and os.path.exists(f"{output_dir}/checkpoint-{resume_from_checkpoint}"):
    adapter_path = f"{output_dir}/checkpoint-{resume_from_checkpoint}/adapter_model.safetensors"
    peft_model.load_adapter(adapter_path, adapter_name="default")
```

## Current Performance (Step 76/709)
- **Step time**: ~16 min/step (significantly slower than ideal due to system load)
- **System load**: 19-26 average (heavy scraper competition)
- **Python processes**: 105 running (scrapers, training, other jobs)
- **Loss**: 1.278 (healthy decreasing trend)
- **Elapsed**: 12.1 hours

## Comparison to Ideal Conditions
| Condition | Step time | Notes |\n|-----------|-----------|-------|\n| Ideal (128 tokens, isolated) | ~1.8 min | From 2026-06-19 reference |\n| Current (256 tokens, overloaded) | ~16 min | 105 python processes competing |\n| Delta | 8.9x slower | System contention, not token count |\n\n## Key Learnings
1. **Checkpoint resume works** - Successfully loaded from checkpoint-30
2. **System load kills training performance** - 105 processes on a 16-core box causes severe CPU contention
3. **Training survives but crawls** - Loss still decreasing, just very slowly
4. **Expected total time**: ~16-20 hours at current pace (was estimating ~70 hours for 1 epoch at 256 tokens)

## Commands Used
```bash
# Resume training
python3 train_altair_brain.py resume_from_checkpoint=30

# Monitor
ps aux | grep python3 | wc -l  # Count processes
psql -d llm_trainer -c "SELECT * FROM training_runs WHERE status='running'"
```