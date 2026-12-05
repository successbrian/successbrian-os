#!/usr/bin/env python3
"""
Huddle Orchestrator v2
- Multi-round persisted deliberation between two agents
- Uses ecosystem_central tables exactly as defined
- Loads agent context from profile SOUL.md/memory
- Supports resume, decisions, tasks, and knowledge sharing
- POST-HUDDLE: Updates both agents' MEMORY.md, broadcasts to knowledge_bridge,
  writes agent_dreams, triggers follow-up huddles
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "user": "successbrian",
    "database": "ecosystem_central",
}

ALTAIR_DB_CONFIG = {
    "host": "localhost",
    "user": "successbrian",
    "database": "altair",
}

HERMES_BIN = os.environ.get("HERMES_BIN", "hermes")
PROFILES_DIR = os.path.expanduser("~/.hermes/profiles")


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def ensure_session(cur, left_agent, right_agent, focus, goals):
    cur.execute(
        """
        INSERT INTO public.huddle_sessions
            (left_agent, right_agent, status, summary, focus, left_agent_goal, right_agent_goal, initiated_by)
        VALUES (%s, %s, 'active', %s, %s, %s, %s, 'brian')
        RETURNING id, started_at
        """,
        (
            left_agent,
            right_agent,
            goals.get("summary", ""),
            focus,
            goals.get("left_agent_goal", ""),
            goals.get("right_agent_goal", ""),
        ),
    )
    row = cur.fetchone()
    return row[0], row[1]


def insert_message(cur, session_id, agent, content, topic, round_num, response_time_ms=None):
    cur.execute(
        """
        INSERT INTO public.huddle_messages
            (session_id, topic, round_num, agent, content, response_time_ms, spoken_at)
        VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """,
        (session_id, topic, round_num, agent, content, response_time_ms),
    )


def insert_agreement(cur, session_id, topic, agreement, agreed_by, unresolved=None):
    cur.execute(
        """
        INSERT INTO public.huddle_agreements
            (session_id, topic, agreement, unresolved, agreed_by, decided_at)
        VALUES (%s, %s, %s, %s, %s, NOW())
        """,
        (session_id, topic, agreement, unresolved, agreed_by),
    )


def insert_task(cur, session_id, agent, task, source_topic, sbos_goal_id=None):
    cur.execute(
        """
        INSERT INTO public.huddle_tasks
            (session_id, agent, task, source_topic, sbos_goal_id, status, created_at)
        VALUES (%s, %s, %s, %s, %s, 'pending', NOW())
        """,
        (session_id, agent, task, source_topic, sbos_goal_id),
    )


def send_agent_message(from_agent, to_agent, message_type, subject, body):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO public.agent_messages
            (from_agent, to_agent, message_type, priority, subject, body, created_at)
        VALUES (%s, %s, %s, 'normal', %s, %s, NOW())
        """,
        (from_agent, to_agent, message_type, subject, body),
    )
    conn.commit()
    cur.close()
    conn.close()


def load_profile_context(profile_name):
    soul_path = os.path.join(PROFILES_DIR, profile_name, "SOUL.md")
    memory_path = os.path.join(PROFILES_DIR, profile_name, "memories", "MEMORY.md")
    context = ""
    for path in [soul_path, memory_path]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                context += f"\n\n--- {os.path.basename(path)} ---\n" + f.read()
    return context.strip() or f"No SOUL.md or MEMORY.md found for {profile_name}."


def build_prompt(agent, context, role, round_num, topic, history):
    system_role = "left_agent" if role == "left" else "right_agent"
    prompt = (
        f"You are {agent} in a persisted VP huddle.\n"
        f"Role: {system_role}\n"
        f"Topic: {topic}\n"
        f"Round: {round_num}\n\n"
        f"## Your Context\n{context}\n\n"
        f"## Huddle History\n"
    )
    for turn in history[-6:]:
        prompt += f"- {turn['agent']}: {turn['content']}\n"
    prompt += (
        "\nProvide a concise, decision-oriented contribution for this round. "
        "If you identify a decision, start it with DECISION:. "
        "If you identify a task, start it with TASK:."
    )
    return prompt


def run_agent_turn(agent, prompt, timeout=180):
    prompt_path = None
    try:
        if len(prompt) > 60000:
            prompt_path = f"/tmp/huddle_prompt_{agent}_{os.getpid()}.txt"
            with open(prompt_path, "w", encoding="utf-8") as f:
                f.write(prompt)
            query = f"Read the huddle prompt from {prompt_path} and respond as {agent} in this persisted VP huddle. Follow the instructions in that file exactly."
            cmd = [
                HERMES_BIN,
                "--profile",
                agent,
                "chat",
                "-q",
                query,
                "--provider",
                "kilocode",
                "-m",
                "stepfun/step-3.7-flash:free",
            ]
        else:
            query = prompt
            cmd = [
                HERMES_BIN,
                "--profile",
                agent,
                "chat",
                "-q",
                query,
                "--provider",
                "kilocode",
                "-m",
                "stepfun/step-3.7-flash:free",
            ]
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if result.returncode != 0 or "HTTP 402" in result.stdout or "HTTP 402" in result.stderr or "Out of credits" in result.stdout or "Out of credits" in result.stderr:
            return f"{agent}: [huddle-turn-blocked: {result.stdout[:120] or result.stderr[:120]}]"
        return result.stdout.strip() or result.stderr.strip()
    except subprocess.TimeoutExpired:
        return f"{agent}: [timeout]"
    finally:
        if prompt_path and os.path.exists(prompt_path):
            try:
                os.remove(prompt_path)
            except OSError:
                pass


ACTION_KEYWORDS = {
    "DECISION": "decision",
    "TASK": "task",
    "RECOMMENDATION": "task",
    "VERIFICATION": "task",
}

# TUI / boilerplate lines that are never actionable
_NOISE_PREFIXES = (
    "Resume this session", "Session:", "Duration:", "Messages:",
    "Query:", "Initializing", "⚕", "📚", "📖", "Reasoning",
)


def _clean_line(line):
    """Strip leading whitespace + TUI box-drawing/decor characters."""
    return line.strip().lstrip("│┊└┌├─╭╰┃┏┓┗┛┣┫┻┳┋ \t").strip()


def _classify_action(line):
    """Return (kind, text) if the line is an actionable DECISION/TASK/etc,
    else None. kind is 'decision' or 'task'."""
    clean = _clean_line(line)
    if not clean:
        return None
    for noise in _NOISE_PREFIXES:
        if clean.startswith(noise):
            return None
    for keyword, kind in ACTION_KEYWORDS.items():
        if clean.startswith(keyword) and (
            len(clean) == len(keyword) or clean[len(keyword)] in ": \t"
        ):
            rest = clean[len(keyword):].lstrip(": \t").strip()
            if rest:
                return kind, rest
    return None


def parse_decisions_and_tasks(content):
    decisions = []
    tasks = []
    seen = set()
    for line in content.splitlines():
        result = _classify_action(line)
        if result is None:
            continue
        kind, text = result
        if text in seen:
            continue
        seen.add(text)
        if kind == "decision":
            decisions.append(text)
        else:
            tasks.append(text)
    return decisions, tasks


def load_profile_memory(agent):
    """Load agent's MEMORY.md content"""
    memory_path = os.path.join(PROFILES_DIR, agent, "memories", "MEMORY.md")
    if os.path.exists(memory_path):
        with open(memory_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def save_profile_memory(agent, content):
    """Save agent's MEMORY.md content"""
    memory_path = os.path.join(PROFILES_DIR, agent, "memories", "MEMORY.md")
    os.makedirs(os.path.dirname(memory_path), exist_ok=True)
    with open(memory_path, "w", encoding="utf-8") as f:
        f.write(content)


def extract_huddle_learnings(session_id, left_agent, right_agent, topic, history):
    """Extract key learnings from huddle for MEMORY.md update"""
    learnings = []
    seen = set()
    for turn in history:
        agent = turn["agent"]
        content = turn["content"]
        round_num = turn["round"]
        for line in content.splitlines():
            result = _classify_action(line)
            if result is None:
                continue
            kind, text = result
            if text in seen:
                continue
            seen.add(text)
            if kind == "decision":
                learnings.append(f"DECISION [{topic}]: {text}")
            else:
                learnings.append(f"TASK [{topic}] for {agent}: {text}")
    return learnings


def update_agent_memory(agent, learnings, topic):
    """Append huddle learnings to agent's MEMORY.md"""
    current = load_profile_memory(agent)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    
    new_entry = f"\n\n## Huddle Learning: {topic} ({timestamp})\n"
    new_entry += f"Huddle with counterpart on {topic}:\n"
    for learning in learnings:
        new_entry += f"- {learning}\n"
    
    # Append to existing memory
    if current and not current.endswith("\n"):
        current += "\n"
    updated = current + new_entry
    
    save_profile_memory(agent, updated)


def get_altair_connection():
    return psycopg2.connect(**ALTAIR_DB_CONFIG)


def broadcast_knowledge_bridge(source_agent, target_agents, topic, learnings, decisions, tasks):
    """Broadcast huddle outcomes to knowledge_bridge for ecosystem-wide learning"""
    conn = get_altair_connection()
    cur = conn.cursor()
    
    message = f"Huddle: {topic}\n"
    message += f"Source: {source_agent}\n"
    if learnings:
        message += "Learnings:\n" + "\n".join(f"  - {l}" for l in learnings) + "\n"
    if decisions:
        message += "Decisions:\n" + "\n".join(f"  - {d}" for d in decisions) + "\n"
    if tasks:
        message += "Tasks:\n" + "\n".join(f"  - {t}" for t in tasks) + "\n"
    
    # Broadcast to all agents in ecosystem (altair DB schema: target, source, message)
    for target in target_agents:
        if target != source_agent:
            cur.execute(
                "INSERT INTO public.knowledge_bridge (target, source, message, created_at) VALUES (%s, %s, %s, NOW())",
                (target, source_agent, message)
            )
    
    # Also broadcast to 'all' for fleet-wide
    cur.execute(
        "INSERT INTO public.knowledge_bridge (target, source, message, created_at) VALUES (%s, %s, %s, NOW())",
        ('all', source_agent, message)
    )
    
    conn.commit()
    cur.close()
    conn.close()


def write_agent_dream(agent, topic, learnings, decisions, tasks, counterpart):
    """Write huddle summary to agent_dreams for overnight CEO review"""
    conn = get_altair_connection()
    cur = conn.cursor()
    
    # Ensure agent_dreams table exists in altair DB
    cur.execute("""
        CREATE TABLE IF NOT EXISTS public.agent_dreams (
            id SERIAL PRIMARY KEY,
            agent VARCHAR(100),
            category VARCHAR(50),
            training_topic INTEGER,
            title VARCHAR(200),
            content TEXT,
            key_findings JSONB,
            metadata JSONB,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)
    
    content = f"Huddle with {counterpart} on {topic}\n\n"
    if learnings:
        content += "Learnings:\n" + "\n".join(f"  - {l}" for l in learnings) + "\n\n"
    if decisions:
        content += "Decisions:\n" + "\n".join(f"  - {d}" for d in decisions) + "\n\n"
    if tasks:
        content += "Tasks:\n" + "\n".join(f"  - {t}" for t in tasks) + "\n\n"
    
    cur.execute("""
        INSERT INTO public.agent_dreams (agent, category, training_topic, title, content, key_findings, metadata, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
    """, (
        agent,
        "huddle",
        None,  # training_topic is INTEGER, use NULL
        f"Huddle with {counterpart}: {topic}",
        content,
        json.dumps(decisions + tasks) if decisions or tasks else json.dumps([]),
        json.dumps({"topic": topic, "counterpart": counterpart, "has_decisions": bool(decisions), "has_tasks": bool(tasks)})
    ))
    
    conn.commit()
    cur.close()
    conn.close()


def detect_followup_huddles(left_agent, right_agent, topic, decisions, tasks):
    """Scan decisions/tasks for cross-VP dependencies that need follow-up huddles"""
    followups = []
    
    # Keywords that suggest another VP needs to be involved
    cross_vp_keywords = {
        "dealsdesk": ["pricing", "deal", "flip", "grade", "procurement", "hardware", "eBay"],
        "oliabo-lead": ["geographic", "expansion", "campaign", "edina", "dallas", "phoenix", "lead", "enrichment"],
        "trafficstreemz": ["traffic", "conversion", "webinar", "trial", "GHT", "GotBackup", "Systeme.io", "ContactFlow"],
        "vera": ["enrichment", "holehe", "maigret", "social", "verify", "pipeline"],
        "meghan-alpha": ["strategic", "budget", "revenue", "priority", "resource", "approval"],
        "real-estate-lead": ["real estate", "property", "cash buyer", "lead", "opportunity"],
        "lyra": ["infrastructure", "monitoring", "health", "service", "gateway", "cron"],
    }
    
    all_text = " ".join(decisions + tasks).lower()
    
    for vp, keywords in cross_vp_keywords.items():
        if vp in [left_agent, right_agent]:
            continue
        if any(kw.lower() in all_text for kw in keywords):
            followups.append({
                "with": vp,
                "reason": f"Huddle on '{topic}' produced decisions/tasks relevant to {vp}",
                "keywords_matched": [kw for kw in keywords if kw.lower() in all_text]
            })
    
    return followups


def persist_followup_huddles(session_id, followups):
    """Persist detected follow-up huddles to public.huddle_followups (deduped).

    Detects only via keyword scan; persist so the next daily cycle / agenda
    generation can actually pick these up (previously they were only printed).
    """
    if not followups:
        return 0
    conn = get_connection()
    cur = conn.cursor()
    inserted = 0
    try:
        for fu in followups:
            vp = fu.get("with")
            reason = fu.get("reason", "")
            keywords = fu.get("keywords_matched", [])
            priority = fu.get("priority", "normal")
            # Dedup: skip if a pending follow-up for this session+VP already exists
            cur.execute(
                """
                SELECT id FROM public.huddle_followups
                WHERE source_huddle_id = %s AND followup_with_agent = %s AND status = 'pending'
                LIMIT 1
                """,
                (session_id, vp),
            )
            if cur.fetchone():
                continue
            cur.execute(
                """
                INSERT INTO public.huddle_followups
                    (source_huddle_id, followup_with_agent, reason, keywords_matched, priority, status)
                VALUES (%s, %s, %s, %s, %s, 'pending')
                """,
                (session_id, vp, reason, keywords, priority),
            )
            inserted += 1
        conn.commit()
        return inserted
    finally:
        cur.close()
        conn.close()


def run_huddle(left_agent, right_agent, focus, goals, rounds=3):
    left_context = load_profile_context(left_agent)
    right_context = load_profile_context(right_agent)
    topic = goals.get("summary", focus)

    conn = get_connection()
    cur = conn.cursor()
    session_id, started_at = ensure_session(cur, left_agent, right_agent, focus, goals)
    conn.commit()
    cur.close()
    conn.close()

    history = []
    seen_decisions = set()
    seen_tasks = set()
    for round_num in range(1, rounds + 1):
        for role, agent, context in [
            ("left", left_agent, left_context),
            ("right", right_agent, right_context),
        ]:
            prompt = build_prompt(agent, context, role, round_num, topic, history)
            content = run_agent_turn(agent, prompt)
            decisions, tasks = parse_decisions_and_tasks(content)
            decisions = [d for d in decisions if d not in seen_decisions]
            tasks = [t for t in tasks if t not in seen_tasks]
            seen_decisions.update(decisions)
            seen_tasks.update(tasks)
            conn = get_connection()
            cur = conn.cursor()
            insert_message(cur, session_id, agent, content, topic, round_num)
            for decision in decisions:
                insert_agreement(
                    cur,
                    session_id,
                    topic,
                    decision,
                    [left_agent, right_agent],
                    unresolved=None,
                )
            for task in tasks:
                insert_task(cur, session_id, agent, task, topic)
            conn.commit()
            cur.close()
            conn.close()
            history.append({"agent": agent, "content": content, "round": round_num})

            if agent == right_agent:
                send_agent_message(
                    from_agent=agent,
                    to_agent=left_agent,
                    message_type="huddle_update",
                    subject=f"Huddle update: {topic} round {round_num}",
                    body=content,
                )

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE public.huddle_sessions SET status='completed', ended_at=NOW(), rounds_total=%s, topics_count=GREATEST(topics_count,1) WHERE id=%s",
        (rounds, session_id),
    )
    conn.commit()
    cur.close()
    conn.close()
    
    # POST-HUDDLE: Update both agents' MEMORY.md
    all_decisions = []
    all_tasks = []
    seen_actions = set()
    for turn in history:
        for line in turn["content"].splitlines():
            result = _classify_action(line)
            if result is None:
                continue
            kind, text = result
            if text in seen_actions:
                continue
            seen_actions.add(text)
            if kind == "decision":
                all_decisions.append(text)
            else:
                all_tasks.append(text)
    
    learnings = extract_huddle_learnings(session_id, left_agent, right_agent, topic, history)
    
    # Update both agents' MEMORY.md
    update_agent_memory(left_agent, learnings, topic)
    update_agent_memory(right_agent, learnings, topic)
    
    # Broadcast to knowledge_bridge for ecosystem-wide learning
    all_agents = [left_agent, right_agent, "dealsdesk", "oliabo-lead", "trafficstreemz", "vera", "meghan-alpha", "real-estate-lead", "lyra"]
    broadcast_knowledge_bridge(left_agent, all_agents, topic, learnings, all_decisions, all_tasks)
    broadcast_knowledge_bridge(right_agent, all_agents, topic, learnings, all_decisions, all_tasks)
    
    # Write agent_dreams for overnight CEO review
    write_agent_dream(left_agent, topic, learnings, all_decisions, all_tasks, right_agent)
    write_agent_dream(right_agent, topic, learnings, all_decisions, all_tasks, left_agent)
    
    # Detect follow-up huddles needed
    followups = detect_followup_huddles(left_agent, right_agent, topic, all_decisions, all_tasks)
    if followups:
        print(f"FOLLOWUP_HUDDLES_NEEDED: {json.dumps(followups)}")
        inserted = persist_followup_huddles(session_id, followups)
        print(f"Follow-up huddles persisted: {inserted}")
    
    return session_id


def resume_huddle(session_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT left_agent, right_agent, summary, focus, left_agent_goal, right_agent_goal, rounds_total FROM public.huddle_sessions WHERE id=%s",
        (session_id,),
    )
    row = cur.fetchone()
    if not row:
        raise ValueError(f"Huddle session {session_id} not found")
    left_agent, right_agent, summary, focus, left_goal, right_goal, rounds_total = row
    cur.execute(
        "SELECT agent, content, round_num, spoken_at FROM public.huddle_messages WHERE session_id=%s ORDER BY spoken_at ASC",
        (session_id,),
    )
    history = [
        {"agent": r[0], "content": r[1], "round": r[2], "spoken_at": str(r[3])}
        for r in cur.fetchall()
    ]
    cur.close()
    conn.close()
    return {
        "session_id": session_id,
        "left_agent": left_agent,
        "right_agent": right_agent,
        "summary": summary,
        "focus": focus,
        "left_agent_goal": left_goal,
        "right_agent_goal": right_goal,
        "rounds_total": rounds_total,
        "history": history,
    }


def main():
    parser = argparse.ArgumentParser(description="Persisted huddle orchestrator")
    sub = parser.add_subparsers(dest="command")

    p_start = sub.add_parser("start")
    p_start.add_argument("left_agent")
    p_start.add_argument("right_agent")
    p_start.add_argument("--focus", required=True)
    p_start.add_argument("--summary", required=True)
    p_start.add_argument("--left-goal", default="")
    p_start.add_argument("--right-goal", default="")
    p_start.add_argument("--rounds", type=int, default=3)

    p_resume = sub.add_parser("resume")
    p_resume.add_argument("session_id")

    p_messages = sub.add_parser("messages")
    p_messages.add_argument("session_id")

    args = parser.parse_args()
    if args.command == "start":
        session_id = run_huddle(
            left_agent=args.left_agent,
            right_agent=args.right_agent,
            focus=args.focus,
            goals={
                "summary": args.summary,
                "left_agent_goal": args.left_goal,
                "right_agent_goal": args.right_goal,
            },
            rounds=args.rounds,
        )
        print(f"HUDDLE_SESSION_ID={session_id}")
    elif args.command == "resume":
        data = resume_huddle(args.session_id)
        print(json.dumps(data, ensure_ascii=True, indent=2)[:6000])
    elif args.command == "messages":
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT agent, content, round_num, spoken_at FROM public.huddle_messages WHERE session_id=%s ORDER BY spoken_at ASC",
            (args.session_id,),
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        for r in rows:
            print(f"[{r[2]}] {r[0]} @ {r[3]}: {r[1][:500]}")
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
