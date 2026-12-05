import sys
sys.path.insert(0, '.')
from deliberation_store import get_conn, save_deliberation_task

session_id = 8
conn = get_conn()

tasks = [
    (3, "GPU strategy - RTX 3060 12GB x4 on PCIe 3.0 vs upgrade to PCIe 5.0 platform",
     "infrastructure", ["infrastructure", "hardware"], True,
     {"position": "Keep 4x RTX 3060 12GB; training retired, inference only", "confidence": "95%", "consensus": True}),
    (4, "Memory inflation hedge - DDR4/DDR5 pricing trajectory, memflation",
     "infrastructure", ["infrastructure", "procurement"], True,
     {"position": "Aggressive DDR5 procurement via EVO-X2/M6 Ultra bundles", "confidence": "90%", "consensus": True}),
    (5, "Training pipeline retirement post-mortem - train_altair_brain retired Jul 12",
     "training", ["training", "monetization"], True,
     {"position": "Retirement validated; freed 80 CPU/17GB RAM; no model-attributed revenue", "confidence": "95%", "consensus": True}),
    (6, "Which 30 models to keep/archive - train_altair_brain 30 adapters",
     "training", ["training", "monetization"], True,
     {"position": "Archive all 30, serve only altair-brain-v1 final adapter", "confidence": "95%", "consensus": True}),
    (7, "Unsloth/Qwen/Gemma architecture choice for next training",
     "training", ["training", "monetization"], False,
     {"position": "Lyra/Gamma: HOLD/DEFER; Assist-1/2: Upgrade to r=32 Qwen 3 14B", "confidence": "80%", "consensus": False}),
    (8, "Deal flow velocity instrumentation - deals/week, Buy Score pass rate, days-to-flip",
     "monetization", ["monetization", "verification"], True,
     {"position": "Critical gap - velocity instrumentation is #1 blocker for all 5 revenue streams", "confidence": "95%", "consensus": True}),
    (9, "Revenue ops architecture - Meghan-Assist-1, Assist-2, DealsDesk roles",
     "monetization", ["monetization", "verification"], True,
     {"position": "DealsDesk emits events -> Assist-1 post-acquisition -> Assist-2 measures -> Gamma gets P&L", "confidence": "95%", "consensus": True}),
    (10, "Scout consolidation - Oliabo-Fresno, Edina holehe, MSV scrapers",
     "prospecting", ["prospecting", "verification"], True,
     {"position": "RE-ARCHITECT - holehe monopoly, 0 MSV, SearXNG deadlock", "confidence": "93%", "consensus": True}),
    (11, "Content funnel 70% non-operational - Medium->Substack->Telegram->Affiliate broken",
     "monetization", ["monetization", "content"], True,
     {"position": "Blog Specialist not deployed = root cause", "confidence": "95%", "consensus": True}),
    (12, "Affiliate intelligence monitoring - MunchEye 615 launches, WarriorPlus, JVZoo, ClickBank",
     "monetization", ["monetization", "verification"], True,
     {"position": "Deploy affiliate intelligence pipeline with automated vetting", "confidence": "90%", "consensus": True}),
    (13, "Lead-to-close attribution - 11 cash buyers found, zero outreach automation",
     "monetization", ["monetization", "verification"], True,
     {"position": "Build automated matching + outreach for 11 cash buyers", "confidence": "90%", "consensus": True}),
    (14, "Content distribution automation - Blog Specialist offline, DeepSeek 402 error killing SEO",
     "monetization", ["monetization", "content"], True,
     {"position": "DeepSeek API 402 Insufficient Balance = root cause blocking SEO + Blog Specialist", "confidence": "95%", "consensus": True}),
    (15, "K11 fleet health monitoring - 2x Xeon E5-2650 v2, 128GB DDR4, 4x RTX 3060",
     "infrastructure", ["infrastructure", "monitoring"], True,
     {"position": "Deploy lyra_fleet_health.py cron + Lyra watchdog integration", "confidence": "90%", "consensus": True}),
    (16, "Night shift architecture - Lyra 2am/5am, Blog Specialist 2-5am, SEO 3am/4am",
     "infrastructure", ["infrastructure", "monitoring"], True,
     {"position": "DeepSeek 402 = root cause for broken content/SEO pipeline; unified Redis scheduler needed", "confidence": "95%", "consensus": True}),
    (17, "Kilo Gateway model selection for 9 agents - free tier vs paid routing",
     "infrastructure", ["infrastructure", "agents", "monitoring"], True,
     {"position": "Tiered routing: Tier A (paid Nemotron 3 Ultra): altair, meghan-gamma, dealsdesk; Tier B (free): batch agents", "confidence": "85%", "consensus": True}),
    (18, "Redis message architecture - Hotline replacement for A2A, outbound list + per-agent inboxes",
     "infrastructure", ["infrastructure", "redis", "monitoring"], True,
     {"position": "Fork successbrian-svc to hotline-svc with token-bucket rate limiter + PG outbox table", "confidence": "92%", "consensus": True}),
    (19, "AnythingLLM knowledge freshness - 11 workspaces, 189 docs, 94.7% orphan rate, dual-DB confusion",
     "infrastructure", ["infrastructure", "monitoring", "verification"], True,
     {"position": "Create automated audit cron + freshness scoring + fix HTTP auth + orphan reconciliation", "confidence": "98%", "consensus": True}),
    (20, "Agent health monitoring - 9 agents, status check-in, heartbeat alerts, stalled detection",
     "infrastructure", ["infrastructure", "monitoring", "verification"], True,
     {"position": "60% complete - missing Telegram alerts, stalled detection, systemd services for 8/9 agents", "confidence": "85%", "consensus": True}),
    (21, "Procurement timeline - DDR5 R7625 90-day vs GPU node 30-day vs M6/EVO-X2 bundles",
     "infrastructure", ["procurement", "infrastructure", "training"], False,
     {"position": "Lyra: DEFER DDR5, APPROVE GPU node ($2-3K), BUY R740xd DDR4 now ($899); Altair/Gamma: Buy DDR5 now", "confidence": "85%", "consensus": False}),
    (22, "Training queue prioritization - 0 active jobs, candidates: DealsDesk Buy Score, Oliabo, Blog",
     "training", ["training", "monetization", "verification"], True,
     {"position": "FREEZE queue until GPU node deployed + revenue attribution built; only DealsDesk Buy Score qualifies if >60% A/B", "confidence": "95%", "consensus": True}),
    (23, "Model selection framework - Unsloth 4-bit QLoRA vs Qwen 3 / Gemma 5 / Llama 4",
     "training", ["training", "monetization"], True,
     {"position": "Defer model switch; build revenue-tied eval framework first (500+ labeled examples per use case)", "confidence": "85%", "consensus": True}),
    (24, "Weekly review cadence - Saturday 8am-12pm, 3 execution queues (Gamma/Lyra/Altair)",
     "infrastructure", ["infrastructure", "verification"], True,
     {"position": "Build Weekly Review module at 11:30-12 CT producing 3 queues + artifact", "confidence": "85%", "consensus": True}),
    (25, "Effectiveness metrics - deliberation_effectiveness table, consensus_rate bug, trend alerts",
     "infrastructure", ["infrastructure", "verification"], True,
     {"position": "Fix consensus_rate NULL bug; wire compute_weekly_effectiveness into deliberation completion", "confidence": "85%", "consensus": True}),
    (26, "Action item tracking - structured extraction from disagreements/gold/procurement",
     "infrastructure", ["infrastructure", "verification"], True,
     {"position": "Build action_item_extraction.py module with deliberation_action_items table + weekly rollover", "confidence": "90%", "consensus": True}),
]

for task_id, topic, category, tags, consensus, result_json in tasks:
    save_deliberation_task(
        session_id=session_id,
        task_id=task_id,
        topic=topic,
        category=category,
        tags=tags,
        agents=[],
        result_json=result_json
    )
    print(f"Task {task_id} saved, consensus={consensus}")

# Update session
cur = conn.cursor()
cur.execute("UPDATE deliberation_sessions SET total_tokens_estimate = 800000, status = 'completed', completed_at = NOW() WHERE session_id = %s", (session_id,))
conn.commit()
print("All 26 tasks saved!")