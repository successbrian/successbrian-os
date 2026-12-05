# Path Typo in Checkpoint Resume (Jul 9, 2026)

## Observed Failure

Training script crashed with:
```
ValueError: Can't find a valid checkpoint at /home/successbrian/.hermes/profiles/altair/models/altatair-brain-v1/checkpoint-585
```

Note the typo: `altatair-brain-v1` (extra "a") instead of `altair-brain-v1`.

## Root Cause

The `train_altair_brain.py` script hardcoded a resume path that contained a typo. When the script attempted to resume from checkpoint-585, Python's `os.path.exists()` returned False because the path was malformed.

## Detection

Before restarting training, verify the checkpoint path exists:

```bash
# Check that resume path is valid
OUTPUT_DIR="$HOME/.hermes/profiles/altair/models/altair-brain-v1"
python3 -c "import os; print('exists' if os.path.exists(f'{OUTPUT_DIR}/checkpoint-585') else 'NOT FOUND')"

# List actual checkpoints
ls -d "$OUTPUT_DIR"/checkpoint-* | tail -3

# Check trainer state step vs target
cat "$OUTPUT_DIR/checkpoint-585/trainer_state.json" | jq '.global_step'
```

## Prevention

When updating `RESUME_FROM` in training scripts:
1. Copy the path from `ls -d` output, not from memory
2. Verify the path exists before restart: `test -d "$RESUME_FROM" && echo OK || echo FAIL`
3. The script's fallback default should dynamically detect latest checkpoint:

```python
# Instead of hardcoded:
RESUME_FROM = f"{OUTPUT_DIR}/checkpoint-585"

# Use dynamic detection:
import glob
checkpoints = sorted(glob.glob(f"{OUTPUT_DIR}/checkpoint-*"))
RESUME_FROM = checkpoints[-1] if checkpoints else None
```

## Context

This was observed on Jul 9, 2026 after multiple training interruptions. The training had reached 82.5% completion (step 585 of 709) with loss ~0.41. The typo prevented resumption and resulted in lost progress.