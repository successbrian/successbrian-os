# AI Scout — Session Aug 11 R18 (Cron)

**Yield:** 22 raw → 11 net-new (50% dupe rate)
**DB IDs:** 235548661–235548671
**Rounds:** 3 rounds, 11 topics, 82 repos

## Round-by-Round

### R1-HIGH (4 topics × per_page=10)
| Topic | Repos | Raw | Net-New | Notes |
|-------|-------|-----|---------|-------|
| ai-agent | 10 | 4 | 3 | Om Bais, Aherwadkar Sumit Shrikantrao, Kate Cheong, Reggie Alcos (dupe) |
| llm+tools | 10 | 2 | 0 | Sean Guo (dupe), Kelsey Steven (dupe). Saturated. |
| langchain | 10 | 3 | 3 | Gaurav Sharma, Umair Ahmed, Arun Kumar Sahu. **BEST TOPIC** |
| chatgpt+prompts | 10 | 1 | 1 | Adrita Mahata. Noah Chelednik was a dupe. |

### R2-EMERGING (5 topics × per_page=8)
| Topic | Repos | Raw | Net-New | Notes |
|-------|-------|-----|---------|-------|
| mcp+server | 8 | 1 | 1 | Vibhor Pandey. **Sharp decline** from R17 (5 leads). Possible saturation. |
| cursor+AI | 8 | 2 | 1 | Chris Kreager. Jorge Morais (dupe). Michael Nagy (dupe, but new email added). |
| agentic+ai | 8 | 2 | 1 | Aritra Dutta. Ashish Chaurasiya (dupe). Kin Lane (dupe, already has kinlane@gmail.com). |
| chatgpt+plugin | 6 | 1 | 0 | Pranay Mahendrakar (dupe). Only 6 repos returned. |
| ollama+llm | 8 | 1 | 0 | Natthapol Maneechote (dupe). Rate-limited mid-harvest. |

### R3-MEDIUM (2 topics × per_page=8)
| Topic | Repos | Raw | Net-New | Notes |
|-------|-------|-----|---------|-------|
| Claude+API | 8 | 1 | 1 | Alex Vervloet. Most repos returned non-list (rate-limited). |
| llama+finetune | 1 | 1 | 0 | Joshua Victor (dupe). Only 1 repo returned. |

## Rate Limiting
R3 was severely rate-limited. Non-list (dict) responses from ollama, Claude+API, chatgpt+plugin repos in the last third of processing. ~8 repos clipped.

## Notable Observations
- **langchain rebounded**: 3 net-new after 0 in R17. Promoted back to solid R1 performer.
- **mcp+server collapsed**: 1 lead vs 5 in R17 (80% decline). May be saturating — two consecutive cycles of decline.
- **llm+tools saturated**: 0 net-new. Two cycles in a row.
- **chatgpt+plugin degraded**: Only 6 repos returned (was 8+ previously). Topic may be thinning.
- **50% dupe rate** is right at historical average (40-55%).
- Michael Nagy had a new email (mngback@gmail.com) not in DB — added to existing record.
