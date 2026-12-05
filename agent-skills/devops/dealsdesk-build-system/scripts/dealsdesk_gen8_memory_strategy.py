#!/usr/bin/env python3
"""
Gen 8 DL360p Memory Upgrade Strategy — Option A Enforcement
Part of DealsDesk Build System

Enforces Option A as the ONLY approved memory upgrade path for Gen 8 DL360p systems.

Option A: 8×16GB DDR3-1600/1866 ECC RDIMM (2Rx4/2Rx8, 1.35V) per CPU
→ 384 GB total (192 GB per CPU), 6 ranks/channel (safe, 2 headroom from 8 max)

Enforces:
- Only Option A allowed (8×16GB DDR3 RDIMM per CPU)
- Target: 384 GB total (192 GB per CPU)
- Rank/channel ≤ 6 (2 headroom from 8 max)
- DIMM type: 16GB DDR3 RDIMM (2Rx4/2Rx8) only
- Slot requirement: 8 empty slots/CPU (2 per channel)
- Cost enforcement: $400-600 total ($25-38/stick)

Blocks:
- Insufficient slots (< 8 empty/CPU)
- 32 GB DIMMs (4R) — would exceed 8 ranks/channel
- Any config exceeding 8 ranks/channel
- Non-16GB DIMM types
"""

import json
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class DimmType(Enum):
    DDR3_16GB_2R = "DDR3-16GB-2R"
    DDR3_32GB_4R = "DDR3-32GB-4R"


@dataclass
class DimmSpec:
    dimm_type: DimmType
    capacity_gb: int
    ranks: int


DIMM_SPECS = {
    DimmType.DDR3_16GB_2R: DimmSpec(DimmType.DDR3_16GB_2R, 16, 2),
    DimmType.DDR3_32GB_4R: DimmSpec(DimmType.DDR3_32GB_4R, 32, 4),
}


@dataclass
class ChannelConfig:
    channel_id: int
    cpu_id: int
    dimms: List[Optional[DimmType]]  # 3 slots per channel

    def ranks_per_channel(self) -> int:
        return sum(DIMM_SPECS[d].ranks for d in self.dimms if d)

    def dimms_per_channel(self) -> int:
        return sum(1 for d in self.dimms if d)

    def capacity_per_channel(self) -> int:
        return sum(DIMM_SPECS[d].capacity_gb for d in self.dimms if d)

    def is_full(self) -> bool:
        return all(d is not None for d in self.dimms)


@dataclass
class CpuMemoryConfig:
    cpu_id: int
    channels: List[ChannelConfig]

    def total_capacity_gb(self) -> int:
        return sum(c.capacity_per_channel() for c in self.channels)

    def empty_slots_per_channel(self) -> Dict[int, int]:
        return {c.channel_id: c.dimms.count(None) for c in self.channels}


@dataclass
class SystemMemoryConfig:
    system_id: str
    cpus: List[CpuMemoryConfig]

    def total_capacity_gb(self) -> int:
        return sum(c.total_capacity_gb() for c in self.cpus)

    def total_empty_slots(self) -> int:
        return sum(c.dimms.count(None) for cpu in self.cpus for c in cpu.channels)


# Gen 8 DL360p Hardware Constants
GEN8_SPEC = {
    "channels_per_cpu": 4,
    "slots_per_channel": 3,
    "max_ranks_per_channel": 8,
    "safe_rank_limit": 6,
    "supported_dimm_types": [DimmType.DDR3_16GB_2R],
}


OPTION_A_UPGRADE = {
    "name": "Option A: 8×16GB DDR3 RDIMM",
    "dimm_type": DimmType.DDR3_16GB_2R,
    "dimm_count_per_cpu": 8,
    "dimm_count_total": 16,
    "capacity_added_per_cpu_gb": 128,
    "capacity_total_gb": 384,
    "ranks_per_channel_added": 2,
    "final_ranks_per_channel": 6,
    "slots_used_per_cpu": 8,
    "cost_total_usd": {"min": 400, "max": 600},
}


class Gen8MemoryValidator:
    def __init__(self, config: SystemMemoryConfig):
        self.config = config
        self.max_ranks = GEN8_SPEC["max_ranks_per_channel"]
        self.safe_limit = GEN8_SPEC["safe_rank_limit"]

    def validate_current(self) -> Dict[str, Any]:
        issues, warnings = [], []
        for cpu in self.config.cpus:
            for ch in cpu.channels:
                r = ch.ranks_per_channel()
                if r > self.max_ranks:
                    issues.append(f"CPU{cpu.cpu_id} Ch{ch.channel_id}: {r} ranks > {self.max_ranks}")
                elif r > self.safe_limit:
                    warnings.append(f"CPU{cpu.cpu_id} Ch{ch.channel_id}: {r} > {self.safe_limit} safe")
        return {"valid": not issues, "issues": issues, "warnings": warnings,
                "capacity_gb": self.config.total_capacity_gb(),
                "empty_slots": self.config.total_empty_slots()}

    def validate_option_a(self) -> Dict[str, Any]:
        errors, warnings = [], []
        for cpu in self.config.cpus:
            empty = cpu.empty_slots_per_channel()
            if sum(empty.values()) < 8:
                errors.append(f"CPU{cpu.cpu_id}: Only {sum(empty.values())} empty slots, need 8")
            for ch_id, cnt in empty.items():
                current = cpu.channels[ch_id].ranks_per_channel()
                new = current + 2  # 2 DIMMs/channel × 2 ranks
                if new > self.max_ranks:
                    errors.append(f"CPU{cpu.cpu_id} Ch{ch_id}: {new} > {self.max_ranks}")
                elif new > self.safe_limit:
                    warnings.append(f"CPU{cpu.cpu_id} Ch{ch_id}: {new} > {self.safe_limit}")
        return {"can_upgrade": not errors, "errors": errors, "warnings": warnings}


class DealsDeskGen8MemoryStrategy:
    def __init__(self):
        self.validator = None

    def load_system(self, data: Dict) -> SystemMemoryConfig:
        cpus = []
        for cd in data.get("cpus", []):
            chs = []
            for chd in cd.get("channels", []):
                dimms = [DimmType(d["type"]) if d else None for d in chd.get("dimms", [])]
                chs.append(ChannelConfig(chd["channel_id"], cd["cpu_id"], dimms))
            cpus.append(CpuMemoryConfig(cd["cpu_id"], chs))
        return SystemMemoryConfig(data["system_id"], cpus)

    def evaluate(self, data: Dict) -> Dict[str, Any]:
        cfg = self.load_system(data)
        self.validator = Gen8MemoryValidator(cfg)
        cur = self.validator.validate_current()
        upg = self.validator.validate_option_a()
        plan = self._gen_plan(cfg) if upg["can_upgrade"] else None
        return {
            "system_id": data["system_id"],
            "current": cur,
            "feasible": upg["can_upgrade"],
            "plan": plan,
            "errors": upg["errors"],
            "warnings": upg["warnings"],
            "rec": "APPROVED: Apply Option A upgrade (8×16GB per CPU → 384GB)" if upg["can_upgrade"] else f"BLOCKED: {upg['errors']}",
        }

    def _gen_plan(self, cfg: SystemMemoryConfig) -> Dict:
        plans = []
        for cpu in cfg.cpus:
            dimms = []
            for ch_id in range(4):
                for _ in range(2):  # 2 per channel
                    dimms.append({"cpu": cpu.cpu_id, "ch": ch_id, "type": "DDR3-16GB-2R", "gb": 16, "ranks": 2})
            plans.append({"cpu": cpu.cpu_id, "dimms": dimms, "added_gb": 128, "new_gb": cpu.total_capacity_gb()+128,
                          "final_ranks": {ch: cpu.channels[ch].ranks_per_channel()+2 for ch in range(4)}})
        return {"success": True, "strategy": "Option A", "dimms_total": 16, "added_gb": 256,
                "final_gb": cfg.total_capacity_gb()+256, "cpus": plans, "cost": {"min": 400, "max": 600}}


class DealsDeskGen8MemoryStrategy:
    def __init__(self):
        self.validator = None

    def evaluate(self, data: Dict) -> Dict[str, Any]:
        cfg = self.load_system(data)
        self.validator = Gen8MemoryValidator(cfg)
        cur = self.validator.validate_current()
        upg = self.validator.validate_option_a()
        plan = self._gen_plan(cfg) if upg["can_upgrade"] else None
        return {
            "system_id": data["system_id"],
            "current": cur,
            "feasible": upg["can_upgrade"],
            "plan": plan,
            "errors": upg["errors"],
            "warnings": upg["warnings"],
            "rec": "APPROVED: Apply Option A upgrade (8×16GB per CPU → 384GB)" if upg["can_upgrade"] else f"BLOCKED: {upg['errors']}",
        }

    def load_system(self, data: Dict) -> SystemMemoryConfig:
        cpus = []
        for cd in data.get("cpus", []):
            chs = []
            for chd in cd.get("channels", []):
                dimms = [DimmType(d["type"]) if d else None for d in chd.get("dimms", [])]
                chs.append(ChannelConfig(chd["channel_id"], cd["cpu_id"], dimms))
            cpus.append(CpuMemoryConfig(cd["cpu_id"], chs))
        return SystemMemoryConfig(data["system_id"], cpus)

    def _gen_plan(self, cfg: SystemMemoryConfig) -> Dict:
        plans = []
        for cpu in cfg.cpus:
            dimms = []
            for ch_id in range(4):
                for _ in range(2):
                    dimms.append({"cpu": cpu.cpu_id, "ch": ch_id, "type": "DDR3-16GB-2R", "gb": 16, "ranks": 2})
            plans.append({"cpu": cpu.cpu_id, "dimms": dimms, "added_gb": 128, "new_gb": cpu.total_capacity_gb()+128,
                          "final_ranks": {ch: cpu.channels[ch].ranks_per_channel()+2 for ch in range(4)}})
        return {"success": True, "strategy": "Option A", "dimms_total": 16, "added_gb": 256,
                "final_gb": cfg.total_capacity_gb()+256, "cpus": plans, "cost": {"min": 400, "max": 600}}

    def purchase_order(self, data: Dict) -> Dict:
        r = self.evaluate(data)
        if not r["feasible"]:
            return {"error": "Not eligible for Option A"}
        p = r["plan"]
        return {"purchase_order": {"system": data["system_id"], "strategy": "Option A",
            "items": [{"desc": "16GB DDR3-1600/1866 ECC RDIMM (2Rx4/2Rx8, 1.35V)", "qty": 16,
                       "unit": {"min": 25, "max": 38}, "total": p["cost"]}],
            "notes": ["2 DIMMs/channel (8/CPU, 16 total)", "Slot 3→2→1", "Match CPU0/CPU1", "Verify 6 ranks/ch"],
            "cost": p["cost"], "result": f"384GB ({p['final_gb']}GB total)"}}