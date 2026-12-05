---
name: on-demand-bus-report
description: "Run bus report on demand via /busreport from any platform."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# On-Demand Bus Report — Multi-Platform Handler

When the user sends a message containing the command `/busreport` (case-insensitive, possibly surrounded by other text), Altair should run the bus report script and return the result to the originating channel.

## Trigger

- User message text matches regex `(?i)/busreport` (i.e., contains the string `/busreport` ignoring case).

## Platform Detection

The agent knows the source platform via `agent.platform`:

| Platform | `agent.platform` | Response channel |
|----------|------------------|------------------|
| Telegram (via gateway) | `"telegram"` | `send_tg.py` |
| TUI (`hermes --tui`) | `"tui"` | Agent's final reply (stdout) |
| CLI (`hermes` / `hermes chat`) | `"cli"` | Agent's final reply (stdout) |

## Procedure

1. **Detect the command**: If the user's message contains `/busreport` (ignoring case), proceed.
2. **Identify source platform**: Read `agent.platform` to determine the response channel and source tag.
3. **Run the bus report script**: Execute `/home/successbrian/.hermes/scripts/bus_report.py` using the terminal tool, capturing both stdout and stderr.
4. **Prepare the response**:
   - If the script exits with code 0, treat stdout as the report.
   - If the script exits with non-zero, treat stderr as the error message.
   - Prepend a header with platform-specific tag:
     - Telegram: `🔍 On‑Demand Bus Report (Telegram)\n`
     - TUI: `🔍 On‑Demand Bus Report (TUI)\n`
     - CLI: `🔍 On‑Demand Bus Report (CLI)\n`
   - Append the script's output (stdout or stderr).
5. **Length check**: Telegram messages have a limit of 4096 characters. If the total response exceeds 3500 characters, truncate the script's output to fit, adding a note `[(output truncated)]`.
6. **Send via the originating channel**:
   - **Telegram**: Use `send_tg.py` script: `python3 /home/successbrian/scripts/send_tg.py "<response>"`
   - **TUI / CLI**: Print the response (agent's final reply is auto-delivered to the session).

## Notes

- The bus report script already inserts a row into `public.daily_brief_news` (category=`bus_report`) and creates a ref tag in `public.ref_tags` (agent=`altair`, topic=`bus_report`). Running it on demand will therefore also populate those tables.
- No additional configuration is needed; the script uses the same environment variables as the cron‑driven version.
- Ensure the terminal tool is enabled (it is by default).

## Example

**User sends (Telegram)**: `/busreport`
**Agent runs script and sends via send_tg.py**:
```
🔍 On‑Demand Bus Report (Telegram)
Bus Report @ Wed Sep 02 05:08PM
==================================================
No listings found.
```

**User types (TUI)**: `/busreport`
**Agent replies in TUI**:
```
🔍 On‑Demand Bus Report (TUI)
Bus Report @ Wed Sep 02 05:08PM
==================================================
No listings found.
```

## Implementation Hint

This skill is procedural; the agent should load it and, when it sees the trigger in a user message, follow the steps above using its available tools (terminal for execution, and then either direct tool invocation or a second terminal call to run send_tg.py for Telegram).

## Related Skills

- `dealsdesk-bus-report-ref-integration` — the cron-driven bus report integration with daily brief and ref tags.

---