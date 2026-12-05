# Hardware Documentation Workflow in AnythingLLM

**Established Jul 19, 2026** — Standardized two-document pattern for every hardware arrival in Chaska.

## Pattern: Two Documents Per Hardware Arrival

When hardware arrives (servers, GPUs, NICs, RAM kits, etc.), create **two linked documents** in the **Hardware Fleet** workspace (ID 9):

| Document | Purpose | Pinned | Example |
|----------|---------|--------|---------|
| **HARDWARE_INBOUND_<MODEL>_<DATE>-<UUID>.md** | Specs log — what arrived, from where, at what price, confirmed specs | No | Doc 195: DL380p G8 inbound |
| **<MODEL>_BRINGUP_CHECKLIST_<UUID>.md** | Step-by-step bring-up procedure — inventory, iLO, OS, benchmarks, inference stack test, NUMA tuning | Yes | Doc 196: DL380p G8 bring-up |

## Inbound Log Template

```markdown
# HARDWARE INBOUND: <Model> — <Date>
**Status:** In Transit / Delivered / Deployed
**Workspace:** Hardware Fleet (ID 9)
**Related Bring-Up:** <doc-id-of-checklist>

## Purchase Details
- **Source:** eBay / xByte / ServerMonkey / direct
- **Price:** $XXX (per unit) / $XXX total
- **Order Date:** YYYY-MM-DD
- **Tracking:** <number>
- **Seller:** <name> (feedback: X%, Y items sold)

## Confirmed Specs
| Spec | Value |
|------|-------|
| Form Factor | 2U / 1U / SFF / Mini PC |
| CPU | Model × count (cores/threads, base/turbo GHz) |
| RAM | GB, DDR3/DDR4/DDR5, ECC/non-ECC, speed |
| Storage Bays | Count × form factor (2.5"/3.5"/NVMe U.2/M.2) |
| RAID Controller | Model, RAID levels supported |
| Network | Onboard: X × GbE; Optional: FlexibleLOM / PCIe slots |
| PCIe Slots | Gen × width × count (map to physical slots) |
| PSU | Wattage × count, redundant? |
| Condition | New / Refurbished / Off-lease / Used |
| Warranty | Remaining / None / Extended available |

## Inventory Compatibility Notes
- Socket/RAM compatibility with existing fleet
- Spare parts fungibility
- Upgrade paths

## Phase 1 Role
- Primary workload: LLM inference / DB / Scrapers / Orchestration
- Expected duration before repurpose

## Phase 2+ Repurpose Plan
- Target role after primary workload migrates
- Required modifications (GPU, NIC, RAM)
```

## Bring-Up Checklist Template

```markdown
# <MODEL> BRING-UP CHECKLIST
**Run this when hardware arrives in Chaska**

---

## 1. Physical Inventory
- [ ] Chassis count matches order
- [ ] CPUs installed, correct model (verify via iLO/BIOS)
- [ ] RAM populated, correct capacity/speed/ECC
- [ ] Drive caddies for all bays
- [ ] PSUs redundant, correct wattage
- [ ] Rail kit (if included)
- [ ] iLO/iDRAC license status

## 2. OOB Management (do first, before OS)
- [ ] Connect dedicated management port
- [ ] DHCP lease → find IP
- [ ] Update firmware to latest (iLO 4 2.80+ / iDRAC 9)
- [ ] Set static IP or DHCP reservation
- [ ] Create admin user, strong password
- [ ] Enable SSL cert (self-signed OK for LAN)
- [ ] Test Virtual Media + Remote Console
- [ ] Power policy: "Always On" after power loss

## 3. Hardware Validation (via OOB Virtual Media → memtest86+/Ubuntu live)
- [ ] CPU: `lscpu` — verify sockets, cores, threads, AVX2/512
- [ ] RAM: `dmidecode -t memory` — verify capacity, speed, ECC
- [ ] memtest86+ — 1 full pass minimum, 4+ passes ideal
- [ ] Storage: RAID config via controller CLI (`hpssacli`, `storcli`)
- [ ] Network: `ip link` — verify all onboard NICs
- [ ] PCIe: `lspci -tv` — map slot topology for GPU/NIC placement

## 4. OS Install (Ubuntu 24.04 LTS Server)
- [ ] Hostname: `<model>-<NN>` (e.g., `dl380p-g8-01`)
- [ ] User: standard admin user
- [ ] SSH server ✅, LVM on RAID 1 (OS drives)
- [ ] Post-install: `apt update && apt full-upgrade -y`
- [ ] Install: `docker.io docker-compose-plugin linux-tools-common linux-tools-$(uname -r) numactl hwloc htop iotop iftop nethogs smartmontools lm-sensors ipmiutil`

## 5. Firmware / BIOS Updates
- [ ] System ROM / BIOS to latest via OOB
- [ ] Drive firmware (SSD/HDD)
- [ ] NIC firmware
- [ ] RAID controller firmware

## 6. Baseline Benchmarks (record in doc)
```bash
# CPU
sysbench cpu --cpu-max-prime=20000 --threads=1 run
sysbench cpu --cpu-max-prime=20000 --threads=$(nproc) run

# Memory bandwidth
mbw -n 100 256   # or compile STREAM triad

# Disk I/O
fio --name=randread --ioengine=libaio --iodepth=32 --rw=randread --bs=4k --direct=1 --size=4G --numjobs=4 --runtime=60 --group_reporting
fio --name=randwrite --ioengine=libaio --iodepth=32 --rw=randwrite --bs=4k --direct=1 --size=4G --numjobs=4 --runtime=60 --group_reporting

# Network (iperf3 between pair)
iperf3 -s  # on server 1
iperf3 -c <server1-ip> -t 30 -P 4  # on server 2
```

## 7. LLM Inference Stack Test
### Option A: llama.cpp (fastest CPU start)
```bash
git clone https://github.com/ggerganov/llama.cpp && cd llama.cpp
make -j$(nproc) LLAMA_OPENBLAS=1
wget https://huggingface.co/TheBloke/Llama-2-7B-GGUF/resolve/main/llama-2-7b.Q4_K_M.gguf
./llama-cli -m llama-2-7b.Q4_K_M.gguf -p "Once upon a time" -n 128 -t $(nproc) --numa
```

### Option B: Ollama (easier API)
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama2:7b
time ollama run llama2:7b "Write a 200 word story"
```

### Option C: vLLM with CPU offload (for larger models)
```bash
pip install vllm --no-cache-dir
# Experimental: --cpu-offload-gb flag
```

## 8. NUMA Tuning (CRITICAL for dual-socket)
```bash
# Check topology
numactl --hardware
lstopo-no-graphics

# Interleave across sockets (general purpose)
numactl --interleave=all ./inference-binary

# Bind to socket 0
numactl --cpunodebind=0 --membind=0 ./inference-binary

# Bind to socket 1
numactl --cpunodebind=1 --membind=1 ./inference-binary
```

## 9. Monitoring Setup
```bash
# Prometheus node-exporter
docker run -d --name node-exporter --net host --pid host -v /:/host:ro,rslave prom/node-exporter --path.rootfs=/host

# Grafana dashboards: 1860 (node-exporter), 11074 (llama.cpp)
```

## 10. Document Results
Update inbound log with:
- Benchmark numbers (sysbench, mbw, fio, iperf3)
- Inference tokens/sec per model (7B, 13B, 30B if tested)
- Power draw (via iLO/iDRAC or PDU)
- Thermals (idle / load)
- Any hardware issues

Update status: `Deployed - inference active` or `Deployed - DB/scraper role`
```

## Implementation in This Session (Jul 19, 2026)

| Hardware | Inbound Doc | Bring-Up Doc | Status |
|----------|-------------|--------------|--------|
| 2× HPE ProLiant DL380p Gen8 (E5-2680 v2, 128GB DDR3 each) | Doc 195 | Doc 196 (pinned) | Awaiting delivery |

## Adding New Hardware

1. Create inbound log in Hardware Fleet workspace with `metadata.type = "hardware-inbound"`
2. Create bring-up checklist with `metadata.type = "bringup-checklist"`, `pinned = true`
3. Cross-link via `metadata.related_hardware_doc` and `metadata.related_checklist_doc`
4. Tag both with model name: `dl380p-g8`, `xeon-e5-2680-v2`, `ddr3`, `inference`
5. When deployed, update inbound log `metadata.status = "deployed"` and add benchmark results

## SQL Query: All Hardware Docs

```python
import sqlite3
conn = sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
for row in conn.execute("""
    SELECT id, filename, 
           json_extract(metadata, '$.type') as type,
           json_extract(metadata, '$.status') as status,
           json_extract(metadata, '$.tags') as tags
    FROM workspace_documents 
    WHERE workspaceId = 9 AND json_extract(metadata, '$.type') IN ('hardware-inbound', 'bringup-checklist')
    ORDER BY createdAt DESC
"""):
    print(row)
```