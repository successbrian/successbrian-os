# Fallback Chain Design Reference

## Design Principles

### 1. Provider Diversity
Never chain models from the same provider. Each hop must be a different vendor.

| Provider | Models | Notes |
|----------|--------|-------|
| NVIDIA | Nemotron 3 Ultra, Nemotron 4 | Strong reasoning, coding |
| DeepSeek | DeepSeek V3, DeepSeek R1 | Strong coding, math |
| Google | Gemini 2.0 Flash, 1.5 Pro | Fast, multimodal |
| Meta | Llama 3.1 405B, 3.3 70B | Open weights, local-friendly |
| Poolside | poolside/laguna | Code-specialized |
| Local | vLLM/Ollama | Ultimate fallback, no API dependency |

### 2. Capability Parity
Fallback must handle the same task class:

| Primary Task | Acceptable Fallbacks |
|--------------|---------------------|
| Strategic reasoning | Nemotron, DeepSeek R1, Gemini Pro |
| Code generation | DeepSeek V3, poolside/laguna, Nemotron |
| JSON/formatting | Any instruction-following model |
| Long context | Gemini 1.5 Pro, local Llama 3.1 |
| Multimodal | Gemini 2.0 Flash, GPT-4o |

### 3. Latency Budget
Total chain latency must meet SLA:

| Agent Type | Max Total Latency | Per-Hop Timeout |
|------------|-------------------|-----------------|
| Interactive (meghan-gamma, altair) | 30s | 15s |
| Batch async (oliabo-lead, lyra) | 120s | 30s |
| Background (blog-specialist) | 300s | 60s |

### 4. Cost Tier Alignment
| Tier | Primary | Fallback 1 | Fallback 2 | Fallback 3 |
|------|---------|------------|------------|------------|
| A (Paid) | Paid | Paid | Paid | Local (free) |
| B (Free) | Free | Free | Free | Local (free) |

**Never** fall back from Free → Paid for Tier B agents.

## Recommended Chains (July 2026)

### Tier A: Critical Agents (altair, meghan-gamma, dealsdesk)
```yaml
chain:
  - model: "nemotron-3-ultra-550b"
    provider: "kilo-paid"
    timeout: 15
  - model: "deepseek-v3"
    provider: "kilo-paid"
    timeout: 15
  - model: "gemini-2.0-flash"
    provider: "kilo-paid"
    timeout: 15
  - model: "nemotron-3-ultra-4bit"
    provider: "local-vllm"
    timeout: 30
  - action: "queue_and_alert"
```

### Tier B: Batch Agents (oliabo-lead, real-estate-lead, lyra, meghan-assist-1/2, blog-specialist)
```yaml
chain:
  - model: "poolside/laguna-m.1:free"
    provider: "kilo-free"
    timeout: 30
  - model: "deepseek-v3"
    provider: "kilo-free"
    timeout: 30
  - model: "nemotron-3-ultra-550b"
    provider: "kilo-free"
    timeout: 30
  - model: "gemini-2.0-flash"
    provider: "kilo-free"
    timeout: 30
  - model: "gemma-4-12b-4bit"
    provider: "local-vllm"
    timeout: 60
  - action: "requeue_next_cycle"
```

## Circuit Breaker Pattern

```python
class ProviderCircuitBreaker:
    def __init__(self, provider, failure_threshold=3, recovery_timeout=300):
        self.provider = provider
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.last_failure = 0
        self.state = "closed"  # closed, open, half-open
    
    def record_success(self):
        self.failures = 0
        self.state = "closed"
    
    def record_failure(self):
        self.failures += 1
        self.last_failure = time.time()
        if self.failures >= self.failure_threshold:
            self.state = "open"
    
    def can_attempt(self):
        if self.state == "closed":
            return True
        if self.state == "open":
            if time.time() - self.last_failure > self.recovery_timeout:
                self.state = "half-open"
                return True
            return False
        if self.state == "half-open":
            return True
        return False
```

## Health Checks

### Active Probing
```bash
# Test each provider endpoint
curl -X POST https://api.kilo.ai/api/gateway/chat/completions \
  -H "Authorization: Bearer $KILOCODE_API_KEY" \
  -d '{"model":"poolside/laguna-m.1:free","messages":[{"role":"user","content":"OK"}],"max_tokens":10}'
```

### Passive Monitoring
- Track provider switches per hour (alert >2)
- Track latency percentiles per provider
- Track error rates per provider

## Local Fallback Requirements

### Hardware
- GPU: 24GB+ VRAM (RTX 3090/4090) or 48GB+ system RAM for CPU offload
- Model: Gemma 4 12B 4-bit (~7GB) or Nemotron 3 Ultra 4-bit (~32GB)

### Software
- vLLM with OpenAI-compatible API
- Or Ollama with native API
- Health endpoint for circuit breaker

### Deployment
```yaml
# docker-compose.yml snippet
services:
  vllm-fallback:
    image: vllm/vllm-openai:latest
    command: >
      --model google/gemma-2-12b-it
      --dtype float16
      --gpu-memory-utilization 0.9
      --max-model-len 8192
      --port 8000
    ports:
      - "8000:8000"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

## Migration Path

### Phase 1 (Immediate)
- [ ] Add circuit breakers to meghan_alpha_kilocode.py
- [ ] Implement model_routing.yaml config loader
- [ ] Separate paid/free API keys

### Phase 2 (This Week)
- [ ] Deploy local vLLM fallback (Gemma 4 12B)
- [ ] Build token_accounting.py with PostgreSQL
- [ ] Add provider switch monitoring

### Phase 3 (Next Week)
- [ ] Provision Kilo paid tier for Tier A
- [ ] Auto-downgrade Tier A→B on sustained overuse
- [ ] Monthly cost allocation reports