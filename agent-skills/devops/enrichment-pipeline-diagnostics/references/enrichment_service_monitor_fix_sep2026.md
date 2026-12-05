# Enrichment Service Monitor Fix - September 2026

## Problem
The enrichment service monitor was incorrectly restarting services that had completed their work normally, leading to restart loops and systemd timeout errors.

## Root Cause
The monitor's `should_restart_service()` function was treating any inactive service as needing restart, without checking if the service had work to do. This was particularly problematic for `vera_enricher.service` which is designed to exit when its task queue is empty.

## Specific Changes Made
Modified `/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py`:

In the `should_restart_service()` function:
1. Added pending work check before deciding to restart inactive services
2. Added pending work check before deciding to restart services with no running processes
3. Only restart if there are pending tasks for the service's specific task type

## Key Insight
Not all services should be restarted when inactive. Services designed to process a queue and exit when empty (like vera_enricher) should only be restarted if they crash while work remains pending.

## Verification
After the fix, the monitor correctly distinguishes between:
- Services that crashed while work exists → restart needed
- Services that completed work and exited normally → no restart needed
- Services that should be running but aren't → restart needed (if work exists)

## References
- See the enrichment-pipeline-diagnostics skill for the general principle
- See the actual script for the implementation