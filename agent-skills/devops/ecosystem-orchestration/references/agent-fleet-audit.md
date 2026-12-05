# Agent Fleet Audit — Finding Missing Coordination Slots

## When to Use

When an agent is suspected missing from a coordination layer (8am dream cycle, night shift, status check-in, cross-subscription). Covers: identifying active agents, cross-referencing against the current coordination schedule, determining which tier they belong in.

## Steps

### 1. List All Profiles

```bash
ls -d ~/.hermes/profiles/*/
```

### 2. Find Active Profiles (any enabled, non-paused cron jobs)

```python
import json, os

profiles_dir = "/home/successbrian/.hermes/profiles"
for d in sorted(os.listdir(profiles_dir)):
    path = os.path.join(profiles_dir, d)
    jfile = os.path.join(path, "cron", "jobs.json")
    if not os.path.isfile(jfile):
        continue
    with open(jfile) as f:
        data = json.load(f)
    jobs = data.get("jobs", [])
    active = [j for j in jobs if j.get("enabled", False) and j.get("state") != "paused"]
    if active:
        names = [j.get("name","?")[:40] for j in active[:4]]
        print(f"{d}: {len(active)} active — {', '.join(names)}")
```

### 3. Cross-Reference Against Coordination Layer

List the cron jobs that make up the coordination layer (e.g., all `0 8 * * 1-5` jobs) and compare against step 2 output. Profiles present in step 2 but absent from the coordination cron list are candidates.

### 4. Tier Classification

| Tier | Criteria | Example |
|------|----------|---------|
| 1 | Direct revenue/ops — should report every cycle | monetization-specialist, lead-capture-specialist |
| 2 | Pipeline/enrichment — report mid-cycle | compassorbit-specialist, contactflow-lead, lead-enricher |
| 3 | Niche intel — report on-demand or weekly | vibe-code-scout, trading-bot, pc-refurbish |
| Infrastructure | Machine health — needs lightweight signal | lyra |

### 5. Build the Coordination Job

Use the ecosystem's standard dream cycle template:
- Schedule: `0 8 * * 1-5`
- Profile: the agent's own profile
- Skill: `hermes-agent` (always)
- Prompt: Self-introspection + cross-read other agents' dreams + write dream
- Deliver: `local`
- enabled_toolsets: `terminal`, `file`

Check the model is appropriate — Tier 2/3 agents can use cheaper models (deepseek-chat) than the deepseek-v4-pro used by core agents.

### 6. Verify Next Run

After creation, run `hermes cron list` and confirm the job shows the correct next run time. Check `cron/jobs.json` in the profile's cron directory for manual inspection.

## Pitfalls

- **The same profile can have jobs in multiple profile directories.** Oliabo-chicago has jobs both in its own profile AND under oliabo-edina's cron (the lead agent schedules the fleet). Cross-reference the master cron list, not just per-profile scans.
- **Paused jobs won't show as active but the profile still exists.** Don't assume no active jobs = no profile. Check if the profile was recently paused (scheduler recovery, stuck jobs).
- **Jobs with `"state": "scheduled"` but `"enabled": false` are dead.** They're in limbo — not paused, not running. These won't cause scheduler blocks but are worth cleaning.
- **Agents on hold (like real-estate-lead Phase 2) still have dream jobs.** They just report "on hold" content. Don't remove them — they provide continuity when training completes.
