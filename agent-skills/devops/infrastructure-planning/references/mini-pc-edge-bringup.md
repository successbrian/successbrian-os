# Mini PC / Edge Device Bring-Up Workflow

**Established Aug 22, 2026** — Adapted from hardware-documentation-workflow.md for devices without OOB management (iLO/iDRAC/IPMI). Applies to: Aoostar GEM12, GMKtec K11/K12, Minisforum, Beelink, EVO-X1/X2, FIREBAT, and similar mini PCs used as edge inference nodes.

## Key Differences from Rack Server Workflow

| Rack Server | Mini PC / Edge Device |
|-------------|----------------------|
| iLO/iDRAC/IPMI for OOB | **No OOB** — direct monitor/keyboard required |
| RAID controller + drive caddies | **Single M.2 NVMe slot** (usually empty) |
| Redundant PSUs | **Single DC brick** (120-200W) |
| ECC DDR4/DDR5 RDIMM | **Soldered LPDDR5X or socketed DDR5 SODIMM** |
| 2U/1U rackmount | **130×130×60mm** (VESA mountable) |
| 100-200W idle | **10-15W idle, 55-70W load** |
| Hardware inventory via iLO | **Manual `lscpu`/`lspci`/`dmidecode`** |

---

## Two-Document Pattern (Same Principle)

| Document | Purpose | Example |
|----------|---------|---------|
| `HARDWARE_INBOUND_<MODEL>_<DATE>.md` | Specs log — what arrived, price, confirmed specs | `AOOSTAR_MACO_HARDWARE_INBOUND_2026-08-22.md` |
| `<MODEL>_BRINGUP_CHECKLIST.md` | Step-by-step bring-up — inventory, BIOS, OS, benchmarks | `AOOSTAR_MACO_BRINGUP_CHECKLIST.md` |

---

## Mini PC Inbound Log Template

```markdown
# HARDWARE INBOUND: <Model> — <Date>
**Status:** In Transit / Delivered / Deployed
**Workspace:** Hardware Fleet (ID 9)
**Related Bring-Up:** <doc-id-of-checklist>

## Purchase Details
- **Source:** AliExpress / Amazon / Direct / Newegg
- **Price:** $XXX barebone / $XXX pre-built
- **Order Date:** YYYY-MM-DD
- **Tracking:** <number>
- **Seller:** <name> (feedback: X%, Y items sold)

## Confirmed Specs
| Spec | Value |
|------|-------|
| Form Factor | Mini PC (dimensions, weight) |
| CPU | Model (cores/threads, base/turbo GHz, arch) |
| iGPU | Model (CUs, arch, VRAM, max UMA) |
| RAM | GB, LPDDR5X/DDR5, soldered/socketed, speed |
| Storage | M.2 slots (NVMe/SATA, empty/populated) |
| Network | Onboard: 2.5GbE × N; USB4 × N; WiFi |
| PCIe Expansion | OCuLink / USB4 / M.2-to-PCIe adapter |
| Video | HDMI / DP / USB4 DP-alt |
| USB | USB4 / USB3.2 / USB2.0 counts |
| Power | DC brick wattage, voltage, TDP modes |
| BIOS VRAM | UMA Frame Buffer options |

## Inventory Compatibility Notes
- OCuLink → eGPU dock compatibility (GPD G1, EXP GDC, etc.)
- USB4 → NVMe enclosures, 10GbE adapters, eGPU docks
- RAM upgradability: soldered (fixed) vs SODIMM (upgradeable)
- TDP switching: BIOS vs physical switch
- VESA mount / desk footprint

## Phase 1 Role
- Primary workload: LLM inference (penny cluster) / scraping / edge compute
- Models: qwen2.5:7b, glm4:9b, gemma4:12b, llama3.3:70b-q4
- API exposure: Ollama 0.0.0.0:11434 + Tailscale mesh
- A2A registration: inference_worker role

## Phase 2+ Repurpose Plan
- eGPU via OCuLink: RTX 4070/4080 for GPU inference
- USB4 storage: 4-8TB NVMe for model cache
- CPU-only workloads if iGPU saturated
- Scraper/worker node if replaced by Strix Halo
```

---

## Mini PC Bring-Up Checklist Template

```markdown
# <MODEL> BRING-UP CHECKLIST
**Run when hardware arrives — no OOB, direct setup required**

---

## 1. Physical Inventory (Per Unit)
- [ ] Chassis count matches order
- [ ] CPU model verified via BIOS (not box sticker)
- [ ] RAM: confirmed capacity/type/speed (soldered vs SODIMM)
- [ ] NVMe slot: count, keying (M-key 2280), empty/populated
- [ ] PSU: DC brick wattage, barrel/plug type, cable length
- [ ] OCuLink port: physical SFF-8612 present (not just spec sheet)
- [ ] Network: 2.5GbE × 2 (Intel I226-V typical), USB4 × 2
- [ ] Video: HDMI 2.1 + DP 1.4 (or USB4 DP-alt)
- [ ] TDP switch: 3-position (Silent/Balance/Performance) — BIOS or physical
- [ ] Condition: New barebone / pre-built / as described

---

## 2. Hardware Validation (Ubuntu 24.04 Live USB)
- [ ] Boot Ubuntu Live on each unit
- [ ] `lscpu` — verify cores/threads, AVX2, AVX-512, arch
- [ ] `lspci -tv` — map PCIe topology:
  - [ ] OCuLink → PCIe 4.0 x4
  - [ ] NVMe slot → PCIe 4.0 x4
  - [ ] 2.5GbE NICs → PCIe 3.0 x1 each
  - [ ] USB4 controllers → PCIe 4.0 x4 each
- [ ] `dmidecode -t memory` — confirm capacity, speed, type
- [ ] `ip link` — verify both 2.5GbE interfaces (enpXsY, enpZsW)
- [ ] `lsusb -t` — verify USB4 controllers (10Gbps+)
- [ ] `dmesg | grep -i amdgpu` — GPU driver loaded

---

## 3. BIOS Configuration (CRITICAL — No OOB to Fix Later)
- [ ] Enter BIOS (F2/Del on boot)
- [ ] **UMA Frame Buffer:** Set to MAX (16GB/32GB for 780M, 64GB for 890M, 96GB for 8060S)
- [ ] **TDP Mode:** Performance (65-70W) for inference; Balance for 24/7
- [ ] **PCIe Gen:** Auto/Gen 4 for OCuLink + NVMe
- [ ] **Above 4G Decoding:** Enabled
- [ ] **Re-size BAR (SAM):** Enabled
- [ ] **Wake on LAN:** Enabled
- [ ] **Power On After Power Loss:** Always On
- [ ] **Secure Boot:** Disabled (for Linux kernel modules)
- [ ] Save & Exit

---

## 4. OS Install (Ubuntu 24.04 LTS Server)
- [ ] Hostname: `<model>-<NN>` (e.g., `aoostar-maco-1`, `k11-bravo`)
- [ ] User: `successbrian` (sudo, SSH key from control node)
- [ ] SSH server ✅
- [ ] LVM on NVMe (single drive, no RAID)
- [ ] Post-install: `apt update && apt full-upgrade -y`
- [ ] Install base packages:
  ```bash
  apt install -y curl wget git htop iotop iftop nethogs \
    docker.io docker-compose-plugin \
    linux-tools-common linux-tools-$(uname -r) \
    numactl hwloc smartmontools lm-sensors \
    build-essential cmake pkg-config \
    python3 python3-pip python3-venv \
    jq tree fzf ripgrep fd-find bat
  ```

---

## 5. LLM Inference Stack (Ollama Primary)
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh
systemctl enable --now ollama

# Configure for AMD iGPU (780M/890M/8060S)
mkdir -p /etc/ollama
cat > /etc/ollama/ollama.env <<'EOF'
OLLAMA_HOST=0.0.0.0:11434
OLLAMA_NUM_PARALLEL=2
OLLAMA_MAX_LOADED_MODELS=2
OLLAMA_FLASH_ATTENTION=1
OLLAMA_KV_CACHE_TYPE=f16
HSA_OVERRIDE_GFX_VERSION=10.3.0
ROCM_USE_HIPBLASLT=1
EOF

# systemd override for ROCm
mkdir -p /etc/systemd/system/ollama.service.d/
cat > /etc/systemd/system/ollama.service.d/override.conf <<'EOF'
[Service]
EnvironmentFile=/etc/ollama/ollama.env
ExecStartPre=/bin/bash -c 'modprobe amdgpu || true'
EOF

systemctl daemon-reload
systemctl restart ollama
```

### Pull Models (780M-optimized)
```bash
ollama pull qwen2.5:7b          # penny (primary)
ollama pull glm4:9b             # fast reasoning
ollama pull gemma4:12b          # quality fallback
ollama pull llama3.3:70b-instruct-q4_k_m  # large context
ollama pull nomic-embed-text    # embeddings
```

---

## 6. Tailscale Mesh (Required for A2A)
```bash
curl -fsSL https://tailscale.com/install.sh | sh
tailscale up --accept-dns=false \
  --advertise-tags="tag:edge-inference,tag:780m" \
  --hostname="<model>-<NN>"
```

---

## 7. Hermes Gateway (A2A Registration)
```bash
# Profile config at ~/.hermes/profiles/<model>-<NN>/config.yaml
# fallback_model chain: ollama → openrouter → deepseek
# Run as systemd service:
cat > /etc/systemd/system/hermes-gateway-<model>-<NN>.service <<EOF
[Unit]
Description=Hermes Gateway - <Model> Node <NN>
After=network-online.target ollama.service
Wants=network-online.target ollama.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian
Environment=HERMES_HOME=/home/successbrian/.hermes
Environment=HERMES_PROFILE=<model>-<NN>
ExecStart=/home/successbrian/.local/bin/hermes gateway run
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now hermes-gateway-<model>-<NN>
```

---

## 8. Post-Reboot Verification
```bash
# Models loaded
ollama list

# Inference test (target: 13-16 t/s for penny on 780M)
time ollama run qwen2.5:7b "Write a 50-word story" --verbose

# GPU detection
lspci -k | grep -A5 -i vga
rocm-smi  # if ROCm installed

# Tailscale mesh
tailscale status
tailscale ping <peer-hostname>  # <5ms LAN, <50ms WAN

# Ollama API
curl http://localhost:11434/api/tags
curl -X POST http://localhost:11434/api/chat \
  -d '{"model":"qwen2.5:7b","messages":[{"role":"user","content":"hi"}],"stream":false}'

# A2A registration
curl http://100.118.196.66:18087/ | jq .result.agents
```

---

## 9. Baseline Benchmarks (Record in Inbound Log)
```bash
# CPU
sysbench cpu --cpu-max-prime=20000 --threads=$(nproc) run

# Memory bandwidth
mbw -n 100 256

# Disk I/O (NVMe)
fio --name=randread --ioengine=libaio --iodepth=32 --rw=randread \
  --bs=4k --direct=1 --size=4G --numjobs=4 --runtime=60 --group_reporting

# Network (iperf3 between pair)
iperf3 -s                    # on node 1
iperf3 -c node1 -t 30 -P 4   # on node 2 (target 2.2 Gbps on 2.5GbE)

# Inference tokens/sec
for m in qwen2.5:7b glm4:9b gemma4:12b; do
  time ollama run $m "Write a 200 word story" 2>&1 | tail -3
done
```

---

## 10. Monitoring Setup
```bash
# Prometheus node-exporter
docker run -d --name node-exporter --net host --pid host \
  -v /:/host:ro,rslave prom/node-exporter --path.rootfs=/host

# Grafana: import dashboards 1860 (node), 11074 (llama.cpp)
```

---

## 11. Document Results
Update inbound log with:
- [ ] Benchmark numbers (sysbench, mbw, fio, iperf3)
- [ ] Inference tokens/sec per model
- [ ] Power draw (idle / load via wall meter or PDU)
- [ ] Thermals (idle / load via `sensors`)
- [ ] Any hardware issues
- [ ] Status: `Deployed - inference active`
```

---

## Aoostar MACO (GEM12) Specifics — Aug 2026 Reference

| Parameter | Value |
|-----------|-------|
| **Models in series** | GEM12 / GEM12+ / GEM12 Pro |
| **CPU options** | 8845HS (NPU) / 7840HS / 8745HS (no NPU) |
| **iGPU** | Radeon 780M (12 CUs, RDNA 3, 2700 MHz) |
| **RAM** | 24GB LPDDR5X-6400 **soldered** (non-upgradable) |
| **Max UMA VRAM** | 16-32GB (780M 128-bit bus cap) |
| **Storage** | 1× M.2 2280 NVMe (empty) |
| **Network** | 2× 2.5GbE (Intel I226-V) + 2× USB4 40Gbps |
| **OCuLink** | 1× SFF-8612 PCIe 4.0 x4 |
| **Video** | HDMI 2.1 + DP 1.4 |
| **USB** | 2× USB 3.2 Gen 2, 2× USB 2.0 |
| **Power** | 120W DC brick (19V/6.32A) |
| **TDP modes** | Silent 45-54W / Balance 54-65W / Perf 65-70W |
| **BIOS VRAM** | 2GB → 32GB UMA buffer |
| **Penny capacity** | 1-2 instances (16GB VRAM + 16-32GB UMA) |
| **Target tokens/sec** | penny: 13-16, glm4:9b: 15-20, gemma4:12b: 10-14 |

---

## Automation: Bring-Up Script

See `/home/agents/workspace/aoostar_maco_bringup.sh` for a complete automated script:
```bash
sudo bash aoostar_maco_bringup.sh <1|2>
```

Handles: hostname, packages, Ollama + models, AMD GPU config, Tailscale, Hermes gateway service, verification.