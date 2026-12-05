#!/usr/bin/env python3
"""Verify whether a script path passes the gateway boundary check.

Usage: python3 scripts/verify-script-path.py <script_path>

Replicates the gateway's path.relative_to(scripts_dir_resolved) check from
altair-senior-vp-agent/cron/scheduler.py (~line 2244).
"""
import sys
from pathlib import Path

# On K11-Alpha HERMES_HOME resolves to /home/agents/workspace
# Adjust if running in a different profile/environment
HERMES_HOME = Path("/home/agents/workspace")
SCRIPTS_DIR = (HERMES_HOME / "scripts").resolve()

def check_path(script_path: str) -> tuple[bool, str]:
    """Replicate gateway validation. Returns (passed, message)."""
    scripts_dir_resolved = SCRIPTS_DIR  # already resolved
    raw = Path(script_path).expanduser()
    if raw.is_absolute():
        path = raw.resolve()
    else:
        path = (SCRIPTS_DIR / raw).resolve()

    try:
        path.relative_to(scripts_dir_resolved)
        return True, f"PASS — {path} is within {scripts_dir_resolved}"
    except ValueError:
        return False, (
            f"BLOCKED — script path resolves outside scripts directory "
            f"({scripts_dir_resolved}): {script_path!r}"
        )

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <script_path>")
        print(f"Example: {sys.argv[0]} /home/agents/workspace/scripts/my_job.py")
        sys.exit(1)

    for p in sys.argv[1:]:
        ok, msg = check_path(p)
        print(msg)
