# Silent Logging Pattern for no_agent Scripts

## The Rule
`no_agent` scripts must NEVER produce stdout/stderr output. Any output gets delivered via the messaging bridge and causes spam.

## Wrong (Causes Spam)
```python
print("Service restarted")           # ❌ Telegram spam
print(f"Lyra: fixed {count} issues") # ❌ Telegram spam
logging.info("message")              # ❌ Telegram spam
sys.stdout.write("msg")              # ❌ Telegram spam
```

## Right (Silent)
```python
def log(level, source, msg):
    """Write to PostgreSQL system_logs table, never to stdout."""
    pg("llm_trainer", f"""
        INSERT INTO altair.system_logs (source, level, message) 
        VALUES ('{source}', '{level}', '{msg[:500]}');
    """)

# Usage
log("INFO", "lyra_watchdog", f"RESTARTING {svc} (was {status})")
log("WARN", "lyra_watchdog", f"{svc} failed {count} restarts - escalating")
```

## Escalation (Not Telegram)
For urgent issues, write to agent_daily_status with needs_brian=true:

```python
pg("llm_trainer", f"""
    UPDATE altair.agent_daily_status 
    SET issues = 'ESCALATED_TO_BRIAN: {svc} needs attention',
        needs_brian = true
    WHERE agent_name = 'lyra' AND report_date = CURRENT_DATE;
""")
```

## Applies To
- All `--no_agent` cron jobs
- Watchdog scripts  
- Health check scripts
- Any script delivering to Telegram/Discord/Slack

## Verification
Run the script and check: no terminal output should appear in Hermes logs.