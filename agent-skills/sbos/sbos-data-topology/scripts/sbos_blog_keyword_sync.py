#!/usr/bin/env python3
"""SBOS Blog-Keyword Sync — durable integration between blog_ideas, blog_keywords, keyword_inventory.

Purpose
-------
SBOS is the orchestration layer. blog_manager owns content generation.
This script synchronizes keyword-research outputs from blog_ideas/blog_keywords
into SBOS-managed views and tables for agent-facing dashboards.

Tables populated by this script:
  - successbrian_os.blog_state        (blog_idea_id, keyword_count, winning_keyword_count)
  - successbrian_os.content_decisions (keyword priority decisions)

Idempotent: safe to re-run.
"""
import psycopg2
from datetime import datetime, timedelta
from timezone import utc as tz_utc

DB = dict(host='/var/run/postgresql', user='successbrian', database='ecosystem_central')

def connect():
    return psycopg2.connect(**DB)

def main():
    conn = connect()
    cur = conn.cursor()
    print(f"[sbos_blog_keyword_sync] {datetime.now(tz_utc).isoformat()}")

    # 1. Link blog_state.blog_idea_id from blog_ideas (only where blog_id = blog_ideas.id)
    print("--- Linking blog_state.blog_idea_id ---")
    cur.execute("""
        UPDATE successbrian_os.blog_state bs
        SET blog_idea_id = bi.id,
            last_updated = NOW(),
            last_updated_by = 'sbos_blog_keyword_sync'
        FROM public.blog_ideas bi
        WHERE bs.blog_id = bi.id
          AND (bs.blog_idea_id IS NULL OR bs.blog_idea_id != bi.id)
    """)
    print(f"  Updated {cur.rowcount} blog_state rows with blog_idea_id")

    # 2. Compute keyword counts per blog_idea from keyword_inventory
    print("--- Computing keyword counts per blog idea ---")
    cur.execute("""
        WITH kw_counts AS (
            SELECT
                blog_id,
                COUNT(*) AS keyword_count,
                COUNT(*) FILTER (WHERE status = 'winning') AS winning_keyword_count,
                COUNT(*) FILTER (WHERE status IN ('winning', 'ready_to_draft', 'generated')) AS active_keyword_count,
                COUNT(*) FILTER (WHERE opportunity_score >= 2.0) AS high_opportunity_count,
                ROUND(AVG(opportunity_score), 2) AS avg_opportunity_score,
                string_agg(DISTINCT phrase, ', ') 
                    FILTER (WHERE opportunity_score >= 3.0 AND status <> 'no_volume') AS top_opportunities
            FROM public.keyword_inventory
            WHERE blog_id IS NOT NULL
            GROUP BY blog_id
        )
        UPDATE successbrian_os.blog_state bs
        SET keyword_count = COALESCE(kc.keyword_count, 0),
            winning_keyword_count = COALESCE(kc.winning_keyword_count, 0),
            opportunity_score = kc.avg_opportunity_score,
            keyword_idea_candidate = (kc.high_opportunity_count > 0),
            last_updated = NOW(),
            last_updated_by = 'sbos_blog_keyword_sync'
        FROM kw_counts kc
        WHERE bs.blog_id = kc.blog_id
    """)
    print(f"  Updated keyword counts for {cur.rowcount} blog_state rows")

    # 3. Populate content_decisions from winning/high-opportunity keywords
    print("--- Populating content_decisions ---")
    cur.execute("""
        INSERT INTO successbrian_os.content_decisions
            (blog_id, keyword_inventory_id, opportunity_score,
             decision_type, decision_reason, decided_by, decided_at, action_taken)
        SELECT ki.blog_id, ki.id, ki.opportunity_score,
               'keyword_priority',
               'Automated: keyword with opportunity_score=' || ki.opportunity_score || ', status=' || ki.status,
               'sbos_blog_keyword_sync', NOW(), FALSE
        FROM public.keyword_inventory ki
        WHERE ki.blog_id IS NOT NULL
          AND ki.opportunity_score >= 2.0
          AND ki.status IN ('winning', 'ready_to_draft', 'generated')
          AND NOT EXISTS (
              SELECT 1 FROM successbrian_os.content_decisions cd
              WHERE cd.keyword_inventory_id = ki.id
          )
    """)
    print(f"  Inserted {cur.rowcount} new content decisions")

    conn.commit()

    # 4. Verify
    cur.execute("SELECT COUNT(*) FROM successbrian_os.blog_state WHERE blog_idea_id IS NOT NULL")
    linked = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM successbrian_os.content_decisions")
    decisions = cur.fetchone()[0]
    print(f"\n  Result: {linked}/76 blog_state linked, {decisions} content decisions")

    conn.close()

if __name__ == '__main__':
    main()
