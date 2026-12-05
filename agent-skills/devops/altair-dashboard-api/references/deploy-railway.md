# Railway + Neon Deployment Guide

## Prerequisites

- Railway account: https://railway.app
- Neon account: https://neon.tech (or Supabase)
- GitHub repo with this code

## Step 1: Create Neon Databases

Go to https://neon.tech → Create 3 databases:

| Database | Purpose |
|----------|---------|
| `people_unified` | Lead enrichment, SearXNG discoveries, tasks |
| `ecosystem_central` | Approvals, CEO decisions, KB, triage, agent_dreams |
| `anythingllm` | AnythingLLM workspace documents |

For each:
1. Click "Create project" → name it
2. Copy connection string: `postgresql://user:pass@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require`
3. Save all three strings

## Step 2: Migrate Data from K11-Alpha

```bash
# On K11-Alpha (this machine)
pg_dump -h 127.0.0.1 -p 5432 -U memory_writer people_unified > /tmp/people_unified.sql
pg_dump -h 127.0.0.1 -p 5432 -U memory_writer ecosystem_central > /tmp/ecosystem_central.sql
pg_dump -h 127.0.0.1 -p 5432 -U memory_writer anythingllm > /tmp/anythingllm.sql

# Transfer to local machine or run psql directly if you have Neon access
psql "postgresql://user:pass@ep-xxx.neon.tech/people_unified?sslmode=require" < /tmp/people_unified.sql
psql "postgresql://user:pass@ep-xxx.neon.tech/ecosystem_central?sslmode=require" < /tmp/ecosystem_central.sql
psql "postgresql://user:pass@ep-xxx.neon.tech/anythingllm?sslmode=require" < /tmp/anythingllm.sql
```

## Step 3: Deploy to Railway

```bash
# 1. Install Railway CLI
curl -fsSL https://railway.app/install.sh | bash

# 2. Login & initialize
cd /home/successbrian/dashboard-api
railway login
railway init --name altair-dashboard

# 3. Add PostgreSQL (Railway provisions it)
railway add postgresql

# 4. Set environment variables (Railway gives you PG* vars)
railway variables set PEOPLE_UNIFIED_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ECOSYSTEM_CENTRAL_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ANYTHINGLLM_DSN="${{Postgres.DATABASE_URL}}"

# If using separate Neon DBs instead of Railway PG:
railway variables set PEOPLE_UNIFIED_DSN="postgresql://user:pass@ep-xxx.neon.tech/people_unified?sslmode=require"
railway variables set ECOSYSTEM_CENTRAL_DSN="postgresql://user:pass@ep-xxx.neon.tech/ecosystem_central?sslmode=require"
railway variables set ANYTHINGLLM_DSN="postgresql://user:pass@ep-xxx.neon.tech/anythingllm?sslmode=require"

# 5. Deploy
railway up
# → Gives you: https://altair-dashboard-api.railway.app
```

## Step 4: Update Android App

Edit `/home/successbrian/dashboard-android/app/src/main/java/com/altair/dashboard/data/api/ApiClient.kt`:

```kotlin
// Change from:
private const val BASE_URL = "https://bone-how-delays-mountains.trycloudflare.com/"
// To:
private const val BASE_URL = "https://altair-dashboard-api.railway.app/"
```

Rebuild APK: `./gradlew assembleDebug`

## Step 5: Verify Production

```bash
curl https://altair-dashboard-api.railway.app/health
curl https://altair-dashboard-api.railway.app/api/v1/summary
```

## Notes

- **Railway free tier:** 500 hrs/month, sleeps after inactivity
- **Neon free tier:** 3GB storage, 0.5 CPU, auto-suspends
- **Both auto-suspend** — first request after sleep takes ~10-30s
- **No uptime guarantee** on free tiers — acceptable for personal dashboard
- **For 24/7:** upgrade to paid plans or use Fly.io with persistent volumes

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Build fails on Kotlin serialization | Add `kotlinx-serialization` plugin version to root `build.gradle.kts` |
| DB connection refused | Check SSL mode (`?sslmode=require`) and IP allowlist (Neon allows all by default) |
| JSONB parsing errors | Ensure `json.loads()` on `metrics` field in `get_ceo_decisions` |
| AnythingLLM camelCase columns | Use quoted identifiers: `wd."createdAt"`, `wd."workspaceId"` |