#!/usr/bin/env python3
"""
verification_loop.py - Did-It-Work tracking for Saturday deliberations.

Adds resolution tracking fields to tasks.json and manages disagreements.md
with week-over-week resolution status.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum

TASKS_FILE = "/home/successbrian/deliberations/tasks.json"
DISAGREEMENTS_FILE = "/home/successbrian/deliberations/disagreements.md"
GAMMA_FILE = "/home/successbrian/deliberations/for_gamma.json"

class ResolutionStatus(Enum):
    PENDING = "pending"
    RESOLVED = "resolved"
    STAGNANT = "stagnant"      # > 2 weeks no resolution
    SUPERSEDED = "superseded"  # New task makes this obsolete
    DEFERRED = "deferred"      # Explicitly parked

@dataclass
class ResolutionTracking:
    resolution_status: str = ResolutionStatus.PENDING.value
    resolved_at: Optional[str] = None
    resolution_notes: str = ""
    verification_notes: str = ""
    last_reviewed: Optional[str] = None
    stagnant_since: Optional[str] = None

def load_tasks() -> List[Dict[str, Any]]:
    """Load tasks.json, handling both old and new formats."""
    if not os.path.exists(TASKS_FILE):
        return []
    
    with open(TASKS_FILE, 'r') as f:
        data = json.load(f)
    
    # Handle both array and {"tasks": [...]} formats
    if isinstance(data, dict) and "tasks" in data:
        return data["tasks"]
    elif isinstance(data, list):
        return data
    return []

def save_tasks(tasks: List[Dict[str, Any]]) -> None:
    """Save tasks.json with resolution tracking fields."""
    # Backup first
    if os.path.exists(TASKS_FILE):
        os.rename(TASKS_FILE, TASKS_FILE + f".bak.{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)

def ensure_resolution_fields(task: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure task has all resolution tracking fields."""
    tracking = ResolutionTracking()
    
    # Migrate existing fields if present
    for field in ["resolution_status", "resolved_at", "resolution_notes", "verification_notes", "last_reviewed", "stagnant_since"]:
        if field in task:
            setattr(tracking, field, task[field])
    
    # Set last_reviewed to now if not set
    if not tracking.last_reviewed:
        tracking.last_reviewed = datetime.now().isoformat()
    
    # Check for stagnation (> 14 days pending)
    if tracking.resolution_status == ResolutionStatus.PENDING.value:
        if tracking.last_reviewed:
            try:
                last = datetime.fromisoformat(tracking.last_reviewed.replace('Z', '+00:00'))
                if datetime.now() - last > timedelta(days=14):
                    tracking.resolution_status = ResolutionStatus.STAGNANT.value
                    tracking.stagnant_since = tracking.last_reviewed
            except Exception:
                pass
    
    # Merge back
    for field in ["resolution_status", "resolved_at", "resolution_notes", "verification_notes", "last_reviewed", "stagnant_since"]:
        task[field] = getattr(tracking, field)
    
    return task

def update_task_resolution(task_id: int, status: ResolutionStatus, notes: str = "", verification: str = "") -> bool:
    """Update resolution status for a task."""
    tasks = load_tasks()
    for task in tasks:
        if task.get("id") == task_id:
            task["resolution_status"] = status.value
            task["last_reviewed"] = datetime.now().isoformat()
            if status == ResolutionStatus.RESOLVED:
                task["resolved_at"] = datetime.now().isoformat()
                task["resolution_notes"] = notes
            if verification:
                task["verification_notes"] = verification
            save_tasks(tasks)
            return True
    return False

def get_stagnant_tasks(days: int = 14) -> List[Dict[str, Any]]:
    """Get tasks stagnant for more than N days."""
    tasks = load_tasks()
    stagnant = []
    cutoff = datetime.now() - timedelta(days=days)
    
    for task in tasks:
        status = task.get("resolution_status", ResolutionStatus.PENDING.value)
        if status == ResolutionStatus.STAGNANT.value:
            stagnant.append(task)
        elif status == ResolutionStatus.PENDING.value:
            last = task.get("last_reviewed")
            if last:
                try:
                    last_dt = datetime.fromisoformat(last.replace('Z', '+00:00'))
                    if last_dt < cutoff:
                        task["resolution_status"] = ResolutionStatus.STAGNANT.value
                        task["stagnant_since"] = last
                        stagnant.append(task)
                except Exception:
                    pass
    
    # Save any status changes
    if stagnant:
        save_tasks(tasks)
    
    return stagnant

def load_disagreements() -> str:
    """Load existing disagreements.md content."""
    if os.path.exists(DISAGREEMENTS_FILE):
        with open(DISAGREEMENTS_FILE, 'r') as f:
            return f.read()
    return ""

def save_disagreements(content: str) -> None:
    """Save disagreements.md with verification section."""
    with open(DISAGREEMENTS_FILE, 'w') as f:
        f.write(content)

def build_disagreements_report(tasks: List[Dict[str, Any]], 
                               deliberation_results: List[Dict[str, Any]]) -> str:
    """Build updated disagreements.md with verification tracking."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    lines = [
        f"# Saturday Deliberation Report",
        f"Generated: {now}",
        f"",
        f"## Status",
    ]
    
    # Summary stats
    total = len(tasks)
    reviewed = sum(1 for t in tasks if t.get("resolution_status") != ResolutionStatus.PENDING.value)
    resolved = sum(1 for t in tasks if t.get("resolution_status") == ResolutionStatus.RESOLVED.value)
    stagnant = sum(1 for t in tasks if t.get("resolution_status") == ResolutionStatus.STAGNANT.value)
    pending = sum(1 for t in tasks if t.get("resolution_status") == ResolutionStatus.PENDING.value)
    
    lines.extend([
        f"- Total tasks: {total}",
        f"- Resolved: {resolved}",
        f"- Pending: {pending}",
        f"- Stagnant (>14 days): {stagnant}",
        f"- Superseded: {sum(1 for t in tasks if t.get('resolution_status') == ResolutionStatus.SUPERSEDED.value)}",
        f"- Deferred: {sum(1 for t in tasks if t.get('resolution_status') == ResolutionStatus.DEFERRED.value)}",
        f"",
    ])
    
    # Disagreements from this round
    lines.append("## This Round - Agent Disagreements")
    lines.append("")
    
    disagreements_found = False
    for result in deliberation_results:
        task_id = result.get("task_id")
        opinions = result.get("opinions", {})
        
        if not opinions:
            continue
            
        # Find positions with different confidence or stance
        positions = {}
        for agent, opinion in opinions.items():
            key = (opinion.get("position", ""), opinion.get("confidence", ""))
            if key not in positions:
                positions[key] = []
            positions[key].append(agent)
        
        if len(positions) > 1:
            disagreements_found = True
            task = next((t for t in tasks if t.get("id") == task_id), {})
            lines.append(f"### Task {task_id}: {task.get('topic', 'Unknown')} [P{task.get('priority', '?')}]")
            lines.append("")
            
            for (position, confidence), agents in positions.items():
                agent_list = ", ".join(agents)
                lines.append(f"**{agent_list}** ({confidence}): {position}")
                lines.append("")
    
    if not disagreements_found:
        lines.append("*No disagreements this round.*")
        lines.append("")
    
    # Resolution tracking
    lines.append("## Resolution Tracking (Week-over-Week)")
    lines.append("")
    
    # Resolved this week
    newly_resolved = [t for t in tasks if t.get("resolved_at") and 
                      t.get("resolution_status") == ResolutionStatus.RESOLVED.value]
    if newly_resolved:
        lines.append("### ✅ Resolved This Week")
        lines.append("")
        for t in newly_resolved:
            lines.append(f"- **Task {t['id']}** ({t.get('topic', 'Unknown')}): {t.get('resolution_notes', 'Resolved')}")
            if t.get("verification_notes"):
                lines.append(f"  *Verification:* {t['verification_notes']}")
            lines.append("")
    
    # Stagnant
    stagnant_tasks = [t for t in tasks if t.get("resolution_status") == ResolutionStatus.STAGNANT.value]
    if stagnant_tasks:
        lines.append("### ⚠️ Stagnant (>14 days, no resolution)")
        lines.append("")
        for t in stagnant_tasks:
            lines.append(f"- **Task {t['id']}** ({t.get('topic', 'Unknown')}) — Last reviewed: {t.get('last_reviewed', 'unknown')}")
            if t.get("stagnant_since"):
                lines.append(f"  *Stagnant since:* {t['stagnant_since']}")
            lines.append("")
    
    # Pending
    pending_tasks = [t for t in tasks if t.get("resolution_status") == ResolutionStatus.PENDING.value]
    if pending_tasks:
        lines.append("### ⏳ Pending Resolution")
        lines.append("")
        for t in pending_tasks:
            lines.append(f"- **Task {t['id']}** ({t.get('topic', 'Unknown')}) [P{t.get('priority', '?')}]")
            lines.append("")
    
    # Superseded/Deferred
    for status in [ResolutionStatus.SUPERSEDED, ResolutionStatus.DEFERRED]:
        items = [t for t in tasks if t.get("resolution_status") == status.value]
        if items:
            lines.append(f"### {status.value.title()}")
            lines.append("")
            for t in items:
                lines.append(f"- **Task {t['id']}** ({t.get('topic', 'Unknown')}): {t.get('resolution_notes', 'N/A')}")
            lines.append("")
    
    return "\n".join(lines)

def build_gamma_bridge(tasks: List[Dict[str, Any]], 
                       deliberation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Build for_gamma.json for cross-node sync."""
    now = datetime.now().isoformat()
    
    # Only send tasks needing Gamma input (high priority, unresolved, or flagged)
    gamma_tasks = []
    for task in tasks:
        if task.get("resolution_status") in (ResolutionStatus.PENDING.value, ResolutionStatus.STAGNANT.value):
            priority = task.get("priority", 5)
            if priority >= 8:  # P8+
                gamma_tasks.append({
                    "id": task["id"],
                    "topic": task["topic"],
                    "description": task["description"],
                    "priority": priority,
                    "category": task.get("category", "unknown"),
                    "local_opinions": get_opinions_for_task(task["id"], deliberation_results),
                    "needs_gamma_input": True,
                    "sent_at": now
                })
    
    return {
        "generated_at": now,
        "source_node": "K11-Alpha",
        "tasks_for_gamma": gamma_tasks,
        "total_tasks": len(tasks),
        "pending_gamma": len(gamma_tasks)
    }

def get_opinions_for_task(task_id: int, deliberation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Extract opinions for a task from deliberation results."""
    for result in deliberation_results:
        if result.get("task_id") == task_id:
            return result.get("opinions", {})
    return {}

def verify_previous_fixes() -> Dict[str, Any]:
    """Check if previously resolved tasks still hold (Did-It-Work loop)."""
    tasks = load_tasks()
    verified = []
    regressed = []
    
    for task in tasks:
        if task.get("resolution_status") == ResolutionStatus.RESOLVED.value:
            # This is where we'd add actual verification logic
            # For now, just mark as needing verification
            if not task.get("verification_notes"):
                verified.append({
                    "task_id": task["id"],
                    "topic": task["topic"],
                    "needs_verification": True
                })
    
    return {
        "verified_count": len(verified) - len(regressed),
        "needs_verification": verified,
        "regressed": regressed,
        "checked_at": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "check-stagnant":
        stagnant = get_stagnant_tasks()
        print(f"Stagnant tasks: {len(stagnant)}")
        for t in stagnant:
            print(f"  Task {t['id']}: {t.get('topic', 'Unknown')}")
    elif len(sys.argv) > 1 and sys.argv[1] == "verify":
        result = verify_previous_fixes()
        print(json.dumps(result, indent=2))