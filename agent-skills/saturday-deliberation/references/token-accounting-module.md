# Token Accounting Module Reference — Saturday Deliberation v2.0.0

## Purpose
Track cloud API token usage vs ecosystem-provided tokens daily/weekly/monthly. Measure self-sufficiency (ecosystem %) with target ≥90% weekly.

## Data Model

```python
class TokenSource(Enum):
    CLOUD_API = "cloud_api"      # Paid providers (OpenAI, Anthropic, etc.)
    ECOSYSTEM = "ecosystem"      # Free/local (Kilo, LM Studio, Ollama, local models)

class DailyTokenSummary:
    date: str              # YYYY-MM-DD
    total_tokens: int
    total_requests: int
    cloud_tokens: int
    ecosystem_tokens: int
    cloud_requests: int
    ecosystem_requests: int
    estimated_cost_usd: float
    self_sufficiency_pct: float  # ecosystem_tokens / total_tokens * 100

class WeeklyTokenSummary:
    week_id: str           # YYYY-WWW
    start_date: str
    end_date: str
    daily_summaries: List[DailyTokenSummary]
    total_tokens: int
    cloud_tokens: int
    ecosystem_tokens: int
    avg_self_sufficiency_pct: float
    target_met: bool       # avg_self_sufficiency_pct >= 90
```

## Provider Classification

```python
ECOSYSTEM_PROVIDERS = {
    "kilocode", "kilo", "lmstudio", "lm-studio", 
    "ollama", "local", "llamacpp", "vllm", "tgi"
}

CLOUD_PROVIDERS = {
    "openai", "anthropic", "deepseek", "google", "gemini",
    "openrouter", "together", "fireworks", "perplexity", "groq"
}
```

Classification: `get_source_for_provider(provider: str) -> TokenSource`

## Core Functions

### Record Usage
```python
record_token_usage(
    provider: str,
    model: str,
    tokens_in: int,
    tokens_out: int,
    request_id: Optional[str] = None,
    task_id: Optional[str] = None,
    metadata: Dict = None
)
```

### Deliberation Wrapper
```python
record_deliberation_tokens(
    task_id: str,
    agent_results: Dict[str, Any],
    week_id: str,
    provider: str = "parallel_delegation",
    model: str = "multi-agent"
) -> None
```
Extracts tokens from agent results like:
```python
{
    "altair": {"tokens": 5000, "confidence": "HIGH"},
    "meghan-gamma": {"tokens": 3000, "confidence": "MEDIUM"}
}
```

### Reports
```python
format_daily_report(target_date: Optional[str] = None) -> str
format_weekly_report(week_id: Optional[str] = None) -> str
format_monthly_report(year_month: Optional[str] = None) -> str
```

### Cost Estimation
```python
estimate_cost(provider: str, tokens_in: int, tokens_out: int) -> float
```
Uses per-provider $/1M token rates (configurable).

## Storage

Directory: `~/.hermes/token_accounting/`
```
token_accounting/
├── 2026-07-18.json      # Daily raw log
├── 2026-07-19.json
├── ...
├── weekly/
│   └── 2026-W29.json    # Weekly summary
└── monthly/
    └── 2026-07.json     # Monthly summary
```

### Daily Log Format
```json
{
  "date": "2026-07-18",
  "entries": [
    {
      "timestamp": "2026-07-18T11:30:00.123456+00:00",
      "provider": "kilocode",
      "model": "nvidia/nemotron-3-ultra-550b-a55b:free",
      "tokens_in": 1200,
      "tokens_out": 800,
      "request_id": "req_abc123",
      "task_id": "task_1",
      "metadata": {"agent": "altair"}
    }
  ],
  "summary": {
    "total_tokens": 2000,
    "total_requests": 1,
    "cloud_tokens": 0,
    "ecosystem_tokens": 2000,
    "cloud_requests": 0,
    "ecosystem_requests": 1,
    "estimated_cost_usd": 0.0,
    "self_sufficiency_pct": 100.0
  }
}
```

## Example Daily Report

```
# Daily Token Accounting — 2026-07-18

## Summary
- **Total Tokens**: 46 (8 requests)
- **Cloud API Tokens**: 42 ($0.0000)
- **Ecosystem Tokens**: 4 (FREE)
- **Self-Sufficiency**: 8.7% ❌ BELOW TARGET
- **Estimated Cost**: $0.0000

## By Provider
| Provider | Model | Requests | Tokens In | Tokens Out | Total | Source | Cost |
|----------|-------|----------|-----------|------------|-------|--------|------|
| kilocode | nemotron-3-ultra | 6 | 24 | 18 | 42 | CLOUD | $0.0000 |
| local | llama-cpp | 2 | 2 | 2 | 4 | ECOSYSTEM | $0.00 |

## By Task
| Task | Agent | Tokens | Source |
|------|-------|--------|--------|
| DDR4 transition | altair | 12 | CLOUD |
| DDR4 transition | meghan-gamma | 8 | CLOUD |
| Server acquisition | altair | 14 | CLOUD |
| Server acquisition | lyra | 12 | CLOUD |

## Trend (Last 7 Days)
| Date | Total | Cloud | Ecosystem | Self-Suff. | Target |
|------|-------|-------|-----------|------------|--------|
| 2026-07-12 | 1,234 | 123 | 1,111 | 90.0% | ✅ |
| 2026-07-13 | 2,456 | 245 | 2,211 | 90.0% | ✅ |
| 2026-07-14 | 890 | 89 | 801 | 90.0% | ✅ |
| 2026-07-15 | 3,421 | 342 | 3,079 | 90.0% | ✅ |
| 2026-07-16 | 1,567 | 156 | 1,411 | 90.0% | ✅ |
| 2026-07-17 | 2,100 | 210 | 1,890 | 90.0% | ✅ |
| 2026-07-18 | 46 | 42 | 4 | 8.7% | ❌ |

## Weekly Target
- **Target**: ≥90% ecosystem tokens
- **Current Week Avg**: 74.2% ❌
- **Days Remaining**: 1
```

## Example Weekly Report

```
# Weekly Token Accounting — 2026-W29 (2026-07-13 to 2026-07-19)

## Summary
- **Total Tokens**: 12,714 (42 requests)
- **Cloud API Tokens**: 3,289 ($0.0012)
- **Ecosystem Tokens**: 9,425 (FREE)
- **Avg Self-Sufficiency**: 74.1% ❌ BELOW TARGET
- **Target**: ≥90% ecosystem tokens

## Daily Breakdown
| Date | Total | Cloud | Ecosystem | Self-Suff. | Target |
|------|-------|-------|-----------|------------|--------|
| 2026-07-13 | 2,456 | 245 | 2,211 | 90.0% | ✅ |
| 2026-07-14 | 890 | 89 | 801 | 90.0% | ✅ |
| 2026-07-15 | 3,421 | 342 | 3,079 | 90.0% | ✅ |
| 2026-07-16 | 1,567 | 156 | 1,411 | 90.0% | ✅ |
| 2026-07-17 | 2,100 | 210 | 1,890 | 90.0% | ✅ |
| 2026-07-18 | 46 | 42 | 4 | 8.7% | ❌ |
| 2026-07-19 | 2,234 | 2,205 | 29 | 1.3% | ❌ |

## By Provider (Week)
| Provider | Requests | Tokens | % of Total | Source |
|----------|----------|--------|------------|--------|
| kilocode | 28 | 3,289 | 25.9% | CLOUD |
| local | 14 | 9,425 | 74.1% | ECOSYSTEM |

## Recommendations
1. **Shift deliberation agents to ecosystem providers** — Nemotron on Kilo counts as cloud
2. **Enable local LM Studio fallback** for non-critical agents
3. **Add token budget to deliberation config** — cap cloud tokens per run
```

## Monthly Report

Aggregates weekly summaries, shows trends, cost projections, provider migration progress.

## Integration Points

Called from `saturday_deliberation.py`:
```python
# At end of deliberation run
week_id = get_week_id()
record_deliberation_tokens(task_id, agent_results, week_id)

# Generate reports
daily_report = format_daily_report()
weekly_report = format_weekly_report(week_id)
```

Delivered via `output_delivery.py` to Telegram & AnythingLLM.

## CLI Usage

```bash
python3 token_accounting.py record kilocode nemotron-3-ultra 100 50
python3 token_accounting.py daily 2026-07-18
python3 token_accounting.py weekly 2026-W29
python3 token_accounting.py monthly 2026-07
python3 token_accounting.py cost openai gpt-4 1000 500
```

## Key Insights from v2.0.0 Session

1. **Nemotron on KiloCode = CLOUD** — Free tier but still external API, counts against self-sufficiency
2. **Need local fallback for deliberation** — LM Studio or Ollama for Lyra/Oliabo agents
3. **Token tracking must be automatic** — Manual recording is error-prone
4. **Weekly target 90% is aggressive** — Current ~74% with Nemotron; need local models for ≥90%
5. **Cost tracking valuable even at $0** — Shows migration progress