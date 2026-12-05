# Session Confirmation: AI Scout Methods Still Effective (Sep 4, 2026)

## Core Findings
- **GitHub commit mining remains PRIMARY source** for AI prospects (confirmed Sep 4, 2026)
- **HN Show posts work as supplementary source** (confirmed Sep 4, 2026)
- **Reddit/Twitter/YouTube/Quora remain BLOCKED** for individual prospect discovery (confirmed Sep 4, 2026)

## High-Yield Niches Discovered (Sep 4, 2026)
1. **browser-agent niche**: browser-use/browser-use (80K★) yielded 20+ personal emails
2. **MCP ecosystem**: modelcontextprotocol/* repos yielded multiple personal emails
3. **AI agent frameworks**: crewAI, letta, mem0, agno all productive

## Methods Verified Working
### Individual Repo Checking (Quick Validation)
- Fetch commits from 3-5 promising repos via GitHub API
- Extract personal emails, filter corporate/junk domains
- Yield: 2-5 leads per 10 repos checked

### Batch Processing (Depth-Filtered Clone)
- `git clone --depth 100 --filter=blob:none --quiet <repo-url>`
- Extract all unique author emails via `git shortlog --all --email -sn`
- Pre-filter for personal domains (gmail, outlook, icloud, etc.)
- Correlate email local-part with name components to avoid auto-gen addresses
- Yield: 10-30 leads per 10 repos (varies by repo maturity)

### User Profile Email Extraction (Mixed Results)
- Check `bio`, `blog`, `name` fields for email patterns
- Success rate: ~20% (1 in 5 profiles had public email)
- Best when combined with commit fetching as pre-filter

## Specific Repo Results (Sep 4, 2026)
**browser-use/browser-use** (80K★):
- Shaw <shawmakesmagic@gmail.com>
- Reagan Hsu <reaganhsu123@gmail.com>
- Antonius <antoniuxyz@gmail.com>
- Mateo <mateo.dev@gmail.com>

**modelcontextprotocol/servers** (25K★):
- Nandini-Inuguru <nandiniinuguru2006@gmail.com>
- fei <fei76161@gmail.com>

**tomcounsell/ai** (22★):
- Valor Engels <valor@yuda.me>

**IHUI-INF-AI/IHUI-AI** (24★):
- Lizong <lizong@aizhs.top> (personal domain)

**kychee-com/run402** (24★):
- Tal Weiss <major.tal@gmail.com>
- Tal Weiss <tal@kychee.com>

## Email Pre-Filtering Effectiveness
Personal domains that yielded highest signal:
- gmail.com, outlook.com, hotmail.com, yahoo.com, icloud.com, live.com, protonmail.com
- Educational domains (.edu) when correlated with name
- Personal domains (yuda.me, aizhs.top, etc.) when name correlation evident

Domains to avoid:
- Corporate: google.com, microsoft.com, apple.com, amazon.com, meta.com, openai.com, anthropic.com
- Junk: 88.com, qq.com, 163.com, users.noreply.github.com
- Auto-generated: local-part with no name correlation (even on personal domains)

## Name Parsing Notes
Standard parsing worked for most cases:
- Split on whitespace, take first as first_name, rest as last_name
- Handle pipe delimiters: `split('|')[0].strip()`
- Parenthetical middle names: skip content between parentheses
- Comma-delimited titles: treat as invalid (almost always title suffix)

## Insertion Method Used
For small batches (<20 leads): Individual `psql -c` commands were acceptable
- Checked DB for existing emails/names first to avoid duplicates
- Used explicit `INSERT ... ON CONFLICT DO NOTHING` for emails
- Verified inserts via SELECT queries

For production-scale batches: Use batch SQL with `nextval()/currval()` as documented in skill

## Validation
All 10 leads inserted were confirmed:
- New entries in people.people (source='ai-scout')
- Corresponding entries in people.emails
- No duplicates found via pre-insert checks
- All emails personal/correlated with name