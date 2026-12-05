# Obituary Prospecting — Worked Examples (June 10, 2026)

## Source

Morris Nilsen Funeral Chapel — serves Richfield, Bloomington, Edina, South Minneapolis
URL: https://www.morrisnilsen.com/obituary/

## Worked Example 1: Lowell Jungers

**URL:** https://www.morrisnilsen.com/obituary/lowell-jungers/
**Setting:** Richfield, MN area
**Survived by section text:**
"Lowell is survived by his wife Gail; son Ross, wife Anna, and their children Linnea and Jace; daughter Alane, husband Derrick Madsen, and their children Lindsey and Ben; siblings, Linda Jungers/Peter Tunison, Jill Jungers, Lowell Kuhlman, Ron Young, David Jungers, Julie Confeld, Timothy Jungers, Kim Hand, Laura Beth, Debbie Jungers, Jenny Mills, Michael Jungers, Anna Maye"

**Names extracted:** 25 living people
- Gail Jungers (wife, 39 years marriage)
- Ross Jungers (son), Anna (Ross's wife), Linnea, Jace (grandchildren)
- Alane Madsen (daughter), Derrick Madsen (son-in-law), Lindsey, Ben (grandchildren)
- Linda Jungers, Peter Tunison, Jill Jungers, Lowell Kuhlman, Ron Young, David Jungers, Julie Confeld, Timothy Jungers, Kim Hand, Laura Beth, Debbie Jungers, Jenny Mills, Michael Jungers, Anna Maye (siblings/in-laws)

**Commenters:**
- Val Plagge — "I was taking care of Linda and Mark when Lowell was born"
- Laura (Betsy) Jungers Spande — "It's difficult to believe that my brother, Lowell has passed"
- Dan Pieper — Prior Lake (friend/acquaintance)
- Dan Trost — Apple Valley (friend/acquaintance)

**Storage:** 25 names → lead_scraper.oliabo_leads as pending_export

## Worked Example 2: Glenn Morris Edberg

**URL:** https://www.morrisnilsen.com/obituary/glenn-morris-edberg/
**Setting:** Edina area
**Names:** Jeff Edberg (son, wife Sara), Cheryl Pasquarella (daughter), Debbie Bell (daughter, husband Larry), Lori Rieckhoff (daughter, husband Greg), plus grandchildren Joe, Matt (Alyssa), Marissa (Mike), Katie (Kenny), Nic, Andy

## Worked Example 3: Ruth M. Latham

**URL:** https://www.morrisnilsen.com/obituary/ruth-m-latham/
**Setting:** Richfield (lived there 71 years)
**Names:** Daniel Latham (son, wife Dianne), Mark Latham (son, wife Debra), Megan Norman (granddaughter, husband Tom), Tyler Latham (grandson), Olive/Teddy/Ford Norman (great-grandchildren)

## Worked Example 4: Tara Faye Engman

**URL:** https://www.morrisnilsen.com/obituary/tara-faye-engman/
**Setting:** Edina area
**Names:** Angela Engman (mother), Faye Sprecker (grandmother), Carol Engman, Jim/June/Jean Ferguson, Christopher/Caleb Engman, Erin Swartz, Aaron Ricci, Kirstin Connolly, Drew Miller, Michelle/Ryan Corfits, Kim/Missy Ferguson, Jill/Stephanie Crandall, Marjorie Branum, Colleen Engman

## Pipeline

All names stored with:
- source = 'obituary_survivor', 'obituary_family', or 'obituary_commenter'
- status = 'pending_export'
- quality_score = 30
- notes = relationship context (e.g. "Lowell Jungers obituary wife of 39 years")
