---
title: SearXNG Endpoint Discovery — Port-Sweep + Body-Discrimination Technique
author: Altair
created: 2026-08-27
---

# SearXNG Endpoint Discovery

Use when a SearXNG-dependent script (e.g. `grade_infra_local.py`) silently falls
back to a flat markup (`price * 1.4`) instead of real market comps, even though
systemd shows SearXNG worker daemons as `active`.

## The Problem

SearXNG has two separate layers:

1. **Worker daemons** (systemd: `searxng-worker`, `searxng-worker2`, `searxng-results-bridge`,
   `searxng-name-resolver`) — these *consume* scrape jobs. They are almost always running.
2. **Web search HTTP API** — the webapp that serves `/<search?q=...&format=json>`. This can
   be down, masked, or proxied behind a reverse-proxy that routes differently on localhost
   vs. the external interface.

All worker daemons active ≠ web search API reachable.

## The Port-Sweep + Body-Discrimination Technique

Sweep candidate ports **on both `127.0.0.1` AND the host's external IP**. For each
endpoint, capture the HTTP status code AND the first ~60 bytes of the response body:

```bash
for host in 127.0.0.1 100.118.196.66; do
  for port in 8888 8889 8890 8891 8080 8000 4000 8081 8090; do
    body=$(curl -sS "http://${host}:${port}/search?q=test&format=json" 2>/dev/null | head -c 60)
    code=$(curl -sS -o /dev/null -w "%{http_code}" "http://${host}:${port}/search?q=test&format=json" 2>/dev/null)
    echo "${host}:${port} -> http=${code} body='${body}'"
  done
done
```

### Interpreting the sweep — discriminate the body, not just the status code

| Body begins with | Meaning | Is it SearXNG? |
|---|---|---|
| `{"query": "test", "number_of_results": ...` | Real SearXNG JSON | YES — use this endpoint |
| `OK` (plain text) | Node/proxy health-check stub | NO — a load balancer/proxy returning a liveness probe, not search results |
| `<!DOCTYPE html>` or HTML | HTML search page (not JSON) | NO — wrong path/format |
| `Connection refused` / `000` | Nothing listening on this port | NO — dead port |
| `{"query": "test", "results": [], ...unresponsive_engines...}` | SearXNG JSON but engines down | JSON-valid but engines failing — degraded |

**Key insight:** A `200 OK` with body `OK` is NOT SearXNG — it is a health-check
stub. Always verify the response body contains `"results"` or `"query"` keys.

## K11 Alpha — Verified Configuration (Aug 27 2026)

| Target | Result | Notes |
|--------|--------|-------|
| `127.0.0.1:8888/search` | `200 OK` body=`OK` | `node` reverse-proxy (PID 28021) liveness stub — NOT search |
| `127.0.0.1:8889/search` | `connection refused` | Dead port — `searxng-native.service` is masked |
| `127.0.0.1:8080` | `404` | Other service |
| `127.0.0.1:8091` | `404` | Other service |
| `100.118.196.66:8888/search` | `200` JSON with results | Real SearXNG webapp — use this |
| `127.0.0.1:8891` | JSON but engines timing out | SearXNG format but engines unresponsive |
| `127.0.0.1:8890` | `400 Bad Request` | Not the right endpoint |

**Canonical endpoint for graders:** `http://100.118.196.66:8888/search?q=<query>&format=json`

## Why `grade_infra_local.py` Was Broken

The script (line 14) was hardcoded to `http://127.0.0.1:8889/search`:

```python
url = f"http://127.0.0.1:8889/search?q={q}&format=json"  # DEAD — connection refused
```

`searxng_search()` (line 11) catches all exceptions and returns `None`. The caller
(lines 80-82) then falls back to `price * 1.4`:

```python
mkt = searxng_search(title[:60])
if not mkt:
    mkt = float(price) * 1.4   # flat 1.4x markup, NO market validation
```

**Result:** 23 `infra_sourcing` listings got inflated `market_value` (ratio exactly
~ 1.4x price) instead of real SearXNG market comps. After the fix
(`100.118.196.66:8888`), real prices are extracted (e.g. Xeon E5-2697 v2 -> $92
real comp vs $140 flat markup).

## Generalizable Pattern

This technique applies to any service behind a reverse-proxy that returns different
responses on `127.0.0.1` vs. the external IP. The sequence:

1. `ss -tlnp | grep <port>` - find which process owns the port
2. `ps aux | grep <pid>` - confirm it is a proxy, not the real service
3. Sweep localhost + external IP, capture body (not just HTTP code)
4. Discriminate: "results" key = real API; "OK" = health stub
5. Check `systemctl status <service>` and look for "masked" status

## See Also

- `references/infra-grader-diagnostics.md` - full "Graded 0 items" diagnostic flow
- `searxng-qwen-pipeline` skill - SearXNG + Qwen agent-to-agent search queue pattern
