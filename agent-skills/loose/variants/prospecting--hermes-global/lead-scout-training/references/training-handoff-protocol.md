# Agent Training & Handoff Protocol

## The 48-Hour Training Model

When a new city scout or role agent (e.g. Oliabo Lead, Chicago scout) comes online, the training follows a structured 48-hour handoff:

### Hours 0-12: Foundation
- Create the Hermes profile with full directory structure
- Write SOUL.md (mission), IDENTITY.md, TOOLS.md, config.yaml
- Register on A2A hub (`agents/register` method)
- Introduce to the `people_unified` database and 15-table schema
- Walk through the agent manual (`people-unified` skill)
- Set up their city-specific config on Foxtrot4

### Hours 12-24: Active Training
- Help them run their first scrape (Frazer CMS, NPI, church directory)
- Help them create their first task queue
- Verify their tracking URL works (test `successbrianvps.com:7777/{city}?open=test`)
- Teach the "set a flag, process, move the flag" pattern
- Show them how to check in via `scout-checkin.py`

### Hours 24-36: Shadowing
- Let them run independently while you observe
- Answer questions as they come up
- Unblock any scraping or database issues
- Verify they can send a test email with tracking

### Hours 36-48: Final Handoff
- Confirm they can run their daily routine solo
- Verify A2A heartbeat is active
- Hand off the 2-hour check-in responsibility
- Cut over: they own the pipeline, you focus on Edina

## After 48 Hours
- The trained agent is fully responsible for their pipeline
- The trainer (Oliabo Edina) is Edina-only
- Escalation path: Scout → Lead Agent → Brian
- No more cross-city work from the trainer

## A2A Registration (for new agents)

```python
import json, urllib.request

# Register
req = urllib.request.Request('http://100.118.196.66:18087',
    data=json.dumps({
        'jsonrpc':'2.0','method':'agents/register','id':1,
        'params':{'agentId':'your-agent-id','role':'your-role','host':'alpha'}
    }).encode(),
    headers={'Content-Type':'application/json'})
with urllib.request.urlopen(req, timeout=5) as r:
    result = r.read().decode()  # {"registered": "your-agent-id", "heartbeat_ttl": 120}

# Heartbeat (stays active for heartbeat_ttl seconds)
req = urllib.request.Request('http://100.118.196.66:18087',
    data=json.dumps({
        'jsonrpc':'2.0','method':'agents/heartbeat','id':1,
        'params':{'agent_id':'your-agent-id','status':'active'}
    }).encode(),
    headers={'Content-Type':'application/json'})
```

## Full Hermes Profile Requirements

A complete Hermes agent needs these directories and files:

```
~/.hermes/profiles/{agent-name}/
├── config.yaml          # model provider, API key, base URL
├── SOUL.md              # mission, core truths, territory
├── IDENTITY.md          # role, reports-to, manages
├── TOOLS.md             # tools reference
├── secrets/             # API keys, credentials
├── scripts/             # agent scripts
├── cron/                # cron job configs
├── cron_results/        # cron output (auto-created)
├── hooks/               # event hooks
├── sessions/            # session data
├── skills/              # agent skills
├── workspace/           # working docs
├── plans/               # execution plans
├── logs/                # agent logs
├── memories/            # persistent memory
├── pairing/             # device pairing info
├── audio_cache/         # TTS cache
└── image_cache/         # image cache
```
