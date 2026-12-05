# Training Session: 2026-06-19

## Session Summary
Multi-attempt training of Gemma 4 12B LoRA on CPU. Initial attempts died due to process management issues (bash wrappers becoming zombies). Eventually stabilized at 128 tokens.

## Performance Measurements
| Attempt | max_length | Tokens | Steps | Step time | Status |
|---------|------------|--------|-------|-----------|--------|
| #6 | 2048 | 3.3M | 4 | ~13 min | Killed (too slow) |
| #7 | 2048 | 3.3M | 13/699 | ~12 min | Killed |
| #8 | 256 | 695K | 5 | ~5 min | Killed |
| #9 | 256 | 695K | 4 | ~5 min | Died |
| #10 | 256 | 695K | 8 | ~5 min | Killed |
| #11 | 128 | 356K | 21+ | ~1.8 min | STABLE |
| #15 | 1536 | 2.7M | 2 (early) | ~42 min | Running (unstable - too slow) |

## Critical Fixes Applied
1. **max_length=128** - Achieved stable ~1.8 min/step for POC
2. **Explicit tokenizer.model_max_length=1536** - Gemma's default is 10^18, truncation ignored without this
3. **DB callback verified** - Progress tracking to PostgreSQL works
4. **Process isolation issues** - Bash wrapper (`bash -lic set +m`) becomes zombie; Python process must be tracked separately via `ps aux | grep python3`

## Export Script Fix
The training data export (`/tmp/altair_training.jsonl`) required format conversion:
```python
# Original: messages was already a list, not JSON string
for msgs, tokens, quality, diff in examples:
    # Convert messages list to {"text": concatenated_dialogue} format
    text = ""
    for msg in msgs:
        role = msg.get("role", msg.get("speaker", "unknown"))
        content = msg.get("content", "")
        text += f"<|{role}|>\n{content}\n"
    f.write(json.dumps({"text": text}) + "\n")
```

## Loss Progress
- Step 1: ~3.04
- Step 21: 2.67
- Step 32: 2.30
- Step 50: 1.95 (from earlier run #11)

Healthy decreasing trend observed. Training converges even at 128 tokens.