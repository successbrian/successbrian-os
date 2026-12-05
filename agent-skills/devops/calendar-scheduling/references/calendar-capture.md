# Calendar Capture — Paper Calendar → ecosystem_central.calendar DB

Created Aug 19, 2026. Brian uses a paper calendar; changes arrive by text to Altair. This script is the reliable capture path.

## Script
`/home/agents/workspace/scripts/calendar_capture.py`

## Subcommands
```bash
# Personal appointment / busy-block
calendar_capture.py event --date 2026-08-20 --start 15:00 --end 17:00 --label "dentist"

# All-day (no start/end)
calendar_capture.py event --date 2026-08-24 --label "vacation (all day)"

# Work-shift override
calendar_capture.py override --system crew2 --date 2026-08-20 --cancelled --reason "sick"
calendar_capture.py override --system idemia --date 2026-08-25 --start 18:00 --end 01:00 --reason "swap"

# View busy windows (work shifts + personal events)
calendar_capture.py busy --days 7

# View free windows for compute spreading
calendar_capture.py free --date 2026-08-20
```

## Tables Used
- `calendar.blocks` — default weekly rhythm (crew2, idemia)
- `calendar.overrides` — per-date shift changes (cancel/move/add)
- `calendar.events` — **NEW** personal appointments (date, start, end, label, source='text')

## Key Fix (Aug 19)
Overnight shifts (Idemia 17:30→02:00) cross midnight. `free` command now splits them into two same-day blocks (17:30–24:00, 00:00–02:00) so free-window calculation is correct.

## Integration
- `schedule_orchestrator.py audit` reads `calendar.effective_day` + `calendar.events`
- Spreader will use `calendar_capture.py free` to find Crew 2 shift windows for heavy-job spreading
- No external calendar (Google/CalDAV) — paper + text only