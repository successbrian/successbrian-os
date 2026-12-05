# Telemetry — Unified Ingestion for All Nodes/Agents

Created Aug 19, 2026. Every agent/node reports LLM usage, intel, activity, compute to a single table.

## Scripts
| Script | Purpose |
|--------|---------|
| `/home/agents/workspace/scripts/telemetry_ingest.py` | CLI + ingestion endpoint |
| `/home/agents/workspace/scripts/telemetry.py` | Python module for agents (`from telemetry import report_llm...`) |
| `/home/agents/workspace/scripts/telemetry_summary.py` | Daily audit summary |

## Table
`public.telemetry_events` (ecosystem_central) — event_type: `llm`, `intel`, `agent`, `compute`

## Event Schemas
```json
// llm
{"model": "nvidia/nemotron-3-ultra-550b-a55b:free", "prompt_tokens": 1200,
 "completion_tokens": 300, "total_tokens": 1500, "latency_ms": 2400,
 "cost_usd": 0.0, "provider": "kilo"}

// intel
{"source": "searxng", "count": 42, "quality": 0.87, "category": "lead",
 "details": {}}

// agent
{"action": "scrape", "status": "success", "duration_ms": 45000, "details": {}}

// compute
{"job": "enrichment-cycle", "cpu_percent": 45.2, "mem_percent": 68.1, "gpu_percent": 0.0}
```

## Agent Usage (mandatory per agent-architecture)
```python
from telemetry import report_llm, report_intel, report_agent, report_compute, timed_agent

report_llm(model="...", prompt_tokens=..., completion_tokens=..., latency_ms=..., agent="my-agent")
report_intel(source="...", count=..., quality=..., category="...", agent="my-agent")
report_agent(name="my-agent", action="scrape", status="success", duration_ms=45000)
report_compute(job="...", cpu=..., mem=..., gpu=...)

@timed_agent("my-agent", "scrape")
def my_fn(): ...
```

## Cron
`telemetry-daily-summary` (every 1d) → `telemetry_summary.py --since "24 hours"`

## Verified
All 4 event types ingest → DB → query filter → summary sections (21/21 tests passed).