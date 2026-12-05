# Deep Research Worker Scripts

Located at `/home/successbrian/.hermes/profiles/altair/scripts/`

## Scripts

### `research_orchestrator.py`
Main orchestrator. Usage: `python3 research_orchestrator.py "research question"`
- Spawns 12 chapter workers in parallel
- Polls scrape_logs for completion
- Synthesizes all chapters into final document
- Saves to `/home/successbrian/research_{slug}_{timestamp}.md`

### `chapter_worker.py`
Single chapter worker. Usage: `python3 chapter_worker.py "Chapter Name" "Question" worker_num`
- Runs investigate → fact-check → gap analysis
- Posts results to scrape_logs (event='chapter_complete', source='chapter_worker')
- Uses DeepSeek API currently; swap in trained GGUFs when available

### `deep_research_worker_v2.py`
Single-script version (sequential, not distributed). 12-chapter × 3-pass.
- Investigate prompts each chapter with search results
- Fact-check prompts with verification sources
- Gap analysis reviews investigation + fact-check
- Same pipeline, synchronous execution

## Config

- Models 28 (investigator), 29 (fact-checker), 30 (gap-analyzer) are registered in `llm_trainer.altair.models`
- Each has 2 seeded training examples teaching its role-specific thinking pattern
- When trained GGUFs exist, swap the `llm()` call in each function to load the specialized model
