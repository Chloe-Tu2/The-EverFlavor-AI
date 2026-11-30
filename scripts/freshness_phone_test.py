"""The Fresh check on the team's own phone photos, before the tab ships (concept, 2026-11-29).

The freshness models were only tested on their training collections' photos. This runs the tab's whole check
(everflavor.freshness_check.check_photo: CLIP guard, three models, the cautious answer) on photos the team takes,
sorted by what a person saw:

    data/raw/phone_freshness/<group>/<item>/<state>/*.jpg     group: produce or fish; state: fresh, aging or spoiled
    for example data/raw/phone_freshness/produce/banana/spoiled/IMG_0012.jpg

How to take them: one piece, close up, in daylight and in kitchen light; for fish, the eye. Label by what you see,
smell and know (the date bought), never by what the app says. Aim for 20 or more photos per item and state.

    python scripts/freshness_phone_test.py

Writes data/processed/freshness_results/phone_test.json (counts only, no photo) and prints the table. The number
that matters most: spoiled photos the check calls fresh (the training target is 0.5% or less). The folder is
git-ignored: the photos never go to GitHub.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from everflavor import freshness_check as fc

PHOTOS = ROOT / "data" / "raw" / "phone_freshness"
OUT = ROOT / "data" / "processed" / "freshness_results" / "phone_test.json"
SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def main() -> None:
    from PIL import Image
    files = sorted(p for p in PHOTOS.glob("*/*/*/*") if p.suffix.lower() in SUFFIXES) if PHOTOS.exists() else []
    if not files:
        raise SystemExit(f"no photos yet: put them in {PHOTOS}/<group>/<item>/<state>/ (see this file's top)")
    counts: dict[str, Counter] = {}
    for path in files:
        group, item, truth = path.parts[-4], path.parts[-3], path.parts[-2]
        if group not in fc.TRAINED_ITEMS or truth not in ("fresh", "aging", "spoiled"):
            print("skipped (folder names):", path.relative_to(PHOTOS))
            continue
        name = item if item in fc.TRAINED_ITEMS[group] else item.replace("_", " ")
        with Image.open(path) as image:
            answer = fc.check_photo(image, group, name)["state"]
        counts.setdefault(f"{group}/{truth}", Counter())[answer] += 1
    spoiled = sum(counts.get(f"{g}/spoiled", Counter()).total() for g in fc.TRAINED_ITEMS)
    called_fresh = sum(counts.get(f"{g}/spoiled", Counter())["fresh"] for g in fc.TRAINED_ITEMS)
    report = {"by": "scripts/freshness_phone_test.py", "date": date.today().isoformat(), "photos": len(files),
              "spoiled_called_fresh": f"{called_fresh} of {spoiled}",
              "answers": {k: dict(v) for k, v in sorted(counts.items())}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"{'what a person saw':22} answers of the check")
    for k, v in sorted(counts.items()):
        print(f"{k:22} {dict(v)}")
    print(f"spoiled photos called fresh: {called_fresh} of {spoiled}  (written to {OUT.relative_to(ROOT)})")


if __name__ == "__main__":
    main()
