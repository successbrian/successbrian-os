---
name: oculink-egpu-deployment
description: Deploy OCuLink eGPU on K11/Aoostar — cable, adapter, GPU.
category: devops
tags: [oculink, egpu, k11, aoostar, gpu, inference, deployment]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# OCuLink eGPU Deployment — K11 Alpha/Bravo (Aoostar MACO nodes superseded by integrated iGPU)

**Trigger:** Use when adding GPU compute to OCuLink-capable nodes (GMKtec K11, Aoostar MACO) via eGPU adapter.

**Authority:** Altair (VP Infrastructure) — GPU deployment on AI inference nodes.

---

## Hardware Inventory

| Node | Platform | OCuLink Port | Cable Status | eGPU Adapter | GPU | Priority |
|------|----------|--------------|--------------|--------------|-----|----------|
| K11-Alpha | GMKtec K11 (Ryzen 9 7950X) | 1× OCuLink (SFF-8612) | NEED 1 | NEED 1 | NEED 1 | HIGH |
| K11-Bravo | GMKtec K11 (Ryzen 9 7950X) | 1× OCuLink (SFF-8612) | HAVE 1 (shared) | NEED 1 | NEED 1 | HIGH |
| Aoostar24-680M-A | Aoostar MACO (Ryzen 7 6850H) | 1× OCuLink (reserved) | — | Radeon 680M (16GB UMA) | SUPERSEDED (integrated iGPU) |\n| Aoostar24-680M-B | Aoostar MACO (Ryzen 7 6850H) | 1× OCuLink (reserved) | — | Radeon 680M (16GB UMA) | SUPERSEDED (integrated iGPU) |

**Total Required:** 2 OCuLink cables, 2 eGPU adapters, 2 GPUs (K11 Alpha + Bravo only; Aoostar MACO nodes use integrated iGPU)

---

## OCuLink Cable Specification

**Standard:** SFF-8612 (Mini SAS HD 4i) → PCIe x8 electrical
- **Length:** 0.5m - 1m (short for signal integrity)
- **Rating:** PCIe 4.0 x8 (16 GT/s) or 3.0 x8 (8 GT/s)
- **Pinout:** Standard SFF-8612 to SFF-8612 (host to adapter)

**Verify Compatibility:**
- K11: Standard SFF-8612 port (confirmed)
- Aoostar MACO: Verify port is SFF-8612 (some use proprietary pinout)

---

## eGPU Adapter Options

| Adapter | PCIe Slots | Power Input | Max GPU TDP | Notes |
|---------|------------|-------------|-------------|-------|
| ADT-Link R43SG | 1× x16 | 12V DC (barrel) | 300W | Compact, good for K11 |
| ADT-Link R43SG-TB3 | 1× x16 | 12V DC | 300W | Thunderbolt 3 + OCuLink |
| GPD G1 | 1× x16 | 240W GaN PSU | 240W | Integrated PSU, clean |
| EXP GDC Beast v8.5 | 1× x16 | ATX PSU | 300W | Cheap, needs external PSU |

**Recommendation:** ADT-Link R43SG + 12V 300W PSU for K11; GPD G1 for Aoostar.

---

## GPU Selection (Per Node)

| Node | Recommended GPU | VRAM | TDP (Throttled) | Use Case |
|------|-----------------|------|-----------------|----------|
| K11-Alpha | RTX 3090 24GB / 4090 24GB | 24GB | 200W | LLM inference (70B@4-bit) |
| K11-Bravo | RTX 3090 24GB / 4090 24GB | 24GB | 200W | LLM inference (70B@4-bit) |
| Charlie1 | RTX 4080 16GB / 3080 10GB | 16GB | 180W | LLM inference (30B@4-bit) |
| Charlie2 | RTX 4080 16GB / 3080 10GB | 16GB | 180W | LLM inference (30B@4-bit) |

**Alternative:** RTX A5000 24GB (pro driver, 150W stock) — no throttling needed.

---

## Deployment Checklist (Per Node)

### 1. Physical Install
- [ ] Connect OCuLink cable: Node port → eGPU adapter
- [ ] Seat GPU in adapter x16 slot
- [ ] Connect GPU power (adapter PSU or external ATX)
- [ ] Secure GPU with bracket (prevent sag)
- [ ] Verify detection in BIOS (`lspci | grep -i nvidia`)

### 2. BIOS Configuration
```
Advanced → PCIe Configuration
  → OCuLink Port: Enabled, Gen4 x8 (or Gen3 x8)
  → ASPM: Disabled
  → Above 4G Decoding: Enabled
  → Re-Size BAR Support: Enabled
```

### 3. Linux Driver & Runtime
```bash
# NVIDIA driver (Ubuntu/Debian)
apt update && apt install -y nvidia-driver-550 nvidia-container-toolkit

# Verify
nvidia-smi
lspci -vv | grep -A 20 "NVIDIA"
```

### 4. GPU Power Cap (if needed)
```bash
# Persistent cap via nvidia-smi
nvidia-smi -i 0 -pl 200  # 200W cap
nvidia-smi -i 1 -pl 200

# Make persistent
cat > /etc/systemd/system/nvidia-power-cap.service << 'EOF'
[Unit]
Description=NVIDIA GPU Power Cap
After=multi-user.target

[Service]
Type=oneshot
ExecStart=/usr/bin/nvidia-smi -pl 200
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF
systemctl enable --now nvidia-power-cap.service
```

### 5. Inference Stack (Ollama/vLLM)
```bash
# Ollama
curl -fsSL https://ollama.com/install.sh | sh
OLLAMA_HOST=0.0.0.0:11434 ollama serve

# Test
ollama run llama3:70b-instruct-q4
```

```bash
# vLLM (high throughput)
pip install vllm
VLLM_USE_IPEX=1 python -m vllm.entrypoints.openai.api_server --model meta-llama/Llama-3-70B-Instruct --tensor-parallel-size 2
```

### 6. Monitoring (Prometheus)
```yaml
# Node exporter GPU metrics
- job_name: 'nvidia-gpu'
  static_configs:
  - targets: ['k11-alpha:9835', 'k11-bravo:9835', 'charlie1:9835', 'charlie2:9835']
```

---

## Validation Protocol (Per Node)

### Burn-In Test (1 Hour)
```bash
#!/bin/bash
# /usr/local/bin/egpu-burnin.sh
LOG="/var/log/egpu-burnin-$(hostname)-$(date +%Y%m%d).log"
MODEL="llama3:70b-instruct-q4"

echo "=== eGPU Burn-In $(hostname) $(date) ===" | tee "$LOG"
nvidia-smi | tee -a "$LOG"

# Run sustained inference
for i in {1..20}; do
  echo "--- Run $i $(date) ---" >> "$LOG"
  ollama run "$MODEL" "Benchmark: generate 512 tokens" >> "$LOG" 2>&1
  nvidia-smi --query-gpu=power.draw,temperature.gpu,memory.used --format=csv >> "$LOG"
  sleep 180
done

echo "=== COMPLETE $(date) ===" | tee -a "$LOG"
```

### Pass Criteria
| Metric | Threshold |
|--------|-----------|
| GPU power draw | ≤ capped value (200W/180W) |
| GPU temp | < 78°C |
| PCIe link speed | Gen3 x8 or Gen4 x8 (8/16 GT/s) |
| Zero XID errors | `dmesg | grep -i xid` = empty |
| Inference throughput | > 20 tok/s (70B@4-bit) |

---

## OCuLink Cable Procurement List

| Qty | Spec | Vendor | Est. Cost |
|-----|------|--------|-----------|
| 2 | SFF-8612 to SFF-8612, 0.5m, PCIe 4.0 x8 | Amazon / Monoprice / FS.com | $25-40 each |
| 2 | SFF-8612 to SFF-8612, 1m, PCIe 4.0 x8 | Amazon / Monoprice / FS.com | $35-50 each |

**Immediate Action:** Order 2× 0.5m cables for K11-Alpha + K11-Bravo (shared cable rotates).

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| GPU not detected in `lspci` | OCuLink not seated / BIOS disabled | Reseat cable, verify BIOS PCIe enabled |
| `nvidia-smi` fails | Driver mismatch / secure boot | Disable secure boot, reinstall driver |
| PCIe link = Gen1 x1 | Cable quality / pinout mismatch | Replace cable, verify SFF-8612 pinout |
| Random disconnects | Power instability | Use powered adapter, check PSU |
| Aoostar not detecting | Proprietary OCuLink pinout | Verify Aoostar pinout vs standard SFF-8612 |

---

## Sign-Off (Per Node)

- [ ] OCuLink cable connected & secured
- [ ] eGPU adapter powered & GPU seated
- [ ] BIOS: OCuLink enabled, Gen3/4 x8, ASPM off, ReBAR on
- [ ] NVIDIA driver loaded, `nvidia-smi` shows GPU
- [ ] Power cap applied (200W/180W)
- [ ] 1-hour burn-in passed all thresholds
- [ ] Ollama/vLLM serving models
- [ ] Prometheus metrics flowing
- [ ] `public.node_services` updated to `running`

**Deployment complete when all checkboxes ticked for all 4 nodes.**