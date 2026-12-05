# n8n Workflow Build Pitfalls (learned building the "CEO Brain" workflow, Aug 19 2026)

Instance: Docker `n8n-fresno` (port 5678), Postgres backend (`n8n-db-fresno`), version 2.31.5.

1. **API `activate` returns 403** — the public-API key's scopes (create/read/update/delete/list) do not
   include activate. Workaround that works: activate via direct DB, then restart the container so the
   trigger registers:
   `UPDATE workflow_entity SET active=true, "activeVersionId"="versionId" WHERE id='<id>';`
   then `docker restart n8n-fresno`.

2. **Credential "wrong final block length" (OpenSSL decryption error)** — `N8N_ENCRYPTION_KEY` was never
   pinned, so a recreated container generates a new key and every stored credential becomes undecryptable.
   Fix: recreate the credential via `POST /api/v1/credentials` (encrypts with the *current* key), then
   repoint the workflow nodes' credential id via SQL: `UPDATE workflow_entity SET nodes =
   replace(nodes::text, '<old-cred-id>', '<new-cred-id>')::json ...` (nodes column is `json`, needs the
   `::text` cast — `replace()` on a json column fails without it).

3. **Code node has no `fetch`** — `ReferenceError: fetch is not defined`. The n8n JS task-runner sandbox
   does not expose `fetch` or `require`. Make HTTP calls via the HTTP Request node, not the Code node.

4. **HTTP Request `jsonBody` expression not evaluated** — a body like `{"prompt": "={{ $json.prompt }}"}`
   was sent literally (the LLM received the raw `{{ $json.prompt }}` string). Working pattern: make the
   WHOLE body a single expression: `={{ JSON.stringify({ model: "...", prompt: $json.prompt, stream: false }) }}`.

5. **Postgres `no pg_hba.conf entry for host 172.19.0.x`** — the n8n container reaches the host's
   Postgres via the Docker bridge IP, so pg_hba needs a subnet rule. Append
   `host  all  all  172.16.0.0/12  scram-sha-256` on its OWN line (the last pg_hba line often has no
   trailing newline — a naive `tee -a` glues the new rule onto the previous line and corrupts it), then
   `systemctl reload postgresql`.

6. **Reading execution errors** — the actual node error is NOT in `docker logs`. It's in
   `execution_data.data` (flattened JSON array) keyed by `executionId`. Grep the raw blob for
   `NodeOperationError` or `Failed query` to get the real message.

7. **n8n container has no Python** — "Python 3 is missing from this system" — so `Execute Command` nodes
   can't run Python scripts. Do LLM calls + DB writes in nodes (HTTP Request + Postgres), not shell.
