#!/usr/bin/env python3
"""
Serendipity Scheduler — Runs every HOUR via cron.
Two modes:
- DEEP (every 4 hours at :00): Priority >= 6, limit 3, full 4-round dig
- SHALLOW (every hour at :00): Priority >= 4, limit 2, 2-round dig (verify + angle)
Tracks both daily to compare intel quality.
"""
import json
import subprocess
import sys
from datetime import datetime

# Add scripts to path
sys.path.insert(0, "/home/successbrian/scripts")
from serendipity_capture import get_pending_captures, create_dig, mark_capture_queued


def launch_round(dig_id: int, round_number: int):
    """Launch a dig round via delegation (A2A) or cron chain."""
    print(f"[scheduler] Would launch Round {round_number} for dig #{dig_id}")
    # TODO: delegate_task to mini_deep_dig_runner with round_number


def get_dig_mode() -> str:
    """Determine dig mode based on current hour."""
    hour = datetime.now().hour
    # Deep dig at 0, 4, 8, 12, 16, 20
    if hour % 4 == 0:
        return "deep"
    return "shallow"


def get_dig_params(mode: str) -> dict:
    """Get parameters for the dig mode."""
    if mode == "deep":
        return {
            "min_priority": 6,
            "limit": 3,
            "rounds_planned": 4,
            "label": "DEEP"
        }
    else:
        return {
            "min_priority": 4,
            "limit": 2,
            "rounds_planned": 2,
            "label": "SHALLOW"
        }


def run_scheduler():
    mode = get_dig_mode()
    params = get_dig_params(mode)
    
    print(f"[{datetime.now()}] Serendipity scheduler starting... MODE={params['label']}")
    
    # 1. Get pending captures
    captures = get_pending_captures(min_priority=params["min_priority"], limit=params["limit"])
    
    if not captures:
        print(f"[scheduler] No pending captures with priority >= {params['min_priority']}")
        return
    
    print(f"[scheduler] Found {len(captures)} captures to process ({params['label']} mode)")
    
    for cap in captures:
        capture_id = cap['id']
        print(f"[scheduler] Processing capture #{capture_id}: {cap['side_finding_title'][:60]}... (priority={cap['priority']})")
        
        # 2. Mark as queued
        if not mark_capture_queued(capture_id):
            print(f"[scheduler] Failed to mark capture #{capture_id} as queued, skipping")
            continue
        
        # 3. Create dig record with mode
        dig_id = create_dig(capture_id, cap['side_finding_title'], mode=mode, rounds_planned=params["rounds_planned"])
        if not dig_id:
            print(f"[scheduler] Failed to create dig for capture #{capture_id}")
            continue
        
        # 4. Launch Round 1
        launch_round(dig_id, 1)
        
        print(f"[scheduler] Dig #{dig_id} created ({params['label']}) and Round 1 launched for capture #{capture_id}")


if __name__ == "__main__":
    run_scheduler()