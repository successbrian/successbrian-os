# OpenClaw Trajectory Extraction

Extracting training data from OpenClaw agent session JSONL files — format differs significantly from Hermes SQLite `state.db`.

## File Structure

OpenClaw stores agent conversations in `/home/successbrian/.openclaw/agents/<agent-name>/sessions/`. Each session has:

| File | Purpose | Size |
|------|---------|------|
| `uuid.jsonl` | Main conversation | Messages + metadata |
| `uuid.trajectory.jsonl` | Trace replay (different format) | Often larger |
| `uuid.trajectory-path.json` | Path index | Small (~252 bytes) |
| `uuid.checkpoint.*.jsonl` | Partial checkpoints | Variable |

## Main JSONL Format

The `.jsonl` file is line-delimited JSON with these message types in order:

```
Line 1: {"type": "session", "version": 3, "id": "...", "timestamp": "...", "cwd": "..."}
Line 2: {"type": "model_change", ..., "provider": "deepseek", "modelId": "deepseek-reasoner"}
Line 3+: {"type": "message", ..., "message": {"role": "user|assistant|toolResult", "content": [...]}}
```

### Message content field

The `content` field is ALWAYS an array of objects, never a string or nested array:

```python
content = msg.get("content", [])  # Always a list
for part in content:
    if not isinstance(part, dict):
        continue
    if part.get("type") == "text":
        text = part.get("text", "")
    elif part.get("type") == "toolCall":
        name = part.get("name", "")
        args = part.get("arguments", {})
    elif part.get("type") == "thinking":
        reasoning = part.get("thinking", "")
        # Thinking blocks are informational, not conversation turns
```

### Pitfalls

1. **`content` is never a string** — unlike Hermes format where `content` is a raw text field. The extractor must handle the array-of-objects format.

2. **Assistant messages can have BOTH text AND toolCalls** in the same content array. Both need preserving:
   ```python
   entry_data = {"role": "assistant", "content": text[:2000]}
   if tool_calls:
       entry_data["tool_calls"] = tool_calls
   ```

3. **Session header + model_change lines should be skipped** — they're not messages. Filter by `entry.get("type") == "message"`.

4. **Message ids are UUIDs, not sequential numbers** — the conversation flows through `parentId` linking. But for extraction, sequential order in the file is sufficient.

5. **No system prompt in the file** — unlike Hermes SQLite which stores system_prompt in the sessions table. The system_prompt is loaded from `AGENT.md` or `AGENTS.md` at runtime, not logged.

6. **Session files may have 0 messages** — a session that was started but had no conversation will have only the `session` and `model_change` lines. Filter these out early.

7. **Trajectory files use a different format entirely** — `traceSchema` and `trace.metadata` types. Don't try to parse these as messages. Use the non-trajectory `.jsonl` files.

## File Counts (Production, Jun 2026)

| Agent | Total Files | Sessions Parsed | Segments Extracted |
|-------|-------------|-----------------|--------------------|
| main (Meghan) | 7,130 | 7,130 | 1,756 |
| lyra | ~100 | 500 | 615 |

The `main` agent processes at ~4 files/second (fast parsing, mostly skip). 7,130 files complete in ~30 minutes wall time when no I/O contention.

## Segment Splitting

OpenClaw conversations tend to be SHORTER than Hermes conversations — each message pair is often just one tool call. To get useful training segments:

```python
segment = []
for i, t in enumerate(turns):
    segment.append(t)
    if t["role"] == "assistant" and i + 1 < len(turns) and turns[i + 1]["role"] == "user":
        if len(segment) >= 2:  # At least one user+assistant pair
            results.append(segment)
            segment = []
```

This produces many short segments (1-2 turns each). For Meghan's data, only 171 of 1,756 segments qualified as high-quality (4+ turns with tool use) — about 10%, compared to ~83% for Hermes-extracted Altair data.

## Quality Assessment

OpenClaw segments trend toward lower quality scores because:
- Many segments are single exchanges: user says "hello", assistant responds — no useful training signal
- Tool calls are spread across multiple assistant messages (thinking + toolCall + text in separate content items)
- Sessions are often cron-triggered cycles, not user conversations

**Strategy for improving quality:** Filter to only sessions with 8+ messages before splitting. This drops ~60% of files but the remaining segments have 3-5x higher tool-use density.
