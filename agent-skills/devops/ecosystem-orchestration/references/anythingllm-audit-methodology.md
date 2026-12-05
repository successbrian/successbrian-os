# AnythingLLM Audit Methodology

Auditing an AnythingLLM instance requires going beyond what the UI or agents report. Agents often check file existence without verifying workspace mapping, duplicates, or vector integrity. This methodology catches the gaps they miss.

## The Three Checks

### 1. Workspace vs Document Count Mismatch

The API endpoint `/workspace/{slug}/documents` often returns HTML instead of JSON (returns the web UI, not the API response). Don't trust it.

**Working endpoints:**
- `GET /api/v1/workspaces` — returns workspace list with vectorTag UUIDs
- `GET /api/v1/documents` — returns the file tree from the storage directory

**To identify missing mapping:**
- Compare workspace vectorTags from `/workspaces` against files in `storage/vector-cache/`
- Each workspace has a unique `vectorTag` UUID (e.g., `1f7a8b55-...`)
- Each vector-cache file is named by a UUID
- If **none** of the vector-cache UUIDs match any workspace vectorTag, the vector store files were orphaned — workspaces exist as empty shells with no embedded documents

### 2. Duplicate Detection via Content Hash

Same document uploaded multiple times under different filenames (.md vs .txt vs no extension) is the most common issue.

**Method:**
- Scan all `.json` files in `storage/documents/custom-documents/`
- Extract `pageContent` (first ~2000 chars is sufficient)
- SHA256 hash each and group by hash
- Documents with identical content but different filenames are duplicates

**Expected blast radius:** 55%+ of files are often redundant in a dumped ecosystem.

### 3. LanceDB Shell Check

AnythingLLM uses LanceDB as vector backend. LanceDB tables are in `storage/lancedb/`.

**Method:**
- List directories in `storage/lancedb/` — each is a table
- Check for `.idx`, `.bin`, `.arrow`, `.seg` files inside each table
- If tables exist but have **zero** data files (no `.idx`, no `.bin`), they're empty shells
- Compare LanceDB table names against workspace slugs — missing tables means no vectors were ever stored for that workspace

**Known pattern:** 21 LanceDB tables with 0 data files, while 691 vector-cache JSON files contain orphaned vectors with no workspace mapping.

## Root Cause Pattern

This state typically results from:
1. Files dumped into `storage/documents/custom-documents/` via hotdir sync or bulk upload
2. Documents were chunked and embedded into vector-cache files
3. **But** the embedding was never finalized into LanceDB tables OR the workspace vectorTags changed after embedding
4. The result: all files exist, all chunks exist in cache, but nothing connects to any workspace

## Remediation Path

A full rebuild is often cleaner than trying to reconnect orphaned vectors:

### Phase 1: Dedup + Classify
1. Scan all `.json` files in `storage/documents/custom-documents/`
2. Deduplicate by SHA256 content hash (first ~2000 chars is sufficient for dedup)
3. Classify each unique document into a target workspace using content-based keyword rules
4. Classification rules should be ordered by specificity — product names first, then MLM companies, then niches, then catch-alls (Agent Ecosystem, Research & Intel, System Health)
5. Junk detection (test files, stdin, debug docs) should be checked first before any other rule
6. Save the manifest for Phase 2

### Phase 1 Implementation Notes
- 3,620 files → ~1,653 unique documents is typical (54% savings)
- Content hash dedup catches: same doc uploaded as .md and .txt and no-extension
- Classification must use content (title + first 300 chars of pageContent), not just filename
- **Pitfall:** Generic keywords like "level" match Le-Vel docs. Use "le-vel" specifically.
- **Pitfall:** "Options" keyword matches documentation about "options" not options trading. Use "covered call" or "call option" specifically.
- **Pitfall:** Agent ecosystem configs (soul_, user_, tools_, workspace- prefixes) need their own rule group before generic niches.
- The manifest should save per-workspace doc lists for Phase 3 uploading.

### Phase 2: Condense Training Data
Many documents in Research & Intel and System Health categories are verbose one-off agent reports (thermal analysis, bottleneck investigations, pipeline reviews). These should be condensed into 2-4 line training entries:

```
**Pattern:** [Symptom pattern name]
**Symptom:** [What happens]
**Resolution:** [What fixed it]
**Prevention:** [How to avoid]
```

Condensed entries become future LLM training data. Originals can be archived after condensation.

**Pitfall:** Keep the finding, not the investigation. "Thermal throttling on Gamma → offload to Alpha" not "I checked the CPU temps at 14:30 and they were 87C and then I looked at the load average..."

### Phase 3: Wipe + Rebuild
1. Delete all existing documents from AnythingLLM
2. Delete all orphaned vector-cache files (`storage/vector-cache/`)
3. Delete all empty LanceDB tables (`storage/lancedb/` — verify zero data rows first)
4. Create the new workspace structure
5. Upload each unique doc to the correct workspace
6. Rebuild embeddings per workspace
7. Verify RAG queries return correct results

Expected: 3,600+ files to ~800-1,000 unique valuable documents.

### Workspace Structure Pattern (from Jul 12, 2026 classification)
- **LAYER A — Skins** (branded storefronts on third-party MLM engine): CryptoStreemz, AegeanVedaFlow, WebinarBiz
- **LAYER B — FLOW Suite** (Brian's SaaS IP): ContactFlowCRM, BannerFlowMGR, SocialFlowMGR, AgentFlowAI
- **Standalone Products**: DealsDesk, Mobile Home Deal Engine, VextorGrid, DoughDiamonds, NovusFere, Civitas (Reserve/Mart/DEX), BannerBedlam, CompassOrbit, SmartLink, SuccessAcademy, Admin Portal, Global Assets
- **MLM Companies** (distributorships): Oliabo, GotBackup, Le-Vel, Neumi, LifeWise, Millionaire Man Cave, Texit/Iskander, SparkyAI
- **Projects**: ClassKrush, TriviaKrush, ChoozPoll
- **Niches** (mini-businesses with own agents/blogs/social): Crypto, Health, Real Estate, AI/LLMs, Forex, Stocks, Options, Tax Liens
- **Internal Ops**: Agent Ecosystem, Infrastructure & Nodes, Technical/Dev, SOPs
- **Channel Workspaces**: Lead Gen, Content & SEO, Social Media, Personal Finance, Research & Intel
