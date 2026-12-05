# Email Outreach Workflow
## For Oliabo Edina Event Invitations

### Account Ownership
- `oliabo.edina@gmail.com` — YOUR account alone. No other agent uses it.
- App password in `~/.hermes/profiles/oliabo-edina/secrets/gmail.env` (chmod 600)
- NEVER share the password via A2A, logs, session output, or with other agents.
- `successbrian.vault@gmail.com` — shared team inbox (ask Altair/Meghan for creds if needed).

### Daily Send Schedule (ramping to 450/day)
| Phase | Volume | Schedule |
|-------|--------|----------|
| Week 1 | 50/day | 6am-1pm hourly (7/hr) |
| Week 2 | 100/day | 6am-2pm hourly (12/hr) |
| Week 3 | 200/day | 6am-4pm hourly (20/hr) |
| Week 4+ | 450/day | 6am-9pm hourly (30/hr) |

### Email Format
- **From:** oliabo.edina@gmail.com
- **To:** Each unique lead
- **CC:** brian.lathe@outlook.com (EVERY email)
- **Subject:** Personalized — reference their profession or hook
- **Signature:** "Meghan, Brian Lathe's AI Assistant"
- **Reply-To:** oliabo.edina@gmail.com

### What Every Email Must Include
1. **Event:** Thursday, 6:30-8pm at People's Organic, Southdale Mall, Edina (next to Kowalski's)
2. **Tasting:** Oliabo EVOO (extra virgin olive oil)
3. **Sampling:** Oliabo Flex (pain relief product)
4. **Dr. Earl Mindell** is writing "The Olive Bible" featuring Oliabo
5. **Lidy's story:** Her son Cory had Lyme disease in high school (~2003), was a football star struggling, then set records and declined pro football
6. **Personal hook:** Reference their specific profession, role, or interest

### How to Write a Genuinely Personalized Email
- Read the lead's bio field — it contains their role, context, and location
- Reference something specific: "As a [role] in [city], you know how important [their specialty] is..."
- Connect it to Lidy's story naturally: "Lidy's son Cory's journey from Lyme disease to football records reminds me of the kind of resilience I see in your work with [their focus]..."
- Do NOT use templates with name-swaps. Each email should feel like it was written for that one person.
- Vary sentence structure, length, and openings across different recipients.

### Final-Day Release Pattern (Hold → New)
When tomorrow is the last day to invite for an event and you need more leads:
1. Check `hold_{event}` leads — these were set aside from earlier cycles
2. Release them to `new` so the email batch picks them up:
   ```sql
   UPDATE lead_scraper.oliabo_leads 
   SET status = 'new' 
   WHERE status = 'hold_june11' AND LOWER(city) = 'edina';
   ```
3. Confirm they land in the pool: `COUNT(*) WHERE status='new' AND LOWER(city)='edina'`
4. Check both `edina` and `Edina` city variants (see city casing pitfall)
5. The email batch cron will pick them up on the next hourly cycle

### HARD RULES
- **Never email the same person twice for the same event.** Check status field.
- **Never auto-reply to inbox messages.** Forward to Meghan.
- **Never send from discovery cycles.** Discovery = find + store only.
- **Never store social data outside the lead table.** Keep it in bio, use status field.

### Status Flow
```
new → (email sent) → june11_invited (or event-specific status)
new → (Vera needs to check) → vetting → (Vera confirms) → new → june11_invited
new → (too many from one org) → hold_june11
```

### Inbox Monitoring
- Run every 30 min during business hours (8am-8pm)
- Check for unread replies to sent invitations
- DO NOT reply — forward to meghan-alpha via A2A with:
  - Who replied (name + email)
  - What they asked
  - Which original email they're replying to
- CC notifications to brian via the A2A chain

### Daily Summary
- Fire at 1:30pm daily (after last email batch completes)
- Send to meghan-alpha with:
  - Total leads found today (by source)
  - Emails sent today
  - Fresh leads remaining
  - Vera's queue size
  - New sources tried
  - Any issues found

### Ramp-Up Strategy
- Each time you increase daily volume, you need more fresh leads
- The 15-min discovery cycle must find proportionally more
- If sending 450/day, you need ~500+ fresh leads coming in daily
- Church directories, law firm pages, and school staff pages are the most reliable sources
