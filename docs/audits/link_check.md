# Link accuracy (2026-12-02)

Do the links we show open, and do they point at the same dish or recipe? From `scripts/knowledge/link_check.py`: link status only, one request a second, nothing from the pages kept. **Audit only:** no link is changed; dead and mismatched ones are listed in `data/knowledge/quality/link_check.json` for review.

## Dish articles (every atlas dish's main Wikipedia link)

| State | Articles |
|---|---:|
| ok | 3867 |
| redirects elsewhere | 2 |

0 dishes have no main article link. "Redirects elsewhere" is often a renamed article, sometimes a different subject (a dish sent to its cuisine's page): a person judges each.

### First redirects to judge

| Our link | Wikipedia sends it to |
|---|---:|
| Jerusalem bagel | Jerusalem ka'ak |
| Kati roll | Kathi roll |

## Recipe links (a random sample of up to 150 per source)

Food.com and CulinaryDB give no link per recipe, so their recipes cannot be checked; that is their provenance gap ([recipe_provenance.md](recipe_provenance.md)).

| Source | Recipes with a link | error or unreachable | gone (404, 410) | ok | redirected away | refused the check (403, 429) |
|---|---:|---:|---:|---:|---:|---:|
| huggingface | 37823 | 12 | 4 | 102 | 6 | 26 |
| themealdb | 557 | 2 | 7 | 131 | 6 | 4 |
