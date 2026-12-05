# Training Status Verification Method (Jun 27, 2026)

## Reliable Triangulation Pattern

When verifying training status, check three sources independently:

### 1. Database (Primary source)
```sql
SELECT metrics->>'step', metrics->>'loss', metrics->>'elapsed_hours', metrics->>'status' 
FROM altair.training_runs 
ORDER BY id DESC LIMIT 1;
```

**Table location:** `altair.training_runs` in `llm_trainer` database  
**Schema:** `altair` (not `public`)  
**Notes:** DB may lag checkpoints by up to `save_steps` (15). If process is alive but DB freezes, check trainer_state.json.

### 2. Process Status (Live verification)
```bash
ps aux | grep -E "[t]rain_altair_brain"
```

**Format:** Shows PID, elapsed time, and command line. Training process started Jun 24, ongoing.

### 3. Checkpoint Files (Ground truth)
```bash
ls -td ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/ | head -1
# trainer_state.json contains: global_step, max_steps, log_history[-1].loss
```

**Checkpoints found:** 2 (checkpoint-420, checkpoint-435)  
**Step gap:** Checkpoints increment by 15 (save_steps), so step 435 is expected after step 420.

## Observed Values (Jun 27, 2026)
- **Step:** 445 of 709
- **Loss:** 0.600557
- **Status:** running
- **Elapsed:** 66.43 hours
- **Epoch:** ~0.63 (63% through epoch 1)
- **Checkpoints on disk:** 2 (420, 435)

## Thermal Throttling Observation
At step 426, observed ~15 min/step with max_length=1536 due to CPU temps ~93.4°C (Tctl). Training continues but significantly slower than expected 4 min/step post-warmup. Process remains alive (RNl state in ps).