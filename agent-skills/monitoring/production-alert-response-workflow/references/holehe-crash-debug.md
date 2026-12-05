# holehe --fix-holehe crashes with exit -1

When running `python3 production_reactions.py --fix-holehe` in a cron session, the process exits with code -1 and no output.

Root cause: `restart_holehe()` uses `pgrep -f holehe` (line 302 of production_reactions.py), which matches the invoking process itself because `--fix-holehe` appears in the Python process's own command line. The function then sends `kill -HUP` to its own PID, killing itself.

Fix for script patch: exclude own PID from pgrep results (`import os; this_pid = os.getpid()`). Also matches bash wrapper from terminal tool.

Related: `references/holehe-pgrep-self-match-bug.md` in production-reaction-engine skill.

Also applies to any script using `pgrep -f` where the pattern string appears in the process's own command line. Always filter out the invoking PID before sending signals.
