# Foundation baseline (audit, 2026-12-03)

How searchable, source-backed, region-aware and complete the live site's recipes are, by source. Counts only: no recipe was changed. Built by `scripts/knowledge/foundation_report.py` on `data/demo/`; the numbers are in `data/knowledge/quality/foundation_baseline.json`. Every later run is compared with this one (the success criteria of the foundation handoff, 2026-12-03).

| Measure | All | culinarydb | foodcom_cc0 | huggingface | mpichi |
|---|---:|---:|---:|---:|---:|
| Recipes | 198,273 | 35,325 | 124,968 | 37,823 | 157 |
| cuisine named by the source | 129,839 (65%) | 21,984 (62%) | 87,093 (70%) | 20,605 (54%) | 157 (100%) |
| country given by the source | 102,980 (52%) | 26,759 (76%) | 47,579 (38%) | 28,485 (75%) | 157 (100%) |
| country from a title word (criteria: fail) | 105 (0%) | 103 (0%) | 0 (0%) | 2 (0%) | 0 (0%) |
| country predicted by a model (criteria: fail) | 7,314 (4%) | 4,457 (13%) | 0 (0%) | 2,857 (8%) | 0 (0%) |
| no country | 87,874 (44%) | 4,006 (11%) | 77,389 (62%) | 6,479 (17%) | 0 (0%) |
| region named by the source | 4,007 (2%) | 0 (0%) | 3,850 (3%) | 0 (0%) | 157 (100%) |
| source documented (tier, retrieval, review status) | 198,273 (100%) | 35,325 (100%) | 124,968 (100%) | 37,823 (100%) | 157 (100%) |
| link to the recipe's own page | 162,948 (82%) | 0 (0%) | 124,968 (100%) | 37,823 (100%) | 157 (100%) |
| ingredients | 198,273 (100%) | 35,325 (100%) | 124,968 (100%) | 37,823 (100%) | 157 (100%) |
| measurements | 157 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 157 (100%) |
| servings | 118,062 (60%) | 0 (0%) | 80,082 (64%) | 37,823 (100%) | 157 (100%) |
| prep time | 120,522 (61%) | 0 (0%) | 120,365 (96%) | 0 (0%) | 157 (100%) |
| cook or total time | 123,226 (62%) | 0 (0%) | 123,069 (98%) | 0 (0%) | 157 (100%) |
| instructions | 157 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 157 (100%) |
| complete (all six fields) | 157 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 157 (100%) |
| **completeness score (share of the six fields)** | 47.1 | 16.7 | 59.8 | 33.3 | 100.0 |

## Ingredients

1,709,779 ingredient mentions; 1,709,779 have an id, (100%), but an id is only the name's normalized spelling today: 41,139 distinct names give 41,089 ids. No alias has been merged into a canonical ingredient yet: merges are proposed with their method and wait for the team's review.

## What it means

- Only a country the source gives passes the normalization criteria. Countries from a title word or a model come from notebook 01; whether to keep, mark or drop them is for the team to decide.
- Missing fields are missing in the sources, not lost: filling them needs a source that has them, never writing them.
