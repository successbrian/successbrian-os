# 10-Model Fleet Job Routing (Aug 2026)

Locked fleet. Each model has specific jobs. The Router (qwen2.5:1.5b) classifies incoming tasks and routes to the right model.

## Fleet → Job Map

### PENNY — qwen2.5:7b (4.7GB)
Fast extraction, no reasoning needed.
- SEO keyword extraction from scraped pages
- N-gram extraction from sitemaps
- Lead data normalization (name, phone, email)
- Deal triage classification (buy/skip/hold)
- Daily metrics extraction from DB queries
- Simple spam/scam detection
- Content brief outline generation
- Batch label/tag generation

### MORPHEUS — qwen2.5:14b (9.0GB)
Deep analysis, pattern recognition.
- Competitor gap analysis
- Topic cluster analysis
- Intent mapping (informational vs commercial)
- Deal quality scoring
- Weekly KPI analysis
- Lead quality scoring
- Market value estimation
- Agent reasoning for complex tasks

### SHAKESPEARE — llama3.3:70b-q4_K_M (42GB)
Content production, publish-ready. Only model authorized for human-facing output.
- Blog posts, Substack articles, newsletters
- Email sequences and sales copy
- Landing page copy
- Social media threads
- Video script outlines
- Seller offer messages

### PROMETHEUS 32K — gemma4:26b Q8, abliterated (~36GB)
Intelligence without refusals. 32K context.
- Deep lead intelligence on people/companies
- Competitive intelligence gathering
- Obituary-to-lead extraction
- Sensitive market research
- Full document analysis without filtering
- Financial/income estimation
- MLM compensation plan analysis
- Training data generation for other models

### PROMETHEUS 128K — gemma4:26b Q8, abliterated (~61GB)
Everything 32K does, plus massive context.
- Full book / long document summarization
- Multi-hour video transcript analysis
- Complete competitor website ingestion
- Multi-source intelligence fusion (20+ sources)
- Full podcast / interview extraction
- Year-long financial data analysis

### VISION — gemma4:e4b FP16 (9.6GB)
Any-to-any, image-text-to-text.
- Listing photo evaluation
- Landing page visual QA
- Screenshot analysis
- Document OCR
- Web rendering validation

### CODE — qwen2.5-coder:32b (19GB)
Agent self-repair and code generation.
- Lyra auto-fixes
- PR review
- Script generation
- Config generation
- Playwright test writing

### EMBEDDINGS — nomic-embed-text (274MB)
- Lead deduplication
- Semantic search
- Similar-listing detection
- Knowledge retrieval

### ROUTER — qwen2.5:1.5b (986MB)
- Task → model classification
- Email → handler routing
- Agent dispatch

### SPEECH — piper-tts (~1GB)
- Agent briefings
- Deal alerts
- Pipeline status
- Morning reports

## Routing Decision Rules

```
"extraction" or "classification" or "triage" → Penny
"analysis" or "scoring" or "pattern" → Morpheus
"content" or "write" or "publish" → Shakespeare
"research" or "intel" or "deep" → Prometheus 32K
"long document" or "full text" → Prometheus 128K
"image" or "screenshot" or "visual" → Vision
"code" or "fix" or "script" → Code
Anything refused by other models → Prometheus
```
