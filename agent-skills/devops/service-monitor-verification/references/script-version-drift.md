# Script Version Discrepancy — Sep 18 2026

The enrichment-service-monitor skill directory contains TWO script files:

| File | Size | Date | Status |
|------|------|------|--------|
| `scripts/enrichment_service_monitor.py` | 15.6KB | Sep 17 | **CANONICAL** |
| `scripts/enrichment-service-monitor.py` | 10.8KB | Sep 3 | OUTDATED |

Canonical version has: correct LOG_FILE (`/home/successbrian/logs/`), 68 services (incl. gemini-enrichment, msv-firefox@5-8, wildcard-worker@BBB/@pricing, msv-worker@9-10), `--once` flag, `connect_timeout=5`, `statement_timeout=5000`, D-Bus sudo handling.

Outdated version has: wrong LOG_FILE (`/tmp/`), 37 services only, no `--once`, no DB timeouts, no D-Bus handling.

**Lesson**: When a skill directory has multiple script files for the same purpose, always compare modification dates, LOG_FILE paths, SERVICES list counts, and CLI flags before executing. Cross-reference with SOUL.md or task instructions for the canonical path.
