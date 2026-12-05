# Sep 18, 2026 — GitHub User Search API Failure

## Context
Per ai-scout-github skill workflow step: "Alternative discovery (Sep 18+): GitHub User Search API."
Tested in this session on Sep 18 ~01:22 CDT.

## Method Attempted
4 queries via GitHub User Search API: `chatgpt`, `claude ai`, `gemini`, `prompt engineering`
15 users per query = 60 profiles scanned
For each profile: checked name, bio, blog, and website for email addresses.

## Result: 0 personal emails found
- All profiles either had no email, only corporate emails (@meta.com, @huggingface.co, etc.), or bio emails without usable personal contact.
- 0 candidates passed the email filter (personal domain + non-corporate).

## Corporate Emails Found (valid AI leads, different session)
From `pytorch/pytorch` commit extraction in same session:
- Shuai Yang <shuaiyang@meta.com> — ID 290708621
- Yan Cao <caoyancharles@meta.com> — ID 290708622
- Haozhen Zhao <haozhen@meta.com> — ID 290708623
- Chinmay Kuchinad <ChinmayDattanand.Kuchinad@amd.com> — ID 290708624

## Conclusion
GitHub User Search API is NOT a reliable email discovery method. Use repo commit extraction as primary. User Search is supplementary profile discovery only.

## Implication for Future Sessions
- Do NOT lead with GitHub User Search API in AI scout workflows.
- If User Search is attempted, note that 0 personal emails are expected at scale.
- Corporate emails from major AI repo commits are valid AI leads and should NOT be filtered as "too corporate."
