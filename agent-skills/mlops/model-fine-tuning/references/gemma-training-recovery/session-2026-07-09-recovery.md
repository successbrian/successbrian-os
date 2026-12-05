# Training Recovery Session (Jul 9, 2026) — Specific Findings

## Checkpoint Path Pitfall

Training scripts may hardcode wrong resume paths. Always verify:

```bash
# Check what path the script uses
grep -n "CHECKPOINT_DIR\|resume_from" /home/llm-training/scripts/resilient_train.py

# Verify the checkpoint exists and has required files
ls /home/llm-training/models/altair-brain-resilient/checkpoint-510/

# Required files for full resume:
# - trainer_state.json (step, epoch, max_steps)
# - optimizer.pt (optimizer state)
# - adapter_model.safetensors (LoRA weights)
# - adapter_config.json (PEFT config, with inference_mode: false)
```

## GPU Memory Instability on Radeon 780M

Despite ROCm appearing to work:
- PyTorch allocated 80GB virtual VRAM
- rocm-smi shows 0% actual GPU usage
- Training ran on CPU despite `use_cpu=False`
- Process killed by SIGKILL/OOM after loading (~13.9GB RSS, system only 1.1GB free)

**Solution:** CPU training is intentional on this hardware. The 780M's ROCm support is unstable for training workloads.

## AMD 780M iGPU General Protection Fault (GPF) — VRAM Exhaustion

**Symptom:** Training on AMD 780M iGPU crashes immediately with no error message or silent exit.

**Root cause:** VRAM exhaustion. The Gemma 4 12B model requires ~48GB VRAM for training, but AMD 780M has only 8-16GB. PyTorch attempts GPU allocation, hits VRAM limit, triggers GPF that kills the process.

**Detection:**
```bash
# Check dmesg for GPF signatures (shows immediately after crash)
dmesg | grep -i "protection fault"

# Check vRAM vs system RAM
rocm-smi  # Shows actual VRAM usage
free -h   # Shows system RAM usage
```

**Solution:** Force CPU-only training explicitly:
```bash
CUDA_VISIBLE_DEVICES="" python3 scripts/resilient_train.py
# or
python3 scripts/resilient_train.py --use_cpu
```

**Why this works:** The AMD 780M's integrated graphics shares system RAM. Even with ROCm installed, the VRAM allocation fails because:
1. PyTorch sees GPU device and attempts VRAM allocation
2. VRAM limit (~16GB) is hit during model loading
3. No swap configured, triggers immediate GPF and process termination

CPU training bypasses this entirely. Extremely slow (30-60 min/step) but reliable.

## Progress Bar Stealth on CPU

The tqdm progress bar uses `\r` (carriage return), overwriting in-place. When redirected to a log file:
- No file size growth visible
- Progress appears stuck at "0/709"  
- Actual training IS progressing during the stealth period

**Verification methods (in priority order):**
1. `training_state.json` — callback writes here, mtime updates
2. Process CPU time — `ps -o time,pcpu -p PID` shows growing time
3. Memory usage — RSS should stabilize around 25-30GB during training
4. Wait for `logging_steps` interval — `\n`-terminated log lines flush

## Zombie Process from nohup + &

Using `nohup command &` creates bash parent + python child:
- Killing only the child leaves bash as zombie
- `ps aux | grep bash` shows zombie processes

**Fix:**
```bash
# Kill both processes (find parent and child)
ps -ef | grep train
kill -9 $BASH_PID $PYTHON_PID

# Or avoid zombies entirely by running directly
python3 script.py &
```

## Verification Script

To check if training is alive and progressing:
```bash
PID=$(pgrep -f resilient_train | head -1)
if [ -n "$PID" ]; then
    echo "Training PID: $PID"
    ps -p $PID -o pid,pcpu,time,rss,stat
    stat /home/llm-training/training_state.json
fi
```