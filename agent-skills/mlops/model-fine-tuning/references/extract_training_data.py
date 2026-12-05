#!/usr/bin/env python3
"""
extract_training_data.py — Production script for Hermes session → PostgreSQL extraction.

Extracts conversation segments from the Altair Hermes session SQLite database,
classifies them by category/quality/difficulty, and inserts into llm_trainer DB.

Usage:
    python3 extract_training_data.py

Requires: psycopg2, sqlite3 (stdlib)
Target: llm_trainer.altair.gemma4_training
Schema: See model-fine-tuning SKILL.md Step 1
"""
import sqlite3, json, sys, re
from datetime import datetime

SRC_DB = "/home/successbrian/.hermes/profiles/altair/state.db"
CATEGORY_KEYWORDS = {
    "infrastructure": ["cron", "systemd", "service", "gateway", "a2a", "hermes profile"],
    "troubleshooting": ["error", "failed", "broken", "timeout", "exit code", "crash"],
    "database_query": ["select", "count(", "from people", "where", "join"],
    "lead_generation": ["scout", "lead", "prospect", "enrich", "oliabo", "edina"],
    "db_migration": ["migrate", "drop schema", "ecosystem_central", "people_unified", "postgres", "psql"],
    "script_rewire": ["rewire", "rewrite", "maigret_enricher", "youtube_daemon"],
    "fine_tuning_discussion": ["train", "fine-tune", "gemma", "qlora", "model", "local inference"],
}

def extract_conversations():
    conn = sqlite3.connect(SRC_DB)
    conn.row_factory = sqlite3.Row
    sessions = conn.execute("""
        SELECT id, title, started_at, message_count, input_tokens, output_tokens
        FROM sessions ORDER BY started_at DESC
    """).fetchall()
    print(f"Found {len(sessions)} sessions")
    all_examples = []
    for sess in sessions:
        sid = sess['id']
        msgs = conn.execute("""
            SELECT id, role, content, tool_calls, tool_name, tool_call_id
            FROM messages WHERE session_id = ? ORDER BY id ASC
        """, (sid,)).fetchall()
        if len(msgs) < 4:
            continue
        turns = []
        for m in msgs:
            turn = {"role": m['role'], "content": m['content'] or ""}
            if m['tool_calls']:
                try: turn["tool_calls"] = json.loads(m['tool_calls'])
                except: pass
            turns.append(turn)
        segments = segment_conversation(turns, sid)
        all_examples.extend(segments)
    conn.close()
    return all_examples

def segment_conversation(turns, session_id):
    segments = []
    current = []
    for i, turn in enumerate(turns):
        current.append(turn)
        if turn['role'] == 'assistant' and i+1 < len(turns) and turns[i+1]['role'] == 'user':
            if len(current) >= 3:
                segments.append({"session_id": session_id, "messages": list(current), "turn_count": len(current)})
                current = []
    if len(current) >= 3:
        segments.append({"session_id": session_id, "messages": list(current), "turn_count": len(current)})
    return segments

def classify(messages):
    text = json.dumps(messages).lower()
    scores = {}
    for cat, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > 0: scores[cat] = score
    return max(scores, key=scores.get) if scores else "general"

def estimate_tokens(text):
    return len(text) // 4

def insert_examples(conn, examples):
    cur = conn.cursor()
    inserted = 0
    for ex in examples:
        msgs = ex["messages"]
        quality = 3
        has_tool_calls = any(m.get("tool_calls") for m in msgs if m["role"] == "assistant")
        has_substance = any(len(m.get("content","")) > 50 for m in msgs)
        if has_tool_calls and has_substance: quality = 4
        if len(msgs) >= 8 and has_tool_calls: quality = 5
        messages_json = json.dumps(msgs)
        category = classify(msgs)
        tags = [category]
        if has_tool_calls: tags.append("tool_use")
        if any(m["role"] == "tool" for m in msgs): tags.append("tool_result")
        input_tok = estimate_tokens(messages_json)
        difficulty = "hard" if len(msgs) >= 10 else ("medium" if len(msgs) >= 5 else "easy")
        try:
            cur.execute("""
                INSERT INTO altair.gemma4_training 
                    (source, source_session_id, messages, tags, category, difficulty, quality_score, input_tokens)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, ('session_extract', ex['session_id'], messages_json, tags, category, difficulty, quality, input_tok))
            inserted += 1
        except Exception as e:
            print(f"  Error: {e}")
    conn.commit()
    cur.close()
    return inserted

def main():
    print("=" * 60)
    print("Altair Training Data Extractor")
    print(f"Source: {SRC_DB}")
    print(f"Started: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 60)
    print("\nExtracting conversations from Hermes session DB...")
    examples = extract_conversations()
    print(f"Extracted {len(examples)} conversation segments")
    if not examples:
        print("No examples found!"); sys.exit(1)
    import psycopg2
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="llm_trainer")
    count = insert_examples(conn, examples)
    cur = conn.cursor()
    cur.execute("SELECT category, COUNT(*), ROUND(AVG(quality_score),1) FROM altair.gemma4_training GROUP BY category ORDER BY COUNT(*) DESC")
    rows = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM altair.gemma4_training")
    total = cur.fetchone()[0]
    cur.execute("SELECT difficulty, COUNT(*) FROM altair.gemma4_training GROUP BY difficulty ORDER BY difficulty")
    diffs = cur.fetchall()
    cur.close(); conn.close()
    print(f"\n{'=' * 60}\nTraining Data Summary\n{'=' * 60}")
    print(f"Total examples inserted: {total}")
    print(f"\nBy category:")
    for r in rows: print(f"  {r[0]:25s} {r[1]:4d} examples  (avg quality: {r[2]:.1f}/5)")
    print(f"\nBy difficulty:")
    for d in diffs: print(f"  {d[0]:10s} {d[1]:4d}")
    print(f"\nDone: {datetime.now():%H:%M:%S}")

if __name__ == "__main__":
    main()
