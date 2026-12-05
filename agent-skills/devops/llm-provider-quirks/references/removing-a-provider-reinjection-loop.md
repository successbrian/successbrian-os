# Removing a provider → neutralize the re-injectors, not just the config

Stripping a provider/model from `fallback_providers` (e.g. local ollama) is NOT enough.
In a self-healing ecosystem the edit gets silently reverted ~30-40 min later by the
very "auto-fixer" machinery meant to maintain config. Before declaring a provider
removed, find and neutralize EVERY re-injection path.

## The three re-injection paths (Sep 10 2026 ollama removal)

1. **Cron jobs that load a fixer/resilience skill.**
   `llm-failure-auto-fixer-monitor` (altair, `*/30 * * * *`) re-injected ollama into
   all 44 profiles every 30 min via its skill. Pause the job (cronjob action=pause)
   first.

2. **The skills those jobs load.**
   `llm-failure-auto-fixer` (+ `-enhanced`, `llm-failure-resilience`, `free-llm-routing`)
   literally instructed "inject ollama as Priority #1" and "systemctl start ollama if
   stopped". The monitor job is LLM-driven (script=None) so it follows the SKILL text,
   not any patched script. Patch the SKILL.md with an override banner at the top.

3. **Standalone injector scripts in MULTIPLE directories.**
   Copies existed in BOTH `/home/successbrian/scripts/` AND `profiles/*/scripts/`:
   - `inject_ollama_fallback.py`, `inject_ollama_fallback_all_profiles.py`
   - a SECOND `llm_failure_auto_fixer.py` that still CALLED `inject_ollama_fallback_all_profiles()` (the copy you patched may not be the one cron runs — check every copy)
   - `free_fallback_refresh.py` which hardcoded `OLLAMA_FALLBACK` as the first chain entry

## Fix pattern

- Pause the cron job; banner the skill (override banner at top of SKILL.md).
- Rename `*.py` injectors → `.disabled` (both script directories).
- Remove the inject CALL (not just the `def`) from EVERY `llm_failure_auto_fixer.py` copy.
- Strip the hardcoded fallback dict from the refresh script (`entries = [dict(OLLAMA_FALLBACK)]` → `entries = []`).

## Daemon side

A provider daemon can be respawned by a USER-level unit
(`~/.config/systemd/user/<svc>.service`) with `Restart=always`, independent of the
system unit. `systemctl --user is-enabled` can read "disabled" while `is-active` reads
"active" — disable+stop BOTH scopes (`systemctl --user disable --now` + `systemctl disable --now`).

`pkill -f "<name>"` matches your own shell's command line (it contains the string) and
kills the shell — use `pkill -x <name>` (exact process name) instead.

Verify with a fresh sweep ~40 min later, not just immediately after cleanup — the
re-injection lands on the next cron tick.
