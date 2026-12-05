# PEFT Training Debug Session - 2026-06-30

## Session Summary

Training was running but appeared stuck at "0/709" in the progress bar despite consuming 300%+ CPU and 26GB RAM for 25+ minutes.

## Root Cause Analysis

1. **Progress bar deception**: Training was actually progressing, but the tqdm progress bar wasn't updating due to trainer.state coupling issues

2. **Optimizer state mismatch**: 
   - `optimizer.pt` in checkpoint had 2 param groups: 656 trainable + 0 frozen
   - When loading with `inference_mode: true` (default in checkpoint adapter_config.json), adapter was frozen
   - Result: optimizer expected 656 trainable params but model had 0

3. **Checkpoint state files**:
   - `adapter_model.safetensors`: 262MB - actual LoRA weights
   - `optimizer.pt`: 525MB - optimizer state with momentum
   - `trainer_state.json`: step 495, epoch 0.698, loss ~0.5-2.0 range

## Recovery Actions Taken

1. **Patched inference_mode**: Changed `adapter_config.json` from `inference_mode: true` to `false`

2. **Verified backup**: Checkpoint preserved at `/home/llm-training/models/altair-brain-resilient.bak/`

3. **Test training**: Fresh script with max_steps=3 on tiny dataset completed successfully in 75 seconds

## Key Learnings

- PEFT checkpoints save with `inference_mode: true` by default - this MUST be patched or overridden
- Use `is_trainable=True` when calling `load_adapter()` for training resumption
- Always verify trainable params count matches optimizer state expectation
- Test with small dataset before committing to full training run
- Process CPU time is the actual progress indicator, NOT the tqdm progress bar