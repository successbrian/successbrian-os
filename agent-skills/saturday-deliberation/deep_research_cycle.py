#!/usr/bin/env python3
"""
Deep Research Cycle Module — Weekly topic selection, prior week review, and "gold" discovery evaluation.

Integrates with Saturday Deliberation skill for automated weekly deep research.
"""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
from enum import Enum

DEEP_RESEARCH_DIR = Path('/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/deep_research')
DEEP_RESEARCH_DIR.mkdir(parents=True, exist_ok=True)

RESEARCH_LOG = DEEP_RESEARCH_DIR / 'research_log.json'
RESEARCH_WORKSPACE = DEEP_RESEARCH_DIR / 'workspace'
RESEARCH_WORKSPACE.mkdir(parents=True, exist_ok=True)


class ResearchStatus(Enum):
    PROPOSED = "proposed"
    SELECTED = "selected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    REJECTED = "rejected"


@dataclass
class ResearchTopic:
    id: str
    title: str
    description: str
    proposed_by: str
    proposed_at: str
    status: str = ResearchStatus.PROPOSED.value
    selected_week: Optional[str] = None
    assigned_agent: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    findings_path: Optional[str] = None
    gold_discoveries: List[str] = field(default_factory=list)
    knowledge_gaps_filled: List[str] = field(default_factory=list)
    new_questions_raised: List[str] = field(default_factory=list)
    usefulness_score: Optional[int] = None  # 1-10, assessed during review
    notes: str = ""


@dataclass
class WeeklyResearchCycle:
    week_id: str  # YYYY-WW format
    week_start: str
    week_end: str
    selected_topics: List[str] = field(default_factory=list)  # topic IDs
    review_notes: str = ""
    gold_discoveries: List[str] = field(default_factory=list)
    action_items: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def get_week_id(date: Optional[datetime] = None) -> str:
    """Get ISO week ID (YYYY-WW)."""
    if date is None:
        date = datetime.now(timezone.utc)
    return date.strftime('%G-W%V')


def load_research_log() -> Dict[str, Any]:
    """Load research log from disk."""
    if RESEARCH_LOG.exists():
        return json.loads(RESEARCH_LOG.read_text())
    return {'topics': {}, 'cycles': {}}


def save_research_log(log: Dict[str, Any]):
    """Save research log to disk."""
    RESEARCH_LOG.write_text(json.dumps(log, indent=2))


def propose_topic(title: str, description: str, proposed_by: str) -> ResearchTopic:
    """Propose a new research topic."""
    log = load_research_log()
    topic_id = f"research_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    
    topic = ResearchTopic(
        id=topic_id,
        title=title,
        description=description,
        proposed_by=proposed_by,
        proposed_at=datetime.now(timezone.utc).isoformat()
    )
    
    log['topics'][topic_id] = asdict(topic)
    save_research_log(log)
    return topic


def select_weekly_topics(week_id: str, topic_ids: List[str], assigned_agents: Optional[Dict[str, str]] = None) -> WeeklyResearchCycle:
    """Select topics for the current week's deep research."""
    log = load_research_log()
    week_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    week_end = week_start + timedelta(days=7)
    
    cycle = WeeklyResearchCycle(
        week_id=week_id,
        week_start=week_start.isoformat(),
        week_end=week_end.isoformat(),
        selected_topics=topic_ids
    )
    
    for topic_id in topic_ids:
        if topic_id in log['topics']:
            log['topics'][topic_id]['status'] = ResearchStatus.SELECTED.value
            log['topics'][topic_id]['selected_week'] = week_id
            if assigned_agents and topic_id in assigned_agents:
                log['topics'][topic_id]['assigned_agent'] = assigned_agents[topic_id]
                log['topics'][topic_id]['status'] = ResearchStatus.IN_PROGRESS.value
                log['topics'][topic_id]['started_at'] = datetime.now(timezone.utc).isoformat()
    
    log['cycles'][week_id] = asdict(cycle)
    save_research_log(log)
    return cycle


def complete_research(topic_id: str, findings_path: str, gold_discoveries: List[str], 
                      knowledge_gaps_filled: List[str], new_questions: List[str]):
    """Mark a research topic as completed with findings."""
    log = load_research_log()
    if topic_id not in log['topics']:
        raise ValueError(f"Topic {topic_id} not found")
    
    log['topics'][topic_id]['status'] = ResearchStatus.COMPLETED.value
    log['topics'][topic_id]['completed_at'] = datetime.now(timezone.utc).isoformat()
    log['topics'][topic_id]['findings_path'] = findings_path
    log['topics'][topic_id]['gold_discoveries'] = gold_discoveries
    log['topics'][topic_id]['knowledge_gaps_filled'] = knowledge_gaps_filled
    log['topics'][topic_id]['new_questions_raised'] = new_questions
    save_research_log(log)


def review_previous_week(week_id: str) -> Dict[str, Any]:
    """
    Review the previous week's deep research.
    Returns summary with gold discoveries, usefulness assessment, and new topic proposals.
    """
    log = load_research_log()
    prev_week = str(int(week_id.split('-W')[0]) * 100 + int(week_id.split('-W')[1]) - 1)
    # Handle year wrap-around
    if prev_week.endswith('-W00'):
        year = int(prev_week.split('-W')[0]) - 1
        prev_week = f"{year}-W52"
    
    if prev_week not in log['cycles']:
        return {'error': f'No cycle found for previous week {prev_week}'}
    
    prev_cycle = log['cycles'][prev_week]
    topic_ids = prev_cycle.get('selected_topics', [])
    
    completed_topics = []
    gold_discoveries = []
    usefulness_scores = []
    all_new_questions = []
    
    for topic_id in topic_ids:
        topic = log['topics'].get(topic_id)
        if topic and topic['status'] == ResearchStatus.COMPLETED.value:
            completed_topics.append(topic)
            gold_discoveries.extend(topic.get('gold_discoveries', []))
            all_new_questions.extend(topic.get('new_questions_raised', []))
            if topic.get('usefulness_score'):
                usefulness_scores.append(topic['usefulness_score'])
    
    avg_usefulness = sum(usefulness_scores) / len(usefulness_scores) if usefulness_scores else 0
    
    # Generate new topic proposals from new questions
    new_proposals = []
    for q in all_new_questions[:5]:  # Top 5 questions become new proposals
        new_proposals.append({
            'title': f"Deep dive: {q[:80]}",
            'description': f"Follow-up from previous week's research: {q}",
            'proposed_by': 'weekly_review'
        })
    
    return {
        'previous_week': prev_week,
        'completed_topics': len(completed_topics),
        'gold_discoveries': gold_discoveries,
        'avg_usefulness_score': round(avg_usefulness, 1),
        'new_questions': all_new_questions,
        'proposed_topics': new_proposals,
        'review_summary': f"Reviewed {len(completed_topics)} completed topics from {prev_week}. "
                          f"Found {len(gold_discoveries)} gold discoveries. "
                          f"Avg usefulness: {avg_usefulness:.1f}/10. "
                          f"Generated {len(new_proposals)} new topic proposals."
    }


def assess_topic_usefulness(topic_id: str, score: int, notes: str = ""):
    """Assess usefulness of completed research (1-10 scale)."""
    log = load_research_log()
    if topic_id not in log['topics']:
        raise ValueError(f"Topic {topic_id} not found")
    
    log['topics'][topic_id]['usefulness_score'] = max(1, min(10, score))
    log['topics'][topic_id]['notes'] = notes
    save_research_log(log)


def get_pending_topics(limit: int = 10) -> List[ResearchTopic]:
    """Get topics that are proposed but not yet selected."""
    log = load_research_log()
    pending = []
    for topic_data in log['topics'].values():
        if topic_data['status'] == ResearchStatus.PROPOSED.value:
            pending.append(ResearchTopic(**topic_data))
    # Sort by proposed_at (oldest first)
    pending.sort(key=lambda t: t.proposed_at)
    return pending[:limit]


def get_current_week_cycle() -> Optional[WeeklyResearchCycle]:
    """Get the current week's research cycle."""
    week_id = get_week_id()
    log = load_research_log()
    if week_id in log['cycles']:
        return WeeklyResearchCycle(**log['cycles'][week_id])
    return None


def generate_weekly_review_report(week_id: Optional[str] = None) -> str:
    """Generate a markdown report for the weekly review."""
    if week_id is None:
        week_id = get_week_id()
    
    log = load_research_log()
    cycle = log['cycles'].get(week_id)
    if not cycle:
        return f"No research cycle found for week {week_id}"
    
    review = review_previous_week(week_id)
    
    report = f"""# Weekly Deep Research Review — {week_id}

## Current Week Selected Topics
"""
    for topic_id in cycle['selected_topics']:
        topic = log['topics'].get(topic_id, {})
        report += f"- **{topic.get('title', topic_id)}** — {topic.get('status', 'unknown')}"
        if topic.get('assigned_agent'):
            report += f" (assigned: {topic['assigned_agent']})"
        report += "\n"
    
    report += f"""
## Previous Week Review ({review.get('previous_week', 'N/A')})
- Completed topics: {review.get('completed_topics', 0)}
- Gold discoveries: {len(review.get('gold_discoveries', []))}
- Average usefulness: {review.get('avg_usefulness_score', 0)}/10

### Gold Discoveries
"""
    for gold in review.get('gold_discoveries', []):
        report += f"- {gold}\n"
    
    report += f"""
### New Questions Raised
"""
    for q in review.get('new_questions', []):
        report += f"- {q}\n"
    
    report += f"""
## Proposed Topics for Next Week
"""
    for prop in review.get('proposed_topics', []):
        report += f"- **{prop['title']}** — {prop['description'][:100]}...\n"
    
    report += f"""
## Review Summary
{review.get('review_summary', 'No summary available.')}
"""
    
    # Save report
    report_path = RESEARCH_WORKSPACE / f"weekly_review_{week_id}.md"
    report_path.write_text(report)
    
    return report


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 deep_research_cycle.py <command> [args...]")
        print("Commands: propose, select, complete, review, report, pending")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "propose":
        if len(sys.argv) < 4:
            print("Usage: propose <title> <description> <proposed_by>")
            sys.exit(1)
        topic = propose_topic(sys.argv[2], sys.argv[3], sys.argv[4])
        print(f"Proposed: {topic.id} - {topic.title}")
    
    elif cmd == "select":
        week_id = sys.argv[2] if len(sys.argv) > 2 else get_week_id()
        topic_ids = sys.argv[3].split(',') if len(sys.argv) > 3 else []
        agents = {}
        if len(sys.argv) > 4:
            for pair in sys.argv[4].split(','):
                if ':' in pair:
                    tid, agent = pair.split(':', 1)
                    agents[tid] = agent
        cycle = select_weekly_topics(week_id, topic_ids, agents)
        print(f"Selected {len(cycle.selected_topics)} topics for {cycle.week_id}")
    
    elif cmd == "complete":
        if len(sys.argv) < 7:
            print("Usage: complete <topic_id> <findings_path> <gold_discoveries_json> <gaps_json> <questions_json>")
            sys.exit(1)
        complete_research(
            sys.argv[2], sys.argv[3], 
            json.loads(sys.argv[4]), json.loads(sys.argv[5]), json.loads(sys.argv[6])
        )
        print(f"Completed: {sys.argv[2]}")
    
    elif cmd == "review":
        week_id = sys.argv[2] if len(sys.argv) > 2 else get_week_id()
        review = review_previous_week(week_id)
        print(json.dumps(review, indent=2))
    
    elif cmd == "report":
        week_id = sys.argv[2] if len(sys.argv) > 2 else get_week_id()
        report = generate_weekly_review_report(week_id)
        print(report)
    
    elif cmd == "pending":
        pending = get_pending_topics(10)
        for t in pending:
            print(f"- {t.id}: {t.title} (by {t.proposed_by} at {t.proposed_at[:10]})")
    
    elif cmd == "assess":
        if len(sys.argv) < 4:
            print("Usage: assess <topic_id> <score_1_10> [notes]")
            sys.exit(1)
        assess_topic_usefulness(sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "")
        print(f"Assessed {sys.argv[2]} with score {sys.argv[3]}")
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)