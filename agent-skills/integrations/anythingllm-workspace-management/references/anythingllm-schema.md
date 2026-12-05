# AnythingLLM SQLite Schema Reference

## Database Location
- `/home/successbrian/anything-llm/server/storage/anythingllm.db`

## Workspaces Table
```sql
CREATE TABLE "workspaces" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "name" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "vectorTag" TEXT,
    "createdAt" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "openAiTemp" REAL,
    "openAiHistory" INTEGER NOT NULL DEFAULT 20,
    "lastUpdatedAt" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "openAiPrompt" TEXT,
    "similarityThreshold" REAL DEFAULT 0.25,
    "chatModel" TEXT,
    "topN" INTEGER DEFAULT 4 CHECK ("topN" > 0),
    "chatMode" TEXT DEFAULT 'chat',
    "pfpFilename" TEXT,
    "chatProvider" TEXT,
    "agentModel" TEXT,
    "agentProvider" TEXT,
    "queryRefusalResponse" TEXT,
    "vectorSearchMode" TEXT DEFAULT 'default'
);
CREATE UNIQUE INDEX "workspaces_slug_key" ON "workspaces"("slug");
```

## Key Fields
- `slug`: unique identifier, used in API paths and document uploads
- `vectorTag`: UUID for vector store association
- `chatProvider`: "ollama", "openai", etc.
- `chatModel`: model name like "qwen2.5:7b"
- `agentProvider` / `agentModel`: optional agent configuration

## API Keys
- `api_keys` table: stores `secret` field
- `system_settings.hub_api_key`: must match `api_keys.secret`
- Both must be ≤31 chars
