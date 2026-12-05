#!/usr/bin/env python3
"""
Deep Research Idea Submission — agents submit money-making research ideas,
Altair ranks them and picks the top 4 per day for deep research.

The 6 research themes (Brian's directive):
  1. match_buyers_sellers   — match buyers and sellers
  2. scrape_sellable_content — scrape content we can sell
  3. find_data_people        — find data / people we want
  4. ai_automation_revenue   — AI automation to make serious money
  5. efficiency_improvement  — improve current efficiencies
  6. new_customers           — find new customers

Usage:
    submit_research_idea.py init-tables
    submit_research_idea.py submit "idea text" --agent dealsdesk --theme match_buyers_sellers
    submit_research_idea.py list [--status submitted|selected|researching|done|rejected|blocked]
    submit_research_idea.py pick-top --limit 4   # Altair's picker (score by impact)
    submit_research_idea.py block <id> --reason "why blocked"

Author: Altair / SuccessBrianOS
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from typing import Dict, List, Optional

try:
    sys.path.insert(0, "/home/dealsdesk/scripts")
    from lib.db_connect import db_connect, db_close
    def _conn():
        return db_connect()
    def _close(c):
        db_close(c)
except Exception:
    import psycopg2
    def _conn():
        return psycopg2.connect(host="/var/run/postgresql", user="successbrian",
                                dbname="ecosystem_central")
    def _close(c):
        c.close()

THEMES = {
    "match_buyers_sellers": "Match buyers and sellers",
    "scrape_sellable_content": "Scrape content we can sell",
    "find_data_people": "Find data / people we want",
    "ai_automation_revenue": "AI automation to make serious money",
    "efficiency_improvement": "Improve current efficiencies",
    "new_customers": "Find new customers",
}

# Agents that submit research ideas (Altair-defined roster). These agents have
# domain visibility to propose money-making research. Evolve as needed.
SUBMITTING_AGENTS = [
    "dealsdesk", "meghan-alpha", "oliabo-lead", "oliabo-edina",
    "oliabo-fresno", "oliabo-atlanta", "oliabo-mankato", "oliabo-mentor",
    "real-estate-intel", "trafficstreemz", "vera", "mavity-zero",
    "lyra", "altair",
]

# Impact tiers → numeric weight for the picker.
IMPACT_WEIGHT = {"low": 1.0, "medium": 2.0, "high": 3.0, "critical": 4.0}


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS public.deep_research_ideas (
    id SERIAL PRIMARY KEY,
    idea_text TEXT NOT NULL,
    theme TEXT NOT NULL,
    submitted_by TEXT NOT NULL,
    financial_impact TEXT DEFAULT 'medium',   -- low|medium|high|critical
    priority_score NUMERIC(8,4) DEFAULT 0,     -- Altair's ranking (impact * recency)
    status TEXT DEFAULT 'submitted',           -- submitted|selected|researching|done|rejected|blocked
    blocked_reason TEXT,                       -- why a blocked idea is dead (e.g. no events)
    selected_date DATE,
    research_session_id INTEGER,
    outcome TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_dri_status ON public.deep_research_ideas (status);
CREATE INDEX IF NOT EXISTS idx_dri_theme ON public.deep_research_ideas (theme);
CREATE INDEX IF NOT EXISTS idx_dri_priority ON public.deep_research_ideas (priority_score DESC);
"""


def init_tables() -> bool:
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(SCHEMA_SQL)
        conn.commit()
        return True
    finally:
        _close(conn)


def submit(idea_text, agent, theme, impact="medium") -> int:
    if theme not in THEMES:
        raise ValueError(f"Unknown theme '{theme}'. Valid: {list(THEMES)}")
    if impact not in IMPACT_WEIGHT:
        raise ValueError(f"Unknown impact '{impact}'. Valid: {list(IMPACT_WEIGHT)}")
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO public.deep_research_ideas
                (idea_text, theme, submitted_by, financial_impact, priority_score)
            VALUES (%s,%s,%s,%s,%s)
            RETURNING id
        """, (idea_text, theme, agent, impact, IMPACT_WEIGHT[impact]))
        row = cur.fetchone()
        conn.commit()
        return row[0]
    finally:
        _close(conn)


def list_ideas(status=None, limit=50):
    conn = _conn()
    try:
        cur = conn.cursor()
        q = "SELECT * FROM public.deep_research_ideas"
        params = []
        if status:
            q += " WHERE status = %s"
            params.append(status)
        q += " ORDER BY priority_score DESC, created_at DESC LIMIT %s"
        params.append(limit)
        cur.execute(q, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]
    finally:
        _close(conn)


def pick_top(limit=4):
    """Altair's picker: rank submitted ideas by financial impact weight and
    recency, mark the top N as 'selected' with today's date."""
    conn = _conn()
    try:
        cur = conn.cursor()
        # Score = impact weight * recency decay (newer ideas favored, floor 0.5)
        cur.execute("""
            UPDATE public.deep_research_ideas
            SET priority_score = CASE financial_impact
                WHEN 'critical' THEN 4.0
                WHEN 'high' THEN 3.0
                WHEN 'medium' THEN 2.0
                ELSE 1.0
            END * GREATEST(0.5, 1.0 - (EXTRACT(EPOCH FROM (NOW() - created_at)) / 1209600.0))
            WHERE status = 'submitted'
            AND blocked_reason IS NULL
        """)
        cur.execute("""
            SELECT id FROM public.deep_research_ideas
            WHERE status = 'submitted'
            AND blocked_reason IS NULL
            ORDER BY priority_score DESC, created_at ASC
            LIMIT %s
            FOR UPDATE
        """, (limit,))
        top_ids = [r[0] for r in cur.fetchall()]
        if top_ids:
            cur.execute("""
                UPDATE public.deep_research_ideas
                SET status = 'selected', selected_date = CURRENT_DATE
                WHERE id = ANY(%s)
            """, (top_ids,))
        conn.commit()
        return top_ids
    finally:
        _close(conn)


def block_idea(idea_id: int, reason: str):
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute("""
            UPDATE public.deep_research_ideas
            SET status = 'blocked', blocked_reason = %s
            WHERE id = %s
        """, (reason, idea_id))
        conn.commit()
        return {"id": idea_id, "status": "blocked", "reason": reason}
    finally:
        _close(conn)


def main():
    p = argparse.ArgumentParser(description="Deep Research Idea Submission + Altair Picker")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-tables", help="Create deep_research_ideas table")
    sub.add_parser("themes", help="List the 6 research themes")

    s = sub.add_parser("submit", help="Submit a research idea")
    s.add_argument("idea")
    s.add_argument("--agent", required=True, help="Submitting agent name")
    s.add_argument("--theme", required=True, choices=list(THEMES))
    s.add_argument("--impact", default="medium", choices=list(IMPACT_WEIGHT))

    # Block an idea (no physical events, dead channel, etc.) — removes it from
    # the pickable pool without deleting it.
    b = sub.add_parser("block", help="Mark an idea un-pickable (e.g. no events)")
    b.add_argument("id", type=int, help="Idea ID to block")
    b.add_argument("--reason", required=True, help="Why it's blocked")

    l = sub.add_parser("list", help="List ideas")
    l.add_argument("--status", default=None, choices=["submitted", "selected", "researching", "done", "rejected", "blocked"])
    l.add_argument("--limit", type=int, default=50)

    pk = sub.add_parser("pick-top", help="Altair picks top N by financial impact")
    pk.add_argument("--limit", type=int, default=4)

    args = p.parse_args()
    try:
        if args.cmd == "init-tables":
            init_tables()
            print(json.dumps({"status": "ok", "table": "deep_research_ideas"}, indent=2))
        elif args.cmd == "themes":
            print(json.dumps(THEMES, indent=2))
        elif args.cmd == "submit":
            fid = submit(args.idea, args.agent, args.theme, args.impact)
            print(json.dumps({"id": fid, "status": "submitted"}, indent=2))
        elif args.cmd == "list":
            rows = list_ideas(args.status, args.limit)
            print(json.dumps(rows, indent=2, default=str))
        elif args.cmd == "pick-top":
            ids = pick_top(args.limit)
            print(json.dumps({"selected_ids": ids, "count": len(ids)}, indent=2))
        elif args.cmd == "block":
            result = block_idea(args.id, args.reason)
            print(json.dumps(result, indent=2))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()