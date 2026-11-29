#!/usr/bin/env python3
"""AOEMRankRush site reachability check (PM QA, project aoemrankrush).

Requires https://aoemrankrush.com to serve a REAL site over HTTPS:
HTTP 200 on the product's own host, a non-trivial body, and no parked-page
markers. A Namecheap parked page fails — that is the point of the check.

Pass prints AOEMRANKRUSH_SITE_OK (exit 0); failure prints
AOEMRANKRUSH_SITE_FAIL with the reason and exits 1.
Baseline at registration (2026-11-15): FAIL — domain parked, nothing
deployed; see Intel Bridge capture #1800.
"""
import ssl
import sys
import urllib.request

URL = "https://aoemrankrush.com"
PARKED_MARKERS = ("parked", "domain for sale", "buy this domain")


def fail(reason):
    print(f"AOEMRANKRUSH_SITE_FAIL: {reason}")
    sys.exit(1)


def main():
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        URL, headers={"User-Agent": "sbos-qa/aoemrankrush-site-check"})
    try:
        with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
            status = resp.status
            final_host = urllib.request.urlparse(resp.geturl()).hostname or ""
            body = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        fail(f"HTTP {e.code} from {URL}")
    except Exception as e:
        fail(f"HTTPS to {URL} failed: {e}")
    if status != 200:
        fail(f"HTTP {status} from {URL}")
    if final_host not in ("aoemrankrush.com", "www.aoemrankrush.com"):
        fail(f"redirected off-domain to {final_host} (parked/forwarded)")
    low = body.lower()
    for marker in PARKED_MARKERS:
        if marker in low:
            fail(f"parked-page marker present: {marker!r}")
    if len(body) < 1500:
        fail(f"body too small for a real site ({len(body)} bytes)")
    print(f"AOEMRANKRUSH_SITE_OK: {URL} serves a real site "
          f"({len(body)} bytes)")
    sys.exit(0)


if __name__ == "__main__":
    main()
