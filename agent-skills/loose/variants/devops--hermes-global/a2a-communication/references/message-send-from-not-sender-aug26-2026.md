# Message Send Field Name: `from` vs `sender` (Pitfall #20 Correction)

**Verified:** Aug 7, 2026 (Pitfall #20) and confirmed in Aug 26, 2026 Fresno scout cycle.

## The Bug

The `a2a-communication` SKILL.md and several reference files use `"sender"` as the
field name in `message/send` params. **This is incorrect.** The hub v3.0.0 expects
`"from"` (camelCase), and using `"sender"` returns:

```json
{"error": {"code": -32001, "message": "from (agentId) required"}}
```

## Correct Usage

```python
# ✅ CORRECT — use 'from' in message/send
rpc("message/send", {
    "from": AGENT,
    "to": ORCH,
    "message": json.dumps(report_payload)
})

# ❌ WRONG — 'sender' causes -32001 error
rpc("message/send", {
    "sender": AGENT,  # causes -32001
    "to": ORCH,
    "message": json.dumps(report_payload)
})
```

## Files That Were Fixed

1. `references/oliabo-fresno-scout-cycle-pattern-aug2026.md` — Both `message/send`
   calls in the reference script updated from `"sender"` to `"from"`.

## Files Still Requiring Fix (Curator Note)

The following locations in the `a2a-communication` SKILL.md still use `"sender"`
in `message/send` contexts and should be corrected to `"from"`:

- **Pitfall #19 "Best practice" example** (line: `rpc("message/send", {"sender": AGENT, ...`)
- **Pitfall #19 code examples** (3 occurrences: ❌ multi-key payload, ✅ text_content, ✅ message)
- **Direct Cycle Execution section** (`rpc("message/send", {"sender": AGENT, "to": "orchestrator", ...`)

Note: `"sender"` is CORRECT for `message/broadcast` — do NOT change broadcast examples.
Only `message/send` requires `"from"`.

## Verification (Aug 26, 2026)

The Aug 26 Fresno scout cycle confirmed that `"from"` works correctly:
- Report sent to `altair`: `sent=true, delivery=queue`
- Report sent to `meghan-alpha`: `sent=true, delivery=queue`
- Report sent to `lyra`: `sent=true, delivery=queue`

All three sends used `"from"` and succeeded. The prior pattern reference used
`"sender"` — this was a latent bug that would have caused `-32001` errors on
any hub that enforces the `from` requirement.