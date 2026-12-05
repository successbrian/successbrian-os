# ROCm SIGSEGV Workaround for LLM Training (Jul 2026)

## Symptoms
- AMD M6 GPU with ROCm 7.x
- Segmentation fault during or after model loading
- Process dies abruptly, no Python traceback
- Crash often occurs around step 598-600 during training
- Multiple retry attempts fail consistently

## Detection
```bash
# Check ROCm status before training
rocm-smi --showgpuhealth
rocm-smi --showmemuse

# Monitor training process
ps -o stat,cmd -p $(pgrep -f "train_altair_brain")
# State 'R' shows running, 'Z' would indicate zombie

# Check for SIGSEGV in logs
grep -i "segfault\|sigsegv\|killed" ~/.hermes/profiles/altair/models/altair-brain-v1/train.log
```

## Workaround Pattern
1. **Immediate fallback to CPU** - Add to training args:
   ```python
   training_args = TrainingArguments(
       use_cpu=True,  # For ROCm instability
       # ... other args
   )
   ```

2. **Pre-flight checks**:
   - Verify GPU memory available before large model load
   - Check `rocm-smi` for VRAM pressure

3. **Alternative flags to try**:
   ```bash
   TRANSFORMERS_OFFLINE=1 python train_altair_brain.py  # Skip re-download
   HFI_DIABLE=1 python train_altair_brain.py  # Disable HFI optimizations
   ```

## Stability Pattern
When ROCm crashes occur repeatedly:
1. Kill any zombie/child processes from failed training
2. Check available checkpoints: `ls -td checkpoint-*/ | head -1`
3. Add `--no_log_to_db` flag to reduce system load
4. Switch to `use_cpu=True` in TrainingArguments
5. Verify training progress via `trainer_state.json` in checkpoint dir

## Related Session
- Training crashed at step 598/709 on M6 GPU, resumed on CPU from checkpoint-585
- Meghan Alpha migrated to KiloCode as separate service during same troubleshooting window