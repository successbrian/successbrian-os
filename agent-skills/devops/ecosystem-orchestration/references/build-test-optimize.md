# Build → Test → Optimize → Test Again — Workflow Rule

**Established:** Jul 23, 2026 (Brian's explicit correction)

**The rule (in Brian's words):**
> "as you build things, test them too. make sure they work. really make sure they work. come back later and then optimize them. make sure the optimizations work."

## The Four-Phase Loop

1. **BUILD** — Write the code. Make it work at all.
2. **TEST** — Run it. Check the output. Fix crashes.
3. **OPTIMIZE** — Come back later. Now that it works, make it better.
4. **TEST AGAIN** — Run the optimized version. Make sure the optimization didn't break anything.

## Anti-Pattern (Don't)

```python
# DON'T: Build everything, test nothing, then wonder why it fails
# DON'T: Optimize before you have a working baseline
# DON'T: Skip retesting after optimization
```

## Correct Pattern (Do)

```python
# DO: Build a minimal version
# DO: Test it immediately — real output, real data
# DO: Fix crashes until it works
# DO: Walk away. Come back later.
# DO: Optimize the working version
# DO: Test the optimized version
# DO: If it breaks, revert to the working version and redo
```

## Real Example from Jul 23

**Fleet health board (`fleet-health.py`):**
1. Built the agent list and check functions → first run crashed with TypeError on None unpacking
2. Fixed the `check_recent_log()` return → ran successfully, got 7/9 agents
3. Added notes column for Mavity and Pipeline Watchdog → ran again, confirmed same output twice
4. Verified the two "down" agents were expected (Node Zero / cron-only)
5. Declared it working. Testing complete.

**Self-optimizing copy engine (not yet built — waiting for the pattern):**
- Build the variant_stats table first
- Test with mock data
- Build the trigger function
- Test with mock inserts
- THEN optimize: add auto-outbox notify, auto-kill stale variants, etc.
