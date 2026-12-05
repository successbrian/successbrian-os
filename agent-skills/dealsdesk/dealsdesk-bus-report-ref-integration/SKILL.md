---
name: dealsdesk-bus-report-ref-integration
category: dealsdesk
description: Bus report to daily brief and ref tags Mon/Tue.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


Trigger: When you need the DealsDesk morning/evening bus report to appear in Brian's daily brief and generate a ref tag for TUI follow-up on Mondays and Tuesdays, AND when the user requests the bus report on-demand via Telegram or TUI.

Steps:
1. Edit `/home/successbrian/.hermes/scripts/bus_report.py`.
2. Ensure the script can generate a ref ID: import `hashlib` and use module-level `datetime` and `timezone`.
3. After building the `detail` and `title_esc` strings (just before the knowledge_bridge inserts), insert a block that:
   a. Inserts a row into `public.daily_brief_news` (category='bus_report').
   b. Creates a ref tag in `public.ref_tags` (agent='altair', topic='bus_report', importance='high', priority=1, status='pending').
   c. Keeps the existing knowledge_bridge inserts to altair and meghan.
4. Adjust the cron jobs for the bus report to run only on Mondays and Tuesdays:
   - altair-morning-bus-report: change schedule to `45 4 * * 1,2` (04:45 am).
   - altair-daily-bus-report: change schedule to `35 15 * * 1,2` (03:35 pm).
5. Test the script manually to verify it inserts into both tables and does not break on empty listings.
6. Verify that the ref tag appears in `public.ref_tags` and can be surfaced by `ref_tags.py list --important`.
7. **On-demand trigger**: The skill `on-demand-bus-report` (class-level umbrella) handles the `/busreport` command from any platform (Telegram, TUI, CLI). It runs the same `bus_report.py` script and returns the formatted output to the originating channel.
8. **Data Quality Improvements (Sep 2026)**: The script's WHERE clause now includes strict filters to exclude deleted, removed, ended, dead, inactive, and new listings. It also filters out titles containing words like 'deleted', 'removed', 'gone', 'unavailable', 'laptop', 'notebook', 'macbook', 'apple', 'domain', 'listing', 'business', 'training', 'headstone', 'studio'. Only listings with status = 'active' are considered. This ensures that the bus report only returns genuine, available deals.

## Weekly Self-Test

The weekly self-test for the on-demand bus report feature is documented in `references/weekly-selftest-procedure.md`. It runs the script, verifies `daily_brief_news`/`ref_tags` inserts, checks the Telegram bot token, inserts a selftest row into `on_demand_bus_report_invocation`, and pushes results to `knowledge_bridge`.

Pitfalls:
- Do not change the module-level import of `datetime` to `from datetime import datetime, timezone` inside the function without also using the module-level `datetime`; otherwise you'll get `UnboundLocalError`.
- Ensure the `detail_esc` is properly escaped for SQL (replace single quotes with two single quotes).
- The ref tag message_text should be truncated to a reasonable length (e.g., 500 characters) to avoid overly large rows.
- The cron jobs must be updated via `cronjob action=update` with the correct `job_id`s (see `cronjob action=list` to find them).
- If the script fails due to missing `ebay_lookup`, ensure the DealsDesk workspace is on `PYTHONPATH` (the script already adds it).
- **Sequence permission**: `successbrian` needs `USAGE` and `SELECT` on `on_demand_bus_report_invocation_id_seq` to insert into `ecosystem_central.public.on_demand_bus_report_invocation`; otherwise the insert fails with `permission denied for sequence`. Grant via `GRANT USAGE, SELECT ON SEQUENCE on_demand_bus_report_invocation_id_seq TO successbrian;`.
- **Platform detection**: The agent receives `agent.platform` at init (`"telegram"`, `"tui"`, `"cli"`, `"cron"`). Skills can read this to tailor responses (e.g., prepend source tag to on-demand output).
- **Reference**: See `references/on-demand-platform-detection.md` for platform detection details and on-demand response patterns.

---