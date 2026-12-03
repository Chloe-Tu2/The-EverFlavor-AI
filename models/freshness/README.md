# Freshness models (notebook 05)

Six MobileNetV3-Small models, three seeds per food group, trained on Google Colab (NVIDIA A100) on 2026-10-13
and 14 by `train_freshness_model` in `src/everflavor/freshness.py`. They say whether food in a photo looks fresh,
aging or spoiled; they never say food is safe to eat. The app's Ingredient check
(`src/everflavor/ingredient_check.py`) averages the three seeds of a group.

| Files | Group | Test split (2026-10-14) |
|---|---|---|
| `freshness_produce_seed0.pt` to `seed2.pt` | 13 fruits and vegetables | macro F1 0.97; 0.08% of spoiled photos called fresh (3,600 photos) |
| `freshness_fish_seed0.pt` to `seed2.pt` | fish, from close-ups of the eye | macro F1 0.87; 0.84% of spoiled photos called fresh (1,460 photos) |

## Training photos and their credit

Every photo set behind these models is CC BY 4.0 (licences checked on each data record, `docs/sources.md`):

- Produce: AgriFreshNET, FruitNet and BananaImageBD (Mendeley Data).
- Fish: the Fish Eyes sets FFE and MFED (Mendeley Data).

The models are derived from those photos and are shared with this credit. Meat and bread models wait for their
photo sets.
