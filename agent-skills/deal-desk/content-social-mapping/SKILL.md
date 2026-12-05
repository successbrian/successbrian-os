---
name: content-social-mapping
description: Social media mapping for content strategy — X/Twitter and Instagram competitor analysis, influencer mapping, hashtag research, content format analysis, and engagement pattern tracking for AI infrastructure and hardware audiences.
tags: [social-media, mapping, X, Instagram, AI-infrastructure, hardware, content-strategy]
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Content Social Media Mapping

## Overview

Comprehensive social media mapping for X (Twitter) and Instagram focused on AI infrastructure, hardware deals, and AI builds. This skill produces actionable intelligence for content strategy and audience targeting.

## Platforms

| Platform | Focus | Account |
|----------|-------|---------|
| X/Twitter | Technical threads, deal alerts, hardware specs | 1 consolidated account |
| Instagram | Visual builds, setup photos, infographics | 1 consolidated account |

## Brian's Preferences (Mandatory)

- **1 X account and 1 Instagram account only.** No fragmentation.
- **Thorough mapping.** Brian wants "a lot of work" on this — comprehensive, not cursory.
- **Mapping comes before content creation.** The enrichment specialist agent handles this; content creation follows the mapping results.
- **No flip narrative.** Focus on hardware/AI expertise, not flipping.
- **No struggle story.** Authoritative and data-driven, not personal narrative.
- **Be nice.** Professional and helpful, not pushy.

## X/Twitter Mapping Deliverables

1. **Competitor/Peer Accounts** (20-30 accounts)
   - AI hardware, LLM inference, homelab, enterprise ITAD
   - Posting frequency, content types, engagement rates
   - What works and what doesn't

2. **Influencer Mapping** (15-20 accounts)
   - AI/ML influencers discussing hardware
   - Hardware reviewers focused on AI/LLM
   - DevOps/infrastructure voices
   - Audience size, engagement, content angles

3. **Hashtag Research**
   - Primary: #AIHardware #LLMInference #Homelab #AIBuilds #EPYC #GPUDeals
   - Secondary: #Inference #DDR3 #AIInfrastructure #HardwareDeals
   - Volume, competition, relevance for each

4. **Content Format Analysis**
   - What formats get engagement: threads, polls, images, videos
   - Optimal posting times
   - Thread structure patterns
   - Visual content vs text-only performance

5. **Engagement Patterns**
   - Peak activity hours
   - Reply/conversation patterns
   - Retweet triggers
   - Quote tweet dynamics

## Instagram Mapping Deliverables

1. **Competitor/Peer Accounts** (15-25 accounts)
   - AI hardware, homelab, server builds, tech aesthetics
   - Content types (photos, reels, carousels, stories)
   - Visual style and engagement patterns

2. **Visual Content Analysis**
   - What visual formats work: build photos, infographics, comparison charts, setup tours
   - Color schemes and aesthetics that perform well
   - Reels vs static posts vs carousels

3. **Hashtag Research**
   - Primary: #AIHardware #Homelab #ServerBuild #AIBuilds #TechSetup #Inference
   - Secondary: #DDR3 #EPYC #GPUCluster #HardwareDeals #AITech
   - Volume, competition, relevance

4. **Audience Demographics**
   - Who follows AI/hardware accounts on Instagram
   - Age, location, interests
   - What content they engage with

5. **Posting Strategy**
   - Optimal posting frequency
   - Best times to post
   - Story vs feed vs reel strategy
   - Engagement tactics (polls, Q&A, collaborations)

## Workflow

1. **Discover** — Identify competitor and influencer accounts on both platforms
2. **Map** — Catalog each account with metrics (followers, engagement rate, post frequency)
3. **Analyze** — Identify patterns in content formats, hashtags, and engagement
4. **Synthesize** — Produce a combined strategy document with actionable recommendations
5. **Deliver** — Pass findings to Content Specialist and DealsDesk for content planning

## Output Format

All mapping results go to PostgreSQL:
- `altair.social_media_x_mapping` — X/Twitter competitor and influencer data
- `altair.social_media_instagram_mapping` — Instagram competitor and visual data
- `altair.social_media_strategy` — Consolidated recommendations

## Key Tables

| Table | Purpose |
|-------|---------|
| `social_media_x_mapping` | X/Twitter competitor/influencer data |
| `social_media_instagram_mapping` | Instagram competitor/visual data |
| `social_media_strategy` | Consolidated mapping recommendations |
| `social_media_hashtags` | Hashtag volume and competition data |
| `social_media_engagement` | Engagement pattern data |

## Rules

- No flip narrative in any content
- No personal struggle story
- Authoritative, data-driven tone
- All claims need source attribution
- Nothing publishes without Brian's approval
- Focus on AI infrastructure and hardware deals audience
- 1 X account, 1 Instagram account only — no fragmentation
- Mapping comes before content creation

## Reference Files

- `references/social-media-mapping-directive.md` — Directive format and deliverable checklist for social media mapping work.

## Related Skills

- `vp-content-strategies` — Content strategy patterns, channel architecture, repurposing model
- `enrichment-pipeline` — Lead enrichment and data verification (handled by enrichment-specialist agent)
