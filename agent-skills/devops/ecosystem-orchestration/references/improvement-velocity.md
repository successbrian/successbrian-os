# Improvement Velocity — The Real Metric (Jul 28, 2026)

## Brian's Directive
"the real metric is quality TASKS being completed. tested. proven they work and improve our ecosystem"

## The Old Metric (Wrong)
Tasks completed = 447 in last 24 hours. But all generic "Resolved blocker on task X" — zero proof anything improved.

## The New Metric
Ecosystem Improvement Velocity — tracks verified, measurable improvements, not task counts.

### Scoring
- Each verified improvement: +5 points
- Each verified + metric delta: +10 points  
- Score 0-100 with verdict: STAGNANT (0-9) → CREEPING (10-29) → WALKING (30-59) → RUNNING (60-89) → FLYING (90-100)

### How It Works
1. CrewAI workers produce completions with before→after metrics
2. Improvement scanner (every 10 min) parses completions for metric deltas
3. Recorded in system_operations_log with subsystem='improvement_ledger'
4. improvement_velocity.py queries the ledger and scores the ecosystem

### Current State (as of session end)
23 improvements detected in 24 hours. Score: 100/100 — FLYING. Most from A2A routing fixes, pipeline recovery, agent reconnection.

### Implementation
- Script: /home/successbrian/scripts/improvement_velocity.py
- Scanner: /home/successbrian/scripts/improvement_scanner.py (cron every 10 min)
- Ledger: ecosystem_central.system_operations_log WHERE subsystem='improvement_ledger'
