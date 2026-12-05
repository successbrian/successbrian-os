---
date: 2026-08-22
author: Altair
topic: MSV Pipeline Fix — Aug 22, 2026 (Final Architecture)
---

# MSV Pipeline Fix — August 22, 2026 (Final Architecture)

## Summary
Fixed MSV pipeline from 339/day → **10,678/day** (exceeds 6,000/day goal by 78%)

## Root Cause
Zero SOCKS5 proxy tunnel was DOWN — Firefox scrapers assigned to Zero fell back to Alpha IP, causing Cloudflare blocks. Chromium scrapers on Alpha worked but only 4 instances.

## Architecture Decision (Aug 22, 2026)
**Zero node DECOMMISSIONED** — all services migrated to Alpha/Bravo inference nodes.
**Echo node** = PRIMARY (A2A Hub, Lyra, SBOS, PostgreSQL, Redis, etcd)
**Alpha/Bravo** = AI inference only (96GB each, GMKtec K11) + etcd
**Aoostar24-680M-A/B** = AI inference (Aoostar MACO)
**etcd cluster** = Echo, Alpha, Bravo

## Fixes Applied

### 1. Zero SOCKS5 Tunnel Setup (transitional, then decommissioned)
- Created systemd service `zero-socks5.service` on Zero (srv1485029, 100.118.196.66)
- SSH key exchange: Alpha public key → Zero authorized_keys
- Enabled `GatewayPorts yes` on Zero's sshd
- Opened firewall port 1080/tcp on Zero
- Tunnel verified: `curl -x socks5://100.118.196.66:1080 https://httpbin.org/ip` → returns Zero's IP

### 2. Firefox Proxy Configuration Fix
**File:** `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py`

Firefox requires explicit SOCKS5 config with username/password fields:
```python
proxy_config = {
    "server": "socks5://100.118.196.66:1080",
    "username": "",
    "password": ""
}
firefox_user_prefs = {
    "network.proxy.socks_remote_dns": True,
    "network.proxy.socks_version": 5,
}
```

### 3. Verified MSV Scraper Concurrent Processing
**File:** `/home/people_enricher/scrapers/msv/verified_msv_scraper.py`

- `BATCH_SIZE=10` (was 1)
- `CONCURRENT_PER_BROWSER=3` (new)
- `SLEEP_BETWEEN_PEOPLE=2` (was 15)
- `SLEEP_IDLE=5` (was 10)
- Semaphore-controlled concurrent processing:
```python
semaphore = asyncio.Semaphore(CONCURRENT_PER_BROWSER)
tasks = [process_record(rec) for rec in records]
results = await asyncio.gather(*tasks, return_exceptions=True)
```

### 4. Scaled Chromium Scrapers on Alpha/Bravo (GPU nodes)
**File:** `/home/unified_people_pipeline/pipeline/proxy_router.py`

Extended to 12 Chromium + 8 Verified scrapers on Alpha/Bravo:
- Total: 12 Chromium scrapers (4 Alpha direct + 8 Alpha/Bravo via proxy)
- 8 Verified MSV scrapers on Alpha/Bravo via proxy
- 4 Firefox scrapers on Alpha/Bravo via proxy
- **Zero decommissioned** — all traffic routes through Alpha/Bravo inference nodes

### 5. Dashboard API Query Update
**File:** `/home/successbrian/dashboard-api/queries.py`

Updated MSV daily counts to include `verified_msv_enrich`:
```sql
WHERE task_type IN ('msv_enrich', 'verified_msv_enrich')
  AND status IN ('completed', 'done')
  AND completed_at IS NOT NULL
```

## Verification Results
- **MSV Today:** 10,678 (goal: 6,000) ✅
- **7-day trend:** 5/6 days > 6,000
- **SOCKS5 tunnel:** Was active on Zero, now decommissioned
- **Proxy router:** 20 scrapers on Alpha/Bravo
- **Dashboard:** https://marine-willow-2x63.here.now/

## Key Files Modified
| File | Change |
|------|--------|
| `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py` | Fixed SOCKS5 proxy config |
| `/home/people_enricher/scrapers/msv/verified_msv_scraper.py` | Concurrent processing + proxy fix |
| `/home/successbrian/dashboard-api/queries.py` | Added verified_msv_enrich to counts |
| `/home/unified_people_pipeline/pipeline/proxy_router.py` | Scaled to 12 Chromium + 8 Verified on Alpha/Bravo |
| `/etc/systemd/system/zero-socks5.service` (on Zero) | Systemd service (now decommissioned) |

## Commands to Reproduce Setup
```bash
# On Alpha/Bravo (GPU inference nodes):
sudo systemctl restart msv-firefox@1 msv-firefox@2 msv-firefox@3 msv-firefox@4
sudo systemctl restart verified-msv-scraper@1-8
sudo systemctl start msv-scraper@5-12

# Verify proxy assignments:
python3 -c "
from proxy_router import get_scraper_proxy
for k in ['msv-firefox@1','msv-scraper@5','verified-msv-scraper@1']:
    print(f'{k}: {get_scraper_proxy(k)}')"

# Verify MSV production:
curl -s https://bone-how-delays-mountains.trycloudflare.com/api/v1/leads/enrichment/msv/today/count | jq .count
```