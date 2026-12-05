# DeepSeek Auto-Diagnosis Knowledge Base Pattern

Reusable pattern for any agent that diagnoses failures via LLM API and builds a persistent knowledge base.

## The Pattern

```
Service/process fails → retry N times → call LLM for diagnosis → store in DB → try fix → record outcome → next time check KB first
```

## Why This Works

1. **Escaping the restart loop**: Blind restart → fail → restart is infinite. LLM diagnosis finds the root cause.
2. **KB prevents repeat API calls**: Once a fix is known to work, reuse it. Don't burn tokens on repeat problems.
3. **Escalation with context**: When a human (Altair/Brian) needs to step in, they get the diagnosis + journal logs, not just "X is down."

## Implementation Checklist

1. **DB table** with: service_name, root_cause, suggested_fix, confidence, fix_attempted, fix_worked, journal_snippet, timestamp
2. **KB-first lookup**: SELECT for prior working fixes before calling API
3. **Structured prompt**: Ask LLM for ROOT CAUSE, FIX, CONFIDENCE in parseable format
4. **Safe-fix gate**: Only auto-apply HIGH confidence fixes matching safe patterns
5. **Outcome recording**: UPDATE fix_attempted + fix_worked after attempting fix
6. **Journal capture**: Store log snippet for context when escalating

## Example: Lyra's Implementation

- Table: `altair.lyra_diagnoses` in `llm_trainer`
- Script: `scripts/lyra_watchdog.py` → `diagnose_failure()` function
- Safe patterns: systemctl restart, rm /tmp, mkdir, chmod, pip/npm install
- Escalation: 3 fails→Altair, 5→Meghan, 7→Brian (with diagnosis attached)

## Prompt Template

```
You are a Linux system administrator diagnosing a failing systemd service.
Service: {name}
System: Ubuntu 24.04, user services (systemctl --user)
It has failed to restart multiple times. Journal logs:
{logs}
Analyze and answer:
ROOT CAUSE: <one line>
FIX: <exact command>
CONFIDENCE: High/Medium/Low
```

## Confidence-Based Auto-Fix Safety Rules

- **High + safe pattern** → auto-apply, verify, record outcome
- **High + unsafe pattern** → log diagnosis, escalate (don't auto-run unknown commands)
- **Medium/Low** → log diagnosis, escalate immediately (not confident enough to act)
