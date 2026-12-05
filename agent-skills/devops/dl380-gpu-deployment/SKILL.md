---
name: dl380-gpu-deployment
description: Deploy GPU on DL380 — BIOS, power caps, budget procurement.
category: devops
tags: [dl380, gpu, inference, deployment, budget]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DL380 Gen8 — GPU Deployment (Budget-Optimized)

**Trigger:** Use when adding GPU compute to HP ProLiant DL380 Gen8 for local LLM inference. Covers BIOS config, power capping, burn-in validation, and budget GPU procurement.

**Authority:** Altair (VP Infrastructure) — GPU deployment on shared data nodes.

---

## Hardware Specification (Budget-Optimized)

**Per DL380 (2 nodes):**
- 2× **RTX 3090 24GB (used, ~$600-700 each)** — 48GB VRAM total per node
- Throttled: **200W each** (400W total GPU)
- CPU: 2× E5-2670 v2 **locked at 95W** (no turbo, base 2.5GHz)
- PSU: Single 750W hot-plug (validated at ~615W peak = 18% headroom)
- PCIe: Gen8 riser cages (PCIe 3.0 x16 physical, x8 electrical)

**Budget:** ~$1,200-1,400 per DL380 for GPUs (vs $3,000+ for new Arc Pro B70s)

---

## Pre-Deployment Checklist

### Physical Installation
- [ ] Secondary + tertiary PCIe riser cages installed
- [ ] Card support brackets secured (prevent sag in rack)
- [ ] PDB breakout cables: HPE backplane 12V → 2× 12VHPWR or 8-pin PCIe
- [ ] Verify GPU seating: both cards detected in BIOS (`F9` → System Information)

### BIOS Configuration (F9 → System Configuration → BIOS/Platform Configuration)
```
Power Management
  → CPU Power Management
    → Power Regulator: Custom
    → CPU Power Limit: 95 Watts (per socket)
    → Turbo Boost: Disabled
  → Thermal Configuration
    → Fan Profile: Maximum Performance
    → Minimum Fan Speed: 50% (override for GPU thermals)
PCIe Configuration
  → Slot 2 (Riser 1): Enabled, Gen3, x16
  → Slot 3 (Riser 2): Enabled, Gen3, x16
  → ASPM: Disabled (max performance)
```

---

## Software Power Cap (Post-Boot)

### NVIDIA GPU Tools
```bash
# Install
apt update && apt install -y nvidia-driver-550 nvidia-container-toolkit nvidia-smi

# Verify detection
nvidia-smi
lspci | grep -i nvidia
```

### Persistent Power Cap (systemd)
```bash
# /etc/systemd/system/nvidia-power-cap.service
[Unit]
Description=NVIDIA GPU Power Cap
After=multi-user.target

[Service]
Type=oneshot
ExecStart=/usr/bin/nvidia-smi -pl 200
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now nvidia-power-cap.service
```

### Verify Cap Applied
```bash
nvidia-smi -q -d POWER | grep -E "(Power Limit|Default Power Limit)"
# Should show 200.00 W for both GPUs
```

---

## Cooling & Thermal Validation

### Fan Curve Override (IPMI)
```bash
# Set aggressive fan curve targeting GPU zone
ipmitool raw 0x30 0x45 0x01 0x01  # Enable manual fan control
ipmitool raw 0x30 0x45 0x01 0x64  # Zone 1 (CPU): 100%
ipmitool raw 0x30 0x45 0x02 0x64  # Zone 2 (PCIe/GPU): 100%
```

### Temperature Monitoring
```bash
# GPU temps and power
nvidia-smi --query-gpu=power.draw,temperature.gpu,memory.used --format=csv

# System sensors
sensors | grep -E '(CPU|GPU|PCIe)'
```

---

## Validation Protocol (2-Hour Burn-In)

### Prerequisites
```bash
# Install inference stack
pip install llama-cpp-python[server] huggingface_hub

# Test model (7B @ 4-bit = ~4GB VRAM)
huggingface-cli download microsoft/Phi-3-mini-4k-instruct-gguf Phi-3-mini-4k-instruct-q4.gguf
```

### Burn-In Script (`/usr/local/bin/dl380-gpu-burnin.sh`)
```bash
#!/bin/bash
set -euo pipefail

LOG="/var/log/dl380-gpu-burnin-$(hostname)-$(date +%Y%m%d-%H%M%S).log"
MODEL="/root/models/Phi-3-mini-4k-instruct-q4.gguf"
DURATION=7200  # 2 hours

echo "=== DL380 GPU Burn-In $(hostname) $(date) ===" | tee -a "$LOG"
echo "Model: $MODEL" | tee -a "$LOG"
echo "Duration: ${DURATION}s" | tee -a "$LOG"

# Baseline
ipmitool dcmi power reading | tee -a "$LOG"
sensors | tee -a "$LOG"
nvidia-smi | tee -a "$LOG"

# Run inference loop
end=$((SECONDS + DURATION))
while [ $SECONDS -lt $end ]; do
  llama-server -m "$MODEL" -c 4096 -n 256 -p "Benchmark: " --port 8080 &
  PID=$!
  sleep 30
  kill $PID 2>/dev/null || true
  
  # Log every 5 min
  if [ $((SECONDS % 300)) -eq 0 ]; then
    echo "--- $(date) ---" >> "$LOG"
    ipmitool dcmi power reading >> "$LOG"
    sensors >> "$LOG"
    nvidia-smi --query-gpu=power.draw,temperature.gpu,memory.used --format=csv >> "$LOG"
  fi
done

echo "=== BURN-IN COMPLETE $(date) ===" | tee -a "$LOG"
```

```bash
chmod +x /usr/local/bin/dl380-gpu-burnin.sh
nohup /usr/local/bin/dl380-gpu-burnin.sh > /var/log/dl380-gpu-burnin.log 2>&1 &
```

### Pass Criteria
| Metric | Threshold |
|--------|-----------|
| PSU draw | < 680W sustained |
| CPU package power | < 100W per socket |
| GPU power | ≤ 205W per card |
| GPU temp | < 78°C |
| System fan RPM | < 90% max |
| Zero XID errors | `dmesg | grep -i xid` = empty |
| Zero throttling | `nvidia-smi -q -d PERFORMANCE` = no throttling |

---

## Inference Stack Deployment

### Ollama (Recommended for RTX 3090)
```bash
# /etc/systemd/system/ollama.service
[Unit]
Description=Ollama (NVIDIA RTX 3090 optimized)
After=network-online.target

[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_NVIDIA=1"
ExecStart=/usr/local/bin/ollama serve
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Verify GPU detection
OLLAMA_NVIDIA=1 ollama run phi3:mini
```

### vLLM (High Throughput)
```bash
pip install vllm

# Multi-GPU tensor parallel
python -m vllm.entrypoints.openai.api_server \
  --model meta-llama/Llama-3-70B-Instruct \
  --tensor-parallel-size 2 \
  --gpu-memory-utilization 0.9
```

---

## Monitoring Integration (Prometheus)

### Node Exporter + GPU Collector
```yaml
# /etc/prometheus/dl380-gpu.rules.yml
groups:
- name: dl380-gpu
  rules:
  - alert: DL380GPUOverTemp
    expr: nvidia_gpu_temperature_celsius > 78
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: "DL380 GPU overtemp on {{ $labels.instance }}"
  - alert: DL380GPUPowerThrottle
    expr: nvidia_gpu_power_watts > 205
    for: 2m
    labels:
      severity: warning
    annotations:
      summary: "DL380 GPU power cap exceeded on {{ $labels.instance }}"
  - alert: DL380PSUHeadroomLow
    expr: (ipmi_psu_power_watts / 750) > 0.9
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "DL380 PSU headroom < 10% on {{ $labels.instance }}"
```

---

## Budget Procurement (References)

See `references/budget-gpu-procurement.md` for current market pricing and vendor links.

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| GPU not detected in `lspci` | Riser not seated / BIOS PCIe disabled | Reseat, verify BIOS slot enabled |
| `nvidia-smi` fails | Driver mismatch / secure boot | Disable secure boot, reinstall driver |
| PCIe link = Gen1 x1 | Riser wiring / GPU not fully seated | Reseat GPU, verify riser Gen3 x8 |
| PSU overload shutdown | CPU turbo not disabled / GPU cap failed | Verify BIOS 95W lock, re-run power cap service |
| Inference OOM | Model too large for 48GB VRAM | Use 4-bit quant, offload to CPU |
| `nvidia-smi` shows 0W | Driver not loaded | `modprobe nvidia`, check `dmesg | grep -i nvidia` |

---

## Rollback Plan

If validation fails:
1. Remove GPUs → revert BIOS to defaults (turbo enabled for original workloads)
2. Document failure in `public.node_services` status = `failed`
3. Fallback: CPU-only inference on K11 nodes

---

## Sign-Off

- [ ] Physical install complete
- [ ] BIOS configured (95W CPU, turbo off, fans max)
- [ ] Power cap service active (200W/GPU)
- [ ] 2-hour burn-in passed all thresholds
- [ ] Ollama/vLLM serving models on both GPUs
- [ ] Prometheus alerts configured
- [ ] `public.node_services` updated to `running`

**Deployment complete when all checkboxes ticked for both DL380 nodes.**