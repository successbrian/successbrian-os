# Debugging Patterns — Saturday Deliberation v2.0.0 Session (Jul 18, 2026)

## Parallel Agent Execution via delegate_task

**Pattern**: Use `delegate_task` at the task level (each task gets parallel agents), not at the agent level.

```python
# WRONG: delegate_task at agent level (causes issues)
results = delegate_task(tasks=[agent_task for agent_task in agent_tasks])

# RIGHT: delegate_task at task level, agents run sequentially within each subagent
task_subtasks = []
for task in tasks:
    agent_tasks = [
        {"goal": f"Altair perspective on {task['topic']}", "context": {...}, "toolsets": ["web", "terminal"]},
        {"goal": f"Meghan-Gamma perspective on {task['topic']}", "context": {...}, "toolsets": ["web", "terminal"]},
        {"goal": f"Lyra perspective on {task['topic']}", "context": {...}, "toolsets": ["web", "terminal"]},
    ]
    task_subtasks.append({
        "goal": f"Deliberate on task {task['id']}: {task['topic']}",
        "context": f"Task: {task}\nAgents: {agent_tasks}",
        "toolsets": ["web", "terminal"]
    })

parallel_results = delegate_task(tasks=task_subtasks)
```

**Key insight**: Each subagent runs the full agent simulation internally. Don't try to parallelize the 3 agents inside one task — parallelize the tasks themselves.

## Token Accounting Integration

**Daily recording pattern**: Call `record_deliberation_tokens()` after each task's agents complete.

```python
from token_accounting import record_deliberation_tokens, format_daily_report
from deep_research_cycle import get_week_id

week_id = get_week_id()
for task_result in task_results:
    record_deliberation_tokens(
        task_id=task_result['id'],
        agent_results=task_result['agent_results'],
        week_id=week_id,
        provider=task_result.get('provider', 'kilocode'),
        model=task_result.get('model', 'nemotron-3-ultra')
    )

# Generate reports
daily = format_daily_report()
weekly = format_weekly_report(week_id)
```

**Self-sufficiency target**: Weekly ecosystem tokens / total tokens ≥ 90%.

## Procurement Planning Patterns

**Device proposal** (GPU example):
```python
propose_device(
    name="H100 80GB x2",
    device_type=DeviceType.GPU,
    specs={"gpu": "H100", "vram_gb": 80, "count": 2},
    estimated_cost=60000,
    priority=1,
    proposed_by="altair",
    purpose="Training Gemma 4 12B fine-tunes",
    links=["https://www.nvidia.com/en-us/data-center/h100/"]
)
```

**Model proposal**:
```python
propose_model(
    name="gemma-4-12b-ft",
    model_id="gemma-4-12b-ft",
    base_model="google/gemma-4-12b",
    size_b=12,
    quantization="4bit",
    vram_required_gb=48,
    ram_required_gb=64,
    proposed_by="altair",
    purpose="Real estate lead generation fine-tune",
    deployment_target="production"
)
```

**Training job queue**:
```python
queue_training_job(
    model_plan_id=model.id,
    dataset="/data/real_estate_leads.jsonl",
    epochs=3,
    batch_size=4,
    learning_rate=2e-5,
    gpu_hours_estimate=200,
    gpu_type="H100",
    priority=2
)
```

## Deep Research Cycle Integration

**Weekly cycle** (runs every Saturday):
1. `propose_topic()` — agents propose research topics mid-week
2. `select_weekly_topics()` — Meghan-Gamma selects 3-5 topics
3. `complete_research()` — agents complete research during week
4. `review_previous_week()` — Saturday: review last week's discoveries
5. `generate_weekly_review_report()` — produce summary

## Common Pitfalls Fixed

| Issue | Fix |
|-------|-----|
| `delegate_task` not available in dry-run | Wrap in try/except, fall back to sequential |
| GPU count extraction failed on `x` key | Handle both `count` and `x` keys in specs |
| `approve_device()` signature mismatch | Use `device_id, approved_by` (not 3 args) |
| `get_next_available_provider()` missing | Added to provider_fallback.py |
| KeyError on `decided_by` in decisions log | Use `.get('decided_by', 'unknown')` |
| Import errors in dry-run | Guard imports with try/except |

## File Structure (v2.0.0)

```
saturday-deliberation/
├── SKILL.md
├── saturday_gate.py           # cron wrapper (time-gated)
├── saturday_deliberation.py   # main runner (v2: parallel, token accounting, procurement, deep research, output delivery)
├── agent_personas.py          # 7 agent system prompts
├── provider_fallback.py       # provider chain + get_next_available_provider()
├── hardware_state.py          # sensors, rocm-smi, nvidia-smi, free, lscpu
├── verification_loop.py       # Did-It-Work tracking + Gamma bridge
├── token_accounting.py        # NEW: cloud vs ecosystem token tracking
├── procurement_planning.py    # NEW: device/model/training queue
├── deep_research_cycle.py     # NEW: weekly research cycle
├── output_delivery.py         # NEW: Telegram + AnythingLLM delivery
├── references/
│   ├── cli-patterns-jul18-2026.md
│   └── debugging-patterns-jul18-2026.md  (this file)
└── data/
    ├── tasks.json
    ├── deliberation_log.json
    ├── token_accounting/      # daily JSON logs
    ├── procurement/           # procurement_log.json
    └── deep_research/         # week_YYYY_WW/
```

## Testing Commands

```bash
# Dry run (no external calls)
python3 saturday_deliberation.py --dry-run --max-tasks 2

# Full run (requires providers configured)
python3 saturday_deliberation.py --max-tasks 5

# Verify tasks
python3 saturday_deliberation.py --verify

# Retire stale crons
python3 saturday_deliberation.py --retire-stale-crons
```

## Provider Auth Check

```bash
hermes auth list --profile altair
# Look for "exhausted" status on providers
```