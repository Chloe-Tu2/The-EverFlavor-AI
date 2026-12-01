"""Q3 phase 1: fetch the photo candidates of the "no photo" countries for a person's check by eye. Nothing reaches
the app here: dish_photos.parquet is not touched.

    python -I scripts/dish_photos/review_photo_sources.py download   # 480 px thumbnails, 1 s apart (resumable)
    python -I scripts/dish_photos/review_photo_sources.py score      # the photo check (CLIP), shown as a hint
    python -I scripts/dish_photos/review_photo_sources.py pages      # numbered pages of 12 and the answer sheet

The candidates are `data/knowledge/media/photo_source_candidates.json` (`scripts/knowledge/photo_sources.py`).
Staging: data/raw/photo_source_review/ (git-ignored): the photos, staging.parquet and pages/. The answer sheet,
data/knowledge/review/photo_source_numbers.csv (in git, so teammates answer by pull request), has one row per
number: keep (no = wrong photo), reason, reviewer; answers already given are kept when the pages are made again.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fetch_tools as ft
from fetch_dish_photos import UA, WIDTH, passes, score_images

QUEUE = Path("data/knowledge/media/photo_source_candidates.json")
STAGE = Path("data/raw/photo_source_review")
TABLE = STAGE / "staging.parquet"
PAGES = STAGE / "pages"
NUMBERS = Path("data/knowledge/review/photo_source_numbers.csv")
PER_PAGE = 12


def queue() -> list[dict]:
    return json.loads(QUEUE.read_text(encoding="utf-8"))["dishes"]


def stage_download() -> None:
    """The 480 px thumbnail of each candidate file (the URL from the Commons API), skipping ones already staged."""
    STAGE.mkdir(parents=True, exist_ok=True)
    rows = pd.read_parquet(TABLE).to_dict("records") if TABLE.exists() else []
    done = {r["dish_qid"] for r in rows}
    todo = [d for d in queue() if d["dish_id"] not in done]
    print("staged", len(done), "to fetch", len(todo), flush=True)
    s = requests.Session()
    s.headers["User-Agent"] = UA
    for i in range(0, len(todo), 25):
        part = todo[i:i + 25]
        j = ft.get_json(s, "https://commons.wikimedia.org/w/api.php", {
            "action": "query", "titles": "|".join("File:" + d["commons_file"] for d in part), "prop": "imageinfo",
            "iiprop": "url", "iiurlwidth": WIDTH, "format": "json", "formatversion": 2})
        norm = {n["to"]: n["from"] for n in j.get("query", {}).get("normalized", [])}
        thumbs = {norm.get(p["title"], p["title"])[5:]: (p.get("imageinfo") or [{}])[0].get("thumburl", "")
                  for p in j.get("query", {}).get("pages", [])}
        for d in part:
            url = thumbs.get(d["commons_file"], "")
            path = STAGE / f"{d['dish_id']}.jpg"
            status = ft.download_image(s, url, path, pace=1.0) if url else "no thumbnail"
            rows.append({"dish_qid": d["dish_id"], "dish_label": d["dish_name"], "country": d["country"],
                         "route": d["route"], "image_file": path.as_posix(), "thumb_url": url,
                         "file_page": d["file_page"], "license": d["license"], "author": d["author"],
                         "credit": d["credit"], "status": status})
        ft.save_table(pd.DataFrame(rows), TABLE)
        print(f"  {min(i + 25, len(todo))}/{len(todo)}", flush=True)
    print(pd.DataFrame(rows).status.value_counts().to_dict())


def stage_score() -> None:
    """The photo check's scores against the dish's name. Only a hint for the reviewer here: a person decides."""
    t = pd.read_parquet(TABLE)
    got = t[t.status == "got"]
    s = score_images([(f, n.lower()) for f, n in zip(got.image_file, got.dish_label)])
    s = s.drop_duplicates(["image_file", "name"], keep="last").set_index(["image_file", "name"])
    for col in ("clip_score", "rank_score", "nonfood"):
        t[col] = [s[col].get((f, n.lower())) if st == "got" else None
                  for f, n, st in zip(t.image_file, t.dish_label, t.status)]
    t["clip_pass"] = [bool(st == "got" and passes(c, r, nf)) for st, c, r, nf in
                      zip(t.status, t.clip_score, t.rank_score, t.nonfood)]
    ft.save_table(t, TABLE)
    print("passed the photo check", int(t.clip_pass.sum()), "of", int((t.status == "got").sum()))


def stage_pages() -> None:
    """Pages of 12, each photo with a big number, its dish and country; the answer sheet beside them."""
    from PIL import Image, ImageDraw, ImageFont
    t = pd.read_parquet(TABLE)
    t = t[t.status == "got"].sort_values(["country", "dish_label"]).reset_index(drop=True)
    t["number"] = t.index + 1
    PAGES.mkdir(parents=True, exist_ok=True)
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont
    big: ImageFont.FreeTypeFont | ImageFont.ImageFont
    try:
        font, big = ImageFont.truetype("arial.ttf", 15), ImageFont.truetype("arialbd.ttf", 22)
    except OSError:   # no Arial (Colab, Linux): the built-in font
        font = big = ImageFont.load_default()
    for start in range(0, len(t), PER_PAGE):
        part = t.iloc[start:start + PER_PAGE]
        page = Image.new("RGB", (4 * 330, 3 * 310), "white")
        draw = ImageDraw.Draw(page)
        for k, r in enumerate(part.itertuples()):
            x, y = (k % 4) * 330, (k // 4) * 310
            try:
                with Image.open(r.image_file) as im:
                    im.thumbnail((320, 240))
                    page.paste(im.convert("RGB"), (x + (330 - im.width) // 2, y + 5))
            except OSError:
                draw.text((x + 10, y + 100), "cannot open", fill="red")
            draw.text((x + 5, y + 252), f"#{r.number}", fill="black", font=big)
            draw.text((x + 70, y + 256), str(r.dish_label)[:34], fill="black", font=font)
            draw.text((x + 70, y + 278), f"{r.country}"[:34], fill="gray", font=font)
        page.save(PAGES / f"photos_{start // PER_PAGE + 1:03d}_numbers_{start + 1}-{start + len(part)}.jpg",
                  quality=85)
    sheet = t[["number", "dish_qid", "dish_label", "country", "route", "license", "file_page"]].copy()
    checked = t["clip_pass"].tolist() if "clip_pass" in t else [True] * len(t)
    sheet["photo_check"] = ["pass" if p else "low (look closely)" for p in checked]
    old = pd.read_csv(NUMBERS, dtype=str).fillna("") if NUMBERS.exists() else pd.DataFrame(columns=["dish_qid"])
    kept = {r["dish_qid"]: r for r in old.to_dict("records")}
    for col in ("keep", "reason", "reviewer"):
        sheet[col] = [kept.get(q, {}).get(col, "") for q in sheet.dish_qid]
    NUMBERS.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(NUMBERS, index=False, encoding="utf-8")
    print(len(t), "photos on", -(-len(t) // PER_PAGE), "pages in", PAGES, "; answer sheet", NUMBERS)


if __name__ == "__main__":
    stages = {"download": stage_download, "score": stage_score, "pages": stage_pages}
    if len(sys.argv) != 2 or sys.argv[1] not in stages:
        raise SystemExit("usage: review_photo_sources.py download | score | pages")
    stages[sys.argv[1]]()
