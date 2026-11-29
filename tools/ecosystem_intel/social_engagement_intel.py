#!/usr/bin/env python3
"""
social_engagement_intel — SuccessBrian OS core Social Intelligence &
Engagement System.

Brian's ruling (2026-10-31): a social-media-wide intelligence
engagement system should exist in SuccessBrian OS core.

This module is the umbrella system. It is NOT a CampaignsDesk module.
CampaignsDesk is one consumer of the intelligence; Career, Crew2, the
Board/Altair, and the blog network can consume the same core record
without duplicating or moving it.

Architecture:
  - This module owns the cross-platform registry, shared object model,
    workflow, rules, platform coverage, and consumer routing.
  - Each platform gets its own intelligence module in this directory
    when its identity and evidence are verified.
  - linkedin_intel.py is the first completed platform module.
  - A platform being listed here does NOT mean its platform-specific
    intelligence has been built. The status field says exactly how far
    it has gotten, and UNKNOWN stays UNKNOWN.

Shared platform-module contract:
  identity/status -> targets -> topic lanes -> rules -> rotation ->
  parked drafts -> Brian's decision/action -> outcomes -> refresh.

No registration in this system authorizes posting, commenting, liking,
following, messaging, or publishing. Agents prepare and park work;
Brian decides and acts unless he gives a separate explicit go for an
exact action.

Engagement tracking (added 2026-10-31, Brian's follow-up question):
every real engagement is an event in
successbrian_os.social_engagement_events — draft, parked, approved,
posted, passed — with its outcome and metrics recorded against the
platform, target, and topic. --analyze turns those events into a
worded review (what drew replies, what did not, what to adjust) in
successbrian_os.social_engagement_analyses. That loop is how Brian
gets better at this over time: the system remembers every attempt
and its result, so judgment compounds instead of resetting.

Second brain: the verified system record and Brian's core-ownership
ruling are written to altair.second_brain / altair.brian_decisions
by --seed-second-brain, with provenance. The Intel Bridge captures
(#681-#684, #687) are the intake trail; the second-brain entries are
the verified layer above them.

CLI:
    python3 social_engagement_intel.py --selftest
    python3 social_engagement_intel.py --seed
    python3 social_engagement_intel.py --list
    python3 social_engagement_intel.py --coverage
    python3 social_engagement_intel.py --platform linkedin
    python3 social_engagement_intel.py --init-tracking
    python3 social_engagement_intel.py --log-event --platform P ...
    python3 social_engagement_intel.py --outcome --event-id N ...
    python3 social_engagement_intel.py --analyze [--platform P]
    python3 social_engagement_intel.py --tracking
    python3 social_engagement_intel.py --seed-second-brain
"""

import linkedin_intel

CATEGORY = "social-intel"
CHECKED = "2026-10-31"
SYSTEM_KEY = "sys:social-intelligence-engagement"

SYSTEM = {
    "name": "Social Intelligence & Engagement System",
    "owner": "SuccessBrian OS core",
    "home": "successbrian-os/tools/ecosystem_intel/"
            "social_engagement_intel.py",
    "database": "ecosystem_central.ecosystem_intel, category "
                "social-intel, tenant-isolated",
    "purpose": "Give every SuccessBrian OS agent one shared, "
               "evidence-carrying record of social platforms, "
               "accounts, targets, topics, engagement rules, "
               "drafts, outcomes, and refresh needs — so no desk "
               "or agent has to re-derive social intelligence or "
               "invent the missing parts.",
    "not_owner": "CampaignsDesk does not own this system. It "
                 "consumes core intelligence for campaigns and "
                 "channels.",
}

PLATFORMS = [
    {
        "id": "linkedin",
        "name": "LinkedIn",
        "status": "active_intel",
        "role": "External professional engagement and visibility; "
                "the first completed platform intelligence module.",
        "identity": "Brian Lathe on LinkedIn",
        "identity_status": "Profile exists and Brian's engagement "
                           "is verified from his screenshots; exact "
                           "profile URL/slug is UNKNOWN and must "
                           "not be invented.",
        "audience_snapshot": None,
        "module": "linkedin_intel.py",
        "module_state": "Built and seeded 2026-10-31: 11 target "
                        "cards, 7 topic lanes, rotation, rules, "
                        "howtos, and gotchas in category "
                        "linkedin-intel.",
        "consumers": ["CampaignsDesk", "Career", "Crew2",
                      "Board/Altair"],
        "next_build": "Refresh target/topic evidence on the "
                      "LinkedIn module's own cycle; add the exact "
                      "profile URL only when Brian supplies or "
                      "confirms it.",
        "source": "Brian orders and verified build, 2026-10-31; "
                  "CampaignsDesk publication ref=linkedin id=665.",
    },
    {
        "id": "facebook",
        "name": "Facebook",
        "status": "channel_known_intel_pending",
        "role": "Owned presence, blog promotion, and friend/"
                "community relationship context.",
        "identity": "@successbrian — Brian's main Facebook "
                    "business profile, as Brian states it",
        "identity_status": "Handle stated by Brian 2026-10-29; "
                           "exact URL for that business profile "
                           "is UNKNOWN. Separate personal-profile "
                           "and AI Profits page records also exist "
                           "and must not be conflated with it.",
        "audience_snapshot": "600+ Facebook friends in the mapping "
                             "record (Oct 2026). That is reach/"
                             "relationship context, not a captured "
                             "owned audience.",
        "module": None,
        "module_state": "No facebook_intel.py platform module yet.",
        "consumers": ["CampaignsDesk", "People/contacts systems",
                      "Blog network"],
        "next_build": "Build facebook_intel.py from verified "
                      "account-surface records and Brian's own "
                      "engagement/mapping evidence, keeping each "
                      "Facebook surface separate.",
        "source": "Brian rulings 2026-10-29; CampaignsDesk "
                  "publications ids 5 and 6; ecosystem audience "
                  "record Oct 2026.",
    },
    {
        "id": "instagram",
        "name": "Instagram",
        "status": "channel_known_intel_pending",
        "role": "Owned visual presence and blog promotion/nurture.",
        "identity": "@successbrian",
        "identity_status": "Brian confirmed exactly one Instagram "
                           "account, @successbrian, on "
                           "2026-10-29.",
        "audience_snapshot": "About 2,642 followers / 413 posts "
                             "in the 2026-10-25 record; volatile — "
                             "recheck before use.",
        "module": None,
        "module_state": "No instagram_intel.py platform module yet.",
        "consumers": ["CampaignsDesk", "Blog network"],
        "next_build": "Build instagram_intel.py from a fresh, "
                      "verified account/content/engagement check. "
                      "There are no per-blog Instagram accounts.",
        "source": "Brian ruling 2026-10-29; CampaignsDesk "
                  "publication id 7; audience record 2026-10-25.",
    },
    {
        "id": "threads",
        "name": "Threads",
        "status": "channel_known_intel_pending",
        "role": "Owned conversational presence and blog promotion/"
                "nurture.",
        "identity": "@successbrian",
        "identity_status": "Brian confirmed exactly one Threads "
                           "account, @successbrian, on "
                           "2026-10-29.",
        "audience_snapshot": "About 508 followers in the "
                             "2026-10-25 record; volatile — "
                             "recheck before use.",
        "module": None,
        "module_state": "No threads_intel.py platform module yet.",
        "consumers": ["CampaignsDesk", "Blog network"],
        "next_build": "Build threads_intel.py from a fresh, "
                      "verified account/content/engagement check. "
                      "There are no per-blog Threads accounts.",
        "source": "Brian ruling 2026-10-29; CampaignsDesk "
                  "publication id 8; audience record 2026-10-25.",
    },
    {
        "id": "x",
        "name": "X",
        "status": "identity_reported_intel_pending",
        "role": "Possible owned social presence; role in the "
                "engagement system is not yet ruled beyond the "
                "reported account identity.",
        "identity": "@successbrian",
        "identity_status": "Reported by public mirrors found "
                           "2026-10-30; not Brian-confirmed in the "
                           "standing record and no CampaignsDesk "
                           "publication row was found on "
                           "2026-10-31.",
        "audience_snapshot": "Public mirrors reported 8K followers "
                             "/ 5K following; stale and UNVERIFIED "
                             "— do not use as current fact.",
        "module": None,
        "module_state": "No x_intel.py platform module yet.",
        "consumers": ["CampaignsDesk"],
        "next_build": "Verify the account from an authoritative "
                      "current check before building x_intel.py "
                      "or assigning it an engagement role.",
        "source": "Social follow-widget research, 2026-10-30; "
                  "CampaignsDesk publications check, 2026-10-31.",
    },
    {
        "id": "youtube",
        "name": "YouTube",
        "status": "identity_unknown",
        "role": "Video channel exists; its place in the engagement "
                "system cannot be built until the channel identity "
                "is known.",
        "identity": None,
        "identity_status": "Brian has a YouTube channel, but its "
                           "name/handle is NOT on record.",
        "audience_snapshot": None,
        "module": None,
        "module_state": "No youtube_intel.py platform module yet.",
        "consumers": ["CampaignsDesk", "Blog network"],
        "next_build": "Brian names or confirms the channel handle; "
                      "then register the exact channel and build "
                      "youtube_intel.py from verified evidence.",
        "source": "CampaignsDesk publication id 12 (planned): "
                  "channel exists; handle not on record.",
    },
    {
        "id": "tiktok",
        "name": "TikTok",
        "status": "identity_unknown",
        "role": "Possible short-video surface; no engagement role "
                "is established yet.",
        "identity": None,
        "identity_status": "No TikTok handle is confirmed on "
                           "record. A follow-widget placeholder "
                           "using the @successbrian pattern is NOT "
                           "confirmation.",
        "audience_snapshot": None,
        "module": None,
        "module_state": "No tiktok_intel.py platform module yet.",
        "consumers": ["CampaignsDesk"],
        "next_build": "Confirm whether Brian has or claims a "
                      "TikTok account and its exact handle before "
                      "building any TikTok intelligence.",
        "source": "Social follow-widget research, 2026-10-30: "
                  "TikTok handle not confirmed.",
    },
]

SHARED_OBJECTS = [
    ("platform", "A social network with its own identity, rules, "
                 "audience mechanics, evidence, and platform "
                 "module. Required: id, status, role, identity "
                 "state, module state, next build."),
    ("account_surface", "One exact profile, page, channel, or "
                        "publication surface. Profiles and pages "
                        "are separate surfaces even when they share "
                        "a name or owner."),
    ("target", "A person, page, company, community, or creator "
               "whose public activity may be worth informed "
               "engagement. A target is not automatically a lead "
               "or contact."),
    ("topic_lane", "A recurring subject with evidence for why it "
                   "matters on that platform and Brian's honest "
                   "angle. Evidence does not transfer between "
                   "platforms without a platform-specific check."),
    ("engagement_opportunity", "A specific post, thread, question, "
                               "event, or conversation that fits a "
                               "target/topic record, with source "
                               "and check date."),
    ("draft", "Prepared words in Brian's voice, parked for his "
              "decision. A draft is not an action and carries no "
              "permission to post."),
    ("approval", "Brian's explicit decision for an exact outward "
                 "action. Approval of a system, plan, or direction "
                 "is not approval of a post, comment, follow, "
                 "message, or publication."),
    ("outcome", "What actually happened after Brian acted: reply, "
                "view, relationship movement, no response, or "
                "another verified result. Outcomes update the "
                "target and topic records."),
    ("refresh_cycle", "The dated recheck that retires stale "
                      "audience counts, thread states, identities, "
                      "and topic evidence while preserving durable "
                      "rules and identity facts."),
]

WORKFLOW = [
    "observe: collect platform evidence with source and check date",
    "classify: platform -> account surface -> target -> topic lane",
    "judge fit in words: why this is worth Brian's attention, or why "
    "it is not",
    "draft: prepare in Brian's voice and park it with full context",
    "decide: Brian approves the exact action, edits it, or passes",
    "act: Brian acts, or an agent acts only under separate explicit "
    "authorization for that exact action",
    "record: store the outcome against the target, topic, and "
    "platform",
    "refresh: recheck volatile facts, update the platform module, "
    "reseed, and route changed extracts to consumers",
]

RULES = [
    "owner: SuccessBrian OS core owns the system; CampaignsDesk and "
    "other desks consume it",
    "one platform, one module: platform evidence and mechanics stay "
    "in that platform's module; the umbrella holds only shared "
    "structure and coverage",
    "UNKNOWN stays UNKNOWN: no invented handles, URLs, audience "
    "counts, reply behaviour, or platform roles",
    "a target is not a lead: public figures and engagers do not "
    "enter people.people or a CRM merely because they were mapped",
    "reach is not an owned audience: followers and friends are "
    "context; captured/nurtured audience is a separate record",
    "agents draft and park; Brian decides; system registration "
    "authorizes no outward action",
    "volatile facts carry source, check date, and shelf-life; "
    "recheck before acting on them",
    "a platform module is complete only when its registry, seed, "
    "selftest, retrieval path, and PM/QA check all exist",
]

CONSUMERS = [
    ("campaignsdesk", "Uses core social intelligence to plan "
                      "channels and campaigns, prepare content/"
                      "engagement work, and track campaign-facing "
                      "publications. Consumer, never owner."),
    ("career", "Uses professional-visibility intelligence such as "
               "the LinkedIn module for Brian's career record."),
    ("crew2", "Uses bounded public vendor/employer-context "
              "extracts, such as Aptean on LinkedIn, without "
              "Crew2-proprietary information."),
    ("board_altair", "Uses cross-platform coverage and outcomes to "
                     "keep social work tied to Brian's goals and "
                     "the ONE current priority instead of platform "
                     "scatter."),
    ("blog_network", "Uses Brian-ruled promotion/nurture surfaces: "
                     "Facebook, Instagram, and Threads "
                     "@successbrian, plus Substack as an adjacent "
                     "owned publishing channel. Medium is excluded "
                     "from blog promotion."),
]

ADJACENT_CHANNELS = [
    ("substack", "Owned publishing/nurture channel at "
                 "https://successbrianhub.substack.com. Adjacent "
                 "to this social system, not counted as a social "
                 "platform module unless Brian rules otherwise."),
]

EXCLUDED = [
    ("medium", "Excluded from the blog promotion set by Brian's "
               "2026-10-29 ruling, even though a Medium workspace "
               "exists."),
]

HOMES = ("Core code: successbrian-os/tools/ecosystem_intel/"
         "social_engagement_intel.py (umbrella) + "
         "linkedin_intel.py (first platform module). State: "
         "ecosystem_central.ecosystem_intel categories social-intel "
         "and linkedin-intel. Engagement tracking: "
         "successbrian_os.social_engagement_events + "
         "successbrian_os.social_engagement_analyses. Second brain: "
         "altair.second_brain topics 'Social Intelligence & "
         "Engagement System' + 'LinkedIn AI engagement' and "
         "altair.brian_decisions dec-20261031-social (written by "
         "--seed-second-brain from Brian's ruling + the verified "
         "build). Atlas: sys:social-intelligence-engagement (part "
         "of sys:successbrian-os); LinkedIn project "
         "proj:linkedin-ai-engagement is part of the umbrella "
         "system. PM/QA: social-intelligence-engagement-20261031 + "
         "linkedin-ai-engagement-20261031. Knowledge copy: "
         "successbrian-os AnythingLLM workspace, "
         "social-intelligence-engagement-system.md. CampaignsDesk "
         "remains a consumer: LinkedIn publication id 665 and its "
         "workspace copy do not move ownership to the desk.")

TRACKING_DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.social_engagement_events (
    id BIGSERIAL PRIMARY KEY,
    tenant_id TEXT NOT NULL DEFAULT 'brian',
    platform TEXT NOT NULL,
    account_surface TEXT,
    target_key TEXT,
    topic_key TEXT,
    opportunity_ref TEXT,
    opportunity_summary TEXT,
    draft_text TEXT,
    status TEXT NOT NULL DEFAULT 'drafted'
        CHECK (status IN ('drafted', 'parked', 'approved',
                          'posted', 'published', 'passed')),
    acted_at TIMESTAMPTZ,
    views INTEGER,
    likes INTEGER,
    comments_count INTEGER,
    replies_count INTEGER,
    reply_summary TEXT,
    outcome_kind TEXT NOT NULL DEFAULT 'unknown'
        CHECK (outcome_kind IN ('unknown', 'no_response', 'reply',
                                'conversation',
                                'relationship_movement', 'lead',
                                'opportunity', 'negative')),
    outcome_notes TEXT,
    source TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_see_tenant_platform
    ON successbrian_os.social_engagement_events
    (tenant_id, platform, status);
CREATE INDEX IF NOT EXISTS idx_see_target
    ON successbrian_os.social_engagement_events
    (tenant_id, target_key);
CREATE TABLE IF NOT EXISTS successbrian_os.social_engagement_analyses (
    id BIGSERIAL PRIMARY KEY,
    tenant_id TEXT NOT NULL DEFAULT 'brian',
    platform TEXT,
    period_start TIMESTAMPTZ,
    period_end TIMESTAMPTZ,
    event_count INTEGER NOT NULL DEFAULT 0,
    posted_count INTEGER NOT NULL DEFAULT 0,
    summary TEXT NOT NULL,
    patterns TEXT,
    adjustments TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

SECOND_BRAIN_ENTRIES = [
    {
        "topic": "Social Intelligence & Engagement System — core "
                 "ownership, homes, coverage",
        "category": "social-intel",
        "content": "Brian ruled 2026-10-31 that a social-media-wide "
                   "intelligence engagement system exists in "
                   "SuccessBrian OS CORE. It does not belong to "
                   "CampaignsDesk; the desk consumes it. Umbrella "
                   "code: tools/ecosystem_intel/"
                   "social_engagement_intel.py (selftest 26/26 at "
                   "build; category social-intel in "
                   "ecosystem_intel). Platform modules live beside "
                   "it; LinkedIn (linkedin_intel.py) is the first "
                   "completed one. Coverage 2026-10-31: LinkedIn "
                   "active; Facebook/Instagram/Threads channels "
                   "known (@successbrian), platform intel pending; "
                   "X identity reported only (unverified); YouTube "
                   "and TikTok identities UNKNOWN. Engagement "
                   "tracking: successbrian_os."
                   "social_engagement_events + "
                   "social_engagement_analyses. Atlas: "
                   "sys:social-intelligence-engagement. PM: "
                   "social-intelligence-engagement-20261031. "
                   "AnythingLLM: system doc in the successbrian-os "
                   "workspace; LinkedIn pack in career, Aptean "
                   "extract in crew2, copy in campaignsdesk. "
                   "Registration authorizes no outward social "
                   "action; agents draft and park, Brian decides.",
        "confidence": "high",
        "source": "Brian ruling 2026-10-31 + verified core build "
                  "(selftests, seeded DB, QA checks 362-364 PASS; "
                  "Intel Bridge capture #687)",
        "tags": ["social-intel", "sbos-core", "engagement",
                 "campaignsdesk-consumer"],
    },
    {
        "topic": "LinkedIn AI engagement — where the intelligence "
                 "lives and the standing rules",
        "category": "social-intel",
        "content": "Brian's LinkedIn AI engagement intelligence is "
                   "canonical in tools/ecosystem_intel/"
                   "linkedin_intel.py and ecosystem_intel category "
                   "linkedin-intel (fetch: intel.py --tenant brian "
                   "--find <term>, or get_digest category "
                   "linkedin-intel). Tier 1: Jason Balma (Aptean AI "
                   "Solutions Architect) and the Aptean page, which "
                   "replied to Brian by name on 2026-10-28. Tier 2: "
                   "Pascal Bornet (weekly Agentic Intelligence "
                   "question), Cassie Kozyrkov, Ethan Mollick. "
                   "Rules: slow-and-steady drip, practitioner-"
                   "question voice, no pitch, Aptean is an ALLY "
                   "always, no Crew2-proprietary detail, agents "
                   "draft and Brian posts. Brian's first tracked "
                   "engagement (the Aptean comment) is event #1 in "
                   "successbrian_os.social_engagement_events. His "
                   "LinkedIn headline still shows Cargill — stale, "
                   "flagged, his call.",
        "confidence": "high",
        "source": "linkedin_intel.py registry + Brian screenshots "
                  "2026-10-30 + verified seed 2026-10-31 (Intel "
                  "Bridge captures #681-#684)",
        "tags": ["social-intel", "linkedin", "aptean", "engagement"],
    },
]

SECOND_BRAIN_DECISION = {
    "decision_id": "dec-20261031-social",
    "question": "Where should the social-media-wide intelligence "
                "engagement system live, and who owns it?",
    "context": "The LinkedIn AI influencer intelligence had been "
               "built into the intel collection system and "
               "integrated into CampaignsDesk. Brian asked whether "
               "it was part of CampaignsDesk, then ruled on the "
               "architecture.",
    "answer": "It lives in SuccessBrian OS core (tools/"
              "ecosystem_intel/social_engagement_intel.py + "
              "platform modules, ecosystem_intel category "
              "social-intel). CampaignsDesk consumes the system "
              "for channels and campaigns; it does not own it. "
              "Career, Crew2, Board/Altair, and the blog network "
              "consume the same core record.",
}


def platform_by_id(platform_id):
    for platform in PLATFORMS:
        if platform["id"] == platform_id:
            return platform
    raise KeyError(platform_id)


def coverage():
    counts = {}
    for platform in PLATFORMS:
        counts[platform["status"]] = counts.get(platform["status"],
                                                0) + 1
    return counts


def seed_records():
    """(facts, howtos, gotchas) in ecosystem_intel seed shape."""
    coverage_text = "; ".join(
        f"{status}: {count}" for status, count in
        sorted(coverage().items()))
    facts = [
        ("social.system",
         f"{SYSTEM['name']} [{SYSTEM_KEY}] OWNER: "
         f"{SYSTEM['owner']}. HOME: {SYSTEM['home']} DATABASE: "
         f"{SYSTEM['database']} PURPOSE: {SYSTEM['purpose']} "
         f"{SYSTEM['not_owner']}",
         CATEGORY, "Brian ruling, 2026-10-31", "verified"),
        ("social.architecture",
         "Umbrella module owns platform coverage, the shared "
         "object model, workflow, rules, and consumer routing. "
         "Each platform module owns its identities, targets, "
         "topics, rotation, drafts, outcomes, and refresh cycle. "
         "LinkedIn is the first completed platform module; other "
         "listed platforms remain at their explicitly recorded "
         "status until their own module is built.",
         CATEGORY, "System design from Brian's core ruling, "
                   "2026-10-31", "verified"),
        ("social.workflow", " -> ".join(WORKFLOW), CATEGORY,
         "SuccessBrian OS core social engagement workflow, "
         "2026-10-31", "verified"),
        ("social.rules", " | ".join(RULES), CATEGORY,
         "Brian rulings through 2026-10-31 (core ownership, "
         "approval scope, UNKNOWN, audience, social promotion)",
         "verified"),
        ("social.coverage",
         f"Platform coverage checked {CHECKED}: {coverage_text}. "
         f"Total registered platforms: {len(PLATFORMS)}. Only "
         "platforms marked active_intel have a completed platform "
         "intelligence module.",
         CATEGORY, "social_engagement_intel.py PLATFORMS registry, "
                   "2026-10-31", "verified"),
        ("social.tracking",
         "Engagement tracking lives in successbrian_os."
         "social_engagement_events (one row per real engagement: "
         "platform, surface, target, topic, draft, status, "
         "metrics, outcome) and successbrian_os."
         "social_engagement_analyses (dated worded reviews built "
         "from the events). Only posted/published events count as "
         "engagement; drafts and parked items are preparation. "
         "Run: social_engagement_intel.py --tracking / --analyze. "
         "First tracked event: Brian's 2026-10-28 LinkedIn comment "
         "to Aptean (76 views, 2 likes; Aptean replied by name — "
         "outcome: reply).",
         CATEGORY, "Tracking layer build, 2026-10-31", "verified"),
        ("social.homes", HOMES, CATEGORY,
         "Core build and integration pass, 2026-10-31", "verified"),
    ]
    for platform in PLATFORMS:
        audience = platform["audience_snapshot"] or "UNKNOWN"
        module = platform["module"] or "NONE YET"
        value = (
            f"{platform['name']} [status: {platform['status']}] "
            f"ROLE: {platform['role']} IDENTITY: "
            f"{platform['identity'] or 'UNKNOWN'}. IDENTITY "
            f"STATUS: {platform['identity_status']} AUDIENCE: "
            f"{audience}. MODULE: {module} — "
            f"{platform['module_state']} CONSUMERS: "
            f"{', '.join(platform['consumers'])}. NEXT BUILD: "
            f"{platform['next_build']}")
        facts.append((f"social.platform.{platform['id']}", value,
                      CATEGORY, platform["source"], "verified"))
    for object_id, definition in SHARED_OBJECTS:
        facts.append((f"social.object.{object_id}", definition,
                      CATEGORY, "Social Intelligence & Engagement "
                                "System shared object model, "
                                "2026-10-31", "verified"))
    for consumer_id, role in CONSUMERS:
        facts.append((f"social.consumer.{consumer_id}", role,
                      CATEGORY, "Consumer routing from Brian's "
                                "ecosystem structure, 2026-10-31",
                      "verified"))
    for channel_id, note in ADJACENT_CHANNELS:
        facts.append((f"social.adjacent.{channel_id}", note,
                      CATEGORY, "Brian promotion-set ruling, "
                                "2026-10-29", "verified"))

    howtos = [
        ("build a social platform intelligence module",
         "Add one platform to the core system without borrowing "
         "another platform's evidence.",
         "1. Verify the exact account surface(s), identity state, "
         "and current audience from dated sources; UNKNOWN stays "
         "UNKNOWN.\n"
         "2. Create tools/ecosystem_intel/<platform>_intel.py "
         "with identity, targets, topic lanes, rules, rotation, "
         "outcomes, shelf-life, seed_records(), seed(), and "
         "selftest().\n"
         "3. Seed its own category in ecosystem_intel and verify "
         "retrieval through intel.py --find.\n"
         "4. Update social_engagement_intel.py coverage from "
         "pending/unknown to active_intel, re-run its selftest, "
         "and reseed category social-intel.\n"
         "5. Register PM/QA checks and the Atlas edge from the "
         "platform project/module to sys:social-intelligence-"
         "engagement.\n"
         "6. Route only the extracts each consumer needs; core "
         "ownership does not move.",
         "social-intel, platform-module, ecosystem_intel"),
        ("run the cross-platform social engagement cycle",
         "Move from evidence to a parked, Brian-ready action "
         "without turning preparation into unauthorized posting.",
         "1. Pull the platform module and umbrella digest first.\n"
         "2. Select an opportunity tied to a recorded target and "
         "topic lane; include who, what was said, date, fit, and "
         "reply context.\n"
         "3. Draft in Brian's voice and park it. Do not post, "
         "like, follow, message, or publish.\n"
         "4. Brian approves the exact action, edits, or passes.\n"
         "5. Record the actual outcome and update the platform "
         "module; do not record a draft as engagement.",
         "social-intel, engagement, approval"),
        ("route social intelligence to a consumer",
         "Give a desk the extract it needs while the core record "
         "stays single and canonical.",
         "1. Identify the consumer and purpose (CampaignsDesk "
         "campaign, Career visibility, Crew2 public context, "
         "Board priority, or blog nurture).\n"
         "2. Copy or reference only the platform/target/topic "
         "facts that purpose needs, with dates and UNKNOWNs "
         "intact.\n"
         "3. Record the consumer reference in Atlas/PM; do not "
         "move the source module or database category into the "
         "desk.\n"
         "4. When the consumer learns something durable, route it "
         "back into the platform module and reseed.",
         "social-intel, routing, campaignsdesk"),
        ("log and analyze engagement outcomes",
         "Turn each real engagement into a tracked event so the "
         "next draft is informed by what actually happened.",
         "1. When Brian acts (or passes), record the event: "
         "social_engagement_intel.py --log-event --platform P "
         "--target T --topic K --status posted --summary S. "
         "Metrics stay NULL until Brian or a verified check "
         "supplies them — never estimate views or replies.\n"
         "2. When a reply or result is known, attach it: "
         "--outcome --event-id N --outcome-kind reply "
         "--reply-summary S [--views V --likes L].\n"
         "3. Periodically run --analyze (optionally --platform) "
         "to write a worded review into social_engagement_"
         "analyses: what drew replies, which targets/topics are "
         "quiet, what to adjust.\n"
         "4. Feed durable lessons back into the platform module "
         "(target fit, topic lanes) and reseed; file an Intel "
         "Bridge capture for anything that changes the system.",
         "social-intel, tracking, analysis"),
        ("refresh social intelligence",
         "Keep identities and rules durable while volatile "
         "audience and topic evidence gets rechecked.",
         "1. Recheck each active platform's identity, audience, "
         "targets, and topic lanes from dated sources.\n"
         "2. Update the platform module first, run its selftest, "
         "reseed its category, and verify retrieval.\n"
         "3. Update umbrella coverage only if a platform status "
         "actually changed.\n"
         "4. Re-embed or refresh consumer extracts that would "
         "otherwise drift.\n"
         "5. File an Intel Bridge capture describing what changed "
         "and what remains UNKNOWN.",
         "social-intel, refresh, shelf-life"),
    ]

    gotchas = [
        ("CampaignsDesk is not the social system's owner",
         "CampaignsDesk has channels, campaigns, and a LinkedIn "
         "copy, so it is easy to mistake the consumer for the "
         "system's home.",
         "Keep the umbrella and platform modules in SuccessBrian "
         "OS core tools/ecosystem_intel. CampaignsDesk consumes "
         "and routes extracts; it does not own the canonical "
         "record."),
        ("platform evidence does not transfer",
         "A topic, target, audience count, or reply pattern proven "
         "on LinkedIn says nothing by itself about Facebook, "
         "Instagram, Threads, X, YouTube, or TikTok.",
         "Build and verify each platform module from that "
         "platform's own evidence. The umbrella shares structure, "
         "not conclusions."),
        ("invented handles and URLs",
         "A familiar @successbrian pattern makes it tempting to "
         "fill in LinkedIn, YouTube, TikTok, or Facebook URLs that "
         "were never confirmed.",
         "Record identity as UNKNOWN until Brian or an "
         "authoritative current check confirms the exact surface. "
         "A placeholder is not confirmation."),
        ("conflating Facebook surfaces",
         "Brian's personal profile, the AI Profits page, and his "
         "main Facebook business profile are separate surfaces "
         "with separate records.",
         "Name the exact surface on every fact and action. Do not "
         "merge them because they share an owner or similar name."),
        ("reach is not a captured audience",
         "Followers, friends, and views can look like distribution "
         "even when Brian has no owned, segmented way to reach "
         "those people again.",
         "Record reach as reach. Audience capture and nurture "
         "belong in their own records and must be proven "
         "separately."),
        ("registration is not posting permission",
         "Registering a system, target, draft, or campaign can be "
         "mistaken for permission to engage publicly.",
         "Park drafts and present the exact action. Brian decides; "
         "only a separate explicit go authorizes an agent to act."),
        ("public targets are not automatically leads",
         "Mapping an influencer, engager, or company does not "
         "create a contact relationship or consent to outreach.",
         "Keep targets in the social intelligence system. Move a "
         "person into people/contacts only when a real "
         "relationship or lead record exists under that system's "
         "rules."),
        ("a draft is not engagement",
         "Counting drafted or parked comments as engagement makes "
         "the record look active while nothing happened in the "
         "world, and poisons every later analysis.",
         "Only events with status posted or published count as "
         "engagement and enter reply/outcome rates. Drafts are "
         "tracked as preparation, in their own status, never "
         "blended in."),
        ("one handle does not mean per-blog accounts",
         "The blog network promotes Brian's one @successbrian "
         "Facebook, Instagram, and Threads presence; creating or "
         "expecting per-blog accounts fragments the system.",
         "Use the single ruled promotion surfaces. A new account "
         "requires Brian's explicit ruling."),
    ]
    return facts, howtos, gotchas


def seed(tenant="brian"):
    from intel import record_fact, record_howto, record_gotcha
    facts, howtos, gotchas = seed_records()
    for key, value, cat, source, conf in facts:
        record_fact(tenant, key, value, cat, source, conf)
    for topic, summary, steps, related in howtos:
        record_howto(tenant, topic, summary, steps, related)
    for trap, why, fix in gotchas:
        record_gotcha(tenant, trap, why, fix)
    print(f"seeded {len(facts)} facts, {len(howtos)} howtos, "
          f"{len(gotchas)} gotchas (category: {CATEGORY})")


def init_tracking():
    from intel import pg_exec
    pg_exec(TRACKING_DDL)
    print("tracking tables ready: successbrian_os."
          "social_engagement_events + "
          "social_engagement_analyses")


def log_event(tenant="brian", **fields):
    from intel import pg_exec, lit
    cols = ["tenant_id", "platform", "account_surface",
            "target_key", "topic_key", "opportunity_ref",
            "opportunity_summary", "draft_text", "status",
            "acted_at", "views", "likes", "comments_count",
            "replies_count", "reply_summary", "outcome_kind",
            "outcome_notes", "source"]
    values = [tenant] + [fields.get(c) for c in cols[1:]]
    pg_exec(
        "INSERT INTO successbrian_os.social_engagement_events "
        f"({', '.join(cols)}) VALUES "
        f"({', '.join(lit(v) for v in values)});")
    from intel import pg_query
    rows = pg_query(
        "SELECT max(id) FROM successbrian_os."
        "social_engagement_events WHERE tenant_id="
        f"{lit(tenant)};")
    return int(rows[0][0])


def record_outcome(event_id, tenant="brian", **fields):
    from intel import pg_exec, lit
    allowed = {"views", "likes", "comments_count", "replies_count",
               "reply_summary", "outcome_kind", "outcome_notes",
               "status"}
    sets = [f"{k}={lit(v)}" for k, v in fields.items()
            if k in allowed and v is not None]
    if not sets:
        raise ValueError("no outcome fields supplied")
    sets.append("updated_at=now()")
    pg_exec(
        "UPDATE successbrian_os.social_engagement_events SET "
        f"{', '.join(sets)} WHERE id={int(event_id)} AND "
        f"tenant_id={lit(tenant)};")


def summarize_events(rows):
    """Pure worded analysis of event rows (dicts). No scores:
    counts, shares, and plain-language patterns only."""
    total = len(rows)
    posted = [r for r in rows
              if r.get("status") in ("posted", "published")]
    responsive_kinds = ("reply", "conversation",
                        "relationship_movement", "lead",
                        "opportunity")
    responded = [r for r in posted
                 if r.get("outcome_kind") in responsive_kinds]
    quiet = [r for r in posted
             if r.get("outcome_kind") == "no_response"]
    by_platform = {}
    for r in posted:
        by_platform.setdefault(r.get("platform"), []).append(r)
    by_target = {}
    for r in responded:
        by_target.setdefault(r.get("target_key") or "UNKNOWN",
                             []).append(r)
    patterns = []
    for platform, events in sorted(by_platform.items()):
        hits = [e for e in events
                if e.get("outcome_kind") in responsive_kinds]
        patterns.append(
            f"{platform}: {len(hits)} of {len(events)} posted "
            "engagements drew a response")
    for target, events in sorted(by_target.items()):
        patterns.append(
            f"target {target}: {len(events)} response(s) on "
            "record")
    adjustments = []
    if not posted:
        adjustments.append(
            "No posted engagement recorded yet — the improvement "
            "loop starts with the first real action Brian takes "
            "and logs.")
    if quiet:
        adjustments.append(
            f"{len(quiet)} posted engagement(s) drew no response; "
            "compare their target/topic against the ones that "
            "did before spending more effort there.")
    if responded:
        adjustments.append(
            "Lean the rotation toward the targets and topics "
            "that drew responses; keep the drip slow and steady.")
    return {
        "event_count": total,
        "posted_count": len(posted),
        "responded_count": len(responded),
        "quiet_count": len(quiet),
        "patterns": patterns,
        "adjustments": adjustments,
    }


def analyze(tenant="brian", platform=None):
    from intel import pg_json, pg_exec, lit
    where = f"WHERE tenant_id={lit(tenant)}"
    if platform:
        where += f" AND platform={lit(platform)}"
    rows = pg_json(
        "SELECT platform, target_key, topic_key, status, "
        "outcome_kind, views, likes, comments_count, "
        "replies_count, created_at, acted_at "
        "FROM successbrian_os.social_engagement_events "
        f"{where} ORDER BY created_at")
    result = summarize_events(rows)
    scope = platform or "all platforms"
    summary = (
        f"{scope}: {result['event_count']} tracked event(s), "
        f"{result['posted_count']} posted/published, "
        f"{result['responded_count']} drew a response, "
        f"{result['quiet_count']} recorded no response.")
    pg_exec(
        "INSERT INTO successbrian_os.social_engagement_analyses "
        "(tenant_id, platform, period_start, period_end, "
        "event_count, posted_count, summary, patterns, "
        "adjustments) VALUES "
        f"({lit(tenant)}, {lit(platform)}, "
        "(SELECT min(created_at) FROM successbrian_os."
        "social_engagement_events "
        f"WHERE tenant_id={lit(tenant)}), "
        "(SELECT max(created_at) FROM successbrian_os."
        "social_engagement_events "
        f"WHERE tenant_id={lit(tenant)}), "
        f"{result['event_count']}, {result['posted_count']}, "
        f"{lit(summary)}, {lit(' | '.join(result['patterns']))}, "
        f"{lit(' | '.join(result['adjustments']))});")
    print(summary)
    for line in result["patterns"] + result["adjustments"]:
        print(" -", line)
    return result


def tracking_status(tenant="brian"):
    from intel import pg_query, lit
    rows = pg_query(
        "SELECT platform, status, outcome_kind, count(*) FROM "
        "successbrian_os.social_engagement_events WHERE "
        f"tenant_id={lit(tenant)} GROUP BY platform, status, "
        "outcome_kind ORDER BY platform, status, outcome_kind;")
    if not rows:
        print("no engagement events tracked yet")
    for platform, status, outcome, count in rows:
        print(f"{platform:<12} {status:<10} {outcome:<24} {count}")
    analyses = pg_query(
        "SELECT count(*) FROM successbrian_os."
        f"social_engagement_analyses WHERE tenant_id="
        f"{lit(tenant)};")
    print(f"analyses on record: {analyses[0][0]}")


def write_second_brain(tenant="brian"):
    """Write the verified system layer into Altair's second brain.

    Idempotent by topic: an existing entry with the same topic is
    updated in place. Provenance rides in source/verification;
    expiry is one year out, with the refresh cycle responsible for
    renewal. Brian's ruling also lands in brian_decisions.
    """
    from intel import pg_exec, lit
    for entry in SECOND_BRAIN_ENTRIES:
        tags = "ARRAY[" + ", ".join(
            lit(t) for t in entry["tags"]) + "]"
        # second_brain has no topic unique key; guard the insert
        # with NOT EXISTS, then update in place — idempotent.
        pg_exec(
            "INSERT INTO altair.second_brain (topic, category, "
            "content, confidence, source, verification, "
            "expires_at, tags) SELECT "
            f"{lit(entry['topic'])}, {lit(entry['category'])}, "
            f"{lit(entry['content'])}, "
            f"{lit(entry['confidence'])}, {lit(entry['source'])}, "
            "'brian_ruling_verified_build', "
            "now() + interval '1 year', " + tags +
            " WHERE NOT EXISTS (SELECT 1 FROM altair.second_brain "
            f"WHERE topic={lit(entry['topic'])} AND category="
            f"{lit(entry['category'])});")
        pg_exec(
            "UPDATE altair.second_brain SET content="
            f"{lit(entry['content'])}, confidence="
            f"{lit(entry['confidence'])}, source="
            f"{lit(entry['source'])}, verification="
            "'brian_ruling_verified_build', expires_at="
            "now() + interval '1 year', tags=" + tags +
            f" WHERE topic={lit(entry['topic'])} AND category="
            f"{lit(entry['category'])};")
    d = SECOND_BRAIN_DECISION
    pg_exec(
        "INSERT INTO altair.brian_decisions (decision_id, "
        "question, context, answer, answered_at) VALUES "
        f"({lit(d['decision_id'])}, {lit(d['question'])}, "
        f"{lit(d['context'])}, {lit(d['answer'])}, now()) "
        "ON CONFLICT (decision_id) DO NOTHING;")
    print(f"second brain: {len(SECOND_BRAIN_ENTRIES)} entries + "
          f"decision {d['decision_id']} written")


def selftest():
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    ids = [p["id"] for p in PLATFORMS]
    ck("platform ids unique", len(ids) == len(set(ids)))
    required = {"id", "name", "status", "role", "identity",
                "identity_status", "audience_snapshot", "module",
                "module_state", "consumers", "next_build", "source"}
    ck("all platform cards complete",
       all(required <= set(p) for p in PLATFORMS))
    valid_statuses = {"active_intel", "channel_known_intel_pending",
                      "identity_reported_intel_pending",
                      "identity_unknown"}
    ck("platform statuses valid",
       all(p["status"] in valid_statuses for p in PLATFORMS))
    ck("exactly one active platform module",
       [p["id"] for p in PLATFORMS
        if p["status"] == "active_intel"] == ["linkedin"])
    linkedin = platform_by_id("linkedin")
    ck("LinkedIn points at linkedin_intel.py",
       linkedin["module"] == "linkedin_intel.py")
    ck("LinkedIn registry still has 11 targets and 7 topics",
       len(linkedin_intel.TARGETS) == 11 and
       len(linkedin_intel.TOPICS) == 7)
    ck("pending platforms have no module",
       all(p["module"] is None for p in PLATFORMS
           if p["status"] != "active_intel"))
    ck("pending platforms name their next build",
       all(p["next_build"] for p in PLATFORMS
           if p["status"] != "active_intel"))
    ck("unknown-identity platforms carry no identity",
       all(p["identity"] is None for p in PLATFORMS
           if p["status"] == "identity_unknown"))
    ck("Facebook Instagram Threads use the ruled @successbrian "
       "identity",
       all("@successbrian" in (platform_by_id(pid)["identity"] or "")
           for pid in ("facebook", "instagram", "threads")))
    ck("system owner is SuccessBrian OS core",
       SYSTEM["owner"] == "SuccessBrian OS core")
    ck("CampaignsDesk is explicitly not the owner",
       "does not own" in SYSTEM["not_owner"])
    ck("workflow has eight stages", len(WORKFLOW) == 8)
    ck("workflow requires Brian's decision before action",
       any(step.startswith("decide:") for step in WORKFLOW) and
       any(step.startswith("act:") for step in WORKFLOW))
    ck("nine shared objects", len(SHARED_OBJECTS) == 9)
    ck("shared object ids unique",
       len({o[0] for o in SHARED_OBJECTS}) == len(SHARED_OBJECTS))
    ck("five consumers routed", len(CONSUMERS) == 5)
    ck("Medium is excluded, not a platform",
       "medium" not in ids and
       any(e[0] == "medium" for e in EXCLUDED))
    ck("Substack is adjacent, not counted as a platform",
       "substack" not in ids and
       any(c[0] == "substack" for c in ADJACENT_CHANNELS))
    facts, howtos, gotchas = seed_records()
    ck("seed fact keys unique",
       len({r[0] for r in facts}) == len(facts))
    ck("one seed fact per platform",
       sum(1 for r in facts
           if r[0].startswith("social.platform.")) ==
       len(PLATFORMS))
    ck("one seed fact per shared object",
       sum(1 for r in facts
           if r[0].startswith("social.object.")) ==
       len(SHARED_OBJECTS))
    ck("one seed fact per consumer",
       sum(1 for r in facts
           if r[0].startswith("social.consumer.")) ==
       len(CONSUMERS))
    ck("all seed facts in social-intel category",
       all(r[2] == CATEGORY for r in facts))
    ck("seed howtos and gotchas non-empty",
       bool(howtos) and bool(gotchas))
    ck("ownership gotcha present",
       any(g[0] == "CampaignsDesk is not the social system's owner"
           for g in gotchas))
    ck("tracking DDL names both tracking tables",
       "social_engagement_events" in TRACKING_DDL and
       "social_engagement_analyses" in TRACKING_DDL)
    ck("tracking fact seeded",
       any(r[0] == "social.tracking" for r in facts))
    ck("tracking howto seeded",
       any(h[0] == "log and analyze engagement outcomes"
           for h in howtos))
    ck("draft-is-not-engagement gotcha seeded",
       any(g[0] == "a draft is not engagement" for g in gotchas))
    sample = [
        {"platform": "linkedin", "target_key": "aptean_page",
         "topic_key": "agentic_ai", "status": "posted",
         "outcome_kind": "reply"},
        {"platform": "facebook", "target_key": "UNKNOWN",
         "topic_key": "UNKNOWN", "status": "posted",
         "outcome_kind": "no_response"},
        {"platform": "linkedin", "target_key": "pascal_bornet",
         "topic_key": "risk_governance", "status": "drafted",
         "outcome_kind": "unknown"},
    ]
    summary = summarize_events(sample)
    ck("analysis counts only posted events as engagement",
       summary["event_count"] == 3 and
       summary["posted_count"] == 2 and
       summary["responded_count"] == 1 and
       summary["quiet_count"] == 1)
    ck("second brain entries complete and unique",
       len(SECOND_BRAIN_ENTRIES) == 2 and
       len({e["topic"] for e in SECOND_BRAIN_ENTRIES}) == 2 and
       all({"topic", "category", "content", "confidence",
            "source", "tags"} <= set(e)
           for e in SECOND_BRAIN_ENTRIES))
    ck("second brain decision id fits the decision stream",
       len(SECOND_BRAIN_DECISION["decision_id"]) <= 20)
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    print(f"selftest: {len(checks) - len(failed)}/{len(checks)}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--seed", action="store_true")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--coverage", action="store_true")
    parser.add_argument("--platform", default=None)
    parser.add_argument("--init-tracking", action="store_true")
    parser.add_argument("--seed-second-brain", action="store_true")
    parser.add_argument("--tracking", action="store_true")
    parser.add_argument("--analyze", action="store_true")
    parser.add_argument("--log-event", action="store_true")
    parser.add_argument("--outcome", action="store_true")
    parser.add_argument("--event-id", type=int, default=None)
    parser.add_argument("--target", default=None)
    parser.add_argument("--topic", default=None)
    parser.add_argument("--surface", default=None)
    parser.add_argument("--summary", default=None)
    parser.add_argument("--ref", default=None)
    parser.add_argument("--draft", default=None)
    parser.add_argument("--status", default="drafted")
    parser.add_argument("--outcome-kind", default="unknown")
    parser.add_argument("--reply-summary", default=None)
    parser.add_argument("--outcome-notes", default=None)
    parser.add_argument("--views", type=int, default=None)
    parser.add_argument("--likes", type=int, default=None)
    parser.add_argument("--comments", type=int, default=None)
    parser.add_argument("--replies", type=int, default=None)
    parser.add_argument("--acted-at", default=None)
    parser.add_argument("--source-note", default=None)
    args = parser.parse_args()
    if args.selftest:
        selftest()
    elif args.seed:
        seed()
    elif args.init_tracking:
        init_tracking()
    elif args.seed_second_brain:
        write_second_brain()
    elif args.tracking:
        tracking_status()
    elif args.analyze:
        analyze(platform=args.platform)
    elif args.log_event:
        if not args.platform:
            parser.error("--log-event needs --platform")
        event_id = log_event(
            platform=args.platform,
            account_surface=args.surface,
            target_key=args.target, topic_key=args.topic,
            opportunity_ref=args.ref,
            opportunity_summary=args.summary,
            draft_text=args.draft, status=args.status,
            acted_at=args.acted_at, views=args.views,
            likes=args.likes, comments_count=args.comments,
            replies_count=args.replies,
            reply_summary=args.reply_summary,
            outcome_kind=args.outcome_kind,
            outcome_notes=args.outcome_notes,
            source=args.source_note)
        print(f"event {event_id} logged")
    elif args.outcome:
        if not args.event_id:
            parser.error("--outcome needs --event-id")
        record_outcome(
            args.event_id, views=args.views, likes=args.likes,
            comments_count=args.comments,
            replies_count=args.replies,
            reply_summary=args.reply_summary,
            outcome_kind=args.outcome_kind,
            outcome_notes=args.outcome_notes)
        print(f"outcome recorded on event {args.event_id}")
    elif args.list:
        for platform in PLATFORMS:
            print(f"{platform['id']:<12} "
                  f"{platform['status']:<34} {platform['name']}")
    elif args.coverage:
        for status, count in sorted(coverage().items()):
            print(f"{status}: {count}")
    elif args.platform:
        platform = platform_by_id(args.platform)
        for key, value in platform.items():
            print(f"{key}: {value}")
    else:
        parser.print_help()
