# Node Zero Recovery — Sep 13 2026

## Incident Summary
`mavity.service` on Node Zero (srv1485029) was inactive/dead. Dependent services (`mavity-alpha-bridge`, `searxng`, `watchdog-node-zero`) were disabled.

## Root Cause
- DeepSeek negative balance cascade on Sep 11 triggered SIGTERM under load
- `--replace` flag contention from multiple gateway restarts
- Stale `gateway.lock` file blocking restart

## Recovery Steps
1. `systemctl start mavity.service` — came up in ~14ms, no config changes needed
2. `systemctl enable mavity-alpha-bridge.service searxng.service watchdog-node-zero.service`
3. `systemctl start mavity-alpha-bridge.service searxng.service watchdog-node-zero.service`
4. Verified A2A hub registration: `mavity-zero` registered as `orchestrator`, status active

## System State Post-Recovery
- Load: 0.28 (4 cores)
- RAM: 34.5% used (10.2G available)
- Disk: 58.2% used (80.6G free)
- All dependent services active

## Key Commands
```bash
# Verify service status
systemctl is-active mavity.service
systemctl is-enabled mavity.service

# Enable and start dependent services
sudo systemctl enable <service1> <service2> <service3>
sudo systemctl start <service1> <service2> <service3>

# Verify A2A hub registration
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | python3 -c "import json,sys; d=json.load(sys.stdin); [print(f'{n}: {v[\"status\"]}') for n,v in d['result']['agents'].items() if 'zero' in n.lower() or 'mavity' in n.lower()]"
```

## Lessons
- When DeepSeek balance negative → all profiles with `deepseek-v4-pro` default will SIGTERM under load → restart loop → dead gateway
- `systemctl start` on a stopped-but-not-crashed service is the fastest recovery path
- Enabling and starting dependent services (alpha-bridge, searxng, watchdog) was necessary for full Node Zero operational restoration
- `systemctl enable` is required when services are disabled, not just `start`