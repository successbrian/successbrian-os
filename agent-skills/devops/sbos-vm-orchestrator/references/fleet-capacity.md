# Fleet Capacity Planning for Bot VMs

## Node Specifications

| Node | RAM | CPU | GPU | Current Allocation | Available for Bot VMs |
|------|-----|-----|-----|-------------------|----------------------|
| **Node Echo** (X11SSL-F) | 64 GB | 4C/8T | — | Penny CPU (14GB/4vCPU), Penny GPU (4GB/1vCPU), LXC services | **~45 GB / 3 threads** — ORCHESTRATOR ONLY |
| **DL380 #1** | 128 GB | 28C/56T | 2x Arc B70 (32GB each) | people_unified primary, PostgreSQL | **~80 GB / 40 threads** — HEAVY BOT VMs |
| **DL380 #2** | 128 GB | 28C/56T | 2x Arc B70 (32GB each) | people_unified replica, DealsDesk | **~80 GB / 40 threads** — HEAVY BOT VMs |
| **K11 Alpha** | 64 GB | 8C/16T | Radeon 780M (iGPU) | Hermes gateway, A2A hub (v1), cron | **~30 GB / 8 threads** — LIGHT/BROWSER VMs |
| **K11 Bravo** | 64 GB | 8C/16T | Radeon 780M (iGPU) | Spare / migration target | **~50 GB / 12 threads** — LIGHT/BROWSER VMs |
| **Aoostar A** | 24 GB | 8C/8T | Radeon 680M (iGPU) | Penny inference | **~12 GB / 4 threads** — LIGHT VMs only |
| **Aoostar B** | 24 GB | 8C/8T | Radeon 680M (iGPU) | Penny inference | **~12 GB / 4 threads** — LIGHT VMs only |

---

## VM Capacity per Node

### DL380 (128 GB, 56 threads, dual Arc B70)

| Profile | Max Concurrent | RAM Used | CPU Used | GPU Used |
|---------|----------------|----------|----------|----------|
| `light` | 30 | 60 GB | 30 threads | 0 |
| `browser` | 15 | 60 GB | 30 threads | 0 |
| `heavy` | 4 | 32 GB | 16 threads | 2 GPUs |

**Recommended mix per DL380:** 8 browser + 2 heavy + 4 light = ~72 GB RAM, 36 threads

### K11 Alpha/Bravo (64 GB, 16 threads, iGPU only)

| Profile | Max Concurrent | RAM Used | CPU Used |
|---------|----------------|----------|----------|
| `light` | 15 | 30 GB | 15 threads |
| `browser` | 6 | 24 GB | 12 threads |
| `heavy` | 0 | — | — |

**Recommended mix per K11:** 4 browser + 6 light = ~40 GB RAM, 20 threads (oversubscribed but OK for burst)

### Aoostar (24 GB, 8 threads, iGPU)

| Profile | Max Concurrent | RAM Used | CPU Used |
|---------|----------------|----------|----------|
| `light` | 5 | 10 GB | 5 threads |
| `browser` | 2 | 8 GB | 4 threads |
| `heavy` | 0 | — | — |

**Recommended mix per Aoostar:** 2 browser + 2 light = ~16 GB RAM, 6 threads

---

## Total Fleet Capacity (Conservative)

| Profile | DL380×2 | K11×2 | Aoostar×2 | **Total** |
|---------|---------|-------|-----------|-----------|
| `light` | 8 | 12 | 4 | **24** |
| `browser` | 16 | 8 | 4 | **28** |
| `heavy` | 4 | 0 | 0 | **4** |

**Grand total: ~56 concurrent bot VMs** (mix-dependent)

---

## Scheduling Algorithm (vm_provision)

```python
def pick_target_node(profile: str) -> str:
    """
    Returns node with most free capacity for profile.
    Excludes Node Echo (orchestrator only).
    """
    candidates = {
        'light':    ['k11-alpha', 'k11-bravo', 'aoostar-a', 'aoostar-b', 'dl380-1', 'dl380-2'],
        'browser':  ['dl380-1', 'dl380-2', 'k11-alpha', 'k11-bravo', 'aoostar-a', 'aoostar-b'],
        'heavy':    ['dl380-1', 'dl380-2'],  # GPU required
    }
    
    for node in candidates[profile]:
        free = get_free_resources(node)  # from node_services + Proxmox API
        if free['ram_gb'] >= PROFILE_RAM[profile] and free['cpu_threads'] >= PROFILE_CPU[profile]:
            if profile == 'heavy' and free['gpu_count'] < 1:
                continue
            return node
    
    raise Exception(f"No capacity for {profile} profile on any node")
```

---

## Resource Tracking (node_services table)

```sql
-- Example entries for bot VMs
INSERT INTO public.node_services (node_name, service_name, service_category, port, status, config, resources, depends_on) VALUES
('dl380-1', 'bot-oliabo-lead-1', 'bot-vm', 22, 'running',
 '{"profile": "browser", "orchestrator": "node-echo"}',
 '{"ram_gb": 4, "cpu_threads": 2, "disk_gb": 20}',
 ARRAY['a2a-hub', 'postgresql', 'redis', 'pgbouncer']),

('dl380-1', 'bot-vera-enrich-1', 'bot-vm', 22, 'running',
 '{"profile": "light", "orchestrator": "node-echo"}',
 '{"ram_gb": 2, "cpu_threads": 1, "disk_gb": 10}',
 ARRAY['a2a-hub', 'postgresql', 'redis']),

('dl380-2', 'bot-dealsdesk-gpu-1', 'bot-vm', 22, 'running',
 '{"profile": "heavy", "orchestrator": "node-echo", "gpu": "arc-b70"}',
 '{"ram_gb": 8, "cpu_threads": 4, "disk_gb": 50, "gpu_model": "arc-b70"}',
 ARRAY['a2a-hub', 'postgresql', 'redis', 'vllm']);
```

---

## Capacity Query (for orchestrator)

```sql
-- Free resources per node
WITH allocated AS (
  SELECT node_name,
         SUM((resources->>'ram_gb')::int) as ram_used,
         SUM((resources->>'cpu_threads')::int) as cpu_used,
         SUM((resources->>'gpu_count')::int) as gpu_used
  FROM public.node_services
  WHERE service_category = 'bot-vm' AND status = 'running'
  GROUP BY node_name
)
SELECT n.name as node_name,
       n.ram_gb - COALESCE(a.ram_used, 0) as ram_free,
       n.cpu_threads - COALESCE(a.cpu_used, 0) as cpu_free,
       n.gpu_count - COALESCE(a.gpu_used, 0) as gpu_free
FROM public.owned_hardware n
LEFT JOIN allocated a ON n.name = a.node_name
WHERE n.name != 'Node Echo'  -- Exclude orchestrator
  AND n.status = 'online'
ORDER BY ram_free DESC;
```

---

## Monitoring Alerts

| Alert | Threshold | Action |
|-------|-----------|--------|
| Node RAM > 85% | `ram_free / ram_total < 0.15` | Block new provisions, trigger recycle |
| Node CPU > 90% | `cpu_free / cpu_total < 0.10` | Block new provisions |
| GPU fully allocated | `gpu_free == 0` | Queue heavy profiles |
| Orphaned VM (no heartbeat) | `last_used > 2h` AND `status = running` | Mark idle → recycle |
| Snapshot storage > 80% | Disk usage on Proxmox storage | Clean old snapshots |

---

## Cost per Bot VM (Amortized Hardware)

| Profile | Monthly Cost (power + depreciation) | Notes |
|---------|-------------------------------------|-------|
| `light` | ~$2/mo | Negligible on existing hardware |
| `browser` | ~$4/mo | |
| `heavy` | ~$15/mo | GPU depreciation dominant |

**vs Grok Bot:** $300/mo (SuperGrok Heavy) → **50-150x cheaper** for equivalent persistent compute.