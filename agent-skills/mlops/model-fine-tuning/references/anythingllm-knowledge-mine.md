# AnythingLLM Knowledge Mining for Training Data

How to explore an AnythingLLM installation for training material — documents, ecosystem knowledge, vectors, and synthetic Q&A generation.

## Document Location

AnythingLLM stores documents as JSON files on disk and references them in PostgreSQL.

### Disk Path

```
/home/successbrian/anything-llm/storage/documents/custom-documents/
```

Each file is JSON with keys:

| Key | Type | Description |
|-----|------|-------------|
| `id` | string | UUID |
| `url` | string | Source URL or file:// path |
| `title` | string | Document title |
| `docAuthor` | string | Author |
| `description` | string | Description |
| `docSource` | string | Source identifier |
| `chunkSource` | string | Chunk identifier |
| `published` | bool | Published flag |
| `wordCount` | int | Word count |
| `pageContent` | string | The actual document text |

### PostgreSQL Tables

The anythingllm database has 32 tables. Key ones for training:

| Table | Count | Purpose |
|-------|-------|---------|
| `ecosystem_knowledge` | 80 | Structured facts (infrastructure, architecture, business rules, pricing) |
| `workspace_documents` | 720 | Document metadata (title, workspace, path) |
| `document_vectors` | 7,382 | Pre-chunked vector segments of document content |
| `workspace_chats` | 45 | Past chat histories in AnythingLLM |
| `workspaces` | 16 | Workspace organization |

## Exploration Commands

### Document Inventory

```sql
SELECT w.name, COUNT(wd.id) as docs
FROM public.workspaces w
LEFT JOIN public.workspace_documents wd ON wd."workspaceId" = w.id
GROUP BY w.id, w.name ORDER BY docs DESC;
```

### Ecosystem Knowledge (All Active)

```sql
SELECT name, category, severity, LEFT(value, 100) as val, source_agent
FROM public.ecosystem_knowledge WHERE active=true
ORDER BY category, name;
```

### Vector Store Size

```sql
SELECT COUNT(*) FROM public.document_vectors;
```

### Find Documents by Keyword

```sql
SELECT id, filename FROM public.workspace_documents
WHERE filename ILIKE '%ECOSYSTEM_BIBLE%' OR filename ILIKE '%SOP%'
ORDER BY id;
```

### Document Content (via disk JSON)

```python
import json, os
doc_dir = "/home/successbrian/anything-llm/storage/documents/custom-documents/"

# Find and read a document by filename pattern
for fname in os.listdir(doc_dir):
    if "ECOSYSTEM_BIBLE_v5.2" in fname:
        with open(os.path.join(doc_dir, fname)) as f:
            doc = json.load(f)
        print(f"Title: {doc['title']}")
        print(f"Words: {doc['wordCount']}")
        print(f"Content preview: {doc['pageContent'][:500]}...")
        break
```

## Document Inventory (Production, Jun 2026)

Key documents found in the custom-documents directory (~3,585 files):

| Document Category | Count | Examples |
|------------------|-------|----------|
| Core architecture | ~10 | ECOSYSTEM_BIBLE, GAP_REPORT, ROADMAP, STRATEGIC_OPERATIONS |
| Agent SOPs | ~15 | AGENT_SOP, SELF_HEALING_PROTOCOL, BOT_COMMAND_PROTOCOL |
| Oliabo | ~8 | Outreach blueprint, funnel docs, campaign materials |
| Technical | ~20 | VPS nodes, redirectors, dashboards, CRM |
| Pipeline/Animation | ~5 | ANIMATION_PIPELINE, CrewAI bot profiles |

### Word Counts of Key Documents

| Document | Words | Chars |
|----------|-------|-------|
| ECOSYSTEM_BIBLE v5.2 | 6,209 | 36,247 |
| STRATEGIC_OPERATIONS | 3,136 | 20,252 |
| ECOSYSTEM_BIBLE v1 | 1,276 | 8,533 |
| Compressed Facts | 1,586 | 11,074 |
| AGENT_SOP | 524 | 3,738 |
| SELF_HEALING_PROTOCOL | 256 | 1,820 |
| OLIABO_OUTREACH_BLUEPRINT | 474 | 3,055 |

## Ecosystem Knowledge Categories

The `ecosystem_knowledge` table stores structured facts tagged by category:

| Category | Description | Example |
|----------|-------------|---------|
| `infrastructure` | IPs, ports, hostnames | `node-alpha-ip: 100.118.53.47` |
| `architecture` | System design decisions | `three-node-arch: Alpha/Gamma/Zero` |
| `agent-role` | What each agent does | `ma1-ma2-role: Librarians+Maintainers` |
| `business-rule` | Operational rules | `65pct-rule: Execute if 65%+ confident` |
| `decision-log` | Historical decisions | `switched-to-postgresql: Migrated Baserow` |
| `pricing` | Revenue and costs | `revenue-oliabo: $35/mo` |
| `secret` | Credentials (masked) | `deepseek-api-key: sk-***` |
| `tool-config` | Tool endpoints | `anythingllm-api-endpoint: localhost:3001` |

## Synthetic Q&A Generation

Use these prompts to generate training pairs from knowledge docs:

### From Structured Knowledge

```
Given the following ecosystem fact, generate 3 Q&A training pairs
that test understanding of this information:

Fact: {name} = {value} ({category})
Description: {description}

Format each pair as:
Q: <question>
A: <answer>
```

### From Document Content

```
Given the following text from an architecture document, generate
Q&A pairs that test understanding of key concepts. Focus on:
- System architecture decisions and their rationale
- Agent roles and responsibilities
- Business rules and constraints
- Infrastructure configuration

Text:
{doc_content}

Format as JSON array of {"messages": [
  {"role": "user", "content": "<question>"},
  {"role": "assistant", "content": "<answer>"}
]}
```

### Quality Checks

Before adding synthetic data to the training set:

1. Spot-check 10% of generated pairs for factual accuracy
2. Remove pairs where the answer is too generic ("depends on context")
3. Remove pairs where the answer is wrong (the generator misinterpreted the source)
4. Tag synthetic data with `source='synthetic'` and `tags=['synthetic', 'knowledge_base']` so it can be excluded during evaluation

## Production Results (Jun 15, 2026)

- 3,585 custom document files on disk, 720 registered in PostgreSQL
- 80 ecosystem knowledge entries across 13 categories
- 7,382 document vectors (pre-chunked segments)
- 16 workspaces organizing documents: K11-Alpha Workspace (309 docs), test (240), gamma-intel (48), SuccessBrian Skills (44), Infrastructure & Nodes (27), Ecosystem Policies & SOP (13), and 10 more
- Most valuable training documents: ECOSYSTEM_BIBLE v5.2 (6,209 words), STRATEGIC_OPERATIONS (3,136 words)
- Combined with 547 session-extracted examples (~2.8M tokens), potential for ~1,000+ training examples
