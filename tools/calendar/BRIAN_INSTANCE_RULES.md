# Brian instance calendar rules

SCOPE: These are BRIAN-SPECIFIC features of Brian's version of his
calendar — configuration of his instance, NOT SuccessBrian OS product
features. Another owner's instance anchors the same machinery to
their own week. (Brian, 2026-12-05 04:51 CST.)

## The Wednesday sitting, and why it rolls Wednesday to Wednesday

Brian's week (verified on record):
- Crew 2: Mon/Tue office + Thu/Fri/Sat WFH, 07:00-15:30.
  **Wednesday is the only weekday with no Crew 2 block.**
- Idemia: Wed/Thu 17:30-02:00, Fri 19:00-07:30, Sun 02:00-14:30.

The weekly decisions sitting (weekly_planning slot: Wednesday 10:00 CT)
lives in the Wednesday gap: after Tuesday's Crew 2 ends (15:30) and
before Wednesday's Idemia starts (17:30).

WEDNESDAY'S OWN SHAPE (Brian, 2026-12-05 04:54 CST):
- 10:00-14:00 — work intensive: the sitting, errands, ecosystem work.
  The sitting lives INSIDE this block and must END by 14:00.
  WHAT FILLS IT (Brian, 2026-12-05 04:54 CST): anyone he needs to
  call, errands (a trash run is his named example), and everything
  else he needs to do — ranked by priority and worked in that order.
  It is his weekly catch-all work block, not sitting-only time.
  STANDING ITEMS for the block (Brian, 2026-12-05 04:56 CST):
  trash runs, scheduled appropriately — the Wednesday frame is his
  chosen slot for them; a grocery order (also a good time for it);
  and sometimes runs to the Bountiful Harvest food shelf.
- 14:00-17:00 — REST for the Idemia shift. A shift-anchored rest span
  (same family as the Friday and Sunday anchors): it exists because
  the 17:30 Idemia shift exists; no sitting, prep, or scheduled work
  runs into it. No other day in the week
holds a window of this kind — Thu/Fri carry both jobs, Sat is Crew 2,
Sun is Idemia + the deep-weekly rest window, Mon/Tue are office days.

RULE (Brian, 2026-12-05 04:50 CST: "the weds issues roll weds to weds
unless something HAS TO go on a specific day or Brian dies painfully"):
a Wednesday-sitting item that is missed or not immediately critical
carries forward to the NEXT WEDNESDAY (+7 days) — never to the next
day, and never onto a one-off free day. This is a specialization of
the carry-forward law (2026-10-27): the carry target for sitting-class
items is the next occurrence of the only window that can hold them.
Exceptions: an item bound to a specific date keeps its date (FIRM in
calendar_gates terms); a true emergency overrides.

First application: the missed 2026-12-02 sitting (Oliabo leads +
sending home/rules, DEC2-DECISION-SHEET D1-D15) sits on Wed 2026-12-09.

## December-January notes (Brian, 2026-12-05)

- Thu 2026-12-31: likely works until 02:00 (his standing Thu Idemia
  shape). A 00-12 shift on Jan 1 was therefore not takeable.
- Christmas Day (Fri 2026-12-25): Brian plans to spend it with Kari
  and Savannah in Spring Lake Park — chill family time. On his
  life_calendar as a personal event.
- Fri 2027-01-01: likely off Crew 2 and Idemia (all Christmas/NY
  overtime slots taken by others). A work day by his choice: ecosystem,
  blogging (the ClawBox article beat), and settling major pressing
  issues. On his life_calendar as a personal event.
- Brian reviews his Dec/Jan schedule during his Sat 2026-12-05 Crew 2
  shift; differences to the normal flow get recorded as he reports
  them.

## The 6:40 cutoff — Saturday morning after the Friday Idemia shift (Brian, 2026-12-05)
On the morning after the Friday 19:00 Idemia overnight shift, pressing
work is done by 06:40. The 06:40-07:00 window is Brian's transition:
move the Idemia laptop off the desk, bring the Crew 2 laptop onto the
desk to switch jobs, and eat a quick breakfast before the 07:00 Crew 2
start. Deadlines landing on that morning are set to 06:40, never 07:00.
A Saturday Crew 2 shift creates this shape also (Brian, 2026-12-05):
the gates code fires the span on either trigger - a Friday-evening
Idemia shift the night before, or a shift starting 07:00 that
Saturday (the Crew 2 signature).
(Brian-instance rule, like the Wednesday rules — not a product feature.)
At 07:00 the ecosystem records what Brian completed by the 06:40
cutoff and works out a way forward from the new assets (blogging
assets or others) those completions created — Brian is on his Crew 2
shift by then; the thinking waits for him in chat.

## Wiring (2026-12-05)
The 6:40 cutoff is implemented in calendar_gates.py as
_transition_spans(): when a Friday-evening Idemia shift is on the
calendar, Saturday 06:40-07:00 is a protected span in the gap finder,
and Saturday-morning work carries the 06:40 effective deadline.
The Wednesday 14:00-17:00 rest is coded in _sleep_spans()
(Brian, 2026-12-05): it fires only on a Wednesday Brian is off
Crew 2 (no daytime shift) that carries the 17:30 Idemia shift.
Planners (Altair, Meghan, weekly_planning) read this file for the
Brian-instance rules and meet them in the gates code.
