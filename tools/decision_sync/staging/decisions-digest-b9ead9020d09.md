# Brian's Decisions — System of Record Digest

**Generated:** 2026-11-29 13:27 UTC
**Source:** `altair.brian_decisions` (291 decisions)
**Note:** The PostgreSQL table is the source of truth. This document is the searchable view.

---

## Topic: INFRA

### INFRA-20260916: Fleet-wide psql fix: Should we fix all ~50 scripts using bare psql -U without -h/-p flags, or is there a centralized env fix approach? PGPORT=6432 from PID 1 breaks socket fallback across the fleet.
**Decided:** None

**Context:** 5 serendipity scripts fixed with -h 127.0.0.1 -p 5432. ~50 scripts in /home/successbrian/scripts/ still vulnerable to PGPORT=6432 socket fallback failure.

**Decision:** None

---

## Topic: DT

### DT-TUI-001: Daily talker dashboard should display on every session login
**Decided:** None

**Context:** Brian noticed dashboard wasn't showing on session startup for brief/casual messages

**Decision:** Fixed: skip_daily_talker=False in routing, startup script outputs markdown, AGENTS.md instructs agent to render it first

---

## Topic: dec

### dec-20261128-voice: Where should the voice tracker live, and who owns it?
**Decided:** 2026-11-28 19:37

**Context:** Voice traits were prototyped inside CampaignsDesk (brand_voice.py, seeded 2026-10-27 with three traits for successbrian-os, never grown since). On 2026-11-28 Brian asked whether SuccessBrian OS tracks his voice, then ruled on the architecture: every user needs this feature.

**Decision:** The voice tracker is a SuccessBrian OS core feature (tools/ecosystem_intel/voice_tracker.py; table successbrian_os.voice_profiles), for every SBOS user. Desks consume it; CampaignsDesk is a consumer, not the owner. Traits come only from the operator's documented words, with provenance; unknown stays UNKNOWN.

---

## Topic: bridge

### bridge-cap-2474: SuccessBrian OS is pushed publicly to GitHub once a day on a standing schedule — main branch only, behind the pre-push credential scan, never force-pushed, and no fresh order is needed each day; a scan hit holds the push and is reported, never worked around.
**Decided:** 2026-11-18 10:21

**Context:** Intel Bridge capture #2474 via rulings_bridge:capture-2474; RULING (Brian, 2026-11-16): daily public push of SuccessBrian OS to GitHub

**Decision:** SuccessBrian OS is pushed publicly to GitHub once a day on a standing schedule — main branch only, behind the pre-push credential scan, never force-pushed, and no fresh order is needed each day; a scan hit holds the push and is reported, never worked around.
Brian: "let's do a daily public push at an appropriate time daily"

---

### bridge-cap-2473: Credentials used by SuccessBrian OS code live only in ~/successbrian-os/.env (gitignored, mode 600); code reads them from the environment and must never carry hard-coded credential values or fallback defaults.
**Decided:** 2026-11-18 10:21

**Context:** Intel Bridge capture #2473 via rulings_bridge:capture-2473; RULING (Brian, 2026-11-16): credentials live in .env — never hard-coded in source

**Decision:** Credentials used by SuccessBrian OS code live only in ~/successbrian-os/.env (gitignored, mode 600); code reads them from the environment and must never carry hard-coded credential values or fallback defaults.
Brian: "put it in.env"

---

### bridge-cap-2140: MUSE MATCHING = WANTED, BUT SLOW TRACK
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2140 via rulings_bridge:capture-2140; Ruling-audit flag: MUSE MATCHING = WANTED, BUT SLOW TRACK (Brian, 2026-10-26 01:30 CDT: "I want to 

**Decision:** MUSE MATCHING = WANTED, BUT SLOW TRACK
Brian: "I want to do the muse matching... but that's a slow grind idea. I need a faster idea"

---

### bridge-cap-2139: RECURRENCE TRIGGER
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2139 via rulings_bridge:capture-2139; Ruling-audit flag: RECURRENCE TRIGGER (Brian, 2026-10-25 22:06 CDT, after asking for the question s

**Decision:** RECURRENCE TRIGGER
Brian: "this keeps happening — maybe the rule itself needs fixing"

---

### bridge-cap-2138: CRYPTO DIG CANDIDATE SETTLED — YIELD FORENSICS DISCUSSED ON HASHRATE HARBOR
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2138 via rulings_bridge:capture-2138; Ruling-audit flag: CRYPTO DIG CANDIDATE SETTLED — YIELD FORENSICS DISCUSSED ON HASHRATE HARBOR (Bri

**Decision:** CRYPTO DIG CANDIDATE SETTLED — YIELD FORENSICS DISCUSSED ON HASHRATE HARBOR
Brian: "let's discuss this topic on hashrate harbor"

---

### bridge-cap-2137: DON'T LOCK IN SUGGESTIONS (Brian's correction, 2026-10-23 23:04 CDT: "you need to stop licking in your suggestions. ask me if I agree. don't assume every agreement" ["licking" read as "locking in"])
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2137 via rulings_bridge:capture-2137; Ruling-audit flag: DON'T LOCK IN SUGGESTIONS (Brian's correction, 2026-10-23 23:04 CDT: "you need t

**Decision:** DON'T LOCK IN SUGGESTIONS (Brian's correction, 2026-10-23 23:04 CDT: "you need to stop licking in your suggestions. ask me if I agree. don't assume every agreement" ["licking" read as "locking in"])
Brian: "you need to stop licking in your suggestions. ask me if I agree. don't assume every agreement | licking | locking in | I asked you questions about other cards, and not the one you suggested and you still ran on your suggestion"

---

### bridge-cap-2136: THE DECIDER LOOP — GROUP PACKETS, ONE PER HEARTBEAT, 100% AGREEMENT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2136 via rulings_bridge:capture-2136; Ruling-audit flag: THE DECIDER LOOP — GROUP PACKETS, ONE PER HEARTBEAT, 100% AGREEMENT (Brian, 2026

**Decision:** THE DECIDER LOOP — GROUP PACKETS, ONE PER HEARTBEAT, 100% AGREEMENT
Brian: "Each heartbeat, Altair and Meghan grab one new group packet with the rulings and start working it... it goes back and forth through a process until they both 100% agree. | if either decides more research is needed they put in research requests | that packet group is on hold until all the research completed"

---

### bridge-cap-2135: ROBUSTNESS BAR RAISED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2135 via rulings_bridge:capture-2135; Ruling-audit flag: ROBUSTNESS BAR RAISED (Brian, 2026-10-28 15:49 CDT: "our blog idea must be signi

**Decision:** ROBUSTNESS BAR RAISED
Brian: "our blog idea must be significantly mroe robust than it was"

---

### bridge-cap-2134: VIBE-CODED SWEEP #20 — WebinarBizs.com NO
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2134 via rulings_bridge:capture-2134; Ruling-audit flag: VIBE-CODED SWEEP #20 — WebinarBizs.com NO (Brian, 2026-10-28 14:58 CDT: "webinar

**Decision:** VIBE-CODED SWEEP #20 — WebinarBizs.com NO
Brian: "webinarbizs.com is a potential skin idea but we were going to promote a big mlm webinar thing and i decided not to"

---

### bridge-cap-2133: STRATA vs COLIBRI — STORAGE-TIER SPLIT (Brian's synthesis, 2026-10-26 00:52 CDT: "it seems strata wins in dual CPU more ram, not as focused on nvme... where Colibri wants multiple gen 4 NVME")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2133 via rulings_bridge:capture-2133; Ruling-audit flag: STRATA vs COLIBRI — STORAGE-TIER SPLIT (Brian's synthesis, 2026-10-26 00:52 CDT:

**Decision:** STRATA vs COLIBRI — STORAGE-TIER SPLIT (Brian's synthesis, 2026-10-26 00:52 CDT: "it seems strata wins in dual CPU more ram, not as focused on nvme... where Colibri wants multiple gen 4 NVME")
Brian: "it seems strata wins in dual CPU more ram, not as focused on nvme... where Colibri wants multiple gen 4 NVME"

---

### bridge-cap-2132: GATE NUMBER — RULED 0.98
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2132 via rulings_bridge:capture-2132; Ruling-audit flag: GATE NUMBER — RULED 0.98 (Brian, 2026-10-25 10:24 CDT: ".98 because we are relyi

**Decision:** GATE NUMBER — RULED 0.98
Brian: ".98 because we are relying on a 14B and I want very high confidence — or it needs to tell the clerk why it can't be confident enough — this might add another step but I think it's a good thing"

---

### bridge-cap-2131: Brian, verbatim: "I believe I'm asking you to build a system that in some ways is smarter than you — because it's customized to solve problems of the type I have, potentially better than you
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2131 via rulings_bridge:capture-2131; Ruling-audit flag: Brian, verbatim: "I believe I'm asking you to build a system that in some ways i

**Decision:** Brian, verbatim: "I believe I'm asking you to build a system that in some ways is smarter than you — because it's customized to solve problems of the type I have, potentially better than you
Brian: "I believe I'm asking you to build a system that in some ways is smarter than you — because it's customized to solve problems of the type I have, potentially better than you. You need to rely on what I've told you. | if I've wired myself into a trap, I do want you to tell me... but don't ask me to rebuild things mostly settled."

---

### bridge-cap-2130: PER-BLOG TO-DOS MUST BE LOGGED IN ATLAS + THE PROJECT MANAGER
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2130 via rulings_bridge:capture-2130; Ruling-audit flag: PER-BLOG TO-DOS MUST BE LOGGED IN ATLAS + THE PROJECT MANAGER (Brian, 2026-10-29

**Decision:** PER-BLOG TO-DOS MUST BE LOGGED IN ATLAS + THE PROJECT MANAGER
Brian: "as we start to bulid and plan each blog -- it needs certain to do's logged into atlas and our project manager"

---

### bridge-cap-2129: DECIDER LOOP — BOTH REVIEW, BOTH VOTE, AGREEMENT REQUIRED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2129 via rulings_bridge:capture-2129; Ruling-audit flag: DECIDER LOOP — BOTH REVIEW, BOTH VOTE, AGREEMENT REQUIRED (Brian, 2026-11-08 10:

**Decision:** DECIDER LOOP — BOTH REVIEW, BOTH VOTE, AGREEMENT REQUIRED
Brian: "when a package finishes, both review it independantly --- and vote; and they need to agree"

---

### bridge-cap-2128: ZILARA + OLIABO BLOGS ARE NO-NAMING / GENERIC-LEAD BLOGS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2128 via rulings_bridge:capture-2128; Ruling-audit flag: ZILARA + OLIABO BLOGS ARE NO-NAMING / GENERIC-LEAD BLOGS (Brian, 2026-10-28 15:1

**Decision:** ZILARA + OLIABO BLOGS ARE NO-NAMING / GENERIC-LEAD BLOGS
Brian: "for zilara and oliobo, we can not really name them on a major blog — we have to potentially find things we can generically talk about that help us find leads for these"

---

### bridge-cap-2127: BRIAN'S STANCE ON APTEAN: ALLY, ALWAYS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2127 via rulings_bridge:capture-2127; Ruling-audit flag: BRIAN'S STANCE ON APTEAN: ALLY, ALWAYS (Brian, 2026-10-28 21:44–21:45 CDT — CORR

**Decision:** BRIAN'S STANCE ON APTEAN: ALLY, ALWAYS
Brian: "i'm not trying to downplay aptean. i need to recognize them as an ally. they'll always be an ally. i'm sure there is a huge relationship there | aptean helped get crew 2 to $80 million (or pieces of that). i'm sure that's important. but they are not doing as well at ai as they could and i could help crew 2 go there."

---

### bridge-cap-2126: ALLY COVERAGE AS AN INBOUND CHANNEL
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2126 via rulings_bridge:capture-2126; Ruling-audit flag: ALLY COVERAGE AS AN INBOUND CHANNEL (Brian, 2026-10-28 15:40 CDT: "potential fig

**Decision:** ALLY COVERAGE AS AN INBOUND CHANNEL
Brian: "potential figure allies may find my blog and approach me"

---

### bridge-cap-2125: RESEARCH-DRIVEN BOARD UPGRADE — BUILT (Brian's go, 2026-10-25 10:28 CDT: "upgrade our board system to be more in line with what your recent research tells us"; capture filed; patches/tests in ~/workspace/fixes/board-upgrade-20261025/)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2125 via rulings_bridge:capture-2125; Ruling-audit flag: RESEARCH-DRIVEN BOARD UPGRADE — BUILT (Brian's go, 2026-10-25 10:28 CDT: "upgrad

**Decision:** RESEARCH-DRIVEN BOARD UPGRADE — BUILT (Brian's go, 2026-10-25 10:28 CDT: "upgrade our board system to be more in line with what your recent research tells us"; capture filed; patches/tests in ~/workspace/fixes/board-upgrade-20261025/)
Brian: "upgrade our board system to be more in line with what your recent research tells us"

---

### bridge-cap-2124: VIBE-CODED SWEEP #14 SETTLED — PROJECTMANAGER / CONTENT COMMAND CENTER IS PART OF SUCCESSBRIAN OS AND NEEDS TO BE MERGED IN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2124 via rulings_bridge:capture-2124; Ruling-audit flag: VIBE-CODED SWEEP #14 SETTLED — PROJECTMANAGER / CONTENT COMMAND CENTER IS PART O

**Decision:** VIBE-CODED SWEEP #14 SETTLED — PROJECTMANAGER / CONTENT COMMAND CENTER IS PART OF SUCCESSBRIAN OS AND NEEDS TO BE MERGED IN
Brian: "this is part of successbrian os; it needs to be merged into | adjacent machinery"

---

### bridge-cap-2123: ALL NAMED GOALS ARE EQUALLY IMPORTANT (Brian's correction, 2026-11-03 01:50 CST: "all those goals are equally important")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2123 via rulings_bridge:capture-2123; Ruling-audit flag: ALL NAMED GOALS ARE EQUALLY IMPORTANT (Brian's correction, 2026-11-03 01:50 CST:

**Decision:** ALL NAMED GOALS ARE EQUALLY IMPORTANT (Brian's correction, 2026-11-03 01:50 CST: "all those goals are equally important")
Brian: "all those goals are equally important | yes shared foundations | yes, | yes, | too complicatec [complicated] | yes yes yes..."

---

### bridge-cap-2122: BONUS-EDITION SUCCESS DEFINITION (Brian's correction, 2026-11-01 14:40 CST: "no. success is that i build it so good they share it, despite the request not to share it")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2122 via rulings_bridge:capture-2122; Ruling-audit flag: BONUS-EDITION SUCCESS DEFINITION (Brian's correction, 2026-11-01 14:40 CST: "no.

**Decision:** BONUS-EDITION SUCCESS DEFINITION (Brian's correction, 2026-11-01 14:40 CST: "no. success is that i build it so good they share it, despite the request not to share it")
Brian: "no. success is that i build it so good they share it, despite the request not to share it"

---

### bridge-cap-2121: V100 PRIORITY RAISED BY THE B70 SPIKE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2121 via rulings_bridge:capture-2121; Ruling-audit flag: V100 PRIORITY RAISED BY THE B70 SPIKE (Brian, 2026-10-28 08:44 CDT: "this makes 

**Decision:** V100 PRIORITY RAISED BY THE B70 SPIKE
Brian: "this makes it more important to buy some V100"

---

### bridge-cap-2120: The synthesis leg Brian ordered ("gamma needs to be working on it" + the everything-dumps doctrine) EXISTS and is proven
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2120 via rulings_bridge:capture-2120; Ruling-audit flag: The synthesis leg Brian ordered ("gamma needs to be working on it" + the everyth

**Decision:** The synthesis leg Brian ordered ("gamma needs to be working on it" + the everything-dumps doctrine) EXISTS and is proven
Brian: "gamma needs to be working on it"

---

### bridge-cap-2119: Brian, verbatim: "chat agents should dump dump dump. intel workers dump. everything dumps. the ecosystem manages the rest from there." Producers NEVER filter, curate, or hold back at the source
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2119 via rulings_bridge:capture-2119; Ruling-audit flag: Brian, verbatim: "chat agents should dump dump dump. intel workers dump. everyth

**Decision:** Brian, verbatim: "chat agents should dump dump dump. intel workers dump. everything dumps. the ecosystem manages the rest from there." Producers NEVER filter, curate, or hold back at the source
Brian: "chat agents should dump dump dump. intel workers dump. everything dumps. the ecosystem manages the rest from there. | deserves"

---

### bridge-cap-2118: FLEET CENSUS (measured live on alpha, ~/workspace/builds/fleet-code-reduction-dig-2026-11-13.md)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2118 via rulings_bridge:capture-2118; Ruling-audit flag: FLEET CENSUS (measured live on alpha, ~/workspace/builds/fleet-code-reduction-di

**Decision:** FLEET CENSUS (measured live on alpha, ~/workspace/builds/fleet-code-reduction-dig-2026-11-13.md)
Brian: "keep the checker, drop the table"

---

### bridge-cap-2117: DL380 BACKUP HOST — RESEARCHED, NOT RULED (2026-11-13, Brian asked "get a DL 380 going for backups... investigate")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2117 via rulings_bridge:capture-2117; Ruling-audit flag: DL380 BACKUP HOST — RESEARCHED, NOT RULED (2026-11-13, Brian asked "get a DL 380

**Decision:** DL380 BACKUP HOST — RESEARCHED, NOT RULED (2026-11-13, Brian asked "get a DL 380 going for backups... investigate")
Brian: "get a DL 380 going for backups... investigate"

---

### bridge-cap-2116: ALPHA DISK CLEANUP EXECUTED (Brian's directive 2026-11-13 13:44 CST "do cleanups... conserve as much as possible"; full report ~/workspace/builds/alpha-disk-cleanup-2026-11-13/REPORT.md)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2116 via rulings_bridge:capture-2116; Ruling-audit flag: ALPHA DISK CLEANUP EXECUTED (Brian's directive 2026-11-13 13:44 CST "do cleanups

**Decision:** ALPHA DISK CLEANUP EXECUTED (Brian's directive 2026-11-13 13:44 CST "do cleanups... conserve as much as possible"; full report ~/workspace/builds/alpha-disk-cleanup-2026-11-13/REPORT.md)
Brian: "do cleanups... conserve as much as possible | nothing was deleted"

---

### bridge-cap-2114: EVERY ARTICLE HAS A JOB: SELL OR DRAW
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2114 via rulings_bridge:capture-2114; Ruling-audit flag: EVERY ARTICLE HAS A JOB: SELL OR DRAW (Brian, 2026-10-29 15:51 CDT: "some of the

**Decision:** EVERY ARTICLE HAS A JOB: SELL OR DRAW
Brian: "some of the blog articles need to sell sell sell sell.... other articles are there to draw the seo traffic | A Chatbot Talks. This System Works. | The Memory Problem I Actually Solved | The Office Manager and the Boardroom"

---

### bridge-cap-2113: THE REFERRAL LADDER + DEEPER GATE (Brian's design, 2026-10-29 18:36–18:51 CDT; full spec in ~/workspace/builds/github-makeover/site-formats-template-v1.md)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2113 via rulings_bridge:capture-2113; Ruling-audit flag: THE REFERRAL LADDER + DEEPER GATE (Brian's design, 2026-10-29 18:36–18:51 CDT; f

**Decision:** THE REFERRAL LADDER + DEEPER GATE (Brian's design, 2026-10-29 18:36–18:51 CDT; full spec in ~/workspace/builds/github-makeover/site-formats-template-v1.md)
Brian: "I want it | really knocks it home | we give them the best we have in return | have you ever filled the context window and the agent started forgetting things… that happened to me | memory wow | you will hit this wall | holy shit, that's what BRIAN told me would happen."

---

### bridge-cap-2112: COMPARISON HUB PATTERN RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2112 via rulings_bridge:capture-2112; Ruling-audit flag: COMPARISON HUB PATTERN RULED (Brian, 2026-10-29 16:13 CDT, on the plain-language

**Decision:** COMPARISON HUB PATTERN RULED
Brian: "click here | do this for all | Add all three | Why Not Just Use ChatGPT? | AI employees | Bots can hand tasks between them | How SuccessBrian OS Compares: The Plain Guide to the Alternatives | this is a competitive product to successbrian os | AI employee"

---

### bridge-cap-2111: WIX HOMEPAGE — FEATURED ARTICLES SECTION + HEADLINE FIX (Brian's order 2026-10-29 08:32 CDT, in this side chat; edit ran 8:34–11:38 AM CDT, published + verified live at 1920px, and re-verified by Muse's own live fetch)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2111 via rulings_bridge:capture-2111; Ruling-audit flag: WIX HOMEPAGE — FEATURED ARTICLES SECTION + HEADLINE FIX (Brian's order 2026-10-2

**Decision:** WIX HOMEPAGE — FEATURED ARTICLES SECTION + HEADLINE FIX (Brian's order 2026-10-29 08:32 CDT, in this side chat; edit ran 8:34–11:38 AM CDT, published + verified live at 1920px, and re-verified by Muse's own live fetch)
Brian: "Your life is chaos. Your system shouldn't be. | Everything you run lives in your head. | FROM THE BLOG | Start with the stories behind the system | Read more → | A Chatbot Talks. This System Works. | Ordinary chatbots wait for you to ask. This system doesn't wait — it's a 24/7 multi-agent system working around the clock for you: follow-ups handled, posts posted, problems fixed while you sleep. You wake up to work already done. | The Memory Problem I Actually Solved | The Office Manager and the Boardroom: How My System Vets Its Own Information | Explore All the Articles | SuccessBrian OS | SuccessBri/an OS"

---

### bridge-cap-2110: WIX HOMEPAGE — MARKUP UPDATE STATE (2026-10-25, three browser passes 11:54 AM–3:44 PM CDT, all published on https://aiprofits2025.wixsite.com/successbrian-os; brief ~/workspace/builds/github-makeover/homepage-update-2026-10-25-markup.md)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2110 via rulings_bridge:capture-2110; Ruling-audit flag: WIX HOMEPAGE — MARKUP UPDATE STATE (2026-10-25, three browser passes 11:54 AM–3:

**Decision:** WIX HOMEPAGE — MARKUP UPDATE STATE (2026-10-25, three browser passes 11:54 AM–3:44 PM CDT, all published on https://aiprofits2025.wixsite.com/successbrian-os; brief ~/workspace/builds/github-makeover/homepage-update-2026-10-25-markup.md)
Brian: "Talk to us on WhatsApp | Available FREE on GitHub | A chatbot talks. This system works. | Blog | black void | SuccessBrian OS | tell an actual story | YOU LIVE YOUR LIFE. IT DOES THE WORK. | Pause Slideshow"

---

### bridge-cap-2109: WHO SUCCESSBRIAN-OS IS FOR
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2109 via rulings_bridge:capture-2109; Ruling-audit flag: WHO SUCCESSBRIAN-OS IS FOR (Brian, 2026-10-24; PM decision id 112)

**Decision:** WHO SUCCESSBRIAN-OS IS FOR
Brian: "we are NOT talking about who Brian is for | Who is this for | people.people"

---

### bridge-cap-2108: CONSOLIDATED ECOSYSTEM PICTURE (2026-10-25 21:22 CDT, at Brian's ask: "research what i've already said and make sure the ecosystem is clear on it")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2108 via rulings_bridge:capture-2108; Ruling-audit flag: CONSOLIDATED ECOSYSTEM PICTURE (2026-10-25 21:22 CDT, at Brian's ask: "research 

**Decision:** CONSOLIDATED ECOSYSTEM PICTURE (2026-10-25 21:22 CDT, at Brian's ask: "research what i've already said and make sure the ecosystem is clear on it")
Brian: "research what i've already said and make sure the ecosystem is clear on it"

---

### bridge-cap-2107: APPROVAL SCOPE — ROUTE IS NOT A SEND (Brian's correction, 2026-10-22: "I didn't say send anything slow down")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2107 via rulings_bridge:capture-2107; Ruling-audit flag: APPROVAL SCOPE — ROUTE IS NOT A SEND (Brian's correction, 2026-10-22: "I didn't 

**Decision:** APPROVAL SCOPE — ROUTE IS NOT A SEND (Brian's correction, 2026-10-22: "I didn't say send anything slow down")
Brian: "I didn't say send anything slow down | we need this | we likely need that configure to order | send it | contact them | do it | we need this | anythingllm, postgresql, dealsdesk... that's where we document things | mlm"

---

### bridge-cap-2106: WAVE 2 DESIGN RULING
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2106 via rulings_bridge:capture-2106; Ruling-audit flag: WAVE 2 DESIGN RULING (Brian, 2026-10-24 01:59 CDT, verbatim fragments: "keep son

**Decision:** WAVE 2 DESIGN RULING
Brian: "keep sonic up . cfo used it... Morpheus keeps writing decisions and gets way ahead... wsve 2 works all day | shut Sonic down for the board"

---

### bridge-cap-2105: B70 WATCH CREATED + V100 PRIORITY RAISED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2105 via rulings_bridge:capture-2105; Ruling-audit flag: B70 WATCH CREATED + V100 PRIORITY RAISED (Brian, 2026-10-28 08:43 CDT)

**Decision:** B70 WATCH CREATED + V100 PRIORITY RAISED
Brian: "this makes it more important to buy some V100 | i can't afford them now"

---

### bridge-cap-2104: M40 DUAL-UNIT BUY RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2104 via rulings_bridge:capture-2104; Ruling-audit flag: M40 DUAL-UNIT BUY RULED (Brian, 2026-10-28 07:40 CDT: "we will buy one more m40 

**Decision:** M40 DUAL-UNIT BUY RULED
Brian: "we will buy one more m40 so we have one dual unit | I have one"

---

### bridge-cap-2103: READER PICKER — RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2103 via rulings_bridge:capture-2103; Ruling-audit flag: READER PICKER — RULED (Brian, 2026-10-25 10:20 CDT: "the clerk decides the four 

**Decision:** READER PICKER — RULED
Brian: "the clerk decides the four to seven for each packet | to seven | is that the best choice?"

---

### bridge-cap-2102: CONFIRMED model identities from Brian's own SuccessBrian OS code/docs on k11-alpha (read 2026-10-20)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2102 via rulings_bridge:capture-2102; Ruling-audit flag: CONFIRMED model identities from Brian's own SuccessBrian OS code/docs on k11-alp

**Decision:** CONFIRMED model identities from Brian's own SuccessBrian OS code/docs on k11-alpha (read 2026-10-20)
Brian: "Brian named it Sonic | sonic is q6. do not talk about Q4 for it | we q8 the kv cache | we need to build low cost dual v100 systems to run lots of sonic | low cost | we likely need that configure to order then. can we direct relationship with them | I didn't say send anything slow down | meghan"

---

### bridge-cap-2101: ALWAYS-ASK PAIR + CLERK PACKET RESEARCH + DEDUPE — RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2101 via rulings_bridge:capture-2101; Ruling-audit flag: ALWAYS-ASK PAIR + CLERK PACKET RESEARCH + DEDUPE — RULED (Brian, 2026-10-25 10:1

**Decision:** ALWAYS-ASK PAIR + CLERK PACKET RESEARCH + DEDUPE — RULED
Brian: "yes -- the clerk should do research when creating packets; and also make sure there aren't duplicates | has this been decided before? | what standing rules touch this?"

---

### bridge-cap-2100: ROLODEX FEATURE BUILT + FIRST PIPELINE = MUSE REFERRAL (Brian's order, 2026-11-09: "I need the rollofex feature of successbrian os working..
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2100 via rulings_bridge:capture-2100; Ruling-audit flag: ROLODEX FEATURE BUILT + FIRST PIPELINE = MUSE REFERRAL (Brian's order, 2026-11-0

**Decision:** ROLODEX FEATURE BUILT + FIRST PIPELINE = MUSE REFERRAL (Brian's order, 2026-11-09: "I need the rollofex feature of successbrian os working..
Brian: "I need the rollofex feature of successbrian os working... dog food through us the muse agent... referral. I can refer 28 more people. let's find the 40 best prospects... I do have a second muse I may be able to refer another 30... after we build the rollofex, this is a repeatable system for future pipelines and promotions | may"

---

### bridge-cap-2099: AEGEAN VEDA FLO — POTENTIAL PREMIUM SKIN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2099 via rulings_bridge:capture-2099; Ruling-audit flag: AEGEAN VEDA FLO — POTENTIAL PREMIUM SKIN (Brian, 2026-10-21, his word "potential

**Decision:** AEGEAN VEDA FLO — POTENTIAL PREMIUM SKIN
Brian: "potentially | either way they get Got Backup | My main focus for TrafficStreemz is an 'under $100k' angle -- with AegeanVedaFlow being an 'over $100k angle', but Got Backup is in both | campaigns desk manages that | named by Brian as a potential AVF component; not yet researched"

---

### bridge-cap-2098: SBOS AUDIENCE THINKING
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2098 via rulings_bridge:capture-2098; Ruling-audit flag: SBOS AUDIENCE THINKING (Brian, 2026-10-25 — stated as thinking: "I'm thinking...

**Decision:** SBOS AUDIENCE THINKING
Brian: "I'm thinking... i probably need to... | at some point they may exceed what I can do and I work toward assisting them | over 100k they likely have a staff and need something more unique"

---

### bridge-cap-2097: AI ARENA MAP — AI PROFITS (Brian's directive, 2026-10-21)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2097 via rulings_bridge:capture-2097; Ruling-audit flag: AI ARENA MAP — AI PROFITS (Brian's directive, 2026-10-21)

**Decision:** AI ARENA MAP — AI PROFITS (Brian's directive, 2026-10-21)
Brian: "With AI Profits, I want to connect deep into the AI arena and find business contacts that want to hire vibe coders, ai applied engineers and similar roles."

---

### bridge-cap-2096: OLIABO HARVEST + CAMPAIGNSDESK MERGE (Brian's order, 2026-10-27)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2096 via rulings_bridge:capture-2096; Ruling-audit flag: OLIABO HARVEST + CAMPAIGNSDESK MERGE (Brian's order, 2026-10-27)

**Decision:** OLIABO HARVEST + CAMPAIGNSDESK MERGE (Brian's order, 2026-10-27)
Brian: "Oliabo — harvested details (2026-10-27) | did Tess Slagle reply? | confirmed/interested | Dream Big | Brian Lathe's AI Assistant"

---

### bridge-cap-2094: BLOG ARTICLE — THREE CONTINENTS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2094 via rulings_bridge:capture-2094; Ruling-audit flag: BLOG ARTICLE — THREE CONTINENTS (Brian, 2026-10-25 02:47 CDT: "this is a blog ar

**Decision:** BLOG ARTICLE — THREE CONTINENTS
Brian: "this is a blog article | Greg tells us to pick an AI that does the job — but I decided to diversify and run 3 families to spread out the judgement. | the only issue I see is I'm just starting it out"

---

### bridge-cap-2093: BOARD BALANCE — BRIAN'S TEST, CLARIFIED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2093 via rulings_bridge:capture-2093; Ruling-audit flag: BOARD BALANCE — BRIAN'S TEST, CLARIFIED (Brian, 2026-10-23 22:33–22:35 CDT)

**Decision:** BOARD BALANCE — BRIAN'S TEST, CLARIFIED
Brian: "four seats all ruling on say 100 issues"

---

### bridge-cap-2092: NOT KNOWING ≠ NOT (Brian's rule, 2026-10-23 20:46 CDT: "not knowing is not the same as not")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2092 via rulings_bridge:capture-2092; Ruling-audit flag: NOT KNOWING ≠ NOT (Brian's rule, 2026-10-23 20:46 CDT: "not knowing is not the s

**Decision:** NOT KNOWING ≠ NOT (Brian's rule, 2026-10-23 20:46 CDT: "not knowing is not the same as not")
Brian: "not knowing is not the same as not | David Foesch is NOT Rolodex David | not on record / not confirmed"

---

### bridge-cap-2091: BRIAN'S ENIVA HISTORY — NOT XANGO (Brian's correction, 2026-10-23 21:21 CDT)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2091 via rulings_bridge:capture-2091; Ruling-audit flag: BRIAN'S ENIVA HISTORY — NOT XANGO (Brian's correction, 2026-10-23 21:21 CDT)

**Decision:** BRIAN'S ENIVA HISTORY — NOT XANGO (Brian's correction, 2026-10-23 21:21 CDT)
Brian: "I was not with Xango. I was a too distributor in Eniva. Lidy was in my downline. | too | top,"

---

### bridge-cap-2090: GRAPH, NOT A TREE (Brian's correction, 2026-10-23 21:07 CDT: "graph not a tree")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2090 via rulings_bridge:capture-2090; Ruling-audit flag: GRAPH, NOT A TREE (Brian's correction, 2026-10-23 21:07 CDT: "graph not a tree")

**Decision:** GRAPH, NOT A TREE (Brian's correction, 2026-10-23 21:07 CDT: "graph not a tree")
Brian: "graph not a tree | Oliabo is important but doesn't define life | some edges will paint a complex picture"

---

### bridge-cap-2089: NO LARGE SOLID AUDIENCE YET — AUDIENCES MUST BE BUILT (Brian's correction, 2026-10-25 22:16 CDT: "I don't have a large solid audience yet. i need to start building all my audiences")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2089 via rulings_bridge:capture-2089; Ruling-audit flag: NO LARGE SOLID AUDIENCE YET — AUDIENCES MUST BE BUILT (Brian's correction, 2026-

**Decision:** NO LARGE SOLID AUDIENCE YET — AUDIENCES MUST BE BUILT (Brian's correction, 2026-10-25 22:16 CDT: "I don't have a large solid audience yet. i need to start building all my audiences")
Brian: "I don't have a large solid audience yet. i need to start building all my audiences | he has an audience"

---

### bridge-cap-2088: SKIN INCOME STREAMS ARE NETWORK MARKETING COMPANIES ONLY (Brian's correction, 2026-10-30 12:20 CDT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2088 via rulings_bridge:capture-2088; Ruling-audit flag: SKIN INCOME STREAMS ARE NETWORK MARKETING COMPANIES ONLY (Brian's correction, 20

**Decision:** SKIN INCOME STREAMS ARE NETWORK MARKETING COMPANIES ONLY (Brian's correction, 2026-10-30 12:20 CDT
Brian: "when we are evaluating income streams for the skins, it is ONLY network marketing companies, not my vibe coded projects (usually) or affiliate programs | (usually)"

---

### bridge-cap-2087: SECOND BRAIN — MUCH IMPROVED, MULTI-AGENTIC, ROADMAP ECOSYSTEM-WIDE → COMMUNITY
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2087 via rulings_bridge:capture-2087; Ruling-audit flag: SECOND BRAIN — MUCH IMPROVED, MULTI-AGENTIC, ROADMAP ECOSYSTEM-WIDE → COMMUNITY 

**Decision:** SECOND BRAIN — MUCH IMPROVED, MULTI-AGENTIC, ROADMAP ECOSYSTEM-WIDE → COMMUNITY
Brian: "The Memory Problem I Actually Solved. | nameable CEO agent | This is not the industry's version of a second brain | One brain. A whole crew of agents reading it. | The honest part — and where this goes next"

---

### bridge-cap-2086: IX IDENTIFIED AS OPEN SYSTEMS' TRAVERSE INSTALLERX (Brian sighting + live check, 2026-10-30 09:12–09:14 CDT)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2086 via rulings_bridge:capture-2086; Ruling-audit flag: IX IDENTIFIED AS OPEN SYSTEMS' TRAVERSE INSTALLERX (Brian sighting + live check,

**Decision:** IX IDENTIFIED AS OPEN SYSTEMS' TRAVERSE INSTALLERX (Brian sighting + live check, 2026-10-30 09:12–09:14 CDT)
Brian: "Traverse | InstallerX - Login | ©2026 Open Systems, Inc. | TRAVERSE - Login ©2022 Open Systems"

---

### bridge-cap-2085: CAMPAIGNSDESK SELLABLE VERSION — BRIAN'S PRICE: $697 PER SALE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2085 via rulings_bridge:capture-2085; Ruling-audit flag: CAMPAIGNSDESK SELLABLE VERSION — BRIAN'S PRICE: $697 PER SALE (Brian, 2026-10-29

**Decision:** CAMPAIGNSDESK SELLABLE VERSION — BRIAN'S PRICE: $697 PER SALE
Brian: "$697 | $697 runs 10 blogs?? should I cap it | could be network marketers, but they could be millionaires too... it will grow a life of its own"

---

### bridge-cap-2084: TONIGHT'S UPGRADE PROGRAM COMPLETE — INTEGRATIONS + ANALYTICS + CLERK + GITHUB FIX (Brian's order 2026-10-29 21:38 CDT; PM project sbos-upgrades-20261029; QA checks 341–344 all PASS; captures #600–#603)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2084 via rulings_bridge:capture-2084; Ruling-audit flag: TONIGHT'S UPGRADE PROGRAM COMPLETE — INTEGRATIONS + ANALYTICS + CLERK + GITHUB F

**Decision:** TONIGHT'S UPGRADE PROGRAM COMPLETE — INTEGRATIONS + ANALYTICS + CLERK + GITHUB FIX (Brian's order 2026-10-29 21:38 CDT; PM project sbos-upgrades-20261029; QA checks 341–344 all PASS; captures #600–#603)
Brian: "How SuccessBrian OS Compares: The Plain Guide to the Alternatives"

---

### bridge-cap-2083: 'JON' IDENTIFIED AS JOHN SCHERR
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2083 via rulings_bridge:capture-2083; Ruling-audit flag: 'JON' IDENTIFIED AS JOHN SCHERR (Brian, 2026-10-30 08:00 CDT)

**Decision:** 'JON' IDENTIFIED AS JOHN SCHERR
Brian: "in the org chart, Jeff reports to Erik | Moe | Senior Regional Manager, Compliance | directories silent | Flooring Production Manager for the Des Moines Market"

---

### bridge-cap-2082: SOCIAL INTELLIGENCE & ENGAGEMENT SYSTEM — SBOS CORE, NOT CAMPAIGNSDESK (Brian's ruling, 2026-10-31 02:58 CDT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2082 via rulings_bridge:capture-2082; Ruling-audit flag: SOCIAL INTELLIGENCE & ENGAGEMENT SYSTEM — SBOS CORE, NOT CAMPAIGNSDESK (Brian's 

**Decision:** SOCIAL INTELLIGENCE & ENGAGEMENT SYSTEM — SBOS CORE, NOT CAMPAIGNSDESK (Brian's ruling, 2026-10-31 02:58 CDT
Brian: "a social media wide intelligence engagement system should exist in successbrian os core"

---

### bridge-cap-2081: MOUNTAIN NORTH RESEARCH — CONSOLIDATED (Brian's order, 2026-10-30 11:29 CDT; captures #658 + #659; QA check 354)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2081 via rulings_bridge:capture-2081; Ruling-audit flag: MOUNTAIN NORTH RESEARCH — CONSOLIDATED (Brian's order, 2026-10-30 11:29 CDT; cap

**Decision:** MOUNTAIN NORTH RESEARCH — CONSOLIDATED (Brian's order, 2026-10-30 11:29 CDT; captures #658 + #659; QA check 354)
Brian: "live weekly research feed"

---

### bridge-cap-2080: RUNNING IS THE BAR, NOT SPEED — SPENCER'S SPEED-GRADING IS A TAINT, NOT BRIAN'S WISH (Brian's correction, 2026-11-04 00:37 CST, verbatim in substance: "I am NOT worried about speed
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2080 via rulings_bridge:capture-2080; Ruling-audit flag: RUNNING IS THE BAR, NOT SPEED — SPENCER'S SPEED-GRADING IS A TAINT, NOT BRIAN'S 

**Decision:** RUNNING IS THE BAR, NOT SPEED — SPENCER'S SPEED-GRADING IS A TAINT, NOT BRIAN'S WISH (Brian's correction, 2026-11-04 00:37 CST, verbatim in substance: "I am NOT worried about speed
Brian: "I am NOT worried about speed. I'm worried about things running... This is your fucking taint on my ecosystem, and not my wishes — be very fucking clear on that. | genuinely done if near 1.00 | if I say a build is a spec, that is what we try to get a build to be — doesn't mean that is a minimum for the ecosystem"

---

### bridge-cap-2079: BRIAN'S PHARMACIST IS DR. WHITNEY SIMONS, SHAKOPEE VA CLINIC (identified in stages 2026-11-07
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2079 via rulings_bridge:capture-2079; Ruling-audit flag: BRIAN'S PHARMACIST IS DR. WHITNEY SIMONS, SHAKOPEE VA CLINIC (identified in stag

**Decision:** BRIAN'S PHARMACIST IS DR. WHITNEY SIMONS, SHAKOPEE VA CLINIC (identified in stages 2026-11-07
Brian: "that's her"

---

### bridge-cap-2078: CREW 2 HOURS ARE NOW 07:00-15:30 EVERY CREW 2 DAY (Brian's correction, 2026-11-11 04:43 CST: "I work 7 to 3:30 every day now")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2078 via rulings_bridge:capture-2078; Ruling-audit flag: CREW 2 HOURS ARE NOW 07:00-15:30 EVERY CREW 2 DAY (Brian's correction, 2026-11-1

**Decision:** CREW 2 HOURS ARE NOW 07:00-15:30 EVERY CREW 2 DAY (Brian's correction, 2026-11-11 04:43 CST: "I work 7 to 3:30 every day now")
Brian: "I work 7 to 3:30 every day now | every day"

---

### bridge-cap-2077: THE 95% RULE — AN INITIAL DIRECTIVE IS THE GO FOR ITS SURE STEPS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2077 via rulings_bridge:capture-2077; Ruling-audit flag: THE 95% RULE — AN INITIAL DIRECTIVE IS THE GO FOR ITS SURE STEPS (Brian, 2026-11

**Decision:** THE 95% RULE — AN INITIAL DIRECTIVE IS THE GO FOR ITS SURE STEPS
Brian: "do not wait for my GO. when I initially tell you something, you do things you are 95% sure of... fix yourself to do this always"

---

### bridge-cap-2076: THE DELIBERATION FLOW — RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2076 via rulings_bridge:capture-2076; Ruling-audit flag: THE DELIBERATION FLOW — RULED (Brian, 2026-11-12 22:10 CST: "I still want to use

**Decision:** THE DELIBERATION FLOW — RULED
Brian: "I still want to use penny/morpheus as the main workers.. but code a loop/flow so that they run an initial low thinking pass, ... then a planning model digs through and finds the intel that needs a deeper think | build it and track it | 0 deep selected | can't it just sit in a queue and wait as long as it takes? | when you are trying to figure out what to do, take a look at my previous wishes related to the matter | triage in flow"

---

### bridge-cap-2075: SCALABLE SPILLOVER CLUSTER — PUBLISHED LIVE (Brian's order 2026-11-15 02:48 CST: "put the articles on the blog")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2075 via rulings_bridge:capture-2075; Ruling-audit flag: SCALABLE SPILLOVER CLUSTER — PUBLISHED LIVE (Brian's order 2026-11-15 02:48 CST:

**Decision:** SCALABLE SPILLOVER CLUSTER — PUBLISHED LIVE (Brian's order 2026-11-15 02:48 CST: "put the articles on the blog")
Brian: "put the articles on the blog | DRAFTS ONLY / NOT published | Too Small? | below"

---

### bridge-cap-2074: BLOG CANDIDATE ENGINE — BUILT + VERIFIED LIVE (Brian's directive 2026-11-12 20:24 CST + Amendments #1–#8 the same night; Spencer re-ran selftest + grade independently 21:03 CST)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2074 via rulings_bridge:capture-2074; Ruling-audit flag: BLOG CANDIDATE ENGINE — BUILT + VERIFIED LIVE (Brian's directive 2026-11-12 20:2

**Decision:** BLOG CANDIDATE ENGINE — BUILT + VERIFIED LIVE (Brian's directive 2026-11-12 20:24 CST + Amendments #1–#8 the same night; Spencer re-ran selftest + grade independently 21:03 CST)
Brian: "drop my proposal... i didn't say that | founders and solo operators who are their own board, | founders who have a board or are taking one on | do we have ongoing content to drive the future of this blog? i think that should be an important thing as to whether something is a BLOG or its a section of a related audience blog | substack can get everything — but we're researching actual unique blogs here | it could live on the Substack | substack is a major piece of a bigger marketing flow... substack is a named and existing marketing asset. it's never an 'option' or 'alternative', it already exists and needs to be part of that flow | all articles go into substack's planner — and substack's plan"

---

### bridge-cap-2073: THE TRAJECTORY — EXECUTION MIGRATES TO THE ECOSYSTEM
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2073 via rulings_bridge:capture-2073; Ruling-audit flag: THE TRAJECTORY — EXECUTION MIGRATES TO THE ECOSYSTEM (Brian, 2026-11-12 23:43 CS

**Decision:** THE TRAJECTORY — EXECUTION MIGRATES TO THE ECOSYSTEM
Brian: "successbrian os and the ecosystem need to keep doing more and more and more and my paid cloud agents do less and less and less and simply help me plan and oversee the big things going forward — eventually my chats just become writes to the correct tables and queues"

---

### bridge-cap-2072: VIKTOR RULED A COMPETITOR TO SUCCESSBRIAN OS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2072 via rulings_bridge:capture-2072; Ruling-audit flag: VIKTOR RULED A COMPETITOR TO SUCCESSBRIAN OS (Brian, 2026-11-13: "this is a comp

**Decision:** VIKTOR RULED A COMPETITOR TO SUCCESSBRIAN OS
Brian: "this is a competitive product to successbrian os | SuccessBrian OS vs Viktor"

---

### bridge-cap-2071: BRAVO'S DUAL SEATS + GLM 5.3'S ROLE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2071 via rulings_bridge:capture-2071; Ruling-audit flag: BRAVO'S DUAL SEATS + GLM 5.3'S ROLE (Brian, 2026-11-12 23:33 CST: "bravo is GLM 

**Decision:** BRAVO'S DUAL SEATS + GLM 5.3'S ROLE
Brian: "bravo is GLM 5.3 and also image generation | our ecosystem is using GLM 5.3 as a supporting tool"

---

### bridge-cap-2070: BRIAN'S EVENT RULINGS (2026-11-13 evening, one-at-a-time walkthrough)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2070 via rulings_bridge:capture-2070; Ruling-audit flag: BRIAN'S EVENT RULINGS (2026-11-13 evening, one-at-a-time walkthrough)

**Decision:** BRIAN'S EVENT RULINGS (2026-11-13 evening, one-at-a-time walkthrough)
Brian: "not interested in autographs, drop them"

---

### bridge-cap-2069: BRIAN'S EVENT INTERESTS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2069 via rulings_bridge:capture-2069; Ruling-audit flag: BRIAN'S EVENT INTERESTS (Brian, 2026-11-13 19:13 CST)

**Decision:** BRIAN'S EVENT INTERESTS
Brian: "not interested — drop them"

---

### bridge-cap-2068: GLM 5.3'S ROLE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2068 via rulings_bridge:capture-2068; Ruling-audit flag: GLM 5.3'S ROLE (Brian, 2026-11-12 23:57 CST: "our ecosystem is using GLM 5.3 as 

**Decision:** GLM 5.3'S ROLE
Brian: "our ecosystem is using GLM 5.3 as a supporting tool"

---

### bridge-cap-2067: BRAVO'S SEATS EXTENDED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2067 via rulings_bridge:capture-2067; Ruling-audit flag: BRAVO'S SEATS EXTENDED (Brian, 2026-11-12 23:33 CST: "bravo is GLM 5.3 and also 

**Decision:** BRAVO'S SEATS EXTENDED
Brian: "bravo is GLM 5.3 and also image generation | road work | wave-2 life"

---

### bridge-cap-2066: IMAGE-RENDERING HOST — SPENCER'S ALPHA-FIRST PROPOSAL SUPERSEDED BY BRIAN'S RULE (2026-11-12 23:32 CST, tapped option + stated "Bravo first — the 96GB box")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2066 via rulings_bridge:capture-2066; Ruling-audit flag: IMAGE-RENDERING HOST — SPENCER'S ALPHA-FIRST PROPOSAL SUPERSEDED BY BRIAN'S RULE

**Decision:** IMAGE-RENDERING HOST — SPENCER'S ALPHA-FIRST PROPOSAL SUPERSEDED BY BRIAN'S RULE (2026-11-12 23:32 CST, tapped option + stated "Bravo first — the 96GB box")
Brian: "Bravo first — the 96GB box"

---

### bridge-cap-2065: BRIAN'S CORE THESIS STATED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2065 via rulings_bridge:capture-2065; Ruling-audit flag: BRIAN'S CORE THESIS STATED (Brian, 2026-11-12 20:40 CST: "most AI people are thi

**Decision:** BRIAN'S CORE THESIS STATED
Brian: "most AI people are thinking 'agents'... they hire agents to be the researcher, another agent to be this, another agent to be that. and i think that is highly 'simplified' thinking... what is really needed is an operating system like sbos with databases and code, crons... actual software that uses harnesses and grabs qualified models from anywhere and says, 'do this work now'... and routes that work through a repeatable process or harness. so instead of hiring agents, i'm hiring workflows or harnesses | hired. | Hire workflows, not agents."

---

### bridge-cap-2064: #8 LOCATION-INDEPENDENT SEATS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2064 via rulings_bridge:capture-2064; Ruling-audit flag: #8 LOCATION-INDEPENDENT SEATS (Brian, 20:38 CST: "we have a harness that guides 

**Decision:** #8 LOCATION-INDEPENDENT SEATS
Brian: "we have a harness that guides the work. the model itself can be on gamma at one moment, it can be on an xeon rack server at another moment... wherever that planner is sitting around, atlas grabs it and says, DO THIS | a seat, not a person — and not a place"

---

### bridge-cap-2063: #7 PLANNER GOAL ROTATION
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2063 via rulings_bridge:capture-2063; Ruling-audit flag: #7 PLANNER GOAL ROTATION (Brian, 20:36 CST: "whichever model is the main planner

**Decision:** #7 PLANNER GOAL ROTATION
Brian: "whichever model is the main planner... should loop through all of my goals... (as time allows)... so that over the course of several days everything is uniquely looked at.... and do work on it as required"

---

### bridge-cap-2062: #2 INFERENCE CAPACITY IS BUILDABLE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2062 via rulings_bridge:capture-2062; Ruling-audit flag: #2 INFERENCE CAPACITY IS BUILDABLE (Brian, 20:27 CST: "remember -- we can build 

**Decision:** #2 INFERENCE CAPACITY IS BUILDABLE
Brian: "remember -- we can build more inference machines -- we are never limited by just alpha"

---

### bridge-cap-2061: OVERDUE ITEMS GET RE-RESEARCHED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2061 via rulings_bridge:capture-2061; Ruling-audit flag: OVERDUE ITEMS GET RE-RESEARCHED (Brian, 19:41 CST: "as things get overdue we nee

**Decision:** OVERDUE ITEMS GET RE-RESEARCHED
Brian: "as things get overdue we need to research and find out the current relevance --- and build more data on what others wrote about them (if blogs)... and find ways to build our audience and sell more of what we sell"

---

### bridge-cap-2060: #3 OVERFLOW RUNS UPWARD
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2060 via rulings_bridge:capture-2060; Ruling-audit flag: #3 OVERFLOW RUNS UPWARD (Brian, 20:28 CST: "anything larger than morpheus can do

**Decision:** #3 OVERFLOW RUNS UPWARD
Brian: "anything larger than morpheus can do morpheus work if morpheus is backed up"

---

### bridge-cap-2059: SCATTER IN GENERAL IS THE FEEDSTOCK
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2059 via rulings_bridge:capture-2059; Ruling-audit flag: SCATTER IN GENERAL IS THE FEEDSTOCK (Brian, 19:19 CST: "scatter in general... ar

**Decision:** SCATTER IN GENERAL IS THE FEEDSTOCK
Brian: "scatter in general... are you starting to see the potentially wide range of all the scatter that happens in my mind and how I want to build blogs with it, monetize it, etc"

---

### bridge-cap-2058: SCATTER IN GENERAL IS THE FEEDSTOCK
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2058 via rulings_bridge:capture-2058; Ruling-audit flag: SCATTER IN GENERAL IS THE FEEDSTOCK (Brian, 19:19 CST: "scatter in general... ar

**Decision:** SCATTER IN GENERAL IS THE FEEDSTOCK
Brian: "scatter in general... are you starting to see the potentially wide range of all the scatter that happens in my mind and how I want to build blogs with it, monetize it, etc"

---

### bridge-cap-2057: REAP 150B ON GAMMA = OUR LOCAL CODING TOOL THERE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2057 via rulings_bridge:capture-2057; Ruling-audit flag: REAP 150B ON GAMMA = OUR LOCAL CODING TOOL THERE (Brian, 2026-11-11 03:09 CST: "

**Decision:** REAP 150B ON GAMMA = OUR LOCAL CODING TOOL THERE
Brian: "i believe Reap 150B on Gamma should be our local coding tool there, that builds and improves the code and coding systems on gamma | until the coding phase"

---

### bridge-cap-2056: SBOS BLOG IS THE HOME — RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2056 via rulings_bridge:capture-2056; Ruling-audit flag: SBOS BLOG IS THE HOME — RULED (Brian, 2026-11-11 02:59 CST, same side chat: "the

**Decision:** SBOS BLOG IS THE HOME — RULED
Brian: "these blog articles can go into the successbrian os blog"

---

### bridge-cap-2055: BRIAN DELEGATED THE GAMMA ROAD REPAIR — "YOU DO IT, DON'T ASK ME"
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2055 via rulings_bridge:capture-2055; Ruling-audit flag: BRIAN DELEGATED THE GAMMA ROAD REPAIR — "YOU DO IT, DON'T ASK ME" (Brian, 2026-1

**Decision:** BRIAN DELEGATED THE GAMMA ROAD REPAIR — "YOU DO IT, DON'T ASK ME"
Brian: "YOU DO IT, DON'T ASK ME | spencer, this is all way above my head"

---

### bridge-cap-2054: MAKE AGENTS SMARTLY, NOT IN BULK
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2054 via rulings_bridge:capture-2054; Ruling-audit flag: MAKE AGENTS SMARTLY, NOT IN BULK (Brian, 2026-11-10 ~02:47 CST, in this Instantl

**Decision:** MAKE AGENTS SMARTLY, NOT IN BULK
Brian: "but I should SMARTLY make agents"

---

### bridge-cap-2053: MEASURE GAMMA ON QUALITY, NOT JUST WORK DONE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2053 via rulings_bridge:capture-2053; Ruling-audit flag: MEASURE GAMMA ON QUALITY, NOT JUST WORK DONE (Brian, 2026-11-10 02:56 CST, in th

**Decision:** MEASURE GAMMA ON QUALITY, NOT JUST WORK DONE
Brian: "yes, we need quality work, not just work"

---

### bridge-cap-2052: BUILD THE HORIZON LAYER INTO SUCCESSBRIAN OS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2052 via rulings_bridge:capture-2052; Ruling-audit flag: BUILD THE HORIZON LAYER INTO SUCCESSBRIAN OS (Brian, 2026-11-09 23:29 CST, verba

**Decision:** BUILD THE HORIZON LAYER INTO SUCCESSBRIAN OS
Brian: "build tools/systems/code into successbrian os that allow you to more easily and efficiently do these things | These things | accumulating | no cap set | no limit"

---

### bridge-cap-2051: LOCAL BRAIN CALENDAR WINDOW = 45 DAYS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2051 via rulings_bridge:capture-2051; Ruling-audit flag: LOCAL BRAIN CALENDAR WINDOW = 45 DAYS (Brian, 2026-11-05 00:38 CST: "you need 45

**Decision:** LOCAL BRAIN CALENDAR WINDOW = 45 DAYS
Brian: "you need 45 days of calendar"

---

### bridge-cap-2050: LOCAL BRAIN MEMBERSHIP DOCTRINE — TIGHT AND FREQUENCY-SHAPED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2050 via rulings_bridge:capture-2050; Ruling-audit flag: LOCAL BRAIN MEMBERSHIP DOCTRINE — TIGHT AND FREQUENCY-SHAPED (Brian, 2026-11-05 

**Decision:** LOCAL BRAIN MEMBERSHIP DOCTRINE — TIGHT AND FREQUENCY-SHAPED
Brian: "data living longer in the ecosystem is ok. things in your local brain need to be tighter -- and more focused on things we chat about frequently"

---

### bridge-cap-2049: ASK DISCIPLINE — RESEARCH FIRST, THEN ONE BY ONE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2049 via rulings_bridge:capture-2049; Ruling-audit flag: ASK DISCIPLINE — RESEARCH FIRST, THEN ONE BY ONE (Brian, 2026-11-09 22:30 CST, v

**Decision:** ASK DISCIPLINE — RESEARCH FIRST, THEN ONE BY ONE
Brian: "ask me questions one by one if you're confused by anything. do research in my ecosystem to find answers, before you ask questions | too confusing | too complex"

---

### bridge-cap-2048: SPENCER ECOSYSTEM REVIEW PASS — ORDERED AND SET UP (Brian's order 2026-11-09 ~23:04 CST, verbatim in substance: "on a regular basis, you help me decide..
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2048 via rulings_bridge:capture-2048; Ruling-audit flag: SPENCER ECOSYSTEM REVIEW PASS — ORDERED AND SET UP (Brian's order 2026-11-09 ~23

**Decision:** SPENCER ECOSYSTEM REVIEW PASS — ORDERED AND SET UP (Brian's order 2026-11-09 ~23:04 CST, verbatim in substance: "on a regular basis, you help me decide..
Brian: "on a regular basis, you help me decide... i want you to look over the ecosystem; find things it's doing well, find things it's not doing well. look for improvements, look for things it can do better, look for things it can do more efficiently... look for gaps to improve the automation | 2x a day"

---

### bridge-cap-2047: FIX ALL LEAKS — CLERK → ANYTHINGLLM FILING FLOW
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2047 via rulings_bridge:capture-2047; Ruling-audit flag: FIX ALL LEAKS — CLERK → ANYTHINGLLM FILING FLOW (Brian, 2026-11-09 22:54 CST, ve

**Decision:** FIX ALL LEAKS — CLERK → ANYTHINGLLM FILING FLOW
Brian: "fix all leaks ... did you really have to ask me this ? | find an issue → immediately research and repair"

---

### bridge-cap-2046: ONE SOLID FLOW — THE CLERK IS PART OF SUCCESSBRIAN OS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2046 via rulings_bridge:capture-2046; Ruling-audit flag: ONE SOLID FLOW — THE CLERK IS PART OF SUCCESSBRIAN OS (Brian, 2026-11-09 22:45 C

**Decision:** ONE SOLID FLOW — THE CLERK IS PART OF SUCCESSBRIAN OS
Brian: "in my opinion, \ | is really part of successbrian os ... this whole system works together and must be one solid flow | harness beside the clerk / desks plug into a module"

---

### bridge-cap-2045: INTEL HARNESS — NAME + PLACEMENT RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2045 via rulings_bridge:capture-2045; Ruling-audit flag: INTEL HARNESS — NAME + PLACEMENT RULED (Brian, 2026-11-09 22:44 CST, verbatim: "

**Decision:** INTEL HARNESS — NAME + PLACEMENT RULED
Brian: "the questions and planning we just did, I want build into successbrian os --- kind of like an intel harness (if that makes sense) | successbrian os is a HARNESS that manages your interactions with me"

---

### bridge-cap-2044: PRICES GO INTO POSTGRES, NOT ANYTHINGLLM — RESTATED BY BRIAN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2044 via rulings_bridge:capture-2044; Ruling-audit flag: PRICES GO INTO POSTGRES, NOT ANYTHINGLLM — RESTATED BY BRIAN (Brian, 2026-11-09 

**Decision:** PRICES GO INTO POSTGRES, NOT ANYTHINGLLM — RESTATED BY BRIAN
Brian: "prices go into postgresl, not anythingllm | checked November 2026"

---

### bridge-cap-2043: P40 FLIP LOGIC — BRIAN RULED: KILL IT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2043 via rulings_bridge:capture-2043; Ruling-audit flag: P40 FLIP LOGIC — BRIAN RULED: KILL IT (Brian, 2026-11-09 22:29 CST, verbatim: "k

**Decision:** P40 FLIP LOGIC — BRIAN RULED: KILL IT
Brian: "kill that flip logic | ruling still pending at flush"

---

### bridge-cap-2042: SECOND ARTICLE ORDERED — COLIBRI / WHY IT'S SP3-SHAPED, SAME BLOG
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2042 via rulings_bridge:capture-2042; Ruling-audit flag: SECOND ARTICLE ORDERED — COLIBRI / WHY IT'S SP3-SHAPED, SAME BLOG (Brian, 2026-1

**Decision:** SECOND ARTICLE ORDERED — COLIBRI / WHY IT'S SP3-SHAPED, SAME BLOG
Brian: "we need to do a colibri article and explain why it's sp3 shaped (for the same blog) ... let's plan out that article | Colibri Is SP3-Shaped — Here's Why | colibri is better with single cpu boards than dual,"

---

### bridge-cap-2041: HEARTBEATS WAKE THE AGENT EVERY TICK
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2041 via rulings_bridge:capture-2041; Ruling-audit flag: HEARTBEATS WAKE THE AGENT EVERY TICK (Brian, 2026-11-08 10:34 CST: "i do want th

**Decision:** HEARTBEATS WAKE THE AGENT EVERY TICK
Brian: "i do want the agent woken up to analyze and do work every heartbeat --- but the crons can also fire workers if only a worker is needed"

---

### bridge-cap-2040: DECIDER LOOP — FIRST-FREE REVIEW
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2040 via rulings_bridge:capture-2040; Ruling-audit flag: DECIDER LOOP — FIRST-FREE REVIEW (Brian, 2026-11-08 10:06 CST: "either altair or

**Decision:** DECIDER LOOP — FIRST-FREE REVIEW
Brian: "either altair or meghan can check it; based on when all tasks finish .... either can start, either can review | keep the packages"

---

### bridge-cap-2039: DECIDER LOOP — MEGHAN IDENTIFIED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2039 via rulings_bridge:capture-2039; Ruling-audit flag: DECIDER LOOP — MEGHAN IDENTIFIED (Brian, 2026-11-08 10:04 CST)

**Decision:** DECIDER LOOP — MEGHAN IDENTIFIED
Brian: "our CEO currently on k11 alpha"

---

### bridge-cap-2038: LOCAL BRAIN CALENDAR WINDOW = 45 DAYS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2038 via rulings_bridge:capture-2038; Ruling-audit flag: LOCAL BRAIN CALENDAR WINDOW = 45 DAYS (Brian, 2026-11-05 ~00:38 CST: "you need 4

**Decision:** LOCAL BRAIN CALENDAR WINDOW = 45 DAYS
Brian: "you need 45 days of calendar"

---

### bridge-cap-2036: STOP ASSUMING — READ THE ECOSYSTEM FIRST
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2036 via rulings_bridge:capture-2036; Ruling-audit flag: STOP ASSUMING — READ THE ECOSYSTEM FIRST (Brian, 2026-11-05 ~00:09 CST, after th

**Decision:** STOP ASSUMING — READ THE ECOSYSTEM FIRST
Brian: "plans to go EVERY YEAR | Fridley home"

---

### bridge-cap-2035: REAL PRIORITY SYSTEM RULED — supersedes the proposal-only scope for engine queues
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2035 via rulings_bridge:capture-2035; Ruling-audit flag: REAL PRIORITY SYSTEM RULED — supersedes the proposal-only scope for engine queue

**Decision:** REAL PRIORITY SYSTEM RULED — supersedes the proposal-only scope for engine queues
Brian: "we need a real priority system across the ecosystem. things that need to be done hourly are done, then after that, things of highest priority worked on next; uncompleted items resorted by priority at the start of each new hour"

---

### bridge-cap-2034: LOCAL BRAIN MEMBERSHIP = FREQUENCY, NOT LONGEVITY
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2034 via rulings_bridge:capture-2034; Ruling-audit flag: LOCAL BRAIN MEMBERSHIP = FREQUENCY, NOT LONGEVITY (Brian, 2026-11-05 ~00:37 CST:

**Decision:** LOCAL BRAIN MEMBERSHIP = FREQUENCY, NOT LONGEVITY
Brian: "data living longer in the ecosystem is ok. things in your local brain need to be tighter — and more focused on things we chat about frequently"

---

### bridge-cap-2033: BRIAN: "I HAVE MORE THINGS TO PROMOTE THAN HE DOES" + THE PROMOTION COUNT GIVEN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2033 via rulings_bridge:capture-2033; Ruling-audit flag: BRIAN: "I HAVE MORE THINGS TO PROMOTE THAN HE DOES" + THE PROMOTION COUNT GIVEN 

**Decision:** BRIAN: "I HAVE MORE THINGS TO PROMOTE THAN HE DOES" + THE PROMOTION COUNT GIVEN
Brian: "I HAVE MORE THINGS TO PROMOTE THAN HE DOES"

---

### bridge-cap-2032: ANY ENGINE CAN CREATE JOBS FOR ANY OTHER ENGINE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2032 via rulings_bridge:capture-2032; Ruling-audit flag: ANY ENGINE CAN CREATE JOBS FOR ANY OTHER ENGINE (Brian, 2026-11-08 02:31 CST: "w

**Decision:** ANY ENGINE CAN CREATE JOBS FOR ANY OTHER ENGINE
Brian: "when reap 150B is utilized, as part of what it does, it can also create sonic, morpheus, and penny jobs (as well as jobs for other models)"

---

### bridge-cap-2031: SONIC CREATES JOBS FOR ALL ENGINES — QUEUE PATTERN GENERALIZED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2031 via rulings_bridge:capture-2031; Ruling-audit flag: SONIC CREATES JOBS FOR ALL ENGINES — QUEUE PATTERN GENERALIZED (Brian, 2026-11-0

**Decision:** SONIC CREATES JOBS FOR ALL ENGINES — QUEUE PATTERN GENERALIZED
Brian: "can we optimize the ecosystem for using sonic to create morpheus and penny jobs? and maybe also creating DeepSeek Reap 150B jobs too?"

---

### bridge-cap-2030: MORPHEUS SHOULD HANDLE MOST OF THE CLERK'S LOAD
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2030 via rulings_bridge:capture-2030; Ruling-audit flag: MORPHEUS SHOULD HANDLE MOST OF THE CLERK'S LOAD (Brian, 2026-11-08 02:15 CST: "i

**Decision:** MORPHEUS SHOULD HANDLE MOST OF THE CLERK'S LOAD
Brian: "ideally morpheus can handle most of this"

---

### bridge-cap-2029: LOCAL BRAIN MEMBERSHIP + CALENDAR WINDOW
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2029 via rulings_bridge:capture-2029; Ruling-audit flag: LOCAL BRAIN MEMBERSHIP + CALENDAR WINDOW (Brian, 2026-11-05 00:37–00:38 CST)

**Decision:** LOCAL BRAIN MEMBERSHIP + CALENDAR WINDOW
Brian: "data living longer in the ecosystem is ok. things in your local brain need to be tighter — and more focused on things we chat about frequently | you need 45 days of calendar"

---

### bridge-cap-2028: GAMMA SEQUENCE RULED + FLEET AS REPORTED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2028 via rulings_bridge:capture-2028; Ruling-audit flag: GAMMA SEQUENCE RULED + FLEET AS REPORTED (Brian, 2026-11-05 17:12 CST)

**Decision:** GAMMA SEQUENCE RULED + FLEET AS REPORTED
Brian: "alpha and morpheus to Gamma"

---

### bridge-cap-2027: RESIDENT AGENT INTEGRATION REQUIREMENT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2027 via rulings_bridge:capture-2027; Ruling-audit flag: RESIDENT AGENT INTEGRATION REQUIREMENT (Brian, 2026-11-04 19:55 CST)

**Decision:** RESIDENT AGENT INTEGRATION REQUIREMENT
Brian: "fully integrated into gamma and fully integrated into the ecosystem — especially successbrian os (alpha right now) — but able to grow to the rest of the ecosystem as the ecosystem grows. | alpha right now"

---

### bridge-cap-2026: REDIS: NOT NEEDED FOR GAMMA — SETTLED ON EVIDENCE (Brian's question "do we need redis?", 2026-11-04 19:42 CST; Spencer verified live same pass)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2026 via rulings_bridge:capture-2026; Ruling-audit flag: REDIS: NOT NEEDED FOR GAMMA — SETTLED ON EVIDENCE (Brian's question "do we need 

**Decision:** REDIS: NOT NEEDED FOR GAMMA — SETTLED ON EVIDENCE (Brian's question "do we need redis?", 2026-11-04 19:42 CST; Spencer verified live same pass)
Brian: "do we need redis? | redis | gamma → node-zero:6379 tunnel"

---

### bridge-cap-2024: THE ALTERNATE HEARTBEAT — GAMMA'S LOCAL SUPERVISOR, SPECIFIED BY BRIAN (2026-11-04 00:55 CST
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2024 via rulings_bridge:capture-2024; Ruling-audit flag: THE ALTERNATE HEARTBEAT — GAMMA'S LOCAL SUPERVISOR, SPECIFIED BY BRIAN (2026-11-

**Decision:** THE ALTERNATE HEARTBEAT — GAMMA'S LOCAL SUPERVISOR, SPECIFIED BY BRIAN (2026-11-04 00:55 CST
Brian: "an alternate heartbeat has to run on gamma with local models that maintains effective communication with alpha and keeps the tailscale going so that worker processes keep running | node agent"

---

### bridge-cap-2023: MEGHAN'S BRAIN IS A RENTED API — NO VALUE, NO HEARTBEAT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2023 via rulings_bridge:capture-2023; Ruling-audit flag: MEGHAN'S BRAIN IS A RENTED API — NO VALUE, NO HEARTBEAT (Brian, 2026-11-04 00:53

**Decision:** MEGHAN'S BRAIN IS A RENTED API — NO VALUE, NO HEARTBEAT
Brian: "but a rented api is her model — if that has no value, there is no heartbeat | Runs the SuccessBrian Ecosystem"

---

### bridge-cap-2022: SCOPE: WHAT BRIAN SAYS APPLIES TO THE ONE THING HE SAID IT ABOUT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2022 via rulings_bridge:capture-2022; Ruling-audit flag: SCOPE: WHAT BRIAN SAYS APPLIES TO THE ONE THING HE SAID IT ABOUT (Brian, 2026-11

**Decision:** SCOPE: WHAT BRIAN SAYS APPLIES TO THE ONE THING HE SAID IT ABOUT
Brian: "you very often take one thing I say and apply it to everything when things i say usually apply to that one thing only"

---

### bridge-cap-2021: GAMMA'S QUEUE = bus.events (2026-11-04 00:52 CST)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2021 via rulings_bridge:capture-2021; Ruling-audit flag: GAMMA'S QUEUE = bus.events (2026-11-04 00:52 CST)

**Decision:** GAMMA'S QUEUE = bus.events (2026-11-04 00:52 CST)
Brian: "you tell me | awaiting ruling"

---

### bridge-cap-2020: DON'T ASSUME ANYTHING — ASK ME; MY ACTUAL BUSINESS IS NOT YOUR STOCK TRAINING
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2020 via rulings_bridge:capture-2020; Ruling-audit flag: DON'T ASSUME ANYTHING — ASK ME; MY ACTUAL BUSINESS IS NOT YOUR STOCK TRAINING (B

**Decision:** DON'T ASSUME ANYTHING — ASK ME; MY ACTUAL BUSINESS IS NOT YOUR STOCK TRAINING
Brian: "don't assume anything, ask me | Are you a member or affiliate of GreatLife? | my actual business is different than your stock training | What is your actual business, in your words?"

---

### bridge-cap-2019: BRIAN'S RULING, 2026-11-02 16:04 CST: "people.companies = alive companies ..
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2019 via rulings_bridge:capture-2019; Ruling-audit flag: BRIAN'S RULING, 2026-11-02 16:04 CST: "people.companies = alive companies ..

**Decision:** BRIAN'S RULING, 2026-11-02 16:04 CST: "people.companies = alive companies ..
Brian: "people.companies = alive companies ... the new one, dead companies."

---

### bridge-cap-2018: THE BONUS-EDITION SHARE SCRIPT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2018 via rulings_bridge:capture-2018; Ruling-audit flag: THE BONUS-EDITION SHARE SCRIPT (Brian, 2026-11-01 14:41 CST, narrating the exact

**Decision:** THE BONUS-EDITION SHARE SCRIPT
Brian: "they'll share it with distinction... they'll say I bought something from a top marketer on munch eye and it came with this really awesome PDF that i've been asked not to share. but it's so good I have to share this with you"

---

### bridge-cap-2017: BONUS EDITION SAYS "DO NOT SHARE THIS"
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2017 via rulings_bridge:capture-2017; Ruling-audit flag: BONUS EDITION SAYS "DO NOT SHARE THIS" (Brian, 2026-11-01 14:36 CST)

**Decision:** BONUS EDITION SAYS "DO NOT SHARE THIS"
Brian: "DO NOT SHARE THIS | free to share this PDF"

---

### bridge-cap-2016: PDF SHARING IS AN EXPLICIT DISTRIBUTION PATH + ATTRIBUTION LINE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2016 via rulings_bridge:capture-2016; Ruling-audit flag: PDF SHARING IS AN EXPLICIT DISTRIBUTION PATH + ATTRIBUTION LINE (Brian, 2026-11-

**Decision:** PDF SHARING IS AN EXPLICIT DISTRIBUTION PATH + ATTRIBUTION LINE
Brian: "someone might download a PDF, love it, and share that download | yeah, a good build might get dropped into a big group and then bam i gain blog subscribers | From [blog name] · [blog address] · free to share this PDF"

---

### bridge-cap-2015: SERVER-PULL GRAPH = KEY ARTICLE OF THE AI BUILDERS BLOG
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2015 via rulings_bridge:capture-2015; Ruling-audit flag: SERVER-PULL GRAPH = KEY ARTICLE OF THE AI BUILDERS BLOG (Brian, 2026-11-01 13:59

**Decision:** SERVER-PULL GRAPH = KEY ARTICLE OF THE AI BUILDERS BLOG
Brian: "that graph that I made about the server pulls can be a key article of this blog as it sort of ties in the AI bubble with build strategy and possibly other things | the bubble is a buying signal"

---

### bridge-cap-2014: SEO ASSET VALUE PER BLOG — FUTURE NEED REGISTERED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2014 via rulings_bridge:capture-2014; Ruling-audit flag: SEO ASSET VALUE PER BLOG — FUTURE NEED REGISTERED (Brian, 2026-10-29 21:27 CDT: 

**Decision:** SEO ASSET VALUE PER BLOG — FUTURE NEED REGISTERED
Brian: "at some point, it becomes important for the ecosystem to start seriously weighing the seo asset value of each blog -- like we just did for successbrian os | every grade gets re-based once real fleet numbers exist"

---

### bridge-cap-2013: TIER 1 REDEFINED AS THE CORE FAMILY
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2013 via rulings_bridge:capture-2013; Ruling-audit flag: TIER 1 REDEFINED AS THE CORE FAMILY (Brian, 2026-10-29 21:22 CDT: "tier 1 needs:

**Decision:** TIER 1 REDEFINED AS THE CORE FAMILY
Brian: "tier 1 needs: contactflowcrm, got backup, zilara, trafficstreemz, scam watch, ai for network marketers, successbrian os --- any others ???"

---

### bridge-cap-2012: 100+ BLOGGING MEDIA EMPIRE — ONE-PASS REPLICATION AUTHORIZED AND BUILT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2012 via rulings_bridge:capture-2012; Ruling-audit flag: 100+ BLOGGING MEDIA EMPIRE — ONE-PASS REPLICATION AUTHORIZED AND BUILT (Brian, 2

**Decision:** 100+ BLOGGING MEDIA EMPIRE — ONE-PASS REPLICATION AUTHORIZED AND BUILT
Brian: "do what is best. the thing is. we WILL have blog idea #30. we will have blog idea #31. we will have #32... we are a 100+ blogging media empire | Atlas matches reality on everything checked"

---

### bridge-cap-2011: SOCIAL PROMOTION SET FOR ALL BLOGS — ONE HANDLE EVERYWHERE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2011 via rulings_bridge:capture-2011; Ruling-audit flag: SOCIAL PROMOTION SET FOR ALL BLOGS — ONE HANDLE EVERYWHERE (Brian, three message

**Decision:** SOCIAL PROMOTION SET FOR ALL BLOGS — ONE HANDLE EVERYWHERE
Brian: "I have one main facebook 'business' profile, and that's @successbrian ;;; all blogs can promote that | all blogs can promote my business page. all blogs can promote my substack blog (they should not promote medium) | medium"

---

### bridge-cap-2010: DEEPER GATE RULED — RESOLVES THE OPEN CHOICE IN THE "WHAT COUNTS AS A FLEXIVIRAL REFERRAL" ENTRY ABOVE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2010 via rulings_bridge:capture-2010; Ruling-audit flag: DEEPER GATE RULED — RESOLVES THE OPEN CHOICE IN THE "WHAT COUNTS AS A FLEXIVIRAL

**Decision:** DEEPER GATE RULED — RESOLVES THE OPEN CHOICE IN THE "WHAT COUNTS AS A FLEXIVIRAL REFERRAL" ENTRY ABOVE
Brian: "WHAT COUNTS AS A FLEXIVIRAL REFERRAL"

---

### bridge-cap-2009: THE CHALLENGE LADDER — BRIAN'S DESIGN (built across Brian's messages 2026-10-29 18:33–18:38 CDT; supersedes Muse's week-long/referral-ladder sketch discussed minutes earlier)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2009 via rulings_bridge:capture-2009; Ruling-audit flag: THE CHALLENGE LADDER — BRIAN'S DESIGN (built across Brian's messages 2026-10-29 

**Decision:** THE CHALLENGE LADDER — BRIAN'S DESIGN (built across Brian's messages 2026-10-29 18:33–18:38 CDT; supersedes Muse's week-long/referral-ladder sketch discussed minutes earlier)
Brian: "just an idea"

---

### bridge-cap-2008: COMPARISON COPY RULES + HUB PATTERN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2008 via rulings_bridge:capture-2008; Ruling-audit flag: COMPARISON COPY RULES + HUB PATTERN (Brian, 2026-10-29 16:02–16:13 CDT)

**Decision:** COMPARISON COPY RULES + HUB PATTERN
Brian: "desks | A note can be forgotten. A system can't forget — the work is written into how it runs, and every job is in the record book where you can check it. | click here | do this for all"

---

### bridge-cap-2006: ALTAIR LOCKED TO SONIC ONLY — DEEPSEEK REMOVED (Brian's ruling + build, 2026-10-29)
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2006 via rulings_bridge:capture-2006; Ruling-audit flag: ALTAIR LOCKED TO SONIC ONLY — DEEPSEEK REMOVED (Brian's ruling + build, 2026-10-

**Decision:** ALTAIR LOCKED TO SONIC ONLY — DEEPSEEK REMOVED (Brian's ruling + build, 2026-10-29)
Brian: "i want my $15 back from Deep Seek"

---

### bridge-cap-2005: GOTBACKUP TARGET SET
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2005 via rulings_bridge:capture-2005; Ruling-audit flag: GOTBACKUP TARGET SET (Brian, 2026-10-29 16:48 CDT)

**Decision:** GOTBACKUP TARGET SET
Brian: "we should nail that easier than eating pumpkin pie."

---

### bridge-cap-2004: COMPARISON SLATE EXPANDED TO EIGHT — CHATGPT, CLAUDE COWORK, LINDY ADDED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2004 via rulings_bridge:capture-2004; Ruling-audit flag: COMPARISON SLATE EXPANDED TO EIGHT — CHATGPT, CLAUDE COWORK, LINDY ADDED (Brian,

**Decision:** COMPARISON SLATE EXPANDED TO EIGHT — CHATGPT, CLAUDE COWORK, LINDY ADDED
Brian: "are these 5 the best comparisons? did we miss any? | why not just use ChatGPT? | AI employees | Add all three: ChatGPT, Claude Cowork, Lindy | SuccessBrian OS vs ChatGPT — Why Not Just Use ChatGPT? | SuccessBrian OS vs Claude Cowork | SuccessBrian OS vs Lindy | ChatGPT Work | Dots"

---

### bridge-cap-2003: COMPARISON HUB PATTERN RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2003 via rulings_bridge:capture-2003; Ruling-audit flag: COMPARISON HUB PATTERN RULED (Brian, this side chat, 2026-10-29 16:13 CDT: "pape

**Decision:** COMPARISON HUB PATTERN RULED
Brian: "paperclip os -- the paragraph is nice. 'click here' to read an article that compares SuccessBrian to Paperclip OS in much greater detail. do this for all... | click here | It's Inside, and Here's What Changed"

---

### bridge-cap-2002: THE BLOG IS A MACHINE-READABLE UPSTREAM FOR EVERY INSTALLATION
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2002 via rulings_bridge:capture-2002; Ruling-audit flag: THE BLOG IS A MACHINE-READABLE UPSTREAM FOR EVERY INSTALLATION

**Decision:** THE BLOG IS A MACHINE-READABLE UPSTREAM FOR EVERY INSTALLATION
Brian: "or successbrian os reads the blog and finds out what I'm currently coaching people, and gives them the intel they seek with my current affiliate link"

---

### bridge-cap-2001: CREW INTERACTION MODEL + MEMORY OUTSIDE THE CONTEXT WINDOW
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2001 via rulings_bridge:capture-2001; Ruling-audit flag: CREW INTERACTION MODEL + MEMORY OUTSIDE THE CONTEXT WINDOW (Brian, 2026-10-28 16

**Decision:** CREW INTERACTION MODEL + MEMORY OUTSIDE THE CONTEXT WINDOW
Brian: "this remembered something Grok bot forgot too many times — and it's not a 1M context window — how the hell did it do that?"

---

### bridge-cap-2000: DESK-BUILDING AGENTS ARE MODEL-AGNOSTIC
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #2000 via rulings_bridge:capture-2000; Ruling-audit flag: DESK-BUILDING AGENTS ARE MODEL-AGNOSTIC (Brian, 2026-10-28 16:42 CDT: "altair an

**Decision:** DESK-BUILDING AGENTS ARE MODEL-AGNOSTIC
Brian: "altair and their other agents — whether they use muse, or grok bot, or anything else, those agents help them build their plugins | anything else"

---

### bridge-cap-1999: FOREVER RULE GENERALIZED — KNOWLEDGE ANCHORED TO ANY LIVING PUBLISHED ASSET
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1999 via rulings_bridge:capture-1999; Ruling-audit flag: FOREVER RULE GENERALIZED — KNOWLEDGE ANCHORED TO ANY LIVING PUBLISHED ASSET (Bri

**Decision:** FOREVER RULE GENERALIZED — KNOWLEDGE ANCHORED TO ANY LIVING PUBLISHED ASSET
Brian: "if our second brain has knowledge points that live somewhere else in the ecosystem — like a blog article, a website, a saas project, a video, ... a lead magnet... something we have published out there and are using as a marketing asset, it needs to keep living past the 16 or 18 month previous point where otherwise 'dead intel' can just go and die | blog | something we have published out there and are using as a marketing asset | dead intel can just go and die"

---

### bridge-cap-1998: THE INTERCEPTION FRAMEWORK — A FINDABLE, REPEATABLE PATTERN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1998 via rulings_bridge:capture-1998; Ruling-audit flag: THE INTERCEPTION FRAMEWORK — A FINDABLE, REPEATABLE PATTERN (Brian, 2026-10-28 1

**Decision:** THE INTERCEPTION FRAMEWORK — A FINDABLE, REPEATABLE PATTERN
Brian: "the mindell/gundry thing to oliabo prima and evoo — and other things like it, like the dead docs cassettes to higher ideals docs rocks that made me money with seo in the past... this is a framework we can find and repeat over and over | Docs Rocks"

---

### bridge-cap-1997: AI BUILDERS BLOG — INTEL ANGLES NAMED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1997 via rulings_bridge:capture-1997; Ruling-audit flag: AI BUILDERS BLOG — INTEL ANGLES NAMED (Brian, 2026-10-28 15:59 CDT: "yes geerlin

**Decision:** AI BUILDERS BLOG — INTEL ANGLES NAMED
Brian: "yes geerling and isenburg; as well as alex ziskand; and matt berman are all intel angles for this blog | isenburg | ziskand | intel angles | we strategize is specifically after"

---

### bridge-cap-1996: THE CORE THESIS, IN BRIAN'S WORDS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1996 via rulings_bridge:capture-1996; Ruling-audit flag: THE CORE THESIS, IN BRIAN'S WORDS (Brian, 2026-10-28 15:54 CDT

**Decision:** THE CORE THESIS, IN BRIAN'S WORDS
Brian: "we have a unique advantage to capture easy pickings seo bait and switch funded by high dollar marketing that should flow to us like crazy and get thousands of daily unique hits | easy pickings | bait and switch | switch"

---

### bridge-cap-1995: MINDELL BOOK-TOUR CAPTURE — SUPER DIG ORDERED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1995 via rulings_bridge:capture-1995; Ruling-audit flag: MINDELL BOOK-TOUR CAPTURE — SUPER DIG ORDERED (Brian, 2026-10-28 15:47 CDT

**Decision:** MINDELL BOOK-TOUR CAPTURE — SUPER DIG ORDERED
Brian: "so that's a serious super dig on how to really be ready to capture all angles of his potneital book tour when he finishes the book and starts talking everywhere about it | The Olive Bible"

---

### bridge-cap-1994: NAMING ASYMMETRY ON THE LONGEVITY BLOG
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1994 via rulings_bridge:capture-1994; Ruling-audit flag: NAMING ASYMMETRY ON THE LONGEVITY BLOG (Brian, 2026-10-28 15:39 CDT: "we do name

**Decision:** NAMING ASYMMETRY ON THE LONGEVITY BLOG
Brian: "we do name mindell though | Olive Bible"

---

### bridge-cap-1993: RED LIGHT HOST SETTLED (Brian tap, 2026-10-28 15:35 CDT: "The longevity/olive blog hosts it")
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1993 via rulings_bridge:capture-1993; Ruling-audit flag: RED LIGHT HOST SETTLED (Brian tap, 2026-10-28 15:35 CDT: "The longevity/olive bl

**Decision:** RED LIGHT HOST SETTLED (Brian tap, 2026-10-28 15:35 CDT: "The longevity/olive blog hosts it")
Brian: "The longevity/olive blog hosts it"

---

### bridge-cap-1992: LE-VEL MERGE PRECONDITION CONFIRMED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1992 via rulings_bridge:capture-1992; Ruling-audit flag: LE-VEL MERGE PRECONDITION CONFIRMED (Brian, 2026-10-28 15:25 CDT, answering Muse

**Decision:** LE-VEL MERGE PRECONDITION CONFIRMED
Brian: "we would have to lift the gate on le-vel first, yes"

---

### bridge-cap-1991: GENERIC HEALTH BLOGS = THE AUDIENCE ENGINE FOR THE NO-NAMING BUSINESSES
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1991 via rulings_bridge:capture-1991; Ruling-audit flag: GENERIC HEALTH BLOGS = THE AUDIENCE ENGINE FOR THE NO-NAMING BUSINESSES (Brian, 

**Decision:** GENERIC HEALTH BLOGS = THE AUDIENCE ENGINE FOR THE NO-NAMING BUSINESSES
Brian: "we want to identify health generic blogs that can grow us the right audiences that would flow into these businesses naturally and we reach out to the leads generated appropriately"

---

### bridge-cap-1990: POSTCARDS ARE THE FORMAT FOR MAILING BOUGHT/RENTED LISTS — CAPTURE #431
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1990 via rulings_bridge:capture-1990; Ruling-audit flag: POSTCARDS ARE THE FORMAT FOR MAILING BOUGHT/RENTED LISTS — CAPTURE #431 (Brian, 

**Decision:** POSTCARDS ARE THE FORMAT FOR MAILING BOUGHT/RENTED LISTS — CAPTURE #431
Brian: "tell the ecosystem, i would look into utilizing postcards when mailing these lists"

---

### bridge-cap-1989: MLM CANDIDATE M-8 PARKED — COMPANY PROFILES DIDN'T LAND
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1989 via rulings_bridge:capture-1989; Ruling-audit flag: MLM CANDIDATE M-8 PARKED — COMPANY PROFILES DIDN'T LAND (Brian, 2026-10-28 15:12

**Decision:** MLM CANDIDATE M-8 PARKED — COMPANY PROFILES DIDN'T LAND
Brian: "i'm not sure that would be exciting as a blog"

---

### bridge-cap-1988: VIBE-CODED SWEEP #12 — MWCSuccessBrian ON HOLD
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1988 via rulings_bridge:capture-1988; Ruling-audit flag: VIBE-CODED SWEEP #12 — MWCSuccessBrian ON HOLD (Brian, 2026-10-28 14:53 CDT: "mw

**Decision:** VIBE-CODED SWEEP #12 — MWCSuccessBrian ON HOLD
Brian: "mwcsuccessbrian goes on hold, we don't even know if it still exists ??"

---

### bridge-cap-1987: MOUNTAIN NORTH PROMOTED RANGE EXTENDED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1987 via rulings_bridge:capture-1987; Ruling-audit flag: MOUNTAIN NORTH PROMOTED RANGE EXTENDED (Brian, 2026-10-28 14:48 CDT: "that blog 

**Decision:** MOUNTAIN NORTH PROMOTED RANGE EXTENDED
Brian: "that blog will also sell other high ticket things that are appropriate to homeowners in that area"

---

### bridge-cap-1986: AI BUILDERS BLOG ACCEPTED; STRATEGY DEFERRED BY BRIAN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1986 via rulings_bridge:capture-1986; Ruling-audit flag: AI BUILDERS BLOG ACCEPTED; STRATEGY DEFERRED BY BRIAN (Brian, 2026-10-28 14:33 C

**Decision:** AI BUILDERS BLOG ACCEPTED; STRATEGY DEFERRED BY BRIAN
Brian: "some kind of ai builders blog — we strategize is specifically after"

---

### bridge-cap-1985: SOLVED PER BRIAN'S DIRECTION: SONIC RUNS WITH COLIBRI ON THE B50
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1985 via rulings_bridge:capture-1985; Ruling-audit flag: SOLVED PER BRIAN'S DIRECTION: SONIC RUNS WITH COLIBRI ON THE B50 (Brian, 2026-10

**Decision:** SOLVED PER BRIAN'S DIRECTION: SONIC RUNS WITH COLIBRI ON THE B50
Brian: "so solve it | in the GPU"

---

### bridge-cap-1984: BUY ONE MORE M40 FOR ONE DUAL UNIT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1984 via rulings_bridge:capture-1984; Ruling-audit flag: BUY ONE MORE M40 FOR ONE DUAL UNIT (Brian, 2026-10-28 07:40 CDT: "we will buy on

**Decision:** BUY ONE MORE M40 FOR ONE DUAL UNIT
Brian: "we will buy one more m40 so we have one dual unit | I have one"

---

### bridge-cap-1983: ROAD ENGINE SENDS HOME WHAT IT CAN
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1983 via rulings_bridge:capture-1983; Ruling-audit flag: ROAD ENGINE SENDS HOME WHAT IT CAN (Brian, 2026-10-28 07:31 CDT)

**Decision:** ROAD ENGINE SENDS HOME WHAT IT CAN
Brian: "If possible"

---

### bridge-cap-1982: PARKED IN IMPROVEMENT PASS 1: retiring the dead public.ai_task_queue (76 open incl
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1982 via rulings_bridge:capture-1982; Ruling-audit flag: PARKED IN IMPROVEMENT PASS 1: retiring the dead public.ai_task_queue (76 open in

**Decision:** PARKED IN IMPROVEMENT PASS 1: retiring the dead public.ai_task_queue (76 open incl
Brian: "improve things"

---

### bridge-cap-1981: LOAD THE LAPTOPS WITH WHAT IT NEEDS HIM FOR
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1981 via rulings_bridge:capture-1981; Ruling-audit flag: LOAD THE LAPTOPS WITH WHAT IT NEEDS HIM FOR (Brian, 2026-10-28 07:19 CDT)

**Decision:** LOAD THE LAPTOPS WITH WHAT IT NEEDS HIM FOR
Brian: "that's likely a great use for those."

---

### bridge-cap-1980: EVERY BLOG PAGE POINTS TO SUBSTACK AT THE BOTTOM
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1980 via rulings_bridge:capture-1980; Ruling-audit flag: EVERY BLOG PAGE POINTS TO SUBSTACK AT THE BOTTOM (Brian, 2026-10-26 19:55 CDT)

**Decision:** EVERY BLOG PAGE POINTS TO SUBSTACK AT THE BOTTOM
Brian: "Brian Lathe | Substack | Read more from Brian Lathe on Substack"

---

### bridge-cap-1979: BRIAN'S DAY JOB REVEALED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1979 via rulings_bridge:capture-1979; Ruling-audit flag: BRIAN'S DAY JOB REVEALED (Brian, 2026-10-26 18:55 CDT: "crew 2 is my day job!!!!

**Decision:** BRIAN'S DAY JOB REVEALED
Brian: "crew 2 is my day job!!!!!! | we close appointments for them."

---

### bridge-cap-1978: THE NOTICE DUTY
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1978 via rulings_bridge:capture-1978; Ruling-audit flag: THE NOTICE DUTY (Brian, 2026-10-23 23:06 CDT: "you need to notice these things")

**Decision:** THE NOTICE DUTY
Brian: "you need to notice these things | a seat that keeps stalling is benched for the night"

---

### bridge-cap-1977: THE SPECS ARE A FAMILY
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1977 via rulings_bridge:capture-1977; Ruling-audit flag: THE SPECS ARE A FAMILY (Brian, 2026-10-23 22:57–22:59 CDT)

**Decision:** THE SPECS ARE A FAMILY
Brian: "other specs"

---

### bridge-cap-1976: THE DECOMPOSITION LAW
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1976 via rulings_bridge:capture-1976; Ruling-audit flag: THE DECOMPOSITION LAW (Brian, 2026-10-23 22:53 CDT)

**Decision:** THE DECOMPOSITION LAW
Brian: "not with a 14B. we make this 14B easy."

---

### bridge-cap-1975: THE DECIDER LOOP
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1975 via rulings_bridge:capture-1975; Ruling-audit flag: THE DECIDER LOOP (Brian, 2026-10-23 22:46 CDT)

**Decision:** THE DECIDER LOOP
Brian: "each heartbeat, altair and meghan grab one new group packet with the rulings and start working it... it goes back and forth through a process until they both 100% agree."

---

### bridge-cap-1974: RESEARCH BRANCH + HOLD RULE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1974 via rulings_bridge:capture-1974; Ruling-audit flag: RESEARCH BRANCH + HOLD RULE (Brian, 2026-10-23 22:47–22:48 CDT)

**Decision:** RESEARCH BRANCH + HOLD RULE
Brian: "if either decides more research is needed they put in research requests | that packet group is on hold until all the research completed | has this been decided before? | what standing rules touch this?"

---

### bridge-cap-1973: ENGINE NAMES + NAMING WORLD
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1973 via rulings_bridge:capture-1973; Ruling-audit flag: ENGINE NAMES + NAMING WORLD (Brian, 2026-10-23 16:37–16:41 CDT)

**Decision:** ENGINE NAMES + NAMING WORLD
Brian: "in my world, morpheus is named after the character in the matrix movies | only the true old whovians will get it"

---

### bridge-cap-1972: CHALLENGE BUSINESSES = THE THREE SKINS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1972 via rulings_bridge:capture-1972; Ruling-audit flag: CHALLENGE BUSINESSES = THE THREE SKINS (Brian, 2026-10-26 07:01 CDT: "ts, cs, av

**Decision:** CHALLENGE BUSINESSES = THE THREE SKINS
Brian: "ts, cs, avf..."

---

### bridge-cap-1971: CRM RESERVED FOR BRIAN'S OWN PRODUCT — SUPERSEDES the GoHighLevel / ClickFunnels options in the [pending] OPEN AT FLUSH entry above
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1971 via rulings_bridge:capture-1971; Ruling-audit flag: CRM RESERVED FOR BRIAN'S OWN PRODUCT — SUPERSEDES the GoHighLevel / ClickFunnels

**Decision:** CRM RESERVED FOR BRIAN'S OWN PRODUCT — SUPERSEDES the GoHighLevel / ClickFunnels options in the [pending] OPEN AT FLUSH entry above
Brian: "I will make crms and sell crms, not now though"

---

### bridge-cap-1970: CLERK AMENDMENT — VERIFY-THEN-FIX REPLACES FLAGS-ONLY FOR RECONCILIATION
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1970 via rulings_bridge:capture-1970; Ruling-audit flag: CLERK AMENDMENT — VERIFY-THEN-FIX REPLACES FLAGS-ONLY FOR RECONCILIATION (Brian,

**Decision:** CLERK AMENDMENT — VERIFY-THEN-FIX REPLACES FLAGS-ONLY FOR RECONCILIATION
Brian: "i want my clerk to do the fix after verifying | organizer, not a solver"

---

### bridge-cap-1969: SOP SELF-REPAIR + RECURRENCE TRIGGER (Brian's question 2026-10-25 22:04 CDT
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1969 via rulings_bridge:capture-1969; Ruling-audit flag: SOP SELF-REPAIR + RECURRENCE TRIGGER (Brian's question 2026-10-25 22:04 CDT

**Decision:** SOP SELF-REPAIR + RECURRENCE TRIGGER (Brian's question 2026-10-25 22:04 CDT
Brian: "this keeps happening — maybe the rule needs fixing"

---

### bridge-cap-1968: INTEGRATION SERIES — ALL FIVE RULED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1968 via rulings_bridge:capture-1968; Ruling-audit flag: INTEGRATION SERIES — ALL FIVE RULED (Brian, 2026-10-25 21:32–21:38 CDT, one-by-o

**Decision:** INTEGRATION SERIES — ALL FIVE RULED
Brian: "we need better integration of all this,"

---

### bridge-cap-1967: STRATA MACHINE DIRECTION — DUAL GOLD 62xx
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1967 via rulings_bridge:capture-1967; Ruling-audit flag: STRATA MACHINE DIRECTION — DUAL GOLD 62xx (Brian, 2026-10-26 00:06 CDT, on the N

**Decision:** STRATA MACHINE DIRECTION — DUAL GOLD 62xx
Brian: "sounds like we should build a dual gold 62** as a strata machine"

---

### bridge-cap-1966: ES ENGINEERING SAMPLES — NEVER
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1966 via rulings_bridge:capture-1966; Ruling-audit flag: ES ENGINEERING SAMPLES — NEVER (Brian, 2026-10-25 23:11 CDT, on a $70 Xeon Gold 

**Decision:** ES ENGINEERING SAMPLES — NEVER
Brian: "fine for personal use"

---

### bridge-cap-1965: DUE-DATE STAMP — RULED, REPLACES THE CLOCK-CLASS PROPOSAL
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1965 via rulings_bridge:capture-1965; Ruling-audit flag: DUE-DATE STAMP — RULED, REPLACES THE CLOCK-CLASS PROPOSAL (Brian, 2026-10-25 10:

**Decision:** DUE-DATE STAMP — RULED, REPLACES THE CLOCK-CLASS PROPOSAL
Brian: "it can be stamped with a due date if it has one — but not sure if we can figure out how to make it go faster??"

---

### bridge-cap-1964: STRATA MODEL + QUANT FLOOR
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1964 via rulings_bridge:capture-1964; Ruling-audit flag: STRATA MODEL + QUANT FLOOR (Brian, 2026-10-25 05:19 CDT: "Qwen 3.8 Flash Next, b

**Decision:** STRATA MODEL + QUANT FLOOR
Brian: "Qwen 3.8 Flash Next, but not at IQ 3, I would want to run it better than that"

---

### bridge-cap-1963: GATE NUMBER — RULED 0.98 + WHY-NOT CLAUSE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1963 via rulings_bridge:capture-1963; Ruling-audit flag: GATE NUMBER — RULED 0.98 + WHY-NOT CLAUSE (Brian, 2026-10-25 10:24 CDT; supersed

**Decision:** GATE NUMBER — RULED 0.98 + WHY-NOT CLAUSE
Brian: "ANSWER STILL OPEN | .98 because we are relying on a 14B and I want very high confidence — or it needs to tell the clerk why it can't be confident enough — this might add another step but I think it's a good thing."

---

### bridge-cap-1962: OPTIONAL BUILT-IN COACHING — OF THE OWNER, INCL. MACHINES + AFFILIATE MODEL
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1962 via rulings_bridge:capture-1962; Ruling-audit flag: OPTIONAL BUILT-IN COACHING — OF THE OWNER, INCL. MACHINES + AFFILIATE MODEL (Bri

**Decision:** OPTIONAL BUILT-IN COACHING — OF THE OWNER, INCL. MACHINES + AFFILIATE MODEL
Brian: "measured against your real work, not against ads | the system says so, plainly. Every time."

---

### bridge-cap-1961: THE AUDIENCE IS NON-TECHIE
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1961 via rulings_bridge:capture-1961; Ruling-audit flag: THE AUDIENCE IS NON-TECHIE (Brian, 2026-10-24; PM decision id 119)

**Decision:** THE AUDIENCE IS NON-TECHIE
Brian: "for the curious,"

---

### bridge-cap-1960: READY-TO-GO PITCH + DAILY INTERVIEWS
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1960 via rulings_bridge:capture-1960; Ruling-audit flag: READY-TO-GO PITCH + DAILY INTERVIEWS (Brian, 2026-10-24; PM decision id 117)

**Decision:** READY-TO-GO PITCH + DAILY INTERVIEWS
Brian: "go hire a bunch of stuff"

---

### bridge-cap-1959: ANYTHINGLLM WORKSPACE NAMED FOR SBOS BLOG
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1959 via rulings_bridge:capture-1959; Ruling-audit flag: ANYTHINGLLM WORKSPACE NAMED FOR SBOS BLOG (Brian, 2026-10-24 20:04 CDT, side cha

**Decision:** ANYTHINGLLM WORKSPACE NAMED FOR SBOS BLOG
Brian: "successbrian-os blog | wix | successbrian-os-site | wix | successbrian-os"

---

### bridge-cap-1957: PUBLIC ARCHITECTURE + THE CREW AS PRESENTED
**Decided:** 2026-11-15 19:00

**Context:** Intel Bridge capture #1957 via rulings_bridge:capture-1957; Ruling-audit flag: PUBLIC ARCHITECTURE + THE CREW AS PRESENTED (Brian, 2026-10-24; PM decision id 1

**Decision:** PUBLIC ARCHITECTURE + THE CREW AS PRESENTED
Brian: "an OS with optional plugins, MCP-compatible."

---

## Topic: dec

### dec-20261031-agents: What should Brians agents be able to know or learn?
**Decided:** 2026-10-31 03:30

**Context:** Asked while reviewing how the social intelligence system was integrated into the second brain and AnythingLLM.

**Decision:** Everything in the ecosystem record. Agents KNOW through the second brain and Brian decision stream, and they can LEARN anything else through the Agent Knowledge Gateway (tools/ecosystem_intel/agent_knowledge.py): one search across second brain, decisions, learnings, ecosystem_intel, Atlas, Intel Bridge captures, AnythingLLM, the companies table, and the project/QA record. Write-back follows the verification gates; credential values are not knowledge and stay in the vault.

---

### dec-20261031-social: Where should the social-media-wide intelligence engagement system live, and who owns it?
**Decided:** 2026-10-31 03:07

**Context:** The LinkedIn AI influencer intelligence had been built into the intel collection system and integrated into CampaignsDesk. Brian asked whether it was part of CampaignsDesk, then ruled on the architecture.

**Decision:** It lives in SuccessBrian OS core (tools/ecosystem_intel/social_engagement_intel.py + platform modules, ecosystem_intel category social-intel). CampaignsDesk consumes the system for channels and campaigns; it does not own it. Career, Crew2, Board/Altair, and the blog network consume the same core record.

---

## Topic: d261025

### d261025-p40block: May the Tesla P40 be bought or used anywhere in the fleet — as a build/pooling card, an eGPU card, or flip merchandise?
**Decided:** 2026-10-25 10:11

**Context:** BACKFILL (2026-11-09, Intel Harness build): this ruling was given in chat on 2026-10-25 and encoded at the time in DealsDesk code (GPU_BANNED, dealsdesk commit 4ea9353) and in memory, but was never written into altair.brian_decisions — the exact gap Brians Q4 ruling (one rulings list everything reads, capture #1102) exists to close. Backfilled from the record so the rulings reader has a real citizen. Re-ruled twice on 2026-11-09: P40 out of Colibri builds (21:59 CST, capture #1091) and P40 flip logic killed (22:29 CST, capture #1097).

**Decision:** Block the P40. Brian, 2026-10-25: "block the P40... its older tech we arent going there — potential driver issues and other." Fleet direction is Volta-and-up; the Colibri GPU line is dual Tesla V100 32GB. Re-ruled 2026-11-09: "get rid of P40 --- I ruled it out. We do V100 32GB (dual)." The P40 is not a buy class in any context: not builds, not eGPU docks, not flip merchandise.

---

## Topic: dec

### dec-20261024-pp02: Post-prompt compression and integration workflow
**Decided:** 2026-10-24 02:46

**Context:** Brian ruled tonight: Hermes Altair runs Sonic, not Morpheus. Compression should happen at the end of every prompt, after Altair gives its output, it compresses. At the end of each prompt, Altair should integrate into the ecosystem as best possible, write new discoveries, and update needed things. This post-prompt integration is NOT related to the board.

**Decision:** Compression must occur at the end of every prompt after Altair's output. Altair will integrate into the ecosystem, write discoveries, and update necessary items, explicitly separate from the board.

---

### dec-20261024-pp01: Hermes Altair uses Sonic for compression
**Decided:** 2026-10-24 02:46

**Context:** Brian ruled tonight: Hermes Altair runs Sonic, not Morpheus. Compression should happen at the end of every prompt, after Altair gives its output, it compresses. At the end of each prompt, Altair should integrate into the ecosystem as best possible, write new discoveries, and update needed things. This post-prompt integration is NOT related to the board.

**Decision:** Brian ruled that Hermes Altair runs Sonic instead of Morpheus for auxiliary compression.

---

### dec-20261023-qwname: Is the process called the Qwemstral Dilemma?
**Decided:** 2026-10-23 16:47

**Context:** Brian 2026-10-23 16:46 CDT: its no longer a qwemstral dilemma — it no longer rhymes, but it is Qwemstral. He was never going to sell a Qemma Dilemma and then explain why Mistral got shoved in there.

**Decision:** No Dilemma suffix. The team, the process, and the flagship series are all simply QWEMSTRAL — one word that contains all three families (Qwen + Gemma + Mistral) and needs no explanation. The Dilemma name died with the rhyme.

---

### dec-20261023-qwrepl: Does Qwemstral replace Qemma?
**Decided:** 2026-10-23 16:43

**Context:** Brian 2026-10-23 16:42 CDT, after the engine namings (Morpheus / Rassilon / Mace Windu): qemma is replaced with qwemstral.

**Decision:** QWEMSTRAL replaces QEMMA everywhere as the current name: the judging team is Qwemstral, and the process is the QWEMSTRAL DILEMMA. Atlas nodes renamed in place (keys team:qemma / process:qemma-dilemma kept as stable IDs, display names updated); CampaignsDesk idea #22 retitled; living docs (charter, staging roadmap, content-edge brief, AMD strategy, PM spec, channel map) updated and re-embedded. Historical dated records keep the old word as history.

---

### dec-20261023-rass: What is the Gemma judge engine named?
**Decided:** 2026-10-23 16:41

**Context:** Brian 2026-10-23 16:41 CDT, from the Doctor Who judge slate (Valeyard / Inquisitor / Rassilon): 'rassilon -- only the true old whovians will get it'.

**Decision:** The GEMMA judge engine (seats 3-4, Gemma 4 12B Q6 on the Aoostar pair) is named RASSILON — Doctor Who: founder of Time Lord society, the ancient authority in The Five Doctors who sits in judgment over the Doctors in the Death Zone. All three Qwemstral engines now named: Morpheus (Qwen, the Matrix), Rassilon (Gemma, Doctor Who), Mace Windu (Mistral, Star Wars).

---

### dec-20261023-mace: What is the Mistral judge engine named?
**Decided:** 2026-10-23 16:38

**Context:** Brian 2026-10-23 16:38 CDT, in the engine-naming thread (Morpheus = Matrix character; Qwemstral = the three families together): 'mace windu --- reference from star wars'.

**Decision:** The MISTRAL judge engine (seats 5-7, Mistral Small 3.2 24B Q6 on the eGPU minis) is named MACE WINDU — the Star Wars Jedi Council master. Fleet engine names come from iconic film characters (Morpheus from the Matrix, Mace Windu from Star Wars). The Gemma judge engine name remains open.

---

### dec-20261023-qwem: What are the three judge families called together?
**Decided:** 2026-10-23 16:36

**Context:** Brian 2026-10-23 16:34 CDT, answering the open fleet-name item for the Gemma/Mistral judge engines: qwemstral (qwen, gemma, mistral). Qemma (ruled 10:30 CDT) remains the judging TEAM and the Qemma Dilemma remains the decision PROCESS; Morpheus remains the Qwen engine name.

**Decision:** The three judge model families as one engine set are QWEMSTRAL — Qwen + Gemma + Mistral fused in one name. Naming-world correction (Brian 2026-10-23 16:37 CDT): Morpheus is named for the MATRIX character, not the Greek god — fleet engine names live in the Matrix world. Individual names for the Gemma and Mistral engines stay parked; if picked, they come from the Matrix bench (Oracle / Seraph / Niobe / Trinity), not Greek myth.

---

### dec-20261023-qual: What is Brian's differentiator in the AI world?
**Decided:** 2026-10-23 16:12

**Context:** Brian 2026-10-23, his words: "it's the diversification and the extremely high confidence i'm requesting of these models. plus the higher than Q4 (usually) quant I run... i'm demanding high quality output over speed. when more people want speed."

**Decision:** QUALITY OVER SPEED: (1) diversification - multiple model families on independent machines, never one model grading itself; (2) the 0.98 confidence bar - the system may say not-sure; (3) Q6-standard quants instead of the field's Q4-for-speed habit. One thesis across the whole operation: verification over velocity.

---

### dec-20261023-slickdl: How is Slickdeals treated as a price/deal source?
**Decided:** 2026-10-23 16:12

**Context:** Brian 2026-10-23: distrusts Slickdeals but ruled VERIFY, NOT DISREGARD. Click-through test on the Bosgame M4 deal: Slickdeals thread marked EXPIRED; Amazon serves its AI-agent refusal wall to Muse, so retailer-side state is human-verified only.

**Decision:** LEADS ONLY. A Slickdeals post counts only when clicking through to the retailer confirms the advertised special still checks out; in Brian's experience ~75% of the time it does NOT. Never cite a Slickdeals price, spec, or deal as fact without retailer-side confirmation. Slickdeals-sourced tracker rows are flagged unverified leads.

---

### dec-20261023-amd1st: How is Brian's fleet described in pitches, videos, and profiles?
**Decided:** 2026-10-23 16:12

**Context:** Brian 2026-10-23 correction: "lots of AMD minis, some Xeon stuff. so i'm not a purist, but lots of amd focus." He owns X79 and X99 Xeon builds (cheaper than the 7 judge minis combined; smarter-per-job, slower, low parallel throughput).

**Decision:** AMD-FIRST, never all-AMD. The mini-PC/appliance fleet is AMD (680M-890M); Xeon iron serves in support roles. AMD Top Fan positioning builds on the AMD focus without claiming exclusivity the fleet photos would contradict.

---

### dec-20261023-oos: How are out-of-stock prices handled in the DealsDesk market-price database?
**Decided:** 2026-10-23 16:12

**Context:** Brian 2026-10-23: "do not show out of stock pricing.... this can simply be archived with price date. we want to gather regular price time stamps and look for market movements."

**Decision:** Out-of-stock and back-ordered prices are archived as timestamped history rows (in_stock=false, observation date kept) for market-movement analysis. They are NEVER shown or quoted as current offers; current-price statements use in-stock observations only.

---

### dec-20261023-nstar: What is the SBOS north star?
**Decided:** 2026-10-23 16:12

**Context:** Brian 2026-10-23: "i'm looking to build a true agentic autonomous system that manages the chaos of my life, finds new intel, helps me develop content, and make money without me having to worry about much 24/7 and not burn tons of tokens." Charter doc: sbos-autonomy-charter-2026-10-23.md (successbrian-os workspace).

**Decision:** Build SuccessBrian OS into a true agentic autonomous system with four jobs (life-chaos management, intel, content, money), always-on, low-touch, TOKEN-LEAN: deterministic machinery does the volume (zero tokens), the local fleet judges (sunk-cost inference), executive tokens are spent only where judgment earns it. Judge every future build proposal against this statement.

---

### dec-20261023-bizpref: Which contacts does Brian prefer for business ties?
**Decided:** 2026-10-23 13:15

**Context:** Raised 2026-10-23 in the Yuma context (Meghan Jean's ties to Yuma, AZ), then corrected by Brian the same day: preference for ALL business ties, not Yuma only.

**Decision:** CHRISTIAN, CONSERVATIVE EVANGELICAL FIRST: Assemblies of God, Pentecostal, Christian and Missionary Alliance, Baptist and closely related traditions; and people more likely to be MAGA / Trump supporters. A preference / prioritization for matching and ranking business ties - NOT an exclusion (no evidence = no boost, never ruled out) and evidence-only (never infer faith or politics from name, photo, location or demographics). Encoded as code: campaignsdesk/code/preference_match.py, seeding campaignsdesk.lead_preferences (ecosystem_central) and scoring leads from people_unified public-record fields; canonical document in AnythingLLM people-pipeline (brian-business-ties-preference.md), machinery doc in campaignsdesk, product spec in contactflowcrm; Atlas node decision:business-ties-preference.

---

### dec-20261022-compat: Where does Brians fleet stay compatible with Nous Research Hermes, and where does it stay sovereign?
**Decided:** 2026-10-22 09:31

**Context:** 2026-10-22, following the Murmur analysis (#93/#94) and the 0.20.0 -> 0.22.4 vetting dossier. Brian: "we want to be compatible with them in key areas that allow us to interface with murmur and other future developments they do." Verified from Murmurs code: its 0.21.4 floor is client.capabilities (agents asking before risky commands) + profiles.* + groups.* + session replay; the client surface is the dashboard/API (web_routers, auth, /api/ws) — the same door Hermes Desktop uses.

**Decision:** COMPATIBLE AT THE INTERFACE, SOVEREIGN AT THE CORE. The fleet TRACKS upstream — vetted per change — in the client interface layer only: dashboard HTTP API, client auth flows, the /api/ws live protocol + client.capabilities, the Hermes MCP surface, and the data shapes the dashboard reads (which makes the state.db writer-discipline port a compatibility prerequisite). The core NEVER tracks: Brians agent patches, gateway-per-profile topology, cron/heartbeat, install machinery (no hermes pm, no auto-update), plugin catalog. Compatibility means real API behavior with an honest version, never a spoofed number. Plan: research_notes/hermes-interface-compatibility-plan-2026-10-22.md — per-release diff of the layer only, four-part test gate, Brian approves each port batch.

---

### dec-20261022-vetup: When Nous Research changes Hermes — especially the dashboard/interface layer Murmur consumes — how do those changes reach Brians fleet?
**Decided:** 2026-10-22 05:12

**Context:** 2026-10-22, closing the Murmur/Hermes thread: the fleet runs a core-patched Hermes 0.20.0 on k11-alpha; Nous versions the client interface (dashboard/API) with the package, and current clients (Murmur) already expect 0.21.4+ behavior from that piece. Brian: "we bet [vet] the changes they make."

**Decision:** WE VET THE CHANGES THEY MAKE. No upstream change auto-applies to Brians fleet — not a framework upgrade, not the interface piece, not a client-driven bump. Vetting means: diff the upstream change against Brians core patches (agent/*.py, cli.py) and profile config formats, check gateway/heartbeat behavior, stage it on one surface first, and Brian approves adoption. The interface piece may move (per d261022-murmur-min) — but only as a vetted change, never a silent one.

---

## Topic: d261022

### d261022-murmur-min: Murmur adoption, refined: change the whole Hermes framework, or just the piece that lets Murmur connect?
**Decided:** 2026-10-22 04:58

**Context:** Refines dec-20261022-murmur (#93). Brian, 2026-10-22: "just that piece ... the piece that allows it to work with murmur". Verified same day: (1) Murmur never talks to the gateway/agent core — it connects to the Hermes DASHBOARD (hermes dashboard, port 9119, /api/status + dashboard auth). (2) No dashboard is currently running on k11-alpha (port 9119 dark). (3) Brians Hermes 0.20.0 checkout carries local core patches (agent/model_metadata.py, prompt_builder.py, skill_utils.py, system_prompt.py, cli.py all modified) — a wholesale framework upgrade would collide with them, which is what the no-change ruling protects.

**Decision:** JUST THE PIECE. Altair, the gateways, the patched agent core, profiles, and heartbeat stay untouched. The only component in scope is the dashboard surface Murmur connects to (port 9119): stand up / bring up only that piece to the behavior Murmur requires (0.21.4+ dashboard API). Scope verification (does the 0.20.0 dashboard already satisfy Murmur, or does the dashboard piece alone need updating) precedes any change, and the change itself waits for Brians explicit go.

---

## Topic: dec

### dec-20261022-murmur: Adopt Murmur (Umbrel front-end for Hermes) as the window into Altair and the agent fleet?
**Decided:** 2026-10-22 04:56

**Context:** 2026-10-22: Brian shared the Murmur + Hermes video (youtu.be/dHNNAzdNXAc) and asked whether customized Altair would still work with it. Checked: Murmur reads Hermes profiles/sessions directly (Altair customization is profile-level, so it carries), but Murmur requires Hermes Agent 0.21.4+; k11-alpha runs Hermes 0.20.0 (verified live from hermes_agent egg-info). Adoption therefore requires upgrading the fleet agent framework on k11.

**Decision:** NO CHANGE. Altair / Hermes stays as-is at 0.20.0 on k11-alpha. Do not upgrade the fleets agent framework — the heartbeat, council, and every profile run on it — to satisfy a front-end. Murmur is parked. It becomes available as a side effect if Hermes is ever upgraded for its own reasons (0.21.4+), and only then is it revisited.

---

### dec-20261022-aprscp: Does approving a route, plan, vendor, or direction authorize Muse to contact vendors, submit forms, send messages, or buy?
**Decided:** 2026-10-22 04:49

**Context:** 2026-10-22: Brian approved the TekBoost configure-to-order route for dual-V100 Sonic hosts ("we likely need that configure to order then. can we direct relationship with them" / "we need this"). Muse treated that as a send order and moved to submit a quote request, asking for Brians contact email/phone. Brian stopped it: "I didnt say send anything slow down." Nothing was sent.

**Decision:** NO. Approving a route/plan/vendor/direction approves the IDEA only — never the execution. Every outward action (contacting a vendor, submitting a form, sending a message or email, buying anything) requires Brians own explicit go ("send it" / "contact them" / "do it"). Drafts are prepared and PARKED: presented, then stopped. Enthusiasm about a plan is not a signature on the action.

---

### dec-20261017-v4unfrz: Should Meghan's V4 Pro freeze stand?
**Decided:** 2026-10-17 12:54

**Decision:** No - lifted 2026-10-17. Spend/freeze authority is Brian's alone; agents propose, never enact. V4 Pro routing resumes per live balance.

---

### dec-20261017-msvbox2: Which box gets the MSV scraping workload first?
**Decided:** 2026-10-17 10:40

**Context:** Supersedes dec-20261017-msvbox1 (which named Mantis-5). Brian clarified 2026-10-17: the R630 is being acquired first, so it is the first choice for the dedicated MSV scraping box.

**Decision:** R630 first - MSV scraping goes on the R630 once acquired. Mantis-5 is the backup, or the final home if needed. Mantis-5 keeps its broader role (MSV scraping + Vera + special code work) for whenever it is built. (Brian 2026-10-17)

---

### dec-20261017-msvbox1: Which box gets the MSV scraping workload, and what else runs there?
**Decided:** 2026-10-17 10:35

**Context:** MSV scrapers dark since 2026-06-22 (9.7M tasks pending). Brian decided 2026-10-17 to solve it by moving scraping to its own dedicated box rather than debugging the shared-box failure. Refines the earlier Mantis numbering decision which had Mantis-5 = MSV scraping + Vera.

**Decision:** Mantis-5. MSV scraping + Vera, plus special code and work of that nature - not a single-purpose box. (Brian 2026-10-17)

---

## Topic: d261012

### d261012-egpu2: What workload split across the 4 Maco+V100 OCuLink nodes, and where does 150B run?
**Decided:** 2026-10-12 05:00

**Context:** Brian 2026-10-12. Candidate models: Sonic (Qwen3.6-35B-A3B), Qwen3.8-Flash (125B MoE), Gemma-4-26B-A4B-it, DeepSeek 150B. 150B at ~85GB (Q4) vs 56GB of fast tiers (32GB VRAM + 24GB Maco RAM) = ~30GB on NVMe over OCuLink x4 — patience-testing slow. Each node runs exactly one model (per Lon's config: models-max=1, one model expects most of the GPU).

**Decision:** Sonic x1 node, Qwen3.8-Flash x1 node, Gemma-4-26B-A4B x2 nodes. 150B stays OFF these nodes -- it runs on the DL380 Colibri tier (deep RAM pools) / MS-02 on-ramp / EVO-X5 long-term plan. Rationale (corrected 2026-10-12 per Brian): these nodes serve AGENTIC workloads -- code, decisions, planning -- NOT bulk content generation. Gemma x2 = parallel agentic workers for concurrent coding/planning tasks; Sonic = interactive agent backbone; Flash = hardest planning and decisions. CONTINGENT on scaling to 4 nodes; 2-node interim split still open. V100-vs-B70 card choice still open (leaning V100, not decided).

---

### d261012-v100cap1: Should the fleet V100s run power-capped for 24/7 operation?
**Decided:** 2026-10-12 04:53

**Context:** Brian 2026-10-12, during Maco+V100 OCuLink eGPU planning. Tesla V100 is 250W stock; the 24/7 boxes bill by the watt. nvidia-smi -pl can cap the card; the cap resets on driver reload so it needs persistence. Scripts staged at /home/successbrian/bin/v100-powercap.sh (+ v100-powercap.service) and /home/successbrian/bin/v100-efficiency-bench.sh.

**Decision:** YES — cap the V100s. Apply via nvidia-smi -pl with persistence mode + systemd unit re-applying at boot. Run the efficiency benchmark at 250/200/175W and set the cap at the knee of the tok/s-per-watt curve. Rationale (Brian): watts are the 24/7 budget; ~10-15% throughput cost for ~20% power savings is the right trade for unattended boxes.

---

### d261012-egpu1: How should the Maco + AG02-dock + V100 OCuLink eGPU sets be housed in the rack?
**Decided:** 2026-10-12 04:53

**Context:** Brian 2026-10-12. Options discussed: 3U shelf, closed 3U chassis, 4U ventilated space. The AG02 is an open-frame dock (22.5x11x6cm); the V100 stands ~11-12cm tall in it. A closed 3U chassis leaves ~10mm of air above the passive card with no airflow path. Two sets fit in 3U on a shelf but with only ~1-2cm clearance.

**Decision:** 4U ventilated shelf space — both sets on one shelf in 4U (45x40cm footprint), giving the V100s ~6cm of air. NOT a closed 3U chassis. Rationale: the AG02 is open-frame by design; enclosing it defeats its cooling model, and the passive V100 needs airspace, not a lid. Spends 4U of frame budget (Frame B has 12U free). CONTINGENT on the V100 eGPU plan going ahead.

---

## Topic: d261011

### d261011-epyc6: Should the Colibri NVMe tier use DRAM-less NVMe drives (e.g. Lexar NM790 2TB)?
**Decided:** 2026-10-11 03:33

**Context:** Brian asked Spencer to make the call 2026-10-11. NVMe tier serves Colibri 3-tier inference weight offload (1T MoE Q3 = 470.6GB), read-dominant, large-block expert/layer weight reads. Alternative: Samsung PM9A1 2TB datacenter-OEM at ~5x the price (browser-verified $579/ea).

**Decision:** YES — buy DRAM-less (NM790 2TB or equivalent). Rationale: (1) workload is large-block sequential reads, the DRAM-less strong suit; (2) ~5x price gap for an estimated 10-15% real-world difference in this pattern; (3) failure is low-stakes — weights are reloadable; (4) 1500 TBW endurance is plenty for read-dominant use; (5) savings fund parts that matter more. Hedge: if a future Colibri I/O benchmark shows random-read bottleneck, the PM9A1 is the tracked upgrade path in epyc_colibri_bom_prices.

---

## Topic: d261010

### d261010-epyc5: Quant policy by model size for the fleet?
**Decided:** 2026-10-10 22:25

**Context:** Brian proposed tiering quants by model size after noting the industry uses Q3 for the biggest models. Distinct from the standing no-IQ3 rule (which covers agentic-loop quality).

**Decision:** 1T params and up: Q3 quants only. 500B to 1T: Q4. Under 500B: Q6. Encoded in dealsdesk scenario_config.json (quant_policy=brian-20261010); sweep evaluates each model at its policy quant.

---

### d261010-epyc2: RAM spec for the EPYC Colibri builds: 512GB (8x64GB) or 256GB (8x32GB)?
**Decided:** 2026-10-10 22:11

**Context:** Brian mused about 512GB systems, then judged 32GB sticks more realistic for used-market sourcing.

**Decision:** Stay with 8x32GB DDR4-3200 RDIMMs (256GB, 8-channel, one DIMM per channel).

---

### d261010-epyc1: Keep the strict 3x-onboard-M.2 filter for SP3 Colibri boards, or allow 2x + carrier card?
**Decided:** 2026-10-10 22:11

**Context:** Brian wants 512GB-class RAM systems with 3x M.2 NVMe on the motherboard for Colibri on EPYC Rome. Only the HUANANZHI H12D-8D is verified with 3x onboard M.2; the Supermicro H12 family is 2x.

**Decision:** Yes — keep the filter STRICT: 3+ NVMe M.2 slots physically on the motherboard. PCIe carrier cards do not count.

---

### d261010-epyc4: Buy the HUANANZHI H12D-8D bundle from SZJN Security Store on AliExpress?
**Decided:** 2026-10-10 22:11

**Context:** Listing vetted 2026-10-10: 83.3% positive feedback, one 1.0/5 review (wrong RAM shipped, seller refused fix), CPU/RAM sold used, seller requires pre-order quotation so displayed prices are not honored, spec table sparse/contradictory.

**Decision:** No — reject this seller/listing. The H12D-8D board model itself stays on the table as the only verified 3x-M.2 SP3 option, to be sourced from a reputable seller.

---

### d261010-epyc3: Which GPUs for the all-AMD Colibri EPYC build?
**Decided:** 2026-10-10 22:11

**Context:** Brian wants to stay all-AMD (EPYC + Radeon under ROCm, one coherent stack per box). 16GB class, four cards.

**Decision:** 4x AMD RX 6800 16GB (RDNA2). Mature ROCm support; verify Colibri HIP build before purchasing.

---

### d261010-mantis3gpu: Mantis-3 GPU: RTX 3090 24GB or Tesla V100 32GB?
**Decided:** 2026-10-10 04:36

**Context:** Mantis-3 = analysis box (Sonic-class local model). Market check 2026-10-09: V100 32GB now runs lower than the 3090; Sonic Q6 (~28-29GB) fits 32GB not 24GB. Mantis-4 already dual V100 32GB (2026-10-07).

**Decision:** Dual Tesla V100 32GB — same as Mantis-4. 4x V100 32GB total to source (2 per box). Passive cooling: verify X79 airflow per box.

---

### d261010-150bhome: Where does the DeepSeek 150B live long-term: MS-02/B50 or EVO-X5 Pro?
**Decided:** 2026-10-10 03:38

**Context:** Live pricing 2026-10-10: MS-02/B50 build ~$4,950 (DDR5 memory-crunch pricing collapsed its old advantage); EVO-X5 Pro $6,799 (192GB+2TB). Throughput est: ~1 tok/s tiered on B50 build vs ~3-4 tok/s resident on EVO-X5 (arithmetic, not measured).

**Decision:** EVO-X5 Pro is the best long-term 150B home on current knowledge (Brian: "in what we know currently" — measured benchmarks could revise). Sequencing: MS-02/B50 in Phase 6 as the affordable on-ramp, EVO-X5 later (Phase 9) when revenue or need justifies it. No purchase yet.

---

### d261010-x5cluster: What is the end-state goal for the EVO-X5 in the fleet?
**Decided:** 2026-10-10 03:38

**Context:** Roadmap Phase 11. EVO-X5 Pro verified: up to 4 units daisy-chain via USB4 V2; 4x 80mm-wide units fit side-by-side in 2U; dual 10GbE per node; GMKtec claims 320B LLMs locally on the cluster.

**Decision:** 4-node EVO-X5 Pro cluster in a 2U rack (Phase 9 unit becomes node 1; add 3 more): nodes daisy-chained via USB4 V2, dual 10GbE per node external into the fleet fabric. ~640GB+ pooled memory for 320B-class. The fleet's flagship inference tier (Phase 12). Flexibility: 4x independent 150B instances OR pooled cluster. GATED ON ECOSYSTEM READINESS (Brian 2026-10-10, not on revenue): network, power/cooling, proven multi-node software, ops/DASH, Phase 9 complete first. Distant future.

---

### d261010-x3test: EVO-X3: buy one to test, or wait?
**Decided:** 2026-10-10 03:38

**Context:** EVO-X3 (128GB/395, OCuLink, blade, ~$3,600): no 4U-rack role (form factor); multi-unit builds need the 42U rack + top shelf + permanent home.

**Decision:** Buy ONE X3 early to test and evaluate (platform, OCuLink eGPU, 150B) — roadmap Phase 8. Units 2+ are Phase 13: open 42U rack top shelf with custom 3D-printed blade mounts, gated on a permanent home. Gate chain: permanent home -> 42U rack -> top shelf -> X3 fleet.

---

### d261010-b70place: Where do Arc Pro B70 GPUs belong in the fleet?
**Decided:** 2026-10-10 03:12

**Context:** Brian 2026-10-10: dual B70 is not for the MS-02, but stays in the fleet on bigger iron.

**Decision:** Dual B70 goes on Xeon and AMD servers; single B70s on OCuLink eGPU adapters (the EVO-X3 has the port; EVO-X5 eGPU goes over USB4 V2 — the X5 has no OCuLink port, model mix-up resolved 2026-10-10). Never on the MS-02.

---

## Topic: ms02u

### ms02u-b70-150b-1007: MS-02 GPU configuration (SUPERSEDED)
**Decided:** 2026-10-10 03:01

**Context:** Decided 2026-10-07, superseded 2026-10-10.

**Decision:** SUPERSEDED 2026-10-10 by d261010-ms02gpu and d261010-b70place: MS-02 is internal Arc Pro B50 only; dual B70 moves to Xeon/AMD servers.

WHY DISCARDED (Brian 2026-10-14, his words): dual B70 belongs on server boards designed to handle dual or more GPUs, not on an MS-02 build that isn't really and honestly built for that. Principle: match the build to the chassis it was designed for.

---

## Topic: d261010

### d261010-ms02role: What is the MS-02/B50 build for in the fleet?
**Decided:** 2026-10-10 02:56

**Context:** Brian corrected 150B-only framing: with B50 + 128GB RAM + 2x 4TB NVMe the box has broader potential. 8B/32B models live elsewhere in the fleet (Mantis nodes, k11-alpha).

**Decision:** MS-02/B50 is the fleet 70B-and-up inference node. 70-72B class runs well (partial offload). It runs the 150B as the low-cost on-ramp right now — not the ideal long-term home.

---

### d261010-ms02gpu: MS-02 GPU configuration
**Decided:** 2026-10-10 02:53

**Context:** Fleet roadmap Phase 6. MS-02 Ultra (Core Ultra 5 235HX) + 128GB DDR5 + 2x 4TB NVMe.

**Decision:** Internal Arc Pro B50 only: 235HX + 128GB DDR5 + B50 16GB + 2x 4TB NVMe. Fleet 70B-and-up inference node; runs the 150B as the low-cost on-ramp.

---

## Topic: scale

### scale-gate-1007: When do we scale up scraping egress (proxies, more IPs)?
**Decided:** 2026-10-07 14:59

**Context:** Hardware architecture session 2026-10-07. Cloudflare per-IP limiting was the real 12-30k/day MSV ceiling; throughput = per-IP allowance x egress IPs. Egress today: gamma, node zero, k11-alpha (3 free IPs).

**Decision:** We scale up when we are making money. No proxy/egress spend until the operation generates revenue. Same philosophy as the 2026-10-05 no-outbound-calling-until-revenue decision.

---

## Topic: epyc

### epyc-names-1007: What do we call the DDR4 EPYC GPU boxes? What about the name Zeus?
**Decided:** 2026-10-07 14:59

**Context:** Hardware architecture session 2026-10-07. K11-Zeus was a paper plan (2x EPYC 7252, 6x MI50) named by unknown party; Brian asked who named it Zeus.

**Decision:** EPYC GPU boxes are named by silicon generation: Rome for Rome silicon, Milan for Milan, etc. The name Zeus is retired - Brian is a Christian and does not name anything after pagan gods. Standing rule: no pagan gods on anything ever; no NEW Greek/Roman mythology names. Mantis/Hornet (insects God created), Echo (NATO letter), Rome/Milan (cities) are all clean.

---

## Topic: mantis

### mantis-num-1007: How are the Mantis (DDR3) nodes numbered? Where do the new builds and DL380s land?
**Decided:** 2026-10-07 14:59

**Context:** Hardware architecture session 2026-10-07. Brian declared explicit numbering. Mantis = DDR3 (name encodes RAM generation).

**Decision:** Mantis-1..4 = the four X79 builds (capped, never more). Mantis-5..8 = the four new dual-LGA2011 builds from 8x spare E5-2650 v2 (5=MSV scraping+Vera, 6=SearXNG workers+AI analysis, 7/8=scraper overflow proposed). Mantis-9 = DL380 Gen8 1 (dedicated PostgreSQL, MSV/enrichment). Mantis-10 = DL380 Gen8 2 (self-hosted Supabase + fleet backup). Supersedes loose Mantis-5+=DL380s mapping.

---

## Topic: aoostar

### aoostar-mesh-261007: Build the Aoostar agent-home + inference mesh architecture?
**Decided:** 2026-10-07 06:46

**Context:** Morning design session 2026-10-07 (Spencer + Brian). Architecture: 2x owned 24GB Aoostar GEM10 as agent homes (Altair lean chat-brain appliance with custom Colibri-fork harness; Meghan executive workstation with own Postgres/n8n/AnythingLLM); 16GB units as Sonic workhorses + scheduler; Node Echo as shared-services box; deterministic mesh router; Colibri for fit on homes, Strata for speed on NVIDIA iron.

**Decision:** Yes - build it. Sequence: Echo spec survey first, then Aoostar bring-up + stock Colibri benchmark with decision gate (fallback: llama.cpp + gpt-oss-20b per aoostar-gptoss-q6), then custom harness, Meghan home, Echo migration, scheduler. Altair maintains the harness fork.

---

## Topic: dec

### dec-20261007-scope1: Blog network starting scope: 100 or 1000 blogs?
**Decided:** 2026-10-07 01:02

**Context:** 2026-10-05 Brian scaled the ambition from 100 to possibly 1000 blogs. 2026-10-07, after the content-factory strategy was drafted (200 articles/day capacity model), Brian set the starting scope. Rationale in Brian's words 2026-10-07: 100 blogs because one X79 can write the 200 daily articles with ~9 hours to spare, and those 9 hours go to optimization (QA passes, social posts, meme teases, distribution).

**Decision:** START with 100 blogs. 1000 blogs remains a horizon, not the plan. The 5-flagship validation gate stays as the on-ramp: prove write-improve-maximize-traffic on 5, then scale the factory to the full 100.

---

### dec-20261007-cf1: How should one X79 content-factory node spend its 24h?
**Decided:** 2026-10-07 00:57

**Context:** 100-blog network at 2 articles/blog/day = 200 articles/day (~2,700 tokens each). One dual-M40 X79 node produces ~320 articles/day at ~10 tok/s, leaving ~9h/day surplus. Discussed 2026-10-07 with Spencer; Brian specified the operating model.

**Decision:** One X79 node: (1) writes the 200 daily blog articles first (2 per blog x 100 blogs); (2) spends the remaining ~9h improving those articles (QA/rewrite passes), writing social posts, meme teases, and other content-maximizing strategies per the memes-tease/blog-pays-off/email-captures funnel. Quality passes before distribution.

---

### dec-20261004-brf1: What is the standing format for Brian's recurring briefings, and which channel does each use?
**Decided:** 2026-10-04 21:12

**Context:** Brian designed the full weekly briefing rhythm on 2026-10-04: Mon/Tue 5pm, Wed/Thu/Fri 10:30pm, Sunday 7:30pm.

**Decision:** CHANNELS: Mon/Tue 5pm go to Telegram via Altair's bot (only Telegram briefings all week — no TUI access on the bus). Wed/Thu/Fri 10:30pm and Sunday 7:30pm happen on Altair's TUI, handed to Altair via knowledge_bridge. FORMAT (standing briefing-conversation protocol, Altair conducts): 1) SUMMARY as one send (today bullets + tomorrow line, no issues yet); 2) ISSUES one at a time — present, ask Brian for feedback, follow-up questions on his feedback until satisfied, then next issue; 3) after issues, Altair asks its OWN questions one by one. On one-way Telegram each step is its own send in order.

---

### dec-20261004-lg1: Should LiveGood be added to the CryptoStreemz lineup?
**Decided:** 2026-10-04 18:41

**Context:** Emerged from the CryptoStreemz lineup discussion 2026-10-04; LiveGood ($9.95/mo, 2x15 matrix, 2.2M members) was considered but its income-claim marketing trips the perception test and its crypto-payout claim is unverified.

**Decision:** No. Brian will NOT promote LiveGood. It remains in the ecosystem only as SEO strategy fodder, competitive research, distributor scraping, and related strategies. Never add it to any skin lineup.

---

### dec-20261004-adb1: Who may read Altair's private database (the altair DB on k11-alpha)?
**Decided:** 2026-10-04 05:57

**Context:** Brian clarified the access rule for the Altair-specific database while placing the affiliate_intel schema there.

**Decision:** Spencer, Meghan, Lyra, Mavity, DealsDesk and other major workers/agents may all READ the altair database. It is NOT public — no public exposure of its contents.

---

### dec-20261004-adb2: Should successbrian-os give each user their own private altair-style database?
**Decided:** 2026-10-04 05:57

**Context:** Brian set the product direction: private per-user databases for user-specific workflows and business data.

**Decision:** Yes. successbrian-os should let each user create their own unique altair database — private tables/schemas relating to their specific workflows and business. This is a multi-tenancy product feature, not yet built.

---

## Topic: 150b

### 150b-off-alpha-1004: Should the DeepSeek 150B goal worker (altair-goal-loop) be removed from k11-alpha?
**Decided:** 2026-10-04 05:30

**Context:** Brian switched the local workhorse to Qwen3.6-35B-A3B (Sonic) on 2026-10-03. The old DeepSeek 150B goal worker (altair-goal-loop.service) was still enabled and running, potentially conflicting with the Qwen task worker.

**Decision:** Yes - remove DeepSeek 150B / altair-goal-loop from k11-alpha immediately (stopped and disabled 2026-10-04). Keep the option open to run and test 150B somewhere else on the ecosystem in the future.

---

## Topic: dec

### dec-20261003-a3b-opt: Keep Qwen3.6-35B-A3B as the workhorse model and optimize speed+quality via code/process tweaks instead of switching models?
**Decided:** 2026-10-03 20:12

**Context:** Brian 2026-10-03, after reviewing a Facebook post about a 2xA100 build running Qwen3.8-27B and a Spencer evaluation comparing it to the current Qwen3.6-35B-A3B workhorse (successbrian_os.reports id 22). Brian: 'I know Qwen 3.6 35B A3B isn't the smartest, but I want to tweek the code, the processes and tweek as much as possible to run workflows that optimize speed and quality.' Aligns with standing hardware principle: improvements from Python code and ecosystem integration, never bigger hardware or cloud spend.

**Decision:** Yes — optimize the A3B in place: server flags (speculative decoding, quant A/B incl. the Q4_K_M already on disk, batch pinning, KV cache type), plus workflow routing (penny/morpheus for easy work, A3B for hard), per-task reasoning budgets. A/B trials with a fixed task battery, one change at a time; live-server restarts need Brian's timing call.

---

### dec-20261003-os1: Should successbrian-os help its users research topics, build game plans, and file the resulting tasks/events into its project management system?
**Decided:** 2026-10-03 05:20

**Context:** Stated by Brian 2026-10-03 while setting up the local AI agent stack research goal (sbos_goals 12912) and the interview-webinar goal (12913). The OS should take a research topic, do the research, build the game plan, and put events and tasks into the main PM system (sbos_goals / sbos_projects / tasks / life_calendar / project_gates). successbrian-os is a public product for generic solopreneurs, so this workflow should become a reusable capability, not a one-off.

**Decision:** Yes. Research -> game plan -> PM filing becomes the standard workflow. Prove it end-to-end on the AI agent goal first, then spec it as a reusable OS module.

---

## Topic: aoostar

### aoostar-gptoss-q6: Model/quant for planned 8x Aoostar 24GB nodes?
**Decided:** 2026-10-02 20:40

**Context:** gpt-oss-20b Q8 (~21GB) too big for 24GB with OS+KV cache.

**Decision:** gpt-oss-20b Q6_K (~16GB), llama.cpp Vulkan. HW not purchased yet.

---

## Topic: dec

### dec-20261002-sub1: Should blog posts be reviewed before posting, or auto-posted?
**Decided:** 2026-10-02 19:19

**Context:** Friday Substack cadence during Idemia shift; applies to all blog posts.

**Decision:** Brian reviews every blog post before it is posted. Draft-for-review mode; no auto-posting.

---

## Topic: altair

### altair-q-escalation: How should Altair handle things it does not know?
**Decided:** 2026-10-02 13:32

**Context:** Per-project profiles cannot cover everything. Brian specified a tiered escalation.

**Decision:** 4-tier: (1) check project profile + codebase, (2) research it (web/docs), (3) stage question for Gemini or Spencer, (4) stage for Brian one at a time. Brian only sees what nobody else could resolve.

---

### altair-proj-profile: How should Altair manage context across many projects?
**Decided:** 2026-10-02 13:32

**Context:** Brian wants Altair to plan/write/debug/QA code across 40+ projects (SaaS sites, SEO blogs, DealsDesk, system upgrades) without scatter, run through GitHub. Survey found 11 projects (4 synced to GitHub, dealsdesk missing remote, saas/sites still planned).

**Decision:** Each project gets its own profile (rules, game plan, architecture, conventions) living in its GitHub repo. Altair loads the project profile when working on that project. Registry table: successbrian_os.projects_registry.

---

## Topic: dealsdesk

### dealsdesk-gh-wire: Wire DealsDesk to GitHub?
**Decided:** 2026-10-02 13:32

**Context:** DealsDesk live at /home/dealsdesk (8.3G) had .git but no remote; private repo successbrian/dealsdesk existed empty.

**Decision:** Remote added (git@github.com:successbrian/dealsdesk.git). NOT pushed yet — uncommitted changes pending Brian review. .env and .price_cache/ are gitignored, safe.

---

## Topic: kilo

### kilo-rm-000052: Remove remaining KiloCode services hitting kilo.ai (Brian 2026-10-02)
**Decided:** 2026-10-02 12:19

**Decision:** Done: stopped+disabled+deleted kilo-gateway.service (unused proxy to api.kilo.ai) and meghan-alpha-kilocode.service (old KiloCode Meghan CEO, redundant since Oct 1 OpenClaw rebuild). No kilo.ai traffic was actually flowing; kilo edge still blocks k11 IP. pipeline-healthcheck.service left in place — verified it never contacts kilo.ai (stale description only).

---

## Topic: alt

### alt-cap-000051: Fix Altair's side of the jive capture feed (Brian 2026-10-02)
**Decided:** 2026-10-02 12:05

**Decision:** Done by Spencer: Altair's Hermes plugin already captured every turn via its post_llm_call hook — the feed was never missing, just fragile. It shelled out to the decommissioned KiloCode helper and swallowed all failures silently. Repointed to canonical successbrian-os/tools/jive/capture.py; failures now log warnings instead of vanishing. Verified end-to-end in the real hermes venv. Original plugin backed up in place.

---

## Topic: jive

### jive-sbos-000050: Should jive become an official successbrian-os module and run only when needed?
**Decided:** 2026-10-02 10:48

**Context:** k11 cleanup 2026-10-02: jive.py was running every 30 min from the decommissioned KiloCode workspace, writing junk summary rows on idle runs; its capture feed froze 2026-10-01 when the old session hooks died.

**Decision:** Yes. Moved to successbrian-os/tools/jive/ (commits bf61fb5, bc14cf8), watermark-based on-demand worker, capture.py as sanctioned ledger writer, cron repointed, original quarantined to ~/.quarantine/20261002-jive/. Capture-hook spec sent to Altair (bridge 16966); he wires per-turn captures into his Hermes loop.

---

## Topic: manila

### manila-trip-onhold: December Manila trip to see Gina
**Decided:** 2026-10-02 04:57

**Context:** Brian 2026-10-02 confirmed: on hold is the decision. Originally planned Dec 2026, put on hold Sep 27 conversation, confirmed as formal decision Oct 2.

**Decision:** ON HOLD. The Dec 4-18 placeholder in the life plan is not active.

---

## Topic: skin

### skin-product-map-100: Skin to product mapping
**Decided:** 2026-10-02 04:54

**Context:** Brian 2026-10-02 correcting the income stream map. AnythingLLM workspaces confirm: TrafficStreemz, CryptoStreemz, AegeanVedaFlow as separate MLM/Network Marketing skins.

**Decision:** Three skins, three lanes: TrafficStreemz leads to Zilara. CryptoStreemz is the crypto lane (signals, analytics). AegeanVedaFlow is the Oliabo lane. Skins are marketing front-ends, not the products. Oliabo is part of AegeanVedaFlow, not TrafficStreemz or CryptoStreemz.

---

## Topic: ght

### ght-replacement-mlgs: GHT replacement pick
**Decided:** 2026-10-02 04:51

**Context:** Brian 2026-10-02 picked from GHT replacement shortlist. Replaces dropped Gotta Have Traffic.

**Decision:** My Lead Gen Secret - 30/mo plus 30 one-time setup. Closest done-for-you traffic analog to GHT.

---

## Topic: doc

### doc-vs-decision-time: How to resolve document vs reality mismatches
**Decided:** 2026-10-02 04:49

**Context:** Brian 2026-10-02: need decision dates to check if a document was written before the decision.

**Decision:** Check decision_timeline.py for the topic first. If the document predates the decision, it is not a conflict, just old. Update the doc with the decision date.

---

## Topic: drop

### drop-ght-focus-zilar: Income stream focus
**Decided:** 2026-10-02 04:42

**Context:** Brian 2026-10-02 during conflict-resolution session. GHT was $25/mo or $125/mo (Quint) in the original TrafficStreemz 5-stream plan.

**Decision:** Dropping Gotta Have Traffic (GHT). Current focus: Zilara + GotBackup.

---

## Topic: altair

### altair-no-private: Altair: no private system
**Decided:** 2026-10-01 20:39

**Context:** Brian 2026-10-01: the Sep 26 weekly-rhythm was invisible because it only existed in Altair-local SBOS.

**Decision:** Altair must not keep a private SBOS/system. All knowledge (decisions, learnings, session recaps, intel, second-brain) lives in the shared ecosystem tables (ecosystem_central) — never only in Altair-local sqlite/md stores. Migrate existing private stores in; quarantine originals, do not delete.

---

## Topic: sat

### sat-blast-rhythm: Saturday 12-hour blast rhythm
**Decided:** 2026-10-01 20:37

**Context:** Brian 2026-09-26 chat with Altair; recorded as SBOS goal #12081. Backfilled to shared table 2026-10-01 per Brian: document in the ecosystem, not just SBOS.

**Decision:** Weekly Saturday 7am-7pm intense work blast: CREW2 shift 7am-3:30pm + rest to 7pm. Ecosystem drives background work, zero pings during shift/rest, tight recap ~7pm.

---

## Topic: echo

### echo-nocolibri-1001: Should Colibri run on Node Echo?
**Decided:** 2026-10-01 17:57

**Context:** Node Echo = Xeon E3-1230 v6 + Supermicro X11SSL-F (16 PCIe lanes, 1x M.2, 6x SATA). Lane count cannot support 3-4x NVMe striped Colibri plan.

**Decision:** No. Node Echo is the infra node (16 planned services, GTX 980 utility GPU, bulk SATA storage). Colibri host decision remains open: Xeon Gold 62xx build, Aoostar Maco HX 470, or X79.

---

## Topic: meghan

### meghan-rebuild: Rebuild Meghan, strip what is not needed?
**Decided:** 2026-10-01 03:46

**Context:** Brian 2026-10-01: rebuild her, strip out what is not needed.

**Decision:** Done 2026-10-01. Model: local Morpheus (kilo.ai 403 from home IP was the root cause of her unavailable errors). Heartbeat: 30-min OpenClaw wake + deterministic systemd pass. Stripped: kilo.ai provider, telegram config, broad DB grants (least-privilege now), dead briefing pipeline. New: intel_buffer inbox, ceo_heartbeats proof-of-life. Left: gateway restart to load her new cron job.

---

## Topic: agent

### agent-integration-5: How are the agents integrated as a product?
**Decided:** 2026-10-01 03:25

**Context:** Brian 2026-10-01: make it a better product.

**Decision:** Five upgrades live 2026-10-01: shared work_queue (claim/ack); Lyra writes ecosystem_needs directly; ceo_directives table is Meghans steering wheel; AGENT_CONTRACT.md (generic, public repo); Spencer treated as scarce tier (routine to code/Altair/Lyra). Gap: Meghan does not read the bridge (5/161) - her inbound channel still unknown.

---

## Topic: build

### build-solves-map: How does DealsDesk avoid duplicate work when a need pops up?
**Decided:** 2026-10-01 03:20

**Context:** Brian 2026-10-01.

**Decision:** dealsdesk.build_solves maps each build to the ecosystem needs it addresses (with why). The daily audit flags uncovered needs for triage; covered needs never spawn duplicate plans. 11 links seeded.

---

## Topic: triage

### triage-to-dealsdesk: What happens when something is stuck in the ecosystem?
**Decided:** 2026-10-01 03:17

**Context:** Brian 2026-10-01.

**Decision:** Altair + Spencer + Meghan triage it: resolve, convert to a successbrian_os.ecosystem_needs row (read by DealsDesk), or escalate to Brian one at a time. OS ecosystem_needs is the single demand truth (26 rows).

---

## Topic: dealsdesk

### dealsdesk-autonomy: How autonomous is DealsDesk with ecosystem questions?
**Decided:** 2026-10-01 03:14

**Context:** Brian 2026-10-01.

**Decision:** Fully autonomous in ANSWERING: dealsdesk_responder.py tries deterministic strategies (deal check, budget, buy timing) and answers only with fresh data and high confidence. Unanswerable questions go to Brian one at a time. NEVER autonomous in purchasing: every buy is Brians call.

---

## Topic: who

### who-voices-questions: Who may ask Brian questions directly?
**Decided:** 2026-10-01 03:13

**Context:** Brian 2026-10-01.

**Decision:** Only Spencer or Altair voice questions to Brian (sweeper/outbox or check-ins). Meghan and Lyra write to pending_questions but never address Brian directly. surfaced_by tracks who asked.

---

## Topic: ask

### ask-queue-4agents: Which agents use the pending_questions queue?
**Decided:** 2026-10-01 03:12

**Context:** Brian 2026-10-01.

**Decision:** Spencer, Altair, Meghan, Lyra: all four can ask Brian via the queue (one at a time via sweeper). Every answered question auto-copies into altair.brian_learnings via trigger; all agents read those learnings.

---

### ask-queue-20261001: How should agents handle things they cannot answer themselves?
**Decided:** 2026-10-01 03:11

**Context:** Brian 2026-10-01.

**Decision:** Log them in successbrian_os.pending_questions (shared Spencer/Altair queue). Surface to Brian ONE AT A TIME via the sweeper (3x daily). Between passes, research open questions: attach options, mark researched, or resolve.

---

## Topic: public

### public-generic-20261: What may go into the public successbrian-os repo?
**Decided:** 2026-10-01 03:06

**Context:** Brian 2026-10-01: public product discipline.

**Decision:** Everything public — code, schemas, docs — must work for a GENERIC entrepreneur. Brian-specific customizations live outside the public git repo as a local overlay. No personal fleet data, pricing, or identifiers in public commits.

---

## Topic: why

### why-table-20261001: How should rationale be tracked for build items?
**Decided:** 2026-10-01 02:41

**Context:** Brian 2026-10-01: track multiple whys per item for future agent analysis.

**Decision:** dealsdesk.item_whys: one row per why per item (aspect: selection/price_target/timing/status_change/general; source: who recorded). item_why_latest view shows the newest. Rule: anything that sets or changes an item writes its why.

---

## Topic: watt

### watt-vs-budget-20261: Wattage vs budget tradeoff?
**Decided:** 2026-10-01 02:39

**Context:** Brian 2026-10-01

**Decision:** Prefer lower wattage unless exorbitantly cost-prohibitive. Early stages may require excessive wattage to protect the budget. Solver scores 2-year TCO and flags budget tension instead of deciding.

---

## Topic: epyc

### epyc-timing-20261001: EPYC build timing?
**Decided:** 2026-10-01 02:39

**Context:** Brian 2026-10-01

**Decision:** Build ONE 256GB EPYC training system ASAP for model training. 2nd/3rd+ EPYC systems wait for expected 7402/SP3 price drops — be picky on pricing for those.

---

## Topic: no

### no-hardcoded-price: Should the solver hardcode prices?
**Decided:** 2026-10-01 02:39

**Context:** Brian 2026-10-01

**Decision:** No. Prices live in dealsdesk.market_prices and move with the market. Watch percentage changes against smart trend measures; watch news/intel to anticipate pricing trends and time purchases; expected drops factor into build priorities/timing.

---

### no-windows-tax-20261: Pay for Windows licenses or bundled extras?
**Decided:** 2026-10-01 02:39

**Context:** Brian 2026-10-01

**Decision:** No. Windows 10/11 tax is worth /bin/bash — stripped for Linux anyway. Same for any bundled extra he would strip and replace: compare on effective price of what he keeps.

---

### no-low-health-buys: What is the policy on buying used components with degraded health?
**Decided:** 2026-10-01 02:33

**Context:** Brian 2026-10-01, generalizing the drive health rule.

**Decision:** We do not buy low-health batteries or low-health storage drives. Same bar as drives: under 70% health or unknown health = reject, no exceptions.

---

## Topic: drive

### drive-health-scale: How should used drive prices scale with drive health?
**Decided:** 2026-10-01 02:32

**Context:** Brian 2026-10-01: sliding scale pricing targets based on health of the drives.

**Decision:** Sliding scale in dealsdesk.drive_price_tiers: 95-100% -> 70% of new, 90-94% -> 55%, 85-89% -> 40%, 80-84% -> 30%, 70-79% -> 20% steal-only, under 70% or UNKNOWN health -> reject. Never buy a drive blind. Health from SMART via drive_valuator.py.

---

## Topic: nvme

### nvme-gen4-20261001: Should DealsDesk default to Gen 4 NVMe, and when is Gen 3 acceptable?
**Decided:** 2026-10-01 02:31

**Context:** Brian 2026-10-01: Gen 4 is the better ecosystem asset even in a Gen 3 slot.

**Decision:** Buy Gen 4 NVMe by default; Gen 3 only on a steal (under half of Gen 4 street price, i.e. < 4 for 1TB).

---

## Topic: buildtrk

### buildtrk-20261001: How does the ecosystem track builds, prices, and budgets?
**Decided:** 2026-10-01 02:15

**Context:** DealsDesk held build docs as static markdown; deal pipeline hunted flips, not build parts.

**Decision:** DONE 2026-10-01 ~02:20 Spencer built it into DealsDesk routine: dealsdesk.builds canonical (25 builds), alert loop on systemd timer, dead gens deprecated-not-deleted. Altair lane: repair stale price_history feed (0/56 refreshes failing), Phase 3 upgrades, deal_flags vet destination.

---

## Topic: rack4u

### rack4u-20261001: What goes in the 4U rack case (final topology)?
**Decided:** 2026-10-01 01:39

**Context:** 4U case: MS-02 Ultra 235HX + 8x Aoostar 24GB + in-case NAS/extended storage. Network: cheapest 16-port 2.5GbE unmanaged switch (keepLiNK ~68 or Vimin ~16); one cable per node, no bonding. MS-02 10GbE port stays free for future use.

**Decision:** MS-02 Ultra 235HX (image gen/video edit/B50 box; Colibri node when GPU idle; 128GB DDR5-4800 target starting 2x32GB; 1 NVMe growing to 4) + 8x Aoostar 24GB (parallel Colibri 150B inference fleet, MS-02 as faster primary with 128GB RAM) + in-case NAS as ecosystem cold storage (model library, media vault, backups, QLoRA datasets) on 2.5GbE. Fleet LAN: 10 ports used (NAS+MS-02+8x Aoostar), 1 uplink to home network, 5 free for growth. Open items: rack cooling/thermals, power budget for 9 nodes + NAS + switch.

---

### rack4u-net-20261001: How is the 4U rack networked?
**Decided:** 2026-10-01 01:24

**Context:** 4U case: MS-02 Ultra 235HX + 8x Aoostar 24GB + in-case NAS, all on one 16-port 2.5GbE switch (single cable per node, no bonding).

**Decision:** In-4U NAS/extended storage on 2.5GbE as device 10 on the 16-port fleet switch (no 10GbE needed: spinning-disk arrays cannot saturate 2.5G). Role: ecosystem-wide cold storage - model weight library (150B, GLM 5.3 391GB INT4, quants), media vault (B50 image output, video projects, webinar recordings, blog-network assets), backups (AnythingLLM library, k11-alpha configs, node images), QLoRA training datasets. Hot data stays on local NVMe. MS-02 10GbE port stays free for future use.

---

## Topic: ms02u

### ms02u-role-20261001: What is the MS-02 Ultra 235HX box for?
**Decided:** 2026-10-01 01:11

**Context:** Core Ultra 5 235HX barebone (90). Future Arc Pro B50 LP (16GB, 70W, ~00 street, 49 MSRP) in Gen5 x16 slot when budget allows. B70 does not fit (full-height, 230W over the ~140W GPU power budget).

**Decision:** Primary: image generation + video editing box (B50). Secondary: Colibri inference node when the GPU pipeline is idle. Storage tiers: hot model weights on local NVMe (striped), cold bulk storage on NAS / extended storage box over the onboard 10GbE. Grows over time: 2x32GB RAM now -> 4x32GB, 1 NVMe now -> 2 striped -> dual-M.2 carrier for 4 total.

---

### ms02u-nvme-20261001: NVMe storage plan for the MS-02 Ultra 235HX Colibri box?
**Decided:** 2026-10-01 01:03

**Context:** 235HX has 2 onboard M.2 2280 PCIe 4.0 x4 slots (4 slots is 285HX-only via its NIC card). PCIe 5.0 x16 slot supports bifurcation for a future quad-M.2 carrier card.

**Decision:** Start with 1 NVMe. Add a 2nd onboard later (stripe RAID 0 for Colibri weight streaming). Later: quad-M.2 carrier card in the PCIe 5.0 x16 slot (only slot with x4/x4/x4/x4 bifurcation) to reach 4+ NVMe drives. Note: that slot is also the low-profile GPU slot, so quad-NVMe and dGPU are either/or.

---

### ms02u-ram-20261001: What RAM configuration for the MS-02 Ultra 235HX build?
**Decided:** 2026-10-01 01:01

**Context:** MS-02 Ultra (Core Ultra 5 235HX) barebone at 90 Newegg sale 2026-10-01. Board max DDR5-4800, 4x SODIMM slots, non-ECC only on 235HX. 256GB via 4x64GB sticks unaffordable at current spiked DDR5 prices.

**Decision:** 128GB DDR5-4800 SODIMM target (4x32GB, e.g. Crucial CT32G48C40S5), non-ECC. START with 2x32GB (64GB); add the other two sticks later. 256GB deferred until DDR5 prices cool.

---

## Topic: X79

### X79-20260927-13: Is blog hosting limited to the four X79 nodes?
**Decided:** 2026-09-27 14:47

**Context:** No — many nodes throughout the ecosystem will run blogs, not just the X79s. Decided 2026-09-27.

**Decision:** Fleet-wide hosting fabric. Blogs are distributed across all capable nodes (X79s, K11s, EPYC, etc.). Blog-to-node placement becomes a scheduling problem — Lyra's domain as health monitor and workflow organizer. The CMS must be fleet-aware: blogs can move between nodes. Database topology (central vs distributed) is now a bigger design question for Altair.

---

### X79-20260927-12: When and how do we launch the CMS publicly?
**Decided:** 2026-09-27 14:45

**Context:** Timing question from X79-20260927-11, decided 2026-09-27.

**Decision:** Public from day one. Framed as a beta: old DDR3 hardware that primarily runs AI inference, and oh by the way also serves as many blog domains as we can throw at it. The pitch is efficiency — every watt doing double duty. Inference is the main job; the entire blog network is the side gig. The budget constraint is the story.

---

### X79-20260927-11: Do we open-source the custom CMS?
**Decided:** 2026-09-27 14:43

**Context:** Brian decided 2026-09-27: yes, publish publicly on GitHub.

**Decision:** Yes — the CMS core goes public on GitHub. Private stays private: blog content, keyword/SEO strategies, affiliate configurations, API keys, and ranking tactics. Open: license choice (GPL vs MIT vs AGPL), publish timing (build-in-public from day one vs working release first).

---

### X79-20260927-09: How do we handle WordPress plugin functionality?
**Decided:** 2026-09-27 14:42

**Context:** No WP compatibility layer. Instead: read the plugins we want, adapt/rebuild their features natively into the custom CMS.

**Decision:** Cherry-pick, don't compat. For each plugin we want (SEO, schema, sitemaps, affiliate, etc.), read its approach and reimplement the functionality natively in our CMS. No WordPress core fork, no plugin API surface to maintain. Smaller build, cleaner codebase, no inherited cruft.

---

### X79-20260927-10: How are the four X79 nodes organized?
**Decided:** 2026-09-27 14:42

**Context:** Hardware stays identical (test-once-deploy-four-times). Software workload is organized by plugin/feature profile: blogs are assigned to nodes based on which adapted-plugin features they need.

**Decision:** Identical hardware, specialized software profiles. Each node runs the plugin set its assigned blogs need. Keeps per-node memory footprint lean (no unused plugin code loaded) and isolates plugin issues to one node's blog set. Open: one shared database vs per-node database — Altair to recommend.

---

### X79-20260927-08: What CMS architecture serves the SEO blog network?
**Decided:** 2026-09-27 14:40

**Context:** Not static sites. Brian wants database-driven, custom-built off WordPress concepts: SEO-focused, marketing-focused, able to run WordPress plugins, one system + one database serving many blog domains.

**Decision:** Custom multi-tenant CMS: one system, one database, many domains (domain-scoped content). Database-driven, SEO/marketing-first, WordPress-plugin compatible. This is a significant software build — Altair's domain. Replaces the static-vs-WordPress question.

---

### X79-20260927-07: Do the X79 nodes serve the SEO blog network directly?
**Decided:** 2026-09-27 14:38

**Context:** Originally framed as batch content generation + background worker jobs. Brian clarified 2026-09-27: the X79s will SERVE the SEO blogs.

**Decision:** Yes. Each X79 node is a production web host for ~25 blogs (100 blogs / 4 nodes). This makes uptime, SSL, deployment pipeline, and backups first-class requirements — not just batch throughput. The M.2 boot drive + CPU threads allocation now has a concrete job: serving live traffic. Static-site vs WordPress architecture still open (see question for Brian).

---

### X79-20260927-05: What workload do the X79 nodes serve?
**Decided:** 2026-09-27 14:30

**Context:** Not interactive chat. Batch content generation for the 100-blog network and related properties.

**Decision:** Batch content factory: blog posts, web page sales content, video scripts, email sequences. Nobody waits interactively — throughput over hours matters, not latency. ~10 tok/s = ~100+ articles per node overnight. Also absorbs AnythingLLM nightly maintenance (dedup, embeddings, hygiene) offloaded from k11-alpha.

---

### X79-20260927-04: Where does Shakespeare (70B) live permanently?
**Decided:** 2026-09-27 14:30

**Context:** Shakespeare needs ~40GB at Q4. Dual M40 = 48GB VRAM. Originally considered interim; Brian corrected to permanent.

**Decision:** Shakespeare's permanent home is the dual-M40 X79 node. "Always home for Shakespeare." 70B Q4_K_M (~40GB) fits in 48GB with headroom for context. ~8-12 tok/s at 150W power limit.

---

### X79-20260927-06: What is the hardware sourcing principle going forward?
**Decided:** 2026-09-27 14:30

**Context:** X79-SERVER V1.3 boards are Chinese aftermarket with no manual and unknown provenance. Brian will not buy mystery hardware again.

**Decision:** No more mystery hardware. Future buys are known-quantity only (K11s, EPYC from Core 4, anything with a real manual). The X79s get documented as a community use case for existing owners — "here's what I built, here's what worked" — NOT a buying recommendation. Spirit is generosity, not a warning label. All four builds as identical as possible for test-once-deploy-four-times.

---

### X79-20260927-02: What is the X79 storage layout?
**Decided:** 2026-09-27 14:30

**Context:** Each board has 1x onboard M.2, 2x small PCIe slots (Gen 2) for NVMe adapters, plus SATA ports. Triple-stripe vs split debated.

**Decision:** Boot from single motherboard M.2 NVMe (simple, reliable, I/O isolation). 2x Gen 2 NVMe striped via PCIe adapters as model volume (~4GB/s, 4TB). SATA SSD for databases/active scrape data, SATA HDD for logs/archives/cold storage. Full tiering: NVMe (hot) / SATA SSD (warm) / HDD (cold). Do NOT triple-stripe all three — keep OS isolated from model streaming I/O.

---

### X79-20260927-01: What is the final X79 node architecture?
**Decided:** 2026-09-27 14:30

**Context:** Four X79-SERVER V1.3 dual-LGA2011 boards (Chinese aftermarket, no manual). Each has 2x Xeon E5-2650 v2, 4x DDR3 DIMM slots (64GB max), 2x PCIe Gen 3 x16 slots, 2x smaller PCIe (likely Gen 2) slots, 1x onboard M.2 NVMe.

**Decision:** Four identical dual-role nodes. Per node: 2x GPU for inference + 2x Gen 2 NVMe striped (RAID 0) for a Colibri-streamed model + 1x motherboard M.2 NVMe (single, boot) + remaining CPU threads for web hosting/scraping. No phase transition — inference AND worker jobs simultaneously from day one. Long-term ecosystem design.

---

### X79-20260927-03: Is the Tesla M40 still the right GPU for the X79 nodes?
**Decided:** 2026-09-27 14:30

**Context:** M40 24GB at ~$105-150 used ($5/GB, cheapest 24GB path). P40 24GB at ~$220-300 (better arch, ~2x price for ~30-50% more throughput). $400-700 cards (3060 12GB, A4000 16GB, 3090 24GB) cannot provide 48GB across two slots for 70B.

**Decision:** M40 stays. 2x per node (48GB VRAM), power-limited to 150W each via nvidia-smi (decode is VRAM-bandwidth bound, ~10 tok/s holds at 150W; only prefill slows). Buy 7 more M40s (~$125 each) for uniformity across all four nodes. P40 premium does not pay back for batch inference.

---

## Topic: k11

### k11-inference-only: Where do K11-Alpha non-inference workloads and Node Zero services relocate?
**Decided:** 2026-09-15 21:00

**Context:** K11-Alpha currently hosts Postgres (ecosystem_central, people_unified), enrichment pipelines, agents, scrapers, AnythingLLM. Node Zero (srv1485029) hosts n8n.

**Decision:** K11-Alpha is being dedicated to AI inference as soon as possible — its RAM/CPU are reserved for the local model fleet. All non-inference workloads currently on K11-Alpha must be cleared off and relocated. Node Zero is being given up (NOT renewed) — n8n and everything on it must relocate too. Altair coordinates the migration plan; every agent inventories its own footprint and proposes a target home.

---

## Topic: no

### no-batch-delete: May Altair batch-delete or batch-modify skills, files, configs, DB objects, or services without reading each item and checking references first?
**Decided:** 2026-09-15 19:14

**Context:** Sep 13 2026: Altair mass-deleted ~50-60 skills under the max-autonomy mandate, sweeping up legitimate ones including hermes-agent (which 119 cron jobs depend on). It sat silently broken for 2 days. Root cause: no per-item read + no reference check + hard delete (no trash).

**Decision:** NO. Never batch-delete or batch-modify without reading each item and checking what references it. Always quarantine to ~/.hermes/skill-trash/ instead of hard delete. Any deletion of more than one item must be done ONE AT A TIME with a report between each. Verify nothing broke after. Encoded in SOUL.md anti-patterns + skill destructive-change-safety.

---
