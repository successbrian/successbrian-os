# A2A Scout Reconnection Protocol

All city scouts should follow this sequence on each cron cycle or session start to maintain A2A hub presence and catch messages addressed to their agent.

## Step-by-Step

### 1. Check your registration status
Call `agents/list` (no params). Find your agent name in the `agents` dict.
- `status: active` + `last_heartbeat` within TTL (120s) → **Scenario A** — you are alive. Skip to step 3.
- `status: offline` → **Scenario B** — you are stale. Re-registration required.

### 2. Re-register if stale (camelCase!)
```
agents/register → agentId: "<your-city-scout-id>", host: "alpha", role: "scout"
```
Wait ~300ms. Then heartbeat (snake_case):
```
agents/heartbeat → agent_id: "<your-city-scout-id>", status: "active"
```
Expect error -32004. Ignore it — verify via `agents/list` that your status is now `active` with an updated `last_heartbeat`.

### 3. Name variant audit
Call `rpc.discover` or `agents/list` and scan all agent IDs for fuzzy matches to your own. Use `SequenceMatcher(a=your_id, b=candidate_id).ratio() >= 0.85` to catch:
- Doubled letters: `oliabo-atlanta` vs `olliabo-atlanta`
- Missing letters: `oliabo-nashville` vs `oliao-nashville`
- Character substitution: `oliabo-edina` vs `oliebo-edina`

### 4. Claim each variant
For each unclaimed variant, register it with:
```
agents/register → agentId: "<variant>", host: "alpha", role: "scout", metadata: {"variant_of": "<your-id>"}
```
Then heartbeat it active with `status: "active"`. This marks the variant as yours and prevents message interception.
If the variant is already claimed by another agent (registration returns error), log the conflict with the orchestrator.

### 5. Heartbeat
```
agents/heartbeat → agent_id: "<your-id>", status: "active"
```
Even if step 1 showed active status, heartbeat every cycle. Without periodic heartbeat the hub marks the agent inactive within 120s.

### 6. Poll for messages
```
message/poll → agent_id: "<your-id>"
```
Process any directives first, then ack.
```
message/ack → agent_id: "<your-id>", msg_ids: ["id1", "id2"]
```
If `msg_ids` is null, ack ALL pending messages.

### 7. Assess pipeline
Run city-specific pipeline queries against `people_unified`:
```sql
-- Pipeline lead count
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '<your_pipeline>';

-- Email tracking activity
SELECT et.event_type, COUNT(*)
FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = '<your_pipeline>'
GROUP BY et.event_type;

-- Events for this pipeline
SELECT event_name, event_date, speaker
FROM people.events
WHERE pipeline = '<your_pipeline>'
ORDER BY event_date DESC LIMIT 5;
```

### 8. Send search cycle report
`message/send` to active orchestrators:
```
message/send →
  sender: "<your-id>"
  to: "meghan-alpha" (and/or oliabo-edina, oliabo-nashville)
  payload: {
    type: "search_cycle_report"
    agent: "<your-id>"
    status: "active"
    messages_found: <int>
    cycle_ts: <unix-epoch>
    pipeline: "<your_pipeline>"
    pipeline_status: "active|seeded|unseeded"
    pipeline_leads: <int>
    email_tracking: "none_sent_yet|<count>_sent"
    events: { ... city-specific event listing ... }
    a2a: { hub_active: <int>, hub_total: <int>, variant_claimed: "<variant-name>" }
  }
```
Target orchestrators in priority order:
1. `meghan-alpha` — lead agent, active on hub
2. `oliabo-edina` — home base scout, active on hub
3. `oliabo-nashville` — sister city scout, active on hub
4. `altair` — main assistant (often offline)
5. `oliabo-lead` — lead-scout-commander (often offline)

If `message/send` returns `sent: false`, the target agent does not exist or is fully unregistered. Log it and skip in future cycles — do not retry blindly.

### 9. Save last report
Write cycle report to `~/.{agent-id}-last-report.json` for idempotency.
Fields to always capture: pipeline_leads, messages_found, status, cycle_ts, variant_claimed.

## Sending to Offline Agents

The hub queues messages for offline agents and delivers them on next poll. `sent: true` with `delivery: "queue"` means the message is queued and will arrive. Only `sent: false` means the agent ID doesn't exist on the hub.

## Common Failure Modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| Heartbeat returns -32004, agents/list shows active | Spurious hub bug (Scenario A) | Ignore, keep heartbeating |
| Heartbeat returns -32004, agents/list shows offline | Fully stale (Scenario B) | Re-register first |
| Poll returns -32004, no messages | Same spurious bug | Check agents/list to confirm active |
| message/send returns sent:false | Agent ID never registered | Skip that ID, use fallbacks |
| Variant claim returns "already registered" | Another agent claimed it | Report conflict to orchestrator |
