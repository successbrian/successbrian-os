# Auto-Huddle v2 — Multi-Mode Architecture

Deployed Aug 7, 2026. Replaces the single-mode auto_huddle.py with a 4-mode deliberation engine.

## Script: `/home/successbrian/scripts/auto_huddle.py`

Pass `--mode` to select. Auto-detects from time+day if not specified.

## Four Modes

| Mode | Slots | Rounds | Voting | Purpose |
|------|-------|--------|--------|---------|
| `night-strategic` | Mon/Tue 11:30 PM | 5 rounds | Yes (R4) | Deep strategic planning, multi-topic |
| `post-shift-exec` | Thu/Fri 2:15 AM | 3 rounds | Yes (R2) | Rapid triage after Idemia shift |
| `weekly-council` | Sat 7:30 AM | 6 rounds | Yes (R4) | Full summit: pitches, voting, resource allocation. Replaces failed Saturday AI Summit |
| `morning-briefing` | Mon/Tue/Thu/Fri 8:30 AM | 2 rounds | No | Overnight digest + today's top 3 priorities |

## Voting Engine

Modes with `include_voting: true` run a voting round at the specified round number:
1. Altair compiles 3-5 ecosystem priorities from all VP responses
2. Each VP casts a vote via DeepSeek with reasoning
3. Altair tallies and declares winner with consensus level
4. Results logged to `huddle_agreements`

## Cron Schedule (system crontab)

```
30 23 * * 1  --mode night-strategic
30 23 * * 2  --mode night-strategic
15 2 * * 4   --mode post-shift-exec
15 2 * * 5   --mode post-shift-exec
30 7 * * 6   --mode weekly-council
30 8 * * 1   --mode morning-briefing
30 8 * * 2   --mode morning-briefing
30 8 * * 4   --mode morning-briefing
30 8 * * 5   --mode morning-briefing
```

No huddles Wed or Sun (Brian's off days).