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
import argparse
from datetime import datetime, timedelta
import json

# Configuration
CHECK_INTERVAL = 300  # 5 minutes
RESTART_COOLDOWN = 600  # 10 minutes between restarts of same service
MAX_RESTART_ATTEMPTS = 3
LOG_FILE = "/home/successbrian/logs/enrichment_service_monitor.log"

# Services to monitor
SERVICES = [
    "vera_enricher.service",
    "enrichment-monolith.service",
    "gemini-enrichment.service",
    "msv-worker@1.service",
    "msv-worker@2.service",
    "msv-worker@3.service",
    "msv-worker@4.service",
    "msv-worker@5.service",
    "msv-worker@6.service",
    "msv-worker@7.service",
    "msv-worker@8.service",
    "msv-worker@9.service",
    "msv-worker@10.service",
    "verified-msv-scraper@1.service",
    "verified-msv-scraper@2.service",
    "verified-msv-scraper@3.service",
    "verified-msv-scraper@4.service",
    "verified-msv-scraper@5.service",
    "verified-msv-scraper@6.service",
    "verified-msv-scraper@7.service",
    "verified-msv-scraper@8.service",
    "verified-msv-scraper@9.service",
    "verified-msv-scraper@10.service",
    "verified-msv-scraper@11.service",
    "verified-msv-scraper@12.service",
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
    "msv-firefox@4.service",
    "msv-firefox@5.service",
    "msv-firefox@6.service",
    "msv-firefox@7.service",
    "msv-firefox@8.service",
    "wildcard-worker@1.service",
    "wildcard-worker@2.service",
    "wildcard-worker@3.service",
    "wildcard-worker@4.service",
    "wildcard-worker@5.service",
    "wildcard-worker@6.service",
    "wildcard-worker@7.service",
    "wildcard-worker@8.service",
    "wildcard-worker@9.service",
    "wildcard-worker@10.service",
        "wildcard-worker@11.service",
        "wildcard-worker@12.service",
        "wildcard-worker@BBB.service",
        "wildcard-worker@pricing.service",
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
        "vera_enricher.service": ["vera_enrich"],  # 'vera' removed — non-existent task_type caused full scan on 10M-row table under load; partial index idx_tasks_pending_vera only covers 'vera_enrich'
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
        conn = psycopg2.connect(host="127.0.0.1", port=5432, dbname="people_unified", user="successbrian", connect_timeout=5, options="-c statement_timeout=5000 -c jit=off")
        cur = conn.cursor()
        cur.execute(query, task_types)
        row = cur.fetchone()
        result = row[0] if row is not None else 0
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
    
    # Special handling for vera_enricher - it exits gracefully when queue empty,
    # but an INACTIVE service must always be restarted (crashed/killed != idle)
    if service_name == "vera_enricher.service":
        if not is_service_active(service_name):
            # Service is dead — always restart regardless of queue state.
            # A dead service with 0 tasks still needs to come back to PROCESS future tasks.
            # The task-queue check below only distinguishes crash vs graceful exit for logging.
            pending_vera = get_pending_tasks_for_service(service_name)
            if pending_vera > 0:
                return True, f"Service inactive with {pending_vera} pending vera tasks — restarting"
            else:
                return True, "Service inactive (dead/exited) — restarting to process future tasks"
        else:
            return False, "Service active"
    
    # Check if service is active (for all other non-vera_enricher services)
    if not is_service_active(service_name):
        return True, "Service is not active"
    
    # Check if service has processes running
    process_count = get_process_count(service_name)
    if process_count == 0:
        return True, f"Service is active but has 0 processes"
    
    # Check task queue processing - only flag as stuck if:
    # 1. Very high pending count AND
    # 2. Service shows signs of not making progress (no recent activity)
    # We'll be conservative and not auto-restart based on queue size alone
    # as large queues are normal for enrichment pipelines
    
    return False, "Service healthy"

def restart_service(service_name):
    """Attempt to restart a service.
    
    Handles the case where the service is already inactive/dead — calling
    'systemctl stop' on such services can hang with a D-Bus 'Connection timed
    out' error. In that case we skip the stop and go straight to
    reset-failed + start.
    """
    logger.info(f"Attempting to restart {service_name}")
    
    if not is_service_active(service_name):
        # Service is already stopped — reset any failed state and start directly.
        # Uses sudo to avoid D-Bus 'Connection timed out' errors that occur when
        # running systemctl write operations as a non-root user.
        logger.info(f"{service_name} already inactive — resetting failed state and starting")
        run_command(f"sudo systemctl reset-failed {service_name}", timeout=20)
        success, stdout, stderr = run_command(f"sudo systemctl start {service_name}", timeout=40)
        if not success:
            logger.error(f"Failed to start {service_name}: {stderr}")
            return False
    else:
        # Service is active — use restart to stop+start atomically, wrapped in a
        # timeout to guard against D-Bus hangs during the stop phase. Uses sudo
        # to avoid D-Bus timeouts on write operations.
        success, stdout, stderr = run_command(
            f"sudo timeout 25 systemctl restart {service_name}", timeout=35
        )
        if not success:
            # Restart failed — fall back to stop+reset+start sequence
            logger.info(f"systemctl restart failed for {service_name}, trying fallback sequence")
            run_command(f"sudo timeout 15 systemctl stop {service_name}", timeout=20)
            run_command(f"sudo systemctl reset-failed {service_name}", timeout=20)
            success, stdout, stderr = run_command(f"sudo systemctl start {service_name}", timeout=40)
            if not success:
                logger.error(f"Failed to start {service_name}: {stderr}")
                return False

    # Wait for service to start
    # Reduced from 10s to 3s: inactive (non-crash-loop) services start in <2s
    # per skill documentation. The 10s sleep caused cron timeouts when 28+
    # services needed restart (28 * 12s = 336s > 300s). 3s gives safe margin.
    time.sleep(3)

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
                    time.sleep(2)  # Give it time to settle (reduced from 15s per future fix in known issues)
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
    parser = argparse.ArgumentParser(
        description="Enrichment Service Monitor — checks and restarts failed enrichment services."
    )
    parser.add_argument(
        "--once", action="store_true",
        help="Run a single check-and-restart cycle and exit (recommended for cron)."
    )
    args = parser.parse_args()

    if args.once:
        logger.info("Enrichment Service Monitor starting up (one-shot mode)")
        try:
            check_and_restart_services()
        except Exception as e:
            logger.error(f"Error during one-shot check: {e}")
            sys.exit(1)
        logger.info("Enrichment Service Monitor one-shot check completed")
        return

    logger.info("Enrichment Service Monitor starting up (continuous mode)")
    while True:
        try:
            check_and_restart_services()
            time.sleep(CHECK_INTERVAL)
        except KeyboardInterrupt:
            logger.info("Enrichment Service Monitor stopped by user")
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()