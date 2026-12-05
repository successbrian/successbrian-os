# Legacy Runner Subprocess Issue

## Problem
Legacy scripts that invoke `hermes` CLI via `subprocess.run()` experience hanging/timeouts regardless of:
- Prompt complexity (even simple queries hang)
- Timeout settings (process hangs for exact timeout duration)
- Provider selection (all providers exhibit same behavior)

## Root Cause
When `hermes` is invoked via `subprocess.run(capture_output=True)`, it attempts to interact with stdio in a way that blocks when these are pipes (as they are in subprocess). This is fundamentally different from direct terminal execution.

## Evidence from Session
- Direct execution: `hermes --profile altair --provider kilocode -m poolside/laguna-m.1:free -z "What is 2+2?"` returns instantly
- Same command via subprocess: `TimeoutExpired` after specified timeout duration
- Legacy runner `/home/agents/workspace/scripts/run_all_deliberation.py` timed out all 4 local agents after exactly 30s each
- Script recorded `"Timeout after 30s"` as agent opinions instead of actual positions
- Despite header claiming to flag disagreements, script contained zero disagreement detection logic

## Correct Approach
Use in-process delegation via `delegate_task()` as implemented in:
- `saturday_deliberation.py` (main runner for saturday-deliberation skill)
- Direct `delegate_task` calls with agent personas from `agent_personas.py`

This provides:
- Full agent knowledge (access to ecosystem skills, live DB, filesystem, web search)
- No stdio blocking issues
- Proper persistency to deliberation outputs

## Reference
See the agent-architecture skill's "Hermes Agents — profiles, crons, skills" section for the standard pattern of agent construction.