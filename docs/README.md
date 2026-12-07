# Docs

What the project is, how the data was made, and the rules we work by.

| Read this | When you want to know |
|---|---|
| [plans/](plans/README.md) | **Start here for what comes next:** the planner (released 0.5.1, ready 0.7.1, next 0.7.2 and 0.8.0, later), cuisines by country, dish names, cook times and videos, the Houston map, regional kitchens, reliability (hallucinations, photos, the AI models) |
| [CONTRIBUTING.md](CONTRIBUTING.md) | The working rules for every change (team and AI assistants) |
| [architecture/](architecture/README.md) | How the layers fit together (diagram), and the safety engine step by step ([safety_engine.md](architecture/safety_engine.md)) |
| [datasheet.md](datasheet.md) | What is in the dataset, how it was built, its known limits |
| [data_dictionary.md](data_dictionary.md) | What every column of the recipe table means |
| [sources.md](sources.md) | Every data source: link, license, access, version |
| [ethics_privacy.md](ethics_privacy.md) | Privacy, licenses and responsible use |
| [ollama_plan.md](ollama_plan.md) | Local AI models: setup, tested models, the test rounds (red team, notebook 09 evaluation), next steps |
| [vision_setup.md](vision_setup.md) | Plan for food photos on a separate, stronger PC: which Ollama vision model and how to test it |
| [model_cards/](model_cards/) | One card per model: how well it works and its limits |
| [flag_review/](flag_review/labeling_notes.md) | The human checks of the restriction flags and the decisions taken (how to help: [HOW_TO_SPOT_CHECK.md](flag_review/HOW_TO_SPOT_CHECK.md); the ingredient merges: [HOW_TO_REVIEW_INGREDIENT_MERGES.md](flag_review/HOW_TO_REVIEW_INGREDIENT_MERGES.md)) |
| [audits/](audits/README.md) | Read-only reports on the data: recipe to dish links, coverage and gaps |
| [governance/](governance/README.md) | What may be public, who approves what, licences, releases, the secret and PII scans, and the open questions for the team |
| [proposal/](proposal/) | The capstone proposal and the Phase 1-2 documents |
| [presentation/](presentation/README.md) | The capstone final presentation slides (PowerPoint and PDF) |
| [art/](art/) | Scripts that draw the README pictures (`ramen.py`, `flag_recall.py`) and their output |
