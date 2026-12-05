# Sep 5 2026 — DealsDesk Agent Stuck in eBay 429 Backoff Sleep (hrtimer_nanosleep)

## Symptom
- DealsDesk agent process (PID 43506) running but **producing zero new marketplace_listings for 16.5h**
- Last DB write: Sep 5 00:14:40 (1 listing)
- Process state: `hrtimer_nanosleep` (blocked in sleep, not crash-looping)
- Agent logs showed: `eBay DAILY QUOTA EXHAUSTED (errorId 2001)` on Sep 2, then cycles with 0 hits

## Root Cause
Agent entered exponential backoff sleep after eBay 429/quota exhaustion and **never woke up** — the sleep timer (hrtimer_nanosleep) was still counting down or the backoff logic failed to reschedule. This is a "healthy but silent" process: gateway shows active, process exists, but zero output.

## Fix Applied
```bash
kill 43506
nohup python3 /home/dealsdesk/dealsdesk_agent.py >> /home/dealsdesk/logs/dealsdesk_agent.log 2>&1 &
```
- New PID 61316 started at 16:50
- Cycle 1 complete: 38 scanned, 40 hits returned, 0 new (all scams filtered)
- eBay quota refreshed (40 hits confirms API responding)

## Key Distinction from Quota Exhaustion
| Scenario | Process State | Hits Returned | Action |
|----------|---------------|---------------|--------|
| Daily quota exhausted (errorId 2001) | Running, logging "quota exhausted" | 0 | Wait for midnight UTC reset; pivot to alt sources |
| **429 backoff sleep (hrtimer_nanosleep)** | **Sleeping, NO logs** | **0** | **Restart agent — backoff timer stuck** |

## Detection Pattern
```bash
# Check if dealsdesk agent is stuck in backoff
ps -p <PID> -o pid,stat,wchan,cmd
# If WCHAN = hrtimer_nanosleep and no recent logs → STUCK
```

## Related
- DeepSeek key `****ed97` now INVALID (Auth Fails, not just -$0.35) — blocks enrichment fleet-wide, but DealsDesk eBay scanning is zero-model-cost (unaffected)
- Redis `successbrian:outbox` is a **stream** (XADD), not list (LPUSH) — use `redis-cli XADD` not `LPUSH`
- Meghan agent in outbox = `meghan-alpha` (not `meghan`)
- AnythingLLM on port 3000 (not 3001)