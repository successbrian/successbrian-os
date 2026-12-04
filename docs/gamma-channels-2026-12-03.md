# Gamma channels — protocol (built 2026-12-03, Brian's direction)

Problem: alpha could reach gamma only two ways — work orders on
the bus (job-shaped, store-and-forward) and general filings in
the shared record (slow, easy to miss). No messages, no
conversation, no addressed inbox. This document is the contract
for the two channels built alpha-side on 2026-12-03, and the
asks that need the gamma establishment's side.

## Channel 1 — the bus message lane

- A message is a `bus.events` row: `event_type='agent_message'`,
  `source='spencer'`, `target='gamma'`, `priority=4`.
- Payload JSON: `{"to": <agent name>, "subject": ..., "body":
  ..., "reply_via": "outbox:agent_message_reply"}`.
- Sender helper (alpha): `sbos_common.bus_message(to, subject,
  body)`; pending list: `sbos_common.gamma_messages_pending()`.
- REPLY CONVENTION (gamma side, to implement): when the
  addressed agent answers, write one `successbrian_os.outbox`
  row, `message_type='agent_message_reply'`, body JSON:
  `{"in_reply_to": <bus event id>, "from": <agent>, "body":
  <the reply>}` — and mark the bus event `done`.
- Unanswered messages are metered by the loose-ends auditor
  (loop `gamma-messages-unanswered`, 7-day budget).

## Channel 2 — named inboxes in the shared record

- A filing addressed to a gamma agent carries the marker
  `INBOX: <agent>;` at the start of its capture context line in
  `atlas.scattered_captures`.
- Sender helper (alpha): `sbos_common.file_for_gamma(agent,
  title, body)` — the fingerprint door applies (no duplicates).
- Poll (gamma side): `SELECT ... WHERE context LIKE
  'INBOX: <agent>;%'` — helper on alpha:
  `sbos_common.gamma_inbox_pending(agent)`.
- Known inboxes: `meghan-gamma` (the establishment lead).

## Asks for the gamma establishment (filed in Meghan's inbox)

1. Teach gamma's bus worker the message lane: claim
   `agent_message` events and reply per the convention above.
2. A shared Telegram room (Brian, Spencer, gamma's agents) —
   the conversational channel already specified in the Gamma
   Foreman design (docs/gamma-foreman-design-2026-12-03.md).
3. A scoped, non-root account on gamma for alpha's agents:
   read host state, deploy and manage model servers (e.g. a
   Morpheus instance) in one designated directory, no access
   to other tenants, no credential stores. Exact scope to be
   agreed with the establishment before any use.

## Rails

- Messages are conversation, not orders: they move no money,
  send nothing outward, and change no standing rule.
- Both channels are additive; the work-order lane
  (`reap_infer`) is untouched.
