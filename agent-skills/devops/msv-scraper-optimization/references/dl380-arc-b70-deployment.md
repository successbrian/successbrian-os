# DL380 Intel Arc Pro B70 Deployment Reference

**Session:** Aug 23, 2026 — Altair ecosystem planning session
**Context:** 2× Intel Arc Pro B70 (32GB each) per DL380 Gen8, throttled to 150W-170W per card, single 750W PSU

---

## Hardware Specs (from `public.owned_hardware`)

| Node | GPU | VRAM | TDP (throttled) | Workload |
|------|-----|------|-----------------|----------|
| DL380-Gen8-1 | 2× Intel Arc Pro B70 32GB | 64GB | 340W total (150-170W each) | PostgreSQL primary + scrapers + GPU inference |
| DL380-Gen8-2 | 2× Intel Arc Pro B70 32GB | 64GB | 340W total (150-170W each) | PostgreSQL replica + scrapers + GPU inference |

---

## Power Budget Analysis (Single 750W PSU)

| Component | Power (W) |
|-----------|-----------|
| 2× E5-2670 v2 (full load) | 230W |
| 128GB DDR3 RAM | ~30W |
| 2× 1TB HDD + P420 | ~25W |
| Base system (fans, board) | ~50W |
| **Base total** | **~335W** |
| 2× Arc Pro B70 @ 160W each | 320W |
| **Peak total** | **~655W** |
| **Headroom** | **~95W (13%)** |

**Risk:** Zero PSU redundancy. 13% headroom leaves no margin for fan failures, CPU turbo spikes, or PSU aging.

---

## Deployment Checklist

### 1. Physical Installation
- [ ] Verify DL380 Gen8 has secondary/tertiary PCIe riser cages installed
- [ ] Confirm 2U vertical clearance for dual-slot blower cards
- [ ] Install card support brackets to prevent sag in rack
- [ ] Route custom PDB breakout cables from HPE backplane to 12VHPWR/8-pin adapters

### 2. BIOS Configuration
- [ ] Set fan profile to "Maximum Performance" or custom aggressive curve
- [ ] Disable CPU Turbo Boost (pin at base clock 2.5 GHz) — guarantees power headroom
- [ ] Enable "PCIe Power Management" → Disabled (prevents link down during load)
- [ ] Verify PCIe slot bifurcation: x16/x8/x8 as needed

### 3. Linux Driver Stack
```bash
# Intel GPU drivers (Ubuntu 22.04/Debian 12)
sudo apt update && sudo apt install -y \
  intel-gpu-tools \
  intel-opencl-icd \
  intel-level-zero-gpu \
  level-zero \
  clinfo

# Verify detection
lspci -nn | grep -i display
clinfo | grep -i "device\|intel"
intel_gpu_top
```

### 4. Power Capping (MANDATORY)
```bash
# Per-card power limit (150-170W target)
# Using intel-gpu-tools
intel_gpu_frequency -s 1500000000  # 1.5 GHz max freq (adjust per card)

# Or via sysfs (persistent)
echo 160000000 > /sys/class/drm/card0/device/hwmon/hwmon*/power1_cap
echo 160000000 > /sys/class/drm/card1/device/hwmon/hwmon*/power1_cap

# Verify
cat /sys/class/drm/card*/device/hwmon/hwmon*/power1_cap
```

### 5. Monitoring Setup
```bash
# Continuous monitoring script
cat > /usr/local/bin/monitor-arc-gpus.sh << 'EOF'
#!/bin/bash
while true; do
  date
  intel_gpu_top -J -o - | jq '.engines[] | {name: .name, busy: .busy, freq: .frequency}'
  sensors | grep -E '(edge|junction|mem|fan)'
  echo "---"
  sleep 30
done
EOF
chmod +x /usr/local/bin/monitor-arc-gpus.sh

# systemd service for persistent monitoring
cat > /etc/systemd/system/arc-gpu-monitor.service << 'EOF'
[Unit]
Description=Intel Arc GPU Monitor
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/monitor-arc-gpus.sh
Restart=always
RestartSec=10
StandardOutput=journal

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload && systemctl enable --now arc-gpu-monitor
```

### 6. LLM Inference Stack (Optimized for Arc)
```bash
# IPEX-LLM + llama.cpp (best Arc optimization)
pip install ipex-llm[all] --extra-index-url https://pytorch-extension.intel.com/release-whl/stable/xpu/us/

# Or vLLM with Intel backend
pip install vllm --extra-index-url https://pytorch-extension.intel.com/release-whl/stable/xpu/us/

# Test inference
python -c "
from ipex_llm import optimize_model
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained('meta-llama/Llama-2-13b-chat-hf', load_in_4bit=True)
model = optimize_model(model, device='xpu')
print('Arc GPU inference working')
"
```

---

## Thermal Limits (Arc Pro B70)

| Sensor | Warning | Critical | Action |
|--------|---------|----------|--------|
| GPU Core | 85°C | 95°C | Increase fan curve |
| VRAM Junction | 95°C | 105°C | **Immediate throttle** |
| Hotspot | 90°C | 100°C | Increase fan curve |

**GDDR6 on Arc runs hotter than HBM2** — VRAM junction temp is the limiting factor.

---

## Fallback Plan (If Arc Fails)

| Option | VRAM | Power | Notes |
|--------|------|-------|-------|
| 2× RTX 3090 24GB (throttled 200W) | 48GB | 400W | Mature CUDA stack, drop-in |
| 2× RTX A5000 24GB | 48GB | 460W | Pro drivers, reliable |
| 1× RTX 3090 24GB + 1× A5000 | 48GB | 430W | Mixed VRAM, works |

---

## Integration with Ecosystem

| Service | Node | Purpose |
|---------|------|---------|
| GPU Inference (Ollama/vLLM) | DL380-1/2 | Local LLM inference for agents |
| Embeddings/Rerankers | DL380-1/2 | Vector embeddings for AnythingLLM/Qdrant |
| Verified MSV Scrapers | DL380-1/2 | Concurrent processing (CPU-bound, not GPU) |

**Chromium scrapers remain CPU-bound** — do not use GPU.

---

## Skill References

- `ecosystem-node-registry` — Node inventory and workload assignment
- `a2a-redesign-v2` — Architecture with DL380 GPU nodes
- `msv-scraper-optimization` — Scraper fleet on DL380s
- `echo-node-services` — Phase 0 deployment includes Arc B70 setup