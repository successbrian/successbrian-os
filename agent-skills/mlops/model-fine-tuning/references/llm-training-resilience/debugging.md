# PEFT Checkpoint Resumption Debugging Notes

## Session: 2026-06-30 Gemma Training Resume Investigation

### Symptom
Training resumed from checkpoint-495 but appeared stuck at "0/709 [00:00<?, ?it/s]" with high CPU usage but no file output.

### Root Causes Discovered

1. **`load_adapter()` missing `adapter_name` parameter**
   - Error: `TypeError: PeftModel.load_adapter() missing 1 required positional argument: 'adapter_name'`
   - Fix: Always pass `adapter_name="default"` explicitly

2. **Optimizer not created before loading state**
   - Error: `'NoneType' object has no attribute 'load_state_dict'`
   - `trainer.optimizer` is None until `trainer.create_optimizer()` is called
   - Must call `trainer.create_optimizer()` BEFORE loading optimizer.pt

3. **`resume_from_checkpoint` conflicts with manual adapter loading**
   - If you manually load adapter weights, DON'T pass `resume_from_checkpoint` to train()
   - Causes double-loading and parameter mismatch errors

4. **Progress bar independent of trainer.state**
   - tqdm progress bar shows "0/N" at resume even when trainer.state.global_step = 495
   - Progress bar starts from 0 visibly but internal state is correct
   - Training IS progressing - watch trainer.state via callbacks, not the progress bar

### Working Resume Pattern

```python
# After model.load_adapter() with is_trainable=True
trainer.create_optimizer()  # CRITICAL: create before loading

# Load optimizer state
if Path(resume_from).exists():
    optimizer_state = torch.load(f"{resume_from}/optimizer.pt", map_location="cpu")
    trainer.optimizer.load_state_dict(optimizer_state)
    
    # Load trainer state
    with open(f"{resume_from}/trainer_state.json") as f:
        ckpt_state = json.load(f)
    trainer.state.global_step = ckpt_state["global_step"]
    trainer.state.epoch = ckpt_state["epoch"]
    trainer.state.max_steps = ckpt_state.get("max_steps", 709)

trainer.train()  # No resume_from_checkpoint!
```

### Files Modified
- `/home/llm-training/scripts/resilient_train.py` - Added create_optimizer() and manual state restoration
- `/home/llm-training/scripts/train_wrapper.sh` - Added auto-resume checkpoint detection