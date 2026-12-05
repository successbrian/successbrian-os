# Blog Portfolio Filters (Sep 1 2026)

## 50K/mo UV Floor

For blog portfolios of 100+ blogs, every blog should have a realistic path to 50,000 monthly unique page views minimum. Blogs below this threshold in a large portfolio become maintenance cost without compounding traffic value.

**Exception:** A blog below 50K that is climbing >15% MoM on commercial keywords can be kept as a growth candidate. A blog flat/declining for 6+ months on informational queries should be killed or merged.

## What Belongs in the Portfolio

**KEEP:** Audience-facing blogs with a real traffic path AND revenue connection:
- Core ecosystem blogs (Oliabo, Got Backup, Le-Vel, Neumi, AegeanVedaFlow, etc.)
- AI/workflows cluster (n8n, AnythingLLM, A2A, Hermes, OpenClaw, PostgreSQL, Python)
- Hardware + infrastructure (DealsDesk, server building, AI hardware ecosystem)
- Brian-owned platforms with user audiences (ContactFlowCRM, BannerFlowMgr, SocialFlowMgr, Systeme.io, FlexiFunnels, Hiro.fm, ClientForceIO.ai)
- Personal journey blogs with compounding story value

**KILL:** These do NOT belong in the blog portfolio:
- Agents/internal tools: Mavity, Workerbee 1-4, Lyra, Gamma, etc. — these are Hermes agents, not blogs
- Generic infrastructure docs without audience: PostgreSQL standalone, Python standalone, Webhook/API guides — these become articles inside AI Workflows, not separate sites
- Health/wellness topics without affiliate hooks: generic gut health, mental health, sleep optimization, etc. — unless directly tied to Oliabo/Le-Vel/Neumi products
- Topics Brian has not demonstrated expertise in (e.g., Bundle Scout)
- Generic/unclear topics with no ecosystem connection (e.g., Send Coordinator, Meggsn, GBU Onboarding, Memoryplace)

## Spelling Standard

Use **Le-Vel** (not Le-Val) consistently across all blog clusters, affiliate references, and documentation.

## Decision Workspaces

For new revenue stream evaluation, create a dedicated AnythingLLM workspace under `/home/successbrian/anything-llm/workspaces/<topic>-research/` with:
- `workspace.json` with `decision_status: pending_research`
- `documents/reference/` for research reports
- `README.md` documenting the decision question and sources
- Do NOT scatter research .md files at the home directory level
