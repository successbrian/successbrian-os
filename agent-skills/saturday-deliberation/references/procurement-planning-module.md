# Procurement Planning Module Reference — Saturday Deliberation v2.0.0

## Purpose
Manage the full lifecycle of infrastructure procurement: device proposals → approval → ordering → deployment, model selection → training queue → deployment, with priority-based scheduling.

## Data Models

### DevicePlan
```python
@dataclass
class DevicePlan:
    id: str
    name: str
    type: str  # gpu, cpu, ram, storage, network, other
    specs: Dict[str, Any]  # e.g., {"gpu": "H100", "vram_gb": 80, "count": 2}
    estimated_cost: float
    priority: int  # 1=highest
    proposed_by: str
    proposed_at: str  # ISO
    status: str  # proposed, approved, ordered, received, deployed
    approved_at: Optional[str]
    ordered_at: Optional[str]
    received_at: Optional[str]
    deployed_at: Optional[str]
    deployment_target: Optional[str]
    purpose: str
    links: List[str]
    notes: str
```

### ModelPlan
```python
@dataclass
class ModelPlan:
    id: str
    name: str
    model_id: str
    base_model: str
    size_b: float
    quantization: str  # 4bit, 8bit, fp16, fp32
    vram_required_gb: float
    ram_required_gb: float
    status: str  # proposed, approved, training, deployed, archived
    proposed_by: str
    proposed_at: str
    deployment_target: str
    purpose: str
    training_data: Optional[str]
    training_priority: int
    training_status: str  # queued, running, completed, failed
    notes: str
```

### TrainingJob
```python
@dataclass
class TrainingJob:
    id: str
    model_plan_id: str
    dataset: str
    base_model: str
    epochs: int
    batch_size: int
    learning_rate: float
    priority: int  # 0=critical, 1=high, 2=medium, 3=low
    status: str  # queued, running, completed, failed
    gpu_hours_estimate: float
    gpu_type: str
    started_at: Optional[str]
    completed_at: Optional[str]
    checkpoint_path: Optional[str]
    metrics: Dict[str, Any]
    notes: str
```

## Storage

Single JSON: `~/.hermes/procurement/procurement_log.json`

```json
{
  "devices": { "dev_id": {...} },
  "models": { "model_id": {...} },
  "training_jobs": { "job_id": {...} },
  "decisions": [
    {"type": "device_approved", "device_id": "...", "decided_by": "...", "at": "..."},
    {"type": "model_approved", "model_id": "...", "decided_by": "...", "at": "..."},
    {"type": "training_queued", "job_id": "...", "model_id": "...", "at": "..."}
  ]
}
```

## Key Functions

### Device Management
```python
propose_device(
    name, device_type, specs, estimated_cost, priority,
    proposed_by, purpose, links=None
) -> DevicePlan

approve_device(device_id, approved_by="deliberation_team")
order_device(device_id, ordered_by)
receive_device(device_id, received_by)
deploy_device(device_id, deployment_target)
get_pending_devices() -> List[DevicePlan]
```

### Model Management
```python
propose_model(
    name, model_id, base_model, size_b, quantization,
    vram_required_gb, ram_required_gb,
    proposed_by, purpose, deployment_target="", training_priority=2
) -> ModelPlan

approve_model(model_id, approved_by="deliberation_team")
get_pending_models() -> List[ModelPlan]
```

### Training Queue
```python
queue_training_job(
    model_plan_id, dataset, epochs, batch_size, learning_rate,
    gpu_hours_estimate, gpu_type, priority=2
) -> TrainingJob

get_training_queue() -> List[TrainingJob]
start_training_job(job_id)
complete_training_job(job_id, metrics, checkpoint_path)
```

### Reporting
```python
generate_procurement_report() -> str
save_procurement_report(report: str) -> Path
```

## GPU Specs Handling

The `specs` dict supports both formats for GPU count:

```python
# Preferred format
specs = {"gpu": "H100", "vram_gb": 80, "count": 2}

# Legacy format (still supported)
specs = {"gpu": "H100", "vram_gb": 80, "x": 2}
```

Code extracts count via: `specs.get("count") or specs.get("x") or 1`

## Enums

```python
class DeviceType(Enum):
    GPU = "gpu"
    CPU = "cpu"
    RAM = "ram"
    STORAGE = "storage"
    NETWORK = "network"
    OTHER = "other"

class DeviceStatus(Enum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    ORDERED = "ordered"
    RECEIVED = "received"
    DEPLOYED = "deployed"

class ModelStatus(Enum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    TRAINING = "training"
    DEPLOYED = "deployed"
    ARCHIVED = "archived"

class TrainingPriority(Enum):
    CRITICAL = 0
    HIGH = 1
    MEDIUM = 2
    LOW = 3
```

## Example Procurement Report

```
# Procurement Planning Report — 2026-07-18 16:27 UTC

## Executive Summary
- **Devices Pending**: 2 ($120,000)
- **Models Pending**: 1 (12.0B total params)
- **Training Jobs Queued**: 1 (200.0 GPU-hrs)

## Hardware Requirements for Proposed Models
- **Total VRAM Needed**: 48.0 GB
- **Total RAM Needed**: 64.0 GB
- **Estimated GPU Hours**: 200.0

## Pending Devices
### dev_20260718_162841 — H100 80GB x2 (APPROVED)
  Type: gpu | Priority: 1 | Cost: $60,000
  Specs: {'gpu': 'H100', 'vram_gb': 80, 'count': 2}
  Purpose: Training Gemma 4 12B fine-tunes
  Links: https://www.nvidia.com/en-us/data-center/h100/
  Status: approved (approved 2026-07-18T16:28:41)
  Deployment: None

### dev_20260718_162755 — H100 80GB x2 (PROPOSED)
  Type: gpu | Priority: 1 | Cost: $60,000
  Specs: {'gpu': 'H100', 'vram_gb': 80, 'count': 2}
  Purpose: Training Gemma 4 12B fine-tunes
  Status: proposed

## Pending Models
### model_20260718_162841 — gemma-4-12b-ft (TRAINING)
  Base: google/gemma-4-12b | Size: 12.0B | Quant: 4bit
  VRAM: 48.0GB | RAM: 64.0GB
  Purpose: Real estate lead generation fine-tune
  Target: production | Priority: 2
  Status: training (queued)

## Training Queue
### train_20260718_162841 (model: model_20260718_162841)
  3 epochs, batch=4, lr=2e-05
  GPU: H100 | Est. 200.0 GPU-hours | Priority: 2
  Dataset: /data/real_estate_leads.jsonl

## Recent Decisions
- [2026-07-18] device_approved: dev_20260718_162841 by brian
- [2026-07-18] model_approved: model_20260718_162841 by brian
- [2026-07-18] training_queued: train_20260718_162841 (model: model_20260718_162841)
```

## Integration with Saturday Deliberation

Called from `saturday_deliberation.py` at end of run:
```python
# Generate procurement report
procurement_report = generate_procurement_report()
save_procurement_report(procurement_report)

# Delivered via output_delivery.py to Telegram & AnythingLLM
```

## Decision Flow

```
Agent proposes device/model
       │
       ▼
Saturday Deliberation reviews (injected in agent context)
       │
       ▼
Brian approves via deliberation output / Telegram
       │
       ▼
approve_device() / approve_model() called
       │
       ▼
Status → APPROVED
       │
       ▼
Order placed (order_device) → RECEIVED → DEPLOYED
       │
       ▼
Model training queued (queue_training_job)
       │
       ▼
Training runs → COMPLETED → DEPLOYED
```

## Priority Logic

| Priority | Meaning | SLA |
|----------|---------|-----|
| 1 (CRITICAL) | Production-blocking | Order within 24h |
| 2 (HIGH) | Next sprint dependency | Order within 1 week |
| 3 (MEDIUM) | Planned capacity | Order within 1 month |
| 4 (LOW) | Future exploration | No fixed timeline |

## CLI Usage

```bash
# Device
python3 procurement_planning.py propose_device "H100 80GB" gpu '{"gpu":"H100","vram_gb":80,"count":2}' 60000 1 altair "Training" "https://nvidia.com/h100"
python3 procurement_planning.py approve_device dev_20260718_162841 brian

# Model
python3 procurement_planning.py propose_model "gemma-4-12b-ft" "gemma-4-12b-ft" "google/gemma-4-12b" 12 4bit 48 64 altair "Real estate" production
python3 procurement_planning.py approve_model model_20260718_162841 brian

# Training
python3 procurement_planning.py queue_training model_20260718_162841 /data/leads.jsonl 3 4 2e-5 200 H100 2

# Reports
python3 procurement_planning.py report
python3 procurement_planning.py pending_devices
python3 procurement_planning.py pending_models
python3 procurement_planning.py training_queue
```

## Key Insights from v2.0.0 Session

1. **GPU count extraction must handle both `count` and `x` keys** — legacy data uses `x`
2. **Decision log needs defensive `.get()`** — older entries may lack `decided_by`
3. **Model approval auto-sets status to TRAINING** — queue_training_job expects this
4. **Training job priority uses TrainingPriority enum** — 0=critical, 3=low
5. **Procurement report saves to timestamped file** — keeps history automatically
6. **Integration is read-heavy during deliberation** — agents see pending items in context
7. **Decisions tracked for audit trail** — every approval/order/receive logged