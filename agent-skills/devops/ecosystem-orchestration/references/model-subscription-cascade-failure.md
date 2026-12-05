# Model Subscription Cascade Failure — Recurring Pattern

**Encountered:** Jul 13 (cron freeze), Jul 27 (oliabo-edina + altair gateway freeze)

## Pattern

1. A model on Ollama Cloud (`kimi-k2.7-code`) changes from free to paid/subscription
2. Multiple agent profiles and cron jobs are pinned to that model
3. Every API call returns HTTP 403: "this model requires a subscription"
4. Cron jobs fail with `RuntimeError`, eventually crashing the interpreter
5. Systemd restarts the gateway, but fails because old PID is still lingering
6. Restart counter spirals (1,569+ in Jul 27 incident)
7. Gateway appears "frozen" — no cron jobs execute, no messages processed

## Detection

```bash
# Check for 403 errors in gateway logs
journalctl -u hermes-gateway-*.service --since "1 hour ago" | grep -c "requires a subscription"

# Check restart counters
systemctl list-units --type=service | grep hermes | while read u _; do
  count=$(systemctl show "$u" -p NRestarts 2>/dev/null | cut -d= -f2)
  [ "$count" -gt 10 ] && echo "$u: $count restarts"
done

# Find profiles still using broken models
for p in /home/successbrian/.hermes/profiles/*/config.yaml; do
  model=$(grep 'default:' "$p" | head -1 | awk '{print $2}')
  [ "$model" = "kimi-k2.7-code" ] && echo "BROKEN: $(basename $(dirname $p)) → $model"
done
```

## Fix

1. **Kill the restart loop:** `sudo systemctl stop <service> && sudo systemctl disable <service>` if systemd is fighting a running process
2. **Fix the model:** `hermes config set model.default poolside/laguna-m.1:free -p <profile>` and `hermes config set model.provider kilocode -p <profile>`
3. **Restart:** `sudo systemctl restart <service>`
4. **Verify:** `journalctl -u <service> --since "1 min ago" | grep -i error`

## Recommended free models (KiloCode, as of Jul 27):
- `poolside/laguna-m.1:free` — general purpose, 262K context
- `nvidia/nemotron-3-super-120b-a12b:free` — strong reasoning, 262K context  
- `nvidia/nemotron-3-ultra-550b-a55b:free` — largest free model, 1M context
- `kilo-auto/free` — auto-routes to best available free model

Note: free models change often. Use `kilocode_model_sync` + `kilocode_model_status` to get current list.
