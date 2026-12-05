-- AnythingLLM Workspace Creation Template
-- Replace: SkinName, skinname, 'Skin description...' with actual values
-- Run against: anything-llm server storage database

INSERT INTO workspaces (
    name,
    slug,
    vectorTag,
    openAiTemp,
    openAiHistory,
    openAiPrompt,
    chatModel,
    topN,
    chatMode,
    chatProvider,
    agentModel,
    agentProvider,
    queryRefusalResponse,
    vectorSearchMode
) VALUES (
    'SkinName',
    'skinname',
    'skinname',
    0.7,
    20,
    'Skin description...',
    'gpt-4o',
    4,
    'chat',
    'openai',
    'gpt-4o',
    'openai',
    'I cannot answer that question based on the provided context.',
    'default'
);

-- Verify creation
-- SELECT id, name, slug, createdAt FROM workspaces WHERE slug='skinname';

-- Example for TrafficStreemz (already deployed):
/*
INSERT INTO workspaces (
    name, slug, vectorTag, openAiTemp, openAiHistory, openAiPrompt,
    chatModel, topN, chatMode, chatProvider, agentModel, agentProvider,
    queryRefusalResponse, vectorSearchMode
) VALUES (
    'TrafficStreemz', 'trafficstreemz', 'trafficstreemz', 0.7, 20,
    'TrafficStreemz skin — $30/mo paid membership. Includes: GottaHaveTraffic funnel, 4 income streams (GotBackup, Oliabo, GottaHaveTraffic, Le-Vel), 2x weekly Zoom, crypto/forex investing webinars. Focus: traffic acquisition, funnel conversion, relationship building, active recruiting.',
    'gpt-4o', 4, 'chat', 'openai', 'gpt-4o', 'openai',
    'I cannot answer that question based on the provided context.', 'default'
);
*/

-- Seed documents for new workspace:
-- 1. Overview document (product, pricing, features)
-- 2. Status document (current build status, blockers)
-- 3. Competitive intelligence (from competitor research)
-- 4. Funnel specs (pages, sequences, webinar calendar)
-- 5. Integration specs (Stripe, GottaHaveTraffic, ContactFlowCRM)