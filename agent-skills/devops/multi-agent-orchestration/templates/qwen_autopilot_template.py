#!/usr/bin/env python3
"""
Template: qwen autopilot pattern for repetitive task processing
Usage: Adapt for any repetitive task that needs LLM processing
"""

import subprocess
import json
import os

def submit_qwen_task(description, data_json, task_type="qwen2.5_task"):
    """Submit a task to the Qwen task classifier."""
    script_path = os.path.expanduser("~/scripts/task_classifier.py")
    result = subprocess.run(
        ["python3", script_path, description, data_json],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)

def process_tasks_from_db(query, task_mapper):
    """Generic pattern: fetch tasks from DB, map to Qwen tasks."""
    # Run query
    db_result = subprocess.run(
        ["psql", "-d", "people_unified", "-t", "-A", "-c", query],
        capture_output=True, text=True
    )
    
    for line in db_result.stdout.strip().split('\n'):
        if line:
            # Map result to Qwen task
            task_info = task_mapper(line)
            submit_qwen_task(task_info['desc'], json.dumps(task_info['data']))

# Example: MSV lead scoring
if __name__ == "__main__":
    query = """
    SELECT id, first_name, last_name, city, state 
    FROM people.people 
    WHERE msv_result IS NOT NULL 
    AND msv_scored IS NULL 
    LIMIT 5
    """
    
    def map_to_scoring(line):
        parts = line.split('|')
        return {
            'desc': f"Score lead {parts[0]}",
            'data': {
                'person_id': parts[0],
                'name': f"{parts[1]} {parts[2]}",
                'location': f"{parts[3]}, {parts[4]}"
            }
        }
    
    process_tasks_from_db(query, map_to_scoring)