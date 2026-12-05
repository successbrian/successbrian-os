# Harness Collapse Check

Use when planning projects DROP from a non-zero count to zero across consecutive harness runs. This is a pipeline collapse — worse than stagnation.

## Detection

Compare planning project count across the last 3+ runs:

```bash
grep -E "Project Harness Status —|Planning projects" \
  /home/agents/workspace/plans/HARNESS_STATUS.md | grep -v "^\#" | tail -10
```

Or query directly:

```sql
SELECT status, count(*) FROM projects GROUP BY status ORDER BY status;
```

## Decision Rule

| Pattern | Classification | Action |
|---------|---------------|--------|
| Planning = 0 across all runs | Static gap or full transition | Review project distribution |
| Planning drops: N→0 (N>0) | **COLLAPSE** | Escalate immediately |
| Planning = N (stable, N>0) | Normal | No action needed |
| Stagnation + Planning drop | Collapse + Stagnation | **Escalate with count change context** |

## Escalation Format

When collapse detected, present to Brian:
1. Previous planning project count and current count
2. Date when count started dropping
3. List of projects that were in planning at the time of the last non-zero count
4. Whether stalled critical tasks are also present (likely compounding factor)
