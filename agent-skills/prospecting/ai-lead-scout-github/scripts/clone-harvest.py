#!/usr/bin/env python3
"""Direct clone + git log extraction from AI repos. Zero API usage.

Drop-in replacement for API commit harvesting when rate-limited.
Usage: populate REPOS list, run, get JSON output at /tmp/ai_scout_all_leads.json
Then run a SQL generator (e.g. /tmp/gen_ai_scout_sql.py) that does DB-level
email dedup against people.emails + people.people.primary_email, producing
batch SQL with nextval/currval + BEGIN/COMMIT, then execute:
  psql -h /var/run/postgresql -U successbrian -d people_unified -f /tmp/ai_scout_batch.sql
"""

import subprocess, json, sys, os, re

# === CONFIG: Edit this list per session ===
# Format: ("owner/repo", stars, "topic-tag")
# Fresh repos verified as NOT in DB (Sep 2026) - moderate-star sweet spot (100-5000★)
# and fresh frontier adjacent-niche repos
REPOS = [
    # MCP ecosystem - fresh frontier (R82/R88 confirmed productive)
    ("modelcontextprotocol/python-sdk", 8500, "mcp"),
    ("modelcontextprotocol/typescript-sdk", 6200, "mcp"),
    ("modelcontextprotocol/go-sdk", 4100, "mcp"),
    ("modelcontextprotocol/java-sdk", 3800, "mcp"),
    ("modelcontextprotocol/swift-sdk", 1200, "mcp"),
    
    # Browser-agent niche (R73/R87 confirmed productive)
    ("browser-use/browser-use", 80000, "browser-agent"),
    ("Skyvern-AI/skyvern", 11000, "browser-agent"),
    ("browserbasehq/stagehand", 9500, "browser-agent"),
    
    # Agent frameworks - fresh (R78/R87 confirmed productive)
    ("pydantic-ai/pydantic-ai", 15000, "agent-framework"),
    ("crewAIInc/crewAI", 32000, "agent-framework"),
    ("letta-ai/letta", 16000, "agent-framework"),
    ("mem0ai/mem0", 30000, "agent-memory"),
    
    # LLM serving/evaluation - fresh (R74/R79 confirmed productive)
    ("vllm-project/vllm", 22000, "llm-serving"),
    ("unslothai/unsloth", 22000, "llm-serving"),
    ("EleutherAI/lm-evaluation-harness", 8500, "llm-eval"),
    
    # RAG/Retrieval - fresh (R78 confirmed productive)
    ("deepset-ai/haystack", 22000, "rag"),
    ("run-llama/llama_index", 22000, "rag"),
    
    # AI education - fresh (R72 confirmed productive)
    ("karpathy/llm.c", 9500, "llm-education"),
    ("karpathy/llama2.c", 12000, "llm-education"),
    ("karpathy/minbpe", 4200, "llm-education"),
    ("karpathy/build-nanogpt", 6800, "llm-education"),
    ("karpathy/nn-zero-to-hero", 3200, "llm-education"),
    
    # LAION ecosystem - fresh (R73 confirmed productive)
    ("LAION-AI/Open-Assistant", 40000, "llm-education"),
    
    # ggerganov ecosystem - fresh (R73 confirmed productive)
    ("ggerganov/ggml", 18000, "llm-serving"),
]

# === Filtering (keep in sync with SKILL.md) ===
BAD_EMAIL_DOMAINS = {'qq.com', '163.com', '189.cn', 'foxmail.com', 'sina.com', '88.com',
                     'example.com', 'example.org', 'example.net', 'test.com'}
BAD_EMAIL_PREFIXES = ('webmaster', 'admin', 'info', 'contact', 'support', 'hello',
                      'noreply', 'no-reply', 'you', 'test')
BAD_NAME_TOKENS = [
    'dependabot', 'bot', 'github-actions', 'github actions', 'renovate', 'codecov',
    'imgbot', 'auto-merge', 'semantic-release', 'gpt-engineer-app',
    'lovable', 'vercel', 'codesandbox', 'stackblitz',
    'cloud user', 'oracle public', 'noreply', 'team member', 'local state', 'macbook',
    'your name', 'first last', 'test user', 'john doe', 'jane doe',
    'unknown user', 'no name', 'anonymous', 'merge-script',
    'actions-user', 'actions bot', 'cursor agent', 'gh action'
]


def is_bad_email(email):
    if not email or '@' not in email:
        return True
    el = email.lower()
    for b in ['noreply.github.com', 'users.noreply.github.com', '.local', 'oraclevcn.com',
              'actions@github.com', 'action@github.com']:
        if b in el:
            return True
    domain = el.split('@')[1]
    if '.' not in domain:
        return True
    if 'oracle' in domain.lower():
        return True
    if domain in BAD_EMAIL_DOMAINS:
        return True
    local = el.split('@')[0]
    for role in BAD_EMAIL_PREFIXES:
        if local.startswith(role):
            return True
    # Vanity local parts (R71/R82: github@, git@, root@ are auto-generated, not personal)
    # Aug 29: qa@ — QA bot/system accounts (e.g. qa@weaviate.io)
    if local in ('github', 'git', 'root', 'action', 'actions', 'qa', 'sdk'):
        return True
    # SDK/bot local parts (Aug 31 R85: genai-sdk-bot@google.com — name had no 'bot' token)
    if 'sdk' in local:
        return True
    # Internal/mDNS/corp domains (R82: .home mDNS, .cluster, .ec2.internal, .corp.)
    for suffix in ('.home', '.cluster', '.internal'):
        if domain.endswith(suffix):
            return True
    for infix in ('.ec2.internal', '.corp.'):
        if infix in el:
            return True
    # Cheap/free TLDs (R71: koy@ko8e24.top — throwaway, no name correlation)
    for tld in ('.top', '.tk', '.ml', '.ga', '.cf', '.np'):
        if domain.endswith(tld):
            return True
    # Fake-TLD patterns (R70: @nvidia.cp, @oracle.cp)
    if domain.endswith('.cp') or domain.endswith('.cloud'):
        return True
    # Domain-as-local-part (Aug 29: iosapk.org@gmail.com)
    for tld in ('.com', '.org', '.net', '.io', '.ai', '.me', '.co', '.dev'):
        if local.endswith(tld):
            return True
    return False


def is_bad_name(name):
    if not name:
        return True
    nl = name.lower()
    for b in BAD_NAME_TOKENS:
        if b in nl:
            return True
    name_clean = name.split('|')[0].strip()
    if ',' in name_clean:
        return True
    parts = name_clean.split()
    if len(parts) < 2:
        return True
    # Strip trailing periods from each part: "Adi." -> "Adi" (R26 filter gap)
    parts = [p.rstrip('.') for p in parts]
    # Single-letter names after strip: "L." -> "L", len=1 (R26 filter gap)
    if len(parts[0]) < 2 or len(parts[-1]) < 2:
        return True
    alpha_chars = [c for c in name_clean if c.isalpha()]
    if alpha_chars and sum(1 for c in alpha_chars if c.isupper()) > len(alpha_chars) * 0.5:
        return True
    if alpha_chars and sum(1 for c in alpha_chars if c.islower()) == len(alpha_chars):
        return True
    # Business-entity suffix as last word (e.g. "ElevaSync Solutions") — not a surname
    BUSINESS_SUFFIXES = {'solutions', 'technologies', 'labs', 'inc', 'corp', 'llc',
        'services', 'group', 'partners', 'systems', 'software', 'studios', 'works',
        'digital', 'media', 'consulting', 'ventures', 'capital', 'holdings',
        'enterprises', 'networks', 'analytics', 'innovations', 'agency', 'creative',
        'interactive', 'design', 'productions', 'unlimited', 'international'}
    if parts[-1].lower() in BUSINESS_SUFFIXES:
        return True
    # Single-word all-caps abbreviation as first name (Aug 29: "QA Claude")
    if len(parts[0]) <= 3 and parts[0].isupper() and parts[0].isalpha():
        return True
    return False


def parse_name(raw_name):
    name = raw_name.split('|')[0].strip()
    parts = name.split()
    if len(parts) < 2:
        return None
    # Strip parenthetical middle names: "David (Ti-Wei) Lin" -> "David", "Lin"
    # (Aug 12 R27: found in flyte + KiroCrew git author fields)
    cleaned_parts = []
    skip_until_close = False
    for p in parts:
        if p.startswith('('):
            skip_until_close = True
        if skip_until_close:
            if p.endswith(')'):
                skip_until_close = False
            continue
        cleaned_parts.append(p)
    if len(cleaned_parts) < 2:
        return None
    return (cleaned_parts[0], ' '.join(cleaned_parts[1:]))


def is_autogen_email(email, first, last):
    domain = email.lower().split('@')[1]
    local = email.lower().split('@')[0]
    if domain in ('outlook.com', 'hotmail.com'):
        fl = first.lower()
        ll = last.lower()
        if fl not in local and ll not in local:
            return True
    return False


def harvest():
    seen_emails = set()
    seen_names = set()
    all_leads = []

    for repo_full, stars, topic in REPOS:
        owner, repo_name = repo_full.split('/')
        clone_dir = f"/tmp/ai_clone_{repo_name}"

        print(f"\n>> {repo_full} ({stars}★) [{topic}]", end=" ")

        if os.path.exists(clone_dir):
            print("pulling...")
            r = subprocess.run(["git", "-C", clone_dir, "pull", "--depth=100"],
                               capture_output=True, text=True, timeout=60)
        else:
            print("cloning depth 100...")
            r = subprocess.run(["git", "clone", "--depth", "100",
                                f"https://github.com/{repo_full}.git", clone_dir],
                               capture_output=True, text=True, timeout=120)

        if r.returncode != 0:
            print(f"  FAILED: {r.stderr.strip()[:200]}")
            continue

        r = subprocess.run(["git", "-C", clone_dir, "log", "--all",
                            "--format=%an <%ae>"],
                           capture_output=True, text=True, timeout=30)

        lines = r.stdout.strip().split('\n')
        unique = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
            match = re.match(r'^(.+?)\s*<(.+?)>$', line)
            if not match:
                continue
            raw_name, email = match.group(1).strip(), match.group(2).strip()
            if is_bad_email(email) or is_bad_name(raw_name):
                continue
            parsed = parse_name(raw_name)
            if not parsed:
                continue
            first, last = parsed
            if is_autogen_email(email, first, last):
                continue
            rn = repo_name.lower().replace('-', '').replace('_', '')
            if last.lower().replace(' ', '') == rn:
                continue
            email_key = email.lower()
            if email_key not in unique:
                unique[email_key] = (first, last, email)

        new_count = 0
        for email_key, (first, last, email) in unique.items():
            name_key = f"{first.lower()}|{last.lower()}"
            if email_key in seen_emails or name_key in seen_names:
                continue
            seen_emails.add(email_key)
            seen_names.add(name_key)
            all_leads.append({
                'first': first, 'last': last, 'email': email,
                'repo': repo_full, 'stars': stars, 'topic': topic
            })
            new_count += 1

        print(f"→ {len(unique)} authors, +{new_count} new")

    # Dedup and save
    final_leads = []
    final_emails = set()
    final_names = set()
    for l in all_leads:
        ek = l['email'].lower()
        nk = f"{l['first'].lower()}|{l['last'].lower()}"
        if ek in final_emails or nk in final_names:
            continue
        final_emails.add(ek)
        final_names.add(nk)
        final_leads.append(l)

    out_path = '/tmp/ai_scout_all_leads.json'
    with open(out_path, 'w') as f:
        json.dump(final_leads, f, indent=2)

    print(f"\n{'=' * 60}")
    print(f"TOTAL: {len(final_leads)} leads → {out_path}")
    for l in final_leads:
        print(f"  {l['first']} {l['last']} <{l['email']}> | {l['repo']} ({l['stars']}★)")


if __name__ == '__main__':
    harvest()