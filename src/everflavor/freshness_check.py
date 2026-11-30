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
- Before scoring, CLIP (the photo check's model, if installed here) must see the chosen kind of food in the photo;
  a person, an animal, a room, a screen, a package or a cooked dish gets no score (`subject_check`).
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


CLIP_DIR = Path(__file__).resolve().parents[2] / "data" / "raw" / "clip_models"   # scripts/recipe_photos
CLIP_ARCH, CLIP_WEIGHTS = "ViT-B-32-quickgelu", "openai"
# What else a photo could show: if one of these wins, the photo gets no freshness score
NOT_THE_FOOD = ["a photo of a person", "a photo of a pet or an animal", "a photo of a room or a kitchen",
                "a screenshot or a photo of a screen", "a photo of a packaged product with a label",
                "a photo of a cooked meal on a plate", "a photo of a drawing or a cartoon", "a photo of a car or a street"]


def _subject_prompts(group: str) -> list[str]:
    if group == "fish":
        return ["a close-up photo of a fish eye", "a photo of a raw fish", "a photo of a fish head"]
    return [f"a photo of a raw {i}" for i in TRAINED_ITEMS["produce"]] + ["a photo of a fruit or a vegetable"]


@cache
def _clip() -> tuple[Any, ...] | None:
    """CLIP from its weights file on this computer (scripts/recipe_photos downloaded it); None without it. Loading
    the file directly means the app never calls the Hugging Face hub."""
    weights = sorted(CLIP_DIR.glob("models--*/snapshots/*/open_clip_model.safetensors")) if CLIP_DIR.exists() else []
    if not weights:
        return None
    try:
        import open_clip
        import torch
        model, _, preprocess = open_clip.create_model_and_transforms(CLIP_ARCH, pretrained=str(weights[0]))
        return model.eval(), preprocess, open_clip.get_tokenizer(CLIP_ARCH), torch
    except Exception:  # noqa: BLE001  (missing package or another weights version: run without the guard)
        return None


def subject_check(image: Any, group: str) -> bool | None:
    """Whether the photo shows the chosen kind of food (True), something else (False), or None without CLIP."""
    kit = _clip()
    if kit is None:
        return None
    model, preprocess, tokenizer, torch = kit
    food = _subject_prompts(group)
    with torch.no_grad():
        img = model.encode_image(preprocess(image.convert("RGB")).unsqueeze(0))
        txt = model.encode_text(tokenizer(food + NOT_THE_FOOD))
        img, txt = img / img.norm(dim=-1, keepdim=True), txt / txt.norm(dim=-1, keepdim=True)
        best = int((img @ txt.T)[0].argmax())
    return best < len(food)


def check_photo(image: Any, group: str, item: str) -> dict:
    """The whole check for one photo; refuses items the models never learned, and photos that do not show that
    kind of food, without scoring them."""
    if item not in TRAINED_ITEMS.get(group, []):
        return {"state": "not checked", "note": SAFETY_NOTE,
                "text": f"The check has not learned what {item} looks like, so it gives no answer."}
    seen = subject_check(image, group)
    if seen is False:
        what = "a fish eye" if group == "fish" else "a fruit or a vegetable"
        return {"state": "not checked", "note": SAFETY_NOTE, "subject_checked": True,
                "text": f"This photo does not look like {what} to me, so I give no answer. Try a closer photo."}
    return {**verdict(score(image, group)), "group": group, "item": item, "subject_checked": seen is True}
