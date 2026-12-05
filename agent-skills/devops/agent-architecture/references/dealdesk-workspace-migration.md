# Deal Desk Workspace Migration — June 27, 2026

## Situation
Deal Desk was created as a Hermes profile but its workspace was at `/home/dealsdesk/workspace/` - inconsistent with the shared workspace architecture.

## Architecture Applied

```
Application Code:    /home/dealsdesk/
                   - dealsdesk_agent.py, cycle_4hour.py, daily_sweep.py, etc.

Agent Identity:      /home/agents/dealsdesk/  
                   - AGENTS.md (identity + mission + services)

Shared Workspace:    /home/agents/workspace/dealsdesk/
                   - workspace files (findings/, inbox/, .cycle, dealdesk.log)
```

## Changes Made

### 1. Updated dealsdesk_agent.py
Changed `WORKSPACE = Path("/home/dealsdesk/workspace")` to `WORKSPACE = Path("/home/agents/workspace/dealsdesk")`

### 2. Updated cycle_4hour.py  
- Added logging to shared workspace: `/home/agents/workspace/dealsdesk/memory/{today}.md`
- Imported `pathlib.Path` inline for file operations

### 3. Copied workspace files
```bash
# Old workspace files moved to shared location
cp -r /home/dealsdesk/workspace/* /home/agents/workspace/dealsdesk/
```

### 4. Verified cron jobs
Both cron jobs (`dealdesk-4hour-cycle`, `dealdesk-daily-sweep`) already had:
- `workdir: /home/dealsdesk` (correct)
- `no_agent: true` (correct for script-only execution)

## Key Lesson

User explicitly corrected: "no symlinks. I want the actual files to be in those directories."

Symlinks work for runtime but:
- Are not actual file moves
- Can confuse tools expecting real directories
- Don't satisfy the organizational goal

Always patch the scheduler to allow `/home/agents/workspace/` paths, or move files physically rather than symlinking.