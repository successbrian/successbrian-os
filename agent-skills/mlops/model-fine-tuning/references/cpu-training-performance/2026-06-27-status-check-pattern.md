# Training Status Check Pattern (Jun 27, 2026)

When training process runs but DB stops updating or checkpoints are stale:

## Triangulation Method
1. **Process alive check:** `ps aux | grep train_altair_brain.py` → confirms process running, get actual elapsed time (etimes)
2. **DB metrics:** `SELECT metrics->>'step', metrics->>'loss', metrics->>'elapsed_hours' FROM altair.training_runs WHERE id=X` → get last recorded metrics
3. **Checkpoint verification:** Read `latest-checkpoint/trainer_state.json` → get `global_step`, `max_steps`, `log_history[-1].loss`
4. **Checkpoint count:** `ls -d checkpoint-*/ | wc -l` in output directory

## Discrepancy Interpretation
- DB step ahead of checkpoint: DB recorded progress, checkpoint not yet saved (normal)
- DB stale for hours: DB callback crashed (see DB connection loss pitfall), verify via checkpoint state
- Checkpoint count low: save_total_limit deleting old checkpoints, check DB for current step before assuming failure

## Report Format
`step X of Y, loss Z, elapsed A hours, checkpoints: N found`