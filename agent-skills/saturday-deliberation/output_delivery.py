#!/usr/bin/env python3
"""
Output Delivery Module — PostgreSQL + Telegram + AnythingLLM for Saturday Deliberation.

Primary persistence: PostgreSQL (ecosystem_central) — long-term memory for all agents.
Real-time delivery: Telegram (Brian), AnythingLLM (agent workspace).
Effectiveness tracking: PostgreSQL effectiveness tables for continuous improvement.
"""

import os
import json
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List

# Import the PostgreSQL store
import sys
sys.path.insert(0, os.path.dirname(__file__))
from deliberation_store import (
    start_deliberation_session,
    complete_deliberation_session,
    save_deliberation_tasks,
    save_disagreements,
    save_deep_research_topics,
    save_procurement_items,
    record_token_usage,
    get_token_summary,
    record_effectiveness_metric,
    EffectivenessMetric,
    init_deliberation_tables,
)

# Telegram config (from hardware_digest.py pattern)
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = '1116052367'  # Brian's chat ID

# AnythingLLM config (from meghan_alpha_kilocode.py pattern)
ANYTHING_URL = os.getenv('ANYTHING_URL', 'http://127.0.0.1:3001/api/v1')
ANYTHING_KEY = os.getenv('ANYTHING_KEY', 'brx-f0e823115544-437ca8b9d060')
ANYTHING_WORKSPACE = os.getenv('ANYTHING_WORKSPACE', 'Infrastructure & Nodes')
ANYTHING_WORKSPACE_SLUG = urllib.parse.quote(ANYTHING_WORKSPACE, safe='')

def post_to_anythingllm(title: str, content: str, tags: List[str] = None) -> bool:
    """Create a document in AnythingLLM workspace. Returns True if successful."""
    if not ANYTHING_KEY:
        print(f"[ANYTHINGLLM] No key - would post: {title[:60]}...")
        return False

    url = f"{ANYTHING_URL}/workspace/{ANYTHING_WORKSPACE_SLUG}/documents"
    headers = {
        'Authorization': f'Bearer {ANYTHING_KEY}',
        'Content-Type': 'application/json',
    }
    payload = json.dumps({
        'title': title,
        'text': content,
        'tags': tags or ['saturday-deliberation'],
        'metadata': {'source': 'saturday-deliberation', 'timestamp': datetime.now(timezone.utc).isoformat()}
    }).encode()

    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method='POST')
        urllib.request.urlopen(req, timeout=15)
        return True
    except Exception as e:
        print(f"AnythingLLM post error: {e}")
        return False


def send_telegram(message: str, parse_mode: str = 'HTML') -> bool:
    """Send message to Telegram using Meghan's pattern (hardware_digest.py). Returns True if successful."""
    if not TELEGRAM_BOT_TOKEN:
        print(f"[TELEGRAM] No token - would send: {message[:140]}...")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': parse_mode
    }).encode()

    try:
        req = urllib.request.Request(url, data=data, method='POST')
        urllib.request.urlopen(req, timeout=10)
        return True
    except urllib.error.HTTPError as e:
        print(f"Telegram HTTP error: {e.code} - {e.read().decode()[:200]}")
        return False
    except Exception as e:
        print(f"Telegram error: {e}")
        return False


def query_anythingllm(query: str) -> str:
    """Query AnythingLLM workspace using Meghan's pattern. Returns text response or empty string on failure."""
    url = f"{ANYTHING_URL}/workspace/{ANYTHING_WORKSPACE_SLUG}/chat"
    headers = {
        'Authorization': f'Bearer {ANYTHING_KEY}',
        'Content-Type': 'application/json',
    }
    payload = json.dumps({'message': query, 'mode': 'chat'}).encode()

    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())
            return result.get('textResponse', '')
    except Exception as e:
        print(f"AnythingLLM query error: {e}")
        return ''


# ============================================================
# High-Level Delivery Functions (called by deliberation runner)
# ============================================================

def deliver_session_start(week_id: str, provider: str, fallback_chain: List[str],
                          hardware: Dict) -> int:
    """
    Create and persist a new deliberation session. Returns session_id.
    Also posts start notification to Telegram and AnythingLLM.
    """
    session_id = start_deliberation_session(week_id, provider, fallback_chain, hardware)

    # Telegram notification
    msg = (
        f"<b>🧠 Saturday Deliberation Started</b>\n"
        f"Week: <code>{week_id}</code>\n"
        f"Provider: <code>{provider}</code>\n"
        f"Fallback chain: {' → '.join(fallback_chain)}\n"
        f"Hardware: CPU {hardware.get('cpu_percent', '?')}%, RAM {hardware.get('ram_gb', '?')}GB"
    )
    send_telegram(msg)

    # AnythingLLM session document
    post_to_anythingllm(
        f"Saturday Deliberation — {week_id}",
        f"Session started with provider {provider} (fallback: {' → '.join(fallback_chain)}).\n"
        f"Hardware: {json.dumps(hardware, indent=2)}",
        tags=['saturday-deliberation', 'session-start', week_id]
    )

    return session_id


def deliver_tasks(session_id: int, tasks: List[Dict], week_id: str) -> List[int]:
    """
    Persist deliberated tasks to PostgreSQL.
    Posts summary to Telegram and AnythingLLM as they're discovered.
    Returns list of task_ids.
    """
    task_ids = save_deliberation_tasks(session_id, tasks)

    # Telegram: task summary
    consensus_count = sum(1 for t in tasks if t.get('consensus'))
    categories = {}
    for t in tasks:
        cat = t.get('category', 'unknown')
        categories[cat] = categories.get(cat, 0) + 1

    msg = (
        f"<b>📋 Deliberation Tasks — {week_id}</b>\n"
        f"Total: {len(tasks)} | Consensus: {consensus_count}\n"
        f"Categories: {', '.join(f'{k}:{v}' for k,v in categories.items())}"
    )
    send_telegram(msg)

    # AnythingLLM: detailed task document
    task_lines = []
    for i, t in enumerate(tasks, 1):
        task_lines.append(
            f"{i}. <b>{t.get('topic', 'Untitled')}</b> [{t.get('category', '?')}] "
            f"P{t.get('priority', '?')} — "
            f"Agents: {', '.join(t.get('agents_consulted', []))} — "
            f"Consensus: {'✅' if t.get('consensus') else '❌'}"
        )
    post_to_anythingllm(
        f"Deliberation Tasks — {week_id}",
        "\n".join(task_lines),
        tags=['saturday-deliberation', 'tasks', week_id]
    )

    return task_ids


def deliver_disagreements(session_id: int, disagreements: List[Dict], week_id: str) -> List[int]:
    """
    Persist disagreements to PostgreSQL.
    Posts each disagreement to Telegram immediately as discovered.
    Creates AnythingLLM document for Brian's review.
    """
    dis_ids = save_disagreements(session_id, disagreements)

    # Telegram: immediate alert for each disagreement
    for d in disagreements:
        msg = (
            f"⚠️ <b>Disagreement — {week_id}</b>\n"
            f"<b>Topic:</b> {d.get('topic', '?')}\n"
            f"<b>Category:</b> {d.get('category', '?')}\n"
            f"<b>Severity:</b> {d.get('severity', 'medium').upper()}\n"
            f"<b>Agents:</b> {', '.join(d.get('agent_positions', {}).keys())}"
        )
        send_telegram(msg)

    # AnythingLLM: full disagreement document for review
    if disagreements:
        dis_lines = []
        for d in disagreements:
            positions = []
            for agent, pos in d.get('agent_positions', {}).items():
                positions.append(f"  • <b>{agent}</b>: {pos.get('position', '?')} (conf: {pos.get('confidence', '?')})")
            dis_lines.append(
                f"<b>{d.get('topic', 'Untitled')}</b> [{d.get('category', '?')}]\n"
                f"Severity: {d.get('severity', 'medium')}\n"
                f"Suggested resolution: {d.get('suggested_resolution', '—')}\n"
                f"Positions:\n" + "\n".join(positions)
            )
        post_to_anythingllm(
            f"Disagreements for Review — {week_id}",
            "\n\n---\n\n".join(dis_lines),
            tags=['saturday-deliberation', 'disagreements', 'review-needed', week_id]
        )

    return dis_ids


def deliver_deep_research(session_id: int, topics: List[Dict], week_id: str) -> List[int]:
    """Persist deep research topics to PostgreSQL. Posts to Telegram + AnythingLLM."""
    topic_ids = save_deep_research_topics(session_id, topics)

    if topics:
        msg = (
            f"🔬 <b>Deep Research Topics — {week_id}</b>\n"
            f"Proposed: {len(topics)} topics\n"
            f"Top: {', '.join(t.get('title', '?')[:50] for t in topics[:3])}"
        )
        send_telegram(msg)

        lines = []
        for t in topics:
            lines.append(
                f"• <b>{t.get('title', 'Untitled')}</b> — "
                f"Proposed by: {t.get('proposed_by', '?')} — "
                f"Assigned: {t.get('assigned_agent', 'unassigned')}"
            )
        post_to_anythingllm(
            f"Deep Research Topics — {week_id}",
            "\n".join(lines),
            tags=['saturday-deliberation', 'deep-research', week_id]
        )

    return topic_ids


def deliver_procurement(session_id: int, items: List[Dict], week_id: str) -> List[int]:
    """Persist procurement items to PostgreSQL. Posts summary to Telegram."""
    item_ids = save_procurement_items(session_id, items)

    if items:
        total_cost = sum(i.get('estimated_cost_usd', 0) for i in items)
        msg = (
            f"💰 <b>Procurement Plan — {week_id}</b>\n"
            f"Items: {len(items)} | Est. Total: ${total_cost:,.0f}\n"
            f"Top: {', '.join(i.get('item_name', '?')[:30] for i in items[:3])}"
        )
        send_telegram(msg)

    return item_ids


def deliver_token_accounting(session_id: int, usage: Dict, week_id: str) -> None:
    """Record token usage to PostgreSQL and post summary to Telegram."""
    record_token_usage(
        session_id,
        usage.get('agent_key', 'unknown'),
        usage.get('provider', 'unknown'),
        usage.get('tokens_in', 0),
        usage.get('tokens_out', 0),
        usage.get('cost_usd', 0.0),
        usage.get('model'),
        usage.get('task_id')
    )

    # Periodic summary (not every call)
    if usage.get('tokens_out', 0) > 5000:  # Only report significant calls
        msg = (
            f"🪙 <b>Token Usage — {week_id}</b>\n"
            f"Agent: {usage.get('agent_key')}\n"
            f"Provider: {usage.get('provider')} | Model: {usage.get('model')}\n"
            f"In: {usage.get('tokens_in', 0):,} | Out: {usage.get('tokens_out', 0):,}\n"
            f"Cost: ${usage.get('cost_usd', 0):.4f}"
        )
        send_telegram(msg)


def deliver_session_complete(session_id: int, week_id: str,
                              tasks_count: int, disagreements_count: int,
                              research_count: int, tokens_in: int, tokens_out: int,
                              cost_usd: float, effectiveness: Dict = None) -> None:
    """
    Complete the deliberation session, record effectiveness metrics,
    and deliver final summary to Telegram + AnythingLLM.
    """
    complete_deliberation_session(
        session_id, 'completed', tasks_count, disagreements_count,
        research_count, tokens_in, tokens_out, cost_usd
    )

    # Record effectiveness metrics
    if effectiveness:
        for metric_name, value in effectiveness.items():
            try:
                metric = EffectivenessMetric(metric_name)
                record_effectiveness_metric(session_id, week_id, metric.value, value)
            except ValueError:
                pass  # Unknown metric, skip

    # Telegram final summary
    msg = (
        f"✅ <b>Saturday Deliberation Complete — {week_id}</b>\n"
        f"Tasks deliberated: {tasks_count}\n"
        f"Disagreements found: {disagreements_count}\n"
        f"Deep research topics: {research_count}\n"
        f"Tokens: {tokens_in:,} in / {tokens_out:,} out\n"
        f"Cost: ${cost_usd:.4f}\n"
        f"Consensus rate: {effectiveness.get('consensus_rate', 'N/A') if effectiveness else 'N/A'}%"
    )
    send_telegram(msg)

    # AnythingLLM: comprehensive session document
    summary_parts = [
        f"# Saturday Deliberation Complete — {week_id}",
        f"## Summary",
        f"- Tasks deliberated: {tasks_count}",
        f"- Disagreements: {disagreements_count}",
        f"- Deep research topics: {research_count}",
        f"- Tokens in: {tokens_in:,} | Tokens out: {tokens_out:,}",
        f"- Cost: ${cost_usd:.4f}",
        f"## Effectiveness Metrics",
    ]
    if effectiveness:
        for k, v in effectiveness.items():
            summary_parts.append(f"- {k}: {v}")
    else:
        summary_parts.append("- (metrics pending)")

    post_to_anythingllm(
        f"Saturday Deliberation Summary — {week_id}",
        "\n".join(summary_parts),
        tags=['saturday-deliberation', 'summary', 'effectiveness', week_id]
    )


def deliver_effectiveness_report(week_id: str) -> None:
    """
    Generate and deliver weekly effectiveness report.
    Queries PostgreSQL effectiveness tables, posts to Telegram + AnythingLLM.
    """
    from deliberation_store import get_conn

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT metric_name, AVG(metric_value) as avg_val, COUNT(*) as samples,
                       MIN(metric_value) as min_val, MAX(metric_value) as max_val
                FROM deliberation_effectiveness
                WHERE week_id = %s
                GROUP BY metric_name
                ORDER BY metric_name
            """, (week_id,))
            rows = cur.fetchall()

    if not rows:
        send_telegram(f"📊 No effectiveness data for {week_id} yet.")
        return

    # Telegram summary
    lines = [f"📊 <b>Effectiveness Report — {week_id}</b>"]
    for r in rows:
        lines.append(f"• {r['metric_name']}: avg={r['avg_val']:.2f} (n={r['samples']}, range {r['min_val']:.2f}–{r['max_val']:.2f})")
    send_telegram("\n".join(lines))

    # AnythingLLM detailed report
    md = [f"# Effectiveness Report — {week_id}\n"]
    for r in rows:
        md.append(f"## {r['metric_name']}")
        md.append(f"- Average: {r['avg_val']:.2f}")
        md.append(f"- Samples: {r['samples']}")
        md.append(f"- Range: {r['min_val']:.2f} – {r['max_val']:.2f}\n")
    post_to_anythingllm(
        f"Effectiveness Report — {week_id}",
        "\n".join(md),
        tags=['saturday-deliberation', 'effectiveness', 'weekly-review', week_id]
    )


# ============================================================
# Quick test
# ============================================================
if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 output_delivery.py <test>")
        sys.exit(1)

    if sys.argv[1] == 'test':
        init_deliberation_tables()
        print("Tables initialized")

        # Test Telegram
        send_telegram("🧪 Saturday Deliberation delivery test — PostgreSQL + Telegram + AnythingLLM")
        print("Telegram test sent")

        # Test AnythingLLM
        post_to_anythingllm("Saturday Deliberation Test", "Test document from output_delivery.py", ['test'])
        print("AnythingLLM test posted")

        # Test session flow
        session_id = deliver_session_start('2026-W29', 'nemotron-3-ultra', ['deepseek', 'nemotron'], {'cpu_percent': 45, 'ram_gb': 64})
        print(f"Session created: {session_id}")

        deliver_tasks(session_id, [{
            'task_id': 1, 'topic': 'GPU procurement', 'category': 'infra',
            'priority': 'high', 'tags': ['gpu', 'training'], 'agents_consulted': ['altair', 'lyra'],
            'opinions': {'altair': {'position': 'buy H100', 'confidence': 'HIGH'}},
            'consensus': True, 'hardware_context': 'training pipeline'
        }], '2026-W29')
        print("Task delivered")

        deliver_disagreements(session_id, [{
            'task_id': 1, 'topic': 'GPU budget', 'category': 'infra',
            'agent_positions': {'altair': {'position': 'H100', 'confidence': 'HIGH'},
                               'meghan-gamma': {'position': 'A100 80GB', 'confidence': 'MEDIUM'}},
            'severity': 'high', 'suggested_resolution': 'Cost-benefit analysis needed'
        }], '2026-W29')
        print("Disagreement delivered")

        deliver_session_complete(session_id, '2026-W29', 1, 1, 0, 1000, 500, 0.01,
                                  {'consensus_rate': 50.0, 'tasks_per_session': 1})
        print("Session completed")