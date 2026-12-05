# Sep 17 2026 — Wildcard Worker Coverage Gap Resolution

## Problem
`enrichment_service_monitor.py` SERVICES list covered `wildcard-worker@1` through `@8` only. Four services were invisible to the 5-minute auto-recovery timer:
- `wildcard-worker@BBB.service` — BBB enrichment, string-ID instance
- `wildcard-worker@pricing.service` — pricing enrichment, string-ID instance
- `wildcard-worker@9.service` through `wildcard-worker@12.service` — numeric beyond list

These existed on disk but were disabled+inactive since Sep 5. Monitor reported healthy while they were dead.

## Root Cause
Two issues combined:
1. **SERVICES list drift**: Hardcoded enumeration stopped at `@8`; template-based services grew silently
2. **wildcard_worker.py crash on string IDs**: Line 662 did `int(args[i+1])` which crashed on `BBB` or `pricing` — services couldn't start properly

## Fix (Sep 17 2026)
1. Added `wildcard-worker@BBB`, `wildcard-worker@pricing`, `wildcard-worker@9` through `wildcard-worker@12` to SERVICES list in monitor script
2. Patched `wildcard_worker.py` line 662: `int(args[i+1])` → `try: int() except ValueError: keep string`
3. Restarted all affected services, enabled for boot persistence
4. Re-ran monitor to confirm all green

## Verification (Sep 18 00:29 CDT)
- Monitor run: ~5 seconds, 0 restarts
- 52/53 services active (only `vera_enricher` inactive — by design, 0 pending tasks)
- Timer active, firing every 5 minutes

## Key Pattern
When a monitor reports all services healthy but new instance names appear on disk, cross-check the SERVICES list immediately. Template-based services (`svc@*`) are NEVER auto-discovered — they require manual list updates. Always run `python3 scripts/verify-service-list.py` after worker scaling changes.