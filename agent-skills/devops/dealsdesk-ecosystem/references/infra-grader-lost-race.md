# Infra Grader Lost Race Behavior

The local grader (`grade_infra_local.py`) is designed to avoid duplicate work. When the 24/7 DealsDesk agent (`dealsdesk-agent.service`) is active, it will often report "Graded 0 items" because all pending infra_sourcing items have already been processed. This is a healthy "lost_race" outcome, not a failure.

**How to verify:**
- Check agent activity: `ps aux | grep dealsdesk_agent`
- Look at recent grading results: `SELECT * FROM grading_results WHERE graded_at > NOW() - INTERVAL '6 hours';`
- Review monitoring logs for "lost_race" reason in `system_operations_log`.

**Interpretation:**
- "Graded 0 items" indicates the 24/7 agent has won the race and processed the items.
- No action needed unless the 24/7 agent is down or not processing infra_sourcing items.