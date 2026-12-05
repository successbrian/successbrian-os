# Authenticated-Gated Platform Investigation — Session Reference

**Date**: 2026-09-19
**Target**: OnDemand AI agent platform (app.on-demand.io, by AIREV)
**Outcome**: Full feature/architecture map without authentication

## Key Findings

- **OG tags** in HTML head revealed: PaaS, RAG AI technology, "seamlessly integrate AI into existing systems"
- **JS bundle** (`/assets/index-XXXX.js`, 4.5MB) revealed: feature descriptions, API endpoints, component names
- **CSS file** (`/assets/index-XXXX.css`, 686KB) revealed: page routes, UI component class names
- **Key JS component names**: `useVoiceAgent`, `SkillDetailsModal`, `WorkflowAuthCallback`, `ConnectorsCallback`, `PluginIdentityDescriptionConversationSections`
- **Key JS strings**: "Deploy large language models (LLMs), connect APIs, launch tools, and create serverless endpoints to power your agents"
- **CSS routes**: agents, ai-settings, api-keys-management, billing, byoi-management, chat, playground, pricing, voice-agents, web-chatbot-creator, etc.
- **API patterns**: `/config/v1/client/mcpdeployment/`, `/chat/v1/client/sessions/`, `/plugin/v1/client/plugin/`, `/billing/v1/client/invoice`
- **BYOM reference**: Hugging Face model import, OpenDevin integration
- **Payment**: Stripe with credit-based usage, $50 deposit for account recovery

## Technique Summary

1. curl raw HTML → grep meta tags (OG tags work even behind auth)
2. Find JS bundles in HTML → extract strings, API paths, component names
3. Fetch CSS → grep for route-like class names
4. browser_vision on accessible pages → visual layout, brand, tagline
