# OS Publishing Director — Detailed Reference

## Architecture Overview

The OS Publishing Director is the centralized publishing engine that manages posting to both Substack and Medium. VP agents drop raw Markdown into `os_content_queue`; the OS handles all strategy, formatting, and platform-specific publishing.

## Components

### 1. Unified Content Queue (`public.os_content_queue`)

Single drop point for all agents — Substack + Medium.

```sql
CREATE TABLE IF NOT EXISTS public.os_content_queue (
    content_id SERIAL PRIMARY KEY,
    source_agent VARCHAR(50) NOT NULL,
    target_ecosystem VARCHAR(50) NOT NULL,
    raw_markdown TEXT NOT NULL,
    suggested_title TEXT NOT NULL,
    seo_keywords TEXT[],
    status VARCHAR(20) DEFAULT 'queued',
    publish_to_substack BOOLEAN DEFAULT TRUE,
    publish_to_medium BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 2. Publishing Director Daemon (`/home/dealsdesk/scripts/os_publishing_director.py`)

Scheduled job that pulls queued content and applies the following rules:

**Rule 1: Dynamic CTA Injection**
Reads `offer_performance_matrix` and appends the highest-converting CTA block for the target ecosystem.

**Rule 2: AEO/SEO Formatting**
Injects FAQ blocks, JSON-LD schema markup, meta descriptions, and header hierarchy.

**Rule 3: UTM Tagging**
Wraps all outbound links with `?utm_source=successbrian_os&utm_medium={platform}`.

### 3. Medium REST API Gateway

```python
requests.post(
    f"https://api.medium.com/v1/users/{MEDIUM_USER_ID}/posts",
    headers={"Authorization": f"Bearer {MEDIUM_ACCESS_TOKEN}"},
    json={
        "title": title,
        "contentFormat": "markdown",
        "content": content,
        "canonicalUrl": substack_url,  # ← Critical for SEO
        "tags": keywords
    }
)
```

### 4. Substack Publishing Gateway

Two methods:
- **Option A:** Python session token API (`substack.sid` cookies → internal API)
- **Option B:** Playwright headless automation on K11/VPS

## Workflow

```
Agent drops raw Markdown via A2A
        │
        ▼
  webhook_router.py (content:ready route)
        │
        ▼
  os_content_queue (public schema)
        │
        ▼
  os_publishing_director.py (scheduled via cron)
        │
        ├──► Apply AEO/SEO formatting
        ├──► Inject dynamic CTA based on EPC
        ├──► Inject UTM tags into all outbound links
        ├──► Publish to Substack (primary)
        └──► Publish to Medium (syndication with canonicalUrl → Substack)
```

## CLI Commands

```bash
# View the publishing queue
dealsdesk publishing queue

# Run a publishing cycle
dealsdesk publishing run

# Publish specific content
dealsdesk publishing publish --content-id 1 --platform both

# Track published URLs
dealsdesk publishing track --content-id 1 \
  --substack-url https://substack.com/p/xxx \
  --medium-url https://medium.com/p/yyy
```

## Key Design Decisions

1. **Agents don't need to know strategies** — they just drop raw Markdown. The OS handles CTA placement, SEO formatting, and UTM tagging centrally.
2. **Medium gets canonicalUrl pointing to Substack** — drives traffic to your primary platform without duplicate content penalties.
3. **Revenue-weighted CTAs** — the highest-EPC offer's CTA block is automatically appended.
4. **AEO formatting is automatic** — FAQ blocks, schema markup, and meta descriptions are generated from the content, not the agent.

## Pitfalls

- **Medium canonicalUrl required** — Without it, Medium's copy is treated as duplicate content by search engines. Always pass the Substack URL as `canonicalUrl`.
- **Substack has no official API** — Requires session cookie or Playwright automation. Both need Brian's credentials.
- **Credentials not yet configured** — `SUBSTACK_SESSION_COOKIE` and `MEDIUM_ACCESS_TOKEN` + `MEDIUM_USER_ID` need to be set before publishing goes live.