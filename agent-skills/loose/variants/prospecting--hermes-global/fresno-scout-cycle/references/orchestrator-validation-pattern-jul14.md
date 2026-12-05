# Orchestrator Validation Pattern — Jul 14, 2026

## Agent Status Check (Cycle Start)

Before sending reports, validate orchestrator availability using `rpc.discover` and `agents/list`:

| Agent | rpc.discover | agents/list status | Report Sent |
|-------|--------------|-------------------|-------------|
| altair | known & offline | offline | ✅ queued (delivery: queue) |
| meghan-alpha | known & active | active | ✅ delivered |
| oliabo-fresno | known & active | active | (self) |
| oliabo-nashville | known & offline | offline | (sibling, ignored) |

## Key Observations

1. **Offline orchestrators still accept messages** — `message/send` to `altair` (offline) returns `sent: true, delivery: "queue"` — messages queue for later delivery when agent comes online.

2. **Scout rename context** — `oliabo-fresno` was formerly `oliabo-nashville`. Nashville scout (`oliabo-nashville`) is offline with 383,737 leads (historical), but the Fresno event (Aug 15) is the current focus.

3. **No Dream Big Nashville event exists** — Events table shows only enrichment entries for Nashville (HoneyFire BBQ, BBQ Directory, Taco Directory on Jul 9, 2026) — NOT the Dream Big event.

## Cross-City Conflict Confirmed

Same-date events affect prospecting strategy:
- **Dream Big Fresno** (Aug 15) — Joe Morton COO speaking — Fresno, CA
- **Women's Wellness & Wealth Expo & Retreat** (Aug 15) — Atlanta, GA

Both events on same date means Nashville/Fresno prospects interested in wellness/MLM space may also consider Atlanta event.

## Message Send Pattern (Working)

```python
# Use top-level 'message' param to avoid hub v3.0.0 multi-key payload bug
rpc("message/send", {
    "sender": AGENT,
    "to": orch,
    "message": json.dumps(payload)  # single level, stringified
})
```

This pattern works for both active and offline recipients.