---
name: survivor-meme
description: Build a square, Fiji-forward Survivor episode meme for Brian — show-themed masthead, one poll or claim headline, a real-photo story panel, an episode-proof strip, remaining players as real labeled photos, and Brian's blog as the only destination. Includes the spice rules for riding a live representation argument.
version: 1.0.0
tags: [survivor, meme, social-media, content, fiji, episode-recap, poll]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Survivor Meme Builder

Build a square, Fiji-forward *Survivor* episode meme for Brian: a show-themed masthead, one poll or claim headline, a real-photo story panel for the player being discussed, an episode-proof strip in its proper place, the remaining players as real labeled photos, and Brian's blog as the only destination. Codified from Brian's live build on 2026-12-09, the *Survivor 51* Episode 12 / Thien An meme, versions 1–11.

Use this skill instead of the generic viral meme format when the subject is *Survivor*. The worked example renderer is `render_survivor51_ep12_v11.py` in this folder.

## Non-negotiables

- **Real photos for real people.** Never present an AI illustration or an AI "likeness" as a castaway. If Brian asks whether a face is really that person, the answer must rest on a verified source photo, not on trait-matching.
- **Verify every photo's identity before compositing.** Use a captioned source (CBS / Paramount, Parade, TV Insider, Seat42F episode galleries, a cast-bio image set) and cross-check the same person in at least two photos. Embedded EXIF descriptions on CBS stills often name the pictured player — read them when available.
- **Verify the episode facts before drawing text.** Vote count, who won immunity, who voted for whom, finale date, and loved-ones identities come from episode reporting, checked in the same pass. Do not build text from memory of the broadcast alone.
- **The bottom bar is always Brian's blog.** It carries the destination and nothing else: `Read successbrianhub.substack.com for details`. Never put a winner pick, a score, or an opinion in the bottom bar — Brian's question "who is your winner?" in chat is a question to the assistant, not meme text, unless he explicitly says to put it on the graphic.
- **Deterministic text.** Render text with PIL (DejaVu Sans Bold), not an image generator, so names and the domain cannot be mangled. Build the domain by joining parts in code (`"success" + "brian" + "hub" + ".substack.com"`), assert the joined string, and zoom-check the bottom bar before presenting.

## Canonical layout — 1600 × 1600 grid

Stack these sections in order, each in its own container with one intent. The grid below is the approved v11 layout; when a section moves, recompute every section below it instead of nudging.

| Section | Y range | Content |
| --- | --- | --- |
| Survivor masthead | 0–150 | Show-themed top, see below |
| Headline band | 150–340 | The poll / claim, Brian's words |
| Story hero | 340–900 | Subject photos + story text |
| Episode strip | 900–980 | Episode number + proof facts |
| Finalists header | 980–1042 | "THE FINAL FIVE - DEC 16 FINALE" pattern |
| Finalists photos | 1042–1386 | Real headshots, framed |
| Finalists labels | 1386–1480 | One first name per photo |
| Blog bar | 1480–1600 | Black destination bar |

- **Masthead is Survivor-themed, not BREAKING.** Dark jungle band, `SURVIVOR` in large orange, `SEASON 51` in white under it, a torch at each end, and an orange/teal tribal triangle trim along the bottom edge. Use BREAKING only if Brian explicitly asks for it on a Survivor graphic.
- **Headline band** is a yellow-to-orange sunset gradient carrying one question or claim in Brian's exact words when he gives them. Worked example: `WHO IS YOUR FAVORITE / TO WIN SEASON 51?`
- **The episode strip belongs directly under the story hero** — it is part of the subject's section, not a footer for the finalists. Worked example: `EPISODE 12 - MIKE WON IMMUNITY - DEVIN PROMISED HER FINAL FIVE`.

## The story hero

- Brian's preferred hero shape for a voted-out player: **photo left, text in the middle, photo right.**
  - Left photo is the wide one (620 px): a close-up that shows the player's face clearly and large.
  - Right photo is the narrow one (300 px), cropped tight on the same player — crop out other players who happen to be in the frame.
  - Middle panel (680 px) carries the name, the vote, and the story in short stacked lines.
- Worked example text stack: `THIEN AN` / `VOTED OUT 4-2` / "She got to see her dad Chi tonight - then got the Purple Kelly edit. Eric got the deleted scene. She got no story."
- A glamorous pre-game cast portrait and an in-game still of the same player can look noticeably different (makeup, lighting, hair, sun and dirt). That is expected; be ready to explain it from the sources, and prefer a pairing where at least one photo is an in-game still so recognition is instant.
- **Loved ones:** use a photo of the player with the loved one only when a verified published photo of the two together exists. If none can be found, say so plainly, use a verified solo photo, and put the loved one in the text instead. Never fabricate or AI-generate the pair photo.
- Calculate the text stack's end Y in the build script and print it; every line must end inside the hero panel. A clipped last line is a failed render.

## Finalists row

- Real cast headshots only, one per remaining player, labeled with first name (or established short name, e.g. Jelly, Sharonda).
- If two players look similar in a draft (Mike and Eric in v1–v4), the fix is real photos, not better AI faces. Mike has the lighter hair; with real photos the difference is obvious.
- Honor element-level rulings exactly — e.g. "get the hat off Mike" means the Mike photo shows no hat, in every later version.
- Frame each photo with alternating teal and orange borders on the sand background.

## Fiji / Survivor pop styling

- Palette: jungle greens and deep teal, sunset orange and gold, ocean teal, sand cream, hibiscus pink-red as a small accent only.
- Enhance every photo the same way before compositing: color ×1.22, contrast ×1.13, brightness ×1.04, sharpness ×1.55 (PIL `ImageEnhance`). Faces must stay natural — enhancement is not a redraw.
- Theme devices that worked: torch flames with a soft glow, tribal triangle trims, an ocean-wave pattern inside the episode strip, hibiscus flowers in the story panel corners, gold photo frames in the hero, sand texture under the finalist labels.
- Keep patterns subtle behind text: sparse, small, low alpha. A pattern that crosses letters is noise, not theme. If a decorative element reads as an artifact at feed size (stray marks beside a header), remove it.
- Give headline and white text a soft dark shadow where it sits on a gradient or photo; keep black-on-gold text shadowless and crisp.

## The spice — riding a live representation argument

Codified from Brian's read of the Episode 12 meme on 2026-12-09: "I stirred up some black/asian heat potentially too." A Survivor meme lands hardest when it sits on top of an argument the fandom is already having — most often a representation argument — without becoming an argument itself.

- **Find the live heat before building.** Check what the Facebook groups and fan pages are arguing about *tonight* about this episode: an under-edited player, a race or representation claim made on the show, a fanbase split. The Episode 12 heat was two-sided: Asian viewers talking about Thien An's invisible edit, and the argument over Sharonda's on-show race framing. One meme touched both because both players were in it.
- **Show, don't argue.** The graphic makes the under-represented player *visible*, not accused-over: face large, wide, and front-and-center (Brian's explicit direction for Thien An: "make it stand out strong that she is Asian — there is a lot of Asian talk on Facebook right now"). Visibility is the statement; the meme never prints a racial claim, an accusation against the show, or a side in the argument.
- **Back the heat with measurements, never rhetoric.** The proof on the graphic is countable: vote count, confessional totals, who got a deleted scene. Numbers are hard to fight with and keep the post defensible when the comments heat up. Judgment words and identity claims stay off the graphic entirely.
- **Treat every finalist identically.** The poll format is the shield: each remaining player gets the same real photo, the same frame, the same label size. A player at the center of a race argument (Sharonda in Episode 12) appears as one of five equals — no endorsement of her line, no attack on it. Her supporters and her critics both get a poll to argue in.
- **Brian is the host of the room, not a combatant in it.** The expected shape: the graphic stays neutral and factual, the argument happens in the comments, and the comments are engagement on Brian's post. Do not draft Brian a comment, caption, or follow-up that takes the racial side the graphic carefully didn't — that would spend the neutrality the design bought. If Brian asks for a comment, it stays on the measurements and the game.
- **Spice is seasoning, not the meal.** The meme still has to work for a follower who knows nothing about the argument: a clear poll, a documented story, real faces. If the graphic only makes sense inside the controversy, it is too hot and too narrow — rebuild it around the game facts and let the heat find it.

## Brian's edit style

- Expect short fragments naming one section or element at a time ("top…", "the left photo…", "that episode 12 banner…"). Apply only the named change, keep every other section locked, present the render, and wait for the next fragment.
- When a change displaces another section (moving the episode strip pushed the finalists down), recompute the grid, say plainly what moved, and check the whole square again.
- Do not add unrequested captions, offers, or extra text on an edit turn.

## Verify before presenting

Open the finished file with `muse.read` and inspect it yourself:

- Square 1600 × 1600, every section inside its band, no clipped or overlapping text.
- Every face is the real, correctly named person; labels match photos left to right.
- Episode facts on the graphic match the verified reporting (vote, immunity winner, date).
- Bottom bar contains only the blog destination; zoom it and read the domain character by character — `successbrianhub.substack.com`, 28 characters, no extra "s".
- No leftover text from earlier versions (an old winner pick, a duplicated headline) survives anywhere on the graphic.

## Worked example on record

- *Survivor 51*, Episode 12 "My Time Is Up" (aired 2026-12-09): Thien An Nguyen voted out 4–2 over Eric Macksoud; Mike Pinsky won his third immunity; Devin Way had promised Thien An final five; her father Chi was her loved one; finale December 16, 2026; final five Mike, Eric, Devin, Jelly, Sharonda.
- Final approved-direction render: `~/workspace/imagine_media/survivor-51-meme-v11-fiji-pop.png`.
- Reference photos used: `~/workspace/survivor51-refs/real/` (cast headshots for the final five; Parade close-up, TV Insider full-length, and Seat42F in-game still for Thien An).
