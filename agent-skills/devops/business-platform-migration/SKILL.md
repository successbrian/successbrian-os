---
name: business-platform-migration
description: Pattern for building a new business platform on K11 Alpha, testing it, then migrating to a permanent home machine. Covers what stays shared vs what moves, migration scripts, and validation.
author: Altair
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Business Platform Migration Pattern

## Overview

When building a new business platform (like DealsDesk), follow this pattern:

1. **Test on K11 Alpha** — develop and validate on the alpha machine
2. **Build out the platform** — all scripts, agents, DB schemas, AnythingLLM workspaces
3. **When functional, migrate to permanent home** — move platform-specific resources to a dedicated machine
4. **Shared resources stay where they are** — ecosystem-wide resources remain in place

## The Workflow

### Phase 1: K11 Alpha Development

On K11 Alpha:
- Build the agent (Hermes profile for the platform)
- Write all scripts (arbitrage, price tracking, vendor discovery, etc.)
- Create database schemas (platform-specific tables)
- Set up AnythingLLM workspace for the platform
- Configure cron jobs for the platform
- Test all functionality

### Phase 2: Validation on K11 Alpha

Before migration:
- Run full test suite on K11 Alpha
- Verify all calculations are correct
- **Verify price freshness checks work** — run `price_refresh.py` manually and confirm stale prices are detected and refreshed
- **Verify staleness enforcement** — confirm calculators block when prices are stale and return 0.0
- Verify dip alerts work
- Verify comparison logic works
- Verify labor handling works
- Verify all cron jobs are correct
- Verify database integrity
- **Verify automated price refresh timer is active** — `systemctl is-active price-refresh.timer`
- **Verify PID file lock prevents duplicate instances** — restart agent and confirm only 1 process

### Phase 3: Migration to Permanent Home

When the platform is functional and validated:

1. **Identify platform-specific resources** (these move):
   - Agent profile (e.g., `dealsdesk` profile at `~/.hermes/profiles/dealsdesk/`)
   - Agent scripts (all Python scripts in the platform's scripts directory)
   - Platform-specific PostgreSQL tables (if unique to the platform)
   - AnythingLLM workspace (if unique to the platform)
   - Config files (YAML, JSON configs specific to the platform)
   - Skills (platform-specific SKILL.md files)
   - Cron jobs (platform-specific scheduled tasks)
   - Vendor discovery data
   - Price history data
   - Platform-specific database functions

2. **Identify shared resources** (these stay):
   - AnythingLLM shared workspaces
   - PostgreSQL `ecosystem_central` (shared DB — or migrate if platform has unique tables)
   - Telegram bot and router
   - Logbeagle, Lyra, other monitoring agents
   - Cron scheduling system (system crontab)
   - A2A hub
   - Shared skills and libraries
   - Shared database connections

3. **Deploy to permanent machine**:
   - Install Hermes agent on the permanent machine
   - Create the platform profile
   - Copy platform-specific scripts
   - Create platform-specific database tables (if not already in shared DB)
   - Migrate AnythingLLM workspace
   - Set up cron jobs
   - Configure shared resource connections

4. **Validate migration**:
   - Run full test suite on permanent machine
   - Verify all calculations are correct
   - Verify price freshness checks work
   - Verify dip alerts work
   - Verify comparison logic works
   - Verify labor handling works
   - Verify all cron jobs are correct
   - Verify database integrity
   - Verify shared resources are accessible

5. **Decommission K11 Alpha**:
   - Archive K11 Alpha data
   - Update documentation
   - Remove K11 Alpha from active rotation

## Migration Script Pattern

### Agent Migration
```bash
# Copy agent profile
cp -r ~/.hermes/profiles/alpha/ ~/.hermes/profiles/<platform>/
# Update profile config for permanent machine
# Update gateway connections
# Update shared resource paths
```

### Database Migration
```bash
# Export platform-specific tables
pg_dump -U <user> -d <db> -t <platform_table> -t <platform_table2> > platform_data.sql
# Import on permanent machine
psql -U <user> -d <db> -f platform_data.sql
```

### AnythingLLM Workspace Migration
```bash
# Copy workspace files
cp -r ~/.hermes/anythingllm/workspaces/<platform>/ /destination/
# Update workspace config for new machine
```

### Cron Job Migration
```bash
# Copy platform-specific cron entries
crontab -l | grep <platform> > platform_cron.txt
# Install on permanent machine
crontab platform_cron.txt
```

## Key Principles

1. **Test on K11 Alpha first** — never deploy untested to production
2. **Shared resources stay shared** — don't duplicate what the ecosystem already provides
3. **Platform-specific resources move** — the agent, scripts, DB tables, and workspace go with the platform
4. **Validate after migration** — never assume migration worked; always verify
5. **Archive before decommission** — keep K11 Alpha data as backup
6. **Document everything** — migration steps, rollback procedure, validation checklist
7. **Respect Brian's schedule** — when planning migration work, account for Crew 2 (Mon/Tue), Wed off, Thu/Fri/Sat from home, Sun off (Idemia 2am-2:30pm). Migrations requiring Brian's presence must happen on Mon/Tue/Thu/Fri/Sat.

## Wednesday Schedule & Funding Cycle

Brian's Wednesdays are paydays (alternating Idemia/Crew2). Each Thursday, Brian provides the exact funding amount available for DealsDesk system builds. The `check_budget` step in the DealsDesk build sequence uses this Thursday figure.

**Wednesday Schedule:**
- Wed = payday (alternates Idemia/Crew2)
- Thu = exact funding available for DealsDesk
- Bountiful Harvest visits: 2x/month on Wed (manual scheduling)
- Norwood Young America food drive: 2nd Wed at 12:00 noon
- Medical appointments: Wed mornings as needed
- Business productivity: Wed afternoons

**Implications for migration planning:**
- Migrations requiring Brian's presence must happen on Mon/Tue/Thu/Fri/Sat
- Wednesday afternoons are available for business work but not migration work that requires Brian
- Thursday funding determines what can be built that week
- Budget checks in the build sequence use Thursday's funding amount

## Support Files

| File | Purpose |
|------|---------|
| `references/migration-script-patterns.md` | Migration script patterns for agent profiles, DB, AnythingLLM workspaces, and cron jobs |

## Pitfalls

- Don't move shared resources — they stay where they are
- Don't forget to update gateway connections after migration
- Don't skip validation — always run the full test suite on the permanent machine
- Don't decommission K11 Alpha before confirming the permanent machine is fully functional
- Don't duplicate database tables — if `ecosystem_central` is shared, use it; only create platform-specific tables if necessary