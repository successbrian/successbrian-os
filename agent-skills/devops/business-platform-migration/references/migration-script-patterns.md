# Business Platform Migration — Script Patterns

Reference patterns for migrating a business platform from K11 Alpha to a permanent home machine.

## Agent Profile Migration

```bash
# Copy agent profile from K11 Alpha to permanent machine
cp -r ~/.hermes/profiles/<platform>/ ~/.hermes/profiles/<platform>/
# Update profile config for permanent machine
# Update gateway connections
# Update shared resource paths
```

## Database Migration

```bash
# Export platform-specific tables
pg_dump -U <user> -d <db> -t <platform_table> -t <platform_table2> > platform_data.sql
# Import on permanent machine
psql -U <user> -d <db> -f platform_data.sql
```

## AnythingLLM Workspace Migration

```bash
# Copy workspace files
cp -r ~/.hermes/anythingllm/workspaces/<platform>/ /destination/
# Update workspace config for new machine
```

## Cron Job Migration

```bash
# Copy platform-specific cron entries
crontab -l | grep <platform> > platform_cron.txt
# Install on permanent machine
crontab platform_cron.txt
```

## Shared vs Platform-Specific Resources

### Shared (stay on K11 Alpha)
- AnythingLLM shared workspaces
- PostgreSQL `ecosystem_central` (shared DB)
- Telegram bot and router
- Logbeagle, Lyra, other monitoring agents
- Cron scheduling system (system crontab)
- A2A hub
- Shared skills and libraries

### Platform-Specific (move to permanent machine)
- Agent profile (`~/.hermes/profiles/<platform>/`)
- Agent scripts (all Python scripts in the platform's scripts directory)
- Platform-specific PostgreSQL tables (if unique to the platform)
- AnythingLLM workspace (if unique to the platform)
- Config files (YAML, JSON configs specific to the platform)
- Skills (platform-specific SKILL.md files)
- Cron jobs (platform-specific scheduled tasks)
- Vendor discovery data
- Price history data
- Platform-specific database functions

## Validation Checklist

After migration, run these checks on the permanent machine:

1. Agent starts and connects to all gateways
2. All database tables are accessible and writable
3. Price freshness checks work (<7 days)
4. Dip alerts fire correctly
5. Comparison logic produces correct totals
6. Labor handling is $0 for Brian's builds
7. All cron jobs are scheduled correctly
8. Database integrity is intact
9. Shared resources are accessible
10. No duplicate agent instances (PID lock works)