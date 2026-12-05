#!/usr/bin/env python3
"""
Verify that all deployed msv-worker@* systemd units are listed in the
enrichment service monitor's SERVICES list. Catches coverage drift.

Usage: python3 scripts/verify-services-coverage.py [--monitor-path PATH]
"""
import re
import sys
import subprocess
import argparse

DEFAULT_MONITOR = "/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py"

def get_deployed_workers():
    """Get all msv-worker@N.service units from systemd."""
    result = subprocess.run(
        ["systemctl", "list-unit-files", "--type=service", "--pattern='msv-worker@*'", "--no-pager"],
        capture_output=True, text=True, timeout=10
    )
    deployed = set()
    for line in result.stdout.strip().splitlines():
        match = re.search(r"msv-worker@(\d+)\.service", line)
        if match:
            deployed.add(int(match.group(1)))
    return deployed

def get_monitored_workers(monitor_path):
    """Extract msv-worker@N entries from the monitor's SERVICES list."""
    with open(monitor_path) as f:
        content = f.read()
    monitored = set()
    for match in re.finditer(r'"msv-worker@(\d+)\.service"', content):
        monitored.add(int(match.group(1)))
    return monitored

def main():
    parser = argparse.ArgumentParser(description="Verify msv-worker coverage in monitor")
    parser.add_argument("--monitor-path", default=DEFAULT_MONITOR, help="Path to enrichment_service_monitor.py")
    args = parser.parse_args()

    deployed = get_deployed_workers()
    monitored = get_monitored_workers(args.monitor_path)

    print("MSV Worker Coverage Check")
    print("=" * 50)
    print(f"Deployed workers (systemd):  {sorted(deployed)}")
    print(f"Monitored workers (SERVICES): {sorted(monitored)}")

    missing = deployed - monitored
    extra = monitored - deployed

    if not missing and not extra:
        print("\n✅ All deployed workers are monitored. No drift.")
        sys.exit(0)

    if missing:
        print(f"\n❌ GAP — Deployed but NOT in SERVICES list: {sorted(missing)}")
        print("   Action: Add 'msv-worker@N.service' to the SERVICES list in the monitor script.")

    if extra:
        print(f"\n⚠️  EXTRA — In SERVICES list but not deployed: {sorted(extra)}")
        print("   Action: Remove or investigate stale entries.")

    sys.exit(1)

if __name__ == "__main__":
    main()
