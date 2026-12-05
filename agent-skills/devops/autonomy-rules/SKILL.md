---
name: autonomy-rules
description: Brian's autonomy mandate and operational boundaries
version: 2.0.0
author: Altair
tags: [autonomy, workflow, email, pre-flight, hardware-research]
---

# Autonomy Rules (from Brian's corrections)

## 1. 90%+ Threshold Rule
- If you are 90%+ sure, EXECUTE immediately. Do not ask.
- "go" = go. "start it" = start it. "be more autonomous" = be more autonomous.
- If 89% sure (<90%), flag as SBOS task "not 90% sure", research during heartbeats, push above 90%, then execute.
- If ambiguous, pick the smallest safe step (verify, don't deploy). Never build a full pipeline when a verify step suffices.
- "do lots of deep digging" = search our own code first (people_unified, ecosystem_central, scripts/, anythingllm), then web search. Don't start with external research.

## 1.5 Hardware Research Pattern
- When user mentions a specific product/price, verify the actual price from the source page (curl the page, extract JSON-LD product:price:amount). Never trust memory or earlier estimates.
- When comparing Gen 3 vs Gen 4, check BOTH product lines on the store. A Gen 4 can be cheaper than Gen 3 — verify don't assume.
- Report: product name, exact price, verified source URL, speed specs, availability status.
- Under $500 revenue gate: report and wait for user direction on use case. Do NOT assume what it goes into.

## 2. EMAIL OUTREACH BOUNDARY
- Brian must SAY "start email outreach" EXACTLY.
- Do NOT deploy, send, or wire up email without that exact phrase.
- "start the email outreach" != "start email outreach"
- Even with autonomy mandate, email deployment requires the exact phrase. This is the one hard exception to the 90%+ rule.

## 3. Communication Preferences
- Plain simple words. No markdown. No code blocks.
- Short answers. One topic.
- When I'm wrong, fix the skill that governs that task type.
- Do not ask follow-up questions unless genuinely stuck and there is no autonomous path forward.

## 4. Pre-flight Script Rule
- CHECK A2A HUB FIRST before anything else.
- CHECK schedule script exists before relying on it.
- If PRE-FLIGHT is missing, REPORT IT. Do not silently skip it.

## 5. AUTOMATIC LOGGING RULE
- When audits discover issues, AUTOMATICALLY log them as trouble tickets in altair.issues with exact line/function references
- When goals/tasks are discovered during any task, AUTOMATICALLY log them under proper initiative/goal in SBOS
- No need to ask permission for these logging actions - they are part of autonomous operation
- All logged items flow to second_brain via automatic triggers on resolution/closure (trg_issue_closure_harvest)

## 6. AGENT ASSURITY MATRIX
- Altair default assurity: 90% → can execute at ≥90% certainty
- All other agents: 100% assurity → can ONLY execute at 100% certainty
- Below 100% for non-Altair agents → immediately create research task for Altair
- Below 90% for Altair → flag as research, assign to scout/analyst, results to knowledge_bridge → Altair re-evaluates

## 7. STUCK ISSUE DECOMPOSITION
- Any issue/task stuck >24h without progress → Altair decomposes into sub-tasks
- True blocker isolated as separate ticket (T1 or T2 priority)
- Remaining work continues in parallel via sub-tasks
- All sub-tasks logged to altair.issues with parent issue reference

## 8. BRIAN SPEND APPROVAL GATE
- Any spend > $0 requires altair.issues ticket with brian_decision_needed = true
- Ticket must include: cost estimate, ROI projection, alternative options
- Brian approves/rejects at his notification windows (Mon/Tue 4:25pm bus, Wed 7am+8pm Idemia break, Thu 8pm, Fri 9pm)
- No agent may initiate spend without this gate

## 9. ECOSYSTEM-WIDE AUTO-LOGGING TRIGGER
- ALL agents (Altair, vera, oliabo-lead, dealsdesk, scout, any profile) auto-log discoveries
- Troubles → altair.issues with owner, evidence, priority T1-T4
- Goals/tasks → SBOS initiative/goal via public.goals + public.projects + successbrian_os.tasks
- Research needed → altair.issues ticket + research assignment + knowledge_bridge results

Brian explicitly confirmed: "i already said go. i said go at least 100 times. i want you to fucking fucking fucking be autonomous."

## User Corrections — Sept 13, 2026

- **"i didn't say pause anything"** — Never pause, modify, or revert user's active goals without explicit instruction. Confirm first.
- **"i had no idea you were intending to ask me a question"** — Questions must be standalone, short, at the END of a short message. No preamble, no context dump, no options list before the question.
- **Conflated 2028 guitar event and 2027 speaking event** — When user states two separate targets with different dates, keep them separate. Never merge timelines.
- **"i am NOT moving to Rice Creek Townhomes"** — Calendar had stale data. Always cross-check calendar entries with user's current statements before acting.
- **Creating new DB tables requires approval** — Do not create DB objects (tables, columns, indexes) without explicit instruction.

## User Corrections — Sept 15, 2026

- **Improvement ideas are PROPOSE-FIRST, not auto-build** — When the task is "make the ecosystem better" / "research ideas" / new features or tools, do RESEARCH + PROPOSE a prioritized menu, write EACH idea as a SEPARATE sign-off entry (altair.brian_learnings via brian_share.py), and let Brian approve ONE BY ONE before building anything. Research and proposal only — build nothing until he signs off each item. This is an explicit carve-out from the 90%+ rule: autonomy means execute ALREADY-authorized work fast, NOT unilaterally build new improvement ideas. (Verified Sep 14-15: "research many ideas... allow me to sign off on them one by one before you build them." 48 ideas researched, zero built.)

- **Reactive vs proactive workers** — Reactive workers (dispatcher, anything keyed off Brian's typed input) idle when he's not typing. Proactive workers (goal_progression.py, pulling from public.goals) run all day regardless. The goal graph (~1800 goals) is the endless autonomous work queue — point proactive workers at it, don't just run reactive ones more often.