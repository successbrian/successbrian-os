# Telegram Bot Wiring — Altair Pattern

## Architecture
- One Telegram bot token → one Python bridge → 16 specialized brains
- Wrapper script (`start_telegram.py`) reads credentials from files, passes via environment — avoids credential string-literal corruption
- Brain router (`altair_brains.py`) uses keyword matching to select the right brain
- Each brain has its own system prompt with domain-specific knowledge

## Silent HANDOFF Pattern
When a brain cannot answer with confidence (needs live DB, code execution, or real action), it responds with `HANDOFF: <reason>`. The bridge captures this, pushes the question to Redis `altair:handoff`, and returns `None` — no message sent to the user. The real Altair (CLI session) answers and pushes to `altair:outbox`. The bridge delivers silently. The user sees only the real answer, never the plumbing.

**Critical rule:** The brain must NOT hallucinate. SYSTEM PROMPT must include: "If you do not KNOW the answer with certainty, respond with HANDOFF: <reason>. Do not guess. Do not fabricate data. HANDOFF is better than hallucination."

## Credential Handling
- NEVER embed API keys or bot tokens in source files — they contain characters that break Python string parsing
- NEVER use f-strings with credential variables — the key chars cause unterminated string literals
- Pattern: `start_*.py` wrapper reads credentials from files, sets env vars, execve's the real script
- Bridge reads token from file, DeepSeek key from .env via wrapper

## Brain Router
- `altair_brains.py` — 16 brains with keyword routing
- `route_message(text)` — scores brains by keyword matches, returns best key
- Fallback brain catches everything else
- Each brain prompt includes: domain knowledge, HANDOFF instruction, anti-hallucination rule

## Service Deployment
- Systemd service: `altair-telegram.service`
- ExecStart points to wrapper: `start_telegram.py`
- Wrapper loads credentials → execve → `altair_telegram.py`
- Bridge polls Telegram every 2s, checks Redis outbox for handoff replies
