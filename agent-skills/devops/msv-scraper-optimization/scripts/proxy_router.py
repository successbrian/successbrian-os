#!/usr/bin/env python3
"""
MSV Proxy Router — manages multi-IP scraping via Tailscale SOCKS5 proxy.
Checks proxy availability and returns per-scraper assignments.

Usage: python3 proxy_router.py
"""
import json, os, subprocess, socket

NODES = {
    "alpha": {"ip": "100.118.53.47", "proxy": None, "max_scrapers": 4},
    "zero": {"ip": "100.118.196.66", "proxy": "socks5://100.118.196.66:1080", "max_scrapers": 8},
}

SCRAPER_ASSIGNMENTS = {
    "msv-scraper@1": "zero", "msv-scraper@2": "zero",
    "msv-scraper@3": "zero", "msv-scraper@4": "zero",
    "msv-scraper@5": "zero", "msv-scraper@6": "zero",
    "msv-scraper@7": "zero", "msv-scraper@8": "zero",
    "msv-scraper@9": "zero", "msv-scraper@10": "zero",
    "msv-firefox@1": "zero", "msv-firefox@2": "zero",
    "msv-firefox@3": "zero", "msv-firefox@4": "zero",
    "msv-firefox@5": "zero", "msv-firefox@6": "zero",
    "msv-firefox@7": "zero", "msv-firefox@8": "zero",
}

def check_proxy(node_name):
    node = NODES.get(node_name, {})
    if not node.get("proxy"):
        return True
    try:
        host = node["proxy"].split("://")[1].split(":")[0]
        port = int(node["proxy"].split(":")[-1])
        s = socket.create_connection((host, port), timeout=3)
        s.close()
        return True
    except:
        return False

def get_scraper_proxy(scraper_id):
    node_name = SCRAPER_ASSIGNMENTS.get(scraper_id, "alpha")
    node = NODES.get(node_name, {})
    proxy = node.get("proxy")
    if proxy and not check_proxy(node_name):
        print(f"[proxy-router] WARNING: {node_name} proxy down, {scraper_id} using direct")
        return None
    return proxy

if __name__ == "__main__":
    print("=== MSV Proxy Assignments ===")
    for sid in sorted(SCRAPER_ASSIGNMENTS):
        proxy = get_scraper_proxy(sid)
        node = SCRAPER_ASSIGNMENTS[sid]
        print(f"  {sid:20s} → {node:6s} {'via ' + proxy if proxy else '(direct)'}")
    print(f"\nZero proxy: {'AVAILABLE' if check_proxy('zero') else 'DOWN (needs SSH tunnel)'}")
    print("Activate: ssh -D 1080 -f -N successbrian@srv1485029.tail957751.ts.net")
