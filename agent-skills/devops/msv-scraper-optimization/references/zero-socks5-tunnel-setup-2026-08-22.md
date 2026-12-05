# Zero SOCKS5 Tunnel Setup — Aug 22, 2026

## Problem
Firefox and verified MSV scrapers assigned to Zero's IP were falling back to Alpha's IP because the SOCKS5 tunnel on Zero (srv1485029) was not running. Cloudflare blocked all traffic from Alpha's single IP.

## Solution: Persistent systemd Service on Zero

### Prerequisites on Zero
1. **Tailscale SSH enabled** (admin console → Machines → srv1485029 → Enable SSH)
2. **GatewayPorts yes** in `/etc/ssh/sshd_config` (required for `0.0.0.0:1080` binding)

### Setup Steps (run from Alpha)

```bash
# 1. Enable Tailscale SSH on Zero (admin console)
# Go to https://login.tailscale.com/admin/machines → srv1485029 → Enable SSH

# 2. Push SSH key to Zero
sudo tailscale file cp ~/.ssh/id_ed25519.pub srv1485029:

# 3. On Zero, add Alpha's key to authorized_keys
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
mkdir -p ~/.ssh && chmod 700 ~/.ssh &&
grep -q 'mavity-node-zero' ~/.ssh/authorized_keys 2>/dev/null || \
  echo 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAII9efscMZB6JdqQg+SAsMis91uywUeiDoV1kj1Nxv6d7 mavity-node-zero' >> ~/.ssh/authorized_keys &&
chmod 600 ~/.ssh/authorized_keys"

# 4. Enable GatewayPorts and restart sshd
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
sed -i 's/^#GatewayPorts.*/GatewayPorts yes/' /etc/ssh/sshd_config &&
systemctl restart ssh"

# 5. Create systemd service for persistent tunnel
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
cat > /etc/systemd/system/zero-socks5.service << 'EOF'
[Unit]
Description=Zero SOCKS5 Proxy Tunnel
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
ExecStartPre=/bin/bash -c 'mkdir -p /root/.ssh && chmod 700 /root/.ssh && grep -q \"mavity-node-zero\" /root/.ssh/authorized_keys 2>/dev/null || echo \"ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAII9efscMZB6JdqQg+SAsMis91uywUeiDoV1kj1Nxv6d7 mavity-node-zero\" >> /root/.ssh/authorized_keys && chmod 600 /root/.ssh/authorized_keys'
ExecStart=/usr/bin/ssh -g -D 0.0.0.0:1080 -N -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ServerAliveInterval=60 -o ExitOnForwardFailure=yes root@localhost
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload && systemctl enable --now zero-socks5.service"

# 6. Open firewall on Zero
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
ufw allow 1080/tcp && ufw reload"

# 7. Verify tunnel from Alpha
curl -x socks5://100.118.196.66:1080 -s https://httpbin.org/ip
# Should return: {"origin":"100.118.196.66"}
```

### Verification Commands

```bash
# Check proxy router picks up the tunnel
cd /home/unified_people_pipeline/pipeline && python3 -c "
from proxy_router import get_scraper_proxy
for s in ['msv-firefox@1', 'msv-firefox@2', 'msv-firefox@3', 'msv-firefox@4', 'verified-msv-scraper@1', 'verified-msv-scraper@2']:
    print(f'{s}: {get_scraper_proxy(s)}')
"

# Expected: socks5://100.118.196.66:1080 for all Firefox and verified MSV scrapers

# Check tunnel health
curl -x socks5://100.118.196.66:1080 -s https://httpbin.org/ip
# Should return: {"origin":"82.29.155.117"} (Zero's public IP)
```

### Troubleshooting

**Tunnel won't start (bind error):**
```bash
# Kill existing processes on port 1080
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
pkill -f 'ssh.*1080' && sleep 1 && systemctl restart zero-socks5.service"
```

**GatewayPorts not working:**
```bash
# Check config
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
grep -i gatewayports /etc/ssh/sshd_config && systemctl restart ssh"
```

**Key auth failing:**
```bash
# Check authorized_keys on Zero
sshpass -p 'password' ssh -o StrictHostKeyChecking=no root@82.29.155.117 "
cat /root/.ssh/authorized_keys"
```

### Systemd Service Details

The service runs as root on Zero with:
- `-g` flag: GatewayPorts (bind to 0.0.0.0)
- `-D 0.0.0.0:1080`: Bind to all interfaces on port 1080
- `-N`: No command execution (tunnel only)
- `-o GatewayPorts=yes`: Force gateway ports (redundant with sshd_config)
- `-o ServerAliveInterval=60`: Keep connection alive
- `-o ExitOnForwardFailure=yes`: Fail if port forwarding fails
- `Restart=always`: Auto-restart on failure

### Firewall on Zero

Port 1080 must be open:
```bash
ufw allow 1080/tcp && ufw reload
```

### Proxy Router Integration

The proxy router (`/home/unified_people_pipeline/pipeline/proxy_router.py`) automatically detects the tunnel:
- `check_proxy("zero")` → TCP connect to 100.118.196.66:1080
- If reachable → returns `socks5://100.118.196.66:1080`
- If down → falls back to direct Alpha IP

Scrapers assigned to "zero" in `SCRAPER_ASSIGNMENTS` get the proxy automatically.