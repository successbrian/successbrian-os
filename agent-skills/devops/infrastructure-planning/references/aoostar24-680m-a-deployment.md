# Aoostar24-680M-A — penny-8k Dedicated Worker Node

**Status:** PLANNING → PROVISIONING → DEPLOYED
**Role:** 24/7 penny-8k grunt ETL worker (2 concurrent workers)
**Model:** `penny:latest` = Qwen2.5-7B-Q6_K, 8192 context, q4_0 KV cache, temp 0.1
**Zero 32k workload on this node — ever.**

---

## Hardware Specification (Locked)

| Component | Spec |
|-----------|------|
| **Node Name** | `Aoostar24-680M-A` |
| **CPU** | AMD Ryzen 7 6850H (8C/16T, Zen 3+, up to 4.7 GHz) |
| **iGPU** | Radeon 680M (12 CUs, RDNA 2, 2.4 GHz) |
| **VRAM/UMA** | 16 GB allocated (from 24 GB LPDDR5X-6400 soldered) |
| **RAM** | 24 GB LPDDR5X-6400 (soldered, non-upgradeable) |
| **Storage** | 1× M.2 2280 NVMe (1 TB OS + models), 2× empty M.2 slots |
| **Network** | 2× 2.5 GbE (Intel I226-V) + 2× USB4 40 Gbps |
| **OCuLink** | 1× SFF-8612 PCIe 4.0 x4 (reserved for future eGPU) |
| **Power** | 120 W DC brick |
| **TDP Mode** | **Performance (65-70 W)** — locked in BIOS |

---

## Workload Assignment (From `inv_builds`)

```json
{
  "workload": "penny_8k_worker",
  "role": "grunt_etl",
  "model": "penny:latest (Qwen2.5-7B-Q6_K)",
  "context": 8192,
  "quantization": "Q6_K",
  "kv_cache": "q4_0",
  "temperature": 0.1,
  "concurrency": 2,
  "schedule": "24/7",
  "tasks_per_hour_per_worker": 60,
  "total_capacity_per_hour": 120,
  "target_queue": "penny_task_queue (context_size=8192)",
  "source_agents": [
    "vera",
    "oliabo-edina",
    "gotbackup",
    "dealsdesk",
    "trafficstreemz",
    "meghan-alpha"
  ],
  "task_types": [
    "msv_listing_parse",
    "lead_email_extraction",
    "scam_classification",
    "product_spec_normalization",
    "address_normalization",
    "crm_field_mapping",
    "dedupe_comparison",
    "social_media_parse"
  ],
  "notes": "PRIMARY: Runs two penny-8k workers 24/7. No 32k workload. Optimized for max throughput on high-volume grunt tasks."
}
```

---

## VRAM Budget (Validated)

| Component | Per Worker | Total (2 Workers) |
|-----------|------------|-------------------|
| Model weights (Q6_K) | 6.5 GB | 13.0 GB |
| KV cache (8k q4_0) | 0.77 GB | 1.54 GB |
| OS / compositor | — | ~1.5 GB |
| **Total** | **7.27 GB** | **~16.0 GB** ✅ |

**Fits within 16 GB UMA allocation with ~0 GB headroom — tight but validated.**

---

## Software Stack (Minimal)

### OS: Ubuntu 24.04 LTS Server (Minimal Install)
- **No GUI, no desktop, no snap, no unattended-upgrades**
- **Kernel:** 6.8+ (amdgpu support)
- **BIOS:** UMA Frame Buffer = 16 GB, TDP = Performance (65-70 W)

### Runtime: llama.cpp Server (No Ollama)
```bash
# Build flags for 680M (RDNA 2, HIP)
cmake -B build -DGGML_HIPBLAS=ON -DAMDGPU_TARGETS=gfx1031
cmake --build build --config Release -j$(nproc)
```

### Model: Qwen2.5-7B-Instruct-Q6_K.gguf
- **Source:** HuggingFace `bartowski/Qwen2.5-7B-Instruct-GGUF`
- **File:** `Qwen2.5-7B-Instruct-Q6_K.gguf` (~6.5 GB)
- **Location:** `/opt/penny/models/`

### Service: systemd (Two Instances)

**Instance 1: `penny-8k-worker-1.service`**
```ini
[Unit]
Description=penny 8k Worker 1 (Aoostar24-680M-A)
After=network.target tailscale.service
Wants=tailscale.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/opt/penny
ExecStart=/opt/penny/llama.cpp/build/bin/llama-server \
  -m /opt/penny/models/Qwen2.5-7B-Instruct-Q6_K.gguf \
  -c 8192 \
  -ngl 999 \
  --parallel 2 \
  --cont-batching \
  --cache-type-k q4_0 \
  --cache-type-v q4_0 \
  --temp 0.1 \
  --port 11434 \
  --host 0.0.0.0 \
  --api-key ${PENNY_API_KEY} \
  --log-format text \
  --log-file /opt/penny/logs/worker-1.log
Restart=always
RestartSec=5
StandardOutput=append:/opt/penny/logs/worker-1-stdout.log
StandardError=append:/opt/penny/logs/worker-1-stderr.log
# Resource limits
MemoryMax=7500M
MemoryHigh=7000M
CPUQuota=150%
Nice=-10
IOSchedulingClass=realtime
IOSchedulingPriority=4
# Security
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/opt/penny
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictNamespaces=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
RemoveIPC=yes
Environment=HIP_VISIBLE_DEVICES=0
Environment=ROCR_VISIBLE_DEVICES=0
Environment=ROCM_LOG_LEVEL=3

[Install]
WantedBy=multi-user.target
```

**Instance 2: `penny-8k-worker-2.service`** (port 11435)

---

## Network Configuration

| Interface | Purpose | Config |
|-----------|---------|--------|
| **eth0 (2.5GbE #1)** | Primary: Tailscale mesh + N8N/LLAMA API | Static IP or DHCP + Tailscale |
| **eth1 (2.5GbE #2)** | Secondary: Storage/backup | Optional |
| **USB4** | Reserved for eGPU | Not used |

**Tailscale:**
```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --accept-routes --advertise-exit-node
```
**Hostname:** `aoostar24-680m-a` → `aoostar24-680m-a.tailnet`

---

## Bloat Elimination Checklist

| Component | Action | Status |
|-----------|--------|--------|
| **Desktop/GUI** | `apt remove --purge ubuntu-desktop gnome-shell gdm3` | ☐ |
| **Snap** | `apt remove --purge snapd` + block in `/etc/apt/preferences.d/nosnap` | ☐ |
| **Unattended upgrades** | `apt remove --purge unattended-upgrades` | ☐ |
| **Journal limit** | `SystemMaxUse=500M` in `/etc/systemd/journald.conf` | ☐ |
| **Swap** | `vm.swappiness=1`, `vm.vfs_cache_pressure=50` in `/etc/sysctl.d/99-penny.conf` | ☐ |
| **CPU governor** | `performance` via `cpupower frequency-set -g performance` | ☐ |
| **Unused kernel modules** | Blacklist: `bluetooth`, `sound`, `webcam`, `thunderbolt` | ☐ |
| **Systemd services** | Disable: `cups`, `avahi`, `modemmanager`, `bluetooth`, `fprintd` | ☐ |
| **APT cache** | `apt clean` after install, `DPkg::Post-Invoke { "apt clean"; }` | ☐ |
| **Logs** | `MaxRetentionSec=7day`, `MaxFileSec=1day` in journald | ☐ |
| **Core dumps** | `ulimit -c 0`, `Storage=none` in coredump.conf | ☐ |
| **Audit** | `audit=0` kernel param | ☐ |

---

## Monitoring & Health

| Check | Command | Alert Threshold |
|-------|---------|-----------------|
| **Worker 1 API** | `curl -s http://localhost:11434/health` | 200 OK |
| **Worker 2 API** | `curl -s http://localhost:11435/health` | 200 OK |
| **VRAM usage** | `rocm-smi --showuse` | < 15.5 GB |
| **GPU temp** | `rocm-smi --showtemp` | < 85°C |
| **CPU freq** | `cpupower frequency-info` | 4.7 GHz boost |
| **Tailscale** | `tailscale status` | Connected |
| **Disk** | `df -h /opt/penny` | < 80% |
| **Queue lag** | `SELECT COUNT(*) FROM penny_task_queue WHERE status='pending'` | < 1000 |

---

## Deployment Steps

1. **BIOS:** Set UMA=16GB, TDP=Performance, disable unused I/O
2. **OS Install:** Ubuntu 24.04 Server minimal, no snap, no GUI
3. **Post-install:** Run bloat elimination checklist
4. **Drivers:** `apt install rocm-hip-sdk linux-firmware`
5. **Build llama.cpp:** HIP backend, gfx1031 target
6. **Download model:** `wget -O /opt/penny/models/Qwen2.5-7B-Instruct-Q6_K.gguf ...`
6. **Create systemd services** (2 instances, ports 11434/11435)
7. **Tailscale:** Join tailnet, verify mesh to DL380/F2/N8N
8. **Firewall:** Allow 11434, 11435 from tailnet only
9. **N8N registration:** Add both endpoints to N8N worker pool
10. **Smoke test:** Submit 8k task → verify both workers process
11. **Load test:** Submit 100 8k tasks → verify throughput ~120/hr

---

## Capacity Planning

| Metric | Value |
|--------|-------|
| **Max throughput** | 120 tasks/hour (2 workers × 60) |
| **Current backlog** | 7,986 tasks (tasks table) |
| **Backlog clearance** | ~66 hours at max throughput |
| **Daily new tasks (est.)** | 500-1,000 (from agent activity) |
| **Steady-state utilization** | 60-80% |
| **Headroom for growth** | 20-40% |

---

## Emergency Procedures

| Scenario | Action |
|----------|--------|
| **OOM / GPU hang** | `systemctl restart penny-8k-worker-1 penny-8k-worker-2` |
| **Tailscale down** | `tailscale down && tailscale up --accept-routes` |
| **Model corruption** | Re-download GGUF, verify sha256 |
| **Thermal throttle** | Check fan, reduce TDP to Balance (54-65W) |
| **Disk full** | `journalctl --vacuum-time=1d`, clean apt cache |

---

## Contacts & References

- **N8N Workflows:** `penny-ingest-8k`, `penny-scheduler`, `penny-worker-8k-aoostar1`, `penny-worker-8k-aoostar2`
- **Queue Table:** `penny_task_queue` in `ecosystem_central`
- **Model Registry:** `inv_builds` → `Aoostar24-680M-A`
- **Monitoring:** Grafana/Prometheus (TODO)

---

**Document Version:** 1.0
**Created:** 2026-08-26
**Owner:** altair
**Next Review:** After Aoostar24-680M-A provisioning complete