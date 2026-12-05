# 6-Question Assessment Framework

## The Questions (run daily at 00:05 CDT via cron job b40e0acdb582)

1. **What do I know?** — Verified facts from second_brain entries (confidence ≥ 0.85), confirmed data, evidence-based statements
2. **What do I need to know?** — Gaps, unknowns, decisions blocking progress, things we're acting on without full information
3. **What is working well?** — Systems performing, pipelines flowing, agents delivering, revenue streams active
4. **What is not working well?** — Failures, stalls, bottlenecks, dead systems, $0 streams
5. **What is missing?** — Resources, capabilities, data, people that we need but don't have
6. **How can we make {each system} better?** — Specific improvement actions for each system, not vague aspirations

## Priority Actions from Assessment

| Confidence | Action | Records to |
|-----------|--------|------------|
| 90%+ | Execute directly | second_brain + target table |
| 70-89% | Write as action_item with worker_type | action_items |
| <70% | Surface to Brian with options | KB message to Brian |

## Schema Notes

- Second brain entries: topic = `daily-assessment-{date}`
- Action items: priority enum only (now/next_session/this_week/someday)
- KB broadcast target: 'all' for critical, specific agent for targeted
- Agent dreams: category = 'daily-scan' for regular, 'infrastructure' for critical