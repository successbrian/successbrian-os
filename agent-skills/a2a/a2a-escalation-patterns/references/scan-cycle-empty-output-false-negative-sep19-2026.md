# Scan Cycle Empty Output — False Negative Diagnostic (Sep 19, 2026)

## Incident

Huddle Management System scan cycle ran:
- `python3 huddle_management.py scan --interval 4 --iterations 1` → 0 upgrade potentials, clean exit
- `python3 huddle_management.py agenda --date 2026-09-19` → header only, no content, exit 0

**Superficial result**: All clear — no issues found.

**Actual state**:
- A2A hub: 0 agents registered (expected 16+) — critical
- 3 HIGH-priority requests pending 3-11 days (all invisible to agenda per 48h dedup)
- 0 huddle sessions completed today

## Root Cause Pattern

Empty scan/agenda output is a FALSE NEGATIVE when:
1. A2A hub is empty → cross-agent infrastructure broken but scan doesn't check this
2. Pending requests are >48h old → agenda dedup window hides them (huddle pitfall #19)
3. No huddles ran today → agenda has nothing to report, but cadence is behind

## Diagnostic Queries (run after EVERY scan cycle)

```bash
# A2A hub health
curl -s -X POST "http://127.0.0.1:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
# Alert if "agents" is empty or has <5 entries

# Stale pending requests (invisible to agenda but real issues)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central \
  -c "SELECT id, source_agent, request_type, title, priority, status, created_at FROM public.huddle_requests WHERE status='pending' ORDER BY created_at DESC;"

# Today's huddle completion rate
psql -h /var/run/postgresql -U successbrian -d ecosystem_central \
  -c "SELECT COUNT(*) FROM public.huddle_sessions WHERE status='completed' AND started_at::date = CURRENT_DATE;"

# Gateway registration vs hub state (gateways UP but agents NOT registered)
systemctl list-units --type=service --no-pager | grep "hermes-gateway" | wc -l
# Compare against A2A agent count from agents/list
```

## Escalation Trigger

Report to Brian immediately if ANY of these are true after a scan:
- A2A hub agent count < 5
- Any pending request > 48h old
- 0 huddles completed today (weekday)
- Gateway services running but hub shows 0 agents (infrastructure up, coordination down)

## Resolution

All issues escalated via knowledge_bridge + reported in daily huddle brief.
A2A hub recovery: restart hub service, check agent registration pipeline.