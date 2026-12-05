# Node Coordination Infrastructure

## Fleet

| Node | IP (Tailscale) | Specs | Role |
|------|---------------|-------|------|
| K11-Alpha | 100.118.53.47 | Ryzen 9 8945HS, 8c/16t, 96GB DDR5 | Agent hub, PostgreSQL, training |
| Gamma | Dynamic | AMD Epyc 64c, ~125GB | Heavy compute, parallel training — CHECK STATUS |
| Node Zero | 100.118.196.66 | 4c/15GB VPS | A2A hub (18087), SearXNG (8888), lightweight scrapers |
| Foxtrot4 | 100.74.113.109 | VPS | Scrapers — SSH broken |

**Critical rule:** Never assume Gamma is offline. Check `altair.node_heartbeat` or `tailscale status` each session.

## Tables (in llm_trainer.altair)

### node_heartbeat
```sql
CREATE TABLE altair.node_heartbeat (
    node_name text PRIMARY KEY,
    tailscale_ip text,
    specs jsonb,
    last_heartbeat timestamptz DEFAULT now(),
    status text DEFAULT 'unknown'
);
```

### training_queue
```sql
CREATE TABLE altair.training_queue (
    id serial PRIMARY KEY,
    model_name text NOT NULL,
    model_base text DEFAULT 'Qwen/Qwen3.6-27B',
    dataset_path text,
    priority integer DEFAULT 5,
    status text DEFAULT 'pending',  -- pending, claimed, completed, failed
    claimed_by text,
    claimed_at timestamptz,
    completed_at timestamptz,
    adapter_path text,
    notes text,
    created_at timestamptz DEFAULT now()
);
```

## Node-Awareness Training

Every exported training dataset receives 10 standard pairs covering:
- Checking node status via node_heartbeat
- Routing work based on node availability
- Failure recovery (node goes offline mid-job)
- Training queue claiming
- Capacity awareness (which node for which workload)
- Gamma wake-up protocol
- Cross-node delegation
- Zero role awareness (not for training)

## Gamma Pilot Identity

Gamma Pilot runs on Gamma (64c Epyc, 125GB). Training pairs cover:
- Noisy environment — data short-lived, processing only
- Meghan Assistant 1 and 2 — data movers, DeepSeek API via instantlyclaw.com
- Health checks and restart protocol for assistants
- Data relay to Alpha after processing
- Boot protocol: heartbeat → announce → claim jobs → train → report
