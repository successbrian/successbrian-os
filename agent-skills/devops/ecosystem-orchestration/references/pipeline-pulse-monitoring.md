# Pipeline Pulse Monitoring Pattern
# Established Jul 28, 2026

## The Pattern

Every 30 minutes, check pipeline health metrics. When a metric crosses a threshold, create an SBOS goal. The orchestrator converts the goal → project → task → CrewAI fixer executes. Full closed loop.

## Script

`/home/successbrian/scripts/pipeline_pulse.py`

Checks:
1. SearXNG throughput — completions/hr, failure rate
2. Pipeline counter freshness — are counters updating or stale?
3. Task velocity — is pending growing faster than completions?

Thresholds:
- Zero completions in 1 hour → CRITICAL goal
- Failure rate > 30% → HIGH goal
- Counter stale > 4 hours → HIGH goal
- New tasks > 0 with zero completions → CRITICAL goal ("drowning")

## Key Principle

Don't just log errors. Create SBOS goals. The system fixes itself.
