# Skin marketing systems — future planning (filed 2026-12-05)

Status: FUTURE PLANNING. Design-stage material from Brian's working
session on the morning of 2026-12-05 (08:04–08:52 CST), filed at his
order ("write all this out into my ecosystem as future planning
related to the skin marketing systems"). Items Brian dictated are
marked as his definitions; everything else is proposal and survey
evidence, NOT rulings. Nothing here authorizes a build, a purchase,
a domain registration, or a launch. The skins sit under the
TrafficStreemz umbrella and inherit its launch law (reliable hosting
+ finished code before anything counts as launchable).

The skins and price points in play:
- BYOP skin — $19.95/mo (design in formation; see the BYOP plan)
- TrafficStreemz — $30/mo (the umbrella's first launch)
- Sibling skins: TrafficStreemz, CryptoStreemz, AegeanVedaFlow —
  shared machinery, separate brands.

## 1. The paid services catalog (Brian's dictation, 2026-12-05)

Brian, 08:31 CST: "our paid services include: link tracking - to
track clicks, track individual clicks, manage new destinations,... ;
and we also offer some funnel management services."

Three service lines as of this filing:
1. **Link tracking** (section 2)
2. **Funnel management** (section 4)
3. **Blogging support tools + posting queue** (section 5)

## 2. Link tracking service

### The market (survey evidence, section 6 has the full picture)
Two tiers exist today. Short/branded links (Bitly, Rebrandly,
Short.io, Pretty Links): a tidy link and a click count. Click
trackers (ClickMagick ~$79/mo entry in current listings, Voluum
~$119/mo, RedTrack): follow the click through to the sale, bot
filtering, split tests — built for paid-traffic affiliates.
Neither tier resolves activity to a named person with follow-up
attached.

Nowsite's Insite was the exception aimed at direct sellers:
per-contact unique tracking links, instant notifications when a
video is watched or an email/text opened, reminders auto-set
(Nowsite's own 2021 whitepaper). The survey found Insite has
vanished as a named feature from Nowsite's current offer; the
function survives, if at all, as unnamed engagement signals inside
a company-deployed product a distributor cannot buy directly.

### The service shape (Brian's design, 2026-12-05)
- One fairly short root domain (NOT yet chosen or registered).
  Each user gets a subdomain off it (theirname.root.com/...).
  Wildcard DNS + wildcard certificate make subdomains free to
  mint; subdomains give branding for the user and isolation for
  the operator (one user's trouble suspends one subdomain).
- If they want, users brand over it with their own domain (CNAME
  to the service; certificates issued automatically). This is the
  feature Bitly/ClickMagick gate behind paid tiers — here it is
  the premium tier from day one.
- Destinations are data, never baked in. When an offer closes,
  the user repoints the link — to the next offer, an evergreen
  page, a "missed it" page. Every copy ever sent (old emails,
  group posts, printed flyers, QR codes) keeps working. Scheduled
  flips ("at midnight this goes to the waitlist page"), a kill
  switch, and a full change log (who/when/from-what/to-what) fall
  out of the same mechanism.
- This is the go system productized: the canonical link map stays
  on alpha; the public face serves the redirect (per the standing
  go-system guardrail).

### Per-individual tracking via systeme.io (Brian, 08:27 CST)
Paired with systeme.io: the go system mints a unique link per
recipient per campaign; systeme.io sends (engaged contacts only,
per Brian's standing rule); the click resolves to the person, so
opens/watches/visits accumulate against a named contact and feed
the intent model (tribe vs buying). Known limitation, shared with
Nowsite's design: a forwarded email attributes the next person's
clicks to the original recipient. What the layer adds over
systeme.io's native per-contact click reports: the identity lives
on OUR links across every channel (email, text, social, print)
and feeds OUR follow-up system instead of staying in their
dashboard.

### The standing risk
A link service lives on its root domain's reputation. One
phishing link can get a root domain blocklisted for every user.
Structural mitigations: closed paid user base only (never a free
public shortener — also on the survey's do-not-promise list),
destination checks on new links, per-user kill switch. This is a
permanent operating cost of the service, not a launch task.

## 3. The n8n interface (Brian's question, 08:42 CST)

If the link tracker is interfaceable with n8n, clicks stop being
only measurements and become triggers:

- **Click events out** (webhooks/API): a click — resolved to a
  person — can fire any n8n workflow: a Telegram ping to the
  seller ("Maria just opened your offer link, third time this
  week"), a tag in their contacts, a follow-up sequence started
  in systeme.io, a second-brain entry.
- **Control in**: n8n can mint links and change destinations
  programmatically — a new systeme.io campaign auto-creates its
  per-recipient links; an offer ending in a vendor system flips
  every affected link. Scheduled flips become a special case of
  something general.
- **Behavior-driven follow-up**: the intent model (tribe vs
  buying, endurance, fading) runs as live automation instead of a
  report someone must read.
- Users never touch n8n: they get prebuilt recipes on the hosted
  system, working while they are away. n8n is already a
  sanctioned SBOS machinery home, so the tracker is SBOS
  machinery with a product face, not a bolt-on.
- Honest limit (recorded with the idea): webhooks themselves are
  not novel (ClickMagick/Bitly enterprise emit them; a technical
  user could approximate pieces with their own n8n). The moat is
  per-person identity + the intent model + hosted recipes for
  people who will never run a server.

## 4. Funnel management (Brian's definition, 08:32 CST)

Brian, verbatim: "allows them to name a funnel ; then to manually
add the steps and how those steps are managed... just essentially
a tool for them."

Scoped DOWN on purpose: a self-serve tool, user-driven. The user
names a funnel, adds the steps manually, and sets how each step
is managed. The system provides structure and memory — the
funnel, its steps, their management choices, in one place. It is
NOT a done-for-them funnel service and not the (a)/(b)/(c) menu
Spencer proposed (hosted funnel pages / funnel analytics /
link-wired funnels); Brian's definition governs. One optional
connection, noted not baked in: a step may point at one of the
user's tracked links, and then the funnel view can show movement
step to step.

## 5. Blogging support tools + posting queue

### The posting queue (feasibility checked 2026-12-05)
The queue half (drafts, scheduling calendar, per-account queues,
approval flow) is ours to build; it slots into the content system
(the campaignsdesk publications spine), each skin running its own
accounts and queue on shared machinery. The posting half splits
by platform door:
- **Wix — clean.** Official Blog API: create drafts (incl.
  bulk), publish, schedule. The blog fleet lives on Wix; this is
  the strong leg. Caveat from the survey: Wix's own App Market
  already hosts scheduler apps ($7–$46) and TinyLinks ($4.99),
  so a Wix-only queue is not a differentiator by itself.
- **Substack — browser door only.** No public API exists (even
  Buffer publishes only Substack Notes, never long-form posts).
  Automation = an agent working the editor: workable, brittle,
  labeled honestly, never sold as an "integration." Substack
  itself sets NO daily posting limit (its FAQ: "There's no limit
  on how many times a day you can post"); the practical limit is
  subscriber inbox fatigue — every post emails the whole list.
- **Medium — closed.** No new API integrations since 2023, and
  Brian's Medium account is suspended (appeal-or-park still an
  open question). Out until both change.
- WordPress, Ghost, dev.to, Hashnode have real posting APIs if a
  skin ever publishes there.

### The wider blogging tool catalog (Spencer's proposals, 08:17)
Grouped by job; all proposals, none ruled:
- **Planning**: carry-forward content calendar (missed posts
  reschedule, never vanish); topic planner with competitor scan
  + readership analysis (Brian's own standard for his blogs);
  series/cluster builder (core article + SEO doors linking in).
- **Production**: draft generation in the user's voice/themes;
  clean-copy checker (measuring words, claims flagged without a
  source); cover/title-card maker in a fixed house style.
- **Publishing**: the queue above; repurposing (one article ->
  Substack version, social posts, short audio); internal-linking
  assistant wiring new posts into older ones.
- **Protection**: FTC/claims checker for MLM users (income
  claims, disclosures); per-user never-promote list enforced
  across drafts; backup/export of everything published (the
  Medium suspension is the cautionary tale).
- **Growth**: fleet analytics on the visits -> contacts ->
  revenue chain in plain words; "write this next" from actual
  performance; lead capture on every post (join pages, intent
  signals, tribe separated from buying).
- **The wrapper**: it all runs while they are away and is
  managed by chatting — the Altair pattern.

## 6. Survey evidence (2026-12-05; full report filed beside this doc)

Full survey: docs/affiliate-services-survey-2026-12-05.md
(~5,850 words, prices cited from vendor pages).

- **Stack contrast**: a lean solo stack at entry tiers — Short.io
  Pro $18 + systeme.io Startup $17 + Buffer 3 channels $18 + Opus
  Clip $15 + Linktree $7 + Koala $9 — totals **$84/mo**; with
  ClickMagick Starter ($79) instead of a shortener, **$145/mo**;
  fuller stacks pass **$175/mo**. So $19.95 = 24% of the lean
  stack; $30 = 36%.
- **Price anchors the audience already pays**: Nowsite $9/$19 to
  reps, Teamzy $29.99, AI Matrix Spillover $30/mo.
- **The three gaps** (what nobody bundles for this audience):
  (1) per-person link tracking sold to the distributor;
  (2) a posting queue that publishes long-form;
  (3) the combination — person-aware links + funnel registry +
  long-form queue — at one $19.95–$30 price. Explicit NON-gaps
  (never claim them): branded short links, social scheduling,
  link-in-bio — all served at $5–$9.
- **MarkoMax — identified**: markomax.com, AI social-media
  creation/scheduling/autoposting in the GVO / Joel Therien
  orbit; distributed through GotBackup, NowOS, and as the
  yearly-plan bonus inside AI Matrix Spillover ($30/mo). No
  public price list (a GotBackup blog put it at $10/mo — dated
  promoter copy, current standalone price UNVERIFIED); no API
  documentation found. It occupies "AI posts your social media"
  at the $30 point but does no link tracking, funnel management,
  or blog posting.
- **systeme.io**: real public API + webhooks (max 10/account,
  HMAC) + Zapier/Make — the natural sending partner for
  per-recipient links. Its affiliate API is limited to offer
  settings (a dedicated affiliate API is UNVERIFIED).
- **Vate Life**: verified live against plan.vateplan.com —
  Basic $13 + $12/mo, Pro $88 + $12/mo, Elite $188 + $12/mo,
  VIP $500/yr (WA Cast from Pro, TG Cast from Elite, Leads
  Catcher VIP-only). NO public API/webhooks/Zapier surface: a
  bundle companion, never an integration.
- **Do-not-promise list**: no email product (integrate with
  systeme.io instead); no ClickMagick-depth ad attribution; no
  Substack "integration"; no Medium; no Vate Life integration;
  no AI avatar generation (HeyGen alone retails $24–$29); no
  GoHighLevel-class suite; no community hosting (Skool $9); no
  free public shortener tier.

## 7. Open items (nothing here is ruled)

- The short root domain for the link service: not chosen, not
  registered. (successbrian.com registration is separately still
  an open question.)
- Bundle composition per price point: the survey maps what FITS
  at $19.95 and $30; which services land in which skin is
  Brian's call, one at a time.
- Whether the posting queue's Substack browser door ships at all,
  and how it is labeled.
- PM registration: DONE 2026-12-05 (Brian asked whether it was
  wired in; it was not, docs only - now it is). PM project
  `skin-marketing-systems` (pm_projects, owner spencer, status
  active - the PM table has no planned status; the Atlas node
  carries planned), Atlas proj:skin-marketing-systems with
  edges part_of proj:trafficstreemz, extends
  proj:sbos-content-system, feeds launch:trafficstreemz-30; both
  docs registered as Atlas doc nodes (documents / supports); a
  project_filed event sits in ecosystem_events per the PM master
  contract.
- Related standing designs this touches: the content system
  (tools/content/CONTENT_SYSTEM_SPEC.md), the go system + events
  spec (tools/events/EVENTS_SYSTEM_SPEC.md), the DashNex public
  face businesses, the BYOP skin plan, positioning-2027
  (docs/positioning-plan-2027.md).
