# Profile-Specific Ollama Stuck Instance Pattern

## Symptom Signature
- Extremely high CPU usage (300-500%+) from a `llama-server` process
- Process running under a specific Hermes profile (e.g., dealsdesk, oliabo-edina)
- Listening on a high port (typically 44503+ but varies by profile)
- Not responding to API requests (returns 404 or connection refused)
- Associated Hermes agent logs show repeated "could not connect to ollama server" errors
- `systemctl` commands do not affect it (it's not a system service)
- Normal Hermes gateway restart does not terminate it (runs outside gateway process)

## Root Cause (Two Common Scenarios)

### Scenario 1: Model Loading Hang
1. Ollama profile instance starts to load a large model with `--no-mmap` flag
2. Model loading hangs or takes exceptionally long time
3. SIGTERM signals are blocked during model loading phase
4. Process remains alive consuming CPU but not serving requests
5. Fallback to kilocode/deepseek continues in agent config, but local instance stays stuck

### Scenario 2: Resource Exhaustion Deadlock
1. Multiple concurrent requests exhaust available context memory
2. Ollama's internal queue backs up
3. No progress made on any request, but processes remain alive
4. High CPU from spin-looping or garbage collection under pressure
5. Watchdog timers not configured or not triggering

## Location of Profile-Specific Ollama Instances
These run in the profile's home directory:
```
/home/successbrian/.hermes/profiles/[PROFILE_NAME]/
├── home/
│   └── .ollama/
│       ├── bin/ollama
│       ├── models/
│       │   ├── manifests/
│       │   └── blobs/ (contains the actual model files, e.g. sha256-...)
│       └── ... (other ollama state)
└── ... (other profile files)
```

The actual server command looks like:
```
/usr/local/lib/ollama/llama-server --model /home/successbrian/.hermes/profiles/[PROFILE]/home/.ollama/models/blobs/sha256-[...] --port [PORT] --host 127.0.0.1 [other flags]
```

## Clean-Kill Recipe (Do in this order)

```bash
# 1. Identify the stuck process (replace [PROFILE] if known, or search all)
pgrep -f "/home/successbrian/.hermes/profiles/.*/.ollama.*llama-server"
# OR if you know the profile:
pgrep -f "/home/successbrian/.hermes/profiles/dealsdesk/home/.ollama"

# 2. Get the exact PID(s)
ps aux | grep "/home/successbrian/.hermes/profiles/.*/.ollama.*llama-server" | grep -v grep

# 3. Kill the llama-server processes (exact match to avoid self-match)
sudo pkill -9 -x llama-server  # Kills by exact name, safe from self-match
# OR be more specific if needed:
sudo pkill -9 -f "/home/successbrian/.hermes/profiles/dealsdesk/home/.ollama.*llama-server"

# 4. Verify cleanup
echo "ollama serve procs: $(pgrep -x llama-server | wc -l)"

# 5. Optional: Clean associated temporary files (if disk space is concern)
# Find and remove old tmp files from this profile's Ollama usage
find /tmp -maxdepth 1 -name "ollama*" -user successbrian -mtime +1 -delete 2>/dev/null || true
```

## Verification After Kill

```bash
# Should show 0 processes
pgrep -f "/home/successbrian/.hermes/profiles/.*/.ollama.*llama-server" | wc -l

# Check that the port is now free (replace [PORT] with observed port, e.g. 44503)
ss -tlnp | grep :[PORT]  # Should return nothing if killed successfully

# Check agent logs - should see connection errors stop or fallbacks engage
tail -f /home/successbrian/.hermes/profiles/dealsdesk/logs/agent.log | grep -i ollama
```

## Prevention & Durable Fixes

### For Profile Ollama Instances:
1. **Configure resource limits in profile's environment** (if the profile launches Ollama directly)
   - Add to the profile's startup script or environment:
     ```
     OLLAMA_MAX_LOADED_MODELS=1
     OLLAMA_CONTEXT_LENGTH=8192
     OLLAMA_NUM_PARALLEL=1
     ```

2. **Monitor for stuck instances** as part of routine infrastructure checks:
   ```bash
   # Daily check for high-CPU profile Ollama instances
   ps aux --sort=-%cpu | grep "/home/successbrian/.hermes/profiles/.*/.ollama" | head -5
   ```

3. **Consider whether profile-specific Ollama is needed**:
   - Many profiles are configured to use DeepSeek/kilocode fallbacks anyway
   - If local Ollama isn't providing value, consider disabling it in the profile config
   - Check profile config.yaml for: `model.provider: deepseek` with `fallback_providers: - kilocode`

### Related Checks When This Occurs:
1. **Check if the model file is corrupted** - look at the blobs directory size
2. **Verify the profile has sufficient resources** - check memory/disk in the profile's home
3. **Look for recent config changes** - did someone change the model or parameters?
4. **Verify fallback providers are working** - check if agent successfully switched to kilocode/deepseek

## Connection to System-Wide Ollama Issues
This pattern is related to but distinct from the system-wide Ollama zombie pattern (see references/ollama-llama-server-zombie.md):
- **System-wide**: Affects `ollama.service`, survives `systemctl stop` due to Restart=on-failure
- **Profile-specific**: Affects user-launched instances, survives normal termination attempts due to SIGTERM blocking during model loading
- **Both**: Can be resolved by `pkill -9 -x llama-server` (exact match kill)
- **Both**: Benefit from `OLLAMA_MAX_LOADED_MODELS=1` to prevent dual-process signature

## When to Escalate
If killing the instance doesn't resolve the underlying issue (it immediately respawns and gets stuck again):
1. Check what's launching it - look for cron jobs, Hermes gateway configs, or startup scripts
2. Examine the specific model being used - try a smaller model for testing
3. Verify the profile's Ollama installation isn't corrupted
4. Consider if the profile should be using remote LLMs (DeepSeek/kilocode) exclusively