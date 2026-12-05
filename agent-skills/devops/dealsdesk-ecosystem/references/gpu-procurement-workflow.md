# GPU Procurement Workflow — EPYC 7xx3 Builds & Node Echo

## Altair → DealsDesk Communication Pattern

When Altair needs GPU instances for a model, it publishes a `model_provisioning_request` to the PostgreSQL outbox. DealsDesk reads the request and creates build/procurement orders.

### Model Provisioning Request Format

```json
{
  "type": "model_provisioning_request",
  "from": "altair",
  "to": "dealsdesk",
  "payload": {
    "model": "penny",
    "instances_needed": 8,
    "gpu_requirements": {
      "vram_tier": "12GB",
      "pcie_generation": "3.0",
      "target_machine": "node-echo",
      "pci_slot_constraint": "x8 electrical (x16 physical)"
    },
    "instance_types": [
      {"name": "penny-cpu", "vcpus": 4, "ram_gb": 14, "gpu": false},
      {"name": "penny-gpu", "vcpus": 1, "ram_gb": 4, "gpu": "RTX 3060 12GB"}
    ],
    "node_target": "node-echo",
    "priority": 1,
    "procurement_needed": true
  }
}
```

### GPU Minimum Requirements

- **12GB VRAM minimum** — never suggest 8GB GPUs
- **16GB+ preferred** for EPYC 7xx3 builds
- **PCIe 4.0** for EPYC 7xx3 builds (procured on demand)
- **PCIe 3.0** for X11SSL-F / Node Echo (backward compatible with PCIe 4.0 GPUs)

### PCIe Compatibility Rules

1. PCIe 4.0 GPUs work in PCIe 3.0 slots (backward compatible, at PCIe 3.0 speeds)
2. PCIe 3.0 GPUs do NOT work in PCIe 4.0 slots
3. Always match GPU interface to motherboard PCIe generation, or use PCIe 4.0 GPU in PCIe 3.0 slot
4. X11SSL-F CPU Slot 6 is x16 physical but x8 electrical — PCIe 3.0 x8 bandwidth

### ⚠️ PITFALL — Never Reference Already-Allocated Hardware in Procurement Lists

When building GPU procurement lists for EPYC 7xx3 builds or any new machine, NEVER reference GPUs that are already allocated to other machines. Check `owned_hardware` first. If a GPU is already in use (status = "active" or "allocated"), it should NOT appear in procurement recommendations for new builds.

**Example:** The RTX A2000 6GB is already active in Veriton SFF-2. It should never appear in a procurement list for EPYC 7xx3 builds. The RTX A2000 12GB is already active in Veriton SFF-1. Same rule applies.

**Pattern:** Before including any GPU in a procurement list, query `owned_hardware` to verify it's not already allocated:
```sql
SELECT name, gpu_model, gpu_vram_gb, status FROM owned_hardware WHERE gpu_model IS NOT NULL AND status = 'active';
```

### ⚠️ PITFALL — Always Prepare GPU Lists Proactively

When asked about GPU requirements for a build or model, ALWAYS provide a complete list organized by VRAM tier (12GB, 16GB, 24GB, 32GB, 48GB). Never wait to be asked for the list a second time. The user expects Altair to have the list ready before the question is asked.

**Rule:** If Altair is publishing a `model_provisioning_request` that includes GPU needs, it must include the GPU model list at the appropriate VRAM tier. No exceptions. Do not make the user ask 3-4 times for the same list.

### GPU Model Lists by VRAM Tier (PCIe 4.0, 12GB+)

| Tier | Model | VRAM | Interface | Type | Notes |
|------|-------|------|-----------|------|-------|
| 12GB | RTX 3060 | 12GB GDDR6 | PCIe 4.0 x16 | Consumer | PO-6 pending approval, Node Echo |
| 16GB | RTX 4070 Ti Super | 16GB GDDR6X | PCIe 4.0 x16 | Consumer | Best price/performance for 16GB |
| 16GB | RTX 4080 | 16GB GDDR6X | PCIe 4.0 x16 | Consumer | Higher clock, same VRAM |
| 16GB | RTX 4080 Super | 16GB GDDR6X | PCIe 4.0 x16 | Consumer | Latest gen, improved |
| 16GB | RTX A4000 | 16GB GDDR6 | PCIe 4.0 x16 | Professional | Lower power, driver-optimized |
| 24GB | RTX 4090 | 24GB GDDR6X | PCIe 4.0 x16 | Consumer | Fastest consumer, 24GB |
| 24GB | RTX A5000 | 24GB GDDR6 | PCIe 4.0 x16 | Professional | ECC memory, driver support |
| 48GB | RTX A6000 | 48GB GDDR6 | PCIe 4.0 x16 | Professional | 48GB, dual-slot, 300W |
| 48GB | L40S | 48GB GDDR6 | PCIe 4.0 x16 | Data Center | Inference-optimized |
| 80GB | H100 | 80GB HBM3 | PCIe 4.0/5.0 | Data Center | Overkill for now, future-proof |

**Note:** RTX 3060 is listed as PCIe 4.0 per DealsDesk's confirmation. It works in PCIe 3.0 slots via backward compatibility.

### GPU Model Lists by VRAM Tier (PCIe 3.0, 12GB+)

| Model | VRAM | Interface | Type | Notes |
|-------|------|-----------|------|-------|
| Tesla M40 | 12GB GDDR5 | PCIe 3.0 x16 | Datacenter | Already in inventory, allocated |
| Tesla P40 | 24GB GDDR5X | PCIe 3.0 x16 | Datacenter | Older but cheap, 24GB |
| Tesla V100 | 16/32GB HBM2 | PCIe 3.0 x16 | Datacenter | High-end inference |

**Note:** No consumer PCIe 3.0 GPUs with 12GB+ VRAM exist in the current inventory. The RTX 3060 (PCIe 4.0 per DealsDesk) is the only 12GB+ GPU in procurement.

### GPU Tier Request Pattern for Model Provisioning

When Altair publishes a `model_provisioning_request` that includes GPU needs, it must specify the VRAM tier and PCIe generation:

```json
{
  "type": "model_provisioning_request",
  "from": "altair",
  "to": "dealsdesk",
  "payload": {
    "model": "penny",
    "instances_needed": 8,
    "gpu_requirements": {
      "vram_tier": "12GB",
      "pcie_generation": "3.0",
      "target_machine": "node-echo",
      "pci_slot_constraint": "x8 electrical (x16 physical)"
    },
    "instance_types": [
      {"name": "penny-cpu", "vcpus": 4, "ram_gb": 14, "gpu": false},
      {"name": "penny-gpu", "vcpus": 1, "ram_gb": 4, "gpu": "RTX 3060 12GB"}
    ],
    "node_target": "node-echo",
    "priority": 1,
    "procurement_needed": true
  }
}
```

**VRAM Tier Rules:**
- 12GB minimum for any GPU allocation
- 16GB+ preferred for EPYC 7xx3 builds
- PCIe 4.0 for EPYC 7xx3 builds (procured on demand)
- PCIe 3.0 for X11SSL-F / Node Echo (backward compatible with PCIe 4.0 GPUs)

**EPYC 7xx3 Build Rule:** EPYC 7xx3 builds use PCIe 4.0 and procure GPUs when requested. No pre-allocated GPUs for EPYC builds — they get GPUs only when a model provisioning request targets them.

### Procurement Trigger

1. Altair publishes `model_provisioning_request` to PG outbox
2. DealsDesk polls outbox, reads request
3. DealsDesk checks foxtrot_nodes for available hardware
4. If machine exists → assign instance to machine
5. If machine doesn't exist → create procurement order with GPU model at appropriate VRAM tier
6. DealsDesk → A2A Hub: confirmation back to Altair