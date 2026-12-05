# Health Endpoint Verification Pitfalls (Sep 19 2026)

## AnythingLLM /api/health returns HTML, not JSON
- Endpoint: http://localhost:3000/api/health
- Returns HTML default page (HTTP 200 OK), NOT {"ok": true}
- Detection (correct): curl -s -o /dev/null -w '%{http_code}' -> 200 = UP
- Detection (WRONG): curl -s ... | grep "ok" -> always FAILS even when healthy
- Also verify via ps aux | grep anything-llm (processes running = healthy)

## PostgreSQL cross-database queries from cron
- Three-part naming (db.schema.table) FAILS in psql CLI with cross-database references error
- Affected: ecosystem_central.public.successbrian_outbox, dealsdesk_listings, marketplace_listings
- Correct: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT ..."
