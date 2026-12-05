# Free Coding Agent — Local Model Pipeline

Multi-pass coding agent using only local Ollama models. $0 per task. Replaces CrewAI text agents for actual code generation.

## Architecture

```
Task Queue (successbrian_os.tasks, status='backlog')
     │
     ▼
PASS 1: PLAN — qwen2.5-coder:32b (19GB)
  "Break this task into exact steps. List files to create,
   functions to write, tests to validate."
  Output: numbered implementation plan
     │
     ▼
PASS 2: BUILD — qwen2.5:14b (9GB) or qwen2.5:7b (4.7GB)
  "Write the code. Output ONLY the code. Then I will run it."
  → writes actual .py files to disk
  → creates test files
  → writes config/schema if needed
     │
     ▼
PASS 3: VERIFY — terminal execution
  • python3 -m pytest tests/ -x --timeout=30
  • python3 -c "import solution; assert solution.X" (smoke test)
  • git diff --stat (were files actually changed?)
  
  PASS → go to REVIEW
  FAIL → feed errors back to PASS 2 + retry (max 5 loops)
     │
     ▼
PASS 4: REVIEW — gemma4:26b (17GB)
  "Review this code for bugs, security issues, edge cases.
   Does it actually solve the task? Be critical."
  
  PASS → git commit + mark done
  FAIL → feed review back to PASS 2 with specific fixes

MAX 5 RETRY LOOPS → escalate to Brian
```

## Model Assignments

| Role | Model | Size | Speed | Best For |
|------|-------|------|-------|----------|
| Architect | qwen2.5-coder:32b | 19GB | ~10 t/s | Planning, architecture, complex code |
| Builder (quality) | qwen2.5:14b | 9GB | ~18 t/s | Writing code, medium complexity |
| Builder (fast) | qwen3:8b | 5.2GB | ~25 t/s | Simple tasks, boilerplate |
| Builder (fastest) | qwen2.5:7b | 4.7GB | ~30 t/s | Very simple, templates |
| Reviewer | gemma4:26b | 17GB | ~12 t/s | QA, bug finding, security review |
| Debugger | deepseek-r1:32b | 19GB | ~5 t/s | Hard problems, reasoning |
| Heavy lifter | llama3.3:70b | 42GB | ~5 t/s | Complex refactoring, analysis |

All models on K11 via Ollama (CPU-only, Radeon 780M). Throughput: ~5-10 tasks/day on K11 alone.

## Inference Fleet Scaling

| Phase | Machines | Throughput |
|-------|----------|------------|
| Phase 1 | K11 only | 5-10 tasks/day |
| Phase 2 | +3 ProDesk (64GB each) | 20-40 tasks/day |
| Phase 3 | +Epyc 7742 + Xeon Gold | 100+ tasks/day |

Each node registers models + capacity. Router sends tasks to best available node.

## Verification Checklist

Before marking a task DONE:
- [ ] `git diff --stat` shows changed files
- [ ] `python3 -m pytest` passes (if tests exist)
- [ ] `python3 -c "import new_module"` succeeds
- [ ] No `TODO`, `FIXME`, `HACK` in production code
- [ ] Reviewer (gemma4:26b) approved
- [ ] Git commit with descriptive message

## Pitfalls

- **NEVER use task_dispatcher CrewAI for coding tasks.** The dispatcher agents have zero tools. They will claim "I built it" but no files exist. Use this pipeline instead.
- **qwen2.5-coder:32b is 19GB.** On K11 64GB, can only run one big model at a time. Unload builder before loading reviewer.
- **CPU inference is slow.** 19GB model at ~10 t/s means a 500-token plan takes 50 seconds. Be patient.
- **DeepSeek models may refuse.** deepseek-r1 has a tendency to overthink. Use only for genuinely hard debugging.
- **Tests must exist.** If the task doesn't include test requirements, the planner should generate them in PASS 1.

## Comparison to Paid Alternatives

| Feature | Claude Code | Codex | Our Free Agent |
|---------|-------------|-------|----------------|
| Cost/task | $0.05-0.50 | $0.10-1.00 | $0 (electricity) |
| Rate limits | API limits | API limits | None |
| Model choice | Claude only | OpenAI only | Any Ollama model |
| Multi-model pipeline | No | No | Yes (planner≠builder≠reviewer) |
| 24/7 operation | Burns credits | Burns credits | Unlimited |
| Privacy | Code sent to Anthropic | Code sent to OpenAI | All local |
| Verification | Self-report | Self-report | Actual test execution |
| Git integration | ✅ | ✅ | ✅ (per-task branch) |
