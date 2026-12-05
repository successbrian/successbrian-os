# General Scout Lead Generation - Recent Run (2026-09-02)

## Summary
- Podcast RSS (fresh niches: world instruments, textile crafts, conservation, charcuterie, hobbies, reptiles) inserted 20 new leads.
- Licensing board sources:
  * DE/IL wastewater, water well, vendor contacts, asbestos professionals: 694 leads
  * Licensing board batch #7 (TX daycare, VT childcare, TX PUCT utilities): 10 leads
  * OR notaries, MD vet techs, WA childcare: 9 leads
Total inserted: 733 leads.

## Key Learnings
1. Rotating podcast niches to obscure topics (e.g., "sitar podcast", "nalbinding podcast") yields fresh feeds with extractable personal emails.
2. Licensing board datasets must be verified for correct field names; using mismatched fields (e.g., sitecontactemail with administrator name) produces low-quality leads.
3. Business-name poison guard effectively filtered zero entries in these runs, indicating the sources are clean.
4. Personal email whitelist (gmail.com, yahoo.com, etc.) ensures real-person emails; role-based prefixes (info, admin) are skipped.
5. The dual-condition dedup SQL prevented duplicates even when re-running similar batches.

## Scripts Used
- `general_scout_podcast_fresh_0903d.py`
- `general_scout_licensing_de_il_0827.py`
- `general_scout_licensing_batch7_0827.py`
- `general_scout_licensing_or_md_wa_0827.py`

## Next Steps
- Continue rotating podcast terms weekly to avoid exhaustion.
- Schedule licensing board batches monthly for each state/source.
- Monitor DeepSeek budget for any AI-assisted enrichment (not used in this run).