# Ollama Local Model Phone Enrichment Limitation

## Finding (Nov 16 2026)

Ollama models on localhost (qwen2.5:7b, qwen2.5:3b) have **zero internet access** and cannot perform phone number enrichment.

## Test Evidence

Tested on 28 contacts via `ollama generate`:
- Brian Lathe: null (conf 0)
- Darius Balaoing: null (conf 50)
- Bobbie: null (conf 20)
- All remaining contacts: null

## Implication

Phone enrichment via local Ollama models is **not viable**. Requires:
- V4 Pro cloud (positive balance, internet access), OR
- External internet-connected enrichment agent, OR
- Manual lookup and direct DB insert

## Previous Evidence

44 prior `phone-enrich` qwen_task_queue tasks all completed with zero phone data written. This is consistent with the Ollama limitation — not a transient failure.

## Workaround

When V4 Pro unavailable, enrichment should focus on fields that don't require web access:
- Occupation: already 100% populated in people_people
- Notes enhancement from existing email/organization data
