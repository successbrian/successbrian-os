# Router Agent Architecture Reference

The Router/Intel Agent is documented at:
`/home/successbrian/routing-intel-agent-blueprint.md` (architecture doc)
`/home/successbrian/routing-intel-agent-research.md` (deep research)

See ecosystem-orchestration skill → `references/router-agent-architecture.md` for the full architecture document.

Summary: Universal intake processor. Classifies, extracts, ingests (AnythingLLM + PostgreSQL), routes via A2A, creates tasks, tracks lifecycle. Can ask Brian one question when confidence < 70%. Built as hybrid: lightweight daemon for extraction → Hermes agent for intelligent routing.
