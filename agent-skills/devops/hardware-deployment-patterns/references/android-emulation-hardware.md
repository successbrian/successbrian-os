# Android Emulation Hardware — Reference

## Waydroid vs Redroid Resource Profiles

### Waydroid (Linux container, headless-friendly)
- Uses host kernel + Android userspace via Linux namespaces
- Software rendering (llvmpipe) works for headless/background tasks
- GPU passthrough optional — needed for interactive UI or smooth rendering
- Per instance: 2-4 GB RAM, 2 CPU cores, 10-15 GB storage
- Headless instances can run at scale on CPU + RAM alone

### Redroid (full Android VM via QEMU/KVM)
- Full Android virtualization — requires GPU passthrough for usable performance
- Without GPU: UI is laggy/stuttering, not worth running
- Per instance: 4-8 GB RAM, 2-4 CPU cores, 15-20 GB storage, GPU passthrough required

### USB Video Chip Approach
- USB-connected video capture chip or USB display adapter
- Provides display output for headless Waydroid without a dedicated GPU
- Cost-effective alternative to GPU passthrough for non-interactive use cases
- Suitable for: testing, automation, recording, mobile lead enrichment
- Does not compete with Penny's GPU resources on Node Echo

## Hardware Sizing for "Tons" of Instances

Target: 4-8+ concurrent Android emulator instances

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| CPU | 8 cores | 16+ cores | AMD EPYC/Threadripper or used Xeon W-series |
| RAM | 32 GB | 64-128 GB | 4-8 GB per instance + host overhead |
| GPU | None (Waydroid headless) | 1-2 GPUs (Redroid/interactive) | USB video chip for headless display output |
| Storage | 100 GB | 200+ GB NVMe | 10-20 GB per Android image |
| Network | 1GbE | 2.5GbE+ | Container communication |

## Machine Separation Rule

**Android emulation must run on a separate machine from Node Echo (X11SSL-F).**

Node Echo's remaining pool (3 CPU threads, ~45 GB RAM) is shared across:
- Penny (24/7 anchor workload)
- Host services (Redis, A2A Hub, LiteLLM)
- Agents (Mavity, Lyra)
- LXC containers (n8n, SearXNG, PostgreSQL, Nginx/Tailscale)

Android emulators would starve the entire ecosystem. Use a dedicated box.

## Cost-Effective Entry Points

1. **Used Dell PowerEdge / HP ProLiant** — 64-128 GB RAM, 8-16 cores, add GPU
   - Cost: $300-600 (used server) + $300-400 (GPU)
   - Best bang-for-buck for headless Waydroid fleet

2. **Custom build on used Xeon W-series board** — 128 GB RAM, 16-24 cores, 2x GPU
   - Cost: $800-1200
   - More headroom, purpose-built for emulation workloads

3. **USB video chip only** — no GPU needed for headless Waydroid
   - Cost: $30-80 per chip
   - Scales well for large headless fleets