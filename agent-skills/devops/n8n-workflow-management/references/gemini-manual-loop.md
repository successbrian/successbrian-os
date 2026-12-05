# Gemini Manual Loop (Zero Cost, Human-in-the-Loop, Scrutiny Built-In)

## Tables
- `gemini_manual_queue` — pending prompts, responses, status
- `gemini_scrutiny_rules` — 10 hard-coded rules (4 critical auto-reject)
- `gemini_scrutiny_log` — audit trail of every evaluation

## 10 Scrutiny Rules (Auto-enforced)

| Severity | Rule | What It Catches |
|----------|------|-----------------|
| CRITICAL (auto-reject) | `no_new_models` | Anthropic/Claude/OpenAI/paid APIs — we use Kilo :free only |
| CRITICAL | `no_hermes_upgrades` | Hermes upgrades — we go rogue |
| CRITICAL | `no_made_up_dollars` | Invented revenue — reality: dealsdesk 5.0, real-estate 1.0, rest $0 |
| CRITICAL | `respect_checkbook_boundaries` | Revenue outside 4 checkbooks (Network Mktg, Affiliate, Crypto, Hardware) |
| HIGH | `no_conflation_of_events` | Console Room 2027 ≠ Guitar 2028, move ≠ hardware |
| HIGH | `no_fake_apis` | Hallucinated APIs — our stack: PG, n8n Node Zero, HWQ Init 14, A2A |
| HIGH | `validate_hardware_specs` | DDR4/DDR5, RDIMM/UDIMM, PCIe, ReBAR vs our docs |
| HIGH | `verify_timelines` | Move Feb-Apr 2027, Console Room Jan 22-24 2027, Guitar 2028 |
| MEDIUM | `respect_agent_boundaries` | Tasks for non-existent agents or outside capabilities |
| MEDIUM | `respect_initiative_hierarchy` | Goals not attached to Initiative 15 |

## Workflow
1. `gemini_create_prompt(prompt_text, prompt_type)` → returns queue_id
2. `gemini_prompt_for_brian(queue_id)` → formatted prompt for gemini.google.com
3. User copies response → `gemini_ingest_response(queue_id, response_text)` → creates scrutiny log
4. `gemini_evaluate_scrutiny(queue_id, evaluations_array)` → finalize: ingested/flagged/rejected

## Gemini Functions
- `gemini_research_cycle(cycle)` — daily/quarterly/hourly automated research
- `gemini_quarterly_empire_sprint()` — full empire sprint → briefs → blog
- `gemini_to_blog_pipeline(session_id)` — converts research → content briefs
- `gemini_fallback_search(query)` — fallback when all engines fail, triggers research

## Integration
`smart_search()` → `gemini_fallback_search()` when all engines fail.

## Why This Works
- **Zero cost** (web-based Gemini)
- **You control the loop** — copy/paste web UI, no API costs
- **I enforce scrutiny** — 10 rules based on our actual ecosystem
- **Critical violations auto-rejected** — no fake dollars, no paid APIs, no checkbook violations
- **Hallucinations flagged** — timelines, hardware, agent boundaries, event conflation
- **Full audit trail** — every prompt, response, evaluation logged