# Path Typo in Resume Checkpoint Constant (Jul 9, 2026)

## Incident
Training was 82.5% complete (step 585/709) but resume attempts failed with:
```
ValueError: Can't find a valid checkpoint at /home/successbrian/.hermes/profiles/altair/models/altatair-brain-v1/checkpoint-585
```

## Root Cause
The script `train_altair_brain.py` has a hardcoded typo in the `RESUME_FROM` constant:
```python
RESUME_FROM = "/home/successbrian/.hermes/profiles/altair/models/altatair-brain-v1/checkpoint-585"
#                                                         ^^^^^^^^
#                                                         Extra 'a' in "altatair"
```

## Why This Happens
When Python's `Trainer.train(resume_from_checkpoint=RESUME_FROM)` is called, it validates:
1. The path exists
2. The path contains `trainer_state.json`
3. The `trainer_state.json` has a valid `max_steps` field

A typo in the directory name causes immediate failure before training even starts.

## Prevention Pattern
Always validate paths before training:
```python
import os
if RESUME_FROM and os.path.exists(RESUME_FROM):
    trainer.train(resume_from_checkpoint=RESUME_FROM)
else:
    print(f"WARNING: Resume path invalid: {RESUME_FROM}")
    trainer.train()
```

Or use explicit CLI args instead of hardcoded constants:
```bash
python3 train_altair_brain.py --resume_from /the/correct/path --no_log_to_db
```

## Code Location
`~/.hermes/profiles/altair/scripts/train_altair_brain.py` — search for `RESUME_FROM` definition and fix the typo to `altair-brain-v1`.