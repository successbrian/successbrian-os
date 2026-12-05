# Chuck (MiniCPM5-2B) — Ecosystem Implementation Gap

## Finding (Sep 16, 2026)

**Documentation says:** Chuck is the lead tagger — multi-label campaign-topic association loaded in Ollama at localhost:11434.

**Reality check:** No scripts under `/home/successbrian/scripts/`, `/home/successbrian/workspace/`, or agent profile directories were found directly invoking `openbmb/minicpm5-2b:q8_0` via `ollama run` or API calls.

**What this means:**
- Chuck is documented and available in Ollama (`ollama list` confirms `openbmb/minicpm5-2b:q8_0` is pulled)
- The fleet routing layer (model-routing skill) routes "Lead tagging / campaign-topic association → Chuck"
- But no standalone Python script or shell script was found that calls Chuck directly
- Likely invocation path: Ollama API endpoint (`http://localhost:11434/v1/chat/completions` or `/api/generate`) called by the routing layer, not via CLI `ollama run`

**Verification commands for future sessions:**
```bash
# Check if Chuck is loaded
ollama list | grep minicpm
curl -s http://localhost:11434/api/tags | jq '.models[] | select(.name | contains("minicpm"))'

# Search for actual invocations
grep -rn "openbmb/minicpm5-2b\|minicpm5-2b" /home/successbrian/scripts/ --include="*.py" --include="*.sh"
grep -rn "chuck" /home/successbrian/scripts/ --include="*.py" --include="*.sh" 2>/dev/null | grep -v "chuckrox\|chucksautocare\|chuckbaldwin\|@chuck\|networkchuck\|file-chucker\|Chuck Butler"
```

**Candidate tasks for Chuck (from chuck-tiering-and-jobs.md):**
1. Lead topic association (current documented role)
2. Staging-row QC (person vs company vs garbage)
3. Enrichment next-service routing
4. Scraper output validation (owner-email, GitHub commit email)
5. Inbound triage (needs-reply + topic)
6. Language detection (EN/ES/Tagalog)
7. Discrepancy pairwise confirmation

**Important:** Chuck is NOT for lead quality scoring, intent detection, occupation classification, near-duplicate matching, or enrichment cross-validation. Those go to Penny/Morpheus/Atlas.

## Model Availability (Sep 16, 2026)

Ollama currently hosts:
- openbmb/minicpm5-2b:q8_0 (Chuck, ~2.7GB) - LEAD TAGGER
- qwen2.5:1.5b (Router, ~986MB) - TASK ROUTING
- qwen2.5:7b (Penny, ~4.7GB) - NOT LOADED (dead reference in configs)
- qwen3:8b - loaded per cron reports

Note: `qwen2.5:7b` appears in profile configs as fallback but is NOT pulled in Ollama. Verify with `ollama list` before routing to it.