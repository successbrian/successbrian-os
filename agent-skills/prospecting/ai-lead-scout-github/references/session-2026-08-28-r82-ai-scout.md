# R82 — AI Scout Session (Aug 28, 2026)

## Method
Direct clone harvest via `scripts/clone-harvest.py` at `--depth=100` with
`--filter=blob:none` metadata-only clones. 17 fresh repos pre-checked via
`git ls-remote`. 12 cloned successfully, 5 failed (auth-gated despite ls-remote OK).

## Repo results

| Repo | Stars | Status | Leads |
|------|-------|--------|-------|
| modelcontextprotocol/servers | 25K | ✅ fresh | 93 |
| facebookresearch/segment-anything | 45K | ✅ fresh | 7 |
| huggingface/tokenizers | 14K | ✅ fresh | 6 |
| assemblyai/assemblyai-python-sdk | 4.2K | ✅ fresh | 3 |
| openpipe/openpipe | 5.4K | ✅ fresh | 3 |
| huggingface/huggingface_hub | 12K | ✅ fresh | 2 |
| langgenius/dify | 152K | ✅ fresh | 2 |
| milvus-io/milvus | 45K | ✅ fresh | 1 |
| **Total** | | **12 cloned** | **117** |
| together-ai/together-cookbook | 18K | ❌ auth-gated | 0 |
| cohere-ai/cohere-py | 8.5K | ❌ auth-gated | 0 |
| replicate/replicate | 17K | ❌ auth-gated | 0 |
| pinecone/pinecone-python-client | 2.9K | ❌ auth-gated | 0 |
| logit-dot-io/logit | 3.2K | ❌ auth-gated | 0 |

## DB-level results
- 226 raw → 117 net-new after dedup against 2.51M existing emails
- 97 auto-enriched to `enriched` status within 15 min (enrichment daemon caught up)
- 3 garbage leads removed (status=bad, primary_email=NULL)
  - aras88@macbookpro.home (.home mDNS domain)
  - github@yuruiz.com (vanity github@ prefix)
  - git@xanderlent.com (vanity git@ prefix)

## Key findings

### 1. modelcontextprotocol/servers is a goldmine
93 of 117 leads (80%) came from a SINGLE repo. MCP is the hottest AI protocol
(May 2026 surge). Other MCP org repos (python-sdk, java-sdk, typescript-sdk,
go-sdk, swift-sdk) are likely fresh — target for R83.

### 2. git ls-remote false positives for auth-gated repos
`git ls-remote` returned exit 0 for ALL 17 repos, but 5 failed to clone with
"could not read Username for 'https://github.com'". GitHub's ls-remote endpoint
returns success for private repos (returns empty refs but exit 0). DO NOT use
ls-remote as the sole auth-gate pre-check. The clone-harvest.py script already
handles this correctly (checks returncode, skips FAILED repos). The pre-check
is only for informational purposes.

### 3. DB DELETE on people.people is extremely slow
people.people has 274M+ rows with 26 FK-referencing tables. DELETE by id times
out (tested: 30s, 720s both failed). Use UPDATE (status='bad', primary_email=NULL)
instead of DELETE for cleanup. See ai-lead-scout-github:DB-DELETE-SLOWNESS pitfall.

### 4. Enrichment daemon catches up fast
97/117 leads (83%) auto-enriched to `enriched` within 15 minutes. The daemon
(holehe + social enrichment) processes new ai-scout leads automatically. Status
transitions: new → processing → enriched. Verify by email linkage, not status.

## Auth-gated repos confirmed (skip for clone, try API commit fetch)
- together-ai/together-cookbook (renamed to together-ai/cookbook or private)
- cohere-ai/cohere-py (may be cohere-ai/cohere-py-sdk)
- replicate/replicate (renamed or private)
- pinecone/pinecone-python-client (renamed to pinecone-io/pinecone-python-client)
- logit-dot-io/logit (private or renamed)
