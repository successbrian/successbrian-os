# Infra Grader — Same-Machine Confirmation

**Date:** Sep 17, 2026
**Scenario:** Both the 24/7 agent and local grader run on the same K11 Alpha node.

## What This Session Confirmed

When `grade_infra_local.py` is run via cron on the same machine as `dealsdesk_agent.py`:

- **"Graded 0 items" is the expected healthy output** — the 24/7 agent drains all pending items before the 6h grader arrives.
- No action needed unless `dealsdesk_agent.py` is NOT running.

## Live Confirmation Data (Sep 17 2026)

| Metric | Value |
|--------|-------|
| 24/7 agent PID | 10174 |
| 24/7 agent uptime | Since Sep 11 (6+ days continuous) |
| Machine | K11 Alpha (same node as grader) |
| grading_queue total | 32,539 (26,360 done, 583 graded, 5,596 skipped, 0 pending) |
| infra_sourcing listings | 571 (258 Steal, 474 graded, 91 skipped, 3 done) |
| Infra Steal rate | 45% (258/571) |
| New infra items last 6h | 2 |
| New items last 1h (all sources) | 0 |

## Fast Cron-Mode Triage

When the grader returns "Graded 0 items" in a cron job (no user present):

1. **Check 24/7 agent**: `ps aux | grep dealsdesk_agent | grep -v grep`
   - Running → accept "0 items" as healthy, report concisely
   - NOT running → escalate, this is a real problem
2. **Check grading_queue pending**: `SELECT COUNT(*) FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id=ml.id WHERE gq.status='pending' AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing');`
   - 0 → queue caught up, normal
   - >0 → grader has work, investigate why it didn't process
3. **Report**: state the finding (0 pending, agent running) + one next action (e.g., "Infra sourcing producing 2 items/6h — monitor for eBay quota starvation")

## Quality Benchmark

571 infra_sourcing listings produced 258 Steal-tier deals (45% Steal rate). This confirms the infra sourcing pipeline generates high-quality inventory. Maintain this benchmark when evaluating pipeline health.