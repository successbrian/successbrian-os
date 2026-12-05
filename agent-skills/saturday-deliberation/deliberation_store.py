#!/usr/bin/env python3
"""
PostgreSQL Persistence Layer for Saturday Deliberation.

Writes all deliberation outputs to ecosystem_central (PostgreSQL) in real-time.
Tables: deliberation_sessions, deliberation_tasks, deliberation_disagreements,
        deliberation_deep_research, deliberation_token_accounting,
        deliberation_procurement, deliberation_effectiveness

Also provides querying for effectiveness analysis and agent learning.
"""

import os
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timezone, date
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum

# Database connection
DB_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', '127.0.0.1'),
    'port': int(os.getenv('POSTGRES_PORT', '5432')),
    'database': os.getenv('POSTGRES_DB', 'ecosystem_central'),
    'user': os.getenv('POSTGRES_USER', 'postgres'),
    'password': os.getenv('POSTGRES_PASSWORD', ''),
}


def get_conn():
    """Get a PostgreSQL connection."""
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)


def init_deliberation_tables():
    """Create deliberation tables if they don't exist."""
    schema = """
    -- Deliberation Sessions (one per Saturday run)
    CREATE TABLE IF NOT EXISTS deliberation_sessions (
        id SERIAL PRIMARY KEY,
        week_id VARCHAR(20) UNIQUE NOT NULL,  -- YYYY-WW format
        started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        completed_at TIMESTAMPTZ,
        status VARCHAR(20) DEFAULT 'running',  -- running, completed, failed
        provider_used VARCHAR(100),
        provider_fallback_chain TEXT[],
        total_tasks INT DEFAULT 0,
        tasks_completed INT DEFAULT 0,
        tasks_disagreed INT DEFAULT 0,
        total_tokens_in BIGINT DEFAULT 0,
        total_tokens_out BIGINT DEFAULT 0,
        total_cost_usd DECIMAL(10,6) DEFAULT 0,
        hardware_snapshot JSONB,
        notes TEXT,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_deliberation_sessions_week ON deliberation_sessions(week_id);
    CREATE INDEX IF NOT EXISTS idx_deliberation_sessions_started ON deliberation_sessions(started_at DESC);

    -- Deliberation Tasks (each task debated)
    CREATE TABLE IF NOT EXISTS deliberation_tasks (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE CASCADE,
        task_id INT,  -- original task ID from tasks.json
        topic TEXT NOT NULL,
        category VARCHAR(100),
        priority VARCHAR(20),
        tags TEXT[],
        agents_consulted TEXT[],
        opinions JSONB,  -- {agent: {position, confidence, provider, tokens_in, tokens_out, cost}}
        consensus BOOLEAN DEFAULT FALSE,
        resolution_status VARCHAR(30) DEFAULT 'pending',  -- pending, resolved, stagnant, superseded, deferred
        resolved_at TIMESTAMPTZ,
        resolution_notes TEXT,
        verification_notes TEXT,
        last_reviewed TIMESTAMPTZ DEFAULT NOW(),
        stagnant_since TIMESTAMPTZ,
        hardware_context TEXT,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_deliberation_tasks_session ON deliberation_tasks(session_id);
    CREATE INDEX IF NOT EXISTS idx_deliberation_tasks_resolution ON deliberation_tasks(resolution_status);
    CREATE INDEX IF NOT EXISTS idx_deliberation_tasks_consensus ON deliberation_tasks(consensus);

    -- Disagreements (extracted from tasks with >1 distinct position)
    CREATE TABLE IF NOT EXISTS deliberation_disagreements (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE CASCADE,
        task_id INT REFERENCES deliberation_tasks(id) ON DELETE CASCADE,
        topic TEXT NOT NULL,
        category VARCHAR(100),
        agent_positions JSONB NOT NULL,  -- {agent: {position, confidence, full_output}}
        severity VARCHAR(20),  -- low, medium, high, critical
        suggested_resolution TEXT,
        resolution_status VARCHAR(30) DEFAULT 'open',  -- open, resolved, deferred, superseded
        resolved_at TIMESTAMPTZ,
        resolved_by TEXT,
        resolution_notes TEXT,
        week_resolved VARCHAR(20),  -- YYYY-WW when resolved
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_disagreements_session ON deliberation_disagreements(session_id);
    CREATE INDEX IF NOT EXISTS idx_disagreements_status ON deliberation_disagreements(resolution_status);
    CREATE INDEX IF NOT EXISTS idx_disagreements_severity ON deliberation_disagreements(severity);

    -- Deep Research Topics (from deep_research_cycle)
    CREATE TABLE IF NOT EXISTS deliberation_deep_research (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE CASCADE,
        topic_id VARCHAR(100) UNIQUE NOT NULL,  -- e.g., research_20260718_143022
        title TEXT NOT NULL,
        description TEXT,
        proposed_by VARCHAR(100),
        proposed_at TIMESTAMPTZ DEFAULT NOW(),
        status VARCHAR(30) DEFAULT 'proposed',  -- proposed, selected, in_progress, completed, archived, rejected
        selected_week VARCHAR(20),  -- YYYY-WW
        assigned_agent VARCHAR(100),
        started_at TIMESTAMPTZ,
        completed_at TIMESTAMPTZ,
        findings_path TEXT,
        gold_discoveries TEXT[],
        knowledge_gaps_filled TEXT[],
        new_questions_raised TEXT[],
        usefulness_score INT,  -- 1-10
        notes TEXT,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_deep_research_status ON deliberation_deep_research(status);
    CREATE INDEX IF NOT EXISTS idx_deep_research_week ON deliberation_deep_research(selected_week);
    CREATE INDEX IF NOT EXISTS idx_deep_research_agent ON deliberation_deep_research(assigned_agent);

    -- Token Accounting (per session + daily/weekly/monthly aggregates)
    CREATE TABLE IF NOT EXISTS deliberation_token_accounting (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE CASCADE,
        task_id INT REFERENCES deliberation_tasks(id) ON DELETE SET NULL,
        agent_key VARCHAR(100) NOT NULL,
        provider VARCHAR(100),
        tokens_in BIGINT DEFAULT 0,
        tokens_out BIGINT DEFAULT 0,
        cost_usd DECIMAL(10,6) DEFAULT 0,
        model VARCHAR(100),
        recorded_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_token_accounting_session ON deliberation_token_accounting(session_id);
    CREATE INDEX IF NOT EXISTS idx_token_accounting_agent ON deliberation_token_accounting(agent_key);
    CREATE INDEX IF NOT EXISTS idx_token_accounting_recorded ON deliberation_token_accounting(recorded_at DESC);

    -- Procurement Plans
    CREATE TABLE IF NOT EXISTS deliberation_procurement (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE CASCADE,
        item_type VARCHAR(30),  -- device, model, training_job
        item_name TEXT NOT NULL,
        specs JSONB,
        estimated_cost_usd DECIMAL(10,2),
        priority VARCHAR(20),  -- low, medium, high, critical
        status VARCHAR(30) DEFAULT 'proposed',  -- proposed, approved, ordered, received, cancelled
        approved_by VARCHAR(100),
        approved_at TIMESTAMPTZ,
        notes TEXT,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_procurement_session ON deliberation_procurement(session_id);
    CREATE INDEX IF NOT EXISTS idx_procurement_status ON deliberation_procurement(status);

    -- Effectiveness Tracking (for continuous improvement)
    CREATE TABLE IF NOT EXISTS deliberation_effectiveness (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE CASCADE,
        week_id VARCHAR(20) NOT NULL,
        metric_name VARCHAR(100) NOT NULL,
        metric_value DECIMAL(12,4),
        metric_unit VARCHAR(30),  -- count, ratio, score, dollars, tokens, hours
        context JSONB,  -- additional context (task_category, agent, etc.)
        measured_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_effectiveness_week ON deliberation_effectiveness(week_id);
    CREATE INDEX IF NOT EXISTS idx_effectiveness_metric ON deliberation_effectiveness(metric_name);

    -- Agent Learnings (long-term knowledge for agents to query)
    CREATE TABLE IF NOT EXISTS deliberation_agent_learnings (
        id SERIAL PRIMARY KEY,
        session_id INT REFERENCES deliberation_sessions(id) ON DELETE SET NULL,
        agent_key VARCHAR(100) NOT NULL,
        topic VARCHAR(200) NOT NULL,
        learning_type VARCHAR(50),  -- insight, pattern, rule, warning, best_practice
        content TEXT NOT NULL,
        confidence VARCHAR(20),  -- high, medium, low
        source_task_id INT,
        source_disagreement_id INT,
        tags TEXT[],
        usefulness_score INT,  -- 1-10, updated over time
        times_referenced INT DEFAULT 0,
        last_referenced TIMESTAMPTZ,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_agent_learnings_agent ON deliberation_agent_learnings(agent_key);
    CREATE INDEX IF NOT EXISTS idx_agent_learnings_topic ON deliberation_agent_learnings(topic);
    CREATE INDEX IF NOT EXISTS idx_agent_learnings_type ON deliberation_agent_learnings(learning_type);
    CREATE INDEX IF NOT EXISTS idx_agent_learnings_tags ON deliberation_agent_learnings USING GIN(tags);

    -- Weekly Review Summary (for quick dashboard queries)
    CREATE TABLE IF NOT EXISTS deliberation_weekly_reviews (
        id SERIAL PRIMARY KEY,
        week_id VARCHAR(20) UNIQUE NOT NULL,
        session_id INT REFERENCES deliberation_sessions(id),
        total_tasks INT DEFAULT 0,
        tasks_resolved INT DEFAULT 0,
        tasks_stagnant INT DEFAULT 0,
        disagreements_total INT DEFAULT 0,
        disagreements_resolved INT DEFAULT 0,
        disagreements_open INT DEFAULT 0,
        gold_discoveries INT DEFAULT 0,
        deep_research_completed INT DEFAULT 0,
        avg_usefulness_score DECIMAL(4,2),
        total_tokens_in BIGINT DEFAULT 0,
        total_tokens_out BIGINT DEFAULT 0,
        total_cost_usd DECIMAL(10,6) DEFAULT 0,
        procurement_proposed INT DEFAULT 0,
        procurement_approved INT DEFAULT 0,
        effectiveness_score DECIMAL(4,2),  -- 0-100 composite
        notes TEXT,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );
    CREATE INDEX IF NOT EXISTS idx_weekly_reviews_week ON deliberation_weekly_reviews(week_id);
    """

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(schema)
            conn.commit()


# ============================================================
# Session Management
# ============================================================

def start_deliberation_session(week_id: str, provider_used: str = None,
                                 fallback_chain: List[str] = None,
                                 hardware_snapshot: Dict = None) -> int:
    """Create a new deliberation session. Returns session_id."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO deliberation_sessions (week_id, provider_used, provider_fallback_chain, hardware_snapshot)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (week_id) DO UPDATE SET
                    provider_used = EXCLUDED.provider_used,
                    provider_fallback_chain = EXCLUDED.provider_fallback_chain,
                    hardware_snapshot = EXCLUDED.hardware_snapshot,
                    started_at = NOW(),
                    status = 'running',
                    completed_at = NULL
                RETURNING id
            """, (week_id, provider_used, fallback_chain or [], json.dumps(hardware_snapshot or {})))
            session_id = cur.fetchone()['id']
            conn.commit()
            return session_id


def complete_deliberation_session(session_id: int, status: str = 'completed',
                                    total_tasks: int = 0, tasks_completed: int = 0,
                                    tasks_disagreed: int = 0,
                                    total_tokens_in: int = 0, total_tokens_out: int = 0,
                                    total_cost_usd: float = 0, notes: str = '') -> None:
    """Mark session as completed with summary stats."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE deliberation_sessions
                SET completed_at = NOW(), status = %s,
                    total_tasks = %s, tasks_completed = %s, tasks_disagreed = %s,
                    total_tokens_in = %s, total_tokens_out = %s, total_cost_usd = %s,
                    notes = %s
                WHERE id = %s
            """, (status, total_tasks, tasks_completed, tasks_disagreed,
                  total_tokens_in, total_tokens_out, total_cost_usd, notes, session_id))
            conn.commit()


def get_current_session(week_id: str = None) -> Optional[Dict]:
    """Get the current/active deliberation session."""
    if week_id is None:
        week_id = datetime.now(timezone.utc).strftime('%G-W%V')
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM deliberation_sessions WHERE week_id = %s
            """, (week_id,))
            row = cur.fetchone()
            return dict(row) if row else None


# ============================================================
# Task Persistence
# ============================================================

def save_deliberation_task(session_id: int, task: Dict) -> int:
    """Save a deliberated task. Returns task_id."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO deliberation_tasks
                (session_id, task_id, topic, category, priority, tags, agents_consulted,
                 opinions, consensus, hardware_context, resolution_status, last_reviewed)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (session_id, task_id) DO UPDATE SET
                    opinions = EXCLUDED.opinions,
                    consensus = EXCLUDED.consensus,
                    resolution_status = EXCLUDED.resolution_status,
                    last_reviewed = NOW(),
                    hardware_context = EXCLUDED.hardware_context
                RETURNING id
            """, (
                session_id,
                task.get('task_id'),
                task.get('topic', ''),
                task.get('category'),
                task.get('priority'),
                task.get('tags', []),
                task.get('agents_consulted', []),
                json.dumps(task.get('opinions', {})),
                task.get('consensus', False),
                task.get('hardware_context', ''),
                task.get('resolution_status', 'pending'),
                datetime.now(timezone.utc)
            ))
            row = cur.fetchone()
            task_id = row['id'] if row else 0
            conn.commit()
            return task_id


def save_deliberation_tasks(session_id: int, tasks: List[Dict]) -> List[int]:
    """Bulk save deliberated tasks. Returns list of task_ids."""
    task_ids = []
    for task in tasks:
        task_ids.append(save_deliberation_task(session_id, task))
    return task_ids


def update_task_resolution(task_db_id: int, status: str, notes: str = '',
                           verification_notes: str = '') -> None:
    """Update task resolution status."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE deliberation_tasks
                SET resolution_status = %s,
                    resolved_at = CASE WHEN %s = 'resolved' THEN NOW() ELSE resolved_at END,
                    resolution_notes = %s,
                    verification_notes = %s,
                    last_reviewed = NOW(),
                    stagnant_since = CASE WHEN %s = 'pending' AND stagnant_since IS NULL THEN NOW() ELSE stagnant_since END
                WHERE id = %s
            """, (status, status, notes, verification_notes, status, task_db_id))
            conn.commit()


def get_stagnant_tasks(days: int = 14) -> List[Dict]:
    """Get tasks pending longer than specified days."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT dt.*, ds.week_id
                FROM deliberation_tasks dt
                JOIN deliberation_sessions ds ON dt.session_id = ds.id
                WHERE dt.resolution_status = 'pending'
                AND dt.last_reviewed < NOW() - INTERVAL '%s days'
                ORDER BY dt.last_reviewed ASC
            """, (days,))
            rows = cur.fetchall()
            return [dict(r) for r in rows]


# ============================================================
# Disagreements Persistence
# ============================================================

def save_disagreements(session_id: int, disagreements: List[Dict]) -> List[int]:
    """Save disagreements extracted from deliberation. Returns disagreement_ids."""
    ids = []
    with get_conn() as conn:
        with conn.cursor() as cur:
            for d in disagreements:
                cur.execute("""
                    INSERT INTO deliberation_disagreements
                    (session_id, task_id, topic, category, agent_positions, severity,
                     suggested_resolution, resolution_status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (session_id, task_id) DO UPDATE SET
                        agent_positions = EXCLUDED.agent_positions,
                        severity = EXCLUDED.severity,
                        suggested_resolution = EXCLUDED.suggested_resolution
                    RETURNING id
                """, (
                    session_id,
                    d.get('task_id'),
                    d.get('topic'),
                    d.get('category'),
                    json.dumps(d.get('agent_positions', {})),
                    d.get('severity', 'medium'),
                    d.get('suggested_resolution', ''),
                    'open'
                ))
                ids.append(cur.fetchone()['id'])
            conn.commit()
    return ids


def resolve_disagreement(disagreement_id: int, resolved_by: str,
                          notes: str, week_resolved: str = None) -> None:
    """Mark a disagreement as resolved."""
    if week_resolved is None:
        week_resolved = datetime.now(timezone.utc).strftime('%G-W%V')
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE deliberation_disagreements
                SET resolution_status = 'resolved',
                    resolved_at = NOW(),
                    resolved_by = %s,
                    resolution_notes = %s,
                    week_resolved = %s
                WHERE id = %s
            """, (resolved_by, notes, week_resolved, disagreement_id))
            conn.commit()


def get_open_disagreements(week_id: str = None) -> List[Dict]:
    """Get all open disagreements, optionally filtered by week."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            if week_id:
                cur.execute("""
                    SELECT dd.*, ds.week_id
                    FROM deliberation_disagreements dd
                    JOIN deliberation_sessions ds ON dd.session_id = ds.id
                    WHERE dd.resolution_status = 'open' AND ds.week_id = %s
                    ORDER BY dd.created_at DESC
                """, (week_id,))
            else:
                cur.execute("""
                    SELECT dd.*, ds.week_id
                    FROM deliberation_disagreements dd
                    JOIN deliberation_sessions ds ON dd.session_id = ds.id
                    WHERE dd.resolution_status = 'open'
                    ORDER BY dd.created_at DESC
                """)
            rows = cur.fetchall()
            return [dict(r) for r in rows]


# ============================================================
# Deep Research Persistence
# ============================================================

def save_deep_research_topics(session_id: int, topics: List[Dict]) -> List[int]:
    """Save deep research topics. Returns list of topic IDs."""
    ids = []
    with get_conn() as conn:
        with conn.cursor() as cur:
            for t in topics:
                cur.execute("""
                    INSERT INTO deliberation_deep_research
                    (session_id, topic_id, title, description, proposed_by, status,
                     selected_week, assigned_agent, gold_discoveries, knowledge_gaps_filled,
                     new_questions_raised, usefulness_score, notes)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (topic_id) DO UPDATE SET
                        status = EXCLUDED.status,
                        assigned_agent = EXCLUDED.assigned_agent,
                        gold_discoveries = EXCLUDED.gold_discoveries,
                        knowledge_gaps_filled = EXCLUDED.knowledge_gaps_filled,
                        new_questions_raised = EXCLUDED.new_questions_raised,
                        usefulness_score = EXCLUDED.usefulness_score,
                        notes = EXCLUDED.notes
                    RETURNING id
                """, (
                    session_id,
                    t.get('topic_id') or t.get('id'),
                    t.get('title'),
                    t.get('description'),
                    t.get('proposed_by', 'deliberation'),
                    t.get('status', 'proposed'),
                    t.get('selected_week'),
                    t.get('assigned_agent'),
                    t.get('gold_discoveries', []),
                    t.get('knowledge_gaps_filled', []),
                    t.get('new_questions_raised', []),
                    t.get('usefulness_score'),
                    t.get('notes', '')
                ))
                ids.append(cur.fetchone()['id'])
            conn.commit()
    return ids


def get_pending_research_topics(limit: int = 10) -> List[Dict]:
    """Get proposed-but-unselected research topics."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM deliberation_deep_research
                WHERE status = 'proposed'
                ORDER BY proposed_at ASC
                LIMIT %s
            """, (limit,))
            return cur.fetchall()


def complete_research_topic(topic_id: str, findings_path: str,
                             gold_discoveries: List[str], gaps_filled: List[str],
                             new_questions: List[str], usefulness_score: int = None) -> None:
    """Mark a research topic as completed."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE deliberation_deep_research
                SET status = 'completed',
                    completed_at = NOW(),
                    findings_path = %s,
                    gold_discoveries = %s,
                    knowledge_gaps_filled = %s,
                    new_questions_raised = %s,
                    usefulness_score = %s
                WHERE topic_id = %s
            """, (findings_path, gold_discoveries, gaps_filled, new_questions,
                  usefulness_score, topic_id))
            conn.commit()


# ============================================================
# Token Accounting Persistence
# ============================================================

def record_token_usage(session_id: int, agent_key: str, provider: str,
                        tokens_in: int, tokens_out: int, cost_usd: float,
                        model: str = None, task_id: int = None) -> None:
    """Record token usage for accounting."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO deliberation_token_accounting
                (session_id, task_id, agent_key, provider, tokens_in, tokens_out, cost_usd, model)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (session_id, task_id, agent_key, provider, tokens_in, tokens_out, cost_usd, model))
            conn.commit()


def get_token_summary(session_id: int = None, week_id: str = None,
                       agent_key: str = None) -> Dict:
    """Get token usage summary."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            where = ["1=1"]
            params = []
            if session_id:
                where.append("session_id = %s")
                params.append(session_id)
            elif week_id:
                where.append("session_id IN (SELECT id FROM deliberation_sessions WHERE week_id = %s)")
                params.append(week_id)
            if agent_key:
                where.append("agent_key = %s")
                params.append(agent_key)

            cur.execute(f"""
                SELECT
                    SUM(tokens_in) as total_in,
                    SUM(tokens_out) as total_out,
                    SUM(cost_usd) as total_cost,
                    COUNT(*) as calls,
                    COUNT(DISTINCT agent_key) as agents,
                    COUNT(DISTINCT provider) as providers
                FROM deliberation_token_accounting
                WHERE {' AND '.join(where)}
            """, params)
            return cur.fetchone() or {}


# ============================================================
# Procurement Persistence
# ============================================================

def save_procurement_items(session_id: int, items: List[Dict]) -> List[int]:
    """Save procurement plan items."""
    ids = []
    with get_conn() as conn:
        with conn.cursor() as cur:
            for item in items:
                cur.execute("""
                    INSERT INTO deliberation_procurement
                    (session_id, item_type, item_name, specs, estimated_cost_usd,
                     priority, status, notes)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (session_id, item_type, item_name) DO UPDATE SET
                        specs = EXCLUDED.specs,
                        estimated_cost_usd = EXCLUDED.estimated_cost_usd,
                        priority = EXCLUDED.priority,
                        status = EXCLUDED.status,
                        notes = EXCLUDED.notes
                    RETURNING id
                """, (
                    session_id,
                    item.get('item_type'),
                    item.get('item_name'),
                    json.dumps(item.get('specs', {})),
                    item.get('estimated_cost_usd'),
                    item.get('priority', 'medium'),
                    item.get('status', 'proposed'),
                    item.get('notes', '')
                ))
                ids.append(cur.fetchone()['id'])
            conn.commit()
    return ids


def approve_procurement(item_id: int, approved_by: str, notes: str = '') -> None:
    """Approve a procurement item."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE deliberation_procurement
                SET status = 'approved', approved_by = %s, approved_at = NOW(), notes = %s
                WHERE id = %s
            """, (approved_by, notes, item_id))
            conn.commit()


# ============================================================
# Effectiveness Tracking (for continuous improvement)
# ============================================================

class EffectivenessMetric(Enum):
    TASKS_PER_SESSION = "tasks_per_session"
    CONSENSUS_RATE = "consensus_rate"
    DISAGREEMENT_RESOLUTION_RATE = "disagreement_resolution_rate"
    DISAGREEMENTS_PER_TASK = "disagreements_per_task"
    AVG_TASKS_TO_RESOLUTION = "avg_tasks_to_resolution"
    TOKENS_PER_TASK = "tokens_per_task"
    COST_PER_TASK = "cost_per_task"
    GOLD_DISCOVERIES_PER_SESSION = "gold_discoveries_per_session"
    RESEARCH_COMPLETION_RATE = "research_completion_rate"
    AVG_USEFULNESS_SCORE = "avg_usefulness_score"
    PROCUREMENT_APPROVAL_RATE = "procurement_approval_rate"
    STAGNANT_TASK_RATIO = "stagnant_task_ratio"
    AGENT_PARTICIPATION_RATE = "agent_participation_rate"
    PROVIDER_FALLBACK_RATE = "provider_fallback_rate"
    EFFECTIVENESS_COMPOSITE = "effectiveness_composite"


def record_effectiveness_metric(session_id: int, week_id: str,
                                 metric_name: str, value: float,
                                 unit: str = 'count', context: Dict = None) -> None:
    """Record an effectiveness metric for the session."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO deliberation_effectiveness
                (session_id, week_id, metric_name, metric_value, metric_unit, context)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (session_id, week_id, metric_name, value, unit, json.dumps(context or {})))
            conn.commit()


def compute_weekly_effectiveness(session_id: int, week_id: str) -> Dict:
    """Compute and store all effectiveness metrics for a week."""
    metrics = {}

    with get_conn() as conn:
        with conn.cursor() as cur:
            # Tasks per session
            cur.execute("SELECT COUNT(*) as c FROM deliberation_tasks WHERE session_id = %s", (session_id,))
            total_tasks = cur.fetchone()['c'] or 0
            metrics['tasks_per_session'] = total_tasks

            # Consensus rate
            cur.execute("""
                SELECT COUNT(*) as c FROM deliberation_tasks
                WHERE session_id = %s AND consensus = TRUE
            """, (session_id,))
            consensus_tasks = cur.fetchone()['c'] or 0
            metrics['consensus_rate'] = (consensus_tasks / total_tasks * 100) if total_tasks > 0 else 0

            # Disagreements
            cur.execute("SELECT COUNT(*) as c FROM deliberation_disagreements WHERE session_id = %s", (session_id,))
            total_disagreements = cur.fetchone()['c'] or 0
            metrics['disagreements_per_task'] = total_disagreements / total_tasks if total_tasks > 0 else 0

            cur.execute("""
                SELECT COUNT(*) as c FROM deliberation_disagreements
                WHERE session_id = %s AND resolution_status = 'resolved'
            """, (session_id,))
            resolved_disagreements = cur.fetchone()['c'] or 0
            metrics['disagreement_resolution_rate'] = (resolved_disagreements / total_disagreements * 100) if total_disagreements > 0 else 0

            # Token accounting
            cur.execute("""
                SELECT SUM(tokens_in) as ti, SUM(tokens_out) as to, SUM(cost_usd) as cost
                FROM deliberation_token_accounting WHERE session_id = %s
            """, (session_id,))
            tok = cur.fetchone()
            total_in = tok['ti'] or 0
            total_out = tok['to'] or 0
            total_cost = float(tok['cost'] or 0)
            metrics['tokens_per_task'] = total_in / total_tasks if total_tasks > 0 else 0
            metrics['cost_per_task'] = total_cost / total_tasks if total_tasks > 0 else 0

            # Deep research
            cur.execute("SELECT COUNT(*) as c FROM deliberation_deep_research WHERE session_id = %s AND status = 'completed'", (session_id,))
            research_completed = cur.fetchone()['c'] or 0
            cur.execute("SELECT COUNT(*) as c FROM deliberation_deep_research WHERE session_id = %s", (session_id,))
            research_total = cur.fetchone()['c'] or 0
            metrics['research_completion_rate'] = (research_completed / research_total * 100) if research_total > 0 else 0

            cur.execute("SELECT COUNT(*) as c FROM deliberation_deep_research WHERE session_id = %s", (session_id,))
            gold = cur.fetchone()['c'] or 0  # placeholder - would need gold_discoveries count
            metrics['gold_discoveries_per_session'] = gold

            cur.execute("SELECT AVG(usefulness_score) as avg FROM deliberation_deep_research WHERE session_id = %s AND usefulness_score IS NOT NULL", (session_id,))
            avg_useful = cur.fetchone()['avg']
            metrics['avg_usefulness_score'] = float(avg_useful) if avg_useful else 0

            # Procurement
            cur.execute("SELECT COUNT(*) as c FROM deliberation_procurement WHERE session_id = %s", (session_id,))
            proc_total = cur.fetchone()['c'] or 0
            cur.execute("SELECT COUNT(*) as c FROM deliberation_procurement WHERE session_id = %s AND status = 'approved'", (session_id,))
            proc_approved = cur.fetchone()['c'] or 0
            metrics['procurement_approval_rate'] = (proc_approved / proc_total * 100) if proc_total > 0 else 0

            # Stagnant tasks
            cur.execute("SELECT COUNT(*) as c FROM deliberation_tasks WHERE session_id = %s AND resolution_status = 'stagnant'", (session_id,))
            stagnant = cur.fetchone()['c'] or 0
            metrics['stagnant_task_ratio'] = (stagnant / total_tasks * 100) if total_tasks > 0 else 0

            # Agent participation
            cur.execute("""
                SELECT COUNT(DISTINCT unnest(agents_consulted)) as agents
                FROM deliberation_tasks WHERE session_id = %s
            """, (session_id,))
            agents = cur.fetchone()['agents'] or 0
            metrics['agent_participation_rate'] = agents

            # Provider fallback rate
            cur.execute("SELECT provider_fallback_chain FROM deliberation_sessions WHERE id = %s", (session_id,))
            fb = cur.fetchone()
            metrics['provider_fallback_rate'] = len(fb['provider_fallback_chain']) if fb and fb['provider_fallback_chain'] else 0

            # Composite effectiveness score (0-100)
            weights = {
                'consensus_rate': 0.20,
                'disagreement_resolution_rate': 0.15,
                'research_completion_rate': 0.15,
                'avg_usefulness_score': 0.20,  # already 0-10, scale to 0-100
                'procurement_approval_rate': 0.10,
                'stagnant_task_ratio': -0.10,  # negative weight
                'cost_per_task': -0.05,  # lower is better
            }
            composite = 0
            for metric, weight in weights.items():
                val = metrics.get(metric, 0)
                if metric == 'avg_usefulness_score':
                    val = val * 10  # scale 0-10 to 0-100
                elif metric in ['stagnant_task_ratio', 'cost_per_task']:
                    val = -val  # invert for negative weights
                composite += val * abs(weight)
            metrics['effectiveness_composite'] = max(0, min(100, composite))

    # Store all metrics
    for name, value in metrics.items():
        unit = 'score' if 'rate' in name or 'score' in name else 'count'
        if 'cost' in name:
            unit = 'usd'
        elif 'tokens' in name:
            unit = 'tokens'
        record_effectiveness_metric(session_id, week_id, name, value, unit, {'computed_at': datetime.now(timezone.utc).isoformat()})

    # Store weekly review summary
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO deliberation_weekly_reviews
                (week_id, session_id, total_tasks, tasks_resolved, tasks_stagnant,
                 disagreements_total, disagreements_resolved, disagreements_open,
                 gold_discoveries, deep_research_completed, avg_usefulness_score,
                 total_tokens_in, total_tokens_out, total_cost_usd,
                 procurement_proposed, procurement_approved, effectiveness_score)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (week_id) DO UPDATE SET
                    total_tasks = EXCLUDED.total_tasks,
                    tasks_resolved = EXCLUDED.tasks_resolved,
                    tasks_stagnant = EXCLUDED.tasks_stagnant,
                    disagreements_total = EXCLUDED.disagreements_total,
                    disagreements_resolved = EXCLUDED.disagreements_resolved,
                    disagreements_open = EXCLUDED.disagreements_open,
                    gold_discoveries = EXCLUDED.gold_discoveries,
                    deep_research_completed = EXCLUDED.deep_research_completed,
                    avg_usefulness_score = EXCLUDED.avg_usefulness_score,
                    total_tokens_in = EXCLUDED.total_tokens_in,
                    total_tokens_out = EXCLUDED.total_tokens_out,
                    total_cost_usd = EXCLUDED.total_cost_usd,
                    procurement_proposed = EXCLUDED.procurement_proposed,
                    procurement_approved = EXCLUDED.procurement_approved,
                    effectiveness_score = EXCLUDED.effectiveness_score
            """, (
                week_id, session_id,
                metrics['tasks_per_session'],
                metrics.get('consensus_rate', 0) * metrics['tasks_per_session'] / 100,
                stagnant,
                total_disagreements,
                resolved_disagreements,
                total_disagreements - resolved_disagreements,
                gold,
                research_completed,
                metrics['avg_usefulness_score'],
                total_in, total_out, total_cost,
                proc_total, proc_approved,
                metrics['effectiveness_composite']
            ))
            conn.commit()

    return metrics


def get_effectiveness_trend(weeks: int = 12) -> List[Dict]:
    """Get effectiveness trend over N weeks."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT week_id, effectiveness_score, total_tasks, consensus_rate,
                       disagreement_resolution_rate, avg_usefulness_score,
                       cost_per_task, stagnant_task_ratio
                FROM deliberation_weekly_reviews
                WHERE week_id >= (SELECT week_id FROM deliberation_weekly_reviews ORDER BY week_id DESC LIMIT 1 OFFSET %s)
                ORDER BY week_id
            """, (weeks - 1,))
            return cur.fetchall()


# ============================================================
# Agent Learnings (long-term knowledge)
# ============================================================

def save_agent_learning(session_id: int, agent_key: str, topic: str,
                         learning_type: str, content: str, confidence: str = 'medium',
                         source_task_id: int = None, source_disagreement_id: int = None,
                         tags: List[str] = None) -> int:
    """Save a learning extracted from deliberation for agent long-term memory."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO deliberation_agent_learnings
                (session_id, agent_key, topic, learning_type, content, confidence,
                 source_task_id, source_disagreement_id, tags)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (session_id, agent_key, topic, learning_type, content, confidence,
                  source_task_id, source_disagreement_id, tags or []))
            learning_id = cur.fetchone()['id']
            conn.commit()
            return learning_id


def get_agent_learnings(agent_key: str, topic: str = None, limit: int = 20) -> List[Dict]:
    """Retrieve learnings for an agent, optionally filtered by topic."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            if topic:
                cur.execute("""
                    SELECT * FROM deliberation_agent_learnings
                    WHERE agent_key = %s AND topic ILIKE %s
                    ORDER BY usefulness_score DESC NULLS LAST, created_at DESC
                    LIMIT %s
                """, (agent_key, f'%{topic}%', limit))
            else:
                cur.execute("""
                    SELECT * FROM deliberation_agent_learnings
                    WHERE agent_key = %s
                    ORDER BY usefulness_score DESC NULLS LAST, created_at DESC
                    LIMIT %s
                """, (agent_key, limit))
            return cur.fetchall()


def increment_learning_usefulness(learning_id: int) -> None:
    """Increment usefulness score and reference count when an agent uses a learning."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE deliberation_agent_learnings
                SET times_referenced = times_referenced + 1,
                    last_referenced = NOW(),
                    usefulness_score = LEAST(10, COALESCE(usefulness_score, 5) + 0.5)
                WHERE id = %s
            """, (learning_id,))
            conn.commit()


# ============================================================
# Query Helpers for Agents/Dashboards
# ============================================================

def get_session_summary(session_id: int) -> Dict:
    """Get full summary of a deliberation session."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM deliberation_sessions WHERE id = %s", (session_id,))
            session = cur.fetchone()
            if not session:
                return {}

            cur.execute("SELECT * FROM deliberation_tasks WHERE session_id = %s", (session_id,))
            tasks = cur.fetchall()

            cur.execute("SELECT * FROM deliberation_disagreements WHERE session_id = %s", (session_id,))
            disagreements = cur.fetchall()

            cur.execute("SELECT * FROM deliberation_deep_research WHERE session_id = %s", (session_id,))
            research = cur.fetchall()

            cur.execute("SELECT * FROM deliberation_procurement WHERE session_id = %s", (session_id,))
            procurement = cur.fetchall()

            cur.execute("SELECT * FROM deliberation_token_accounting WHERE session_id = %s", (session_id,))
            tokens = cur.fetchall()

            cur.execute("SELECT * FROM deliberation_weekly_reviews WHERE session_id = %s", (session_id,))
            review = cur.fetchone()

            return {
                'session': session,
                'tasks': tasks,
                'disagreements': disagreements,
                'deep_research': research,
                'procurement': procurement,
                'token_accounting': tokens,
                'weekly_review': review
            }


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 deliberation_store.py <command>")
        print("Commands: init, test")
        sys.exit(1)

    if sys.argv[1] == 'init':
        init_deliberation_tables()
        print("Deliberation tables initialized")
    elif sys.argv[1] == 'test':
        init_deliberation_tables()
        session_id = start_deliberation_session('2026-W29', 'nemotron-3-ultra', ['deepseek', 'nemotron'], {'cpu': 50, 'ram_gb': 64})
        print(f"Created test session: {session_id}")
        # Test task save
        task_id = save_deliberation_task(session_id, {
            'task_id': 1, 'topic': 'Test task', 'category': 'test',
            'priority': 'high', 'tags': ['test'], 'agents_consulted': ['altair', 'meghan-gamma'],
            'opinions': {'altair': {'position': 'yes', 'confidence': 'HIGH'}},
            'consensus': True, 'hardware_context': 'test'
        })
        print(f"Saved test task: {task_id}")
        complete_deliberation_session(session_id, 'completed', 1, 1, 0, 1000, 500, 0.01)
        print("Test complete")