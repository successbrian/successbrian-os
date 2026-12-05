#!/usr/bin/env python3
"""
Hardware & LLM Procurement Planning Module — Device procurement, model deployment, training queue.

Team decides during Saturday Deliberation:
- Which devices to buy (servers, GPUs, RAM, storage)
- Which LLMs to run (deployment targets, quantization)
- Which LLMs to train (fine-tuning priorities, data prep)
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
from enum import Enum

PLANNING_DIR = Path('/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/procurement')
PLANNING_DIR.mkdir(parents=True, exist_ok=True)

PROCUREMENT_LOG = PLANNING_DIR / 'procurement_log.json'
DEVICE_INVENTORY = PLANNING_DIR / 'device_inventory.json'
MODEL_REGISTRY = PLANNING_DIR / 'model_registry.json'
TRAINING_QUEUE = PLANNING_DIR / 'training_queue.json'


class DeviceType(Enum):
    SERVER = "server"           # Rack servers (R730, R740, etc.)
    GPU = "gpu"                 # Discrete GPUs (RTX 3060, 4060, 5060, A100, etc.)
    RAM = "ram"                 # Memory modules (DDR3, DDR4, DDR5, ECC)
    STORAGE = "storage"         # NVMe, SSD, HDD
    NETWORK = "network"         # NICs, switches, cables
    OTHER = "other"             # PSU, cooling, rails, etc.


class DeviceStatus(Enum):
    PROPOSED = "proposed"       # Suggested for purchase
    APPROVED = "approved"       # Approved by team, awaiting purchase
    ORDERED = "ordered"         # Purchase order placed
    RECEIVED = "received"       # Delivered, not yet deployed
    DEPLOYED = "deployed"       # Active in ecosystem
    DECOMMISSIONED = "decommissioned"  # Retired


class ModelStatus(Enum):
    PROPOSED = "proposed"       # Suggested for deployment
    APPROVED = "approved"       # Approved for deployment
    DOWNLOADING = "downloading" # Being fetched
    DEPLOYED = "deployed"       # Running on hardware
    TRAINING = "training"       # Currently being fine-tuned
    READY = "ready"             # Trained and ready to deploy
    ARCHIVED = "archived"       # No longer active


class TrainingPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class DevicePlan:
    id: str
    name: str
    type: str  # DeviceType enum value
    specs: Dict[str, Any]  # Flexible specs dict
    estimated_cost: float
    priority: int  # 1-10
    proposed_by: str
    proposed_at: str
    status: str = DeviceStatus.PROPOSED.value
    approved_at: Optional[str] = None
    ordered_at: Optional[str] = None
    received_at: Optional[str] = None
    deployed_at: Optional[str] = None
    deployment_target: Optional[str] = None  # Which node/server
    purpose: str = ""  # Why we need this
    links: List[str] = field(default_factory=list)  # URLs to product pages
    notes: str = ""


@dataclass
class ModelPlan:
    id: str
    name: str
    model_id: str  # HF model ID or local path
    base_model: str  # Base model for fine-tunes
    size_b: float  # Billions of parameters
    quantization: str  # 4bit, 8bit, fp16, bf16, etc.
    vram_required_gb: float
    ram_required_gb: float
    status: str = ModelStatus.PROPOSED.value
    proposed_by: str = ""
    proposed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    deployment_target: Optional[str] = None  # Hardware target
    purpose: str = ""  # What it's for (chat, coding, embeddings, etc.)
    training_data: Optional[str] = None  # Dataset for fine-tuning
    training_priority: int = TrainingPriority.MEDIUM.value
    training_status: str = "not_started"  # not_started, data_prep, training, eval, done
    notes: str = ""


@dataclass
class TrainingJob:
    id: str
    model_plan_id: str
    dataset: str
    base_model: str
    epochs: int
    batch_size: int
    learning_rate: float
    priority: int = TrainingPriority.MEDIUM.value
    status: str = "queued"  # queued, running, paused, completed, failed
    gpu_hours_estimate: float = 0.0
    gpu_type: str = ""  # Target GPU
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    checkpoint_path: Optional[str] = None
    metrics: Dict[str, float] = field(default_factory=dict)
    notes: str = ""


def load_procurement_log() -> Dict[str, Any]:
    if PROCUREMENT_LOG.exists():
        return json.loads(PROCUREMENT_LOG.read_text())
    return {
        "devices": {},
        "models": {},
        "training_jobs": {},
        "decisions": []  # Log of team decisions
    }


def save_procurement_log(log: Dict[str, Any]):
    PROCUREMENT_LOG.write_text(json.dumps(log, indent=2))


def propose_device(
    name: str,
    device_type: DeviceType,
    specs: Dict[str, Any],
    estimated_cost: float,
    priority: int,
    proposed_by: str,
    purpose: str,
    links: List[str] = None
) -> DevicePlan:
    """Propose a new device for procurement."""
    log = load_procurement_log()
    device_id = f"dev_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    
    device = DevicePlan(
        id=device_id,
        name=name,
        type=device_type.value,
        specs=specs,
        estimated_cost=estimated_cost,
        priority=priority,
        proposed_by=proposed_by,
        proposed_at=datetime.now(timezone.utc).isoformat(),
        purpose=purpose,
        links=links or []
    )
    
    log["devices"][device_id] = asdict(device)
    save_procurement_log(log)
    return device


def approve_device(device_id: str, approved_by: str = "deliberation_team"):
    """Approve a device for purchase."""
    log = load_procurement_log()
    if device_id not in log["devices"]:
        raise ValueError(f"Device {device_id} not found")
    
    log["devices"][device_id]["status"] = DeviceStatus.APPROVED.value
    log["devices"][device_id]["approved_at"] = datetime.now(timezone.utc).isoformat()
    log["decisions"].append({
        "type": "device_approved",
        "device_id": device_id,
        "decided_by": approved_by,
        "at": datetime.now(timezone.utc).isoformat()
    })
    save_procurement_log(log)


def propose_model(
    name: str,
    model_id: str,
    base_model: str,
    size_b: float,
    quantization: str,
    vram_required_gb: float,
    ram_required_gb: float,
    proposed_by: str,
    purpose: str,
    deployment_target: str = "",
    training_data: str = "",
    training_priority: int = TrainingPriority.MEDIUM.value
) -> ModelPlan:
    """Propose a model for deployment or training."""
    log = load_procurement_log()
    model_plan_id = f"model_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    
    model = ModelPlan(
        id=model_plan_id,
        name=name,
        model_id=model_id,
        base_model=base_model,
        size_b=size_b,
        quantization=quantization,
        vram_required_gb=vram_required_gb,
        ram_required_gb=ram_required_gb,
        proposed_by=proposed_by,
        purpose=purpose,
        deployment_target=deployment_target or None,
        training_data=training_data or None,
        training_priority=training_priority
    )
    
    log["models"][model_plan_id] = asdict(model)
    save_procurement_log(log)
    return model


def approve_model(model_id: str, approved_by: str = "deliberation_team"):
    """Approve a model for deployment."""
    log = load_procurement_log()
    if model_id not in log["models"]:
        raise ValueError(f"Model {model_id} not found")
    
    log["models"][model_id]["status"] = ModelStatus.APPROVED.value
    log["decisions"].append({
        "type": "model_approved",
        "model_id": model_id,
        "decided_by": approved_by,
        "at": datetime.now(timezone.utc).isoformat()
    })
    save_procurement_log(log)


def queue_training_job(
    model_plan_id: str,
    dataset: str,
    epochs: int,
    batch_size: int,
    learning_rate: float,
    gpu_hours_estimate: float,
    gpu_type: str,
    priority: int = TrainingPriority.MEDIUM.value
) -> TrainingJob:
    """Queue a training job."""
    log = load_procurement_log()
    if model_plan_id not in log["models"]:
        raise ValueError(f"Model plan {model_plan_id} not found")
    
    job_id = f"train_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    
    job = TrainingJob(
        id=job_id,
        model_plan_id=model_plan_id,
        dataset=dataset,
        base_model=log["models"][model_plan_id]["base_model"],
        epochs=epochs,
        batch_size=batch_size,
        learning_rate=learning_rate,
        priority=priority,
        gpu_hours_estimate=gpu_hours_estimate,
        gpu_type=gpu_type
    )
    
    log["training_jobs"][job_id] = asdict(job)
    # Update model plan status
    log["models"][model_plan_id]["status"] = ModelStatus.TRAINING.value
    log["models"][model_plan_id]["training_status"] = "queued"
    log["decisions"].append({
        "type": "training_queued",
        "job_id": job_id,
        "model_id": model_plan_id,
        "at": datetime.now(timezone.utc).isoformat()
    })
    save_procurement_log(log)
    return job


def get_pending_devices() -> List[DevicePlan]:
    log = load_procurement_log()
    devices = []
    for d in log["devices"].values():
        if d["status"] in (DeviceStatus.PROPOSED.value, DeviceStatus.APPROVED.value):
            devices.append(DevicePlan(**d))
    devices.sort(key=lambda x: (-x.priority, x.proposed_at))
    return devices


def get_pending_models() -> List[ModelPlan]:
    log = load_procurement_log()
    models = []
    for m in log["models"].values():
        if m["status"] in (ModelStatus.PROPOSED.value, ModelStatus.APPROVED.value, ModelStatus.TRAINING.value):
            models.append(ModelPlan(**m))
    models.sort(key=lambda x: (-x.training_priority, x.proposed_at))
    return models


def get_training_queue() -> List[TrainingJob]:
    log = load_procurement_log()
    jobs = []
    for j in log["training_jobs"].values():
        if j["status"] in ("queued", "running"):
            jobs.append(TrainingJob(**j))
    jobs.sort(key=lambda x: (-x.priority, x.id))
    return jobs


def calculate_hardware_requirements(models: List[ModelPlan]) -> Dict[str, Any]:
    """Calculate total hardware needed for proposed models."""
    total_vram = 0.0
    total_ram = 0.0
    by_quantization = {}
    
    for model in models:
        total_vram += model.vram_required_gb
        total_ram += model.ram_required_gb
        q = model.quantization
        if q not in by_quantization:
            by_quantization[q] = {"count": 0, "vram": 0.0, "ram": 0.0}
        by_quantization[q]["count"] += 1
        by_quantization[q]["vram"] += model.vram_required_gb
        by_quantization[q]["ram"] += model.ram_required_gb
    
    return {
        "total_models": len(models),
        "total_vram_gb": round(total_vram, 1),
        "total_ram_gb": round(total_ram, 1),
        "by_quantization": by_quantization,
        "recommended_gpus": _recommend_gpus(total_vram),
        "estimated_monthly_cloud_cost_if_not_local": _estimate_cloud_cost(models)
    }


def _recommend_gpus(total_vram_gb: float) -> List[Dict[str, Any]]:
    """Recommend GPU configuration based on VRAM needs."""
    gpu_options = [
        {"name": "RTX 3060 12GB", "vram": 12, "cost": 300, "perf": 1.0},
        {"name": "RTX 4060 Ti 16GB", "vram": 16, "cost": 450, "perf": 1.3},
        {"name": "RTX 5060 Ti 16GB (est)", "vram": 16, "cost": 400, "perf": 1.5},
        {"name": "RTX 3090 24GB", "vram": 24, "cost": 800, "perf": 2.0},
        {"name": "RTX 4090 24GB", "vram": 24, "cost": 1600, "perf": 2.8},
        {"name": "A100 40GB", "vram": 40, "cost": 10000, "perf": 3.5},
        {"name": "A100 80GB", "vram": 80, "cost": 18000, "perf": 4.0},
        {"name": "H100 80GB", "vram": 80, "cost": 30000, "perf": 6.0},
    ]
    
    recommendations = []
    remaining_vram = total_vram_gb
    
    # Try to fit with best value GPUs
    for gpu in sorted(gpu_options, key=lambda x: x["cost"] / x["vram"]):
        if remaining_vram <= 0:
            break
        count = int((remaining_vram + gpu["vram"] - 1) // gpu["vram"])
        if count > 0:
            recommendations.append({
                "gpu": gpu["name"],
                "count": count,
                "total_vram": count * gpu["vram"],
                "total_cost": count * gpu["cost"],
                "perf_score": count * gpu["perf"]
            })
            remaining_vram -= count * gpu["vram"]
    
    return recommendations


def _estimate_cloud_cost(models: List[ModelPlan]) -> float:
    """Estimate monthly cloud API cost if models not run locally."""
    # Rough estimate: $0.001 per 1K tokens for small models, $0.01 for large
    monthly_tokens_per_model = 50_000_000  # 50M tokens/month per model estimate
    total = 0.0
    for model in models:
        if model.size_b <= 7:
            total += monthly_tokens_per_model / 1000 * 0.001
        elif model.size_b <= 14:
            total += monthly_tokens_per_model / 1000 * 0.003
        elif model.size_b <= 70:
            total += monthly_tokens_per_model / 1000 * 0.01
        else:
            total += monthly_tokens_per_model / 1000 * 0.03
    return round(total, 2)


def generate_procurement_report() -> str:
    """Generate a comprehensive procurement planning report."""
    log = load_procurement_log()
    
    pending_devices = get_pending_devices()
    pending_models = get_pending_models()
    training_queue = get_training_queue()
    
    hw_req = calculate_hardware_requirements(pending_models)
    
    report = f"""# Procurement Planning Report — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}

## Executive Summary
- **Devices Pending**: {len(pending_devices)} (${sum(d.estimated_cost for d in pending_devices):,.0f})
- **Models Pending**: {len(pending_models)} ({sum(m.size_b for m in pending_models):.1f}B total params)
- **Training Jobs Queued**: {len(training_queue)} ({sum(j.gpu_hours_estimate for j in training_queue):.1f} GPU-hrs)

## Hardware Requirements for Proposed Models
- **Total VRAM Needed**: {hw_req['total_vram_gb']:.1f} GB
- **Total RAM Needed**: {hw_req['total_ram_gb']:.1f} GB
- **Estimated Monthly Cloud Cost (if not local)**: ${hw_req['estimated_monthly_cloud_cost_if_not_local']:,.2f}

### Recommended GPU Configuration
"""
    for rec in hw_req['recommended_gpus']:
        count = rec.get('count', rec.get('x', 1))
        report += f"- {count}x {rec['gpu']} = {rec['total_vram']}GB VRAM, ${rec['total_cost']:,}\n"
    
    report += "\n## Pending Device Proposals\n"
    for d in pending_devices:
        status_emoji = {"proposed": "📝", "approved": "✅", "ordered": "📦", "received": "📥", "deployed": "🚀"}.get(d.status, "❓")
        report += f"- {status_emoji} **{d.name}** ({d.type}) — ${d.estimated_cost:,.0f} | Priority: {d.priority}/10\n"
        report += f"  Specs: {json.dumps(d.specs)}\n"
        report += f"  Purpose: {d.purpose}\n"
        if d.links:
            report += f"  Links: {', '.join(d.links)}\n"
        report += f"  Proposed by: {d.proposed_by} at {d.proposed_at[:10]}\n\n"
    
    report += "## Pending Model Proposals\n"
    for m in pending_models:
        status_emoji = {"proposed": "📝", "approved": "✅", "deployed": "🚀", "training": "🏋️", "ready": "✅"}.get(m.status, "❓")
        train_info = ""
        if m.training_data:
            train_info = f" | Training: {m.training_data} (priority {m.training_priority})"
        report += f"- {status_emoji} **{m.name}** ({m.model_id}) — {m.size_b}B {m.quantization}\n"
        report += f"  VRAM: {m.vram_required_gb:.1f}GB | RAM: {m.ram_required_gb:.1f}GB{train_info}\n"
        report += f"  Purpose: {m.purpose} | Target: {m.deployment_target or 'TBD'}\n\n"
    
    report += "## Training Queue\n"
    for job in training_queue:
        report += f"- **{job.id}** (model: {job.model_plan_id}) — {job.epochs} epochs, batch={job.batch_size}, lr={job.learning_rate}\n"
        report += f"  GPU: {job.gpu_type} | Est. {job.gpu_hours_estimate:.1f} GPU-hours | Priority: {job.priority}\n"
        report += f"  Dataset: {job.dataset}\n\n"
    
    report += "## Recent Decisions\n"
    for decision in log.get("decisions", [])[-10:]:
        target = decision.get('device_id') or decision.get('model_id') or decision.get('job_id', 'N/A')
        decided_by = decision.get('decided_by', 'unknown')
        report += f"- [{decision['at'][:10]}] {decision['type']}: {target} by {decided_by}\n"
    
    return report


def save_procurement_report(report: str) -> Path:
    """Save procurement report to file."""
    report_path = PLANNING_DIR / f"procurement_report_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.md"
    report_path.write_text(report)
    return report_path


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 procurement_planning.py <command> [args]")
        print("Commands: propose_device, propose_model, approve_device, approve_model, queue_training, report, pending_devices, pending_models, training_queue")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "propose_device":
        # propose_device <name> <type> <specs_json> <cost> <priority> <proposed_by> <purpose> [links_json]
        if len(sys.argv) < 8:
            print("Usage: propose_device <name> <type> <specs_json> <cost> <priority> <proposed_by> <purpose> [links_json]")
            sys.exit(1)
        device = propose_device(
            sys.argv[2], DeviceType(sys.argv[3]), json.loads(sys.argv[4]),
            float(sys.argv[5]), int(sys.argv[6]), sys.argv[7], sys.argv[8],
            json.loads(sys.argv[9]) if len(sys.argv) > 9 else []
        )
        print(f"Proposed: {device.id} - {device.name}")
    
    elif cmd == "propose_model":
        # propose_model <name> <model_id> <base_model> <size_b> <quant> <vram> <ram> <proposed_by> <purpose> [target] [train_data] [train_priority]
        if len(sys.argv) < 10:
            print("Usage: propose_model <name> <model_id> <base_model> <size_b> <quant> <vram> <ram> <proposed_by> <purpose> [target] [train_data] [train_priority]")
            sys.exit(1)
        model = propose_model(
            sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), sys.argv[6],
            float(sys.argv[7]), float(sys.argv[8]), sys.argv[9], sys.argv[10],
            sys.argv[11] if len(sys.argv) > 11 else "",
            sys.argv[12] if len(sys.argv) > 12 else "",
            int(sys.argv[13]) if len(sys.argv) > 13 else 2
        )
        print(f"Proposed: {model.id} - {model.name}")
    
    elif cmd == "approve_device":
        approve_device(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "deliberation_team")
        print(f"Approved: {sys.argv[2]}")
    
    elif cmd == "approve_model":
        approve_model(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "deliberation_team")
        print(f"Approved: {sys.argv[2]}")
    
    elif cmd == "queue_training":
        if len(sys.argv) < 9:
            print("Usage: queue_training <model_plan_id> <dataset> <epochs> <batch_size> <lr> <gpu_hours> <gpu_type> [priority]")
            sys.exit(1)
        job = queue_training_job(
            sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]),
            float(sys.argv[6]), float(sys.argv[7]), sys.argv[8],
            int(sys.argv[9]) if len(sys.argv) > 9 else 2
        )
        print(f"Queued: {job.id}")
    
    elif cmd == "report":
        report = generate_procurement_report()
        path = save_procurement_report(report)
        print(report)
        print(f"\nSaved to: {path}")
    
    elif cmd == "pending_devices":
        for d in get_pending_devices():
            print(f"- {d.id}: {d.name} ({d.type}) ${d.estimated_cost:,.0f} P{d.priority} [{d.status}]")
    
    elif cmd == "pending_models":
        for m in get_pending_models():
            print(f"- {m.id}: {m.name} ({m.model_id}) {m.size_b}B {m.quantization} VRAM={m.vram_required_gb}GB [{m.status}]")
    
    elif cmd == "training_queue":
        for j in get_training_queue():
            print(f"- {j.id}: model={j.model_plan_id} {j.epochs}ep batch={j.batch_size} {j.gpu_hours_estimate:.1f}GPUh [{j.status}]")
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)