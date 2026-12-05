#!/usr/bin/env python3
"""
check_thatsthem_scrapers.py — Monitor Alpha and Zero That's Them scrapers for the cron job.

This script is designed to be called by an hourly cron on Alpha to verify scraper health.
It checks:
1. Alpha scraper process (PID, uptime, log status)
2. Zero scraper via Tailscale status (online/offline)
3. Database pending counts
4. Rate limit state detection

Usage: python3 check_thatsthem_scrapers.py
Returns exit code 0 if scrapers are healthy, 1 if intervention needed.
"""

import subprocess
import sys
from datetime import datetime

def run_cmd(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return r.stdout.strip(), r.returncode
    except:
        return "", 1

def check_alpha_scraper():
    """Check Alpha's thatsthem_slow_scraper process."""
    output, code = run_cmd("pgrep -f 'thatsthem_slow_scraper.py'")
    if code != 0 or not output:
        return "DEAD", None, None
    
    pids = output.strip().split('\n')
    pid = pids[0] if pids else None
    
    # Get process uptime
    _, _ = run_cmd(f"ps -p {pid} -o etime --no-headers")
    uptime = _.strip() if _ else "unknown"
    
    # Check log for rate limit
    log_output, _ = run_cmd("tail -10 /home/successbrian/thatsthem_alpha.log 2>/dev/null")
    rate_limited = "RATE LIMITED" in log_output
    
    return "RUNNING", pid, {"uptime": uptime, "rate_limited": rate_limited, "log_tail": log_output[-200:]}

def check_zero_node():
    """Check if Zero node is online via Tailscale."""
    output, code = run_cmd("tailscale status --json 2>/dev/null | grep -q 'srv1485029'")
    if code == 0:
        return "ONLINE"
    return "OFFLINE"

def check_pending_leads():
    """Count pending phone-only leads for tracey_biller sources."""
    query = """psql -h /var/run/postgresql -U successbrian -d people_unified -t -c "SELECT COUNT(*) FROM people.people p WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers') AND p.primary_email IS NULL AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id) AND p.msv_date IS NULL" 2>/dev/null"""
    output, code = run_cmd(query)
    if code == 0 and output.isdigit():
        return int(output)
    return 0

def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] That's Them Scraper Health Check")
    print("=" * 50)
    
    # Alpha check
    alpha_status, alpha_pid, alpha_info = check_alpha_scraper()
    print(f"\nAlpha (k11-alpha):")
    print(f"  Status: {alpha_status}")
    if alpha_pid:
        print(f"  PID: {alpha_pid}")
        print(f"  Uptime: {alpha_info.get('uptime', 'unknown')}")
        if alpha_info.get('rate_limited'):
            print(f"  ⚠️ RATE LIMITED - waiting cooldown")
    
    # Zero check
    zero_status = check_zero_node()
    print(f"\nZero (srv1485029 / 100.118.196.66):")
    print(f"  Status: {zero_status}")
    
    # Pending leads
    pending = check_pending_leads()
    print(f"\nPending leads (tracey_biller, MSV not run): {pending}")
    
    print(f"\n{'=' * 50}")
    
    # Return code for cron
    if alpha_status == "DEAD" and zero_status == "OFFLINE":
        print("CRITICAL: Both scrapers offline")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())