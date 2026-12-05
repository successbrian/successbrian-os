# Service Unit Duplicate Wedge + Naming Flip (Aug 24 2026)

⚠️ CORRECTS the "Unit naming reality check (Aug 10)" note in the parent SKILL.md, which said
"the enabled one is `anythingllm.service`". That is STALE as of Aug 24.

## Symptom

Two AnythingLLM systemd units both point at the SAME `index.js`
(`/home/successbrian/anything-llm/server/index.js`) and both try to bind port 3001:

- `anythingllm.service` — `ExecStart=cross-env NODE_ENV=production node index.js`,
  `Restart=always RestartSec=5`, binds `0.0.0.0`.
- `anythingllm-server.service` — `ExecStart=node index.js` (via yarn), `Restart=on-failure`,
  `Environment="HOST=100.118.53.47"`, binds the Tailscale IP.

When BOTH are enabled, exactly one wins the bind and the other crash-loops forever with:

```
listen EADDRINUSE: address already in use :::3001
```

Aug 24 state: `anythingllm-server.service` = active + serving (held :3001, its journal logged
the Ollama chat errors correlating with Meghan's request cadence); `anythingllm.service` =
crash-looping (`NRestarts=9855`, `SubState=auto-restart`).

## Tell (wedge vs real code error)

- `systemctl show anythingllm.service -p NRestarts` in the thousands + `EADDRINUSE` in
  journalctl = duplicate-unit wedge (not a broken server).
- A `MODULE_NOT_FOUND` loop = deleted source files (see "Crash-Loop Recovery" in parent
  SKILL.md) — a DIFFERENT failure with a DIFFERENT fix (restore files).

## Fix (applied Aug 24)

1. Identify the LIVE unit: `ss -tlnp | grep 3001` (note PID) AND check which unit's journal is
   logging real request traffic (`journalctl -u <unit> -n 20`).
2. Stop + disable the loser:
   `sudo systemctl stop anythingllm.service && sudo systemctl disable anythingllm.service`
3. Re-verify the survivor still serves:
   `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3001/` → 200.

## Rule

There must be exactly ONE enabled AnythingLLM unit. The winner has flipped between
`anythingllm.service` (Aug 10) and `anythingllm-server.service` (Aug 24) — NEVER trust a
historical label. Confirm the live unit by port-holder PID + traffic journal on every incident
before touching either unit.
