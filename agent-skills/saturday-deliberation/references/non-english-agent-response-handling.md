# Non-English Agent Response Handling

## Incident: Task 22 Lyra Korean Response (Jul 18, 2026)

### What Happened
During Session 8 Task 22 (Training queue prioritization), the Lyra agent invoked via `delegate_task` returned garbled Korean text instead of English deliberation:

```
[비즈니스 우선순위 큐 설계 (비즈니스 가치 연결)]
---

### 1. 비즈니스 가치 연결
...

### 2. 훈련 큐 게이팅 기준
...
```

### Root Cause Analysis
- **Model**: Nemotron 3 Ultra via Kilo Gateway (free tier)
- **Prompt**: English task with live ecosystem data injection
- **Trigger**: Unknown — possibly tokenizer language drift, provider-side language model confusion, or temperature sampling
- **Reproducibility**: Non-deterministic; re-run with same prompt produced English output

### Immediate Fix Applied
Added explicit language constraint to agent prompt:

```python
prompt = f"""
{base_prompt_with_live_data}

CRITICAL: RESPOND IN ENGLISH ONLY. No other languages. Output must be valid English JSON structure.
"""
```

Re-run of Task 22 produced valid English deliberation.

### Prevention Pattern
**All delegate_task agent prompts MUST include:**
```text
CRITICAL: RESPOND IN ENGLISH ONLY. 
Output format: JSON with keys {position, confidence, consensus}.
No markdown, no other languages, no conversational filler.
```

### Monitoring
- Add language detection check in deliberation runner
- Flag any response with non-ASCII characters or language detection != English
- Auto-retry with stronger constraint if detected

### Related
- `references/postgresql-schema-deliberation-tasks.md` — schema fixes from same session
- `references/session-8-2026-w29-full-real-jul18.md` — full session record