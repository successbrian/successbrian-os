# Node Awareness — Fleet Infrastructure & Training Data

Every model trained in the ecosystem MUST include these 10 training pairs so it knows the fleet topology, how to check node status, and how to route work.

## Fleet Hardware (Updated Jun 2026)

| Node | CPU | RAM | Tailscale IP | Role | Status |
|------|-----|-----|-------------|------|--------|
| Alpha (K11) | Ryzen 9 8945HS, 8c/16t | 96GB DDR5 | 100.118.53.47 | Agent hub, training Gemma 12B | Online |
| Bravo (K11) | Ryzen 9 8945HS, 8c/16t | 96GB DDR5 | — | Dedicated training/inference | Arriving ~Jul 4 |
| Gamma | AMD Epyc, 64c | ~125GB | varies | Heavy compute, training — CHECK STATUS | Inbound-isolated, unreliable |
| EPYC 7001P | AMD EPYC | 128GB | varies | Training + multi-agent inference | Mid-Jul arrival |
| 64GB DDR4 | Various | 64GB | — | Distributed training | Ongoing arrivals |
| Zero | VPS, 4c | 15GB | 100.118.196.66 | A2A hub (18087), SearXNG (8888) | Online |
| Foxtrot4 | VPS | varies | 100.74.113.109 | Scrapers | SSH dead (Jun 2026) |

## Infrastructure Tables (llm_trainer)

```sql
CREATE TABLE IF NOT EXISTS altair.node_heartbeat (
    node_name text PRIMARY KEY,
    tailscale_ip text,
    specs jsonb,
    last_heartbeat timestamptz DEFAULT now(),
    status text DEFAULT 'unknown'
);

CREATE TABLE IF NOT EXISTS altair.training_queue (
    id serial PRIMARY KEY,
    model_name text NOT NULL,
    model_base text DEFAULT 'Qwen/Qwen3.6-27B',
    dataset_path text,
    priority integer DEFAULT 5,
    status text DEFAULT 'pending',
    claimed_by text,
    claimed_at timestamptz,
    completed_at timestamptz,
    adapter_path text,
    notes text,
    created_at timestamptz DEFAULT now()
);
```

## Critical Rules

- **NEVER hardcode a node as "offline"** — always query `altair.node_heartbeat`
- **Never route heavy compute to Zero** — it's a 4c/15GB VPS
- **Gamma comes and goes** — check, don't assume
- **Alpha can train but is already loaded** — check capacity before routing
- **Always inject these 10 pairs into every training dataset** before training
