# KVM Slice Scraper Pattern (Disposable Scraping)

## When to Use
- Existing scraper nodes offline (Foxtrot4)
- Need to clear lead backlog quickly
- Budget-constrained experimentation (<$20/mo)
- Geo-diverse IPs needed for rate limiting

## Architecture
```
KVM Slice (1-3GB RAM) → Playwright Scraper → A2A Hub → N8N Workflow → people_unified DB
         ↓
   Disposable IP ← N8N can recreate instance when account banned
```

## N8N Integration Pattern

### Local N8N Deployment
- Run N8N on Alpha (port 5678) or dedicated container
- N8N endpoints: `/webhook/scrape-trigger`, `/webhook/lead-result`
- Use N8N's HTTP Request node to call scraper scripts on KVM slices
- KVM scrapers call back to N8N webhook on completion

### KVM Scraper Workflow
1. N8N webhook receives batch of person IDs
2. N8N triggers KVM scraper via SSH command node
3. Scraper runs with isolated browser context
4. Results posted back to N8N webhook
5. N8N writes to `people_unified` via PostgreSQL node

## KVM Configuration

### Browser Setup
```bash
# On KVM slice
python3 -m venv venv
source venv/bin/activate
pip install playwright playwright-stealth
python3 -m playwright install chromium
```

### Database Connection
- Use Tailscale IP: `100.118.53.47:5432`
- DB user: `mantis_user` (scraper permissions)
- SSL: Required if not on Tailscale network

### Startup Script
```bash
#!/bin/bash
# /home/scraper/kvm_scrape_batch.sh
source /home/scraper/venv/bin/activate
python3 /home/scraper/kvm_scraper.py --ids="$1" --callback="http://n8n.local:5678/webhook/lead-result"
```

## Cost-Benefit Framework

| Node | Cost/mo | Leads/24h | Value |
|------|---------|-----------|-------|
| KVM ($2) | $2 | ~200 | $250+/day if 3.3% convert |
| Foxtrot4 | $0 (owned) | 0 (offline) | N/A |
| EVO-X2 | $1,499 | 5,000+ | Training + inference |

**Rule**: $10 KVM investment unlocks $750/mo — 75x ROI before buying hardware

## Troubleshooting

### Common Failures
1. **SSH timeout after account ban** - Expected. N8N recreates instance
2. **Cloudflare Turnstile** - Use `playwright-stealth` on KVM
3. **IP-based blocking** - Multiple KVM slices provide IP diversity
4. **Bandwidth throttling** - KVM bandwidth ~100Mbps (sufficient for scraping)

### Recovery Pattern
If KVM slice dies:
1. N8N webhook timeout detected (30s-2min)
2. N8N triggers `create-kvm-scraper` workflow
3. New slice provisions with pre-baked image
4. Processing resumes automatically