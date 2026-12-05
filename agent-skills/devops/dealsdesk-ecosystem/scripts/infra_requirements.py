#!/usr/bin/env python3
"""
Infra Requirements Spec Registry — DealsDesk Pipeline
Defines what infrastructure we NEED to run, translates to hardware specs,
and tracks acquisition status.
"""
import json
import subprocess
import sys
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional

# ── Spec Definitions ────────────────────────────────────────────────

@dataclass
class Spec:
    name: str
    workload: str
    nodes_needed: int
    nodes_acquired: int
    budget_per_node: int
    search_queries: List[str]
    required: Dict[str, any]  # min_cpu_cores, min_ram_gb, min_storage_gb, gpu, platform, notes
    acquired: List[Dict] = None

    def __post_init__(self):
        if self.acquired is None:
            self.acquired = []

    @property
    def remaining(self) -> int:
        return max(0, self.nodes_needed - self.nodes_acquired)

    @property
    def total_budget(self) -> int:
        return self.nodes_needed * self.budget_per_node

    @property
    def spent(self) -> int:
        return sum(a.get('price', 0) for a in self.acquired)

    @property
    def gap_budget(self) -> int:
        return self.total_budget - self.spent


SPECS = [
    Spec(
        name="ai_node_995",
        workload="AI Orchestration Node ($995 product)",
        nodes_needed=1,
        nodes_acquired=0,
        budget_per_node=200,
        search_queries=[
            "optiplex 7060 micro i7-8700t 32gb nvme",
            "elitedesk 800 g4 mini i7-8700t 32gb",
            "thinkcentre m720q tiny i7-8700t 32gb",
            "dell wyse 5070 i7-8700t 32gb"
        ],
        required={"min_cpu_cores": 6, "min_ram_gb": 32, "min_storage_gb": 512, "gpu": False, "platform": "intel_8th_gen"},
        acquired=[]
    ),
    Spec(
        name="x79_dual_socket",
        workload="Dual-Socket X79 Compute (v1/v2 Xeons)",
        nodes_needed=4,
        nodes_acquired=0,
        budget_per_node=300,
        search_queries=[
            "dual xeon e5-2600 v2 motherboard",
            "x79 dual socket lga2011",
            "supermicro x9dri-f",
            "asus z9pe-d8 ws",
            "tyan s7012",
            "dual lga2011 workstation board"
        ],
        required={"min_cpu_cores": 16, "min_ram_gb": 128, "min_storage_gb": 512, "gpu": False, "platform": "x79_c602"},
        acquired=[]
    ),
    Spec(
        name="amd_gpu_inference",
        workload="AMD GPU Inference (7900 XTX / 780M)",
        nodes_needed=3,
        nodes_acquired=0,
        budget_per_node=1000,
        search_queries=[
            "radeon 7900 xtx 24gb",
            "radeon 780m mini pc",
            "rx 7900 xtx",
            "amd radeon pro w7900"
        ],
        required={"min_cpu_cores": 8, "min_ram_gb": 32, "min_storage_gb": 1000, "gpu": "amd_7900xtx_or_780m", "platform": "modern"},
        acquired=[]
    ),
    Spec(
        name="nvidia_gpu_inference",
        workload="NVIDIA GPU Inference (T4 / M40 / A2000)",
        nodes_needed=4,
        nodes_acquired=0,
        budget_per_node=1000,
        search_queries=[
            "tesla t4 16gb",
            "tesla m40 24gb",
            "rtx a2000 12gb",
            "quadro rtx 4000",
            "tesla p40 24gb"
        ],
        required={"min_cpu_cores": 8, "min_ram_gb": 32, "min_storage_gb": 1000, "gpu": "nvidia_t4_or_better", "platform": "modern"},
        acquired=[]
    ),
    Spec(
        name="pg_primary",
        workload="PostgreSQL Primary (high RAM, fast NVMe)",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=750,
        search_queries=[
            "dell r740xd 256gb ram",
            "hp dl380 gen10 256gb",
            "supermicro 2u 256gb nvme",
            "dell r740 256gb"
        ],
        required={"min_cpu_cores": 16, "min_ram_gb": 256, "min_storage_gb": 2000, "gpu": False, "platform": "gen10_plus"},
        acquired=[]
    ),
    Spec(
        name="pg_replica",
        workload="PostgreSQL Replica",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=400,
        search_queries=[
            "dell r730xd 128gb ram",
            "hp dl380 gen9 128gb",
            "supermicro 2u 128gb nvme"
        ],
        required={"min_cpu_cores": 12, "min_ram_gb": 128, "min_storage_gb": 1000, "gpu": False, "platform": "gen9_plus"},
        acquired=[]
    ),
    Spec(
        name="qdrant_node",
        workload="Qdrant Vector DB Node",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=600,
        search_queries=[
            "dell r730 128gb ram nvme",
            "hp dl380 gen9 128gb nvme",
            "supermicro 1u 128gb nvme"
        ],
        required={"min_cpu_cores": 8, "min_ram_gb": 128, "min_storage_gb": 1000, "gpu": False, "platform": "gen9_plus"},
        acquired=[]
    ),
    Spec(
        name="redis_node",
        workload="Redis Cache / Queue Node",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=300,
        search_queries=[
            "optiplex 7060 micro i5 8th gen 32gb",
            "elitedesk 800 g4 mini 32gb",
            "thinkcentre m720q tiny 32gb"
        ],
        required={"min_cpu_cores": 4, "min_ram_gb": 32, "min_storage_gb": 256, "gpu": False, "platform": "intel_8th_gen"},
        acquired=[]
    ),
    Spec(
        name="anythingllm_worker",
        workload="AnythingLLM Worker",
        nodes_needed=3,
        nodes_acquired=0,
        budget_per_node=500,
        search_queries=[
            "optiplex 7060 micro i7 8th gen 32gb",
            "elitedesk 800 g4 mini i7 32gb",
            "thinkcentre m720q tiny i7 32gb"
        ],
        required={"min_cpu_cores": 6, "min_ram_gb": 32, "min_storage_gb": 512, "gpu": False, "platform": "intel_8th_gen"},
        acquired=[]
    ),
    Spec(
        name="searxng_node",
        workload="SearXNG Search Node",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=400,
        search_queries=[
            "optiplex 7060 micro i5 8th gen 16gb",
            "elitedesk 800 g4 mini 16gb",
            "thinkcentre m720q tiny 16gb"
        ],
        required={"min_cpu_cores": 4, "min_ram_gb": 16, "min_storage_gb": 256, "gpu": False, "platform": "intel_8th_gen"},
        acquired=[]
    ),
    Spec(
        name="comfyui_node",
        workload="ComfyUI / Media Generation",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=1250,
        search_queries=[
            "rtx 3090 24gb workstation",
            "rtx 4090 24gb workstation",
            "tesla a100 40gb"  # stretch
        ],
        required={"min_cpu_cores": 8, "min_ram_gb": 64, "min_storage_gb": 2000, "gpu": "rtx_3090_or_better", "platform": "modern"},
        acquired=[]
    ),
    Spec(
        name="scraper_worker",
        workload="Scraper / Enrichment Worker",
        nodes_needed=8,
        nodes_acquired=0,
        budget_per_node=200,
        search_queries=[
            "optiplex 7060 micro i5 8th gen 16gb",
            "elitedesk 800 g4 mini 16gb",
            "thinkcentre m720q tiny i5-8500t 16gb",
            "dell wyse 5070 i5 16gb"
        ],
        required={"min_cpu_cores": 4, "min_ram_gb": 16, "min_storage_gb": 256, "gpu": False, "platform": "intel_8th_gen"},
        acquired=[]
    ),
    Spec(
        name="monitor_node",
        workload="Monitor / Alerting Node",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=200,
        search_queries=[
            "optiplex 7060 micro i5 8th gen 8gb",
            "elitedesk 800 g4 mini 8gb",
            "thinkcentre m720q tiny 8gb"
        ],
        required={"min_cpu_cores": 2, "min_ram_gb": 8, "min_storage_gb": 128, "gpu": False, "platform": "intel_8th_gen"},
        acquired=[]
    ),
    Spec(
        name="backup_node",
        workload="Backup / Archive Node",
        nodes_needed=4,
        nodes_acquired=0,
        budget_per_node=400,
        search_queries=[
            "dell r720xd 12 bay",
            "hp dl380p gen8 12 bay",
            "supermicro 4u 24 bay",
            "dell r730xd 12 bay"
        ],
        required={"min_cpu_cores": 8, "min_ram_gb": 32, "min_storage_gb": 20000, "gpu": False, "platform": "gen8_plus"},
        acquired=[]
    ),
    Spec(
        name="gpu_cluster",
        workload="GPU Compute Cluster (multi-GPU)",
        nodes_needed=2,
        nodes_acquired=0,
        budget_per_node=3000,
        search_queries=[
            "dual rtx 3090 workstation",
            "quad rtx a6000 server",
            "dell r750xa gpu",
            "hp dl380 gen10 gpu"
        ],
        required={"min_cpu_cores": 16, "min_ram_gb": 128, "min_storage_gb": 2000, "gpu": "multi_gpu", "platform": "gen10_plus"},
        acquired=[]
    )
]

# ── Reporting ────────────────────────────────────────────────────────

def print_status():
    total_needed = sum(s.nodes_needed for s in SPECS)
    total_acquired = sum(s.nodes_acquired for s in SPECS)
    total_budget = sum(s.total_budget for s in SPECS)
    total_spent = sum(s.spent for s in SPECS)
    total_remaining = sum(s.remaining * s.budget_per_node for s in SPECS)

    print("=" * 80)
    print("INFRASTRUCTURE REQUIREMENTS — DEALSDESK PIPELINE")
    print("=" * 80)
    print(f"Total Workloads: {len(SPECS)}")
    print(f"Nodes Needed:    {total_needed}")
    print(f"Nodes Acquired:  {total_acquired}")
    print(f"Nodes Remaining: {total_needed - total_acquired}")
    print(f"Total Budget:    ${total_budget:,}")
    print(f"Total Spent:     ${total_spent:,}")
    print(f"Remaining Budget: ${total_remaining:,}")
    print("=" * 80)
    print(f"{'#':>2} {'Workload':<35} {'Need':>4} {'Got':>4} {'Rem':>4} {'Budget':>8} {'Spent':>8} {'Gap':>8}")
    print("-" * 80)

    for i, s in enumerate(SPECS, 1):
        print(f"{i:>2} {s.workload:<35} {s.nodes_needed:>4} {s.nodes_acquired:>4} {s.remaining:>4} ${s.total_budget:>7,} ${s.spent:>7,} ${s.gap_budget:>7,}")

    print("-" * 80)
    print("\nCRITICAL GAPS (remaining > 0):")
    for s in SPECS:
        if s.remaining > 0:
            print(f"  • {s.workload}: {s.remaining} nodes × ${s.budget_per_node:,} = ${s.remaining * s.budget_per_node:,}")

    # Show acquired hardware
    print("\nACQUIRED HARDWARE:")
    acquired_any = False
    for s in SPECS:
        for a in s.acquired:
            acquired_any = True
            print(f"  • {s.workload}: {a.get('desc', 'unknown')} — ${a.get('price', 0):,}")
    if not acquired_any:
        print("  (none yet)")

    # Source summary
    print("\nSOURCING STATUS:")
    try:
        import psycopg2
        conn = psycopg2.connect(host="localhost", user="successbrian", database="ecosystem_central")
        cur = conn.cursor()
        cur.execute("""
            SELECT gq.status, COUNT(*) as cnt
            FROM grading_queue gq
            JOIN marketplace_listings ml ON gq.listing_id = ml.id
            WHERE ml.scraped_via = 'infra_sourcing'
            GROUP BY gq.status
        """)
        for status, cnt in cur.fetchall():
            print(f"  {status}: {cnt}")
        conn.close()
    except:
        print("  (DB unavailable)")


def print_sourcing_queries():
    """Print all search queries for manual review."""
    print("ALL SOURCING QUERIES (for manual review):")
    print("=" * 80)
    for s in SPECS:
        if s.remaining > 0:
            print(f"\n{s.workload} ({s.name}):")
            for q in s.search_queries:
                print(f"  - {q}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "queries":
        print_sourcing_queries()
    else:
        print_status()