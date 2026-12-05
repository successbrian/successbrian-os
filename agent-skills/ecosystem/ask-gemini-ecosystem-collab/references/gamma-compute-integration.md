# Gamma Compute Node — Architecture Reference (Round 9)

**Context:** Gamma runs on InstantlyClaw.com. Powerful compute 24/7. We cannot SSH into it — it can only SSH out to us. It goes up and down unpredictably. Data lives there temporarily but must flow back to Alpha permanently.

## Connectivity: AutoSSH + Systemd

Gamma initiates permanent reverse SSH tunnel to Alpha:
```
AutoSSH (systemd Restart=always) on Gamma
  → maps port 2222 on Alpha → port 22 on Gamma
  → flags: ServerAliveInterval=30 ServerAliveCountMax=3
  → tunnel auto-heals when Gamma blips
```

## Self-Healing: Local Watchdog on Gamma

Since we can't SSH in when Gamma dies, Gamma must fix itself:
- **Python watchdog script** run via cron every 2 minutes
- Checks: local service health + Alpha endpoint via tunnel
- If 3 consecutive checks fail: auto-restarts services (`systemctl restart openclaw`, `autossh`)
- No human intervention needed

## Data Sync: Store-and-Forward Queue

```
Gamma discovers intel → writes to local SQLite queue immediately
  → background sync daemon batch-flushes to Alpha PostgreSQL when tunnel is healthy
  → no dropped writes, no pipeline stalls from flaky connectivity
```

## Compute Delegation: Gamma Polls, Alpha Holds

- Task queue stays on Alpha's PostgreSQL
- Gamma workers poll through reverse tunnel
- Pull batch of pending jobs → process locally → push results back
- Polling decouples execution speed from network stability

## Up/Down State: Heartbeat + Dead-Man's Queue

- Gamma sends heartbeat to Alpha every 60 seconds over tunnel
- If Alpha sees 0 heartbeats for 3 consecutive minutes → flags Gamma as `offline`
- Alpha re-routes pending tasks to local runners or pauses them until Gamma returns

## Build Order

1. AutoSSH + systemd tunnel config on Gamma
2. Local watchdog script (2-min cron)
3. Store-and-forward queue (SQLite on Gamma)
4. Background sync daemon
5. Alpha heartbeat receiver + offline flag
6. Task queue with re-routing on Gamma offline
