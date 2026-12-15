# Intel combing pipeline

Brian, 2026-12-14: comb through all intel this way. Landing shape:
individual facts to PostgreSQL, long words to AnythingLLM, pointer
between. Entity cards approved 2026-12-14 23:56 CST.

## Shape
1. Archive source verified (preservation first, nothing deleted).
2. Strip by code to intel text; chunk source-agnostic:
   {chunk_id, source, source_id, date, provenance, text}
   in successbrian_os.intel_comb_chunks.
3. Node-zero Qwen3 8B extracts items (extract.py, resumable,
   concurrency 1): kind/text/confidence + entities/aliases +
   exact supporting quote. Code adds span offsets, observed date,
   dedupe hash, entity-card lookup-or-propose, workspace routing.
   Items are proposals in intel_comb_items.
4. Judge gate (Sonic; Spencer proof batches labeled): keepers land
   as fact rows in altair.second_brain + distilled long doc in
   AnythingLLM intel-comb workspace (judge_land.py), pointer both
   ways (second_brain_id on item; batch doc names item range).
5. Entity cards: intel_comb_entities + intel_comb_fact_entities,
   lookup-first by name_key/alias, new entities status=proposal.

## Sources
- #1 mavity-openclaw (running): 60,988 sessions May-Dec 2026.
- Next in Brian order: audio Plaud Pro + Pocket (gate: Brian
  sample exports, not tonight), financial, news. Adapters are new
  strip_* producers emitting the same chunk format.
- Goal goal:second-brain-up-a-level, projects P1-P5, gate steps
  intel-comb-p*-g* in PM.

## Ops
- status.py / status.py --check-archive (QA 1199/1200/1210).
- Extractor reaches node-zero Ollama (localhost-only) via SSH
  tunnel from alpha. Killing the client does not cancel Ollama
  generation; avoid timeouts, keep num_predict bounded.
