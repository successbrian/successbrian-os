# Cycle Log Storage — Cross-Profile Guard

## Problem

The `oliabo-search-cycle` skill is shared across profiles — it lives at the default profile level (`~/.hermes/skills/...`). When a city-scout session (e.g. `oliabo-atlanta`) tries to write a cycle log to `references/atlanta/`, the Hermes cross-profile write guard blocks it:

```
Cross-profile write blocked by soft guard: ... belongs to Hermes profile 'default',
but the agent is running under profile 'oliabo-atlanta'.
```

This happens because the skill's reference directory is owned by the default profile, and the guard prevents one profile from writing into another's skill tree without explicit user direction.

## Solution

City-scout profiles should write cycle logs to their **own profile directory**, not to the shared skill's `references/<city>/`:

```python
# DO NOT write to shared skill references:
path = Path.home() / ".hermes" / "skills" / "prospecting" / "oliabo-search-cycle" / "references" / "atlanta"

# INSTEAD, write to the profile's own data directory:
path = Path.home() / ".hermes" / "profiles" / "oliabo-atlanta" / "data" / "cycle-logs"
```

## Recommended Profile-Level Storage

```
~/.hermes/profiles/<city>/
├── cycle-logs/
│   ├── search-cycle-2026-07-12-2102.md
│   └── ...
├── data/
│   └── ... (pipeline exports, temp files)
└── scripts/
    └── a2a-atlanta-cycle.py
```

Create the `cycle-logs/` directory if it doesn't exist:

```python
import os
log_dir = os.path.expanduser("~/.hermes/profiles/oliabo-atlanta/cycle-logs")
os.makedirs(log_dir, exist_ok=True)
```

## Reporting to the Shared Skill

The shared skill's `references/<city>/` directory is still the canonical place for **static reference material** (competitive intel, pipeline schema docs, event calendars). Only cycle-specific **run logs** should move to the profile-level directory. If a cycle produces a reusable finding (new event source, new query pattern, schema migration note), submit it to the shared skill's references via a separate channel (orchestrator request, or explicitly with `cross_profile=True` after user direction).

## Related

- `a2a-communication` skill pitfall #14: `Path.home()` misresolution under Hermes cron
- Cross-profile guard: part of Hermes profile isolation; not a security boundary, but protects against accidental cross-contamination
