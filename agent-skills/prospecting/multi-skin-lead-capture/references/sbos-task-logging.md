# SBOS Task Logging for Lead Capture Follow-up

## Overview
After implementing the multi-skin lead capture system with WhatsApp verification, follow-up work should be logged as SBOS action_items for asynchronous processing by the appropriate worker types (typically 'altair').

## Action Items to Log

### 1. WhatsApp Verification Sender
**Description**: Build WhatsApp verification sender for new leads with whatsapp number  
**Action**: Build verification sender worker that picks up new leads, generates token, sends verification link via Twilio/WhatsApp API  
**Why**: Automates the outbound verification process so leads don't wait for manual intervention  

### 2. WhatsApp Verification Landing Page  
**Description**: Build WhatsApp verification landing page endpoint to handle token verification and mark opted_in  
**Action**: Build HTTP endpoint (e.g., /whatsapp/verify/<token>) that validates token, updates whatsapp_opted_in_at, and redirects to thank-you page  
**Why**: Creates the inbound verification mechanism that completes the opt-in loop  

### 3. Advanced Nurture System
**Description**: Build advanced nurture system (video delivery, engagement tracking, AI-generated follow-up emails) for leads  
**Action**: Build system to send video links, track engagement via webhooks, branch based on engagement %, and generate AI-written follow-up emails  
**Why**: Implements the core nurture functionality that moves leads toward close  

## SQL Template for Logging Tasks
Use this pattern to insert action items into the public.action_items table:

```sql
INSERT INTO public.action_items
(description, domain, action, owner, priority, worker_type, status, created_at, updated_at, created_by)
VALUES (
    '<description>',
    'altair',
    '<specific action>',
    'altair',
    'high',
    'altair',
    'open',
    NOW(),
    NOW(),
    'altair'
)
RETURNING id;
```

## Column Reference for action_items Table
Based on inspection of the table structure:
- id (serial) - auto-generated
- description (text) - human-readable task description
- domain (text) - typically 'altair' for these tasks
- action (text) - specific technical action to be performed
- owner (text) - typically 'altair'
- priority (text) - 'high' for these follow-up tasks
- worker_type (text) - typically 'altair'
- deadline (timestamp) - can be NULL for open-ended tasks
- status (text) - 'open', 'in_progress', 'completed', etc.
- notified_at (timestamp) - when notifications were sent
- huddle_session_id (uuid) - can be NULL
- created_at (timestamp) - auto-set to NOW() if not specified
- updated_at (timestamp) - auto-set to NOW() if not specified
- completed_at (timestamp) - NULL until completed
- created_by (text) - who created the task, typically 'altair'

## Verification
After inserting tasks, verify they appear correctly:
```sql
SELECT id, description, status 
FROM public.action_items 
WHERE description LIKE '%WhatsApp verification sender%' 
   OR description LIKE '%WhatsApp verification landing page%' 
   OR description LIKE '%advanced nurture system%'
ORDER BY id;
```

## Integration with SBOS Harness
These tasks will be picked up by the SBOS system according to:
- Their priority (high)
- Their worker_type (altair)
- The SBOS harness processing cycle (typically 4x/day)
- The altair worker processing queue

Once completed, update the status to 'completed' and set completed_at = NOW().

## Example Insert Statements
Here are the exact statements used during this session:

```sql
-- WhatsApp verification sender
INSERT INTO public.action_items
(description, domain, action, owner, priority, worker_type, status, created_at, updated_at, created_by)
VALUES (
    'Build WhatsApp verification sender for new leads with whatsapp number',
    'altair',
    'Build verification sender worker that picks up new leads, generates token, sends verification link via Twilio/WhatsApp API',
    'altair',
    'high',
    'altair',
    'open',
    NOW(),
    NOW(),
    'altair'
);

-- WhatsApp verification landing page
INSERT INTO public.action_items
(description, domain, action, owner, priority, worker_type, status, created_at, updated_at, created_by)
VALUES (
    'Build WhatsApp verification landing page endpoint to handle token verification and mark opted_in',
    'altair',
    'Build HTTP endpoint (e.g., /whatsapp/verify/<token>) that validates token, updates whatsapp_opted_in_at, and redirects to thank-you page',
    'altair',
    'high',
    'altair',
    'open',
    NOW(),
    NOW(),
    'altair'
);

-- Advanced nurture system
INSERT INTO public.action_items
(description, domain, action, owner, priority, worker_type, status, created_at, updated_at, created_by)
VALUES (
    'Build advanced nurture system (video delivery, engagement tracking, AI-generated follow-up emails) for leads',
    'altair',
    'Build system to send video links, track engagement via webhooks, branch based on engagement %, and generate AI-written follow-up emails',
    'altair',
    'high',
    'altair',
    'open',
    NOW(),
    NOW(),
    'altair'
);
```