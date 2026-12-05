# Output Delivery Module Reference — Saturday Deliberation v2.0.0

## Purpose
Deliver deliberation outputs to Telegram (primary notification) and AnythingLLM (knowledge base). Handles disagreements, Gamma bridge, token reports, procurement plans, and deep research reviews.

## Data Flow

```
saturday_deliberation.py (main)
    └─► output_delivery.py
         ├─► Telegram (via send_message tool)
         └─► AnythingLLM (via HTTP API)
```

## Key Functions

### Main Entry Point
```python
write_deliberation_outputs(
    disagreements_path: Path,
    gamma_bridge_path: Path,
    token_report_path: Optional[Path] = None,
    procurement_report_path: Optional[Path] = None,
    deep_research_report_path: Optional[Path] = None,
    dry_run: bool = False
) -> Dict[str, Any]
```

Returns delivery status for each channel and output type.

### Telegram Delivery
```python
send_telegram(
    message: str,
    parse_mode: str = "HTML",
    disable_web_page_preview: bool = True
) -> bool
```
- Sends to home channel (configured in Hermes)
- Splits messages >4096 chars automatically
- Returns True/False for success

### AnythingLLM Delivery
```python
write_to_anythingllm(
    workspace: str,
    content: str,
    title: str,
    metadata: Dict = None
) -> bool
```
- Posts to workspace via HTTP API
- Requires `ANYTHINGLLM_API_KEY` and `ANYTHINGLLM_BASE_URL` env vars
- Creates/updates document with title as key

### Individual Deliveries
```python
deliver_disagreements(disagreements_path: Path, dry_run: bool = False) -> bool
deliver_gamma_bridge(gamma_bridge_path: Path, dry_run: bool = False) -> bool
deliver_token_report(token_report_path: Path, dry_run: bool = False) -> bool
deliver_procurement_report(procurement_report_path: Path, dry_run: bool = False) -> bool
deliver_deep_research_report(deep_research_report_path: Path, dry_run: bool = False) -> bool
```

## Telegram Message Formats

### Disagreements
```
⚠️ <b>Deliberation Disagreements — 2026-07-18</b>

<b>Task: DDR4 Transition Timing</b>
Altair: DDR5 available Q3, DDR4 EOL Q4 — recommend H100 x2 now
Meghan-Gamma: Wait for R730xd refresh with DDR5 native support
Lyra: Thermal risk on current chassis with 2x H100 — need airflow study

<b>Task: Next Server Acquisition</b>
...
```

### Token Report (Daily)
```
📊 <b>Daily Token Accounting — 2026-07-18</b>

<b>Total:</b> 46 tokens (8 requests)
<b>Cloud:</b> 42 tokens ($0.0000)
<b>Ecosystem:</b> 4 tokens (FREE)
<b>Self-Sufficiency:</b> 8.7% ❌ BELOW TARGET (90%)

<b>By Provider:</b>
• kilocode: 42 tokens (CLOUD)
• local: 4 tokens (ECOSYSTEM)

<b>By Agent:</b>
• altair: 21 tokens
• meghan-gamma: 14 tokens
...
```

### Procurement Report
```
📦 <b>Procurement Plan — 2026-07-18</b>

<b>Pending Devices:</b> 2 ($120,000)
<b>Pending Models:</b> 1 (12B params)
<b>Training Queued:</b> 1 (200 GPU-hrs)

<b>Approved:</b> H100 80GB x2 — $60,000
<b>Proposed:</b> H100 80GB x2 — $60,000
<b>Model:</b> gemma-4-12b-ft (4bit, 48GB VRAM)
<b>Training:</b> /data/real_estate_leads.jsonl
```

## AnythingLLM Document Structure

Each delivery creates/updates a document with:
```json
{
  "title": "Deliberation Disagreements 2026-07-18",
  "content": "Full markdown content...",
  "metadata": {
    "type": "disagreements",
    "date": "2026-07-18",
    "source": "saturday-deliberation",
    "tags": ["deliberation", "disagreements", "2026-W29"]
  }
}
```

Document types: `disagreements`, `gamma_bridge`, `token_report`, `procurement_report`, `deep_research_review`

## Configuration

Environment variables:
```bash
ANYTHINGLLM_API_KEY=xxx
ANYTHINGLLM_BASE_URL=http://localhost:3001
ANYTHINGLLM_WORKSPACE=deliberation
```

Telegram: Uses Hermes configured home channel (no extra config needed).

## Dry Run Mode

When `dry_run=True`:
- Logs what WOULD be sent
- Returns success dict with `dry_run: true`
- No actual network calls

```python
result = write_deliberation_outputs(
    disagreements_path,
    gamma_bridge_path,
    dry_run=True
)
# result = {"telegram": {"disagreements": true, ...}, "anythingllm": {...}, "dry_run": true}
```

## Integration with Saturday Deliberation

Called at end of `saturday_deliberation.py` main run:
```python
# After all tasks processed
disagreements_path = write_disagreements(disagreements)
gamma_bridge_path = write_gamma_bridge(gamma_items)
token_report_path = format_daily_report()  # saved to file
procurement_report_path = save_procurement_report(report)
deep_research_report_path = save_deep_research_report(report)

# Deliver all
write_deliberation_outputs(
    disagreements_path=disagreements_path,
    gamma_bridge_path=gamma_bridge_path,
    token_report_path=token_report_path,
    procurement_report_path=procurement_report_path,
    deep_research_report_path=deep_research_report_path,
    dry_run=DRY_RUN
)
```

## Error Handling

- Telegram failures: Logged, doesn't block AnythingLLM
- AnythingLLM failures: Logged, doesn't block Telegram
- Both failures: Returns error status but doesn't raise (deliberation continues)
- Dry run: Always succeeds

## CLI Usage

```bash
python3 output_delivery.py disagreements /path/to/disagreements.md
python3 output_delivery.py gamma_bridge /path/to/for_gamma.json
python3 output_delivery.py token_report /path/to/token_report.md
python3 output_delivery.py procurement /path/to/procurement_report.md
python3 output_delivery.py deep_research /path/to/deep_research_report.md
python3 output_delivery.py all /base/dir  # delivers all from standard locations
```

## Key Insights from v2.0.0 Session

1. **Single entry point** — `write_deliberation_outputs()` handles all output types
2. **Dry run critical** — Test without spamming Telegram during development
3. **Split long messages** — Telegram 4096 char limit requires splitting
4. **AnythingLLM needs API key** — Must be configured in env for knowledge base
5. **Disagreements are primary** — Most actionable output, sent first
6. **Token reports show self-sufficiency** — Key metric for ecosystem health