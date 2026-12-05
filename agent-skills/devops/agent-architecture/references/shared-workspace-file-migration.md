# Shared Workspace File Migration Pattern

## When Converting Existing Agents

When moving an agent from profile-local workspace to shared workspace (`/home/agents/workspace/{agent-name}/`), physically move the files, not symlinks.

## User Correction (June 27, 2026)

Brian explicitly corrected: "this is NOT symbolic links. Move the actual files there."

This established a firm preference: **actual file moves, not symlinks**.

## Pattern for Existing Agent Conversion

### 1. Identify Current Workspace
```bash
# Agent code is at /home/{agent-name}/
# Workspace may be at /home/{agent-name}/workspace (old pattern)
ls -la /home/{agent-name}/workspace/
```

### 2. Update Code Paths
In the Python scripts, change:
```python
WORKSPACE = Path("/home/{agent-name}/workspace")  # OLD
WORKSPACE = Path("/home/agents/workspace/{agent-name}")  # NEW
```

### 3. Copy Files Physically
```python
import shutil
src = "/home/{agent-name}/workspace"
dst = "/home/agents/workspace/{agent-name}"
shutil.copytree(src, dst, dirs_exist_ok=True)
```

### 4. Verify Structure
```
/home/{agent-name}/           # Application code stays here
/home/agents/{agent-name}/    # Agent identity (AGENTS.md)
/home/agents/workspace/{agent-name}/  # Actual workspace files
```

## Why This Matters

- Symlinks work at runtime but aren't "real" moves
- Some tools check for actual directory existence, not just path resolution
- The architectural goal is clear separation of concerns
- Backup/restore strategies expect files to be where they "should" be

## Related Reference Files

- `dealdesk-workspace-migration.md` - worked example of this pattern