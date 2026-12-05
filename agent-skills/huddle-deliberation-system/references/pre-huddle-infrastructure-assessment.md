# Pre-Huddle Infrastructure Assessment

**Always run before any huddle — interactive CLI, subagent-delegated, or automated.** The assessment takes 5-10 minutes and often surfaces critical context that changes the agenda.

## Checklist

Run all checks in parallel where possible:

### 1. Profile Existence
```bash
ls /home/successbrian/.hermes/profiles/<agent>/
```
Look for: config.yaml, AGENTS.md, SOUL.md, cron/, gateway/, skills/, memories/

### 2. Gateway Status
```bash
cat /home/successbrian/.hermes/profiles/<agent>/gateway_state.json 2>/dev/null
cat /home/successbrian/.hermes/profiles/<agent>/gateway.lock 2>/dev/null
```
Check: running/stopped/fatal, Telegram polling state, exit reason, active agents count.

### 3. Cron Jobs
```bash
cat /home/successbrian/.hermes/profiles/<agent>/cron/jobs.json 2>/dev/null | python3 -m json.tool
```
Check: job names, schedules, last_run_at, last_status, next_run_at, enabled state.

### 4. Database Tables
```sql
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' AND table_name LIKE '%<agent>%' 
ORDER BY table_name;
```
Also check for domain-specific tables (e.g., crypto_*, huddle_*).

### 5. A2A Registration
```bash
curl -s http://100.118.196.66:18087/agents 2>/dev/null | python3 -c "import sys,json; agents=json.load(sys.stdin); print([a['name'] for a in agents if '<agent>' in a.get('name','')])"
```

### 6. Knowledge Bridge Intel
```sql
SELECT id, sender, subject, urgency, created_at 
FROM knowledge_bridge 
WHERE sender ILIKE '%<agent>%' OR subject ILIKE '%<agent>%'
ORDER BY created_at DESC LIMIT 10;
```
**RED FLAG:** Any message marked `critical` or `important` that is >4 hours old and unacknowledged. This alone can reshape the huddle agenda.

### 7. Prior Huddles
```sql
SELECT id, started_at, status, summary 
FROM huddle_sessions 
WHERE right_agent = '<agent>' OR left_agent = '<agent>'
ORDER BY started_at DESC LIMIT 5;
```
Check: any stalled sessions (>30 min active), unresolved agreements, unacknowledged notifications.

### 8. huddle_vps Registry
```sql
SELECT agent, domain, display_name, active, added_at 
FROM huddle_vps WHERE agent = '<agent>';
```
Confirm the VP is registered and active.

## Case Study: OneTrade Huddle (Aug 8, 2026)

The pre-huddle assessment for OneTrade revealed:

| Check | Finding | Impact |
|-------|---------|--------|
| Profile | Exists since Aug 5, 19 directories | Confirmed agent is set up |
| Gateway | **DEAD** — Telegram polling conflict, fatal | No user-facing interface; low priority to fix |
| Cron | ACTIVE — hourly research @ :30, last OK 09:33 | Research pipeline is working |
| DB Tables | NONE dedicated — writes to shared knowledge_bridge | No tracking infrastructure exists |
| A2A | NOT registered | Can't receive agent-to-agent requests |
| Knowledge Bridge | **3 CRITICAL messages** (IDs 4136, 4204, 4223) — OneTrade.ltd confirmed exit scam, withdrawals frozen 24+ days | **Completely changed the huddle agenda** |
| Prior Huddles | NONE — first ever | No institutional knowledge to carry forward |

**Without the assessment**, the huddle would have proceeded with the original agenda (launch requirements, revenue roadmap for OneTrade.ltd recruitment). The knowledge_bridge check revealed the agent's own research had killed its mission. The huddle pivoted to agent repurposing.

## Agent Repurposing Protocol

When the pre-huddle assessment reveals that an agent's own research has invalidated its mission:

1. **Confirm the invalidation** — is the finding from the agent's own research? Is it corroborated by external sources?
2. **Don't retire the agent** — the research capability is valuable. Pivot the mission.
3. **Three questions to answer in the huddle:**
   - What is the agent still good at? (preserve the valuable capability)
   - What needs to stop immediately? (kill the dead mission)
   - What is the new, viable mission in the same domain? (pivot, don't scrap)
4. **Update AGENTS.md, SOUL.md, and huddle_vps.domain** to reflect the new mission
5. **Log the pivot as agreements in huddle_agreements** so there's a record of the decision

For OneTrade: OneTrade.ltd MLM recruitment → Crypto Revenue Scout (arbitrage, affiliate, content, airdrops).

## CRITICAL Knowledge Bridge → Huddle Escalation Rule

Any knowledge_bridge message with `urgency = 'critical'` that remains unacknowledged for **4+ hours** MUST trigger an immediate huddle. This rule came from the OneTrade debrief: three CRITICAL reports about the platform's collapse sat unread for days with no action.

Implementation:
- Altair's gateway should poll knowledge_bridge for critical messages every 30 minutes
- If critical message found with created_at > 4 hours ago AND no huddle session exists for that agent/issue, fire a huddle
- The huddle's first agenda item becomes the critical finding
