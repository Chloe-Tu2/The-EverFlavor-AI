"""Ingredient check from one photo (testing phase): what the photo shows, and how fresh it looks.

The user takes or uploads a photo. Two steps, both on this computer (the photo is never saved or sent anywhere):

1. guess_item(): which ingredient it is, among those the freshness models know, by CLIP (ViT-B/32, OpenAI weights,
   the same model as the recipe photo check). Only a suggestion: the person picks or corrects it.
2. look(): how fresh it looks, from notebook 05's models (MobileNetV3, one per food group, three seeds averaged):
   fresh, aging or spoiled.

The verdict is decided here, never in the page, and it only ever adds caution, like the flags:
- "may be spoiled" whenever the spoiled share reaches SPOILED_CAUTION, even when another state is more likely;
- "can't tell" when the most likely state is under SURE or the three seeds disagree;
- every answer carries freshness.SAFETY_NOTE: a photo shows how food looks, never that it is safe to eat.

Measured on notebook 05's test split (2026-10-14, the models' own photo sets): produce macro F1 0.97, 0.08% of
spoiled photos called fresh; fish 0.87, 0.84%. Photos from a phone in a kitchen differ from those sets, so the
accuracy here can be lower: the app says the feature is being tested and that the AI can be wrong.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np

from .freshness import SAFETY_NOTE, STATES, TRAINING_PLAN, _eval_transform

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models" / "freshness"
CLIP_CACHE = ROOT / "data" / "raw" / "clip_models"
CLIP_ARCH, CLIP_WEIGHTS = "ViT-B-32-quickgelu", "openai"
SURE = 0.6                # under this, the photo does not say clearly enough
SPOILED_CAUTION = 0.3     # at or over this spoiled share, the answer is "may be spoiled"
# The items the models learned (notebook 05's photo sets); fish photos are close-ups of the eye
ITEMS = {"apple": "produce", "banana": "produce", "bitter melon": "produce", "cucumber": "produce",
         "eggplant": "produce", "guava": "produce", "lemon": "produce", "lime": "produce", "orange": "produce",
         "papaya": "produce", "pineapple": "produce", "pomegranate": "produce", "tomato": "produce",
         "fish eye": "fish"}
OTHERS = ["raw meat", "bread", "cheese", "milk", "eggs", "leafy greens", "a cooked dish", "a person", "a room"]
TEST_SCORES = {"produce": {"macro_f1": 0.974, "spoiled_called_fresh": 0.0008, "photos": 3600},
               "fish": {"macro_f1": 0.874, "spoiled_called_fresh": 0.0084, "photos": 1460}}
VERDICTS = {
    "fresh": ("Looks fresh", "From the photo it looks fresh. Still check the smell, texture and date."),
    "aging": ("Looks like it is aging", ("Use it soon, and only if the smell and texture are fine; cut away soft or "
                                         "bruised parts of fruit and vegetables.")),
    "spoiled": ("May be spoiled", ("Do not use it unless the smell, texture and date all say it is fine. When in "
                                   "doubt, throw it out.")),
    "unsure": ("Can't tell from this photo", "Try again in daylight, close up, with one item filling the photo."),
}


@dataclass(frozen=True)
class Look:
    group: str
    verdict: str                 # fresh, aging, spoiled or unsure
    title: str
    advice: str
    shares: dict[str, float]     # the averaged probability of each state
    seeds_agree: bool
    note: str = SAFETY_NOTE
    scores: dict[str, float] = field(default_factory=dict)


def model_files(group: str) -> list[Path]:
    return sorted(MODELS.glob(f"freshness_{group}_seed*.pt"))


def available() -> tuple[bool, str]:
    """(True, "") when PyTorch and the models are here; else (False, why), for the page to say."""
    try:
        import torch  # noqa: F401
        import torchvision  # noqa: F401
    except ImportError:
        return False, "the photo check needs PyTorch, which this site does not have yet"
    missing = [g for g in ("produce", "fish") if not model_files(g)]
    if missing:
        return False, "the freshness models are not on this site yet"
    return True, ""


@cache
def _nets(group: str) -> tuple[Any, ...]:
    import torch
    from torch import nn
    from torchvision import models as tv_models
    nets = []
    for path in model_files(group):
        net = tv_models.mobilenet_v3_small(weights=None)
        net.classifier[-1] = nn.Linear(net.classifier[-1].in_features, len(STATES))
        net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        nets.append(net.eval())
    return tuple(nets)


def decide(shares: dict[str, float], seeds_agree: bool) -> str:
    """The verdict from the averaged shares: spoiled first (caution), then unsure, then the most likely state."""
    if shares["spoiled"] >= SPOILED_CAUTION:
        return "spoiled"
    best = max(shares, key=lambda s: shares[s])
    if shares[best] < SURE or not seeds_agree:
        return "unsure"
    return best


def look(image: Any, group: str) -> Look:
    """How fresh the ingredient in a PIL image looks, for one food group ("produce" or "fish")."""
    import torch
    nets = _nets(group)
    x = _eval_transform(int(str(TRAINING_PLAN["image_size"])))(image.convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        per_seed = np.stack([torch.softmax(net(x), dim=1)[0].numpy() for net in nets])
    mean = per_seed.mean(axis=0)
    shares = {s: float(mean[i]) for i, s in enumerate(STATES)}
    agree = len({int(p.argmax()) for p in per_seed}) == 1
    verdict = decide(shares, agree)
    title, advice = VERDICTS[verdict]
    return Look(group, verdict, title, advice, shares, agree, scores=TEST_SCORES[group])


@cache
def _clip() -> tuple[Any, Any, Any]:
    import open_clip
    import torch
    model, _, preprocess = open_clip.create_model_and_transforms(CLIP_ARCH, pretrained=CLIP_WEIGHTS,
                                                                 cache_dir=str(CLIP_CACHE))
    names = [*ITEMS, *OTHERS]
    with torch.no_grad():
        text = model.encode_text(open_clip.get_tokenizer(CLIP_ARCH)([f"a photo of {n}." for n in names]))
        text = text / text.norm(dim=-1, keepdim=True)
    return model.eval(), preprocess, text


def guess_item(image: Any) -> list[tuple[str, float]] | None:
    """The three likeliest of ITEMS and OTHERS for the photo, by CLIP; None when CLIP cannot be loaded."""
    try:
        import torch
        model, preprocess, text = _clip()
    except (ImportError, OSError, RuntimeError):   # no open_clip, or its weights cannot be fetched: the person picks
        return None
    with torch.no_grad():
        v = model.encode_image(preprocess(image.convert("RGB")).unsqueeze(0))
        v = v / v.norm(dim=-1, keepdim=True)
        p = (100 * v @ text.T).softmax(dim=-1)[0].numpy()
    names = [*ITEMS, *OTHERS]
    return [(names[i], float(p[i])) for i in np.argsort(-p)[:3]]
