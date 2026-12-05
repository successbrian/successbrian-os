# Sep 1 2026 — email_engagement_hour reaction map fix

## Problem
`production_reactions.py` handled `email_engagement.emails_sent_hour` but not `email_engagement.email_engagement_hour`. The latter fired as a critical alert with no reaction defined, so the engine printed:

```
No reaction defined for email_engagement.email_engagement_hour
```

## Root cause
The `reactions` dict in `react_to_alert()` and the `reaction_keys` dict in `show_alerts_and_reactions()` both lacked an entry for `email_engagement.email_engagement_hour`.

## Fix applied
Added matching entries to both dicts in `/home/successbrian/.hermes/scripts/production_reactions.py`:

- `react_to_alert()` reactions dict:
  - Key: `email_engagement.email_engagement_hour`
  - Fix: `check_email_pipeline`
  - Escalate after: 30 min
  - Description: `Email engagement (opens/clicks) at zero`

- `show_alerts_and_reactions()` reaction_keys dict:
  - Key: `email_engagement.email_engagement_hour`
  - Value: `check_email_pipeline`

## Verification
Ad-hoc AST parse confirmed both dicts contain the new key with correct values. No canonical test suite exists.

## Lesson
When adding a new metric handler to `production_reactions.py`, update BOTH:
1. The `reactions` dict (runtime behavior)
2. The `reaction_keys` dict (display/`--alerts` behavior)

Missing the second dict causes the metric to show "NO AUTO-REACTION" in alert listings even though the engine handles it correctly.
