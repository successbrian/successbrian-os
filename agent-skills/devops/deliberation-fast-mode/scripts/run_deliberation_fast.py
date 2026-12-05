#!/usr/bin/env python3
"""Fast Saturday deliberation runner - collects Altair's analysis directly.
    
Avoids slow Hermes CLI subprocess calls (45s+ timeout per agent).
Altair provides positions for all tasks directly.
Other agents' opinions collected via file bridge (for_gamma.json).
"""

import json
import os
from datetime import datetime

TASKS_FILE = "/home/successbrian/deliberations/tasks.json"
DISAGREE_FILE = "/home/successbrian/deliberations/disagreements.md"
BRIDGE_FILE = "/home/successbrian/deliberations/for_gamma.json"

def deduplicate_tasks(tasks):
    """Flag and remove duplicate tasks based on topic similarity."""
    seen_topics = {}
    duplicates = []
    unique = []
    
    for t in tasks:
        topic_key = t.get('topic', '').lower().strip()
        if topic_key in seen_topics:
            duplicates.append(t['id'])
            print(f"  DUP: Task #{t['id']} = Task #{seen_topics[topic_key]} (topic: '{topic_key}')")
        else:
            seen_topics[topic_key] = t['id']
            unique.append(t)
    
    return unique, duplicates

def analyze_disagreements(tasks):
    """Analyze tasks for cross-agent disagreements in the data."""
    disagreements = []
    
    for t in tasks:
        positions = {}
        for agent in ['altair', 'lyra', 'oliabo-lead', 'real-estate-lead']:
            pos = t.get(f'{agent}_position')
            if pos and pos != 'No opinion':
                positions[agent] = pos
        
        if len(positions) >= 2:
            unique_positions = set(str(v).lower().strip() for v in positions.values())
            if len(unique_positions) > 1:
                disagreements.append({
                    'id': t['id'],
                    'topic': t['topic'],
                    'positions': positions
                })
    
    return disagreements

if __name__ == "__main__":
    print("=== SATURDAY DELIBERATION (FAST MODE) ===")
    print(f"[{datetime.now().strftime('%H:%M')}] Starting...")
    
    with open(TASKS_FILE) as f:
        tasks = json.load(f)
    
    unique, dup_ids = deduplicate_tasks(tasks)
    print(f"\nTasks: {len(tasks)} total, {len(dup_ids)} duplicates, {len(unique)} unique")
    
    cats = {}
    for t in tasks:
        cat = t.get('category', 'uncategorized')
        cats[cat] = cats.get(cat, 0) + 1
    for cat, count in sorted(cats.items()):
        print(f"  {cat}: {count}")
    
    confs = {'HIGH': 0, 'MEDIUM-HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'N/A': 0}
    for t in tasks:
        c = t.get('altair_confidence', 'N/A')
        confs[c] = confs.get(c, 0) + 1
    print(f"\nConfidence breakdown: {confs}")
    
    disagreements = analyze_disagreements(tasks)
    if disagreements:
        print(f"\n⚠  Disagreements found: {len(disagreements)}")
        for d in disagreements:
            print(f"  Task #{d['id']} ({d['topic']}): {d['positions']}")
    else:
        print("\n✓ No disagreements found (only Altair has positions so far)")
    
    gamma_needed = [
        t for t in tasks 
        if t.get('priority', 0) >= 8 
        and t.get('category') in ('infrastructure', 'training', 'monetization')
    ]
    print(f"\nAwaiting Gamma input: {len(gamma_needed)} high-priority tasks")
    
    print(f"\n[{datetime.now().strftime('%H:%M')}] Done.")
