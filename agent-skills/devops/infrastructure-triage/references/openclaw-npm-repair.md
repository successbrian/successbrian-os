# OpenClaw & npm Repair Pattern

## Symptoms
- `openclaw` CLI fails: "Cannot find module './frame'" or similar missing dist file errors
- `npm` commands fail: "Cannot find module './vendors.json'"
- `openclaw plugins list` or `openclaw doctor` crashes
- Node packages appear corrupted — dist files missing from node_modules

## Root Cause
The Node.js installation (managed by fnm) has corrupted npm packages. This can happen after node version upgrades, disk issues, or partial installs.

## Fix Sequence

### 1. Check current state
```bash
fnm list          # see installed versions
node --version    # current node
npm --version     # likely broken
openclaw --version  # likely broken
```

### 2. Reinstall Node
```bash
fnm uninstall <version>   # e.g., 22.22.2
fnm install <version>     # fresh install
fnm use <version>
fnm default <version>     # persist
```

### 3. Verify npm works
```bash
node --version
npm --version   # should work now
```

### 4. Reinstall OpenClaw
```bash
npm install -g openclaw@latest
openclaw --version  # verify
```

### 5. Update systemd service (if gateway was running)
The old service file has hardcoded paths to the old node version. Update:
```bash
# Check service file
cat /etc/systemd/system/openclaw-gateway.service | grep 'v22'

# Update all references to the new version
sudo sed -i 's|v22.22.2|v22.22.3|g' /etc/systemd/system/openclaw-gateway.service
sudo systemctl daemon-reload
sudo systemctl reset-failed openclaw-gateway.service
sudo systemctl start openclaw-gateway.service
```

### 6. Verify gateway
```bash
sudo systemctl status openclaw-gateway.service
curl -s http://localhost:18789/ | head -3  # web UI should respond
```

## Pitfalls
- **Stuck deactivating:** Old gateway may hang on stop. Force: `sudo systemctl kill -s SIGKILL openclaw-gateway.service`
- **Node version mismatch:** OpenClaw may require a specific node version. Check `npm install` warnings for engine requirements and install the right version via fnm.
- **Immutable config:** `~/.openclaw/openclaw.json` may have `chattr +i` set. Remove with `sudo chattr -i` before editing, re-apply after.
- **PATH in service file:** If using fnm, the service file has a hardcoded PATH to the node installation bin. Must update when node version changes.
