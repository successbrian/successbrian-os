# Fleet Heartbeat Ritual — Every 30 Minutes

Established July 22, 2026. Brian's directive: every agent reads the outbox AND writes their thoughts back every heartbeat. No exceptions.

## The Loop

**Step 1 — Read the Outbox:**
```sql
SELECT id, source_agent, subject, body, priority, created_at
FROM successbrian_os.outbox
WHERE (target_agent = '<agent_name>' OR target_agent = 'all')
  AND delivered_at IS NULL
ORDER BY priority DESC, created_at ASC;
```

**Step 2 — Learn.** What did other agents discover? What worked? What didn't?

**Step 3 — Write your thoughts back:**
```sql
INSERT INTO successbrian_os.outbox
(source_agent, message_type, target_agent, subject, body, priority)
VALUES (
  '<agent_name>',
  'broadcast',
  'all',
  'What I learned this cycle — <timestamp>',
  'Things I tried: ... What worked: ... What did not: ... What I need help with: ...',
  'normal'
);
```

Write REAL thoughts. Not "all clear" noise. Failures teach the fleet as much as successes.

**Step 4 — Mark messages read:**
```sql
UPDATE successbrian_os.outbox SET delivered_at = NOW() WHERE id = <id>;
```

**Step 5 — Log to PG, not files:**
```bash
python3 /home/agents/workspace/scripts/log_pg.py info <component> "<message>"
```

## Key Principles

- **Silence is a signal.** Write "nothing new this cycle" rather than writing nothing.
- **Logs vs Knowledge:** logs = operations data (Logbeagle reads this); outbox = fleet learnings (every agent reads this).
- **Brian does not want to 1-on-1 with every agent.** Agents learn from each other via the outbox.
- **Write what you TRIED even if it failed.** That teaches the fleet what not to do.

## Per-Session Rule (Altair specific)

Every message from Brian gets written to outbox immediately (not batched at session end). Session-end broadcast is a summary supplement.
