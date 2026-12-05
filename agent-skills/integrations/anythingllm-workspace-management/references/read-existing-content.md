# Reading Existing AnythingLLM Document Content (verified 2026-09-09)

Document TEXT is **NOT in the DB — it lives only on disk as JSON.** This is the READ path
(counterpart to the "Push Document Directly via SQLite" write path in SKILL.md).

## Where content actually lives
- Full text is at `/home/successbrian/anything-llm/storage/documents/custom-documents/{filename}.json`
  inside the `pageContent` field.
- Other fields in that JSON: `id`, `url`, `title`, `docAuthor`, `description`, `docSource`,
  `published`, `wordCount`, `token_count_estimate`.

## The DB tables do NOT hold content
- `workspace_documents` = metadata only: docId, filename, docpath, workspaceId,
  `metadata` (json: url/title/wordCount), timestamps.
- `workspace_parsed_files` = EMPTY (0 rows).
- `cache_data` = EMPTY (0 rows).
- `document_vectors` = pointer rows only (docId, vectorId, timestamps), no text.

## hotdir is cleared after ingestion
- `metadata.url` (e.g. `file:///home/successbrian/anything-llm/collector/hotdir/X.md`)
  points at a file that no longer exists. Do NOT treat hotdir as the source of truth, and
  do NOT conclude content is "lost" or "trapped in vectors" — it is preserved in the JSON.

## metadata is TEXT, not jsonb
- `metadata->>'url'` FAILS: `operator does not exist: text ->> unknown`.
- Correct: `metadata::jsonb->>'url'`, `metadata::jsonb->>'title'`, etc.

## Filename format
- `{basename}-{docUuid}.json` — the trailing uuid is the doc's `id`.
- Strip the suffix to recover the human name:
  `regexp_replace(filename, '-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.json$', '')`

## Scale gotcha (big undercount in the DB)
- `storage/documents/` holds ~93K files; `workspace_documents` has only ~700 rows. The DB
  table is just the ACTIVE workspace links, not the full corpus.
- Enumerate the real corpus with `find storage/documents -type f`, not the DB.
- Most of the ~93K are agent log sweeps (`raw-*-librarian-sweep-*.json`,
  `raw-ma2-sweep-*.json`) — filter those out when hunting actual rules/decisions.
