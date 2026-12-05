#!/usr/bin/env python3
"""
Puller Worker Script Template - Polls people.tasks for qwen* tasks
Routes to appropriate Ollama model based on task_type
"""
import os, json, time, requests
import psycopg2
from datetime import datetime

OLLAMA_URL = "http://localhost:11434"
QWEN_MODELS = {
    "qwen2.5_task": "qwen2.5:7b",
    "qwen3.6_task": "qwen3.6:35b-a3b-q4_K_M"
}

HOURLY_TASKS = {"daily_report", "hourly_summary", "status_check", "quality_check"}

def get_conn():
    return psycopg2.connect(host="/var/run/postgresql", dbname="people_unified", user="successbrian")

def pull_pending_tasks():
    """Get pending Qwen tasks ordered by priority"""
    conn = get_conn()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT id, person_id, task_type, notes, prompt_data, priority
        FROM people.tasks 
        WHERE status = 'pending' 
        AND task_type IN ('qwen2.5_task', 'qwen3.6_task')
        ORDER BY priority DESC, created_at ASC
        LIMIT 10
    """)
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return tasks

def claim_task(task_id, worker_id="qwen_puller"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE people.tasks SET status='in_progress', assigned_to=%s WHERE id=%s", 
                (worker_id, task_id))
    conn.commit()
    cur.close()
    conn.close()

def complete_task(task_id, result, processing_time, model_used):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        UPDATE people.tasks 
        SET status='done', completed_at=NOW(), 
            result_data=%s, processing_time=%s, model_name=%s
        WHERE id=%s
    """, (json.dumps(result)[:10000], processing_time, model_used, task_id))
    conn.commit()
    cur.close()
    conn.close()

def process_with_model(model, prompt):
    """Run inference on model via Ollama API"""
    start = time.time()
    try:
        r = requests.post(f"{OLLAMA_URL}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=120)
        processing_time = time.time() - start
        if r.status_code == 200:
            return r.json(), processing_time
        return {"error": f"Status {r.status_code}"}, processing_time
    except Exception as e:
        return {"error": str(e)}, time.time() - start

def main():
    tasks = pull_pending_tasks()
    print(f"Total Qwen tasks pending: {len(tasks)}")
    
    for task in tasks:
        task_id, person_id, task_type, notes, prompt_data, priority = task
        claim_task(task_id)
        model = QWEN_MODELS.get(task_type, "qwen2.5:7b")
        
        prompt = prompt_data.get("prompt") if prompt_data else notes
        if not prompt:
            prompt = f"Task: {task_type}\nPerson: {person_id}"
        
        result, proc_time = process_with_model(model, prompt)
        complete_task(task_id, result, proc_time, model)

if __name__ == "__main__":
    main()