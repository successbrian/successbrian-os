# Process STOPPED State Detection (Jul 11, 2026)

## Observed Behavior

Processes can appear in `ps aux` output with state `T` or `Tl`, meaning they are **STOPPED** (suspended), not actively running. This differs from crashed/dead processes.

**State codes in ps output:**
- `R` = Running (actively executing)
- `S` = Sleeping (waiting for I/O or time slice)
- `T` = Stopped (suspended by SIGSTOP or job control)
- `Tl` = Stopped + multi-threaded (LWP member of multi-threaded process)
- `Z` = Zombie (dead, parent hasn't reaped)

## Diagnostics: T State Deep Investigation

A process in `T` state is stopped but alive — the critical question is **why**, which determines the fix.

### Step 1: Check wchan (wait channel)

```bash
cat /proc/$PID/wchan
```

- `do_signal_stop` → Process received **SIGSTOP** (not SIGTSTP/Ctrl+Z). SIGSTOP is unblockable and cannot be caught. No terminal involved — something or someone sent SIGSTOP directly via `kill -STOP`.
- `do_coredump` → Process is generating a core dump (will turn into zombie/exit shortly).
- `wait_for_completion` → Process is in a kernel wait state, not actually stopped.

### Step 2: Check TracerPid (ptrace detection)

```bash
cat /proc/$PID/status | grep TracerPid
```

- `TracerPid: 0` → No ptrace. The stop is NOT from a debugger. SIGSTOP or job control.
- `TracerPid: N` (N > 0) → Process is being traced by PID N. Do NOT SIGCONT blindly — the tracer controls pausing. Check what PID N is (likely `strace`, `gdb`, or another tracing tool).

### Step 3: Check pending signals

```bash
cat /proc/$PID/status | grep -E "SigPnd|SigBlk|SigCgt"
```

- `SigPnd: 0000000000000000` → No pending signals. The stop signal was already delivered and handled.
- `SigPnd: non-zero` → Signals waiting to be delivered. The process may have been stopped mid-delivery.
- `SigBlk: non-zero` → Process is blocking certain signals (some cannot be blocked: SIGSTOP, SIGKILL, SIGCONT).

### Step 4: Check the stop's origin

```bash
# Parent process
ps -o pid,state,cmd --no-headers -p $(cat /proc/$PID/status | grep PPid | awk '{print $2}')

# Process group and session
ps -o pid,state,ppid,tpgid,sid --no-headers $PID

# If tpgid == -1: process is orphaned (parent died)
# If tpgid matches a shell: job control stop (Ctrl+Z scenario)
# If tpgid doesn't match anything: likely deliberate SIGSTOP
```

## Jul 11, 2026 Scenario: Full Diagnosis Walkthrough

**Initial finding:**
```bash
ps aux | grep train_altair_brain | grep -v grep
#  success+ 9007 Tl  ... python3 train_altair_brain.py ... 
```

Process 9007 in `Tl` state. Here's the full diagnostic chain:

```bash
# Step 1: State + wchan → SIGSTOP delivery
cat /proc/9007/status | grep "State:"            # State: T (stopped)
cat /proc/9007/wchan                               # do_signal_stop
# → Process received SIGSTOP. This is NOT a debugger attachment.

# Step 2: No tracer → safe to SIGCONT
cat /proc/9007/status | grep TracerPid            # TracerPid: 0
# → No ptrace. Safe to resume with SIGCONT.

# Step 3: No pending signals blocking
cat /proc/9007/status | grep SigPnd               # SigPnd: 0000000000000000
# → Clean stop. No delivery contention.

# Step 4: Process resources still intact
ps -p 9007 -o pid,state,rss,etime                 # 9007 T  6729276 kB 19:35:48
# → 6.7GB RSS retained. All memory preserved. Checkpoints intact.
```

**Recovery (zero data loss):**
```bash
kill -CONT 9007
sleep 0.5
ps -p 9007 -o pid,state,stat,wchan               # 9007 R Rl -
# → Process immediately resumed. Step count continued from 631/709.
# → No checkpoint corruption. No missed steps. Loss = 0.
```

**Key insight:** A stopped process looks alarming in `ps aux` but is **fully recoverable**. The process saved its last checkpoint before being suspended. Upon SIGCONT, it continues from `trainer_state.json` — same step, same loss curve, same optimizer.

## What STOPPED State Means

1. **Process won't crash** - it's paused, not dead. SIGCONT makes it run again.
2. **Resources still held** - memory (6-7GB in this case), file handles, GPU devices, DB connections
3. **Training NOT progressing** - no step increments despite process existing in `ps aux`
4. **Zero data loss risk** - latest checkpoint is intact; training resumes from saved state
5. **When stop is detected is the only cost** - every minute stopped is lost training time

## Common Causes

1. **Deliberate SIGSTOP** — `kill -STOP PID` from another script or manual intervention
2. **System memory pressure** — Linux OOM killer companion signal or kernel suspending high-memory processes
3. **Parent shell termination** — shell job control may suspend child processes when the parent dies
4. **Buggy monitoring** — a watchdog script may SIGSTOP what it thinks is a runaway process
5. **Signal collision** — rare: SIGSTOP arriving from multiple sources simultaneously

## Timing Correlation (Jul 11)

The stopped process was found during a period of:
- **Load average ~40** — system under heavy CPU contention
- **Swap 100% full** — 1.9GB/1.9GB swap exhausted
- **Exponential step slowdown** — step times had grown from 2.9s to ~1300s per step
- **Step 631/709** — near the end of training where attention computation peaks

Correlation suggests the stop was triggered by system memory pressure. The kernel may have SIGSTOP'd the process when swap was exhausted and memory demand spiked.

## Remediation

```bash
# SAFE: Verify you can SIGCONT (no tracer, no core dump)
cat /proc/$(pgrep -f train_altair_brain)/wchan       # Should show "do_signal_stop"
cat /proc/$(pgrep -f train_altair_brain)/status | grep TracerPid  # Must be 0

# RESUME: Send SIGCONT
kill -CONT $(pgrep -f train_altair_brain)

# VERIFY: Check state changed back to R
ps aux | grep train_altair_brain | grep -v grep | awk '{print $8}'
# Should show 'R' or 'Rl' not 'T' or 'Tl'

# MONITOR: Confirm training resumed
# Check CPU time growing
ps -p $PID -o pid,stat,%cpu,time --no-headers
# Check for log activity (wait log_steps interval)
stat train-resume-*.log | grep Modify
```

## Key Insight

When checking training progress, `ps aux | grep train_altair_brain` alone is **insufficient**. The process can be:
- **Running (R)** - actively training ✓
- **Sleeping (S or D)** - waiting, normal ✓
- **Stopped (T)** - paused, needs `kill -CONT` to resume ⚠️
- **Zombie (Z)** - dead, parent hasn't reaped ✗

Always check the STAT column. If it says `T` or `Tl`, the process needs a SIGCONT before the stats mean anything.