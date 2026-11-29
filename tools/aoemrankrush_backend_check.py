#!/usr/bin/env python3
"""AOEMRankRush backend reachability check (PM QA, project aoemrankrush).

Reads VITE_SUPABASE_URL from the app's .env (hostname only — the anon key
is never read into output, printed, or stored), then requires:
  1. the Supabase project hostname resolves in DNS, and
  2. it answers HTTPS (any HTTP status counts as answering).

Pass prints AOEMRANKRUSH_BACKEND_OK (exit 0). Any failure prints
AOEMRANKRUSH_BACKEND_FAIL with the reason and exits 1.
Baseline at registration (2026-11-15): FAIL — hostname does not resolve;
see Intel Bridge capture #1800.
"""
import os
import socket
import ssl
import sys
import urllib.request

ENV_PATH = os.path.expanduser("~/vibecoder-projects/AOEMRankRush/.env")


def fail(reason):
    print(f"AOEMRANKRUSH_BACKEND_FAIL: {reason}")
    sys.exit(1)


def supabase_host():
    try:
        with open(ENV_PATH) as f:
            for line in f:
                line = line.strip()
                if line.startswith("VITE_SUPABASE_URL="):
                    url = line.split("=", 1)[1].strip().strip('"').strip("'")
                    return url.split("://", 1)[-1].split("/", 1)[0]
    except OSError as e:
        fail(f"cannot read .env: {e}")
    fail("VITE_SUPABASE_URL not found in .env")


def main():
    host = supabase_host()
    try:
        socket.getaddrinfo(host, 443)
    except socket.gaierror as e:
        fail(f"DNS does not resolve for {host}: {e}")
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        f"https://{host}/auth/v1/health",
        headers={"User-Agent": "sbos-qa/aoemrankrush-backend-check"})
    try:
        with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
            status = resp.status
    except urllib.error.HTTPError as e:
        status = e.code  # an HTTP answer still proves the project is alive
    except Exception as e:
        fail(f"HTTPS to {host} failed: {e}")
    print(f"AOEMRANKRUSH_BACKEND_OK: {host} resolves and answers HTTPS "
          f"(status {status})")
    sys.exit(0)


if __name__ == "__main__":
    main()
