# YouTube Knowledge Extraction Worker

**Script:** `scripts/yt_knowledge_extractor.py`
**Pipeline:** Transcript → Extract → Cross-reference → Generate opportunities → Save + log

## Flow

1. yt-dlp downloads transcript/auto-captions
2. Research investigator model extracts key concepts, facts, tools, frameworks
3. Cross-reference against ecosystem knowledge (AnythingLLM, architecture doc)
4. Identify gaps and opportunities — connections to Oliabo, Got Backup, etc.
5. Generate 5-10 concrete action items per video
6. Save to markdown file, log to scrape_logs

## Usage

```bash
python3 scripts/yt_knowledge_extractor.py "https://youtube.com/watch?v=..."
```

## Output

- Saved to `/home/successbrian/yt_insights_{timestamp}.md`
- Logged to `public.scrape_logs` with event='yt_knowledge_extracted', source='yt_extractor'
- Next retrain cycle: new knowledge feeds all 22 models

## Integration

Every video Brian watches becomes new training data, new blog ideas, new product features, new lead intelligence. The system learns from everything consumed, not just what's created.
