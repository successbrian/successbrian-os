#!/usr/bin/env python3
"""
Diagnostic script for MSV enrichment health.
Distinguishes between service failure vs queue exhaustion.
"""

import subprocess
import sys

def run_psql(query):
    """Run a psql query and return result."""
    cmd = f"psql -h 127.0.0.1 -U successbrian -d people_unified -t -A -c \"{query}\""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return result.stdout.strip()
    except:
        return ""

def run_systemctl(cmd):
    """Run a systemctl command."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        return result.stdout.strip()
    except:
        return ""

def main():
    print("=" * 60)
    print("MSV Enrichment Health Diagnostic")
    print("=" * 60)
    
    # 1. Service status
    print("\n1. Service Status:")
    services = [
        "vera_enricher.service",
        "enrichment-monolith.service",
        "msv-worker@1.service",
        "msv-worker@2.service", 
        "msv-worker@3.service",
    ]
    for svc in services:
        status = run_systemctl(f"systemctl is-active {svc}")
        print(f"  {svc}: {status}")
    
    # 2. Task queue status
    print("\n2. Task Queue Status:")
    query = "SELECT status, COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' GROUP BY status"
    result = run_psql(query)
    if result:
        for line in result.split('\n'):
            if line.strip():
                parts = line.split('|')
                if len(parts) >= 2:
                    print(f"  vera_enrich ({parts[0]}): {parts[1]}")
    else:
        print("  Query failed")
    
    # 3. Scraper activity
    print("\n3. Scraper Activity (last 24h):")
    queries = {
        "MSV emails collected": "SELECT COUNT(*) FROM people.emails WHERE source ILIKE '%msv%' AND created_at > NOW() - INTERVAL '24 hours'",
        "MSV people scraped": "SELECT COUNT(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '24 hours'",
        "MSV 'found' results": "SELECT COUNT(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '24 hours' AND msv_result = 'found'",
        "MSV 'verified' results": "SELECT COUNT(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '24 hours' AND msv_result = 'verified'",
        "MSV 'not_found' results": "SELECT COUNT(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '24 hours' AND msv_result = 'not_found'",
    }
    
    for label, query in queries.items():
        result = run_psql(query)
        print(f"  {label}: {result}")
    
    # 4. msv_enriched_at health check
    print("\n4. msv_enriched_at Health Check:")
    result = run_psql("SELECT COUNT(*) FROM people.people WHERE msv_enriched_at IS NOT NULL")
    print(f"  Records with msv_enriched_at set: {result}")
    if result == "0":
        print("  Warning: msv_enriched_at is NULL for all records")
        print("  -> This field is NOT written by any scraper")
        print("  -> Do NOT use as health metric")
        print("  -> Use msv_date and msv_result instead")
    elif result:
        print(f"  OK: {result} records have msv_enriched_at set (field is in use)")
    
    # 5. Hourly throughput check
    print("\n5. Hourly Throughput (last 6 hours):")
    query = "SELECT date_trunc('hour', msv_date) as hour, COUNT(*) as count FROM people.people WHERE msv_date > NOW() - INTERVAL '6 hours' GROUP BY hour ORDER BY hour"
    result = run_psql(query)
    if result:
        for line in result.split('\n'):
            if line.strip():
                parts = line.split('|')
                if len(parts) >= 2:
                    print(f"  {parts[0]}: {parts[1]} people")
    
    # 6. Diagnosis
    print("\n6. Diagnosis:")
    vera_active = "active" in run_systemctl("systemctl is-active vera_enricher.service")
    pending_str = run_psql("SELECT COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending'")
    try:
        pending = int(pending_str) if pending_str else 0
    except:
        pending = -1
    
    scraper_active_str = run_psql("SELECT COUNT(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '1 hour'")
    try:
        scraper_active = int(scraper_active_str) if scraper_active_str else 0
    except:
        scraper_active = 0
    
    print(f"  vera_enricher.service: {'ACTIVE' if vera_active else 'INACTIVE'}")
    print(f"  Pending vera_enrich tasks: {pending}")
    print(f"  Scraper activity (last hour): {scraper_active}")
    
    if not vera_active and pending == 0 and scraper_active > 0:
        print("  -> STATUS: vera_enricher exited gracefully after completing queue")
        print("  -> NO ACTION NEEDED - service is not dead, just idle")
    elif not vera_active and pending > 0:
        print("  -> STATUS: vera_enricher may be genuinely stuck")
        print("  -> ACTION: Restart service")
    elif vera_active:
        print("  -> STATUS: vera_enricher is actively running")
    else:
        print("  -> STATUS: Check manually - unusual state")
    
    print("\n" + "=" * 60)
    print("Diagnostic complete.")
    print("=" * 60)

if __name__ == "__main__":
    main()