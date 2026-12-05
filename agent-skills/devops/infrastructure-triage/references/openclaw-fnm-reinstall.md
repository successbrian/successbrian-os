# OpenClaw Reinstall via fnm — Aug 2026

## Symptoms
- `openclaw plugins list` fails: `Cannot find module './frame'`
- `openclaw doctor` fails with same module error
- `npm search` fails: `Cannot find module './vendors.json'`
- Gateway still runs (old version in memory) but CLI is broken

## Root Cause
Node.js packages corrupted — missing dist files in the global node_modules. 
Often happens after a node version change where npm packages were installed under 
a different version's tree.

## Fix Procedure

```bash
# 1. Check current node version and fnm setup
fnm --version
fnm list
node --version

# 2. Uninstall and reinstall node
fnm uninstall <version>
fnm install <version>
fnm use <version>
fnm default <version>

# 3. Verify node+npm work
node --version && npm --version

# 4. Reinstall OpenClaw globally
npm install -g openclaw@latest

# 5. Check OpenClaw version matches node version  
# The npm global bin path depends on which node version is active
which openclaw
openclaw --version

# 6. Update systemd service to use new node path
# Service file hardcodes the node binary path:
#   ExecStart=/home/successbrian/.local/share/fnm/node-versions/vXX.XX.X/installation/bin/openclaw
#   Environment=PATH=...vXX.XX.X/installation/bin:...
sudo sed -i 's|v22.22.2|v22.22.3|g' /etc/systemd/system/openclaw-gateway.service
sudo systemctl daemon-reload
sudo systemctl restart openclaw-gateway.service

# 7. If gateway gets stuck deactivating (stop-sigterm):
sudo systemctl kill openclaw-gateway.service
sudo systemctl kill -s SIGKILL openclaw-gateway.service  # if still stuck
sudo systemctl reset-failed openclaw-gateway.service
sudo systemctl start openclaw-gateway.service
```

## Pitfalls
- **OpenClaw version requires minimum Node version** — check `npm install` output for EBADENGINE warnings. OpenClaw 2026.7.1-2 requires Node >=22.22.3.
- **Immutable file attribute** — `~/.openclaw/openclaw.json` may have `chattr +i` set. Remove with `sudo chattr -i` before editing, reapply after.
- **fnm `default` command** — use `fnm default <version>` to set the default, not `fnm use`.
- **Service file has hardcoded paths** — must update PATH and ExecStart when node version changes.
