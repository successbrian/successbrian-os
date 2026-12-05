# Zero SOCKS5 Proxy Troubleshooting — Aug 22, 2026

## Problem
Firefox scrapers assigned to Zero node were falling back to Alpha direct IP because the SOCKS5 tunnel was down. Cloudflare blocked all Firefox traffic aggressively (every 30-70s) while Chromium scrapers on Alpha continued working.

## Root Cause
- Zero SOCKS5 proxy tunnel was DOWN
- SSH auth not configured on Zero (`srv1485029.tail957751.ts.net`)
- Firefox scrapers (assigned to Zero) fell back to Alpha direct IP
- Cloudflare saw all traffic from single IP (Alpha: 100.118.53.47) → blocked aggressively
- Chromium scrapers on Alpha (direct, with stealth patches) continued working

## Log Evidence (Aug 22, 2026)
```
[MSV1] 🚫 Cloudflare blocked — resets task to pending
[MSV1] ⏸️ Cooling down 37s (block #1)...
[MSV1] 🚫 Cloudflare blocked — resets task to pending
[MSV1] ⏸️ Cooling down 38s...
[MSV1] 🚫 Cloudflare blocked — resets task to pending
[MSV1] ⏸️ Cooling down 47s...
[MSV1] 🚫 Cloudflare blocked — resets task to pending
[MSV1] ⏸️ Cooling down 72s...
```

## Fix
```bash
# 1. Set up SSH key (one-time):
ssh-copy-id successbrian@srv1485029.tail957751.ts.net

# 2. Start SOCKS5 tunnel:
ssh -D 1080 -f -N -o StrictHostKeyChecking=no -o ServerAliveInterval=60 successbrian@srv1485029.tail957751.ts.net

# 3. Verify:
curl -x socks5://127.0.0.1:1080 -s https://httpbin.org/ip
# Should return: {"origin":"100.118.196.66"}
```

## After Tunnel Up
- Firefox scrapers route through Zero's IP (100.118.196.66)
- Chromium scrapers stay on Alpha (100.118.53.47)
- Two independent IPs → Cloudflare sees distributed traffic → blocks stop

## Verification
```bash
python3 /home/unified_people_pipeline/pipeline/proxy_router.py
# Should show:
#   msv-firefox@1-2 → alpha (direct)
#   msv-scraper@1-2 → alpha (direct)
#   msv-scraper@3-10 → zero via socks5://100.118.196.66:1080
# Zero proxy: AVAILABLE
```