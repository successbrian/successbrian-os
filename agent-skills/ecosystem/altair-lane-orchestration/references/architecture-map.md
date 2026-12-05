> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Altair Lane Orchestration — Architecture Map (2026-09-28)

## What was broken and the fix

The lane pipeline was built 2026-09-27 but was effectively dead: the goal queue showed **10 blocked, 0 pending** — every goal died on DeepSeek-150B 429/timeout. Root cause was call volume, not design: the old `execute_and_review` made a DeepSeek-150B call per chunk for review (plus rework + escalation + plan + synth), ~15–25 calls/goal, and Colibri rate-limits.

**Fix (2026-09-28):**
- DeepSeek-150B reduced to exactly **2 calls/goal** (plan + synthesize).
- Review moved to Morpheus-14B (`review_chunk` now calls `chat(MORPHEUS_URL, MORPHEUS_MODEL, ...)` instead of `self.pchat`).
- Morpheus-14B added as a second worker lane alongside Penny-7B (`run_chunk` dispatches by `chunk["model"]`).
- `respond_to_brian()` added: Morpheus phrases the final answer to Brian → `lanes/response.md`.
- `goal_add.py` intake now writes SBOS + PostgreSQL (via `altair_intake.py`) in addition to `queue.jsonl`.
- New `altair_cockpit.py` = response pane + working pane.
- Fixed a latent bug: `run_goal` treated `orch.synthesize()` (a `(final, not_ok)` tuple) as a string.

## queue.jsonl status semantics

- `pending` — picked up by the loop (the ONLY status `next_pending()` selects).
- `in_progress` — set while a goal runs; a stale one (from a crash/restart) is never auto-reset.
- `blocked` — set on failure; **orphaned, never retried**.
- `done` / `needs_brian` — terminal.

To retry after a code fix: reset `blocked`→`pending` (and stale `in_progress`→`pending`), or re-add via `goal_add.py`.

## Verification recipe (no canonical suite exists)

These `~/bin` scripts import cleanly (side effects are inside `main()`/`if __name__ == "__main__"`). To behavior-test without hitting live endpoints, monkeypatch the IO seams:

```python
import sys; sys.path.insert(0, "/home/successbrian/bin")
import lane_orchestrate as lo
lo.emit = lambda *a, **k: None            # suppress events.jsonl writes

# dispatch test: replace workers with sentinels
lo.run_morpheus_chunk = lambda c, ctx, a=0: {"content": "M"}
lo.run_penny_chunk    = lambda c, ctx, a=0: {"content": "P"}
assert lo.run_chunk({"id":"1","title":"t","model":"morpheus","prompt":"x","max_tokens":10}, None)["content"] == "M"
assert lo.run_chunk({"id":"2","title":"t","prompt":"x","max_tokens":10}, None)["content"] == "P"  # default -> penny

# plan model-extraction test: monkeypatch the planner's chat
orch = lo.Orchestrator("deepseek")
orch.pchat = lambda *a, **k: '[{"id":"1","title":"a","prompt":"p","deliverable":"d","max_tokens":100,"model":"morpheus"},{"id":"2","title":"b","prompt":"p","deliverable":"d","max_tokens":100}]'
assert [c["model"] for c in orch.plan("t","c")] == ["morpheus","penny"]

# review-routing test: capture chat() url/model
seen = {}
lo.chat = lambda url, model, *a, **k: (seen.update(url=url, model=model), '{"complete": true}')[1]
lo.Orchestrator("deepseek").review_chunk({"id":"1","title":"a","prompt":"x","deliverable":"y","max_tokens":10}, {"id":"1","content":"b","error":None})
assert seen["url"] == lo.MORPHEUS_URL
```

Key seams: `lo.chat(url, model, system, user, max_tokens, temperature, timeout)`, `lo.emit(lane, event, **data)`, `orch.pchat`, and the worker functions `run_penny_chunk`/`run_morpheus_chunk`.

## Cockpit usage

- `~/bin/altair_cockpit.py --once` — single render (response pane + 3-lane working pane).
- `~/bin/altair_cockpit.py` — follow mode (clear + re-render every 2s).
- Response pane reads `~/.hermes/profiles/altair/lanes/response.md`; working pane reads `lanes/events.jsonl` via `lane_view.summarize` + `render`.
