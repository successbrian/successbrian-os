# On-Demand Bus Report — Platform Detection & Source Tagging

## Platform Detection in Agent Initialization

The agent receives a `platform` parameter at initialization, which is exposed as `agent.platform`:

| Session type | `agent.platform` value | Source tag in `sessions.source` |
|--------------|------------------------|--------------------------------|
| Telegram (via gateway) | `"telegram"` | `"telegram"` |
| TUI (`hermes --tui`) | `"tui"` | `"tui"` |
| CLI (`hermes` / `hermes chat`) | `"cli"` | `"cli"` |
| Cron job | (not set via platform) | `"cron"` |

The `platform` value is used to inject platform-specific hints into the system prompt via `PLATFORM_HINTS` in `system_prompt.py`.

## Source Detection in Skills

Skills can access the platform via:
- `agent.platform` (string: "telegram", "tui", "cli", etc.)
- The platform hint text that was injected into the system prompt
- Session metadata: `chat_id`, `chat_type`, `thread_id`, `user_id` (available as `agent._chat_id`, `agent._chat_type`, etc.)

## On-Demand Response Pattern

When the `/busreport` command is detected, the skill should:
1. Run the bus report script
2. Capture stdout/stderr
3. Prepend a header that includes the source platform:
   - Telegram: `🔍 On‑Demand Bus Report (Telegram)`
   - TUI: `🔍 On‑Demand Bus Report (TUI)`
   - CLI: `🔍 On‑Demand Bus Report (CLI)`
4. Send the response back to the originating channel:
   - Telegram: via `send_tg.py`
   - TUI/CLI: print to stdout (agent's final reply)

## Implementation Location

- **Skill**: `telegram-busreport-command` (class-level umbrella for on-demand bus report)
- **Script**: `/home/successbrian/.hermes/scripts/bus_report.py`
- **Send helper**: `/home/successbrian/scripts/send_tg.py`

## Verification

Test each platform:
```bash
# From CLI
hermes chat -q "/busreport"

# From TUI (interactive)
# Type: /busreport

# From Telegram
# Send: /busreport to @altairaltair_bot
```

All three should produce identically formatted bus reports with the appropriate source tag in the header.