# The Wiring Rule — Jul 28, 2026

Brian's direct quotes from the session that established this rule:

> "stop building stuff and not wiring it up. why do you do that? i probably have 90+ fragments of unwired systems floating around"

> "does our 'paperclip' system work? seriously? i mean we can read the paperclip code. is there something in that code that fixes issues we're having here in our ecosystem?"

> "you figure out what needs to be built. you said goals are waiting. why are they waiting? can you fix that?"

## What Changed

Before this session, Altair would:
1. Create a standalone Python script in /home/successbrian/scripts/
2. Say "this is ready" 
3. Never wire it into the pipeline
4. Create a goal for "wiring" it later
5. Move on to the next fragment

Result: quality_gate.py, intel_capture.py, pre_enrichment_filter.py — all built as standalone scripts that never connected to anything.

## The Rule

**Every build must be:**
1. Importable (from sbos.module import function)
2. Wired (called by the system that needs it)
3. Tested (verified with real data)
4. Monitored (Pipeline Pulse or sbos_checks watching it)

**No fragments.** A script that writes to /tmp and is never read is worse than no script.

## The sbos Package

Built to enforce this: `/home/successbrian/sbos/`
- sbos.db — database connections
- sbos.goals — create, query, manage goals
- sbos.people.names — name quality scoring
- sbos.metro — metro detection and tier scoring
- sbos.intel — capture, categorize, detect patterns

Every new script imports from sbos instead of copy-pasting.
