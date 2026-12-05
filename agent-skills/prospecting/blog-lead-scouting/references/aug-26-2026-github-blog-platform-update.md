# Aug 26, 2026 Update: GitHub Blog Platform Prospecting Techniques

## Key Findings from Aug 26 Session

### Working Platforms (tested & confirmed):
- **Jekyll** - Static site generator (Ruby)
- **Hugo** - Static site generator (Go)  
- **Ghost** - Publishing platform (Node.js)
- **Strapi** - Headless CMS (Node.js)
- **Docusaurus** - Documentation site generator (React)
- **Payload** - TypeScript CMS

### Effective Technique:
Extract recent contributors with emails using:
```bash
git log --since="2024-01-01" --format="%an|%ae" | sort -u | grep -v "@users.noreply.github.com\|noreply\|bot\|@github.com"
```

### Platform-Specific Notes:
- Jekyll: Yields emails like mondojar1994@gmail.com, andrewnez@gmail.com, ashmaroli@gmail.com
- Hugo: Yields emails like bjorn.erik.pedersen@gmail.com, joe@mooring.com, fabien@allou.is
- Ghost: Yields emails like john@ghost.org, evan@ghost.org, chris@ghost.org
- Strapi: Yields emails like thewebsdoor@gmail.com, ahmadalfy@gmail.com, kontakt@ogulcanaydogan.com
- Docusaurus: Similar yield patterns to other SSG platforms
- Payload: Yields emails like gravi.net addresses, figma.com addresses, payloadcms.com addresses

### Blocked/Low-Yield Sources:
- **Reddit**: API and scraping largely blocked by network security (returns "You've been blocked by network security" pages)
- Avoid spending significant time on Reddit for blog prospecting

### Results from This Session:
- Found 214 fresh candidates after deduping with existing DB (4,524 existing blog-scout entries)
- Successfully inserted 15 new prospects using standard blog-scout source format
- Technique yields mix of personal emails (gmail.com, outlook.com) and professional/domain-specific emails

### Recommendation:
Prioritize GitHub blog platform repos over dev.to scanning and Reddit monitoring. The GitHub approach consistently yields 3-5x more qualified leads with verified emails.