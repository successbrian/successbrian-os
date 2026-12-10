---
name: viral-meme-builder
description: Build a sharp, square, post-ready viral meme graphic in Brian's BREAKING format, with one loud claim, concrete proof, plain-language callouts for non-tech readers, and one destination at the bottom.
version: 1.0.0
tags: [meme, social-media, content, viral, facebook, substack]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Viral Meme Builder

Build one square meme graphic that stops the scroll, makes one sharp claim, proves it with concrete numbers, translates it into jobs a non-tech reader understands, and sends the reader to one destination. Codified from Brian's live build on 2026-12-09, the 5 GPU cards on a $200 server meme, plus his earlier meme section rules.

## Format

- Build square, 1 to 1, as a clean still image.

  - Strip all screenshot furniture from the source image, including phone status bars, browser bars, marketplace price tables, and app buttons.
  - A screenshot with clutter reads ugly at feed size, no matter how good the claim is.

- Stack five sections in this order, each in its own container with clear space between them.

  - Red BREAKING banner at the top.
  - Yellow claim band under it.
  - Hero product in the center.
  - Grey proof box under the product.
  - Black destination bar at the bottom.

- Give each section one intent only.

  - Never break up the core meme with a counter, an ask, or branding.
  - Keep the meme, the proof, and the destination visually separate so a reader never has to work out which part is which.

## The Harris idea

- Borrow the shape of a news post that already works.

  - The red BREAKING banner borrows news authority and stops the scroll before the reader judges the claim.
  - Keep one loud claim, one image, and one destination. Strip every other context the source post carried.

- Swap the engine to fit Brian's audience.

  - Harris used outrage. Brian's tech memes use curiosity and a loophole instead.
  - The reader reaction to aim for is "that should not be possible, tell me how", not anger.

- Treat the graphic as the top of the Flow.

  - Facebook is the attention step and Substack is the read and capture step.
  - The black bar carries the destination, for example "Read successbrianhub.substack.com for details".

## Sharpness

- Make the yellow claim one direct imperative sentence in Brian's exact words when he gives them.

  - Worked example, "Add 5 GPU cards to one $200 server!"
  - Use a concrete noun and a concrete number from the actual piece. A specific claim is a filter, the readers who know why the number is impressive are the readers Brian needs.

- Do not use POV framing.

  - Brian ruled he does not like POV in these memes on 2026-12-09. Write the claim straight.

- Do not use a generic slogan in place of the specific claim.

  - A topic slogan fits any post and pulls nobody in particular. The article specific claim pulls the right people.

- Put proof, not hype, in the grey box.

  - Worked example, first line "Example:", second line "Five 32GB V100 cards is 160GB VRAM", third line "Can run LLAMA 3.1 or DeepSeek V4 Pro".
  - Do the arithmetic and check it before it goes on the graphic. Five times 32GB is 160GB.

## Spice — riding a live argument

- A meme lands hardest when it sits on top of a conversation the audience is already having. Before building, check what the relevant groups and pages are arguing about right now, and let the meme touch that heat — full treatment in the `survivor-meme` skill, where Brian codified it on 2026-12-09.
- The graphic itself stays factual and neutral: measurements, photos, one claim. It never prints a side in the argument. The argument then happens in the comments, where it is engagement, and Brian is the host of the room, not a combatant in it.
- Never draft Brian a caption or follow-up comment that takes the side the graphic carefully didn't. That spends the neutrality the design bought.

## Prices

- Show only the one anchor price Brian approves, and no other price anywhere on the graphic.

  - In the worked example the only price is the $200 server.
  - Remove the seller price for the adapter and every other price from the source listing. A second price undercuts the headline claim and gives the reader a different argument to have.

## Callouts for non-tech readers

- Add two colorful callout bubbles, one on the left of the hero product and one on the right, when the piece has two named tools or models with different jobs.

  - Worked example, left in teal "LLAMA for sales copy writing", right in purple "DeepSeek for planning & coding".

- Translate specs into jobs in the callouts.

  - Tech readers get the claim at the top and the proof at the bottom, with numbers and model names.
  - Less tech readers get the middle in plain language. They do not need to know what a V100 is if they can read what the machine does for them.
  - Keep both layers on the same graphic. Sharp for the builders, clear for the rest, neither layer dumbs the other down.

## The hero product

- Make the product look clean, shiny, brand new, and high resolution, like a premium product shot that cost a million dollars.

  - Polish the metal, clean up the slots in gold, give the heatsink a clean machined finish, and light it against a dark glowing tech background so it pops.
  - Clean and exciting beats busy. Pull sparks and effects back if they start to look messy.

- Protect the product identity while polishing it.

  - The polished product must still be the source product, with the same slot count, the same host card, and the same cables.
  - Reject any regeneration that invents a different product, for example a GPU sitting on a different board. A pretty wrong product is a failed meme.

## Brian's edit style

- Expect Brian to edit one band or one element at a time, in short fragments.

  - His fragments name the section by color, for example "in yellow", "grey", and "black", followed by the exact text for that section.
  - Apply only the change he named and keep every other section locked.

- Replace all of the text in a named section with his text, and add nothing else to that section.

  - The first pass at the grey and black change appended his lines under the old text and put his destination line under the black bar instead of inside it. That is the failure to avoid.
  - When his wording is ambiguous, add a short context note to the image tool that spells out replace versus append and inside versus below, then verify the result against his words.

- Present each version and wait for his next fragment.

  - He builds by reacting to a real render, not by approving a plan. One change, one render, one presentation.

## Text accuracy

- Read every word on the finished render letter by letter before presenting it, and check domains character by character.

  - Image generation repeatedly added an extra s to successbrianhub.substack.com in this build, across several regenerations.
  - A wrong domain on a destination bar sends the whole Flow nowhere, so this check outranks how good the graphic looks.

- Fix a mangled word or domain directly on the image instead of regenerating the whole graphic.

  - Cover the old text with a rectangle in the bar color using `muse.exec` with Python and PIL, then redraw the correct text in the bar font color with DejaVu Sans Bold.
  - Build a domain by joining its parts in code, for example "success" plus "brian" plus "hub", so a typing slip cannot re-enter. Verify the joined string and its length in the script output before saving.
  - Keep the redraw inside the original bar, centered, at a size that fits the bar width.

## Verify before presenting

- Open the finished file with `muse.read` and inspect it yourself.

  - Check the format is square, the product still matches the source, only the approved price appears, no POV wording remains, and each section carries only its own text.
  - Check the callouts sit left and right of the product and name the right job for each model.
  - Say plainly in your reply what changed in this version, in one or two sentences. Do not re-send a caption or an offer Brian did not ask for on an edit turn.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
