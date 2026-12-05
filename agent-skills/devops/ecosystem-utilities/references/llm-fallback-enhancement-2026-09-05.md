# LLM Fallback Enhancement Session
## Date: 2026-09-05
## Context: Ecosystem resilience enhancement for LLM provider failures

### Problem Identified
During routine monitoring, detected that all Hermes profiles were configured with only kilo.ai gateway fallbacks, creating a single point of failure. When the kilo.ai gateway experienced rate limiting (429 errors), all fallback paths were blocked with no escape route.

### Key Discoveries
1. **Local Ollama as True Local/No-Key Fallback**
   - Discovered Ollama running locally on http://localhost:11434/v1 via shared function library detection
   - Provides Priority #1 local/no-key fallback per resilience guidelines
   - Offers escape hatch from external API rate limits and provider failures

2. **Enhanced Failure Detection Logic**
   - Learned to distinguish between actual service errors and normal idle states
   - Example: vera_enricher showing "no pending vera_tasks" is normal when work queue is empty
   - Improved detection should verify actual failure conditions before triggering remediation

3. **Cross-Profile Configuration Consistency**
   - LLM fallback configuration must be synchronized across all consumer profiles
   - Critical profiles requiring updates: altair, vera, real-estate-lead, oliabo-lead
   - Inconsistent configurations create resilience gaps across the ecosystem

4. **Dead Credential Cleanup**
   - Identified and removed expired DeepSeek API key from Vera .env
   - Prevents confusion and failed authentication attempts

### Recommended Enhancements to LLM Fallback Systems

#### Fallback Priority Order
1. **Local/No-Key Models** (Priority 1)
   - Ollama local: http://localhost:11434/v1 (qwen2.5:7b, etc.)
   - Kilocode gateway: https://kilo.ai/api/gateway (multiple free models)
   
2. **External Free Tiers** (Priority 2-3)
   - OpenRouter: https://openrouter.ai/api/v1 (when API key available)
   - Groq: https://api.groq.com (when API key available)  
   - Google Gemini: https://generativelanguage.googleapis.com/v1beta (when API key available)

#### Verification Protocol
Before applying fixes:
- Confirm actual LLM provider failure (not just service idle state)
- Verify local fallback endpoints are responsive
- Check for dead/expired credentials requiring cleanup

After applying fixes:
- Validate fallback configurations updated correctly
- Test local fallback functionality
- Confirm service health maintained

#### Implementation Template
For adding local Ollama fallback to any profile:
```yaml
fallback_providers:
- provider: ollama
  model: qwen2.5:7b
  base_url: http://localhost:11434/v1
- provider: kilocode
  model: kilo-auto/free
  base_url: https://kilo.ai/api/gateway
# ... additional providers
```

### Files Referenced in Enhancement
- Profile config.yaml files (fallback_providers section)
- Profile .env files (credential management)
- Service logs (vera_enricher, hermes-gateway-*)
- LLM failure auto-fixer logs

### Validation Commands
```bash
# Test local Ollama availability
curl -s http://localhost:11434/api/tags

# Test Ollama API endpoint
curl -s -X POST http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen2.5:7b","messages":[{"role":"user","content":"ping"}],"max_tokens":3}'

# Verify profile configuration
hermes --profile <profile_name> config get fallback_providers

# Check credential files
grep -i "deepseek\|openrouter" /home/successbrian/.hermes/profiles/<profile>/.env 2>/dev/null || echo "No sensitive keys found"
```