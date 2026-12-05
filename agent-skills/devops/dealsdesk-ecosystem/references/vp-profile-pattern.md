# VP-Level Agent Profile Pattern

When building VP-level agents that report to Meghan, follow this pattern.

## Profile Structure

Each VP profile lives at `~/.hermes/profiles/{profile-name}/` and contains:

| File | Purpose | Required |
|------|---------|:---:|
| `SOUL.md` | Identity, nature, core truths, domain, vibe | ✅ |
| `config.yaml` | Profile config, gateway port, sub-agents, databases, reports, alerts | ✅ |
| `AGENTS.md` | Workspace rules, mission, sub-agent roster, daily workflow, red lines | ✅ |
| `IDENTITY.md` | Name, level, reports_to, domain, key skill | ✅ |
| `USER.md` | Brian's profile, style preferences, key relationships | ✅ |
| `skills/` | Agent-specific skills | ❌ |
| `memories/` | Persistent memory | ❌ |
| `cron/` | Scheduled jobs | ❌ |
| `hooks/` | Event hooks | ❌ |
| `logs/` | Agent logs | ❌ |
| `images/` | Generated images | ❌ |
| `audio_cache/` | TTS audio files | ❌ |
| `pastes/` | Paste buffer | ❌ |
| `inbox/` | Incoming messages | ❌ |
| `shared-specs/` | Shared specifications | ❌ |
| `docs/` | Documentation | ❌ |

## VP Profile Conventions

- Gateway port: increment from altair's 18086 (18087 for revenue-vp, 18088 for content-vp)
- Sub-agents listed in config.yaml under `sub_agents`
- Reports to `meghan-alpha` in config.yaml
- Each VP commands a specific set of sub-agents from the existing ecosystem
- VP profiles are peers at the VP level, not sub-agents of Altair

## VP Profiles Created (Jul 30, 2026)

| Profile | Role | Gateway Port | Sub-Agents |
|---------|------|:---:|-----------|
| `revenue-vp` | VP of Revenue — tracks all revenue streams, monetization pipelines | 18087 | lead-capture-specialist, monetization-specialist, vibe-code-scout |
| `content-vp` | VP of Content & Growth — audience strategy, content ecosystem | 18088 | content-funnel, youtube-lead-scraping, social-media-scout |

## Profile Creation Checklist

1. Create directory at `~/.hermes/profiles/{profile-name}/`
2. Write SOUL.md (identity, nature, core truths, domain)
3. Write config.yaml (profile config, gateway, sub-agents, databases, reports)
4. Write AGENTS.md (workspace rules, mission, sub-agent roster, workflow)
5. Write IDENTITY.md (name, level, reports_to, domain)
6. Write USER.md (Brian's profile, style, relationships)
7. Create subdirectories: skills/, memories/, cron/, hooks/, logs/, images/, audio_cache/, pastes/, inbox/, shared-specs/, docs/
8. Set file permissions to 600 (owner read/write only)
9. Register in knowledge_bridge if the profile needs cross-agent communication

## Sub-Agent Pattern

VP-level agents command sub-agents that execute platform-specific work:

| VP Agent | Sub-Agents It Commands |
|----------|------------------------|
| revenue-vp | lead-capture-specialist, monetization-specialist, vibe-code-scout, blog-lead-scout |
| content-vp | content-funnel, youtube-lead-scraping, social-media-scout, seo-specialist, blog-specialist |

Sub-agents report to their VP at shift handoff times (2am, 5am for night shifts). VP aggregates results and reports to Meghan.
