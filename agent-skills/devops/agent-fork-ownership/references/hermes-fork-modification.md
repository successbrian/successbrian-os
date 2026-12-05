# Hermes Fork Modification — runtime knobs & patterns (proven 2026-09-16)

## reasoning_effort — the snappy-vs-accurate split

Hermes has a `reasoning_effort` knob. Valid values:
`none | minimal | low | medium | high | xhigh | max | ultra`  (default `medium`)

Config keys read by the live code:
- `agent.reasoning_effort` — interactive / front-end model.
- `delegation.reasoning_effort` — background subagents.
- `model.reasoning_effort` — alternative location (alias).

Set via `hermes config set agent.reasoning_effort minimal`. CAVEAT: `hermes config set`
may warn "not a recognized config key — saved anyway". That is a FALSE ALARM from the
CLI's known-keys list; the code DOES read it (config_defaults.py + run_agent reads
`agent_cfg.get("reasoning_effort")`). Confirm with `hermes config get agent.reasoning_effort`.

## snappy_ack — ingest → "Ready." → background

Pattern added to the fork (run_agent.py `run_conversation` forwarder): when
`agent.snappy_ack` is true and a fresh non-empty string user message arrives, short-circuit
the turn — persist the message to `$HERMES_HOME/intake_queue/YYYYMMDD_HHMMSS_%f.txt` and
return `{"final_response": "Ready.", "completed": True, "api_calls": 0, "messages": []}`
without running the agent loop. Rules:
- Wrap the whole branch in try/except so ANY failure falls through to the normal path.
- Use microsecond timestamps (`%f`) — no same-second overwrite on rapid intake.
- Match the result dict to ALL callers: `chat()` only needs `final_response`, but the
  script/demo path also reads `completed` / `api_calls` / `messages` — include them all.

## Editable install → restart semantics

The fork is an editable install (`.venv/lib/python3.11/site-packages/__editable__.hermes_agent-*.pth`).
- CODE edits (run_agent.py etc.) are source-linked but only take effect on RESTART — the
  running process imported the old module at startup.
- CONFIG edits (config.yaml) also need a restart (read at startup).
- No reinstall needed — editable means the source change is picked up on next start.

## Per-agent fork architecture (Brian's plan)

Per-agent lean forks: **Altair** (public daily VP, leanest), **CEO** (Meghan), **Lyra/SBOS**
(headless OS + multi-agent ecosystem hub: A2A, X search, scrapers, enrichment), **successbrian-cms**
(content), **general ecosystem VP** (DealsDesk/Content/Revenue). Capabilities distribute across
repos — vision lives in the ecosystem/DealsDesk repo, NOT Altair's. Scraper code + scraping
methodology = ALPHA → PRIVATE repos only, never public. Sequencing: cut other agents over to
their own forks BEFORE deleting shared modules from Altair's fork (they currently share Altair's
editable install, so a module delete would break them mid-flight).

## Two-box runtime split (Altair portable / Lyra home)

Altair runs on a portable mini PC (TUI, Telegram, voice, HTTP gateway, A2A client, LOCAL Postgres
for private second_brain + rolodex); Lyra/SBOS runs on the home box (ecosystem Postgres, A2A hub,
heavy workloads). Tailscale is the spine — never assume local network. Redis removed → Postgres
outbox + JSON-RPC A2A. second_brain is PRIVATE per agent; the fleet shares via
knowledge_bridge + agent_dreams (72h SBOS snapshot synced to Altair on connect).
