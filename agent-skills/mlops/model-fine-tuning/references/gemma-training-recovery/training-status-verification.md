# Training Status Verification Pattern

When the training process is NOT running, follow this systematic verification to determine completion status:

## Quick Status Check (30 seconds)
```bash
# 1. Is process running?
ps aux | grep train_altair_brain | grep -v grep

# 2. Find latest checkpoint and check progress
LATEST=$(ls -td /path/to/model/checkpoint-* 2>/dev/null | head -1)
if [ -n "$LATEST" ]; then
    python3 -c "
import json
with open('$LATEST/trainer_state.json') as f:
    s = json.load(f)
print(f'Step {s[\"global_step\"]}/{s[\"max_steps\"]} ({100*s[\"global_step\"]/s[\"max_steps\"]:.1f}%), epoch {s[\"epoch\"]:.2f}')
    "
fi
```

## Full Interruption Diagnosis (2-3 minutes)
1. **Process check:** `ps aux | grep train_altair_brain`
2. **Multiple checkpoints:** Count them - if several exist but process is dead, training was interrupted
3. **trainer_state.json mtime:** Check if it matches log file timestamps
4. **Log file analysis:** 
   - Look for "complete", "Done", "saved to" - absence suggests interruption
   - Look for "interrupted", "SIGSEGV", "error", "exception" - explicit failure indicators
5. **Model output check:** Look for `peft_model.safetensors` or `adapter_model.safetensors` in root model directory (indicates completion)
6. **Watchdog log check:** Look for recent status entries that may conflict with trainer_state.json

## Interpreting Conflicting Signals
- **trainer_state.json updated but no process:** Process died, checkpoint was saved before crash
- **No "Done" in logs but trainer_state.json exists:** Interrupted, not completed
- **Loss still decreasing at last entry:** Training was progressing, worth resuming
- **Multiple log files created recently:** Multiple restart attempts, check each for error type

## Key Timestamp Check
```bash
# Check trainer_state.json mtime vs log files
stat -c "%y" /path/to/checkpoint-N/trainer_state.json
ls -lt /path/to/model/*.log | head -5
# If log files are newer than trainer_state.json, training was attempted but failed
```

## Session Example (Jul 9, 2026)
- Process: Not running
- Checkpoints: 2 (570, 585) - both have valid safetensors
- trainer_state.json: Step 585/709 (82.5%), epoch 0.8257
- Log files: Multiple from Jul 8-9, none showing completion
- watchdog.log: Shows conflicting counts (step 2607/2834) from different run
- **Conclusion:** Training interrupted at 82.5%, no final model saved