# AnythingLLM Systemd Port Conflict Troubleshooting

**Scenario**: `anythingllm-server.service` fails with `Error: listen EADDRINUSE: address already in use :::3000`.

## Root Cause

Two systemd units target the same port:
- `anythingllm.service` — canonical unit, runs on port 3000
- `anythingllm-server.service` — legacy duplicate, also tries port 3000

Both may be enabled. The legacy unit crashes in a restart loop (NRestarts can exceed 8000).

## Diagnosis

```bash
# 1. List all anythingllm units
systemctl list-unit-files | grep anythingllm

# 2. Check who owns port 3000
ss -tlnp | grep ':3000'

# 3. Check restart counters (high = loop)
systemctl show anythingllm-server.service -p NRestarts --value
systemctl show anythingllm-collector.service -p NRestarts --value
```

## Fix

```bash
# 1. Stop and disable the duplicate
sudo systemctl stop anythingllm-server.service
sudo systemctl disable anythingllm-server.service

# 2. Fix collector dependency if it points to the legacy unit
sudo sed -i 's/anythingllm-server.service/anythingllm.service/' /etc/systemd/system/anythingllm-collector.service

# 3. Reload and restart
sudo systemctl daemon-reload
sudo systemctl restart anythingllm-collector.service
```

## Collector 203/EXEC Failure

If `anythingllm-collector.service` fails with `status=203/EXEC`:
- Check `ExecStart` uses a valid binary (not a missing yarn wrapper)
- Verify with: `file <path-to-executable>` and `<executable> --version`
- If the configured binary is a broken symlink, switch to `node index.js` directly
