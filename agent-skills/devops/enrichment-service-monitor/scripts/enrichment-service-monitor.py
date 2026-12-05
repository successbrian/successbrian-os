#!/usr/bin/env python3
"""
Enrichment Service Monitor
Monitors enrichment services and auto-restarts them when they fail.
Integrates with LLM failure detection for root cause analysis.
"""

import subprocess
import time
import logging
import os
import sys
from datetime import datetime, timedelta
import json

# Configuration
CHECK_INTERVAL = 300  # 5 minutes
RESTART_COOLDOWN = 600  # 10 minutes between restarts of same service
MAX_RESTART_ATTEMPTS = 3
LOG_FILE = "/tmp/enrichment_service_monitor.log"

# Services to monitor
SERVICES = [
    "vera_enricher.service",
    "enrichment-monolith.service",
    "msv-worker@1.service",
    "msv-worker@2.service", 
    "msv-worker@3.service",
    "verified-msv-scraper@1.service",
    "verified-msv-scraper@2.service",
    "verified-msv-scraper@3.service",
    "verified-msv-scraper@4.service",
    "verified-msv-scraper@5.service",
    "verified-msv-scraper@6.service",
    "verified-msv-scraper@7.service",
    "verified-msv-scraper@8.service",
    "msv-scraper@1.service",
    "msv-scraper@2.service",
    "msv-scraper@3.service",
    "msv-scraper@4.service",
    "msv-scraper@5.service",
    "msv-scraper@6.service",
    "msv-scraper@7.service",
    "msv-scraper@8.service",
    "msv-scraper@9.service",
    "msv-scraper@10.service",
    "msv-scraper@11.service",
    "msv-scraper@12.service",
    "msv-scraper@13.service",
    "msv-scraper@14.service",
    "msv-scraper@15.service",
    "msv-scraper@16.service",
    "msv-scraper@17.service",
    "msv-scraper@18.service",
    "msv-scraper@19.service",
    "msv-scraper@20.service",
    "msv-firefox@1.service",
    "msv-firefox@2.service",
    "msv-firefox@3.service",
    "msv-firefox@4.service"
]

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def run_command(cmd, timeout=30):
    """Run a shell command and return result."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def is_service_active(service_name):
    """Check if a systemd service is active."""
    success, stdout, stderr = run_command(f"systemctl is-active {service_name}")
    if success and stdout == "active":
        return True
    return False

def get_service_status(service_name):
    """Get detailed service status."""
    success, stdout, stderr = run_command(f"systemctl status {service_name} --no-pager")
    return stdout

def get_process_count(service_name):
    """Get number of processes matching service name."""
    # Extract base service name for process matching
    base_name = service_name.split('@')[0].replace('.service', '')
    success, stdout, stderr = run_command(f"pgrep -f '{base_name}' | wc -l")
    if success:
        try:
            return int(stdout.strip())
        except ValueError:
            return 0
    return 0

def get_pending_tasks_for_service(service_name):
    """Get count of pending tasks that this service should process."""
    # Map service names to task types
    task_mapping = {
        "vera_enricher.service": ["vera_enrich", "vera"],
        "enrichment-monolith.service": ["holehe_enrich"],  # This triggers holehe tasks
        "msv-worker@": ["msv_enrich"],
        "verified-msv-scraper@": ["verified_msv_enrich"],
        "msv-scraper@": ["msv_scraper"],  # These collect emails, not enrichment
        "msv-firefox@": ["msv_scraper"]   # These collect emails, not enrichment
    }
    
    # Find matching task types
    task_types = []
    for prefix, types in task_mapping.items():
        if service_name.startswith(prefix):
            task_types = types
            break
    
    if not task_types:
        return 0
    
    # Count pending tasks for these types
    placeholders = ",".join(["%s"] * len(task_types))
    query = f"""
    SELECT COUNT(*) 
    FROM people.tasks 
    WHERE task_type IN ({placeholders})
      AND status = 'pending'
      AND (assigned_to IS NULL OR assigned_to = '')
      AND (worker_id IS NULL OR worker_id = '')
    """
    
    try:
        import psycopg2
        conn = psycopg2.connect(host="127.0.0.1", port=5432, dbname="people_unified", user="successbrian")
        cur = conn.cursor()
        cur.execute(query, task_types)
        result = cur.fetchone()[0]
        cur.close()
        conn.close()
        return result
    except Exception as e:
        logger.warning(f"Could not check task queue for {service_name}: {e}")
        return -1  # Unknown


def is_service_in_crash_loop(service_name):
    """Detect if a service is in a crash/restart loop.
    Returns True if service is activating/failed with recent restarts."""
    try:
        # Get service state (active, activating, failed, inactive, etc.)
        success, stdout, stderr = run_command(f"systemctl show {service_name} --property=ActiveState --value")
        if not success:
            return False
        active_state = stdout.strip()
        
        # If activating or failed, check restart timestamp
        if active_state in ["activating", "failed"]:
            # Get timestamp of last start attempt
            success, start_time, stderr = run_command(f"systemctl show {service_name} --property=ActiveEnterTimestamp --value")
            if success and start_time.strip():
                # Parse the timestamp and check if it's recent (last 2 minutes)
                from datetime import datetime
                try:
                    # systemd timestamp format: "Thu 2026-09-03 21:52:12 CDT"
                    # Remove timezone for parsing
                    time_str = start_time.strip().rsplit(' ', 2)[0]  # "Thu 2026-09-03 21:52:12"
                    last_start = datetime.strptime(time_str, "%a %Y-%m-%d %H:%M:%S")
                    now = datetime.now()
                    diff_seconds = (now - last_start).total_seconds()
                    # If started within last 2 minutes, likely in crash loop
                    if diff_seconds < 120:
                        return True
                except ValueError:
                    pass
            # Also check restart count if available
            success, restart_count, stderr = run_command(f"systemctl show {service_name} --property=NRestarts --value")
            if success:
                try:
                    count = int(restart_count.strip())
                    if count > 0 and active_state == "failed":
                        return True
                except ValueError:
                    pass
        return False
    except Exception:
        return False

def should_restart_service(service_name):
    """Determine if a service should be restarted."""
    # Check for crash loop first (activating/failed with recent restarts)
    if is_service_in_crash_loop(service_name):
        return True, f"Service in crash loop (activating/failed with recent restarts)"
    
    # Check if service is active
def restart_service(service_name):
    """Attempt to restart a service."""
    logger.info(f"Attempting to restart {service_name}")
    
    # Stop the service
    success, stdout, stderr = run_command(f"systemctl stop {service_name}")
    if not success:
        logger.error(f"Failed to stop {service_name}: {stderr}")
        return False
    
    # Wait a moment
    time.sleep(5)
    
    # Start the service
    success, stdout, stderr = run_command(f"systemctl start {service_name}")
    if not success:
        logger.error(f"Failed to start {service_name}: {stderr}")
        return False
    
    # Wait for service to start
    time.sleep(10)
    
    # Verify it's active
    if is_service_active(service_name):
        logger.info(f"Successfully restarted {service_name}")
        return True
    else:
        logger.error(f"Service {service_name} failed to start after restart attempt")
        return False

def check_and_restart_services():
    """Main monitoring loop - check all services and restart failed ones."""
    logger.info("Starting enrichment service monitor check")
    
    restart_attempts = {}  # Track restart attempts per service
    
    for service in SERVICES:
        try:
            needs_restart, reason = should_restart_service(service)
            
            if needs_restart:
                # Check if we've exceeded restart attempts
                attempts = restart_attempts.get(service, 0)
                if attempts >= MAX_RESTART_ATTEMPTS:
                    logger.warning(f"Service {service} has exceeded max restart attempts ({attempts}). Skipping.")
                    continue
                
                logger.info(f"Service {service} needs restart: {reason}")
                
                # Attempt restart
                if restart_service(service):
                    logger.info(f"Successfully restarted {service}")
                    restart_attempts[service] = attempts + 1
                    
                    # Verify it's working after restart
                    time.sleep(15)  # Give it time to settle
                    if is_service_active(service):
                        process_count = get_process_count(service)
                        logger.info(f"Service {service} is active with {process_count} processes after restart")
                    else:
                        logger.error(f"Service {service} is not active after restart")
                else:
                    logger.error(f"Failed to restart {service}")
                    restart_attempts[service] = attempts + 1
            else:
                # Reset restart count for healthy services
                if service in restart_attempts:
                    del restart_attempts[service]
                    
        except Exception as e:
            logger.error(f"Error checking service {service}: {e}")
    
    logger.info("Enrichment service monitor check completed")

def main():
    """Main entry point."""
    logger.info("Enrichment Service Monitor starting up")
    
    # Run once immediately, then sleep and repeat
    while True:
        try:
            check_and_restart_services()
            time.sleep(CHECK_INTERVAL)
        except KeyboardInterrupt:
            logger.info("Enrichment Service Monitor stopped by user")
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
            time.sleep(60)  # Wait a bit before retrying

if __name__ == "__main__":
    main()