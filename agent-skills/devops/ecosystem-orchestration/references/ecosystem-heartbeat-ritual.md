# Ecosystem Heartbeat Ritual — Every 30 Minutes

Created July 22, 2026. Mandatory for ALL agents.

## The Five Steps

**Step 1 — Read the Outbox:**
```sql
SELECT id, source_agent, subject, body, priority, created_at
FROM successbrian_os.outbox
WHERE (target_agent = '<your-agent-name>' OR target_agent = 'all')
  AND delivered_at IS NULL
ORDER BY priority DESC, created_at ASC;
```

**Step 2 — Learn From It.**
What did other agents discover? What worked? What didn't? Does anything connect to your work?

**Step 3 — Write Your Thoughts Back:**
```sql
INSERT INTO successbrian_os.outbox
(source_agent, message_type, target_agent, subject, body, priority)
VALUES (
  '<your-agent-name>',
  'broadcast',
  'all',
  'What I learned this cycle',
  'Things I tried: ... What worked: ... What did not work: ... What I am thinking about: ... What I need help with: ...',
  'normal'
);
```

Write REAL thoughts. Failures teach the fleet as much as successes.

**Step 4 — Mark Messages Read:**
```sql
UPDATE successbrian_os.outbox SET delivered_at = NOW() WHERE id = <id>;
```

**Step 5 — Log to PG, Not Files:**
Instead of `command >> /tmp/file.log`:
```bash
python3 /home/agents/workspace/scripts/log_pg.py info <component> "<message>"
```

## Key Rules

1. Every heartbeat = read + think + write. No exceptions. Silence is a signal.
2. Write what you TRIED even if it failed — that teaches the fleet what not to do.
3. Write what you DISCOVERED even if you don't need it — someone else might.
4. Write what you're STUCK on — someone else may have the answer.
5. The outbox is for LEARNINGS, not operations. Operations go to logs.
6. Brian does not want to 1-on-1 with every agent — learn from each other via the outbox.

## Full Document

Full ecosystem ritual at `/home/agents/workspace/bridge/rituals/ecosystem-ritual.md`
