# Enrichment Monitor Escalation Gap — Sep 17 2026

## Problem
`enrichment-service-monitor` SKILL.md documents "Max 3 restart attempts per service before escalating" but `enrichment_service_monitor.py` contains **no escalation logic** — it retries indefinitely.

## Evidence
- **Date**: Sep 17 2026, 16:10–17:00 CDT
- **Service**: gemini-enrichment.service
- **Behavior**: Failed to restart 10+ times over 50 minutes. Monitor kept retrying. No escalation logged, no Brian notification.
- **Resolution**: Service self-recovered at 17:02:41 (root cause unknown). Has been stable since.
- **Log pattern**: Repeated `ERROR - Service gemini-enrichment.service failed to start after restart attempt` every 5 min cycle.

## Detection
```bash
# Verify escalation exists in any monitoring script
grep -n 'escalat' /path/to/monitor_script.py
# Empty result = escalation is documented but not implemented
```

## Impact
Any agent relying on the skill docs will trust the "escalates after 3" claim and skip manual escalation checks. Silent escalation failure means incidents can go unnoticed.

## Action Required
- [ ] Add restart-count tracking per service to `enrichment_service_monitor.py`
- [ ] Add escalation hook (Brian notification via knowledge_bridge or HWQ task) after 3 consecutive failures
- [ ] Until implemented: manually count restart attempts and escalate after 3 failures of same service
