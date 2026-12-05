#!/usr/bin/env python3
"""
Serendipity Capture API — Capture tangentially interesting findings during research.

Any agent/research script can call:
    from serendipity_capture import capture_side_finding
    capture_side_finding(...)
"""
import json
import os
import subprocess
import sys
from datetime import datetime
from typing import Optional, Dict, Any


DB = "ecosystem_central"


def psql(sql: str, timeout: int = 10) -> str:
    """Run SQL on ecosystem_central and return stdout."""
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", DB, "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=timeout
    )
    if r.returncode != 0:
        raise RuntimeError(f"psql failed: {r.stderr}")
    return r.stdout.strip()


def setup_tables():
    """Create the serendipity capture tables if not exists."""
    sql = """
    CREATE TABLE IF NOT EXISTS altair.serendipity_captures (
        id BIGSERIAL PRIMARY KEY,
        source_research_id TEXT,
        source_entity_type TEXT,
        source_entity_id TEXT,
        side_finding_title TEXT NOT NULL,
        side_finding_summary TEXT,
        source_url TEXT,
        source_snippet TEXT,
        capture_context JSONB DEFAULT '{}'::jsonb,
        priority INTEGER DEFAULT 5,
        status TEXT DEFAULT 'captured',
        created_at TIMESTAMP DEFAULT NOW(),
        queued_at TIMESTAMP,
        completed_at TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_serendipity_status_priority ON altair.serendipity_captures (status, priority DESC, created_at);

    CREATE TABLE IF NOT EXISTS altair.mini_deep_digs (
        id BIGSERIAL PRIMARY KEY,
        capture_id BIGINT REFERENCES altair.serendipity_captures(id),
        dig_topic TEXT NOT NULL,
        rounds_planned INTEGER DEFAULT 4,
        rounds_completed INTEGER DEFAULT 0,
        status TEXT DEFAULT 'pending',
        findings_summary TEXT,
        actionable_insights TEXT[],
        revenue_potential TEXT,
        created_at TIMESTAMP DEFAULT NOW(),
        started_at TIMESTAMP,
        completed_at TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_mini_digs_status ON altair.mini_deep_digs (status, capture_id);

    CREATE TABLE IF NOT EXISTS altair.mini_deep_dig_rounds (
        id BIGSERIAL PRIMARY KEY,
        dig_id BIGINT REFERENCES altair.mini_deep_digs(id),
        round_number INTEGER NOT NULL,
        questions TEXT[],
        answers JSONB,
        key_findings TEXT[],
        next_questions TEXT[],
        model_used TEXT,
        created_at TIMESTAMP DEFAULT NOW()
    );
    """
    subprocess.run(
        ["psql", "-U", "successbrian", "-d", DB, "-c", sql],
        capture_output=True, text=True, timeout=10
    )


def capture_side_finding(
    source_research_id: str,
    source_entity_type: str,
    source_entity_id: str,
    side_finding_title: str,
    side_finding_summary: str = "",
    source_url: str = "",
    source_snippet: str = "",
    capture_context: Optional[Dict[str, Any]] = None,
    priority: int = 5
) -> int:
    """
    Capture a side-finding from research.
    
    Returns:
        capture_id (int) or 0 on failure
    """
    setup_tables()
    
    # Sanitize inputs
    research_id = source_research_id.replace("'", "''")[:200]
    entity_type = source_entity_type.replace("'", "''")[:50]
    entity_id = source_entity_id.replace("'", "''")[:100]
    title = side_finding_title.replace("'", "''")[:300]
    summary = side_finding_summary.replace("'", "''")[:2000]
    url = source_url.replace("'", "''")[:500]
    snippet = source_snippet.replace("'", "''")[:2000]
    context_json = json.dumps(capture_context or {})
    priority = max(1, min(10, priority))
    
    sql = f"""
    INSERT INTO altair.serendipity_captures
        (source_research_id, source_entity_type, source_entity_id,
         side_finding_title, side_finding_summary, source_url, source_snippet,
         capture_context, priority, status)
    VALUES
        ('{research_id}', '{entity_type}', '{entity_id}',
         '{title}', '{summary}', '{url}', '{snippet}',
         '{context_json}'::jsonb, {priority}, 'captured')
    RETURNING id;
    """
    
    result = psql(sql)
    try:
        lines = result.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line.isdigit():
                capture_id = int(line)
                break
        else:
            raise ValueError("No numeric ID found in result")
        print(f"[serendipity] Captured side-finding #{capture_id}: {title[:60]}... (priority={priority})")
        return capture_id
    except (ValueError, IndexError):
        print(f"[serendipity] Failed to capture: {result}")
        return 0


def get_pending_captures(min_priority: int = 6, limit: int = 3) -> list:
    """Get pending captures ready for digging."""
    sql = f"""
    SELECT id, source_research_id, source_entity_type, source_entity_id,
           side_finding_title, side_finding_summary, source_url, source_snippet,
           capture_context, priority, created_at
    FROM altair.serendipity_captures
    WHERE status = 'captured' AND priority >= {min_priority}
    ORDER BY priority DESC, created_at ASC
    LIMIT {limit};
    """
    result = psql(sql)
    if not result:
        return []
    
    captures = []
    for line in result.strip().split('\n'):
        parts = line.split('|')
        if len(parts) >= 11:
            captures.append({
                'id': int(parts[0]),
                'source_research_id': parts[1],
                'source_entity_type': parts[2],
                'source_entity_id': parts[3],
                'side_finding_title': parts[4],
                'side_finding_summary': parts[5],
                'source_url': parts[6],
                'source_snippet': parts[7],
                'capture_context': parts[8],
                'priority': int(parts[9]),
                'created_at': parts[10]
            })
    return captures


def mark_capture_queued(capture_id: int) -> bool:
    """Mark a capture as queued for digging."""
    sql = f"""
    UPDATE altair.serendipity_captures
    SET status = 'queued', queued_at = NOW()
    WHERE id = {capture_id};
    """
    result = psql(sql)
    return "UPDATE 1" in result


def create_dig(capture_id: int, dig_topic: str = None) -> int:
    """Create a mini deep-dig record for a capture."""
    if dig_topic is None:
        # Get the capture title
        sql = f"SELECT side_finding_title FROM altair.serendipity_captures WHERE id = {capture_id};"
        title = psql(sql).strip()
        dig_topic = title
    
    topic_safe = (dig_topic or "").replace("'", "''")[:300]
    sql = f"""
    INSERT INTO altair.mini_deep_digs (capture_id, dig_topic, status, started_at)
    VALUES ({capture_id}, '{topic_safe}', 'active', NOW())
    RETURNING id;
    """
    result = psql(sql)
    try:
        lines = result.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line.isdigit():
                dig_id = int(line)
                break
        else:
            raise ValueError("No numeric ID found in result")
        # Update capture status
        psql(f"UPDATE altair.serendipity_captures SET status='digging' WHERE id={capture_id};")
        print(f"[serendipity] Created dig #{dig_id} for capture #{capture_id}: {dig_topic[:60]}...")
        return dig_id
    except (ValueError, IndexError):
        print(f"[serendipity] Failed to create dig: {result}")
        return 0


if __name__ == "__main__":
    # CLI test
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        cid = capture_side_finding(
            source_research_id="test:manual",
            source_entity_type="person",
            source_entity_id="test:123",
            side_finding_title="Test gold mine near Yuma, AZ",
            side_finding_summary="Found while researching John Smith",
            source_url="https://example.com/gold-mine",
            source_snippet="BLM claim AZ-2024-045671 active near Yuma",
            capture_context={"original_query": "test", "agent": "manual"},
            priority=7
        )
        print(f"Capture ID: {cid}")
        
        captures = get_pending_captures()
        print(f"Pending captures: {len(captures)}")
        for c in captures:
            print(f"  #{c['id']}: {c['side_finding_title']} (p={c['priority']})")