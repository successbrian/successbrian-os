# QLoRA Hardware Validation — Sep 7 2026

## Finding
The QLoRA training plan (`/home/successbrian/QLORA_TRAINING_PLAN.md`) assigns adapters to hardware that does not exist or is unreachable:

| Planned Hardware | Actual Status | Impact |
|-----------------|---------------|--------|
| Node Echo RTX 3060 (12GB) | **Unreachable** — SSH fails | Penny adapters blocked |
| K11 Alpha RX 780M (16GB) | **Does not exist** — has old Radeon HD 6470M + no ROCm compute | Morpheus adapters blocked |
| Local AMD GPU | Radeon HD 6470M, **0% utilization**, 69°C idle | Useless for training |

## Verification Commands
```bash
# Node Echo reachability
ssh -o ConnectTimeout=5 node-echo 'hostname && nvidia-smi --query-gpu=index,utilization.gpu,memory.used,memory.total --format=csv,noheader 2>/dev/null || echo no-nvidia'
# Expected: connection fails or "no-nvidia"

# K11 Alpha GPU reality
ssh -o ConnectTimeout=5 k11-alpha 'rocm-smi --showid 2>/dev/null || lspci | grep -i vga || echo no-gpu'
# Expected: Radeon HD 6470M (Phoenix3), NOT RX 780M

# Local GPU
lspci | grep -i 'vga\|3d'
rocm-smi --showallinfo 2>/dev/null || echo 'No AMD GPU tools'
```

## Current Reality
- **0 QLoRA adapters trained** — plan is all assignment, zero execution
- **0 training jobs running** — no GPU processes, no QLoRA scripts active
- CPU-only training attempted once (instagram pipeline) — **failed** due to dataset column mismatch
- No cloud GPU rental configured (RunPod, Lambda, etc.)

## What IS Available
- CPU-only training (unreliable, limited to small models like Qwen2.5-3B)
- Cloud GPU rental (RunPod RTX 4090 ~$0.50/hr, Lambda ~$0.80/hr)
- Remote nodes (Node Echo unreachable, K11 Alpha no discrete GPU)

## Action Required
Before assigning adapters to hardware:
1. Verify node reachability: `ssh -o ConnectTimeout=5 <host> 'hostname'`
2. Verify GPU existence: `ssh <host> 'nvidia-smi'` or `rocm-smi --showid`
3. Verify ROCm compute capability: `ssh <host> 'rocm-smi --showpids'` — "No KFD PIDs" means no active GPU compute
4. Update `QLORA_TRAINING_PLAN.md` hardware assignments to match reality

## Decision
Do NOT schedule QLoRA training on nodes with unreachable or non-existent GPUs. Either:
- Procure RTX 3060/4060 for Node Echo (~$300)
- Rent cloud GPU for burst training (RunPod/Lambda)
- Continue CPU-only training with smaller models only
