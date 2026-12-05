# Standalone Agent Systemd Deployment Pattern

**Established Jul 28, 2026.** The correct pattern for deploying custom Python agents as systemd services on K11.

## Pattern (from Oliabo gateway services)

```ini
[Unit]
Description=Agent Name — description
After=network-online.target
Wants=network-online.target
StartLimitIntervalSec=0

[Service]
Type=simple
User=successbrian
Group=successbrian
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
WorkingDirectory=/home/successbrian/.hermes
Environment="HOME=/home/successbrian"
Environment="PATH=/home/successbrian/.hermes/hermes-agent/venv/bin:..."
Environment="VIRTUAL_ENV=/home/successbrian/.hermes/hermes-agent/venv"
Environment="HERMES_HOME=/home/successbrian/.hermes"
Environment="HERMES_PROFILE=agent-name"
Restart=always
RestartSec=15
MemoryMax=2G
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

## For Custom Python Daemons (non-Hermes)

```ini
[Unit]
Description=Custom Agent — description
After=network.target postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/agents/workspace
ExecStart=/usr/bin/python3 /home/agents/workspace/agent_name.py
Restart=always
RestartSec=30
# For credential-heavy agents, use a wrapper:
# ExecStart=/usr/bin/python3 /home/agents/workspace/start_agent_name.py

[Install]
WantedBy=multi-user.target
```

## Key Pitfalls

1. **`hermes gateway start` requires root** — use `python -m hermes_cli.main gateway run --replace` for systemd
2. **`hermes gateway start -p profile` needs sudo** — the systemd approach with `HERMES_PROFILE` env var works without root
3. **Custom daemons need WORKING directory** — set `WorkingDirectory` so relative paths resolve
4. **Credential agents need wrapper script** — never embed API keys in the ExecStart line (see `credential-escaping-pitfall.md`)
5. **OOMScoreAdjust=-100** for critical agents — prevents OOM killer from targeting them

## Working Examples (Jul 28)

| Service | Type | Status |
|---------|------|--------|
| `sbos-watcher.service` | Custom Python | Active |
| `task-dispatcher.service` | Custom Python + wrapper | Active |
| `altair-telegram.service` | Custom Python + wrapper | Active |
| `health_monitor` | System crontab | Active |
| `hermes-gateway-oliabo-*.service` | Hermes gateway | Active (21) |
| `searxng-results-bridge.service` | Custom Python | Active |
| `oliabo-tracking.service` | Custom Python | Active |
