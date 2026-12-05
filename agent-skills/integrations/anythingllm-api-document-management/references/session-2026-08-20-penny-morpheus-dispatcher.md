# Penny/Morpheus High‑Throughput Dispatcher Plan

## Overview
A stateless dispatcher API inserts incoming Penny (`qwen2.5:7b`) and Morpheus (`qwen2.5:14b`) requests into a PostgreSQL job queue. Worker loops on any host (DL380p G8, mini‑PC, etc.) poll the queue, claim a job, check locally for a free GPU (≥ 12 GB VRAM) or free CPU, run the appropriate Ollama model, and write the result back. Power is kept under a single 750 W PSU by running CPUs at base clock and capping GPU power to ~150 W each. The design uses existing AnythingLLM routing‑rules concepts and respects the model‑fleet note that these models may run on CPU.

## Components
1. **Dispatcher API** (Flask/FastAPI) – `/penny` and `/morpheus` endpoints insert jobs.
2. **PostgreSQL job table** `penny_morpheus_jobs` with columns: `id UUID PK`, `task_type`, `payload JSONB`, `created_at`, `claimed_by TEXT`, `result JSONB`, `finished_at`, `claimed_at`.
3. **Worker script** (`worker.py`) runs on each participating host:
   - Detects free GPU via `nvidia-smi`/`rocminfo`/`intel_gpu_top` (requires ≥ 12 GB VRAM, <20 % util, <30 % memory used).
   - Detects free CPU via 1‑minute load < 0.5 × physical cores.
   - Claims the oldest unclaimed job (`FOR UPDATE SKIP LOCKED`).
   - Sets `CUDA_VISIBLE_DEVICES=0` (or `HIP_VISIBLE_DEVICES=0`) if GPU free, else leaves GPU vars unset for CPU fallback.
   - Executes `ollama run qwen2.5:7b "<payload>"` for Penny or `qwen2.5:14b "<payload>"` for Morpheus.
   - Writes result JSON back to the `result` column and sets `finished_at`.
4. **Power‑limit setup** (optional but recommended):
   - Disable Intel Turbo in BIOS (or cap cores to base frequency).
   - Set GPU power cap via sysfs (AMD) or `nvidia-smi -pl 150` (NVIDIA) to limit each card to ~150 W.
5. **Observability**:
   - Workers POST a minute‑heartbeat to AnythingLLM `/api/learn` with `host`, `gpu_util`, `cpu_util`, `jobs_last_min`.
   - AnythingLLM stores these documents for trend analysis.
   - Log each routing decision to `/var/log/penny_morpheus_router.log`.

## Why This Fits the Constraints
- **VRAM ≥ 12 GB**: Workers only claim a GPU if `memory.total >= 12000` MiB; otherwise they fall back to CPU (allowed by model‑fleet note).
- **Power ≤ 650 W (single PSU)**: Base system ≈ 300 W; two GPUs capped at 150 W each = 300 W; total ≈ 600 W, leaving headroom.
- **Routing‑rules compatibility**: Uses the same mechanism as AnythingLLM Router (setting GPU env vars or leaving unset for CPU).
- **Model‑fleet CPU fallback**: Honours the “or via CPU (slow)” note.
- **No 8 GB GPUs**: GPU‑free test explicitly rejects < 12 GB cards.
- **Future 16 GB minimum**: Change the check to `>= 16000` when needed.
- **24/7 steady load**: Stateless API + worker loop scales linearly with host count.
- **Knowledge capture**: All details, decisions, and learned parameters are uploaded to AnythingLLm via the `upload_to_anythingllm.py` script (see below).

## Uploading This Plan to AnythingLLM
The following command was used to store this document:

```bash
export ANYTHINGLLM_API_KEY=brx-f0e823115544-437ca8b9d060
export ANYTHINGLLM_URL=http://localhost:3001
python3 /home/agents/workspace/scripts/upload_to_anythingllm.py /tmp/plan.md --workspace ecosystem-brain
```

## Learned Facts (from this exchange)
- Penny (`qwen2.5:7b`) requires only **8 GB+ VRAM**; therefore it runs comfortably on any 12 GB+ GPU.
- Morpheus (`qwen2.5:14b`) requires **16 GB+ VRAM**; a 12 GB GPU is insufficient, so Morpheus must either run on a GPU with ≥ 16 GB or fall back to CPU.
- The model‑fleet skill explicitly notes that Penny and Morpheus can run **via CPU (slow)**, validating the CPU‑fallback path in the dispatcher.
- AnythingLLM’s hardware‑compatibility list favours AMD GPUs for lower power draw, but NVIDIA cards are acceptable if they meet VRAM/power limits.
- Power budgeting for a DL380p G8 on a single 750 W PSU leaves ≈ 350 W for GPUs after CPU/RAM/storage/fans (~300 W).
- Setting GPU power limits to ~150 W each via sysfs (AMD) or `nvidia-smi -pl` (NVIDIA) keeps total draw within the 650 W continuous cap when CPUs are run at base clock.
- The AnythingLLM Router can dispatch tasks based on model type and set environment variables (`CUDA_VISIBLE_DEVICES`, `HIP_VISIBLE_DEVICES`) to select GPU or CPU.
- Using a PostgreSQL job table with `FOR UPDATE SKIP LOCKED` provides a simple, lock‑free work‑queue that works across many hosts without a central scheduler.
- Workers can be launched as Hermes delegated tasks, systemd services, or simple screen/tmux sessions—all are compatible with the existing Hermes‑based operational model.
- Continuous monitoring via IPMI (`ipmitool sensor`) and GPU utilities (`nvidia-smi`, `rocminfo`, `intel_gpu_top`) ensures power and temperature stay within safe limits.
- The design allows future scaling: add more hosts, raise the VRAM minimum to 16 GB by adjusting the worker’s check, or replace GPUs with higher‑VRAM cards while keeping the same dispatcher/worker logic.

## Next Steps (for you)
1. **Create the job table** in your PostgreSQL instance (run the SQL once).
2. **Set the `PG_DSN` environment variable** on every host that will run a worker.
3. **Deploy the dispatcher API** (Docker, systemd, or Hermes delegated task).
4. **Launch the worker loop** on each host you want to participate (via Hermes delegation is recommended to keep consistency with your existing workflow).
5. **(Optional) Apply GPU power caps** and disable CPU Turbo as described.
6. **Test** by posting a sample Penny or Morpheus request to the dispatcher and verifying that the result appears in the job table or is returned via a webhook.
7. **Monitor** power draw with IPMI and GPU utilisation with the appropriate tool; adjust power limits if needed.
8. **Document** any observed power numbers or performance metrics in AnythingLLM for continuous improvement.