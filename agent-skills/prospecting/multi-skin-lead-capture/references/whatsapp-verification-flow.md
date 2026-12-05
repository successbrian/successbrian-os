# WhatsApp Verification Flow Details

## Overview
This document details the WhatsApp verification flow for leads captured via the multi-skin lead capture system.

## Step-by-Step Process

### 1. Lead Capture
When a lead submits their information via POST /capture/<skin>:
- System stores whatsapp number in `public.<skin>.whatsapp` column
- System sets `whatsapp_verification_token` to NULL
- System sets `whatsapp_verification_sent_at` to NULL
- System sets `whatsapp_opted_in_at` to NULL

### 2. Verification Trigger
After successful capture (immediate or via background worker):
- Generate secure random token (32-character hex or URL-safe base64)
- Store token in `whatsapp_verification_token`
- Set `whatsapp_verification_sent_at = NOW()`
- Send verification message via WhatsApp Business API/Twilio

### 3. Verification Message Template
```
Thanks for your interest in [Skin Name]!

Please verify your WhatsApp number to receive audio updates and exclusive content:
https://your-domain.com/whatsapp/verify/<token>

This link expires in 24 hours.
Reply STOP to opt out of all messages.
```

### 4. Verification Endpoint
HTTP GET endpoint: `/whatsapp/verify/<token>`

Logic:
1. Find lead where `whatsapp_verification_token = <token>` AND `whatsapp_verification_sent_at > NOW() - INTERVAL '24 hours'`
2. If found:
   - Set `whatsapp_opted_in_at = NOW()`
   - Optional: Clear verification token for security
   - Return success page or redirect to thank-you URL
3. If not found or expired:
   - Return error page with option to request new verification

### 5. Post-Verification
Once `whatsapp_opted_in_at` is set:
- Lead is eligible for Hiro.fm audio campaigns
- Can be included in WhatsApp nurture sequences
- System can send audio campaign invitations via WhatsApp Business API

## Technical Implementation Notes

### Token Generation
Use cryptographically secure random generation:
- Python: `secrets.token_urlsafe(32)` or `secrets.token_hex(16)`
- Store as-is in database (no hashing needed for this use case)
- Consider adding expiration timestamp separate from token

### Twilio/WhatsApp API Example
```python
# Python example using Twilio
from twilio.rest import Client

client = Client(account_sid, auth_token)
message = client.messages.create(
    body=verification_message,
    from_='whatsapp:+14155238886',  # Twilio sandbox number
    to=f'whatsapp:{whatsapp_number}'
)
```

### Error Handling
- Rate limiting: Respect WhatsApp Business API limits
- Invalid numbers: Handle formatting errors gracefully
- Expired tokens: Allow re-sending verification
- Opt-out: Respect STOP requests immediately

## Philippines Market Considerations
- Use friendly, polite tone in messages
- Include clear value proposition ("exclusive audio updates")
- Consider timing (avoid late night/early morning messages)
- Provide clear opt-out mechanism
- Test with local numbers first

## Security Considerations
- Tokens should be unpredictable and sufficiently long (min 16 bytes entropy)
- Consider adding rate limiting per IP/phone number
- Log verification attempts for abuse detection
- Use HTTPS for verification endpoint
- Consider adding CAPTCHA for high-volume scenarios

## Testing Checklist
[ ] Verify token generation is cryptographically secure
[ ] Verify token storage and retrieval works
[ ] Verify expiration logic (24 hours)
[ ] Verify WhatsApp message delivery
[ ] Verify endpoint validation works for valid tokens
[ ] Verify endpoint rejects invalid/expired tokens
[ ] Verify opt_in timestamp is set correctly
[ ] Verify system can send audio campaigns post-verification
[ ] Verify error handling for malformed requests