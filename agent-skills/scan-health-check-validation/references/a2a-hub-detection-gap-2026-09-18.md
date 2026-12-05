# A2A Hub Detection Gap — Session Detail (2026-09-18)

## The Bug
`huddle_management.py`'s `scan_for_upgrade_potentials()` checks A2A hub health at lines 465-484:

```python
result = subprocess.run(
    ["curl", "-s", "-X", "POST", "http://100.118.196.66:18087/",
     "-H", "Content-Type: application/json",
     "-d", '{"jsonrpc":"2.0","method":"agents/list","id":1}'],
    capture_output=True, text=True, timeout=10
)
if result.returncode != 0 or "error" in result.stdout.lower():
    upgrades.append({"type": "upgrade_potential", "title": "A2A hub unhealthy", ...})
```

**Gap:** The condition only triggers on non-zero HTTP status or "error" text. A hub returning valid JSON with zero agents (`{"jsonrpc":"2.0","result":{"agents":{}},"id":1}`) passes silently.

## Live Evidence
- A2A hub at `127.0.0.1:18087` returned `{"jsonrpc":"2.0","result":{"agents":{}},"id":1}` — zero agents registered
- Scan run: `python3 huddle_management.py scan --interval 4 --iterations 1` → "Found 0 upgrade potentials" (missed the issue)
- Pending request in `ecosystem_central.huddle_requests`: `c4415d4e-eb55-47c7-8a55-133a7f32b2bb` — "A2A hub unhealthy", created 2026-09-16, still pending, high priority
- Scan targets `100.118.196.66:18087` (external IP) while the hub is at `127.0.0.1:18087` — external endpoint may be unreachable in cron context

## Fix Required
1. Parse JSON response and validate semantic content, not just HTTP status
2. Check `len(result.get("result", {}).get("agents", {})) > 0`
3. Use localhost endpoint (`127.0.0.1:18087`) for reliability in cron contexts

## Impact
Critical — A2A hub is the central cross-agent communication channel. A silently healthy scan means cross-agent coordination is broken while monitoring reports success.