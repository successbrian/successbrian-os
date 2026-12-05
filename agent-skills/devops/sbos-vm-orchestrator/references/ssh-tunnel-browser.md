# Remote Playwright via SSH CDP Tunnel

## Architecture

```
Hermes Agent (local)          Bot VM (remote)
┌─────────────────────┐       ┌─────────────────────┐
│ browser toolset     │       │ Playwright +        │
│                     │       │ Chromium            │
│ connect_over_cdp()  │◄──────┤ CDP port 9222       │
└─────────┬───────────┘       └──────────┬──────────┘
          │                              │
          │ SSH tunnel                   │
          ▼                              ▼
    ┌───────────────┐               ┌───────────────┐
    │ localhost:9222│  ◄──────────  │ localhost:9222│
    └───────────────┘               └───────────────┘
```

## SSH Tunnel Setup

```bash
# On local machine (where Hermes runs)
ssh -N -L 9222:localhost:9222 bot@bot-vm-7 -i ~/.ssh/bot_vm_keys/bot-olibo-lead-7

# Keep alive
ssh -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
    -N -L 9222:localhost:9222 bot@bot-vm-7 -i ~/.ssh/bot_vm_keys/bot-olibo-lead-7
```

## Systemd Service for Persistent Tunnel

```ini
# /etc/systemd/system/bot-cdp-tunnel.service
[Unit]
Description=CDP Tunnel for Bot VM
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=successbrian
ExecStart=/usr/bin/ssh -o ServerAliveInterval=30 \
    -o ServerAliveCountMax=3 \
    -o ExitOnForwardFailure=yes \
    -N -L 9222:localhost:9222 \
    bot@bot-vm-7 -i /home/successbrian/.ssh/bot_vm_keys/bot-olibo-lead-7
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

## Playwright Connection (Python)

```python
from playwright.async_api import async_playwright

async def connect_to_bot_browser(bot_vm_endpoint: str, ssh_key: str):
    """
    bot_vm_endpoint: "bot@10.0.1.47:22"
    ssh_key: path to private key
    """
    # Start SSH tunnel in background
    import subprocess
    tunnel = subprocess.Popen([
        'ssh', '-o', 'ServerAliveInterval=30',
        '-o', 'ServerAliveCountMax=3',
        '-o', 'ExitOnForwardFailure=yes',
        '-N', '-L', '9222:localhost:9222',
        bot_vm_endpoint, '-i', ssh_key
    ])
    
    try:
        # Wait for tunnel
        import time
        time.sleep(2)
        
        # Connect via CDP
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp("http://localhost:9222")
            # Use existing persistent context
            context = browser.contexts[0] if browser.contexts else await browser.new_context()
            page = await context.new_page()
            yield page
    finally:
        tunnel.terminate()
        tunnel.wait(timeout=5)
```

## Hermes Browser Toolset Integration

The `browser` toolset can be configured to use remote CDP:

```yaml
# In skill or config
browser:
  backend: "remote-cdp"
  cdp_endpoint: "http://localhost:9222"
  # Or auto-discover via vm_attach()
```

## Persistent Chrome Profile on Bot VM

The cloud-init template creates:
- `/home/bot/.config/chromium/` — persistent profile
- Daily snapshot via systemd timer: `/workspace/bot-name/chrome-profile-YYYY-MM-DD.tar.gz`
- On boot: restore latest snapshot if profile missing/corrupt

```bash
# Restore script (run at boot via cloud-init)
LATEST=$(ls -t /workspace/${BOT_NAME}/chrome-profile-*.tar.gz 2>/dev/null | head -1)
if [ -n "$LATEST" ] && [ ! -d /home/bot/.config/chromium ]; then
    tar -xzf "$LATEST" -C /home/bot/.config/
    chown -R bot:bot /home/bot/.config/chromium
fi
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `connect ECONNREFUSED` | Tunnel not up — check `systemctl status bot-cdp-tunnel` |
| `Target closed` | Chrome crashed — restart bot VM, it will restore profile |
| `Protocol error` | Version mismatch — ensure Playwright version matches Chromium on VM |
| Slow navigation | Network latency — consider running browser locally for low-latency tasks |

## Security Notes

- Tunnel binds to `localhost:9222` only — not exposed on network
- SSH key is per-bot, stored in Vault
- Chrome profile contains cookies/sessions — encrypted at rest via VM disk encryption
- No passwords in profile (disabled via Preferences)