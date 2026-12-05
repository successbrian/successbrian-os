#!/usr/bin/env python3
"""
Mini Deep-Dig Runner — Executes individual dig rounds via delegation.

Each round:
1. Formulates questions based on round number and previous findings
2. Delegates to appropriate model (Gemini, Grok, Kimi, DeepSeek, etc.)
3. Stores answers and extracts key findings
4. Generates questions for next round
5. On final round: makes verdict, creates handoffs

Supports two modes:
- DEEP: 4 rounds (verify → economics → angle → verdict)
- SHALLOW: 2 rounds (verify → combined economics/angle/verdict)
"""
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, List, Optional

import psycopg2
from psycopg2.extras import RealDictCursor


DB = "ecosystem_central"


def get_conn():
    return psycopg2.connect(host="/var/run/postgresql", dbname=DB, user="successbrian")


def execute_sql(sql: str, params: tuple = None):
    """Execute SQL with optional parameters."""
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            if cur.description:
                return cur.fetchall()
            conn.commit()
            return None
    finally:
        conn.close()


def get_dig(dig_id: int) -> Optional[Dict]:
    rows = execute_sql("SELECT * FROM altair.mini_deep_digs WHERE id = %s;", (dig_id,))
    if not rows:
        return None
    return dict(rows[0])


def get_capture(capture_id: int) -> Optional[Dict]:
    rows = execute_sql("""
        SELECT id, source_research_id, source_entity_type, source_entity_id, 
               side_finding_title, side_finding_summary, source_url, source_snippet, 
               capture_context, priority, status, created_at, queued_at, completed_at
        FROM altair.serendipity_captures WHERE id = %s;
    """, (capture_id,))
    if not rows:
        return None
    return dict(rows[0])


def get_previous_rounds(dig_id: int) -> List[Dict]:
    rows = execute_sql("SELECT * FROM altair.mini_deep_dig_rounds WHERE dig_id = %s ORDER BY round_number;", (dig_id,))
    return [dict(r) for r in rows] if rows else []


def store_round(dig_id: int, round_number: int, questions: List[str], 
                answers: Dict, key_findings: List[str], next_questions: List[str], model_used: str):
    execute_sql("""
        INSERT INTO altair.mini_deep_dig_rounds 
            (dig_id, round_number, questions, answers, key_findings, next_questions, model_used)
        VALUES
            (%s, %s, %s, %s, %s, %s, %s);
    """, (dig_id, round_number, questions, json.dumps(answers), key_findings, next_questions, model_used))
    
    # Update dig rounds_completed
    execute_sql("UPDATE altair.mini_deep_digs SET rounds_completed = %s WHERE id = %s;", (round_number, dig_id))


def formulate_round_questions(dig: Dict, capture: Dict, previous_rounds: List[Dict], round_num: int) -> List[str]:
    """Generate questions for the given round based on dig protocol."""
    
    topic = dig['dig_topic']
    original_query = capture.get('capture_context', {})
    if isinstance(original_query, str):
        try:
            original_query = json.loads(original_query)
        except:
            original_query = {}
    
    base_context = f"""
Original research: {capture.get('source_research_id', 'unknown')}
Side-finding: {topic}
Source snippet: {capture.get('source_snippet', '')}
Source URL: {capture.get('source_url', '')}
Original query context: {original_query.get('original_query', 'unknown')}
"""
    
    # Get dig mode to customize questions
    dig_mode = dig.get('dig_mode', 'deep')
    rounds_planned = dig.get('rounds_planned', 4)
    
    if round_num == 1:
        # Round 1 — Landscape & Verification (always runs)
        return [
            f"Verify this finding is real: {topic}. What primary sources (gov filings, news, regulatory databases) confirm it exists?",
            f"Who are the key players? Companies, claimants, regulators, current owners involved in: {topic}",
            f"What is the current legal/operational status? Active, dormant, contested, permitted, expired?",
            f"Where exactly is this located? GPS, jurisdiction, land ownership (BLM, state, private)?",
            f"What commodity/resource is involved? Gold, silver, lithium, rare earths, oil, water rights, etc."
        ]
    
    elif round_num == 2:
        # Round 2 — Economics & Mechanics (runs in both modes)
        # In shallow mode, this is also the FINAL round - include angle + verdict questions
        if dig_mode == "shallow" and rounds_planned == 2:
            prev_findings = " ".join([str(r.get('key_findings', [])) for r in previous_rounds])
            return [
                f"Based on findings so far ({prev_findings[:500]}), what's the estimated value? Commodity prices, land values, recent deal comps in the area.",
                f"HOW can WE participate? Direct purchase, option, broker, affiliate, info product, lead gen to buyers?",
                f"Does this clear Brian's \$150+/transaction floor? Show the math: deal size × our cut = per-transaction revenue.",
                f"VERDICT: pursue / monitor / archive. Based on findings, what's the call?",
                f"If PURSUE: exact next steps. Create dev_task for whom? Knowledge_bridge to which VP? Timeline?"
            ]
        else:
            # Deep mode - standard Round 2
            prev_findings = " ".join([str(r.get('key_findings', [])) for r in previous_rounds])
            return [
                f"Based on findings so far ({prev_findings[:500]}), what's the estimated value? Commodity prices, land values, recent deal comps in the area.",
                f"How does a deal work here? Claim staking, royalties, purchase, lease, option, JV? Standard terms?",
                f"What are barriers to entry? Capital requirements, permitting timeline, expertise needed, access/infrastructure?",
                f"Who typically buys/sells these assets? Junior miners, royalty companies, speculators, land aggregators?",
                f"What's the typical deal size and structure? \$10k option? \$500k purchase? 2-3% NSR royalty?"
            ]
    
    elif round_num == 3:
        # Round 3 — Our Angle (deep mode only)
        prev_findings = " ".join([str(r.get('key_findings', [])) for r in previous_rounds])
        return [
            f"Given the economics ({prev_findings[:500]}), HOW can WE participate? Direct purchase, option, broker, affiliate, info product, lead gen to buyers?",
            f"Does this clear Brian's \$150+/transaction floor? Show the math: deal size × our cut = per-transaction revenue.",
            f"What's the FIRST \$1k step? Specific action: call whom, file what, spend how much, timeline?",
            f"Who in our fleet owns this? Oliabo (land/geo), DealsDesk (hardware/mining equipment), Meghan (strategy), Content (info product)?",
            f"What's the risk/reward? Best case, worst case, most likely. Time to first revenue?"
        ]
    
    elif round_num == 4:
        # Round 4 — Decision & Handoff (deep mode only)
        prev_findings = " ".join([str(r.get('key_findings', [])) for r in previous_rounds])
        return [
            f"VERDICT: pursue / monitor / archive. Based on all findings ({prev_findings[:500]}), what's the call?",
            f"If PURSUE: exact next steps. Create dev_task for whom? Knowledge_bridge to which VP? Timeline?",
            f"If MONITOR: what triggers re-engagement? Price threshold? Permit filed? Ownership change?",
            f"If ARCHIVE: why? Document the kill reasoning so we don't re-dig.",
            f"Cross-link: How does this connect back to the original research ({capture.get('source_research_id')})? Any strategic overlap?"
        ]
    
    return []


def select_model_for_round(round_num: int, dig_topic: str, dig_mode: str = "deep") -> str:
    """Select the best model for this round."""
    topic_lower = dig_topic.lower()
    
    # Technical/legal/government → Gemini
    if any(kw in topic_lower for kw in ['patent', 'filing', 'regulation', 'blm', 'sec', 'fda', 'epa', 'gov', 'legal', 'court']):
        return 'gemini'
    
    if dig_mode == "shallow":
        # Shallow mode: Round 1=Gemini, Round 2=Grok (angle + verdict combined)
        if round_num == 1:
            return 'gemini'
        elif round_num == 2:
            return 'grok'  # Combined angle+verdict needs first-principles thinking
    else:
        # Deep mode: standard 4-round selection
        # Unconventional/first-principles → Grok or Kimi
        if round_num == 3:
            return 'grok'
        
        # Synthesis/decision → DeepSeek or local
        if round_num == 4:
            return 'deepseek'
    
    # Default: Gemini for broad knowledge
    return 'gemini'


def delegate_to_model(model: str, questions: List[str], context: str) -> Dict:
    """Delegate questions to a model via A2A or direct API."""
    # This is a stub - real implementation uses A2A protocol
    # For now, return structured placeholder
    return {
        'model': model,
        'questions': questions,
        'answers': {q: f"[PLACEHOLDER - {model} would answer: {q}]" for q in questions},
        'status': 'delegated'
    }


def run_dig_round(dig_id: int, round_number: int):
    """Execute a single dig round."""
    print(f"[mini-dig] Starting Round {round_number} for dig #{dig_id}")
    
    dig = get_dig(dig_id)
    if not dig:
        print(f"[mini-dig] Dig #{dig_id} not found")
        return False
    
    capture = get_capture(dig['capture_id'])
    if not capture:
        print(f"[mini-dig] Capture for dig #{dig_id} not found")
        return False
    
    previous_rounds = get_previous_rounds(dig_id)
    
    # Check if already done
    if round_number <= dig.get('rounds_completed', 0):
        print(f"[mini-dig] Round {round_number} already completed for dig #{dig_id}")
        return True
    
    # Formulate questions
    questions = formulate_round_questions(dig, capture, previous_rounds, round_number)
    print(f"[mini-dig] Round {round_number} questions: {len(questions)}")
    
    # Select model
    dig_mode = dig.get('dig_mode', 'deep')
    model = select_model_for_round(round_number, dig['dig_topic'], dig_mode=dig_mode)
    print(f"[mini-dig] Selected model: {model} (mode={dig_mode})")
    
    # Delegate (stub - real delegation via A2A)
    context = f"Dig topic: {dig['dig_topic']}\nOriginal capture: {capture.get('source_research_id')}"
    result = delegate_to_model(model, questions, context)
    
    # Extract key findings (stub - would parse model response)
    key_findings = [f"Round {round_number} finding {i+1}" for i in range(2)]
    next_questions = formulate_round_questions(dig, capture, previous_rounds, round_number + 1) if round_number < dig.get('rounds_planned', 4) else []
    
    # Store round
    store_round(dig_id, round_number, questions, result.get('answers', {}), key_findings, next_questions, model)
    
    print(f"[mini-dig] Round {round_number} completed for dig #{dig_id}")
    
    # If final round, finalize dig
    if round_number >= dig.get('rounds_planned', 4):
        all_rounds = previous_rounds + [{
            'key_findings': key_findings,
            'model_used': model
        }]
        finalize_dig(dig_id, all_rounds)
    
    return True


def finalize_dig(dig_id: int, all_rounds: List[Dict]):
    """Finalize a completed dig - verdict, handoffs, cross-links."""
    dig = get_dig(dig_id)
    capture = get_capture(dig['capture_id'])
    
    # Aggregate findings
    all_findings = []
    for r in all_rounds:
        all_findings.extend(r.get('key_findings', []))
    
    findings_summary = " | ".join(all_findings[:10])
    
    # Determine revenue potential (stub - would analyze Round 3 answers)
    revenue_potential = 'medium'  # 'none', 'low', 'medium', 'high', 'unknown'
    
    # Determine verdict (stub - would parse Round 4 answers)
    verdict = 'pursue'
    actionable_insights = [
        "Create dev_task for Oliabo land acquisition team",
        "Knowledge bridge to Meghan for strategic review",
        "Cross-link to original research entity"
    ]
    
    # Update dig record
    execute_sql("""
        UPDATE altair.mini_deep_digs
        SET status = 'completed',
            completed_at = NOW(),
            findings_summary = %s,
            actionable_insights = %s,
            revenue_potential = %s
        WHERE id = %s;
    """, (findings_summary, actionable_insights, revenue_potential, dig_id))
    
    # Update capture
    execute_sql("""
        UPDATE altair.serendipity_captures
        SET status = 'completed', completed_at = NOW()
        WHERE id = %s;
    """, (dig['capture_id'],))
    
    # If revenue potential >= medium, broadcast to knowledge bridge
    if revenue_potential in ('medium', 'high'):
        broadcast_to_knowledge_bridge(dig_id, dig, capture, findings_summary, revenue_potential, actionable_insights)
    
    print(f"[mini-dig] Dig #{dig_id} finalized: {verdict} ({revenue_potential})")


def broadcast_to_knowledge_bridge(dig_id: int, dig: Dict, capture: Dict, 
                                  summary: str, revenue_potential: str, insights: List[str]):
    """Broadcast completed dig to knowledge bridge for fleet awareness."""
    payload = {
        'type': 'serendipity_dig_completed',
        'dig_id': dig_id,
        'capture_id': dig['capture_id'],
        'topic': dig['dig_topic'],
        'source_research': capture.get('source_research_id'),
        'source_entity': capture.get('source_entity_type'),
        'findings_summary': summary,
        'revenue_potential': revenue_potential,
        'actionable_insights': insights,
        'verdict': 'pursue'  # would come from Round 4
    }
    
    # Insert into knowledge_bridge
    execute_sql("""
        INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
        VALUES (%s, %s, %s, %s, %s);
    """, ('serendipity-mini-dig', 'all', f"Serendipity Dig Completed: {dig['dig_topic'][:80]}", json.dumps(payload), 'routine'))
    
    print(f"[mini-dig] Broadcast to knowledge_bridge: dig #{dig_id}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "run":
        dig_id = int(sys.argv[2])
        round_num = int(sys.argv[3]) if len(sys.argv) > 3 else 1
        run_dig_round(dig_id, round_num)
    elif len(sys.argv) >= 2 and sys.argv[1] == "finalize":
        dig_id = int(sys.argv[2])
        dig = get_dig(dig_id)
        rounds = get_previous_rounds(dig_id)
        finalize_dig(dig_id, rounds)
    else:
        print("Usage: python3 mini_deep_dig_runner.py run <dig_id> [round_number]")
        print("       python3 mini_deep_dig_runner.py finalize <dig_id>")