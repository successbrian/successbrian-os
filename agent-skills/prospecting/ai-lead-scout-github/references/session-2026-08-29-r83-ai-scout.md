# R83 AI Scout Session — Aug 29, 2026

## Summary

**Goal:** Find 5-10 high-quality AI prospect leads via GitHub commit harvesting.
**Platforms attempted:** Reddit, Twitter, YouTube, Quora (all blocked/dead per Source Reality table).
**Method:** Direct git clone + `git log --format=%an <%ae>` extraction from fresh, untouched repos.
**DB:** people_unified (Postgres on localhost).

## Source Reality (Confirmed This Session)

| Platform | Result | Detail |
|----------|--------|--------|
| web_search | 0 leads | Returns openai.com, chatgpt.com, gemini.google.com homepages only |
| Reddit | Blocked | Login wall |
| Twitter | Blocked | Network restriction |
| YouTube | Dead | Platform pages only, JS-rendered, no emails |
| Quora | Dead | No results |
| GitHub (clone) | ✅ PRODUCTIVE | 104 raw from 15 repos → 9 net-new after DB dedup |

## Repos Targeted (15 repos)

### MCP SDK siblings — "Still-untouched for R83" per R82 note
| Repo | Stars | Existing DB Leads | Cloneable |
|------|-------|-------------------|-----------|
| modelcontextprotocol/python-sdk | 24,154★ | 1 | ✅ |
| modelcontextprotocol/typescript-sdk | 13,276★ | 1 | ✅ |
| modelcontextprotocol/go-sdk | 5,035★ | 5 | ✅ |
| modelcontextprotocol/swift-sdk | 1,479★ | 0 | ✅ |
| modelcontextprotocol/java-sdk | 3,673★ | 9 | ✅ |

### Additional fresh AI repos (0-4 existing leads)
| Repo | Stars | Existing DB Leads | Cloneable |
|------|-------|-------------------|-----------|
| huggingface/transformers.js | 16,277★ | 0 | ✅ |
| bentoml/bentoML | 8,813★ | 0 | ✅ |
| weaviate/weaviate | 16,759★ | 2 | ✅ |
| milvus-io/milvus | 45,873★ | 1 | ✅ |
| deepset-ai/haystack | 26,361★ | 4 | ✅ |
| guidance-ai/guidance | 21,730★ | 4 | ✅ |
| pydantic/pydantic-ai | 19,579★ | 0 | ✅ |
| letta-ai/letta | 24,485★ | 0 | ✅ |
| chroma-core/chroma | 29,182★ | 0 | ✅ |
| qdrant/qdrant | 34,261★ | 0 | ✅ |

### Auth-gated repos (skipped — clone fails with "could not read Username")
- qwen-code/qwen-code
- mistralai/mistral.rs
- anthropic/cookbook
- cohere-ai/cohere-rust
- getllm/llm
- mem0/mem0
- langchain-ai/openai-tools
- pinecone-io/learn

## Yield

```
Raw leads before DB dedup: 104
DB dedup (email + name-count): 104 → 11 (90 email dupes, 3 name dupes)
Manual quality filter: 11 → 9 (removed QA Claude bot, Hamody We suspicious email)
Inserted: 9 leads, 9 emails (100% email coverage)
```

### Dupe rate: 87% (90/104) — AI contributor ecosystem heavily consolidated.

### 2 leads filtered out (low quality)
1. **QA Claude** <qa@weaviate.io> — QA bot/system account. "QA" is a 2-char all-caps acronym, not a real first name.
2. **Hamody We** <iosapk.org@gmail.com> — email local part "iosapk.org" is a domain name, not a real username.

## Filter Improvements (Aug 29)

### is_bad_email() — 2 new checks:
1. Added `'qa'` to exact local-part match
2. Added domain-as-local-part TLD check: reject if `local.endswith(tld)` for (`.com`, `.org`, `.net`, `.io`, `.ai`, `.me`, `.co`, `.dev`)

### is_bad_name() — 1 new check:
1. Single-word all-caps abbreviation: `len(parts[0]) <= 3 and parts[0].isupper() and parts[0].isalpha()`

## Final Leads Inserted (DB IDs 276629698–276629706)

| First | Last | Email | Repo | Stars | Topic |
|-------|------|-------|------|-------|-------|
| Maksym | Mova | maks.mova@gmail.com | modelcontextprotocol/swift-sdk | 1,479★ | mcp |
| Semen | Kudriavtsev | sam@kudr.me | modelcontextprotocol/swift-sdk | 1,479★ | mcp |
| Alexey | Ivashko | mcivashko@gmail.com | modelcontextprotocol/swift-sdk | 1,479★ | mcp |
| Stephen | Tallent | stallent@mercuryintermedia.com | modelcontextprotocol/swift-sdk | 1,479★ | mcp |
| Minsung | Son | sns2831@gmail.com | modelcontextprotocol/java-sdk | 3,673★ | mcp |
| Nimra | Khalid | nimra3261@gmail.com | chroma-core/chroma | 29,182★ | ai-vector-db |
| Alexis | Placet | placet.alexis@protonmail.com | huggingface/datasets | 8,900★ | llm-data |
| Gautam | Kishore | gautam@eulogik.com | huggingface/datasets | 8,900★ | llm-data |
| Jackie | Tien | jackietien97@gmail.com | huggingface/datasets | 8,900★ | llm-data |

## Key Takeaways

- GitHub clone-harvest is the only viable AI prospect source. All other platforms blocked/dead.
- MCP SDK siblings productive: swift-sdk (0→4), java-sdk (9→1).
- Dupe rate 87% — fresh repos are key to net-new leads.
- Filter improvements now catch QA abbreviations and domain-as-local-part emails.