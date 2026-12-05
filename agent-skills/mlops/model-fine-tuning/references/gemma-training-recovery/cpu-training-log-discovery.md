# CPU Training Log Discovery Pattern (Jul 10, 2026)

On SuccessBrianOS, training logs appear in multiple locations with different naming patterns depending on the script used.

## Log Locations and Naming Patterns

| Location | Script Type | Naming Pattern | Example |
|----------|-------------|----------------|---------|
| `~/.hermes/profiles/altair/models/altair-brain-v1/train-*.log` | Original training script | `train-*.log` | `cpu-train.log`, `train-final.log` |
| `/home/llm-training/logs/` | Resilient/CPU training | `cpu_train_*.log`, `cpu_train_v*_*.log` | `cpu_train_v4_202635710015742.log` |
| `/home/llm-training/logs/*.log` | Various training variants | `*_training_*.log` | `igpu_training_20260709_234207.log` |

## Log Content Patterns

### Standard Training Log
```
CUDA available: True/False
[1/5] Loading training data...
[2/5] Loading tokenizer...
[3/5] Tokenizing dataset...
[4/5] Loading model and applying LoRA...
[5/5] Configuring training...
========================================
         STARTING TRAINING
Model: Gemma 4 12B
...
Training complete in X hours
```

### CPU Training Log (Resilient)
```
CUDA available: False
[1/5] Loading data...
  Loaded 2834 examples
[2/5] Loading tokenizer...
[3/5] Tokenizing...
[4/5] Loading model on CPU...
[5/5] Starting CPU training...
[RESUME] Restoring optimizer from step N...
{'loss': '...', 'grad_norm': '...', 'learning_rate': '...', 'epoch': '...'}
```

## Detecting Progress Without Process

When `ps aux` shows no training process, check logs for the last completed step:

```bash
# Find all training logs, newest first
find /home -name "*train*.log" -type f 2>/dev/null | xargs ls -lat 2>/dev/null | head -10

# Extract last step number from log
grep -oE "step [0-9]+" /home/llm-training/logs/cpu_train_v*.log | tail -1

# Check for completion or crash
grep -E "Training complete|Error|Traceback|ValueError" /home/llm-training/logs/cpu_train_v*.log
```

## Key Signals

**Training actively progressing (CPU):**
- Steps appear every 2-4 minutes in log
- Log mtime updates within last 10 minutes
- Process shows 200%+ CPU usage

**Training stalled:**
- Log entries stop mid-step
- No progress for 30+ minutes
- CPU drops to <50%

**Training crashed:**
- Last line is a traceback/error
- Process gone but logs show partial progress