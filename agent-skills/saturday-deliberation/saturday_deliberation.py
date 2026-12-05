#!/usr/bin/env python3
"""
saturday_deliberation.py - Main in-process Saturday deliberation runner.

Replaces fragile CLI subprocess calls with in-process agent simulation.
Supports parallel agent execution via delegate_task.

All outputs go to PostgreSQL (ecosystem_central) + Telegram + AnythingLLM in real-time.
No local files written.
"""

import json
import os
import sys
import time
import argparse
import subprocess
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

# Add skill directory to path
SKILL_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SKILL_DIR)

from agent_personas import AGENT_PERSONAS, get_relevant_agents, build_agent_prompt, TASK_TAG_TO_AGENTS
from provider_fallback import call_hermes_with_fallback, get_next_available_provider, PROVIDER_CHAIN
from hardware_state import get_hardware_state, format_for_prompt
from verification_loop import (load_tasks, save_tasks, ensure_resolution_fields,
                               build_disagreements_report, build_gamma_bridge,
                               get_stagnant_tasks, verify_previous_fixes, load_tasks)
from output_delivery import (
    send_telegram, post_to_anythingllm,
    deliver_session_start, deliver_tasks, deliver_disagreements,
    deliver_deep_research, deliver_procurement, deliver_token_accounting,
    deliver_session_complete, deliver_effectiveness_report
)
from deep_research_cycle import (propose_topic, select_weekly_topics, complete_research,
                                 review_previous_week, generate_weekly_review_report,
                                 get_pending_topics, get_week_id, RESEARCH_LOG, RESEARCH_WORKSPACE)
from token_accounting import (record_deliberation_tokens, format_daily_report, format_weekly_report,
                              format_monthly_report, get_daily_summary, get_weekly_summary, get_monthly_summary)
from procurement_planning import (propose_device, propose_model, approve_device, approve_model,
                                  queue_training_job, generate_procurement_report,
                                  get_pending_devices, get_pending_models, get_training_queue)

DRY_RUN = False
PARALLEL_AGENTS = True  # Enable parallel execution via delegate_task

def load_tasks_with_tracking() -> List[Dict[str, Any]]:
    """Load tasks and ensure resolution tracking fields exist."""
    tasks = load_tasks()
    for task in tasks:
        ensure_resolution_fields(task)
    save_tasks(tasks)  # Persist any new fields
    return tasks

def extract_task_tags(task: Dict[str, Any]) -> List[str]:
    """Extract tags from task for agent relevance and hardware injection."""
    tags = []
    category = task.get("category", "").lower()
    topic = task.get("topic", "").lower()
    desc = task.get("description", "").lower()

    if category:
        tags.append(category)

    # Keyword-based tagging
    tag_keywords = {
        "gpu": ["gpu", "rtx", "3060", "4060", "5060", "amd", "nvidia", "vram"],
        "training": ["training", "train", "fine-tune", "gemma", "model", "checkpoint"],
        "hardware": ["hardware", "server", "r730", "r740", "ddr3", "ddr4", "ddr5", "memory", "ram", "cpu", "evo-x2"],
        "thermal": ["thermal", "temp", "cooling", "fan", "heat"],
        "lead-generation": ["lead", "prospect", "scout", "oliabo", "seo"],
        "real-estate": ["real estate", "tax lien", "mobile home", "cash buyer", "deal_calculator"],
        "monetization": ["monetization", "revenue", "arbitrage", "deal flow", "funnel", "systeme.io", "affiliate"],
        "agents": ["agent", "crewai", "a2a", "messaging", "protocol", "fallback"],
        "database": ["database", "postgres", "postgresql", "leads_db", "redis"],
        "scraper": ["scraper", "playwright", "vera", "facebook", "instagram"],
        "email": ["email", "agentmail", "deliverability", "300/day"],
        "cron": ["cron", "watchdog", "scheduler", "deliberation"],
    }

    text = f"{topic} {desc}"
    for tag, keywords in tag_keywords.items():
        if any(kw in text for kw in keywords):
            tags.append(tag)

    return tags

def get_hardware_context_for_task(task: Dict[str, Any]) -> str:
    """Get formatted hardware state relevant to task tags."""
    tags = extract_task_tags(task)
    relevant_tags = [t for t in tags if t in ["gpu", "training", "hardware", "thermal", "database", "scraper", "cron"]]

    if not relevant_tags:
        # Default: always show CPU, RAM, GPU summary
        relevant_tags = ["cpu", "memory", "gpu"]

    hw_state = get_hardware_state(relevant_tags)
    return format_for_prompt(hw_state)

def deliberate_task(task: Dict[str, Any], available_agents: List[str]) -> Dict[str, Any]:
    """Run deliberation for a single task with relevant agents (sequential fallback)."""
    task_id = task.get("id")
    tags = extract_task_tags(task)
    relevant = get_relevant_agents(tags)

    # Filter to available agents
    agents = [a for a in relevant if a in available_agents]
    if not agents:
        agents = ["altair", "meghan-gamma"]  # Always include these two

    hardware_context = get_hardware_context_for_task(task)

    opinions = {}
    provider_used = None

    for agent_key in agents:
        system_prompt, user_prompt = build_agent_prompt(agent_key, task, hardware_context)
        if not system_prompt:
            continue

        # Call provider with fallback
        result = call_hermes_with_fallback(
            prompt=user_prompt,
            system=system_prompt,
            max_tokens=2000,
            temperature=0.7
        )

        if result.get("output"):
            opinions[agent_key] = {
                "position": result["output"][:500],  # Truncate for disagreements.md
                "full_output": result["output"],
                "confidence": extract_confidence(result["output"]),
                "provider": result.get("provider_used"),
                "tokens_in": result.get("tokens_in"),
                "tokens_out": result.get("tokens_out"),
                "cost": result.get("cost")
            }
            provider_used = result.get("provider_used")
        else:
            opinions[agent_key] = {
                "position": "ERROR: No output from provider",
                "confidence": "N/A",
                "error": result.get("error")
            }

        # Brief pause between agents to avoid rate limits
        time.sleep(0.5)

    return {
        "task_id": task_id,
        "topic": task.get("topic"),
        "category": task.get("category"),
        "priority": task.get("priority"),
        "tags": tags,
        "agents_consulted": agents,
        "opinions": opinions,
        "provider_used": provider_used,
        "hardware_context": hardware_context[:200] + "..." if len(hardware_context) > 200 else hardware_context,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def deliberate_task_parallel(task: Dict[str, Any], available_agents: List[str]) -> Dict[str, Any]:
    """
    Run deliberation for a single task with agents in parallel via delegate_task.
    Returns same format as deliberate_task.
    """
    task_id = task.get("id")
    tags = extract_task_tags(task)
    relevant = get_relevant_agents(tags)

    # Filter to available agents
    agents = [a for a in relevant if a in available_agents]
    if not agents:
        agents = ["altair", "meghan-gamma"]

    hardware_context = get_hardware_context_for_task(task)

    # Build agent prompts for parallel execution
    agent_tasks = []
    for agent_key in agents:
        system_prompt, user_prompt = build_agent_prompt(agent_key, task, hardware_context)
        if system_prompt:
            agent_tasks.append({
                "goal": f"Deliberate as {agent_key} on task: {task.get('topic')}",
                "context": f"System prompt: {system_prompt}\n\nUser prompt: {user_prompt}\n\nAgent: {agent_key}\nTask ID: {task_id}\nHardware context: {hardware_context}",
                "toolsets": ["terminal", "file"],  # Minimal toolset for LLM call
            })

    if not agent_tasks:
        return {
            "task_id": task_id,
            "topic": task.get("topic"),
            "category": task.get("category"),
            "priority": task.get("priority"),
            "tags": tags,
            "agents_consulted": [],
            "opinions": {},
            "provider_used": None,
            "hardware_context": hardware_context[:200] + "..." if len(hardware_context) > 200 else hardware_context,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": "No valid agents"
        }

    # Execute agents in parallel
    try:
        from hermes_tools import delegate_task
    except ImportError:
        print("  hermes_tools not available, falling back to sequential")
        return deliberate_task(task, available_agents)

    try:
        results = delegate_task(tasks=agent_tasks)
    except Exception as e:
        print(f"  Parallel execution failed, falling back to sequential: {e}")
        return deliberate_task(task, available_agents)

    # Process results
    opinions = {}
    provider_used = None
    total_tokens_in = 0
    total_tokens_out = 0
    total_cost = 0.0

    for i, result in enumerate(results):
        agent_key = agents[i] if i < len(agents) else f"agent_{i}"
        output = result.get("summary", "") if isinstance(result, dict) else str(result)

        if output and not output.startswith("ERROR"):
            opinions[agent_key] = {
                "position": output[:500],
                "full_output": output,
                "confidence": extract_confidence(output),
                "provider": "parallel_delegation",
                "tokens_in": 0,  # Not tracked in parallel mode
                "tokens_out": 0,
                "cost": 0.0
            }
            provider_used = "parallel_delegation"
        else:
            opinions[agent_key] = {
                "position": f"ERROR: {output}",
                "confidence": "N/A",
                "error": output
            }

    return {
        "task_id": task_id,
        "topic": task.get("topic"),
        "category": task.get("category"),
        "priority": task.get("priority"),
        "tags": tags,
        "agents_consulted": agents,
        "opinions": opinions,
        "provider_used": provider_used,
        "hardware_context": hardware_context[:200] + "..." if len(hardware_context) > 200 else hardware_context,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def run_full_deliberation(tasks: List[Dict[str, Any]],
                           available_agents: List[str] = None,
                           task_ids: List[int] = None,
                           max_tasks: int = None,
                           parallel: bool = None) -> List[Dict[str, Any]]:
    """Run deliberation on all (or selected) tasks. Supports parallel agent execution."""
    if available_agents is None:
        available_agents = list(AGENT_PERSONAS.keys())

    # Default to parallel if enabled in config
    if parallel is None:
        parallel = PARALLEL_AGENTS

    # Filter tasks
    if task_ids:
        tasks = [t for t in tasks if t.get("id") in task_ids]
    elif max_tasks:
        tasks = tasks[:max_tasks]

    # Only pending/stagnant tasks
    tasks = [t for t in tasks if t.get("resolution_status", "pending") in ("pending", "stagnant")]

    results = []

    if parallel and len(tasks) > 1:
        # Run multiple tasks in parallel (each task's agents run in parallel)
        task_subtasks = []
        for task in tasks:
            task_subtasks.append({
                "goal": f"Run full deliberation for task {task.get('id')}: {task.get('topic')}",
                "context": json.dumps({
                    "task": task,
                    "available_agents": available_agents,
                    "parallel_mode": True
                }),
                "toolsets": ["terminal", "file", "skills"],
            })

        try:
            from hermes_tools import delegate_task
        except ImportError:
            print("  hermes_tools not available, falling back to sequential")
            parallel = False

        if parallel:
            try:
                parallel_results = delegate_task(tasks=task_subtasks)
                for i, result in enumerate(parallel_results):
                    if isinstance(result, dict) and "summary" in result:
                        # Parse the result
                        try:
                            parsed = json.loads(result["summary"])
                            results.append(parsed)

                            # Token accounting for parallel result
                            if parsed.get("opinions"):
                                record_deliberation_tokens(
                                    task_id=tasks[i].get('id'),
                                    agent_results=parsed.get('opinions', {}),
                                    week_id=get_week_id()
                                )
                        except:
                            results.append({"task_id": tasks[i].get("id"), "error": "Failed to parse parallel result", "raw": result})
                    else:
                        results.append({"task_id": tasks[i].get("id"), "error": "Invalid parallel result", "raw": result})
            except Exception as e:
                print(f"  Parallel task execution failed: {e}. Falling back to sequential.")
                parallel = False

    if not parallel:
        # Sequential execution
        for i, task in enumerate(tasks):
            print(f"  [{i+1}/{len(tasks)}] Task {task.get('id')}: {task.get('topic', 'Unknown')}...", flush=True)
            result = deliberate_task(task, available_agents)
            results.append(result)

            # Token accounting for this deliberation
            record_deliberation_tokens(
                task_id=task.get('id'),
                agent_results=result.get('opinions', {}),
                week_id=get_week_id()
            )

            # Update task with latest opinion summary
            if result.get("opinions"):
                first_opinion = list(result["opinions"].values())[0]
                task["last_opinion"] = first_opinion.get("position", "")[:200]
                task["last_deliberation"] = result["timestamp"]

    return results


def extract_confidence(output: str) -> str:
    """Extract confidence from agent output."""
    output_lower = output.lower()
    if "confidence: high" in output_lower:
        return "HIGH"
    elif "confidence: medium-high" in output_lower or "confidence: medium high" in output_lower:
        return "MEDIUM-HIGH"
    elif "confidence: medium" in output_lower:
        return "MEDIUM"
    elif "confidence: low" in output_lower:
        return "LOW"
    # Look for CONFIDENCE: pattern
    import re
    match = re.search(r'confidence[:\\s]+(\\w+)', output_lower)
    if match:
        return match.group(1).upper()
    return "MEDIUM"


def main():
    global DRY_RUN

    parser = argparse.ArgumentParser(description="Saturday Deliberation Runner")
    parser.add_argument("--dry-run", action="store_true", help="Run without saving changes")
    parser.add_argument("--task-ids", type=str, help="Comma-separated task IDs to process")
    parser.add_argument("--max-tasks", type=int, help="Max tasks to process")
    parser.add_argument("--agents", type=str, help="Comma-separated agent keys to use")
    parser.add_argument("--verify", action="store_true", help="Run verification loop only")
    parser.add_argument("--retire-stale-crons", action="store_true", help="Retire stale training crons")
    args = parser.parse_args()

    DRY_RUN = args.dry_run

    if args.verify:
        result = verify_previous_fixes()
        print(json.dumps(result, indent=2))
        return

    if args.retire_stale_crons:
        retire_stale_training_crons()
        return

    print(f"=== Saturday Deliberation Started: {datetime.now(timezone.utc).isoformat()} ===")

    # Load tasks with tracking
    tasks = load_tasks()
    print(f"Loaded {len(tasks)} tasks")

    # Show provider status
    provider = get_next_available_provider()
    print(f"Primary provider: {provider.name if provider else 'NONE AVAILABLE'}")

    # Check stagnant tasks
    stagnant = get_stagnant_tasks()
    if stagnant:
        print(f"⚠️  {len(stagnant)} stagnant tasks (>14 days):")
        for t in stagnant:
            print(f"   Task {t['id']}: {t.get('topic', 'Unknown')}")

    # Parse agent filter
    available_agents = None
    if args.agents:
        available_agents = [a.strip() for a in args.agents.split(",")]

    # Parse task IDs
    task_ids = None
    if args.task_ids:
        task_ids = [int(x.strip()) for x in args.task_ids.split(",")]

    # Start deliberation session (PostgreSQL)
    week_id = get_week_id()
    provider_name = provider.name if provider else "unknown"
    fallback_chain = [p.name for p in PROVIDER_CHAIN] if provider else []
    hardware_summary = get_hardware_state(["cpu", "memory", "gpu"])

    if not DRY_RUN:
        session_id = deliver_session_start(week_id, provider_name, fallback_chain, hardware_summary)
        print(f"Started deliberation session: {session_id} (week {week_id})")
    else:
        session_id = None
        print("[DRY RUN] Would start deliberation session")

    # Run deliberation
    results = run_full_deliberation(
        tasks,
        available_agents=available_agents,
        task_ids=task_ids,
        max_tasks=args.max_tasks
    )

    print(f"\nCompleted {len(results)} tasks")

    # Deliver tasks to PostgreSQL + Telegram + AnythingLLM (real-time)
    if not DRY_RUN and session_id:
        deliver_tasks(session_id, results, week_id)
        print("Delivered tasks to PostgreSQL + Telegram + AnythingLLM")
    else:
        print("[DRY RUN] Would deliver tasks")

    # Extract and deliver disagreements
    disagreements = []
    for r in results:
        opinions = r.get("opinions", {})
        if len(opinions) > 1:
            # Check for actual disagreement
            positions = {}
            for agent, op in opinions.items():
                positions[agent] = {
                    "position": op.get("position", ""),
                    "confidence": op.get("confidence", "MEDIUM")
                }
            # If more than one unique position, it's a disagreement
            unique_positions = set(op.get("position", "")[:100] for op in opinions.values())
            if len(unique_positions) > 1:
                disagreements.append({
                    "task_id": r.get("task_id"),
                    "topic": r.get("topic", "Unknown"),
                    "category": r.get("category", "unknown"),
                    "agent_positions": positions,
                    "severity": "high" if len(unique_positions) > 2 else "medium",
                    "suggested_resolution": "Human review needed - conflicting agent positions"
                })

    if disagreements:
        if not DRY_RUN and session_id:
            deliver_disagreements(session_id, disagreements, week_id)
            print(f"Delivered {len(disagreements)} disagreements to PostgreSQL + Telegram + AnythingLLM")
        else:
            print(f"[DRY RUN] Would deliver {len(disagreements)} disagreements")
    else:
        print("No disagreements found")

    # Deep Research Cycle - Weekly Review
    print("\n=== DEEP RESEARCH CYCLE ===")
    current_week = get_week_id()
    if not DRY_RUN:
        # Review prior week's research
        review = review_previous_week(current_week)
        print(f"Prior week review: {review.get('review_summary', 'No prior research')}")

        # Gold discoveries from review
        gold = review.get('gold_discoveries', [])
        if gold:
            print(f"Gold discoveries: {len(gold)}")
            for g in gold:
                print(f"  💰 {g[:80]}")
        else:
            print("No gold discoveries this week")

        # Propose new topics for this week
        pending = get_pending_topics()
        print(f"Pending research topics: {len(pending)}")

        # Deliver deep research topics
        if session_id:
            deep_research_topics = []
            for t in pending:
                deep_research_topics.append({
                    "topic_id": t.id,
                    "title": t.title,
                    "description": t.description,
                    "proposed_by": "deliberation",
                    "status": "proposed",
                    "selected_week": current_week,
                    "assigned_agent": None,
                    "gold_discoveries": [],
                    "knowledge_gaps_filled": [],
                    "new_questions_raised": [],
                    "usefulness_score": None,
                    "notes": ""
                })
            deliver_deep_research(session_id, deep_research_topics, current_week)
            print("Delivered deep research topics to PostgreSQL + Telegram + AnythingLLM")
    else:
        print("[DRY RUN] Would run deep research cycle")

    # Procurement Planning Report
    print("\n=== PROCUREMENT PLANNING ===")
    procurement_report = generate_procurement_report()
    print(procurement_report[:500] + "..." if len(procurement_report) > 500 else procurement_report)

    if not DRY_RUN and session_id:
        # Extract procurement items from report and deliver
        pending_devices = get_pending_devices()
        pending_models = get_pending_models()
        training_queue = get_training_queue()

        procurement_items = []
        for d in pending_devices:
            procurement_items.append({
                "item_type": "device",
                "item_name": d.name,
                "specs": {"priority": d.priority, "notes": d.notes, "source_task": d.purpose},
                "estimated_cost_usd": d.estimated_cost,
                "priority": d.priority,
                "status": "proposed",
                "notes": d.notes
            })
        for m in pending_models:
            procurement_items.append({
                "item_type": "model",
                "item_name": m.name,
                "specs": {"priority": m.training_priority, "use_case": m.purpose, "source_task": m.purpose},
                "estimated_cost_usd": m.estimated_cost if hasattr(m, 'estimated_cost') else 0,
                "priority": m.training_priority,
                "status": "proposed",
                "notes": m.purpose
            })
        for t in training_queue:
            procurement_items.append({
                "item_type": "training_job",
                "item_name": f"Train {t.model_plan_id} on {t.dataset}",
                "specs": {"gpu_type": t.gpu_type, "gpu_count": 1, "estimated_hours": t.gpu_hours_estimate, "priority": t.priority},
                "estimated_cost_usd": 0,  # Training jobs don't have direct cost in this model
                "priority": t.priority,
                "status": "proposed",
                "notes": t.notes
            })

        if procurement_items:
            deliver_procurement(session_id, procurement_items, week_id)
            print("Delivered procurement items to PostgreSQL + Telegram")

    # Token Accounting Summary
    print("\n=== TOKEN ACCOUNTING ===")
    daily_report = format_daily_report()
    weekly_report = format_weekly_report()
    monthly_report = format_monthly_report()

    # Compute token totals (needed for both accounting and effectiveness)
    total_tokens_in = sum(
        sum(op.get("tokens_in", 0) for op in r.get("opinions", {}).values())
        for r in results
    )
    total_tokens_out = sum(
        sum(op.get("tokens_out", 0) for op in r.get("opinions", {}).values())
        for r in results
    )
    total_cost = sum(
        sum(op.get("cost", 0.0) for op in r.get("opinions", {}).values())
        for r in results
    )

    if not DRY_RUN:
        # Get summary from token accounting
        daily_summary = get_daily_summary()
        weekly_summary = get_weekly_summary()
        monthly_summary = get_monthly_summary()

        # Deliver token accounting for this session
        if session_id:
            deliver_token_accounting(session_id, {
                "agent_key": "deliberation_session",
                "provider": provider_name,
                "tokens_in": total_tokens_in,
                "tokens_out": total_tokens_out,
                "cost_usd": total_cost,
                "model": "nemotron-3-ultra",
                "task_id": None
            }, week_id)

        print(daily_report)
    else:
        print("[DRY RUN] Would deliver token accounting")

    # Session Complete - Effectiveness Metrics
    if not DRY_RUN and session_id:
        tasks_count = len(results)
        disagreements_count = len(disagreements)
        research_count = len(get_pending_topics())
        consensus_tasks = sum(1 for r in results if len(set(
            op.get("position", "")[:100] for op in r.get("opinions", {}).values()
        )) <= 1)
        consensus_rate = (consensus_tasks / tasks_count * 100) if tasks_count > 0 else 0

        effectiveness = {
            "tasks_per_session": tasks_count,
            "consensus_rate": consensus_rate,
            "disagreements_per_task": disagreements_count / tasks_count if tasks_count > 0 else 0,
            "disagreement_resolution_rate": 0,  # Will be computed later
            "cost_per_task": total_cost / tasks_count if tasks_count > 0 else 0,
        }

        deliver_session_complete(
            session_id, week_id,
            tasks_count, disagreements_count, research_count,
            total_tokens_in, total_tokens_out, total_cost,
            effectiveness
        )
        print(f"\nSession complete. Effectiveness metrics recorded to PostgreSQL.")

        # Generate and deliver weekly effectiveness report
        deliver_effectiveness_report(week_id)
        print("Weekly effectiveness report delivered.")

    # Summary
    print("\n=== SUMMARY ===")
    for r in results:
        opinions = r.get("opinions", {})
        if len(opinions) > 1:
            positions = set()
            for agent, op in opinions.items():
                pos = op.get("position", "")[:60]
                conf = op.get("confidence", "?")
                positions.add(f"{agent}({conf}): {pos}")
            if len(positions) > 1:
                print(f"  ⚠️  Task {r['task_id']} DISAGREEMENT:")
                for p in positions:
                    print(f"     {p}")
            else:
                print(f"  ✓ Task {r['task_id']}: Consensus")
        elif opinions:
            agent = list(opinions.keys())[0]
            print(f"  ✓ Task {r['task_id']}: {agent} only")
        else:
            print(f"  ✗ Task {r['task_id']}: NO OPINIONS")

    print(f"\n=== Deliberation Complete: {datetime.now(timezone.utc).isoformat()} ===")


def retire_stale_training_crons():
    """Disable altair-training-watchdog and altair-training-status crons."""
    print("Retiring stale training crons...")

    stale_crons = [
        "altair-training-watchdog",
        "altair-training-status",
    ]

    for cron_name in stale_crons:
        try:
            result = subprocess.run(["hermes", "cron", "pause", cron_name], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"  ✓ Paused: {cron_name}")
            else:
                print(f"  ✗ Failed to pause {cron_name}: {result.stderr}")
        except Exception as e:
            print(f"  ✗ Error pausing {cron_name}: {e}")

    # Also try to remove if pause doesn't work
    for cron_name in stale_crons:
        try:
            result = subprocess.run(["hermes", "cron", "remove", cron_name], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"  ✓ Removed: {cron_name}")
        except Exception:
            pass


if __name__ == "__main__":
    import subprocess
    main()