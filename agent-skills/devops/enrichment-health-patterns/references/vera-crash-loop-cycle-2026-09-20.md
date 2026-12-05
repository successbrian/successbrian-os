# Vera Enricher Mini Crash-Loop — Sep 20 2026

## Timeline (CDT)

| Time | Event |
|------|-------|
| 01:30:01 | Monitor detects vera_enricher inactive. Restarts via reset-failed + start. Verified active with 3 processes. |
| 01:30:06 | Service stable (5s after restart). |
| 01:35:02 | Monitor detects vera_enricher inactive again. Restarts. Active with 3 processes. |
| 01:35:07 | Service stable (5s after restart). |
| 01:40:00 | Monitor detects vera_enricher inactive again. Restarts. Active with 3 processes. |
| 01:40:06 | Service stable (6s after restart). |
| 01:41:10 | Monitor runs --once: all 36 services active, 0 restarts, 6s. Stable. |

## Pattern Summary

- 3 restarts in ~10 minutes, then spontaneous stabilization.
- Each restart returned "active with 3 processes" within 5-6 seconds.
- No further crashes after 01:40 restart — survived 1+ minute at time of monitor run.
- 0 pending vera_enrich tasks throughout (confirmed by monitor task query).

## Key Observations

1. Short-duration crash-loop: Unlike MSV scrapers (which crash-loop for hours requiring multi-cycle recovery), vera_enricher self-resolved within 10 minutes.
2. Idle-by-design throughout: 0 pending tasks at all times — service was not trying to process work when it crashed.
3. Stable after last restart: No evidence of ongoing crash-loop as of 01:41.

## Decision Framework for Future Occurrences

- 3 restarts within 1 hour, service stable afterward: Wait one full 5-min monitor cycle. Pattern likely self-resolving. Do NOT manually restart.
- 3+ restarts within 30 minutes, service still crashing: Escalate. Investigate memory/CPU exhaustion, external dependency timeouts, or disk pressure.
- Crash-loop persists >30 minutes: Check journalctl -u vera_enricher.service --no-pager -n 50 for error pattern. Cross-reference with Vera API health.

## Cross-References

- enrichment-health-patterns skill — Idle-by-design pitfall, phantom restart diagnostics
- enrichment-service-monitor skill — Monitor configuration and restart logic
- references/vera-idle-restart-cycle-2026-09-19.md — Previous day similar pattern (different root cause)
