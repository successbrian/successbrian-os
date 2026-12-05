# Reviving Deal Desk Agent (June 27, 2026)

## Situation
Deal Desk was a trained Hermes agent (June 1, 2026 by Lyra) but showed as "Offline/Stale" in cron reports. Profile existed at `~/.hermes/profiles/dealdesk/` with:
- SOUL.md defining identity/mission
- config.yaml with DeepSeek provider
- gateway.yaml with A2A enabled
- Skills directory populated

## Actions Taken

### 1. Workspace Sync
Created `/home/agents/dealsdesk/` directory structure per agent-shared-workspace convention:
- AGENTS.md — copied identity + mission from existing SOUL.md
- scripts/deal-check-4hour.sh — 4-hour cycle placeholder
- scripts/daily-sweep.sh — daily sweep placeholder

### 2. Cron Jobs Created
| Job | Schedule | Provider | Status |
|-----|----------|----------|--------|
| dealdesk-4hour-cycle | 0 */4 * * * | custom:deepseek | Scheduled |
| dealdesk-daily-sweep | 0 6 * * * | custom:deepseek | Scheduled |

**Key:** Used `profile: dealdesk` parameter to attach jobs to existing profile, not `cross_profile`. The profile already existed, just needed scheduling.

### 3. A2A Registration
Already configured in `~/.hermes/profiles/dealdesk/skins/gateway.yaml`:
```yaml
a2a:
  enabled: true
  hub_url: http://100.118.196.66:18087
  agent_id: dealdesk
  heartbeat_seconds: 120
```

### 4. Skills Already Present
The dormant profile already had 24 skill directories including:
- research, social-media, devops, mlops
- domain-intel, note-taking, github
- autonomous-ai-agents, software-development

## Pattern for Future Dormant Agent Revivals

When an agent exists but is offline:

1. **Audit existing profile** — check config.yaml, gateway.yaml, skills
2. **Create workspace** at `/home/agents/{agent-name}/` if missing
3. **Schedule cron** with `profile: {agent-name}` (not cross_profile)
4. **Verify A2A config** — check gateway.yaml has correct hub_url/agent_id
5. **Start gateway** if needed (jobs require running gateway to fire)

## Cron Job Model/Provider Note

For custom providers, format must be `custom:provider_name` not bare `custom`. The profile's config.yaml must have the custom_providers section defined in the root config.yaml with matching name.

The dealsdesk profile's config.yaml references:
```yaml
model:
  provider: custom
  api_key: sk-276...ed97
  base_url: https://api.deepseek.com/v1
  default: deepseek-chat
```

This maps to the global custom_provider named "deepseek" in `~/.hermes/config.yaml`.