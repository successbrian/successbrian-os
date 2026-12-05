---
name: dl380-arc-b70-deployment
description: Deploy dual Arc B70 in DL380 — BIOS, power caps, validation.
category: devops
tags: [dl380, intel-arc, b70, gpu, inference, deployment]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DL380 Gen8 — Dual Intel Arc Pro B70 32GB Deployment

**Trigger:** Use when installing dual Intel Arc Pro B70 GPUs in HP ProLiant DL380 Gen8 for local LLM inference.

**Authority:** Altair (VP Infrastructure) — GPU deployment on shared data nodes.

---

**Hardware Specification**

**Per DL380 (2 nodes):**
- 2× Intel Arc Pro B70 32GB GDDR6 (Battlemage BMG-G31)
- Throttled: **150W-170W each** (320W-340W total GPU)
- VRAM: **64GB aggregate per node**
- CPU: 2× E5-2670 v2 **locked at 95W** (no turbo, base 2.5GHz)
- PSU: Single 750W hot-plug (validated at ~615W peak = 18% headroom)
- PCIe: Gen8 riser cages (PCIe 3.0 x16 physical, x8 electrical)

**PRIMARY 70B Q6 INFERENCE FLEET — ALL MODELS RUN AT Q6 ONLY:**
- Nemotron-3-Ultra 70B Q6
- Llama-3.1 70B Instruct Q6
- Qwen-2.5 72B Instruct Q6
- DeepSeek-Coder-V2 70B Q6
- Command-R 70B Q6

**No Q5/Q4/Q3 needed elsewhere.**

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

### Intel GPU Tools
```bash
# Install
apt update && apt install -y intel-gpu-tools clinfo

# Verify detection
clinfo | grep -i arc
intel_gpu_top -l
```

### Persistent Power Cap (systemd)
```bash
# /etc/systemd/system/arc-power-cap.service
[Unit]
Description=Intel Arc Pro B70 Power Cap
After=multi-user.target

[Service]
Type=oneshot
ExecStart=/bin/bash -c '
  for card in /sys/class/drm/card*/device/hwmon/hwmon*/power1_cap; do
    echo 160000 > "$card"  # 160W in microwatts
  done
'
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now arc-power-cap.service
```

### Verify Cap Applied
```bash
for card in /sys/class/drm/card*/device/hwmon/hwmon*/power1_cap; do
  echo "Card $(dirname "$card" | grep -o 'card[0-9]') : $(cat "$card") uW"
done
# Should show 160000 for both cards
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
# GPU temps
intel_gpu_top -J -l 1 | jq '.engines[] | select(.name=="Compute") | {busy: .busy, freq: .freq}'

# VRAM junction (critical)
cat /sys/class/drm/card0/device/hwmon/hwmon*/temp*_input
cat /sys/class/drm/card1/device/hwmon/hwmon*/temp*_input

# System sensors
sensors | grep -E '(CPU|GPU|VRAM|PCIe)'
```

---

## Validation Protocol (2-Hour Burn-In)

### Prerequisites
```bash
# Install inference stack
pip install ipex-llm llama-cpp-python[server] huggingface_hub

# Test model (7B @ 4-bit = ~4GB VRAM)
huggingface-cli download microsoft/Phi-3-mini-4k-instruct-gguf Phi-3-mini-4k-instruct-q4.gguf
```

### Burn-In Script (`/usr/local/bin/arc-burnin.sh`)
```bash
#!/bin/bash
set -euo pipefail

LOG="/var/log/arc-burnin-$(date +%Y%m%d-%H%M%S).log"
MODEL="/root/models/Phi-3-mini-4k-instruct-q4.gguf"
DURATION=7200  # 2 hours

echo "=== ARC B70 Burn-In Started $(date) ===" | tee -a "$LOG"
echo "Model: $MODEL" | tee -a "$LOG"
echo "Duration: ${DURATION}s" | tee -a "$LOG"

# Baseline
ipmitool dcmi power reading | tee -a "$LOG"
sensors | tee -a "$LOG"
intel_gpu_top -J -l 1 | tee -a "$LOG"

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
    intel_gpu_top -J -l 1 >> "$LOG"
  fi
done

echo "=== BURN-IN COMPLETE $(date) ===" | tee -a "$LOG"
```

```bash
chmod +x /usr/local/bin/arc-burnin.sh
nohup /usr/local/bin/arc-burnin.sh > /var/log/arc-burnin.log 2>&1 &
```

### Pass Criteria
| Metric | Threshold |
|--------|-----------|
| PSU draw | < 680W sustained |
| CPU package power | < 100W per socket |
| GPU power | ≤ 165W per card |
| VRAM junction temp | < 85°C |
| GPU core temp | < 80°C |
| System fan RPM | < 90% max |
| Zero throttling events | `throttling=0` in `intel_gpu_top` |
| Zero errors in `dmesg` | No GPU reset/hang |

---

## Inference Stack Deployment

### Ollama (Recommended for Arc)
```bash
# /etc/systemd/system/ollama.service
[Unit]
Description=Ollama (Intel Arc optimized)
After=network-online.target

[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
Environment="OLLAMA_INTEL_GPU=1"
Environment="SYCL_CACHE_PERSISTENT=1"
ExecStart=/usr/local/bin/ollama serve
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Install Intel-optimized Ollama
curl -fsSL https://ollama.com/install.sh | sh
# Verify Arc detection
OLLAMA_INTEL_GPU=1 ollama run phi3:mini
```

### vLLM (High Throughput)
```bash
pip install vllm --extra-index-url https://download.pytorch.org/whl/rocm6.0
# Intel backend: VLLM_USE_IPEX=1
```

---

## Monitoring Integration (Prometheus)

### Node Exporter + GPU Collector
```yaml
# /etc/prometheus/arc-gpu.rules.yml
groups:
- name: arc-gpu
  rules:
  - alert: ArcGPUOverTemp
    expr: arc_gpu_vram_temp_celsius > 85
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: "Arc B70 VRAM overtemp on {{ $labels.instance }}"
  - alert: ArcGPUPowerThrottle
    expr: arc_gpu_power_microwatts > 170000000
    for: 2m
    labels:
      severity: warning
    annotations:
      summary: "Arc B70 power cap exceeded on {{ $labels.instance }}"
  - alert: DL380PSUHeadroomLow
    expr: (ipmi_psu_power_watts / 750) > 0.9
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "DL380 PSU headroom < 10% on {{ $labels.instance }}"
```

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| GPU not detected | Riser not seated / BIOS PCIe disabled | Reseat, verify BIOS slot enabled |
| `intel_gpu_top` shows 0W | Driver not loaded | `modprobe i915`, check `dmesg | grep -i i915` |
| VRAM temp > 90°C | Fan curve too low / airflow blocked | Increase IPMI fan %, verify bracket |
| PSU overload shutdown | CPU turbo not disabled / GPU cap failed | Verify BIOS 95W lock, re-run power cap service |
| Inference OOM | Model too large for 64GB VRAM | Use 4-bit quant, offload to CPU |
| `clinfo` shows no devices | OpenCL ICD missing | `apt install intel-opencl-icd intel-level-zero-gpu` |

---

## Rollback Plan

If validation fails:
1. Remove GPUs → revert BIOS to defaults
2. Re-enable CPU turbo for original workloads
3. Document failure in `public.node_services` status = `failed`
4. Fallback: RTX 3090 24GB @ 200W (proven CUDA stack)

---

## Sign-Off

- [ ] Physical install complete
- [ ] BIOS configured (95W CPU, turbo off, fans max)
- [ ] Power cap service active (160W/GPU)
- [ ] 2-hour burn-in passed all thresholds
- [ ] Ollama/vLLM serving models on both GPUs
- [ ] Prometheus alerts configured
- [ ] `public.node_services` updated to `running`

**Deployment complete when all checkboxes ticked.**