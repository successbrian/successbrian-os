# Reaction Engine Escalation Loop — Aug 31 2026

## Problem
`production_reactions.py` `escalate_to_brian()` printed `→ ESCALATING to Brian` but never inserted into `public.successbrian_outbox`. Brian received zero Telegram notifications despite 18+ escalation rows accumulating in `production_alerts` over 24 hours.

## Root Cause
The function only wrote to `production_alerts`:
```python
INSERT INTO production_alerts (...) VALUES (...)
```
But `successbrian-svc` delivers to Brian exclusively from `successbrian_outbox`. No outbox write = no delivery.

## Fix Applied
Added outbox insert to `escalate_to_brian()` in `/home/agents/workspace/production_reactions.py`:
```python
ch.execute("""
    INSERT INTO successbrian_outbox
        (agent, message_text, priority, telegram_chat_id)
    VALUES (%s, %s, %s, %s)
""", (
    'altair',
    f"PRODUCTION ESCALATION: {alert[2]}\n"
    f"Current: {alert[3]:.1f}, Target: {alert[4]:.1f}\n"
    f"{alert[6]}",
    1,
    1116052367,
))
```

## Verification
Ad-hoc test script `/tmp/hermes-verify-*.py`:
1. Inserted synthetic `revenue_hour` alert into `production_alerts`
2. Called `escalate_to_brian(conn, alert)`
3. Confirmed row in `successbrian_outbox` with `agent='altair'`, `priority=1`, `telegram_chat_id=1116052367`
4. Cleaned up test artifacts

Result: `VERIFY=PASS`

## Cleanup
- Deleted 3 test outbox rows (`TEST: direct Python insert`, `TEST ESCALATION: revenue_hour`)
- Acknowledged stale `revenue_hour` alert id 255 to stop re-firing
- Cleared Python `__pycache__` for all three `production_reactions.py` copies