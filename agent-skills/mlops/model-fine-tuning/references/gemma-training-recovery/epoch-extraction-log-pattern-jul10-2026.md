# Epoch Extraction from Training Logs (Jul 10, 2026 Pattern)

When extracting epoch progress from training logs with `--no_log_to_db`, the log format uses single quotes around values:

```
'epoch': '0.8751'
'loss': '0.5989'
'grad_norm': '4.116', 'learning_rate': '8.248e-06'
```

## Extraction Commands

```bash
# Extract epoch (most recent)
grep -oE "'epoch': '[0-9.]+'" train-resume-*.log | tail -1
# Returns: 'epoch': '0.8751'

# Extract step with fraction
grep -oE "[0-9]+/[0-9]+ \\\\s*[0-9]+:[0-9]+:[0-9]+" train-resume-*.log | tail -1
# Returns: 626/709 [16:01:43

# Extract loss (most recent)
grep -oE "'loss': '[0-9.]+'" train-resume-*.log | tail -1
# Returns: 'loss': '0.5989'

# Calculate progress percentage
log_step=$(grep -oE "[0-9]+/709" train-resume-*.log | tail -1 | cut -d'/' -f1)
epoch=$(grep -oE "'epoch': '[0-9.]+'" train-resume-*.log | tail -1 | grep -oE "[0-9.]+$")
pct=$((log_step * 100 / 709))
echo "Step $log_step, Epoch $epoch (${pct}% complete)"
```

## Key Insight

The epoch value in log output (`'epoch': '0.8751'`) may differ slightly from `trainer_state.json` epoch because:
1. Log shows value at time of logging (every 10 steps)
2. `trainer_state.json` shows value at last checkpoint save (every 15 steps)
3. Between saves, training continues but state file remains at last save point