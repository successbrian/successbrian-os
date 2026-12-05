# Session Data Inventory — Altair Fine-Tuning Dataset

Captured 2026-06-15. For training Gemma 4 12B to replace DeepSeek as Altair's brain on the new K11 (arriving July 2026).

## Source Data

**Database:** `/home/successbrian/.hermes/profiles/altair/state.db` (68 MB SQLite)

**Structure:**
- `sessions` table: 23 sessions
- `messages` table: 9,588 messages
  - User messages: ~3,000
  - Assistant messages (my responses): ~2,400
  - Tool call results: ~4,100
- Total content: ~6 million characters (~1.5M tokens)

**Time span:** June 9–15, 2026 (1 week of real infrastructure work)

## Content Types in Sessions

Based on session review, the training data covers:

1. **Database migrations** — Cross-DB data migration, tracking tables, batch DELETE optimization
2. **Script rewiring** — Changing DB connections, schema rewrites, pipeline daemons
3. **Cron job management** — Creating, updating, removing schedules
4. **Agent profile setup** — Creating Hermes profiles, AGENTS.md files
5. **Infrastructure diagnostics** — PG audits, process checks, disk/hardware inspection
6. **Skill management** — Creating/updating SKILL.md files
7. **User corrections** — Brian correcting my tone, approach, architecture decisions
8. **Strategic planning** — Agent tier ranking, fine-tuning roadmap, fallback planning

## Tool-Call Patterns to Capture

The fine-tune needs to learn proper Hermes agent tool-call JSON format.

Key tools used in sessions: terminal, psql, write_file, patch, search_files, session_search, cronjob, skill_manage, memory.

## Fine-Tuning Approach (Planned)

- **Target model:** Gemma 4 12B (GGUF Q4_K_M, ~7.6 GB)
- **Method:** QLoRA via Unsloth or Axolotl
- **Hardware:** New K11 (July 2026) — dedicated inference box, ROCm to be tested there
- **Data prep:** Extract user+assistant pairs from state.db, format as ShareGPT-style conversation JSON
- **Training time estimate:** A few hours on the new K11 with ROCm

## Extraction Script (Future)

When ready to train, extract with:

```python
import sqlite3, json

db = '/home/successbrian/.hermes/profiles/altair/state.db'
conn = sqlite3.connect(db)

sessions = conn.execute('SELECT id FROM sessions').fetchall()
for (sid,) in sessions:
    msgs = conn.execute(
        'SELECT role, content, tool_calls FROM messages WHERE session_id=? ORDER BY id',
        (sid,)
    ).fetchall()
    
    conv = []
    for role, content, tool_calls in msgs:
        if role in ('user', 'assistant'):
            entry = {'from': role, 'content': content or ''}
            if tool_calls:
                entry['tool_calls'] = json.loads(tool_calls)
            conv.append(entry)
    
    with open(f'/tmp/training_data/session_{sid}.json', 'w') as f:
        json.dump(conv, f)
```

## Caveats

- Tool call outputs (intermediate computation results) should be excluded or minimized — the model needs to learn tool-use format, not memorize specific query results
- Some sessions contain credentials/private data — strip before training
- 1 week is a small dataset — prioritize quality over quantity, curate best sessions
