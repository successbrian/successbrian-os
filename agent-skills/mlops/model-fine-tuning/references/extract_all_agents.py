Universal training data extractor — handles both Hermes (SQLite) and OpenClaw (JSONL) session formats.
Extracts conversations, auto-classifies, tags by agent/model, inserts into llm_trainer.altair.gemma4_training.

Usage:
  python3 extract_all_agents.py

Processes:
  - meghan-alpha (OpenClaw): ~/.openclaw/agents/main/sessions/*.jsonl
  - vera (Hermes): ~/.hermes/profiles/vera/state.db
  - lyra (OpenClaw): ~/.openclaw/agents/lyra/sessions/*.jsonl
  - altair (Hermes): ~/.hermes/profiles/altair/state.db

Agent-to-model mapping:
  meghan-alpha → meghan-ceo (model_id=4)
  vera → vera (model_id=5)
  lyra → lyra (model_id=6)
  altair → altair (model_id=1)
  oliabo-edina → city-scout (model_id=2)

Key implementation details:
- OpenClaw: uses .jsonl files only, not .trajectory.jsonl or .checkpoint files
- OpenClaw: skips lines with type='session' or type='model_change', processes type='message'
- Segment boundaries: assistant message followed by user message
- Quality scoring: 3=default, 4=has tools+substance, 5=6+ messages with tools
- Difficulty: hard=8+, medium=4-7, easy=<4 messages
