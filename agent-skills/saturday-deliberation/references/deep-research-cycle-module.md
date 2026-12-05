# Deep Research Cycle Module Reference — Saturday Deliberation v2.0.0

## Purpose
Weekly deep research workflow: topic proposal → selection → execution → review → gold discovery evaluation. Runs as part of Saturday deliberation.

## Data Models

### ResearchTopic
```python
@dataclass
class ResearchTopic:
    id: str
    title: str
    description: str
    proposed_by: str
    proposed_at: str  # ISO
    week_id: str      # "2026-W29"
    status: str       # proposed, selected, in_progress, completed, archived
    selected_at: Optional[str]
    completed_at: Optional[str]
    findings: str
    gold_discovery: bool
    gold_description: str
    confidence: str   # HIGH, MEDIUM, LOW
    tags: List[str]
```

### WeeklyReview
```python
@dataclass
class WeeklyReview:
    week_id: str
    reviewed_at: str
    previous_week_id: str
    topics_reviewed: List[str]
    gold_discoveries: List[Dict[str, Any]]
    action_items: List[str]
    next_week_focus: List[str]
```

## Storage

Directory: `~/.hermes/deep_research/week_YYYY_WW/`

```
week_2026_W29/
├── topics.json          # All topics for this week
├── reviews/             # Per-topic review files
├── weekly_review.md     # Generated review report
└── gold_discoveries.json
```

## Key Functions

### Topic Proposal (mid-week)
```python
propose_topic(
    title: str,
    description: str,
    proposed_by: str,
    tags: List[str] = None
) -> ResearchTopic
```

### Topic Selection (Saturday)
```python
select_weekly_topics(
    week_id: str,
    max_topics: int = 5,
    selector: str = "meghan-gamma"
) -> List[ResearchTopic]
```

### Research Completion (during week)
```python
complete_research(
    topic_id: str,
    findings: str,
    gold_discovery: bool,
    gold_description: str,
    confidence: str,
    completed_by: str
) -> ResearchTopic
```

### Weekly Review (Saturday)
```python
review_previous_week(previous_week_id: str) -> WeeklyReview
generate_weekly_review_report(week_id: str) -> str
```

### Utility
```python
get_week_id(date: Optional[datetime] = None) -> str  # "2026-W29"
get_pending_topics(week_id: Optional[str] = None) -> List[ResearchTopic]
get_gold_discoveries(week_id: Optional[str] = None) -> List[Dict]
```

## Week ID Format

ISO week date: `YYYY-WWW` (e.g., `2026-W29`)

```python
get_week_id()  # Current week
get_week_id(datetime(2026, 7, 13))  # "2026-W29"
```

## Weekly Cycle

```
Monday-Wednesday    → Agents propose topics via propose_topic()
Saturday 8am        → Meghan-Gamma selects 3-5 topics via select_weekly_topics()
Monday-Friday       → Agents execute research, call complete_research()
Saturday            → review_previous_week() + generate_weekly_review_report()
```

## Example Topic

```json
{
  "id": "topic_20260715_143022",
  "title": "Gemma 4 12B Fine-tuning for Real Estate Lead Gen",
  "description": "Evaluate LoRA vs full fine-tune on 10k lead examples. Compare 4bit vs 8bit quantization impact on extraction accuracy.",
  "proposed_by": "altair",
  "proposed_at": "2026-07-15T14:30:22+00:00",
  "week_id": "2026-W29",
  "status": "selected",
  "selected_at": "2026-07-18T08:15:00+00:00",
  "completed_at": "2026-07-22T16:45:00+00:00",
  "findings": "LoRA rank 64 with 4bit quantization achieves 94% extraction accuracy vs 96% full fine-tune. 40x faster training. Recommend LoRA 4bit for production.",
  "gold_discovery": true,
  "gold_description": "LoRA 4bit on Gemma 4 12B matches full fine-tune quality for structured extraction tasks at 1/40th compute cost.",
  "confidence": "HIGH",
  "tags": ["fine-tuning", "gemma-4", "real-estate", "quantization", "lora"]
}
```

## Gold Discovery Criteria

A "gold discovery" is a finding that:
1. **Changes approach** — alters how we build/deploy/operate
2. **Saves significant resources** — compute, time, money, human effort
3. **Unlocks new capability** — enables something previously impossible
4. **Validates/invalidates major assumption** — pivots strategy

Examples:
- "LoRA 4bit matches full fine-tune for extraction" → saves 40x GPU hours
- "H100 80GB x2 handles 12B param training at batch 4" → informs procurement
- "Nemotron on KiloCode exhausts at 500 req/day" → drives local model migration

## Weekly Review Report Format

```
# Weekly Deep Research Review — 2026-W29 (2026-07-13 to 2026-07-19)

## Executive Summary
- **Topics Proposed**: 8
- **Topics Selected**: 5
- **Topics Completed**: 4
- **Gold Discoveries**: 2
- **Action Items**: 3

## Gold Discoveries
### 1. LoRA 4bit on Gemma 4 12B matches full fine-tune for extraction
- **Topic**: Gemma 4 12B Fine-tuning for Real Estate Lead Gen
- **Impact**: 40x training speedup, same accuracy
- **Action**: Update procurement for H100 x2 (was planning H100 x4)
- **Confidence**: HIGH

### 2. Nemotron-3-Ultra exhausts at ~500 req/day on Kilo free tier
- **Topic**: Provider Exhaustion Patterns for Kilo Gateway
- **Impact**: Deliberation runs need local fallback for Lyra/Oliabo
- **Action**: Enable LM Studio local models for non-critical agents
- **Confidence**: HIGH

## Completed Topics
| Topic | Status | Gold? | Confidence | Key Finding |
|-------|--------|-------|------------|-------------|
| Gemma 4 12B Fine-tuning | completed | ✅ | HIGH | LoRA 4bit = full FT |
| Kilo Exhaustion Patterns | completed | ✅ | HIGH | ~500 req/day limit |
| Tax Lien Market GA/MN | completed | ❌ | MEDIUM | 17 opportunities found |
| Mobile Home Lead Gen | in_progress | - | - | 51 listings captured |
| H100 Procurement Timing | completed | ❌ | HIGH | Q3 2026 delivery |

## Action Items for Next Week
1. [ ] Switch Lyra/Oliabo to LM Studio local models
2. [ ] Update procurement: H100 x2 (not x4) for Gemma 4 fine-tunes
3. [ ] Propose topic: "Mobile home park valuation automation"
4. [ ] Schedule H100 order for Q3 delivery

## Next Week Focus Areas
- Local model benchmarking (Nemotron vs Gemma vs Qwen on consumer GPUs)
- Mobile home lead pipeline automation
- Tax lien auction calendar integration
```

## Integration with Saturday Deliberation

Called from `saturday_deliberation.py`:
```python
# At start: review previous week
review = review_previous_week(get_week_id() - 1 week)
# Inject into agent context

# At end: generate report for this week
report = generate_weekly_review_report(get_week_id())
# Delivered via output_delivery.py
```

## CLI Usage

```bash
python3 deep_research_cycle.py propose "Topic Title" "Description" altair "tag1,tag2"
python3 deep_research_cycle.py select 2026-W29 5 meghan-gamma
python3 deep_research_cycle.py complete topic_20260715_143022 "Findings..." true "Gold desc" HIGH altair
python3 deep_research_cycle.py review 2026-W28
python3 deep_research_cycle.py report 2026-W29
python3 deep_research_cycle.py pending 2026-W29
python3 deep_research_cycle.py gold 2026-W29
```

## Key Insights from v2.0.0 Session

1. **Week ID format is ISO week** — `get_week_id()` returns "YYYY-WWW"
2. **Selector is Meghan-Gamma** — `select_weekly_topics()` defaults to her
3. **Gold discoveries drive procurement/training changes** — direct feedback loop
4. **Topics persist across weeks** — `status` tracks lifecycle
5. **Review output feeds next week's proposals** — continuous improvement
6. **Confidence levels matter** — HIGH gold discoveries get immediate action