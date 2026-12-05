# SearXNG Docker Container — Local Instance (Aug 28, 2026)

## Container Identity

| Property | Value |
|----------|-------|
| Container name | `searxng-alpha` |
| Image | `searxng/searxng:latest` |
| Host port | 8891 → container 8080 |
| Web server | granian (ASGI), Python 3.14 |
| Restart command | `docker restart searxng-alpha` |

## Settings File — The Critical Path

**The container's settings file is read-only inside the container (bind-mounted as `:ro`).** Edit the HOST path, then restart.

| Path | Location | Notes |
|------|----------|-------|
| Host settings | `/opt/searxng-config/settings.yml` | **WRITABLE by host root** — edit here |
| Container settings | `/etc/searxng/settings.yml` | **RO inside container** — do not edit |
| Internal env | `__SEARXNG_SETTINGS_PATH=/etc/searxng/settings.yml` | Set inside container |
| Template (fallback) | `/usr/local/searxng/searx/settings.yml` | Used only if target doesn't exist |

The entrypoint copies from the template only if `/etc/searxng/settings.yml` doesn't exist. Once created it's read-only. **Always edit the HOST path** (`/opt/searxng-config/settings.yml`), then `docker restart searxng-alpha`.

To update settings:
```bash
sudo tee /opt/searxng-config/settings.yml > /dev/null << 'EOF'
use_default_settings:
  engines:
    keep_only:
      - hn_algolia
      - bing
      - mojeek
      - qwant
      - duckduckgo
EOF
docker restart searxng-alpha
```

## Engine Status (Aug 28, 2026)

| Engine | Status | Notes |
|--------|--------|-------|
| `bing` | ✅ **WORKS** | General web search, returns results reliably |
| `hn_algolia` | ✅ Works | Hacker News search |
| `qwant` | ❌ Access denied | Blocked |
| `mojeek` | ❌ Access denied | Blocked |
| `duckduckgo` | ❌ Timeout | Times out |

**Only `bing` returns results reliably.** For script integration, always specify `&engines=bing` in the URL:
```
http://127.0.0.1:8891/search?q=<query>&format=json&engines=bing
```

## Grader Integration

`grade_infra_local.py` uses this pattern:
```python
url = f"http://127.0.0.1:8891/search?q={q}&format=json&engines=bing"
```

This was updated Aug 28 from the old Node Zero URL (`100.118.196.66:8888`) which is deprecated.

## Diagnostics

```bash
# Check if container is running
docker ps | grep searxng-alpha

# Test search
curl "http://127.0.0.1:8891/search?q=test&format=json&engines=bing"

# View current settings inside container
docker exec searxng-alpha cat /etc/searxng/settings.yml

# View host settings file
cat /opt/searxng-config/settings.yml

# Check engine status
curl "http://127.0.0.1:8891/search?q=test&format=json" 2>&1 | python3 -c "
import sys,json; d=json.load(sys.stdin)
print('Results:', len(d.get('results',[])))
print('Unresponsive:', d.get('unresponsive_engines',[]))
"
```

## Why Scripts Fail When Engines Are Broken

When all enabled engines are unresponsive, SearXNG returns `{"results": [], "unresponsive_engines": [...]}` with no results. The `grade_infra_local.py` `searxng_search()` function returns `None` on any exception or empty results, causing the grader to fall back to `price × 1.4`.

If the grader says "Graded 0 items" but items are in the queue, check:
1. `docker ps | grep searxng-alpha` — is the container running?
2. `curl "http://127.0.0.1:8891/search?q=test&engines=bing&format=json"` — does Bing return results?
3. If Bing is also failing, the Docker container's network may be broken — `docker restart searxng-alpha` often fixes it.
