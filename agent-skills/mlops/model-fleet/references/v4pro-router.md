# DeepSeek V4 Pro Balance-Gated Router

Built Oct 28, 2026. Routes Brian's requests through V4 Pro when balance > $1, otherwise uses Sonic (qwen3.6-a3b-35b on Node Zero).

## Architecture

```
V4 Pro Balance Table (ecosystem_central DB)
    ↓
v4pro_state_checker.py (cron, every 30min) writes balance
    ↓
v4pro_router.py checks balance vs $1 threshold
    ↓
hermes config set model.default + model.provider
    ↓
Cache file: v4pro_router_state.json
```

## Files

| File | Purpose |
|------|---------|
| `/home/agents/workspace/v4pro_router.py` | Router script (auto/force/balance/status) |
| `/home/agents/workspace/v4pro_router.sql` | SQL query for balance check |
| `/home/agents/workspace/v4pro_state_checker.py` | Writes balance to DB every 30min |
| `/home/successbrian/.hermes/profiles/altair/v4pro_router_state.json` | Cache: model/provider/forced/last_check/balance |
| Cron job `v4pro-balance-router` | Polls every 30min, runs auto |

## Table Schema

```sql
CREATE TABLE IF NOT EXISTS successbrian_os.v4pro_balance_history (
    id SERIAL PRIMARY KEY,
    checked_at TIMESTAMPTZ DEFAULT NOW(),
    available BOOLEAN NOT NULL,
    usd NUMERIC(10,2) NOT NULL,
    source TEXT NOT NULL DEFAULT 'v4pro_state_checker.py'
);
CREATE INDEX idx_v4pro_balance_history_checked_at
    ON successbrian_os.v4pro_balance_history (checked_at DESC);
```

**DB:** `ecosystem_central` (not `successbrian_os`).  
**Columns:** `available` (boolean), `usd` (numeric) — NOT `usd_balance`.

## Config State

```yaml
model:
  default: sonic
  provider: custom:Sonic

cron:
  model: sonic
  model_provider: custom:Sonic

custom_providers:
  - name: Sonic
    base_url: http://100.118.53.47:11435/v1
    model: qwen3.6-a3b-35b
  - name: QwenA3B
    base_url: http://127.0.0.1:11439/v1
    model: qwen-a3b
  - name: DeepSeekV4Pro
    base_url: https://api.deepseek.com/v1
    model: deepseek-v4-pro
```

## Router Logic

```
IF forced == 'v4pro': use deepseek-v4-pro
ELIF forced == 'sonic': use sonic
ELIF balance >= $1.00 AND available=True: use deepseek-v4-pro
ELSE: use sonic
```

## Pitfalls

1. **Table can go missing.** The cron `v4pro_state_checker` writes to `successbrian_os.v4pro_balance_history` but if the table is deleted, writes fail silently. Check with `\d successbrian_os.v4pro_balance_history`. Recreate from schema above if needed.
2. **Column is `usd`, not `usd_balance`.** A common copy-paste error. The v4pro_router.sql file uses the correct name.
3. **DB is `ecosystem_central`.** The table is in `ecosystem_central`, not in a `successbrian_os` database. The psql connection must target `ecosystem_central`.
4. **Cron job is local-only in TUI.** Cron output is saved but not delivered in TUI sessions. Use `deliver='telegram'` or `deliver='all'` for live notifications.

## Verification

Run `python3 /home/agents/workspace/v4pro_router.py auto` — should output `ROUTER: deepseek-v4-pro` when balance >= $1, or `ROUTER: sonic` when below threshold. Check cache file for current state.

## History

- **Oct 28, 2026:** Created balance-gated router system. Table was missing — recreated it. Router verified 23/23 tests pass. Cron job deployed.
