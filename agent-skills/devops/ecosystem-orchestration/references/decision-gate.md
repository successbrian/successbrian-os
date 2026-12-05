# Decision Gate — AnythingLLM Consistency Check

Created Aug 19, 2026. Enforces the PRIME DIRECTIVE: every proposed decision must be checked against Brian's documented wishes in AnythingLLM before execution.

## Script
`/home/agents/workspace/scripts/decision_gate.py`

## Usage
```bash
python3 decision_gate.py --topic "training queue" --decision "freeze training until GPU node" --dry-run
python3 decision_gate.py --topic "model routing" --decision "route through 550B free"
```

## Output
Returns JSON: `{verdict: "AGREE"|"DISAGREE"|"UNKNOWN", reason, evidence[], docs_found, escalated, decision_id}`

- **AGREE** — proceed, evidence logged
- **DISAGREE** — STOP, writes to `altair.brian_decisions` for Brian
- **UNKNOWN** — no relevant docs found, flag knowledge gap

## Architecture
1. **Retrieve** — keyword search (ripgrep) over 69K AnythingLLM docs, title-priority
2. **Judge** — 550B free (Kilo gateway) compares decision vs docs
3. **Route** — DISAGREE → `brian_decisions` queue + outbox surface

## Key Fix (Aug 19)
Fixed latent bug: model reasoning block (`...`) was stripped with `text.split("", 1)` — empty separator crashes. Replaced with simple `text.find("{")` to jump to JSON.

## Integration
- Called by huddles/deliberation before any decision commits
- `agent-architecture` skill now mandates this gate
- `model-fleet-locked` skill cites it as enforcement