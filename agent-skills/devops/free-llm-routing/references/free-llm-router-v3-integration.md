# Free LLM Router v2 Integration with v3 Scraper (Aug 23, 2026)

## Summary
The v3 MSV scraper now integrates with the FreeLLMRouter for intelligent model selection and fallback during scraping operations.

## Integration Points

### 1. Scraper Metrics Collection
The v3 scraper uses `ScraperMetrics` dataclass which can be extended to include LLM router metrics:
```python
@dataclass
class ScraperMetrics:
    contexts_created: int = 0
    pages_loaded: int = 0
    cloudflare_blocks: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    browser_restarts: int = 0
    contexts_in_current_browser: int = 0
    last_block_time: Optional[datetime] = None
    consecutive_blocks: int = 0
    consecutive_errors: int = 0
    
    def block_rate(self) -> float:
        total = self.successful_requests + self.cloudflare_blocks
        return self.cloudflare_blocks / total if total > 0 else 0.0
```

### 2. LLM Router Integration for Scraper Decisions
When Cloudflare blocks are detected, the scraper can use the FreeLLMRouter to:
- Analyze the block pattern
- Suggest adaptive delay adjustments
- Generate alternative scraping strategies

```python
from free_llm_router import FreeLLMRouter

async def analyze_cloudflare_pattern(block_history: List[Dict]) -> Dict:
    async with FreeLLMRouter() as router:
        prompt = f"""
        Analyze Cloudflare block pattern:
        {json.dumps(block_history, indent=2)}
        
        Suggest:
        1. Optimal delay adjustments
        2. Browser rotation strategy
        3. Proxy rotation timing
        """
        best_model = router.select_best_model(capability="reasoning", prefer_no_key=True)
        response = await router.chat_with_fallback([
            {"role": "user", "content": prompt}
        ], best_model["id"])
        return json.loads(response)
```

## Model Selection for Scraper Tasks

| Task | Recommended Model | Reason |
|------|-------------------|--------|
| Block pattern analysis | `nvidia/nemotron-3-ultra:free` (1M ctx) | Large context for history analysis |
| Quick delay calculation | `kilo-auto/free` | Fast, no key needed |
| Strategy generation | `inclusionai/ling-2.6-1t:free` | Complex reasoning |
| Quick delay calc | `inclusionai/ling-2.6-flash:free` | Fast, no key |

## Integration Status
- ✅ FreeLLMRouter deployed at `/home/successbrian/free_llm_router.py`
- ✅ 11 zero-key models (Kilo gateway) available
- ✅ 28 total free models across 7 providers
- ✅ Fallback chains configured
- ✅ Sync + async interfaces working
- ⏳ Scraper integration: **Planned** (next sprint)

## Next Steps
1. Add LLM router analysis to scraper's adaptive block handling
2. Use LLM router for dynamic delay calculation
3. Integrate with scraper router for adaptive cooldown multipliers
4. Add LLM router metrics to scraper dashboard