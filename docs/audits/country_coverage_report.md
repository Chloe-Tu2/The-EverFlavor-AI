# Country coverage and depth (2026-11-30)

Coverage (how many of a country's known dishes we have, from the coverage audit) next to depth (the dish quality score). A country with many thin dishes needs enrichment before more dishes.

| Country | Coverage | Dishes | Recipes | Missing | Average score | Thin |
|---|---:|---:|---:|---:|---:|---:|
| United States | high | 395 | 131,095 | 153 | 60.9 | 15% |
| Italy | high | 350 | 24,910 | 86 | 43.7 | 47% |
| Indonesia | high | 265 | 218 | 25 | 37.3 | 51% |
| China | high | 216 | 5,878 | 99 | 52.1 | 24% |
| France | medium | 138 | 8,520 | 182 | 51.3 | 29% |
| Mexico | high | 131 | 11,490 | 15 | 48.8 | 35% |
| India | high | 117 | 7,312 | 64 | 50.8 | 34% |
| Japan | medium | 115 | 2,232 | 138 | 51.0 | 27% |
| Germany | high | 110 | 1,476 | 40 | 42.0 | 44% |
| Canada | high | 92 | 4,577 | 20 | 56.9 | 24% |
| Philippines | high | 92 | 255 | 30 | 40.5 | 46% |
| Greece | high | 90 | 4,334 | 8 | 46.8 | 39% |
| United Kingdom | low | 86 | 4,553 | 177 | 62.1 | 17% |
| Turkey | high | 85 | 458 | 31 | 38.4 | 51% |
| Spain | medium | 80 | 1,851 | 58 | 40.2 | 49% |
| Portugal | high | 79 | 434 | 5 | 32.7 | 74% |
| South Korea | high | 79 | 605 | 9 | 41.8 | 49% |
| Thailand | high | 79 | 2,428 | 6 | 41.8 | 44% |
| Vietnam | high | 74 | 500 | 6 | 36.3 | 54% |
| Poland | high | 73 | 418 | 9 | 45.1 | 43% |
| Australia | high | 60 | 2,758 | 4 | 51.1 | 30% |
| Brazil | high | 59 | 311 | 6 | 35.4 | 65% |
| Malaysia | high | 55 | 79 | 3 | 34.8 | 67% |
| Norway | high | 54 | 200 | 3 | 39.9 | 51% |
| Russia | high | 54 | 428 | 6 | 47.5 | 21% |
| Nigeria | high | 53 | 32 | 8 | 27.0 | 82% |
| Jamaica | high | 51 | 402 | 1 | 50.1 | 30% |
| Sweden | medium | 48 | 463 | 20 | 41.7 | 55% |
| Hungary | medium | 45 | 346 | 4 | 47.1 | 36% |
| Netherlands | medium | 38 | 245 | 30 | 39.1 | 50% |
| Switzerland | medium | 34 | 323 | 29 | 43.6 | 48% |
| Iran | medium | 32 | 432 | 26 | 32.6 | 61% |
| Finland | medium | 31 | 147 | 9 | 34.6 | 60% |
| Lebanon | medium | 31 | 596 | 0 | 49.8 | 32% |
| Taiwan | medium | 31 | 5 | 7 | 32.1 | 64% |
| Belgium | medium | 30 | 113 | 18 | 46.2 | 28% |
| Chile | medium | 29 | 71 | 4 | 36.5 | 61% |
| South Africa | medium | 28 | 606 | 1 | 44.1 | 32% |
| Egypt | medium | 26 | 205 | 2 | 37.5 | 44% |
| Peru | medium | 24 | 98 | 11 | 44.4 | 44% |
| Romania | medium | 24 | 0 | 4 | 26.7 | 86% |
| Algeria | medium | 23 | 11 | 1 | 20.8 | 95% |
| Austria | medium | 23 | 101 | 9 | 40.0 | 60% |
| Cuba | medium | 23 | 397 | 0 | 45.0 | 41% |
| Denmark | medium | 23 | 258 | 14 | 44.0 | 28% |
| Ireland | medium | 23 | 711 | 8 | 52.9 | 14% |
| Georgia | medium | 22 | 0 | 4 | 25.0 | 82% |
| Morocco | medium | 22 | 1,592 | 0 | 37.8 | 50% |
| Ukraine | medium | 22 | 6 | 0 | 33.1 | 62% |
| Colombia | medium | 21 | 70 | 2 | 36.6 | 59% |
| Myanmar | medium | 20 | 0 | 2 | 34.7 | 53% |
| Singapore | medium | 20 | 0 | 1 | 33.2 | 55% |
| Palestine | medium | 19 | 51 | 0 | 38.6 | 56% |
| Armenia | medium | 18 | 3 | 2 | 25.4 | 75% |
| Croatia | medium | 18 | 8 | 1 | 26.6 | 71% |
| Cambodia | medium | 16 | 53 | 2 | 27.8 | 73% |
| Israel | medium | 16 | 0 | 3 | 33.9 | 67% |
| Iraq | medium | 15 | 66 | 2 | 36.8 | 45% |
| Bulgaria | low | 14 | 7 | 2 | 31.2 | 83% |
| Czech Republic | low | 14 | 94 | 5 | 51.2 | 30% |

## Remediation plan

Enrich before adding: the countries with 20+ dishes and the lowest average score are Algeria (20.8), Georgia (25.0), Romania (26.7), Nigeria (27.0), Taiwan (32.1), Iran (32.6), Portugal (32.7), Ukraine (33.1), Singapore (33.2), Finland (34.6). Their dishes gain most from photos (`scripts/dish_photos/`) and stories (`fetch_knowledge.py --stories`); new dishes come after, from `coverage/next_500.json`.
