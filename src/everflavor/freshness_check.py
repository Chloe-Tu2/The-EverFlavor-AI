"""Fresh check (concept, 2026-11-29): one photo of a fruit, a vegetable or a fish eye, scored by the freshness models
of notebook 05, turned into a cautious answer the app only shows.

What it can and cannot say:
- It only judges how the food LOOKS (freshness.SAFETY_NOTE comes with every answer); it never says food is safe.
- It answers only for the items the models learned (TRAINED_ITEMS); anything else gets no score at all.
- The answer leans to caution, like the models' own selection score (spoiled photos called fresh count most):
  "looks spoiled" as soon as the three models' mean spoiled probability reaches SPOILED_AT, and "not sure" when
  they disagree or none of the states is clear. Thresholds proposed by Claude (2026-11-29) for the team to confirm;
  the validation numbers come from the training photos (README, notebook 05), not from phone photos, so real use
  needs its own test first.
- The photo stays in memory: nothing is saved, logged or sent anywhere (docs/ethics_privacy.md).

The models (models/freshness/*.pt, git-ignored, 36 MB) exist only where notebook 05 was run; without them
`models_for` is empty and the app says the check is not installed.
"""
from __future__ import annotations

from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

from .freshness import SAFETY_NOTE, STATES, TRAINING_PLAN, _eval_transform

MODEL_DIR = Path(__file__).resolve().parents[2] / "models" / "freshness"
# What each model learned (data/processed/freshness_coverage.csv, 2026-11-29). Meat (beef) has photos but no model.
TRAINED_ITEMS = {
    "produce": ["apple", "banana", "bitter melon", "cucumber", "eggplant", "guava", "lime", "orange", "papaya",
                "pineapple", "pomegranate", "tomato"],
    "fish": ["croaker", "goatfish", "mackerel", "milkfish", "threadfin", "tilapia", "other fish (the eye)"],
}
HOW_TO_SHOOT = {
    "produce": "One piece, close up, in daylight, filling most of the photo.",
    "fish": "A close-up of the fish's eye: the models learned from photos of fish eyes, not whole fish or fillets.",
}
VALIDATION = {   # README, notebook 05: validation split of the training photos, 3 seeds
    "produce": "macro F1 0.97; 0.1% of spoiled photos called fresh",
    "fish": "macro F1 0.85; 0.6% of spoiled photos called fresh",
}
SPOILED_AT = 0.25   # mean spoiled probability that is enough to say "looks spoiled" (proposed, see above)
CLEAR_AT = 0.60     # below this for the top state, or when the models disagree: "not sure"


def models_for(group: str) -> list[Path]:
    """The saved models of one food group (the seeds), [] when not installed here."""
    return sorted(MODEL_DIR.glob(f"freshness_{group}_seed*.pt")) if MODEL_DIR.exists() else []


@cache
def _nets(group: str) -> tuple[Any, ...]:
    import torch
    from torch import nn
    from torchvision import models as tv_models
    nets = []
    for path in models_for(group):
        net = tv_models.mobilenet_v3_small(weights=None)
        net.classifier[-1] = nn.Linear(net.classifier[-1].in_features, len(STATES))
        net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        nets.append(net.eval())
    return tuple(nets)


def score(image: Any, group: str) -> np.ndarray:
    """Each model's probabilities for one PIL image: shape (models, 3), in STATES order."""
    import torch
    nets = _nets(group)
    if not nets:
        raise FileNotFoundError(f"no freshness model for {group!r} in {MODEL_DIR}")
    x = _eval_transform(int(str(TRAINING_PLAN["image_size"])))(image.convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        return np.stack([torch.softmax(net(x), dim=1)[0].numpy() for net in nets])


def verdict(probabilities: np.ndarray | Sequence[Sequence[float]]) -> dict:
    """The answer for one photo from each model's probabilities (models, 3): a state (fresh, aging, spoiled or
    unsure), a plain sentence, the mean probabilities and whether the models agree."""
    p = np.asarray(probabilities, dtype=float)
    mean = p.mean(axis=0)
    votes = {STATES[i] for i in p.argmax(axis=1)}
    spoiled = float(mean[STATES.index("spoiled")])
    top = STATES[int(mean.argmax())]
    if spoiled >= SPOILED_AT:
        state, text = "spoiled", "It looks spoiled. Do not eat it on the strength of this check."
    elif len(votes) > 1 or float(mean.max()) < CLEAR_AT:
        state, text = "unsure", "Not sure: the models do not agree on this photo. Check it yourself."
    elif top == "aging":
        state, text = "aging", "It looks like it is getting old. Use it soon, after checking it yourself."
    else:
        state, text = "fresh", "It looks fresh in this photo."
    return {"state": state, "text": text, "note": SAFETY_NOTE, "agree": len(votes) == 1,
            "probabilities": {s: round(float(v), 3) for s, v in zip(STATES, mean, strict=True)}}


def check_photo(image: Any, group: str, item: str) -> dict:
    """The whole check for one photo; refuses items the models never learned, without scoring them."""
    if item not in TRAINED_ITEMS.get(group, []):
        return {"state": "not checked", "note": SAFETY_NOTE,
                "text": f"The check has not learned what {item} looks like, so it gives no answer."}
    return {**verdict(score(image, group)), "group": group, "item": item}
