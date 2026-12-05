# Enrichment-People Heartbeat — Sep 17 07:55 CDT

## Run Summary
- **Records processed**: 50 (from 24h cohort: 3,703 total, 3,701 still `enrichment_state=none`)
- **Model**: qwen2.5:7b at Ollama 127.0.0.1:11434 (native REST API, NOT llama.cpp 36909 which was DOWN)
- **Script**: `scripts/enrich-hb-20260917.py` — self-contained, Ollama-native API format
- **Method**: REST API via urllib.request in Python script → terminal() (execute_code BLOCKED in cron)
- **Duration**: ~4 minutes (~4s/record warm)
- **API timeout**: 90s per call (Ollama native generate endpoint)

## Endpoint Situation
- **llama.cpp 36909**: DOWN (empty output, not error — completely unresponsive)
- **Ollama 11434 native**: Working reliably via `/api/generate`
- **Fallback pattern confirmed**: Ollama native REST API at 11434 is the reliable fallback when llama.cpp is down
- **API format difference**: Ollama native uses `{"model", "prompt", "stream": false, "options"}` NOT OpenAI format `{"model", "messages", "max_tokens", "temperature"}`

## Occupation Distribution
| Occupation | Count | Note |
|-----------|-------|------|
| Real Estate Agent | 30 | Proper formatting |
| RealEstateAgent | 12 | Formatting issue — no space (needs normalization) |
| Software Engineer | 7 | |
| Photographer | 1 | |

## Contact Fields
| Field | Added | Reason |
|-------|-------|--------|
| Email | 0 | people_emails junction empty for cohort |
| Phone | 0 | people.phones table empty for cohort |
| Address | 0 | people.addresses table empty for cohort |

## Quality Gate
**FAILED** — 0% contact completeness < 80% threshold. All 50 flagged for secondary enrichment.
Occupation fill: 100% (50/50). But contact: 0% (0/50). Quality gate = min(100, 0) = 0%.

## Blockers (All Persistent)
1. DeepSeek balance NEGATIVE (hard stop — use Ollama free)
2. msv_queue permission denied (gamma_fleet only)
3. Holehe/Thatsthem bot-detected in cron mode
4. people.phones/people.addresses empty for target cohort
5. llama.cpp 36909 endpoint DOWN (Ollama 11434 native used as fallback)

## Batch Integrity
- 50 unique records processed, 0 duplicates, 0 batch loss
- All updated `last_processed_by='enrichment-people-hb'` and `enriched_at=NOW()`
- occupation column populated for all 50 (various formatting — normalization needed)

## Write-Backs
- knowledge_bridge entry #1298: target='altair', source='Enrichment-People'
- second_brain entry: topic='enrichment-people-heartbeat-20260917-0755', category='pipeline_state', expires 2026-09-24

## Occupation Normalization Required
```sql
UPDATE people.people SET occupation = replace(occupation, 'RealEstateAgent', 'Real Estate Agent')
WHERE last_processed_by = 'enrichment-people-hb' AND occupation = 'RealEstateAgent';
```