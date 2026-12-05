# Multi-IP Proxy Router Architecture

Deployed Jul 31, 2026. Routes MSV scrapers through multiple Tailscale IPs to evade Cloudflare rate limiting.

## Network Topology

Alpha (100.118.53.47) — direct exit. Zero (100.118.196.66) — SOCKS5 proxy exit.
4 scrapers direct (Alpha IP), 4 scrapers proxied (Zero IP).

## Activation

```bash
ssh -D 1080 -f -N successbrian@srv1485029.tail957751.ts.net
```

## Playwright Integration

```python
proxy_url = get_scraper_proxy(scraper_id)
if proxy_url:
    browser = await p.firefox.launch(proxy={"server": proxy_url}, ...)
```

## Graceful Degradation

Zero proxy unavailable → automatic fallback to direct Alpha connection.
