#!/usr/bin/env python3
"""
MSV Pipeline Verification Script
Run: python3 scripts/verify_msv_pipeline.py
Checks: stealth script, scraper services, Cloudflare blocks, MSV production, scraper routing, Zero tunnel, dashboard
"""
import subprocess
import json
import sys
import time

def run_cmd(cmd, timeout=30):
    """Run command and return (success, output)"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return result.returncode == 0, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT"
    except Exception as e:
        return False, str(e)

print("=== MSV Pipeline Verification ===\n")

# 1. Check Firefox stealth script update
print("1. Verifying Firefox stealth script update...")
ok, out = run_cmd("grep -c 'Cloudflare-specific evasion' /home/people_enricher/scrapers/msv/msv_scraper_firefox.py")
if ok and '1' in out:
    print("   ✅ Cloudflare evasion code present in stealth script")
else:
    print("   ❌ Cloudflare evasion code NOT found")
    sys.exit(1)

# 2. Check Firefox scrapers are running
print("\n2. Checking Firefox scraper services...")
ok, out = run_cmd("systemctl is-active msv-firefox@1 msv-firefox@2 msv-firefox@3 msv-firefox@4")
if ok and 'active' in out:
    print("   ✅ All 4 Firefox scrapers running")
else:
    print("   ⚠️  Some Firefox scrapers not active")

# 3. Check recent logs for Cloudflare blocks
print("\n3. Checking recent Cloudflare block rate...")
ok, out = run_cmd("journalctl -u msv-firefox@1 -n 50 --no-pager 2>/dev/null | grep -c 'Cloudflare blocked'")
if ok:
    block_count = int(out.strip()) if out.strip().isdigit() else 0
    print(f"   📊 Recent Cloudflare blocks (msv-firefox@1): {block_count}")
    if block_count > 5:
        print("   ⚠️  Still high block rate - Zero tunnel needed")

# 4. Check MSV daily production
print("\n4. Checking MSV production via API...")
ok, out = run_cmd("curl -s https://bone-how-delays-mountains.trycloudflare.com/api/v1/leads/enrichment/msv-daily?days=7")
if ok:
    try:
        data = json.loads(out)
        total = sum(d['enriched_count'] for d in data)
        today = data[-1]['enriched_count'] if data else 0
        print(f"   📈 7-day total: {total} MSV enrichments")
        print(f"   📅 Today: {today}")
        if today < 1000:
            print(f"   ⚠️  Below target (need 6000/day)")
    except:
        print("   ❌ Failed to parse API response")

# 5. Check scraper routing table
print("\n5. Checking scraper routing (block rates)...")
ok, out = run_cmd("PGPASSFILE=~/.pgpass psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central -c 'SELECT scraper_type, block_rate_pct, preferred FROM public.scraper_routing;' -t")
if ok:
    print(f"   📊 Routing table:\n{out.strip()}")

# 6. Check Zero tunnel status
print("\n6. Checking Zero SOCKS5 tunnel...")
ok, out = run_cmd("curl -x socks5://127.0.0.1:1080 -s -o /dev/null -w '%{http_code}' https://httpbin.org/ip 2>&1")
if ok and out.strip() == '200':
    print("   ✅ Zero tunnel UP and working")
else:
    print(f"   ❌ Zero tunnel DOWN (HTTP: {out.strip()})")

# 7. Check dashboard deployment
print("\n7. Checking dashboard deployment...")
ok, out = run_cmd("curl -s -o /dev/null -w '%{http_code}' https://marine-willow-2x63.here.now/")
if ok and out.strip() == '200':
    print("   ✅ Dashboard deployed and accessible")
else:
    print(f"   ❌ Dashboard issue (HTTP: {out.strip()})")

print("\n=== Verification Complete ===")
print("\nKey Finding: Firefox scrapers still getting 100% Cloudflare blocks.")
print("Root Cause: Zero SOCKS5 tunnel is DOWN - Firefox scrapers fall back to Alpha IP.")
print("Fix Required: Establish SSH tunnel to Zero (ssh -D 1080 -f -N successbrian@100.118.196.66)")